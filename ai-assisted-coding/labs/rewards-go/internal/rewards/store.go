package rewards

import (
	"sort"
	"sync"
)

// Store keeps members, lots and processed purchases in memory. It is safe for concurrent use.
// Production uses Postgres with the same methods.
type Store struct {
	mu        sync.Mutex
	members   map[string]Member
	lots      []Lot
	purchases map[string]EarnResult // purchase id -> result, for idempotent retries
	nextLotID int
}

func NewStore() *Store {
	return &Store{members: map[string]Member{}, purchases: map[string]EarnResult{}}
}

func (s *Store) AddMember(m Member) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.members[m.ID] = m
}

func (s *Store) Member(id string) (Member, bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	m, ok := s.members[id]
	return m, ok
}

// Lots returns copies of a member's lots, oldest first.
func (s *Store) Lots(memberID string) []Lot {
	s.mu.Lock()
	defer s.mu.Unlock()
	var out []Lot
	for _, l := range s.lots {
		if l.MemberID == memberID {
			out = append(out, l)
		}
	}
	sort.SliceStable(out, func(i, j int) bool {
		if !out[i].EarnedOn.Equal(out[j].EarnedOn) {
			return out[i].EarnedOn.Before(out[j].EarnedOn)
		}
		return out[i].ID < out[j].ID
	})
	return out
}

// WithLock runs fn while holding the store lock, for read-modify-write operations.
func (s *Store) WithLock(fn func()) {
	s.mu.Lock()
	defer s.mu.Unlock()
	fn()
}

// The methods below must be called inside WithLock.

func (s *Store) addLotLocked(l Lot) Lot {
	s.nextLotID++
	l.ID = s.nextLotID
	s.lots = append(s.lots, l)
	return l
}

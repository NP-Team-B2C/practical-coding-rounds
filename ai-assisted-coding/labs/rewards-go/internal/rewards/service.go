package rewards

import (
	"fmt"
	"strings"
)

// Error is a business error with an HTTP status and a stable code (see internal/api).
type Error struct {
	Status  int
	Code    string
	Message string
}

func (e *Error) Error() string { return e.Message }

func invalid(code, msg string) *Error  { return &Error{Status: 422, Code: code, Message: msg} }
func conflict(code, msg string) *Error { return &Error{Status: 409, Code: code, Message: msg} }
func notFound(what string) *Error {
	return &Error{Status: 404, Code: "not_found", Message: what + " not found"}
}

// Service holds the rewards business rules.
type Service struct {
	Store *Store
	Clock Clock
}

func NewService(store *Store, clock Clock) *Service {
	return &Service{Store: store, Clock: clock}
}

// CreateMember adds a member. IDs are chosen by the caller (the card platform).
func (s *Service) CreateMember(m Member) (Member, error) {
	m.ID = strings.TrimSpace(m.ID)
	m.Name = strings.TrimSpace(m.Name)
	if m.ID == "" || m.Name == "" {
		return Member{}, invalid("invalid_member", "id and name are required")
	}
	if _, exists := s.Store.Member(m.ID); exists {
		return Member{}, conflict("member_exists", "member "+m.ID+" already exists")
	}
	s.Store.AddMember(m)
	return m, nil
}

// Earn records the points for one posted purchase. The card platform retries on timeouts, so a
// purchase id that was already processed for this member returns the earlier result (Duplicate=true)
// and earns nothing new.
func (s *Service) Earn(memberID string, p Purchase) (EarnResult, error) {
	if _, ok := s.Store.Member(memberID); !ok {
		return EarnResult{}, notFound("member " + memberID)
	}
	if strings.TrimSpace(p.ID) == "" {
		return EarnResult{}, invalid("purchase_id_required", "purchaseId is required")
	}
	if p.AmountCents <= 0 {
		return EarnResult{}, invalid("invalid_amount", "amountCents must be positive")
	}
	day, err := ParseDay(p.Date)
	if err != nil {
		return EarnResult{}, invalid("invalid_date", "date must look like 2026-03-15")
	}
	if day.After(Day(s.Clock.Now())) {
		return EarnResult{}, invalid("future_date", "purchase date is in the future")
	}

	var result EarnResult
	s.Store.WithLock(func() {
		key := memberID + ":" + p.ID
		if prev, seen := s.Store.purchases[key]; seen {
			result = prev
			result.Duplicate = true
			return
		}
		points := PointsFor(normalizeCategory(p.Category), p.AmountCents)
		if points > 0 {
			s.Store.addLotLocked(Lot{
				MemberID:  memberID,
				Points:    points,
				Remaining: points,
				EarnedOn:  day,
				ExpiresOn: day.AddDate(ExpiryYears, 0, 0),
				Source:    p.ID,
			})
		}
		result = EarnResult{PurchaseID: p.ID, PointsEarned: points}
		s.Store.purchases[key] = result
	})
	result.Balance = s.Balance(memberID)
	return result, nil
}

// Balance is the member's usable points today: remaining points in lots that have not expired.
func (s *Service) Balance(memberID string) int {
	today := Day(s.Clock.Now())
	total := 0
	for _, l := range s.Store.Lots(memberID) {
		if l.ActiveOn(today) {
			total += l.Remaining
		}
	}
	return total
}

// MemberView is what GET /members/{id} returns.
type MemberView struct {
	Member
	PointsBalance int   `json:"pointsBalance"`
	Lots          []Lot `json:"lots"` // usable lots, oldest first
}

func (s *Service) Member(memberID string) (MemberView, error) {
	m, ok := s.Store.Member(memberID)
	if !ok {
		return MemberView{}, notFound("member " + memberID)
	}
	today := Day(s.Clock.Now())
	view := MemberView{Member: m, Lots: []Lot{}}
	for _, l := range s.Store.Lots(memberID) {
		if l.ActiveOn(today) && l.Remaining > 0 {
			view.Lots = append(view.Lots, l)
			view.PointsBalance += l.Remaining
		}
	}
	return view, nil
}

func normalizeCategory(c string) string {
	return strings.ToLower(strings.TrimSpace(c))
}

// String helps when printing lots in tests and logs.
func (l Lot) String() string {
	return fmt.Sprintf("lot %d: %d/%d pts earned %s expires %s", l.ID, l.Remaining, l.Points,
		l.EarnedOn.Format("2006-01-02"), l.ExpiresOn.Format("2006-01-02"))
}

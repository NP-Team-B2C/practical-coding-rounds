// Key-value store: reference solution for levels 1-4.
package main

import (
	"regexp"
	"sort"
	"strconv"
	"strings"
)

var integer = regexp.MustCompile(`^-?[0-9]+$`)

type entry struct {
	value     string
	expires   bool // false: the key never expires
	expiresAt int
}

type KvStore struct {
	data      map[string]entry
	snapshots []map[string]entry
}

func NewKvStore() *KvStore {
	return &KvStore{data: map[string]entry{}}
}

func (s *KvStore) live(timestamp int, key string) (entry, bool) {
	e, ok := s.data[key]
	if !ok || (e.expires && timestamp >= e.expiresAt) {
		return entry{}, false
	}
	return e, true
}

// ---------------------------------------------------------------- level 1

func (s *KvStore) Set(timestamp int, key, value string) {
	s.data[key] = entry{value: value}
}

func (s *KvStore) Get(timestamp int, key string) (string, bool) {
	e, ok := s.live(timestamp, key)
	return e.value, ok
}

func (s *KvStore) Delete(timestamp int, key string) bool {
	if _, ok := s.live(timestamp, key); !ok {
		return false
	}
	delete(s.data, key)
	return true
}

func (s *KvStore) Count(timestamp int) int {
	n := 0
	for key := range s.data {
		if _, ok := s.live(timestamp, key); ok {
			n++
		}
	}
	return n
}

// ---------------------------------------------------------------- level 2

func (s *KvStore) Scan(timestamp int, prefix string) string {
	var keys []string
	for key := range s.data {
		if _, ok := s.live(timestamp, key); ok && strings.HasPrefix(key, prefix) {
			keys = append(keys, key)
		}
	}
	sort.Strings(keys)
	items := make([]string, len(keys))
	for i, key := range keys {
		items[i] = key + "=" + s.data[key].value
	}
	return strings.Join(items, ", ")
}

func (s *KvStore) Incr(timestamp int, key string, amount int) (int, bool) {
	e, ok := s.live(timestamp, key)
	if !ok {
		e = entry{value: "0"}
	}
	if !integer.MatchString(e.value) {
		return 0, false
	}
	current, err := strconv.Atoi(e.value)
	if err != nil {
		return 0, false
	}
	next := current + amount
	s.data[key] = entry{value: strconv.Itoa(next), expires: e.expires, expiresAt: e.expiresAt}
	return next, true
}

// ---------------------------------------------------------------- level 3

func (s *KvStore) SetWithTtl(timestamp int, key, value string, ttl int) {
	s.data[key] = entry{value: value, expires: true, expiresAt: timestamp + ttl}
}

func (s *KvStore) Ttl(timestamp int, key string) (int, bool) {
	e, ok := s.live(timestamp, key)
	if !ok {
		return 0, false
	}
	if !e.expires {
		return -1, true
	}
	return e.expiresAt - timestamp, true
}

// ---------------------------------------------------------------- level 4

func (s *KvStore) Begin(timestamp int) {
	snapshot := make(map[string]entry, len(s.data))
	for k, v := range s.data {
		snapshot[k] = v
	}
	s.snapshots = append(s.snapshots, snapshot)
}

func (s *KvStore) Rollback(timestamp int) bool {
	if len(s.snapshots) == 0 {
		return false
	}
	s.data = s.snapshots[len(s.snapshots)-1]
	s.snapshots = s.snapshots[:len(s.snapshots)-1]
	return true
}

func (s *KvStore) Commit(timestamp int) bool {
	if len(s.snapshots) == 0 {
		return false
	}
	s.snapshots = s.snapshots[:len(s.snapshots)-1]
	return true
}

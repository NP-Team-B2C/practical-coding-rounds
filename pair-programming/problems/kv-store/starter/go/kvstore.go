// Key-value store. Start with level 1 in SPEC.md; add methods as new levels arrive.
// The test runner finds methods by name: set_with_ttl in the spec becomes SetWithTtl.
package main

type KvStore struct {
}

func NewKvStore() *KvStore {
	return &KvStore{}
}

func (s *KvStore) Set(timestamp int, key, value string) {
	panic("not implemented")
}

// Get returns (value, true), or ("", false) if the key does not exist.
func (s *KvStore) Get(timestamp int, key string) (string, bool) {
	panic("not implemented")
}

func (s *KvStore) Delete(timestamp int, key string) bool {
	panic("not implemented")
}

func (s *KvStore) Count(timestamp int) int {
	panic("not implemented")
}

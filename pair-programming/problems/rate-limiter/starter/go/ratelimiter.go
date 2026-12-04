// API rate limiter. Start with level 1 in SPEC.md; add methods as new levels arrive.
// The test runner finds methods by name: allow_route in the spec becomes AllowRoute.
package main

type RateLimiter struct {
}

func NewRateLimiter() *RateLimiter {
	return &RateLimiter{}
}

func (r *RateLimiter) SetLimit(timestamp, limit, window int) {
	panic("not implemented")
}

func (r *RateLimiter) Allow(timestamp int, client string) bool {
	panic("not implemented")
}

func (r *RateLimiter) Used(timestamp int, client string) int {
	panic("not implemented")
}

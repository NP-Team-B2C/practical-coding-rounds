// API rate limiter: reference solution for levels 1-4.
package main

import (
	"fmt"
	"sort"
	"strings"
)

type rule struct{ limit, window int }

type routeKey struct{ client, route string }

type RateLimiter struct {
	limit, window int
	sliding       bool
	hits          map[string][]int // client -> times of allowed requests
	routes        map[string]rule
	routeHits     map[routeKey][]int // (client, route) -> times of allowed requests
	rejections    map[string]int
	bannedUntil   map[string]int
}

func NewRateLimiter() *RateLimiter {
	return &RateLimiter{
		limit: 5, window: 60,
		hits: map[string][]int{}, routes: map[string]rule{}, routeHits: map[routeKey][]int{},
		rejections: map[string]int{}, bannedUntil: map[string]int{},
	}
}

// keep returns the allowed requests that still count at now. Older ones never count again.
func (r *RateLimiter) keep(times []int, now, window int) []int {
	i := 0
	if r.sliding {
		for i < len(times) && times[i] <= now-window {
			i++
		}
	} else {
		start := now / window * window
		for i < len(times) && times[i] < start {
			i++
		}
	}
	return times[i:]
}

func (r *RateLimiter) reject(client string) bool {
	r.rejections[client]++
	return false
}

func (r *RateLimiter) banned(timestamp int, client string) bool {
	until, ok := r.bannedUntil[client]
	return ok && timestamp < until
}

// ---------------------------------------------------------------- level 1

func (r *RateLimiter) SetLimit(timestamp, limit, window int) {
	r.limit, r.window = limit, window
	r.hits = map[string][]int{}
}

func (r *RateLimiter) Allow(timestamp int, client string) bool {
	if r.banned(timestamp, client) {
		return r.reject(client)
	}
	times := r.keep(r.hits[client], timestamp, r.window)
	r.hits[client] = times
	if len(times) >= r.limit {
		return r.reject(client)
	}
	r.hits[client] = append(times, timestamp)
	return true
}

func (r *RateLimiter) Used(timestamp int, client string) int {
	r.hits[client] = r.keep(r.hits[client], timestamp, r.window)
	return len(r.hits[client])
}

// ---------------------------------------------------------------- level 2

func (r *RateLimiter) AddRoute(timestamp int, route string, limit, window int) {
	r.routes[route] = rule{limit, window}
	for key := range r.routeHits {
		if key.route == route {
			delete(r.routeHits, key)
		}
	}
}

func (r *RateLimiter) AllowRoute(timestamp int, client, route string) bool {
	if r.banned(timestamp, client) {
		return r.reject(client)
	}
	times := r.keep(r.hits[client], timestamp, r.window)
	r.hits[client] = times
	overallOK := len(times) < r.limit
	rl, hasRule := r.routes[route]
	key := routeKey{client, route}
	routeOK := true
	if hasRule {
		r.routeHits[key] = r.keep(r.routeHits[key], timestamp, rl.window)
		routeOK = len(r.routeHits[key]) < rl.limit
	}
	if !overallOK || !routeOK {
		return r.reject(client)
	}
	r.hits[client] = append(times, timestamp)
	if hasRule {
		r.routeHits[key] = append(r.routeHits[key], timestamp)
	}
	return true
}

func (r *RateLimiter) UsedRoute(timestamp int, client, route string) (int, bool) {
	rl, ok := r.routes[route]
	if !ok {
		return 0, false
	}
	key := routeKey{client, route}
	r.routeHits[key] = r.keep(r.routeHits[key], timestamp, rl.window)
	return len(r.routeHits[key]), true
}

// ---------------------------------------------------------------- level 3

func (r *RateLimiter) SetMode(timestamp int, mode string) {
	if mode != "fixed" && mode != "sliding" {
		panic(fmt.Sprintf("unknown mode %q", mode))
	}
	r.sliding = mode == "sliding"
	r.hits = map[string][]int{}
	r.routeHits = map[routeKey][]int{}
}

// ---------------------------------------------------------------- level 4

func (r *RateLimiter) Rejected(timestamp int, client string) int {
	return r.rejections[client]
}

func (r *RateLimiter) TopRejected(timestamp, n int) string {
	var clients []string
	for c, k := range r.rejections {
		if k > 0 {
			clients = append(clients, c)
		}
	}
	sort.Slice(clients, func(i, j int) bool {
		a, b := clients[i], clients[j]
		if r.rejections[a] != r.rejections[b] {
			return r.rejections[a] > r.rejections[b]
		}
		return a < b
	})
	if len(clients) > n {
		clients = clients[:n]
	}
	items := make([]string, len(clients))
	for i, c := range clients {
		items[i] = fmt.Sprintf("%s(%d)", c, r.rejections[c])
	}
	return strings.Join(items, ", ")
}

func (r *RateLimiter) Ban(timestamp int, client string, duration int) {
	r.bannedUntil[client] = timestamp + duration
}

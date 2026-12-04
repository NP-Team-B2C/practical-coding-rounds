// Expense splitter: reference solution for levels 1-4.
//
// Every expense and payment is kept as an event with the change it makes to each balance.
// Balances are always worked out from the events, which makes Undo and BalanceAt simple.
package main

import (
	"fmt"
	"regexp"
	"sort"
	"strconv"
	"strings"
)

var weightPattern = regexp.MustCompile(`^[0-9]+$`)

type event struct {
	time   int
	deltas map[string]int
	undone bool
}

type ExpenseSplitter struct {
	people   map[string]bool
	events   []*event
	expenses map[string]*event
	nextID   int
}

func NewExpenseSplitter() *ExpenseSplitter {
	return &ExpenseSplitter{people: map[string]bool{}, expenses: map[string]*event{}, nextID: 1}
}

// split returns shares in cents: rounded down by weight, leftover cents in alphabetical order.
func split(amount int, weights map[string]int) map[string]int {
	total := 0
	for _, w := range weights {
		total += w
	}
	names := make([]string, 0, len(weights))
	shares := map[string]int{}
	assigned := 0
	for name, w := range weights {
		shares[name] = amount * w / total
		assigned += shares[name]
		names = append(names, name)
	}
	sort.Strings(names)
	for i := 0; i < amount-assigned; i++ {
		shares[names[i]]++
	}
	return shares
}

func (s *ExpenseSplitter) recordExpense(timestamp int, payer string, amount int, weights map[string]int) (string, bool) {
	if !s.people[payer] || amount <= 0 || len(weights) == 0 {
		return "", false
	}
	for name := range weights {
		if !s.people[name] {
			return "", false
		}
	}
	deltas := map[string]int{payer: amount}
	for name, share := range split(amount, weights) {
		deltas[name] -= share
	}
	e := &event{time: timestamp, deltas: deltas}
	id := fmt.Sprintf("e%d", s.nextID)
	s.nextID++
	s.events = append(s.events, e)
	s.expenses[id] = e
	return id, true
}

// balances counts every event that is not undone and, if limited, happened at or before until.
func (s *ExpenseSplitter) balances(until int, limited bool) map[string]int {
	totals := map[string]int{}
	for name := range s.people {
		totals[name] = 0
	}
	for _, e := range s.events {
		if e.undone || (limited && e.time > until) {
			continue
		}
		for name, delta := range e.deltas {
			totals[name] += delta
		}
	}
	return totals
}

// ---------------------------------------------------------------- level 1

func (s *ExpenseSplitter) AddPerson(timestamp int, name string) bool {
	if s.people[name] {
		return false
	}
	s.people[name] = true
	return true
}

func (s *ExpenseSplitter) AddExpense(timestamp int, payer string, amount int, participants string) (string, bool) {
	weights := map[string]int{}
	for _, name := range strings.Split(participants, ",") {
		if _, seen := weights[name]; seen {
			return "", false
		}
		weights[name] = 1
	}
	return s.recordExpense(timestamp, payer, amount, weights)
}

func (s *ExpenseSplitter) Balance(timestamp int, name string) (int, bool) {
	value, ok := s.balances(0, false)[name]
	return value, ok
}

// ---------------------------------------------------------------- level 2

func (s *ExpenseSplitter) AddExpenseShares(timestamp int, payer string, amount int, shares string) (string, bool) {
	weights := map[string]int{}
	for _, item := range strings.Split(shares, ",") {
		parts := strings.Split(item, ":")
		if len(parts) != 2 || !weightPattern.MatchString(parts[1]) {
			return "", false
		}
		weight, err := strconv.Atoi(parts[1])
		if _, seen := weights[parts[0]]; err != nil || weight == 0 || seen {
			return "", false
		}
		weights[parts[0]] = weight
	}
	return s.recordExpense(timestamp, payer, amount, weights)
}

func (s *ExpenseSplitter) Pay(timestamp int, sender, receiver string, amount int) bool {
	if sender == receiver || amount <= 0 || !s.people[sender] || !s.people[receiver] {
		return false
	}
	s.events = append(s.events, &event{time: timestamp, deltas: map[string]int{sender: amount, receiver: -amount}})
	return true
}

// ---------------------------------------------------------------- level 3

func (s *ExpenseSplitter) SettleUp(timestamp int) string {
	balances := s.balances(0, false)
	names := make([]string, 0, len(balances))
	for name := range balances {
		names = append(names, name)
	}
	sort.Strings(names)
	var payments []string
	for {
		debtor, creditor := "", ""
		for _, name := range names {
			v := balances[name]
			if v < 0 && (debtor == "" || v < balances[debtor]) {
				debtor = name
			}
			if v > 0 && (creditor == "" || v > balances[creditor]) {
				creditor = name
			}
		}
		if debtor == "" || creditor == "" {
			break
		}
		amount := -balances[debtor]
		if balances[creditor] < amount {
			amount = balances[creditor]
		}
		payments = append(payments, fmt.Sprintf("%s->%s:%d", debtor, creditor, amount))
		balances[debtor] += amount
		balances[creditor] -= amount
	}
	return strings.Join(payments, ", ")
}

// ---------------------------------------------------------------- level 4

func (s *ExpenseSplitter) Undo(timestamp int, expenseID string) bool {
	e, ok := s.expenses[expenseID]
	if !ok || e.undone {
		return false
	}
	e.undone = true
	return true
}

func (s *ExpenseSplitter) BalanceAt(timestamp int, name string, at int) (int, bool) {
	value, ok := s.balances(at, true)[name]
	return value, ok
}

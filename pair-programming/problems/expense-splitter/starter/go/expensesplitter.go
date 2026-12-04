// Expense splitter. Start with level 1 in SPEC.md; add methods as new levels arrive.
// The test runner finds methods by name: add_expense in the spec becomes AddExpense.
package main

type ExpenseSplitter struct {
}

func NewExpenseSplitter() *ExpenseSplitter {
	return &ExpenseSplitter{}
}

func (s *ExpenseSplitter) AddPerson(timestamp int, name string) bool {
	panic("not implemented")
}

// AddExpense returns (id, true), or ("", false) if the expense is invalid.
func (s *ExpenseSplitter) AddExpense(timestamp int, payer string, amount int, participants string) (string, bool) {
	panic("not implemented")
}

// Balance returns (balance, true), or (0, false) for an unknown name.
func (s *ExpenseSplitter) Balance(timestamp int, name string) (int, bool) {
	panic("not implemented")
}

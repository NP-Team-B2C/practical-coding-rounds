package main

// newSubject returns a fresh object for each test case. The test runner (run_tests.go) calls it.
func newSubject() interface{} { return NewLoyaltyCalculator() }

package rewards

import "time"

// Clock returns the current time. Tests use FixedClock so dates are deterministic.
type Clock interface {
	Now() time.Time
}

type SystemClock struct{}

func (SystemClock) Now() time.Time { return time.Now().UTC() }

// FixedClock always returns At. Tests change At to move time.
type FixedClock struct{ At time.Time }

func (c *FixedClock) Now() time.Time { return c.At }

// Day truncates a time to midnight UTC: the calendar day the rules work with.
func Day(t time.Time) time.Time {
	u := t.UTC()
	return time.Date(u.Year(), u.Month(), u.Day(), 0, 0, 0, 0, time.UTC)
}

// ParseDay parses "2026-03-15" as midnight UTC.
func ParseDay(s string) (time.Time, error) {
	return time.Parse("2006-01-02", s)
}

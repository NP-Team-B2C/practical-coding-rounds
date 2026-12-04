package rewards

// Earning rules (docs/RULES.md, "Earning").

// Points per whole dollar, by merchant category. Categories not listed earn the base rate.
var categoryMultipliers = map[string]int{
	"dining":    3,
	"travel":    2,
	"groceries": 2,
}

const baseMultiplier = 1

// ExpiryYears is how long points last: points earned on a day expire on the same date a year later.
const ExpiryYears = 1

// PointsFor returns the points a purchase earns: whole dollars times the category multiplier.
func PointsFor(category string, amountCents int64) int {
	if amountCents <= 0 {
		return 0
	}
	multiplier, ok := categoryMultipliers[category]
	if !ok {
		multiplier = baseMultiplier
	}
	return int(amountCents/100) * multiplier
}

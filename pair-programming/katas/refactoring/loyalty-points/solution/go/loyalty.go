// Loyalty points: refactored, plus the level 2 requirement (platinum tier, dining category).
package main

const centsPerDollar = 100

var weekend = map[string]bool{"sat": true, "sun": true}

// pointsPerDollar by category; other categories earn 1.
var pointsPerDollar = map[string]int{"grocery": 2, "fuel": 3, "travel": 5, "dining": 4}

type tier struct {
	bonusPercent        int
	capped              bool
	cap                 int
	weekendGroceryPromo bool
}

var tiers = map[string]tier{
	"basic":    {bonusPercent: 0, capped: true, cap: 5000},
	"silver":   {bonusPercent: 10, capped: true, cap: 10000, weekendGroceryPromo: true},
	"gold":     {bonusPercent: 25, weekendGroceryPromo: true},
	"platinum": {bonusPercent: 50, weekendGroceryPromo: true},
}

// basePoints is points per whole dollar for the category, ignoring the sign of the amount.
func basePoints(category string, amount int) int {
	if amount < 0 {
		amount = -amount
	}
	perDollar, ok := pointsPerDollar[category]
	if !ok {
		perDollar = 1
	}
	return amount / centsPerDollar * perDollar
}

type LoyaltyCalculator struct{}

func NewLoyaltyCalculator() *LoyaltyCalculator { return &LoyaltyCalculator{} }

func (l *LoyaltyCalculator) Points(timestamp int, tierName, category string, amount int, day string) int {
	rules, ok := tiers[tierName]
	if !ok {
		return 0 // unknown tiers earn nothing (legacy behaviour, kept on purpose)
	}
	points := basePoints(category, amount)
	if amount < 0 {
		return -points // refunds: no promotion, bonus or cap
	}
	if rules.weekendGroceryPromo && category == "grocery" && weekend[day] {
		points *= 2
	}
	points += points * rules.bonusPercent / 100
	if rules.capped && points > rules.cap {
		return rules.cap
	}
	return points
}

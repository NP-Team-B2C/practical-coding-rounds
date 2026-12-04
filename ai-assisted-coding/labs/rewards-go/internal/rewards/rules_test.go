package rewards

import "testing"

func TestPointsForBonusCategories(t *testing.T) {
	cases := []struct {
		category string
		cents    int64
		want     int
	}{
		{"dining", 1_299, 36},     // $12.99 -> 12 whole dollars x3
		{"travel", 50_000, 1_000}, // $500 x2
		{"groceries", 8_430, 168}, // $84 x2
		{"dining", 99, 0},         // under a dollar
		{"dining", -500, 0},
	}
	for _, c := range cases {
		if got := PointsFor(c.category, c.cents); got != c.want {
			t.Errorf("PointsFor(%q, %d) = %d, want %d", c.category, c.cents, got, c.want)
		}
	}
}

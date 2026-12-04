package rewards

import "time"

// Member is a rewards program member (one per card account).
type Member struct {
	ID   string `json:"id"`
	Name string `json:"name"`
}

// Lot is a batch of points earned on one day. Points are spent from lots and expire per lot.
type Lot struct {
	ID        int       `json:"id"`
	MemberID  string    `json:"memberId"`
	Points    int       `json:"points"`    // points earned
	Remaining int       `json:"remaining"` // points not yet redeemed
	EarnedOn  time.Time `json:"earnedOn"`  // midnight UTC of the purchase date
	ExpiresOn time.Time `json:"expiresOn"` // EarnedOn + 1 year: not usable on or after this day
	Source    string    `json:"source"`    // purchase id
}

// ActiveOn reports whether the lot's points can be used on the given day.
func (l Lot) ActiveOn(day time.Time) bool {
	return day.Before(l.ExpiresOn)
}

// Purchase is a posted card purchase sent to us by the card platform.
type Purchase struct {
	ID          string `json:"purchaseId"`
	AmountCents int64  `json:"amountCents"`
	Category    string `json:"category"`
	Date        string `json:"date"` // YYYY-MM-DD, UTC
}

// EarnResult is what POST /members/{id}/purchases returns.
type EarnResult struct {
	PurchaseID   string `json:"purchaseId"`
	PointsEarned int    `json:"pointsEarned"`
	Balance      int    `json:"balance"`
	Duplicate    bool   `json:"duplicate"`
}

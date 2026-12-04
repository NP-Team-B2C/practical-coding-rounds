package rewards

import (
	"errors"
	"testing"
	"time"
)

func newTestService(t *testing.T, now string) (*Service, *FixedClock) {
	t.Helper()
	at, err := time.Parse(time.RFC3339, now)
	if err != nil {
		t.Fatal(err)
	}
	clock := &FixedClock{At: at}
	svc := NewService(NewStore(), clock)
	if _, err := svc.CreateMember(Member{ID: "M-1", Name: "Test Member"}); err != nil {
		t.Fatal(err)
	}
	return svc, clock
}

func mustEarn(t *testing.T, svc *Service, p Purchase) EarnResult {
	t.Helper()
	r, err := svc.Earn("M-1", p)
	if err != nil {
		t.Fatalf("earn %s: %v", p.ID, err)
	}
	return r
}

func TestEarnCreatesALotAndUpdatesTheBalance(t *testing.T) {
	svc, _ := newTestService(t, "2026-03-20T12:00:00Z")
	r := mustEarn(t, svc, Purchase{ID: "P-1", AmountCents: 2_500, Category: "Dining", Date: "2026-03-18"})
	if r.PointsEarned != 75 || r.Balance != 75 || r.Duplicate {
		t.Fatalf("got %+v", r)
	}
	view, _ := svc.Member("M-1")
	if len(view.Lots) != 1 || view.Lots[0].ExpiresOn.Format("2006-01-02") != "2027-03-18" {
		t.Fatalf("lots: %v", view.Lots)
	}
}

func TestPointsExpireAfterAYear(t *testing.T) {
	svc, clock := newTestService(t, "2026-03-20T12:00:00Z")
	mustEarn(t, svc, Purchase{ID: "P-1", AmountCents: 10_000, Category: "travel", Date: "2025-04-01"})
	mustEarn(t, svc, Purchase{ID: "P-2", AmountCents: 10_000, Category: "travel", Date: "2026-03-01"})
	if got := svc.Balance("M-1"); got != 400 {
		t.Fatalf("balance before expiry = %d, want 400", got)
	}
	clock.At = time.Date(2026, 4, 10, 9, 0, 0, 0, time.UTC)
	if got := svc.Balance("M-1"); got != 200 {
		t.Fatalf("balance after expiry = %d, want 200", got)
	}
}

func TestEarnValidation(t *testing.T) {
	svc, _ := newTestService(t, "2026-03-20T12:00:00Z")
	cases := []struct {
		member string
		p      Purchase
		code   string
	}{
		{"M-9", Purchase{ID: "P", AmountCents: 100, Date: "2026-03-01"}, "not_found"},
		{"M-1", Purchase{ID: "", AmountCents: 100, Date: "2026-03-01"}, "purchase_id_required"},
		{"M-1", Purchase{ID: "P", AmountCents: 0, Date: "2026-03-01"}, "invalid_amount"},
		{"M-1", Purchase{ID: "P", AmountCents: 100, Date: "03/01/2026"}, "invalid_date"},
		{"M-1", Purchase{ID: "P", AmountCents: 100, Date: "2026-03-21"}, "future_date"},
	}
	for _, c := range cases {
		_, err := svc.Earn(c.member, c.p)
		var e *Error
		if !errors.As(err, &e) || e.Code != c.code {
			t.Errorf("%+v: got %v, want %s", c.p, err, c.code)
		}
	}
}

func TestSeparateMembersHaveSeparateBalances(t *testing.T) {
	svc, _ := newTestService(t, "2026-03-20T12:00:00Z")
	if _, err := svc.CreateMember(Member{ID: "M-2", Name: "Other"}); err != nil {
		t.Fatal(err)
	}
	mustEarn(t, svc, Purchase{ID: "P-1", AmountCents: 1_000, Category: "dining", Date: "2026-03-19"})
	if _, err := svc.Earn("M-2", Purchase{ID: "P-1", AmountCents: 1_000, Category: "dining", Date: "2026-03-19"}); err != nil {
		t.Fatal(err)
	}
	if svc.Balance("M-1") != 30 || svc.Balance("M-2") != 30 {
		t.Fatalf("balances %d %d", svc.Balance("M-1"), svc.Balance("M-2"))
	}
}

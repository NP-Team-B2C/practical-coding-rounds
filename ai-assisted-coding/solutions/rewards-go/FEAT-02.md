# FEAT-02: Member tiers from the last 12 months of spend: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Approach

1. Clarify: which date counts, purchase date or processing date? (Purchase date.) Inclusive thresholds? (Yes.)
2. The store has no spend history yet: record it in `Earn`, only on first processing (duplicates must not count).
3. Slices: record spend, `Service.Tier`, handler, tests at the 365-day boundary.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Plan GET /members/{id}/tier: where to record spend so retries do not count twice, and the 365-day window. Plan only."
2. "Implement it and tests: empty member, the 365-day boundary, a retried purchase, silver and gold thresholds, unknown member. Run go test ./..."

## The change

```diff
--- a/internal/api/server.go
+++ b/internal/api/server.go
@@ -25,4 +25,5 @@
 	mux.HandleFunc("GET /members/{id}", s.getMember)
 	mux.HandleFunc("POST /members/{id}/purchases", s.earn)
+	mux.HandleFunc("GET /members/{id}/tier", s.tier)
 	return mux
 }
@@ -67,4 +68,13 @@
 }
 
+func (s *server) tier(w http.ResponseWriter, r *http.Request) {
+	view, err := s.svc.Tier(r.PathValue("id"))
+	if err != nil {
+		writeError(w, err)
+		return
+	}
+	writeJSON(w, http.StatusOK, view)
+}
+
 // --- helpers
 

--- a/internal/rewards/service.go
+++ b/internal/rewards/service.go
@@ -85,4 +85,5 @@
 			})
 		}
+		s.Store.spend = append(s.Store.spend, spendRecord{memberID: memberID, day: day, cents: p.AmountCents})
 		result = EarnResult{PurchaseID: p.ID, PointsEarned: points}
 		s.Store.purchases[key] = result
@@ -127,4 +128,52 @@
 }
 
+// Tier thresholds on spend in the last 365 days (docs/RULES.md, "Tiers").
+const (
+	SilverSpendCents int64 = 500_000
+	GoldSpendCents   int64 = 1_500_000
+)
+
+// TierView is what GET /members/{id}/tier returns.
+type TierView struct {
+	MemberID        string  `json:"memberId"`
+	Tier            string  `json:"tier"`
+	Spend12mCents   int64   `json:"spend12mCents"`
+	NextTier        *string `json:"nextTier"`
+	CentsToNextTier int64   `json:"centsToNextTier"`
+}
+
+// Tier computes the member's tier from purchases dated within the last 365 days, today included.
+func (s *Service) Tier(memberID string) (TierView, error) {
+	if _, ok := s.Store.Member(memberID); !ok {
+		return TierView{}, notFound("member " + memberID)
+	}
+	today := Day(s.Clock.Now())
+	since := today.AddDate(0, 0, -365) // purchases on this day or earlier do not count
+	var spend int64
+	s.Store.WithLock(func() {
+		for _, r := range s.Store.spend {
+			if r.memberID == memberID && r.day.After(since) && !r.day.After(today) {
+				spend += r.cents
+			}
+		}
+	})
+	view := TierView{MemberID: memberID, Spend12mCents: spend}
+	next := func(name string, threshold int64) {
+		view.NextTier = &name
+		view.CentsToNextTier = threshold - spend
+	}
+	switch {
+	case spend >= GoldSpendCents:
+		view.Tier = "gold"
+	case spend >= SilverSpendCents:
+		view.Tier = "silver"
+		next("gold", GoldSpendCents)
+	default:
+		view.Tier = "standard"
+		next("silver", SilverSpendCents)
+	}
+	return view, nil
+}
+
 func normalizeCategory(c string) string {
 	return strings.ToLower(strings.TrimSpace(c))

--- a/internal/rewards/store.go
+++ b/internal/rewards/store.go
@@ -4,4 +4,5 @@
 	"sort"
 	"sync"
+	"time"
 )
 
@@ -14,4 +15,11 @@
 	purchases map[string]EarnResult // purchase id -> result, for idempotent retries
 	nextLotID int
+	spend     []spendRecord // one per processed purchase, for tiers
+}
+
+type spendRecord struct {
+	memberID string
+	day      time.Time
+	cents    int64
 }
 

--- a/internal/rewards/tier_test.go
+++ b/internal/rewards/tier_test.go
@@ -0,0 +1,14 @@
+package rewards
+
+import "testing"
+
+func TestTierFromLast365Days(t *testing.T) {
+	svc, _ := newTestService(t, "2026-03-20T12:00:00Z")
+	mustEarn(t, svc, Purchase{ID: "A", AmountCents: 300_000, Category: "travel", Date: "2025-03-21"}) // 364 days ago
+	mustEarn(t, svc, Purchase{ID: "B", AmountCents: 300_000, Category: "travel", Date: "2025-03-20"}) // 365 days ago: out
+	mustEarn(t, svc, Purchase{ID: "C", AmountCents: 200_000, Category: "travel", Date: "2026-03-20"})
+	view, err := svc.Tier("M-1")
+	if err != nil || view.Tier != "silver" || view.Spend12mCents != 500_000 || *view.NextTier != "gold" {
+		t.Fatalf("got %+v %v", view, err)
+	}
+}
```

## Explaining it in five minutes

- What: tier status from the last 365 days of spend.
- Design: spend recorded in the same locked block that records the purchase as processed, so
  retries never double count; the window is (today - 365 days, today].
- Tests: boundary days and inclusive thresholds.

## Follow-up questions

- **Would you compute this on every request at scale?** No: keep a running total per member and day, or precompute nightly.

## Check your work

```bash
python drill.py check
```

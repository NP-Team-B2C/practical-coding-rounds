# FEAT-01: Redeem points for a statement credit: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Approach

1. Clarify: FIFO by earned date, then lot id? (Yes.) Partial lots? (Yes.)
2. Patterns: `Store.WithLock` for read-modify-write (requirement 5: no double spending),
   `Lot.ActiveOn`, the `Error` helpers.
3. Slices: store helpers (usable lots in order, add redemption), `Service.Redeem`, the handler, tests.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Plan Redeem per TASK.md: how to pick lots oldest first, where the lock must be held so two redemptions cannot spend the same points, and the error codes. Plan only."
2. "Implement it (store helpers, Service.Redeem, POST /members/{id}/redemptions) and tests: success, FIFO proven with an expiring lot, invalid amounts, insufficient, exact balance, unknown member. Run go test ./... and go vet ./..."

## The change

```diff
--- a/internal/api/server.go
+++ b/internal/api/server.go
@@ -25,4 +25,5 @@
 	mux.HandleFunc("GET /members/{id}", s.getMember)
 	mux.HandleFunc("POST /members/{id}/purchases", s.earn)
+	mux.HandleFunc("POST /members/{id}/redemptions", s.redeem)
 	return mux
 }
@@ -67,4 +68,19 @@
 }
 
+func (s *server) redeem(w http.ResponseWriter, r *http.Request) {
+	var body struct {
+		Points int `json:"points"`
+	}
+	if !decode(w, r, &body) {
+		return
+	}
+	redemption, err := s.svc.Redeem(r.PathValue("id"), body.Points)
+	if err != nil {
+		writeError(w, err)
+		return
+	}
+	writeJSON(w, http.StatusCreated, redemption)
+}
+
 // --- helpers
 

--- a/internal/rewards/model.go
+++ b/internal/rewards/model.go
@@ -33,4 +33,13 @@
 }
 
+// Redemption is points turned into a statement credit.
+type Redemption struct {
+	ID          string    `json:"id"`
+	MemberID    string    `json:"memberId"`
+	Points      int       `json:"points"`
+	CreditCents int64     `json:"creditCents"`
+	CreatedAt   time.Time `json:"createdAt"`
+}
+
 // EarnResult is what POST /members/{id}/purchases returns.
 type EarnResult struct {

--- a/internal/rewards/redeem_test.go
+++ b/internal/rewards/redeem_test.go
@@ -0,0 +1,20 @@
+package rewards
+
+import (
+	"testing"
+	"time"
+)
+
+func TestRedeemUsesOldestPointsFirst(t *testing.T) {
+	svc, clock := newTestService(t, "2026-03-20T12:00:00Z")
+	mustEarn(t, svc, Purchase{ID: "OLD", AmountCents: 300_000, Category: "other", Date: "2025-04-01"})
+	mustEarn(t, svc, Purchase{ID: "NEW", AmountCents: 300_000, Category: "other", Date: "2026-01-10"})
+	r, err := svc.Redeem("M-1", 2_500)
+	if err != nil || r.CreditCents != 2_500 {
+		t.Fatalf("redeem: %+v %v", r, err)
+	}
+	clock.At = time.Date(2026, 4, 2, 0, 0, 0, 0, time.UTC) // the old lot (500 left) expires
+	if got := svc.Balance("M-1"); got != 3_000 {
+		t.Fatalf("balance = %d, want 3000", got)
+	}
+}

--- a/internal/rewards/service.go
+++ b/internal/rewards/service.go
@@ -127,4 +127,52 @@
 }
 
+// Redemption rules (docs/RULES.md, "Redemptions").
+const (
+	MinRedemptionPoints = 2500
+	RedemptionStep      = 100
+)
+
+// Redeem turns points into a statement credit: 100 points = $1.00 (1 point = 1 cent). Points come
+// from the oldest usable lots first, so the points closest to expiring are spent first.
+func (s *Service) Redeem(memberID string, points int) (Redemption, error) {
+	if _, ok := s.Store.Member(memberID); !ok {
+		return Redemption{}, notFound("member " + memberID)
+	}
+	if points < MinRedemptionPoints || points%RedemptionStep != 0 {
+		return Redemption{}, invalid("invalid_points",
+			fmt.Sprintf("redeem at least %d points, in steps of %d", MinRedemptionPoints, RedemptionStep))
+	}
+	today := Day(s.Clock.Now())
+	var out Redemption
+	var err error
+	s.Store.WithLock(func() {
+		usable := s.Store.usableLotIndexesLocked(memberID, today)
+		available := 0
+		for _, i := range usable {
+			available += s.Store.lots[i].Remaining
+		}
+		if points > available {
+			err = conflict("insufficient_points", fmt.Sprintf("only %d points available", available))
+			return
+		}
+		left := points
+		for _, i := range usable {
+			take := min(left, s.Store.lots[i].Remaining)
+			s.Store.lots[i].Remaining -= take
+			left -= take
+			if left == 0 {
+				break
+			}
+		}
+		out = s.Store.addRedemptionLocked(Redemption{
+			MemberID:    memberID,
+			Points:      points,
+			CreditCents: int64(points),
+			CreatedAt:   s.Clock.Now(),
+		})
+	})
+	return out, err
+}
+
 func normalizeCategory(c string) string {
 	return strings.ToLower(strings.TrimSpace(c))

--- a/internal/rewards/store.go
+++ b/internal/rewards/store.go
@@ -2,6 +2,8 @@
 
 import (
+	"fmt"
 	"sort"
 	"sync"
+	"time"
 )
 
@@ -14,4 +16,7 @@
 	purchases map[string]EarnResult // purchase id -> result, for idempotent retries
 	nextLotID int
+
+	redemptions      []Redemption
+	nextRedemptionID int
 }
 
@@ -67,2 +72,28 @@
 	return l
 }
+
+// usableLotIndexesLocked returns indexes into s.lots of the member's unexpired lots with points
+// left, oldest first. Call inside WithLock.
+func (s *Store) usableLotIndexesLocked(memberID string, day time.Time) []int {
+	var idx []int
+	for i, l := range s.lots {
+		if l.MemberID == memberID && l.ActiveOn(day) && l.Remaining > 0 {
+			idx = append(idx, i)
+		}
+	}
+	sort.SliceStable(idx, func(a, b int) bool {
+		la, lb := s.lots[idx[a]], s.lots[idx[b]]
+		if !la.EarnedOn.Equal(lb.EarnedOn) {
+			return la.EarnedOn.Before(lb.EarnedOn)
+		}
+		return la.ID < lb.ID
+	})
+	return idx
+}
+
+func (s *Store) addRedemptionLocked(r Redemption) Redemption {
+	s.nextRedemptionID++
+	r.ID = fmt.Sprintf("R-%d", s.nextRedemptionID)
+	s.redemptions = append(s.redemptions, r)
+	return r
+}
```

## Explaining it in five minutes

- What: points to statement credit, oldest points first.
- Design: validation outside the lock; the balance check and the lot updates inside one WithLock,
  so concurrent redemptions cannot both pass the check.
- Tests: FIFO is proven by letting the older lot expire after a partial redemption.

## Follow-up questions

- **How would you post the credit to the card?** Emit an event or call the card ledger with the redemption id as an idempotency key.

## Check your work

```bash
python drill.py check
```

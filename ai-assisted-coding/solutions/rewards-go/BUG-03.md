# BUG-03: Retried purchases earn double points: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`Service.Earn` stores processed purchases under the key `memberID + ":" + p.ID` but looks them up
with `s.Store.purchases[p.ID]`. The lookup never matches, so every retry earns again (and answers 201).

## How to find it quickly

1. The report: retries answered 201, so the duplicate branch never ran.
2. In `Earn`, compare the key used to read the map with the key used to write it.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "In internal/rewards/service.go, compare how Earn reads and writes the purchases map. Write a failing test that earns the same purchase twice, fix the lookup, and make sure the same purchase id for another member still earns. Run go test ./..."

## The change

```diff
--- a/internal/rewards/service.go
+++ b/internal/rewards/service.go
@@ -69,5 +69,5 @@
 	s.Store.WithLock(func() {
 		key := memberID + ":" + p.ID
-		if prev, seen := s.Store.purchases[p.ID]; seen {
+		if prev, seen := s.Store.purchases[key]; seen {
 			result = prev
 			result.Duplicate = true
```

## A regression test

```go
func TestRetriedPurchaseEarnsOnce(t *testing.T) {
	svc, _ := newTestService(t, "2026-03-20T12:00:00Z")
	mustEarn(t, svc, Purchase{ID: "NET-1", AmountCents: 12_000, Category: "dining", Date: "2026-03-19"})
	retry := mustEarn(t, svc, Purchase{ID: "NET-1", AmountCents: 12_000, Category: "dining", Date: "2026-03-19"})
	if !retry.Duplicate || svc.Balance("M-1") != 360 {
		t.Fatalf("got %+v", retry)
	}
}
```

## Explaining it in five minutes

- Symptom: retried purchase events earned again.
- Root cause: the idempotency map was written with a member-scoped key and read with the raw
  purchase id.
- Fix: read with the same key. Tests: retry is a duplicate; another member with the same id still earns.
- Cleanup: the affected members need their duplicate lots removed; find purchase ids with two lots.

## Follow-up questions

- **Why scope the key by member?** Purchase ids are unique per card platform today, but scoping by member makes collisions between programs harmless.

## Traps

- Changing the write to use p.ID: that breaks the other-member case.

## Check your work

```bash
python drill.py check
```

# BUG-02: Expired points can be used on the expiry date: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`Lot.ActiveOn` in `internal/rewards/model.go` returns `!day.After(l.ExpiresOn)`, which is true on the
expiry date itself. The rule says points cannot be used on the expiry date: `day.Before(l.ExpiresOn)`.

## How to find it quickly

1. A one-day boundary problem: compare the rule's wording with the comparison.
2. `Balance` and `Member` both call `Lot.ActiveOn`, so the fix belongs there.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Read docs/RULES.md (Expiry) and Lot.ActiveOn. For a lot earned 2025-03-15, which days does ActiveOn return true for? Then add boundary tests (the day before and the expiry date), fix it, and run go test ./..."

## The change

```diff
--- a/internal/rewards/model.go
+++ b/internal/rewards/model.go
@@ -22,5 +22,5 @@
 // ActiveOn reports whether the lot's points can be used on the given day.
 func (l Lot) ActiveOn(day time.Time) bool {
-	return !day.After(l.ExpiresOn)
+	return day.Before(l.ExpiresOn)
 }
```

## A regression test

```go
func TestNotUsableOnTheExpiryDate(t *testing.T) {
	lot := Lot{ExpiresOn: time.Date(2026, 3, 15, 0, 0, 0, 0, time.UTC)}
	if lot.ActiveOn(time.Date(2026, 3, 15, 0, 0, 0, 0, time.UTC)) {
		t.Fatal("must not be usable on the expiry date")
	}
}
```

## Explaining it in five minutes

- Symptom: points usable one extra day.
- Root cause: inclusive comparison where the rule is exclusive.
- Fix: `day.Before(ExpiresOn)`; tests on both sides of the boundary, through Balance and Member.

## Follow-up questions

- **Should expiry follow the member's time zone?** The rule says UTC days; local days need the member's zone and a product decision.

## Traps

- Subtracting a day from ExpiresOn when creating lots: that changes stored data instead of the rule.

## Check your work

```bash
python drill.py check
```

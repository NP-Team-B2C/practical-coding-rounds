# BUG-01: No points at gas stations and pharmacies: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`PointsFor` in `internal/rewards/rules.go` reads `multiplier := categoryMultipliers[category]`.
In Go, reading a missing map key returns the zero value, so every category without a bonus gets a
multiplier of 0. The fallback to `baseMultiplier` (the "comma ok" check) is missing.

## How to find it quickly

1. Pattern in the report: bonus categories work, everything else earns 0.
2. `PointsFor` in rules.go is the only place points are computed.
3. Go gotcha: `m[k]` on a missing key returns 0, not an error.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Explain what PointsFor returns for category 'fuel' and why, citing the Go map semantics. Then add a table test for fuel, pharmacy and other, fix it with the comma-ok idiom, and run go test ./... and go vet ./..."

## The change

```diff
--- a/internal/rewards/rules.go
+++ b/internal/rewards/rules.go
@@ -20,5 +20,8 @@
 		return 0
 	}
-	multiplier := categoryMultipliers[category]
+	multiplier, ok := categoryMultipliers[category]
+	if !ok {
+		multiplier = baseMultiplier
+	}
 	return int(amountCents/100) * multiplier
 }
```

## A regression test

```go
func TestOtherCategoriesEarnTheBaseRate(t *testing.T) {
	if got := PointsFor("fuel", 6_050); got != 60 {
		t.Fatalf("got %d, want 60", got)
	}
}
```

## Explaining it in five minutes

- Symptom: no points outside bonus categories.
- Root cause: missing-key map reads return the zero value; the base-rate fallback was gone.
- Fix: `multiplier, ok := ...; if !ok { multiplier = baseMultiplier }`. Table test for unlisted categories.

## Follow-up questions

- **How would you prevent this class of bug?** Make the lookup a function that returns the base rate explicitly, and test at least one category outside the map.

## Traps

- Adding 'fuel' and 'pharmacy' to the map: the next new category breaks again.

## Check your work

```bash
python drill.py check
```

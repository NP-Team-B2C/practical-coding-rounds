# BUG-07: Refunds look like charges in the web app: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`formatCents` in `frontend/src/utils/money.ts` formats `Math.abs(cents)` and never adds the
minus sign back, so every negative amount renders like a charge.

## How to find it quickly

1. The report says the API data is right (negative amount), so start in the frontend.
2. Path: `pages/TransactionsPage.tsx` -> `components/TransactionTable.tsx` -> `utils/money.ts::formatCents`.
3. The table already applies the `credit` class for negative amounts; only the text is wrong.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "In frontend/, find where transaction amounts are formatted for display and explain what formatCents returns for -2500."
2. "Add Vitest cases for negative amounts (-1234 -> '-$12.34', -5 -> '-$0.05'), run them to see them fail, then fix formatCents and run npm test."

## The change

```diff
--- a/frontend/src/utils/money.ts
+++ b/frontend/src/utils/money.ts
@@ -1,7 +1,8 @@
 const dollars = new Intl.NumberFormat("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
 
-/** 123456 -> "$1,234.56" */
+/** 123456 -> "$1,234.56"; credits (negative amounts) keep their sign: -1234 -> "-$12.34". */
 export function formatCents(cents: number): string {
-  return `$${dollars.format(Math.abs(cents) / 100)}`;
+  const sign = cents < 0 ? "-" : "";
+  return `${sign}$${dollars.format(Math.abs(cents) / 100)}`;
 }
```

## A regression test

```ts
it("keeps the sign on credits", () => {
  expect(formatCents(-1234)).toBe("-$12.34");
  expect(formatCents(-5)).toBe("-$0.05");
});
```

## Explaining it in five minutes

- Symptom: refunds displayed as charges; the API data was correct.
- Root cause: the formatter used the absolute value and dropped the sign.
- Fix: prefix "-" for negative amounts; one shared formatter, so every page is fixed.
- Evidence: unit tests for negative and positive amounts; the table shows -$25.00 with credit styling.

## Follow-up questions

- **Why not show '+' or 'CR'?** Possible, but that is a product decision; I matched the existing design (minus sign plus green credit colour) and would raise it with design.

## Traps

- Special-casing refunds in TransactionTable instead of fixing the shared formatter.

## Check your work

```bash
python drill.py check
```

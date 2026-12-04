# Expense splitter

Build the money logic behind an app that friends use to split shared costs: who paid, who owes
what, and how to settle up. The interviewer will add requirements level by level, so keep the
design easy to change.

**Conventions for every level**

- Every method takes a `timestamp` (an integer) as its first argument. Timestamps never decrease
  from one call to the next.
- Amounts are integers in cents: `1250` means $12.50. Never use floating point for money.
- Names are non-empty strings without spaces or commas, such as `ana`.
- "null" means `None` in Python and `null` in TypeScript and Java. In Go, return `(value, false)`.
- Method names: this spec uses Python's snake_case. In TypeScript and Java use camelCase
  (`add_expense` becomes `addExpense`); in Go use exported PascalCase (`AddExpense`).
- Run the tests with `python pair.py check`.

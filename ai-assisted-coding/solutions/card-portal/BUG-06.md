# BUG-06: Customers cannot reach their oldest transactions: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`total_pages` in `backend/app/api/pagination.py` uses floor division (`total // page_size`).
With 45 transactions and 20 per page it returns 2, so the web app's Pagination disables "Next" on
page 2 and the last 5 transactions are unreachable. 40 transactions works because 40 divides evenly.

## How to find it quickly

1. Narrow down the layer: call the API directly. `GET /accounts/1/transactions?page=3&page_size=20`
   returns the missing rows, but `total_pages` says 2. So the data is there; the page count is wrong.
2. The frontend shows `total_pages` as given (`components/Pagination.tsx`), so the bug is in the API.
3. Path: `api/accounts.py::list_transactions` -> `api/pagination.py::total_pages`.
4. "45 fails, 40 works" is the classic signature of floor instead of ceiling.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Customers with 45 transactions see 'Page 2 of 2'. Without changing code, find which layer is wrong: check the API response for page_size=20 and compare total with total_pages. Tell me what you find."
2. "Write a failing test for 45 transactions and page size 20 (expect total_pages 3 and 5 items on page 3), plus 1 and 21 items. Then fix total_pages and run the suite."

## The change

```diff
--- a/backend/app/api/pagination.py
+++ b/backend/app/api/pagination.py
@@ -1,3 +1,4 @@
 """Page-number pagination helpers shared by list endpoints. Pages are numbered from 1."""
+import math
 
 
@@ -8,3 +9,3 @@
 def total_pages(total: int, page_size: int) -> int:
     """Number of pages needed to show `total` rows. An empty list still has one (empty) page."""
-    return max(1, total // page_size)
+    return max(1, math.ceil(total / page_size))
```

## A regression test

```python
def test_partial_last_page_counts(client, factory):
    account = factory.account()
    card = factory.card(account)
    for i in range(45):
        factory.purchase(account, card, 100 + i)
    body = client.get(f"/accounts/{account.id}/transactions", params={"page_size": 20}).json()
    assert (body["total"], body["total_pages"]) == (45, 3)
```

## Explaining it in five minutes

- Symptom: the web app stopped one page early for some customers.
- Narrowing: the API returned the rows for page 3, so the data layer was fine; `total_pages` was wrong.
- Root cause: floor division for a page count; any list that does not divide evenly loses its last page.
- Fix: ceiling, keeping the minimum of 1 page for an empty list. Tests for 1, 21, 40, 45 items.

## Follow-up questions

- **Why did existing tests pass?** They used 0, 3 and 4 items with page sizes that hide the difference (3 // 20 = 0 is lifted to 1 by max).
- **Would cursor pagination avoid this?** It avoids page counts entirely and is more stable when new transactions arrive, but it is a bigger API change for the frontend.

## Traps

- Changing the frontend to 'always allow Next' instead of fixing the count.
- Using `round()`: 45/20 = 2.25 rounds to 2.

## Check your work

```bash
python drill.py check
```

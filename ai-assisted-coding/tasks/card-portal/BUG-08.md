# BUG-08: The transaction status filter does nothing

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** full stack

## Report (from QA)
> On the Transactions page, choosing "Pending" in the Status filter still lists posted and
> declined transactions. The search box works. Calling the API directly with `?status=pending`
> returns only pending transactions, so the backend seems fine.

## What should happen
The Status filter limits the list to that status, together with the search box and pagination.

## Done when
- Choosing a status sends the filter the backend understands, and the list updates.
- A test covers the request the frontend sends; existing tests still pass.
- You can explain why this kind of bug is easy to miss, and how you would prevent it.

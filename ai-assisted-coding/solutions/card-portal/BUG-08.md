# BUG-08: The transaction status filter does nothing: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`buildTransactionsQuery` in `frontend/src/api/client.ts` sends the filter as `state=pending`,
but the API reads `status`. FastAPI ignores unknown query parameters, so the request succeeds and
returns everything: no error anywhere, just a filter that does nothing.

## How to find it quickly

1. The report already narrows it: `?status=pending` works on the API directly.
2. Watch what the page sends: browser DevTools -> Network, or read `api/client.ts::buildTransactionsQuery`.
3. Compare with the backend contract: `app/api/accounts.py::list_transactions(status=...)`.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "The status filter works when I call the API with ?status=pending, but not from the Transactions page. Trace the filter from TransactionFilters.tsx to the request URL and compare the parameter name with backend/app/api/accounts.py."
2. "Add a Vitest test that buildTransactionsQuery({status: 'pending'}) returns 'status=pending' and that listTransactions puts it in the fetch URL. Fix it and run npm test."

## The change

```diff
--- a/frontend/src/api/client.ts
+++ b/frontend/src/api/client.ts
@@ -35,5 +35,5 @@
 export function buildTransactionsQuery(query: TransactionQuery): string {
   const params = new URLSearchParams();
-  if (query.status) params.set("state", query.status);
+  if (query.status) params.set("status", query.status);
   if (query.search) params.set("q", query.search.trim());
   if (query.page) params.set("page", String(query.page));
```

## A regression test

```ts
it("sends the status filter the API reads", () => {
  expect(buildTransactionsQuery({ status: "pending", page: 2, pageSize: 20 }))
    .toBe("status=pending&page=2&page_size=20");
});
```

## Explaining it in five minutes

- Symptom: the filter silently did nothing.
- Root cause: a contract mismatch: the frontend sent `state`, the API reads `status` and ignores
  unknown parameters, so nothing failed loudly.
- Fix: send `status`. Test the exact query string the client builds.
- Prevention: generate the client from the OpenAPI schema, or a contract test that calls the real
  API with every filter; optionally make the API reject unknown parameters.

## Follow-up questions

- **Should the backend accept both names?** No: that hides future mismatches. Fix the client and add a contract test.

## Traps

- Adding a `state` alias to the backend instead of fixing the client.

## Check your work

```bash
python drill.py check
```

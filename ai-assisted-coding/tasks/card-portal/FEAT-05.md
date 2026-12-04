# FEAT-05: Freeze and unfreeze cards from the web app

**Type:** feature  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** frontend

The API already supports `POST /cards/{id}/freeze` and `POST /cards/{id}/unfreeze`, and
`src/api/client.ts` already has `freezeCard` and `unfreezeCard`. The Cards page has no way to use
them yet.

## Requirements
1. On the Cards page, each active card shows a button labelled **Freeze card**; each frozen card
   shows **Unfreeze card**. Closed cards show no button.
2. Clicking calls `freezeCard(card.id)` or `unfreezeCard(card.id)`. While the request is in flight
   the button is disabled.
3. On success, the card's status badge and button update from the card the API returns, without
   reloading the page.
4. On failure, keep the old status and show an error (an element with `role="alert"`) containing
   the text **Could not update card**.

## Done when
- The behaviour above works and is covered by component tests (mock the API client).
- `npm test` and `npm run typecheck` pass.

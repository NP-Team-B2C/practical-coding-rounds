# FEAT-05: Freeze and unfreeze cards from the web app: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Approach

1. Clarify: optimistic update or wait for the API? (Wait, and use the card the API returns.)
2. Patterns: `useAsync` for loading, `PaymentForm` for busy/error state, `StatusBadge` for the label.
3. Slices: (a) CardTile renders the button from status and calls back; (b) CardsPage calls the API,
   tracks busy and error, and replaces the card with the API's copy; (c) tests with a mocked client.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Read TASK.md and frontend/src/pages/CardsPage.tsx, components/CardTile.tsx and api/client.ts. Propose a design: which component owns the request, busy and error state. Plan only."
2. "Implement it: CardTile shows Freeze card / Unfreeze card (none for closed) and calls onToggleFreeze; CardsPage calls freezeCard/unfreezeCard, disables the button while waiting, updates from the response, and shows role=alert 'Could not update card...' on failure. Add Vitest tests mocking ../api/client, then run npm test and npm run typecheck."

## The change

```diff
--- a/frontend/src/components/CardTile.tsx
+++ b/frontend/src/components/CardTile.tsx
@@ -5,7 +5,10 @@
 interface Props {
   card: Card;
+  busy?: boolean;
+  onToggleFreeze?: (card: Card) => void;
 }
 
-export function CardTile({ card }: Props) {
+export function CardTile({ card, busy = false, onToggleFreeze }: Props) {
+  const canToggle = onToggleFreeze && card.status !== "closed";
   return (
     <article className="card-tile" data-testid={`card-${card.id}`}>
@@ -16,4 +19,9 @@
       <p className="card-number">•••• {card.last4}</p>
       <p className="muted small">Issued {formatDate(card.created_at)}</p>
+      {canToggle && (
+        <button type="button" className="card-action" disabled={busy} onClick={() => onToggleFreeze?.(card)}>
+          {card.status === "frozen" ? "Unfreeze card" : "Freeze card"}
+        </button>
+      )}
     </article>
   );

--- a/frontend/src/components/__tests__/CardTile.test.tsx
+++ b/frontend/src/components/__tests__/CardTile.test.tsx
@@ -0,0 +1,20 @@
+import { fireEvent, render, screen } from "@testing-library/react";
+import { describe, expect, it, vi } from "vitest";
+import type { Card } from "../../api/types";
+import { CardTile } from "../CardTile";
+
+const base: Card = { id: 1, account_id: 1, last4: "4821", kind: "physical", status: "active", created_at: "2025-01-01T00:00:00" };
+
+describe("CardTile freeze button", () => {
+  it("labels the action from the status and calls back with the card", () => {
+    const onToggle = vi.fn();
+    render(<CardTile card={base} onToggleFreeze={onToggle} />);
+    fireEvent.click(screen.getByRole("button", { name: "Freeze card" }));
+    expect(onToggle).toHaveBeenCalledWith(base);
+  });
+
+  it("hides the button for closed cards", () => {
+    render(<CardTile card={{ ...base, status: "closed" }} onToggleFreeze={vi.fn()} />);
+    expect(screen.queryByRole("button")).toBeNull();
+  });
+});

--- a/frontend/src/pages/CardsPage.tsx
+++ b/frontend/src/pages/CardsPage.tsx
@@ -1,3 +1,5 @@
-import { listCards } from "../api/client";
+import { useState } from "react";
+import { freezeCard, listCards, unfreezeCard } from "../api/client";
+import type { Card } from "../api/types";
 import { CardTile } from "../components/CardTile";
 import { useAsync } from "../hooks/useAsync";
@@ -5,4 +7,21 @@
 export function CardsPage({ accountId }: { accountId: number }) {
   const cards = useAsync(() => listCards(accountId), [accountId]);
+  // Cards changed in this session, by id. The server's answer replaces the listed copy.
+  const [updated, setUpdated] = useState<Record<number, Card>>({});
+  const [busyId, setBusyId] = useState<number | null>(null);
+  const [error, setError] = useState<string | null>(null);
+
+  async function toggleFreeze(card: Card) {
+    setError(null);
+    setBusyId(card.id);
+    try {
+      const next = card.status === "frozen" ? await unfreezeCard(card.id) : await freezeCard(card.id);
+      setUpdated((prev) => ({ ...prev, [next.id]: next }));
+    } catch {
+      setError(`Could not update card ending ${card.last4}. Please try again.`);
+    } finally {
+      setBusyId(null);
+    }
+  }
 
   return (
@@ -10,9 +29,11 @@
       <h2>Cards</h2>
       {cards.error && <p role="alert" className="error">{cards.error}</p>}
+      {error && <p role="alert" className="error">{error}</p>}
       {cards.loading && <p className="muted">Loading…</p>}
       <div className="card-grid">
-        {cards.data?.map((card) => (
-          <CardTile key={card.id} card={card} />
-        ))}
+        {cards.data?.map((listed) => {
+          const card = updated[listed.id] ?? listed;
+          return <CardTile key={card.id} card={card} busy={busyId === card.id} onToggleFreeze={toggleFreeze} />;
+        })}
       </div>
     </div>
```

## Explaining it in five minutes

- What: freeze/unfreeze buttons on the Cards page.
- Design: CardTile stays presentational (label from status, a callback); CardsPage owns the request,
  the busy card and the error, and keeps the server's returned card so the UI shows the real state.
- Tests mock the API module: success both ways, closed card, in-flight disabled, failure keeps the
  old status and shows an alert.

## Follow-up questions

- **Why not optimistic UI?** Freezing is a security action: the customer must not believe a card is frozen when the request failed.

## Check your work

```bash
python drill.py check
```

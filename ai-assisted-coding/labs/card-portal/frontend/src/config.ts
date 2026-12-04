// Requests go to /api/*; in development Vite forwards them to the FastAPI backend (vite.config.ts).
export const API_BASE = "/api";

// The demo data (python -m app.seed) creates account 1. Override with ?account=<id> in the URL.
export function currentAccountId(): number {
  const fromUrl = new URLSearchParams(window.location.search).get("account");
  return fromUrl ? Number(fromUrl) : 1;
}

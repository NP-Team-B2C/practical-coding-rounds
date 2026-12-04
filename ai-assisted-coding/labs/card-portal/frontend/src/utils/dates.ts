const dateFmt = new Intl.DateTimeFormat("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" });

/** Backend datetimes are naive UTC ("2026-03-20T12:00:00"); format them as UTC calendar dates. */
export function formatDate(iso: string): string {
  const normalized = iso.length === 10 ? `${iso}T00:00:00Z` : iso.endsWith("Z") ? iso : `${iso}Z`;
  return dateFmt.format(new Date(normalized));
}

export function todayIso(): string {
  return new Date().toISOString().slice(0, 10);
}

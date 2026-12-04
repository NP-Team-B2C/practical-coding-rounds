// Key-value store: reference solution for levels 1-4.

type Entry = { value: string; expiresAt: number | null };

const INTEGER = /^-?[0-9]+$/;

export class KvStore {
  private data = new Map<string, Entry>();
  private snapshots: Map<string, Entry>[] = [];

  private live(timestamp: number, key: string): Entry | null {
    const entry = this.data.get(key);
    if (entry === undefined) return null;
    if (entry.expiresAt !== null && timestamp >= entry.expiresAt) return null;
    return entry;
  }

  // ---------------------------------------------------------------- level 1
  set(timestamp: number, key: string, value: string): void {
    this.data.set(key, { value, expiresAt: null });
  }

  get(timestamp: number, key: string): string | null {
    return this.live(timestamp, key)?.value ?? null;
  }

  delete(timestamp: number, key: string): boolean {
    if (this.live(timestamp, key) === null) return false;
    this.data.delete(key);
    return true;
  }

  count(timestamp: number): number {
    let n = 0;
    for (const key of this.data.keys()) if (this.live(timestamp, key) !== null) n += 1;
    return n;
  }

  // ---------------------------------------------------------------- level 2
  scan(timestamp: number, prefix: string): string {
    const keys = [...this.data.keys()]
      .filter((key) => key.startsWith(prefix) && this.live(timestamp, key) !== null)
      .sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
    return keys.map((key) => `${key}=${this.data.get(key)!.value}`).join(", ");
  }

  incr(timestamp: number, key: string, amount: number): number | null {
    const entry = this.live(timestamp, key) ?? { value: "0", expiresAt: null };
    if (!INTEGER.test(entry.value)) return null;
    const next = Number.parseInt(entry.value, 10) + amount;
    this.data.set(key, { value: String(next), expiresAt: entry.expiresAt });
    return next;
  }

  // ---------------------------------------------------------------- level 3
  setWithTtl(timestamp: number, key: string, value: string, ttl: number): void {
    this.data.set(key, { value, expiresAt: timestamp + ttl });
  }

  ttl(timestamp: number, key: string): number | null {
    const entry = this.live(timestamp, key);
    if (entry === null) return null;
    return entry.expiresAt === null ? -1 : entry.expiresAt - timestamp;
  }

  // ---------------------------------------------------------------- level 4
  begin(timestamp: number): void {
    // entries are replaced, never changed in place, so a shallow copy is a full snapshot
    this.snapshots.push(new Map(this.data));
  }

  rollback(timestamp: number): boolean {
    const snapshot = this.snapshots.pop();
    if (snapshot === undefined) return false;
    this.data = snapshot;
    return true;
  }

  commit(timestamp: number): boolean {
    return this.snapshots.pop() !== undefined;
  }
}

// API rate limiter: reference solution for levels 1-4.

type Rule = { limit: number; window: number };

export class RateLimiter {
  private limit = 5;
  private window = 60;
  private mode: "fixed" | "sliding" = "fixed";
  private hits = new Map<string, number[]>(); // client -> times of allowed requests
  private routes = new Map<string, Rule>();
  private routeHits = new Map<string, number[]>(); // `${client} ${route}` -> times
  private rejections = new Map<string, number>();
  private bannedUntil = new Map<string, number>();

  private times(map: Map<string, number[]>, key: string): number[] {
    let list = map.get(key);
    if (list === undefined) {
      list = [];
      map.set(key, list);
    }
    return list;
  }

  /** Allowed requests that still count at `now`. Older ones never count again, so drop them. */
  private count(times: number[], now: number, window: number): number {
    const keepFrom =
      this.mode === "fixed"
        ? times.findIndex((t) => t >= Math.floor(now / window) * window)
        : times.findIndex((t) => t > now - window);
    times.splice(0, keepFrom === -1 ? times.length : keepFrom);
    return times.length;
  }

  private reject(client: string): boolean {
    this.rejections.set(client, (this.rejections.get(client) ?? 0) + 1);
    return false;
  }

  private banned(timestamp: number, client: string): boolean {
    return timestamp < (this.bannedUntil.get(client) ?? timestamp);
  }

  // ---------------------------------------------------------------- level 1
  setLimit(timestamp: number, limit: number, window: number): void {
    this.limit = limit;
    this.window = window;
    this.hits.clear();
  }

  allow(timestamp: number, client: string): boolean {
    if (this.banned(timestamp, client)) return this.reject(client);
    const hits = this.times(this.hits, client);
    if (this.count(hits, timestamp, this.window) >= this.limit) return this.reject(client);
    hits.push(timestamp);
    return true;
  }

  used(timestamp: number, client: string): number {
    return this.count(this.times(this.hits, client), timestamp, this.window);
  }

  // ---------------------------------------------------------------- level 2
  addRoute(timestamp: number, route: string, limit: number, window: number): void {
    this.routes.set(route, { limit, window });
    for (const key of [...this.routeHits.keys()]) {
      if (key.endsWith(` ${route}`)) this.routeHits.delete(key);
    }
  }

  allowRoute(timestamp: number, client: string, route: string): boolean {
    if (this.banned(timestamp, client)) return this.reject(client);
    const hits = this.times(this.hits, client);
    const overallOk = this.count(hits, timestamp, this.window) < this.limit;
    const rule = this.routes.get(route);
    const routeTimes = this.times(this.routeHits, `${client} ${route}`);
    const routeOk = rule === undefined || this.count(routeTimes, timestamp, rule.window) < rule.limit;
    if (!overallOk || !routeOk) return this.reject(client);
    hits.push(timestamp);
    if (rule !== undefined) routeTimes.push(timestamp);
    return true;
  }

  usedRoute(timestamp: number, client: string, route: string): number | null {
    const rule = this.routes.get(route);
    if (rule === undefined) return null;
    return this.count(this.times(this.routeHits, `${client} ${route}`), timestamp, rule.window);
  }

  // ---------------------------------------------------------------- level 3
  setMode(timestamp: number, mode: string): void {
    if (mode !== "fixed" && mode !== "sliding") throw new Error(`unknown mode ${mode}`);
    this.mode = mode;
    this.hits.clear();
    this.routeHits.clear();
  }

  // ---------------------------------------------------------------- level 4
  rejected(timestamp: number, client: string): number {
    return this.rejections.get(client) ?? 0;
  }

  topRejected(timestamp: number, n: number): string {
    return [...this.rejections.entries()]
      .filter(([, count]) => count > 0)
      .sort(([a, x], [b, y]) => y - x || (a < b ? -1 : a > b ? 1 : 0))
      .slice(0, n)
      .map(([client, count]) => `${client}(${count})`)
      .join(", ");
  }

  ban(timestamp: number, client: string, duration: number): void {
    this.bannedUntil.set(client, timestamp + duration);
  }
}

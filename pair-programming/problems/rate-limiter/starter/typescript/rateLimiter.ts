// API rate limiter. Start with level 1 in SPEC.md; add methods as new levels arrive.

export class RateLimiter {
  setLimit(timestamp: number, limit: number, window: number): void {
    throw new Error("not implemented");
  }

  allow(timestamp: number, client: string): boolean {
    throw new Error("not implemented");
  }

  used(timestamp: number, client: string): number {
    throw new Error("not implemented");
  }
}

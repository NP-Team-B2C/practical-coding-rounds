// Key-value store. Start with level 1 in SPEC.md; add methods as new levels arrive.

export class KvStore {
  set(timestamp: number, key: string, value: string): void {
    throw new Error("not implemented");
  }

  get(timestamp: number, key: string): string | null {
    throw new Error("not implemented");
  }

  delete(timestamp: number, key: string): boolean {
    throw new Error("not implemented");
  }

  count(timestamp: number): number {
    throw new Error("not implemented");
  }
}

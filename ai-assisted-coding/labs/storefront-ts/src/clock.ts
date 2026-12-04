// One place to ask for the time, so tests can freeze it.
let frozen: Date | null = null;

export const clock = {
  now(): Date {
    return frozen ? new Date(frozen.getTime()) : new Date();
  },
  freeze(at: Date): void {
    frozen = at;
  },
  unfreeze(): void {
    frozen = null;
  },
};

// Expense splitter: reference solution for levels 1-4.
// Every expense and payment is kept as an event with the change it makes to each balance.
// Balances are always worked out from the events, which makes undo and balanceAt simple.

type Event = { time: number; deltas: Map<string, number>; undone: boolean };

const WEIGHT = /^[0-9]+$/;
const byName = (a: string, b: string): number => (a < b ? -1 : a > b ? 1 : 0);

export class ExpenseSplitter {
  private people = new Set<string>();
  private events: Event[] = [];
  private expenses = new Map<string, Event>();
  private nextId = 1;

  /** Shares in cents: rounded down by weight, leftover cents in alphabetical order. */
  private static split(amount: number, weights: Map<string, number>): Map<string, number> {
    let total = 0;
    for (const w of weights.values()) total += w;
    const shares = new Map<string, number>();
    let assigned = 0;
    for (const [name, w] of weights) {
      const share = Math.floor((amount * w) / total);
      shares.set(name, share);
      assigned += share;
    }
    const names = [...weights.keys()].sort(byName);
    for (let i = 0; i < amount - assigned; i++) shares.set(names[i], shares.get(names[i])! + 1);
    return shares;
  }

  private recordExpense(timestamp: number, payer: string, amount: number, weights: Map<string, number>): string | null {
    if (!this.people.has(payer) || amount <= 0 || weights.size === 0) return null;
    for (const name of weights.keys()) if (!this.people.has(name)) return null;
    const deltas = new Map<string, number>([[payer, amount]]);
    for (const [name, share] of ExpenseSplitter.split(amount, weights)) {
      deltas.set(name, (deltas.get(name) ?? 0) - share);
    }
    const event: Event = { time: timestamp, deltas, undone: false };
    const id = `e${this.nextId++}`;
    this.events.push(event);
    this.expenses.set(id, event);
    return id;
  }

  private balances(until: number | null = null): Map<string, number> {
    const totals = new Map<string, number>();
    for (const name of this.people) totals.set(name, 0);
    for (const event of this.events) {
      if (event.undone || (until !== null && event.time > until)) continue;
      for (const [name, delta] of event.deltas) totals.set(name, totals.get(name)! + delta);
    }
    return totals;
  }

  // ---------------------------------------------------------------- level 1
  addPerson(timestamp: number, name: string): boolean {
    if (this.people.has(name)) return false;
    this.people.add(name);
    return true;
  }

  addExpense(timestamp: number, payer: string, amount: number, participants: string): string | null {
    const names = participants.split(",");
    if (new Set(names).size !== names.length) return null;
    return this.recordExpense(timestamp, payer, amount, new Map(names.map((n) => [n, 1])));
  }

  balance(timestamp: number, name: string): number | null {
    return this.balances().get(name) ?? null;
  }

  // ---------------------------------------------------------------- level 2
  addExpenseShares(timestamp: number, payer: string, amount: number, shares: string): string | null {
    const weights = new Map<string, number>();
    for (const item of shares.split(",")) {
      const parts = item.split(":");
      if (parts.length !== 2 || !WEIGHT.test(parts[1]) || weights.has(parts[0])) return null;
      const weight = Number.parseInt(parts[1], 10);
      if (weight === 0) return null;
      weights.set(parts[0], weight);
    }
    return this.recordExpense(timestamp, payer, amount, weights);
  }

  pay(timestamp: number, sender: string, receiver: string, amount: number): boolean {
    if (sender === receiver || amount <= 0 || !this.people.has(sender) || !this.people.has(receiver)) {
      return false;
    }
    this.events.push({ time: timestamp, deltas: new Map([[sender, amount], [receiver, -amount]]), undone: false });
    return true;
  }

  // ---------------------------------------------------------------- level 3
  settleUp(timestamp: number): string {
    const balances = this.balances();
    const payments: string[] = [];
    for (;;) {
      const names = [...balances.keys()].sort(byName);
      let debtor: string | null = null;
      let creditor: string | null = null;
      for (const name of names) {
        const value = balances.get(name)!;
        if (value < 0 && (debtor === null || value < balances.get(debtor)!)) debtor = name;
        if (value > 0 && (creditor === null || value > balances.get(creditor)!)) creditor = name;
      }
      if (debtor === null || creditor === null) break;
      const amount = Math.min(-balances.get(debtor)!, balances.get(creditor)!);
      payments.push(`${debtor}->${creditor}:${amount}`);
      balances.set(debtor, balances.get(debtor)! + amount);
      balances.set(creditor, balances.get(creditor)! - amount);
    }
    return payments.join(", ");
  }

  // ---------------------------------------------------------------- level 4
  undo(timestamp: number, expenseId: string): boolean {
    const event = this.expenses.get(expenseId);
    if (event === undefined || event.undone) return false;
    event.undone = true;
    return true;
  }

  balanceAt(timestamp: number, name: string, at: number): number | null {
    return this.balances(at).get(name) ?? null;
  }
}

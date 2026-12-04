// Expense splitter. Start with level 1 in SPEC.md; add methods as new levels arrive.

export class ExpenseSplitter {
  addPerson(timestamp: number, name: string): boolean {
    throw new Error("not implemented");
  }

  addExpense(timestamp: number, payer: string, amount: number, participants: string): string | null {
    throw new Error("not implemented");
  }

  balance(timestamp: number, name: string): number | null {
    throw new Error("not implemented");
  }
}

"""Expense splitter: reference solution for levels 1-4.

Every expense and payment is kept as an event with the change it makes to each balance. Balances
are always worked out from the events, which makes undo and balance_at (level 4) simple.
"""
import re

WEIGHT = re.compile(r"[0-9]+")


class ExpenseSplitter:
    def __init__(self):
        self.people = set()
        self.events = []      # {"time": t, "deltas": {name: cents}, "undone": False}
        self.expenses = {}    # expense id -> event
        self.next_id = 1

    # ---------------------------------------------------------------- helpers
    @staticmethod
    def _split(amount, weights):
        """Shares in cents: rounded down by weight, leftover cents in alphabetical order."""
        total = sum(weights.values())
        shares = {name: amount * weight // total for name, weight in weights.items()}
        leftover = amount - sum(shares.values())
        for name in sorted(weights)[:leftover]:
            shares[name] += 1
        return shares

    def _record_expense(self, timestamp, payer, amount, weights):
        if payer not in self.people or amount <= 0 or not weights:
            return None
        if any(name not in self.people for name in weights):
            return None
        deltas = {payer: amount}
        for name, share in self._split(amount, weights).items():
            deltas[name] = deltas.get(name, 0) - share
        event = {"time": timestamp, "deltas": deltas, "undone": False}
        expense_id = f"e{self.next_id}"
        self.next_id += 1
        self.events.append(event)
        self.expenses[expense_id] = event
        return expense_id

    def _balances(self, until=None):
        totals = {name: 0 for name in self.people}
        for event in self.events:
            if event["undone"] or (until is not None and event["time"] > until):
                continue
            for name, delta in event["deltas"].items():
                totals[name] += delta
        return totals

    # ---------------------------------------------------------------- level 1
    def add_person(self, timestamp, name):
        if name in self.people:
            return False
        self.people.add(name)
        return True

    def add_expense(self, timestamp, payer, amount, participants):
        names = participants.split(",")
        if len(set(names)) != len(names):
            return None
        return self._record_expense(timestamp, payer, amount, {name: 1 for name in names})

    def balance(self, timestamp, name):
        return self._balances().get(name)

    # ---------------------------------------------------------------- level 2
    def add_expense_shares(self, timestamp, payer, amount, shares):
        weights = {}
        for item in shares.split(","):
            name, colon, weight = item.partition(":")
            if not colon or not WEIGHT.fullmatch(weight) or int(weight) == 0 or name in weights:
                return None
            weights[name] = int(weight)
        return self._record_expense(timestamp, payer, amount, weights)

    def pay(self, timestamp, sender, receiver, amount):
        if sender == receiver or amount <= 0 or not {sender, receiver} <= self.people:
            return False
        self.events.append({"time": timestamp, "deltas": {sender: amount, receiver: -amount},
                            "undone": False})
        return True

    # ---------------------------------------------------------------- level 3
    def settle_up(self, timestamp):
        balances = self._balances()
        payments = []
        while any(value < 0 for value in balances.values()):
            debtor = min((p for p in balances if balances[p] < 0), key=lambda p: (balances[p], p))
            creditor = min((p for p in balances if balances[p] > 0), key=lambda p: (-balances[p], p))
            amount = min(-balances[debtor], balances[creditor])
            payments.append(f"{debtor}->{creditor}:{amount}")
            balances[debtor] += amount
            balances[creditor] -= amount
        return ", ".join(payments)

    # ---------------------------------------------------------------- level 4
    def undo(self, timestamp, expense_id):
        event = self.expenses.get(expense_id)
        if event is None or event["undone"]:
            return False
        event["undone"] = True
        return True

    def balance_at(self, timestamp, name, at):
        return self._balances(until=at).get(name)

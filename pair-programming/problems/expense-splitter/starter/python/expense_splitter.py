"""Expense splitter. Start with level 1 in SPEC.md; add methods as new levels arrive."""


class ExpenseSplitter:
    def __init__(self):
        pass

    def add_person(self, timestamp, name):
        raise NotImplementedError

    def add_expense(self, timestamp, payer, amount, participants):
        raise NotImplementedError

    def balance(self, timestamp, name):
        raise NotImplementedError

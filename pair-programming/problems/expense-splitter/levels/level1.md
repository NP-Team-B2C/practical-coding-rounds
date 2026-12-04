## Level 1: equal splits

- `add_person(timestamp, name)` adds a person. Returns `true`, or `false` if the name is taken.
- `add_expense(timestamp, payer, amount, participants)` records that `payer` paid `amount` cents
  for the people in `participants`, a comma-separated list such as `"ana,ben,cy"`. The payer may or
  may not be one of them. The amount is split equally. When it does not divide exactly, the
  leftover cents go one each to the participants in alphabetical order: 1000 split three ways is
  334, 333 and 333, and the 334 goes to the participant whose name comes first.
  Returns an id for the expense: `"e1"` for the first one, then `"e2"`, and so on. Returns null,
  and records nothing, if the payer or a participant does not exist, a participant is listed twice
  or the amount is not positive. A rejected expense does not use up an id.
- `balance(timestamp, name)` returns what the person has paid minus their shares, in cents:
  positive means others owe them, negative means they owe. Returns null for an unknown name.

**Example**

```text
add_person(1, "ana")                  -> true
add_person(2, "ben")                  -> true
add_expense(3, "ana", 1000, "ana,ben") -> "e1"
balance(4, "ana")                     -> 500
balance(5, "ben")                     -> -500
```

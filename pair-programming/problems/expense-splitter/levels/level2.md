## Level 2: shares and payments

- `add_expense_shares(timestamp, payer, amount, shares)` records an expense split by weight.
  `shares` looks like `"ana:2,ben:1"`: ana's share is twice ben's. Weights are positive integers.
  Each participant first gets `amount * weight / total weight`, rounded down; the leftover cents
  then go one each to the participants in alphabetical order. Returns the next expense id (the
  same sequence as `add_expense`), or null and records nothing if a name is unknown or listed
  twice, an item is not `name:weight` with a positive whole-number weight, or the amount is not
  positive.
- `pay(timestamp, sender, receiver, amount)` records that `sender` paid `receiver` back `amount`
  cents: the sender's balance goes up by `amount` and the receiver's goes down by `amount`.
  Returns `true`, or `false` (recording nothing) if a name is unknown, the two names are the same
  or the amount is not positive.

**Example**

```text
add_expense_shares(3, "ben", 101, "ana:2,ben:1,cy:1") -> "e1"
    shares: ana 50, ben 25, cy 25 (100 cents), and the leftover cent goes to ana: 51
balance(4, "ben")             -> 76
pay(5, "ana", "ben", 51)      -> true
balance(6, "ana")             -> 0
```

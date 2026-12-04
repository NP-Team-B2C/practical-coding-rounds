## Level 3: settling up

- `settle_up(timestamp)` suggests payments that would bring every balance to zero, as
  `"sender->receiver:amount"` items joined by `", "`. Work them out greedily: the person who owes
  the most pays the person who is owed the most, the smaller of the two amounts; repeat until
  every balance is zero. Break ties in alphabetical order. Returns an empty string if every
  balance is already zero. It only suggests the payments; it does not record them.

**Example**

```text
balances: ana 2500, ben 500, cy -1500, dan -1500
settle_up(10) -> "cy->ana:1500, dan->ana:1000, dan->ben:500"
```

cy and dan owe the same, so cy goes first. After that payment ana is owed 1000 and dan pays it,
then dan's last 500 goes to ben.

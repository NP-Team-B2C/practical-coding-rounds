# Refactoring kata: loyalty points

You have inherited the points calculator of a card loyalty programme. It works, customers rely on
it, and nobody wants to touch it. Your pair's job is to make it easy to change, without changing
what it does, and then to add a new feature.

`points(timestamp, tier, category, amount, day)` returns the points for one card transaction:
`tier` is the customer's tier, `category` the merchant category, `amount` the amount in cents
(negative for a refund) and `day` the day of the week (`mon` to `sun`).

**Conventions**

- Method names: in TypeScript, Java and Go the method is `points` / `Points`.
- Run the tests with `python pair.py check`.

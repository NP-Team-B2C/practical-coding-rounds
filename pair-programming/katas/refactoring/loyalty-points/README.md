# Refactoring kata: loyalty points

A legacy points calculator for a card loyalty programme, with characterization tests that pin
what it does today. Level 1: refactor it in small, safe steps without changing behaviour. Level 2:
the product owner (your partner) asks for a new tier and a new category.

```bash
cd pair-programming
python pair.py start loyalty-points --lang typescript      # or python, java, go
python pair.py check        # all level 1 tests pass before you touch anything
python pair.py next         # the new requirement, once you are happy with the design
```

The legacy code is the same in all four languages, so the same tests run against each.
`solution/` has one refactored version (with level 2) per language and `INTERVIEWER_NOTES.md` has
notes for the partner. Read both after the session.

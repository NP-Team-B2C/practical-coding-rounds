## Level 1: refactor without changing behaviour

The tests in `tests/level1.txt` are **characterization tests**: they record what the code does
today, including the odd parts (an unknown tier earns nothing, `Sat` with a capital letter does
not count as a weekend, a refund is never capped). They all pass now. Keep them passing.

1. Run the tests before you change anything, so you know they are green.
2. Read the code together and list what makes it hard to change: names, duplication, magic
   numbers, nesting. Agree on the order you will tackle them in.
3. Refactor in small steps and run the tests after every step. If a test fails, undo the last step
   rather than debugging a big change.
4. Do not add features and do not "fix" odd behaviour, even if it looks like a bug: note it and
   ask the product owner (your partner) instead.

Stop when you would be happy to add a new tier or a new category in a couple of lines.

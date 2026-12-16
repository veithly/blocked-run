# Blocked Run

Can a set of periodic maintenance windows jointly block an entire stretch of time? Each rule has a period and a budget for how many residues it may block. Rules choose their own residues, even when their periods coincide. The Python function returns a concrete schedule when one exists and `None` otherwise.

```pycon
>>> from blocked_run import cover
>>> rules = [(2, 1), (5, 1)]
>>> cover(3, rules)
((0,), (1,))
>>> cover(4, rules) is None
True

```

The result has one tuple per input rule. Here the first rule blocks times 0 and 2 and the second blocks 1. The interval starts at zero; to move the schedule to start at time s, add s to each returned residue modulo its rule's period.

## Method and limits

Each residue maps to a bitset of blocked time slots. Adding more residues never hurts, so the solver need only consider full budgets among residues represented in the interval. A recursive search tries the rules with fewer options first. It merges actions with identical effects on uncovered slots and prunes a state if even the sum of the best remaining individual gains falls short. Those gains can overlap, so they give an upper bound, not a promise of coverage.

Intended for small combinatorial instances with relatively long intervals. A rule of period d and budget b can require binomial(min(d, length), b) masks, each up to length bits. Search is exponential in the worst case, and recursion depth grows with the number of rules. The algorithm need not enumerate a joint period.

Python 3.10+, standard library only. Run `python3 -B -m unittest -q` and `python3 -B -m doctest README.md`. The tests compare against direct enumeration on 2,025 two-rule inputs and 300 three-rule inputs, including overlapping periods. Released under the MIT license.

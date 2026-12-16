"""Exact interval coverage under independent modular exclusion budgets."""

from functools import lru_cache
from itertools import combinations


def _nat(x):
    if not isinstance(x, int) or isinstance(x, bool):
        raise TypeError("expected an integer")
    if x < 0:
        raise ValueError("expected a nonnegative integer")
    return x


def _actions(length, period, budget):
    """Return bitsets for nonredundant actions of a single periodic rule."""
    count = min(length, period)
    if not budget or not count:
        return ((0, ()),)
    if budget >= count:
        return (((1 << length) - 1, tuple(range(count))),)
    # For period > length the quotient is one and a huge intermediate integer
    # such as 2**period is neither necessary nor desirable.
    base = 1 if period >= length else (
        ((1 << (((length - 1) // period + 1) * period)) - 1) // ((1 << period) - 1)
    )
    domain = (1 << length) - 1
    rays = [domain & (base << r) for r in range(count)]
    return tuple((sum(rays[r] for r in rs), rs)
                 for rs in combinations(range(count), budget))


def cover(length, rules):
    """Can the rules cover every time in [0, length)?

    rules is an iterable of (period, budget) pairs. For each entry, at most
    budget distinct residues modulo period may be selected. Return a tuple
    of selected residue tuples (one per input entry), or None if impossible.
    Equal periods denote independent rules. An empty interval always succeeds.
    """
    length = _nat(length)
    jobs = []
    for d, k in rules:
        d, k = _nat(d), _nat(k)
        if not d:
            raise ValueError("period must be positive")
        jobs.append((d, k))
    if not length:
        return ((),) * len(jobs)
    if not jobs:
        return None
    for i, (d, k) in enumerate(jobs):
        if k >= min(length, d):
            return tuple(tuple(range(min(d, length))) if j == i else ()
                         for j in range(len(jobs)))
    actions = [_actions(length, d, k) for d, k in jobs]
    order = sorted(range(len(jobs)), key=lambda i: len(actions[i]))

    @lru_cache(maxsize=None)
    def visit(depth, open_mask):
        if not open_mask:
            return ((),) * (len(jobs) - depth)
        if depth == len(jobs):
            return None
        if sum(max((a & open_mask).bit_count() for a, _ in actions[i])
               for i in order[depth:]) < open_mask.bit_count():
            return None
        masks = {}
        for a, residues in actions[order[depth]]:
            masks.setdefault(open_mask & ~a, residues)
        for remaining in sorted(masks, key=int.bit_count):
            rest = visit(depth + 1, remaining)
            if rest is not None:
                return (masks[remaining],) + rest
        return None

    path = visit(0, (1 << length) - 1)
    if path is None:
        return None
    out = [()] * len(jobs)
    for i, residues in zip(order, path):
        out[i] = residues
    return tuple(out)

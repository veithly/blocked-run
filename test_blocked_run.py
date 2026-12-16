import unittest
from itertools import combinations, product
from random import Random

from blocked_run import cover


def valid(n, jobs, solution):
    return (
        len(jobs) == len(solution)
        and all(len(set(rs)) == len(rs) <= k and all(0 <= r < d for r in rs)
                for (d, k), rs in zip(jobs, solution))
        and all(any(x % d in rs for (d, _), rs in zip(jobs, solution))
                for x in range(n))
    )


def brute(n, jobs):
    rows = [list(combinations(range(d), min(d, k))) for d, k in jobs]
    return any(valid(n, jobs, path) for path in product(*rows))


class CoverageTests(unittest.TestCase):
    def compare(self, n, jobs):
        out = cover(n, iter(jobs))
        self.assertEqual(out is not None, brute(n, jobs), (n, jobs))
        if out is not None:
            self.assertTrue(valid(n, jobs, out), (n, jobs, out))

    def test_exhaustive_two_rules(self):
        pairs = [(d, k) for d in range(1, 6) for k in range(3)]
        for jobs in product(pairs, repeat=2):
            for n in range(9):
                self.compare(n, jobs)

    def test_random_three_rules(self):
        rng = Random(427)
        for _ in range(300):
            self.compare(rng.randrange(14), [(rng.randrange(1, 7), rng.randrange(3))
                                             for _ in range(3)])

    def test_empty_and_duplicate(self):
        self.assertEqual(cover(0, []), ())
        self.assertIsNone(cover(1, []))
        self.assertEqual(cover(0, [(9, 4)]), ((),))
        self.assertIsNone(cover(2, [(2, 0)]))
        self.assertTrue(valid(100, [(2, 1)] * 2, cover(100, [(2, 1)] * 2)))

    def test_very_large_period(self):
        jobs = [(10**30, 1), (2, 1)]
        self.assertTrue(valid(3, jobs, cover(3, jobs)))
        self.assertIsNone(cover(4, jobs))

    def test_bad_inputs(self):
        for n, jobs in ((-1, []), (2, [(0, 0)]), (0, [(3, -1)])):
            with self.assertRaises(ValueError):
                cover(n, jobs)
        for n, jobs in ((True, []), (4, [(1.5, 0)]), (5, [(5, False)])):
            with self.assertRaises(TypeError):
                cover(n, jobs)

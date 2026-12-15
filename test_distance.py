import unittest
from math import comb
from itertools import product

import numpy as np

from decoder import decode, exact, syndrome
from distance import profile, uniform_draws


class DistanceTests(unittest.TestCase):
    def test_uniform_matches_binomial_tail(self):
        for d in range(3, 12, 2):
            for p in (0.01, 0.12, 0.2):
                tail = sum(comb(d, k) * p**k * (1-p)**(d-k)
                           for k in range(d//2 + 1, d+1))
                np.testing.assert_allclose(exact([p]*d), [tail, tail], atol=0)

    def test_each_syndrome(self):
        draws = uniform_draws()
        for d in range(3, 12, 2):
            p = 0.12 * profile(draws, d, 0.75)
            s = np.array(list(product((0, 1), repeat=d-1)))
            a = decode(s, p)
            np.testing.assert_array_equal(syndrome(a), s)
            chosen = np.prod(np.where(a, p, 1-p), axis=1)
            other = np.prod(np.where(a, 1-p, p), axis=1)
            self.assertTrue(np.all(chosen >= other * (1 - 1e-12)))
            np.testing.assert_allclose(other.sum(), exact(p)[1])

    def test_shapes(self):
        draws = uniform_draws()
        for d in range(3, 12, 2):
            for cv in (0, 0.25, 0.5, 0.75, 0.9):
                q = profile(draws, d, cv)
                self.assertAlmostEqual(q.mean(), 1)
                self.assertAlmostEqual(q.std(), cv)
                self.assertTrue(np.all((q > 0) & (q < 2.5)))

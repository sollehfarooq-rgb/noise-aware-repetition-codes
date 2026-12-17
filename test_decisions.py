from itertools import product
import unittest

import numpy as np

from benchmark import END, UNIFORM
from calibration import errors
from decoder import decision_margin, decode, exact
from figure import reflect
from profiles import LENGTHS


class DecisionTests(unittest.TestCase):
    def test_equal_moments(self):
        a = UNIFORM + np.linspace(0, 1, 101)[:, None] * (END - UNIFORM)
        b = reflect(a)
        np.testing.assert_allclose(a.mean(axis=1), b.mean(axis=1))
        np.testing.assert_allclose(a.std(axis=1), b.std(axis=1), atol=1e-15)
        np.testing.assert_array_equal(decision_margin(a) > 0, np.arange(101) >= 77)
        self.assertTrue(np.all(decision_margin(b) < 0))
        for row in b:
            majority, aware = exact(row)
            self.assertAlmostEqual(majority, aware)
        np.testing.assert_allclose(exact(b[-1]), [.031844, .031844])

    def test_margin_against_every_syndrome(self):
        rng = np.random.default_rng(4711)
        for d in LENGTHS:
            syndromes = np.array(list(product((0, 1), repeat=d-1)))
            majority = decode(syndromes)
            for spread in (.005, .21):
                for p in rng.uniform(.23-spread, .23+spread, (20, d)):
                    # Direct products avoid using log odds to check log odds.
                    fewer = np.prod(np.where(majority, p, 1-p), axis=1)
                    more = np.prod(np.where(majority, 1-p, p), axis=1)
                    self.assertEqual(decision_margin(p) > 0, np.any(more > fewer))
                    np.testing.assert_array_equal(
                        np.any(decode(syndromes, p) != majority, axis=1), more > fewer)

    def test_tie_with_unequal_rates(self):
        # The odds are 24, 3 and 8. A rounding error in log(24) can tip the tie.
        tied = np.array([1/25, 1/4, 1/9])
        self.assertEqual(decision_margin(tied), 0)
        np.testing.assert_array_equal(decode([1, 0], tied), [1, 0, 0])
        # If we used the tied rates as the physical rates too, we would
        # get the same failure probability whichever correction we chose.
        estimates = tied + np.array([[0, 0, 0], [-1e-10, 0, 0], [1e-10, 0, 0]])
        np.testing.assert_allclose(errors(END, estimates), [.0329, .01, .0329])

    def test_margin_requires_positive_weights(self):
        for rates in ([.2, .3], [.2, 0, .2], [.1, .1, .5], [.1, .7, .2]):
            with self.assertRaises(ValueError):
                decision_margin(rates)

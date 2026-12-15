import unittest
from itertools import product
import numpy as np
from benchmark import END, UNIFORM
from decoder import decode, exact, syndrome


class TestBenchmark(unittest.TestCase):
    def test_uniform(self):
        for p in [0.01, 0.12, 0.2, 0.49]:
            np.testing.assert_allclose(exact([p]*3), [3*p**2 - 2*p**3]*2)

    def test_decisions(self):
        s = np.array([1, 0])
        np.testing.assert_array_equal(decode(s), [1, 0, 0])
        np.testing.assert_array_equal(decode(s, END), [0, 1, 1])
        np.testing.assert_allclose(exact(END), [0.0329, 0.01])

    def test_sweep_against_direct_pair_probabilities(self):
        for t in np.linspace(0, 1, 101):
            p = UNIFORM + t*(END - UNIFORM)
            self.assertAlmostEqual(p.mean(), 0.12)
            pairs = {}
            for e in product((0, 1), repeat=3):
                key = (e[0] ^ e[1], e[1] ^ e[2])
                pairs.setdefault(key, []).append(np.prod(np.where(e, p, 1-p)))
            a, b, c = p
            np.testing.assert_allclose(exact(p), [a*b + b*c + a*c - 2*a*b*c,
                                                 sum(map(min, pairs.values()))])

    def test_all_error_patterns(self):
        errors = np.array(list(product((0, 1), repeat=3)))
        s = syndrome(errors)
        for rates in (None, END):
            correction = decode(s, rates)
            np.testing.assert_array_equal(syndrome(correction), s)
            residual = errors ^ correction
            self.assertTrue(np.all(residual == residual[:, :1]))

    def test_invalid_input(self):
        for s in ([1], [0, 2], [0, 1, 0]):
            with self.assertRaises(ValueError):
                decode(s)
        with self.assertRaises(ValueError):
            exact([0.1, -0.1, 0.2], END)

    def test_wrong_calibration(self):
        np.testing.assert_allclose(exact(END, END[::-1]), [0.0329, 0.20])

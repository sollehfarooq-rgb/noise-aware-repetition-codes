import unittest

import numpy as np

from calibration import errors, pair_masses, summarise
from decoder import exact


class TestCalibration(unittest.TestCase):
    def test_against_syndrome_decoder(self):
        rng = np.random.default_rng(77)
        for d in range(3, 12, 2):
            p = rng.uniform(.001, .30, d)
            estimates = rng.uniform(.0001, .60, (10, d))
            estimates[0] = p
            expected = [exact(p, est)[1] for est in estimates]
            np.testing.assert_allclose(errors(p, estimates), expected, rtol=1e-11)
            self.assertEqual(np.argmin(expected), 0)
            fewer, more = pair_masses(p)
            self.assertAlmostEqual((fewer + more).sum(), 1)

    def test_reversal_and_tie(self):
        p = np.array([.01, .15, .20])
        estimates = np.array([p, p[::-1], [.5, .5, .5]])
        np.testing.assert_allclose(errors(p, estimates), [.01, .2, .0329])

    def test_uniform_noise_cannot_be_improved(self):
        p = np.full(5, .12)
        estimates = np.array([p, [.001, .2, .2, .2, .2]])
        rates = errors(p, estimates)
        self.assertAlmostEqual(rates[0], exact(p)[0])
        self.assertGreater(rates[1], rates[0])

    def test_summary_is_paired_by_profile(self):
        majority = np.array([.1, .2])
        rates = np.array([[.05, .15], [.1, .1]])
        row = summarise(3, .5, .5, majority, rates)
        np.testing.assert_allclose(row[5:], [1/3, 2/9, .75, .25])

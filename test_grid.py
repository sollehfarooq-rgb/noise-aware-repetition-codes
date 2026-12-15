import unittest
from fractions import Fraction
from math import comb

import numpy as np

from decoder import exact
from grid import COLUMNS, OUT, cell, exact_batch
from profiles import CVS, LENGTHS, MEANS, boundary_batch, feasible, sample


class GridTests(unittest.TestCase):
    def test_feasibility_in_exact_arithmetic(self):
        for d in LENGTHS:
            for i, m in enumerate(MEANS):
                s = 2*d*Fraction(49 + 449*i, 49000)
                k = int(s)
                for j, cv in enumerate(CVS):
                    upper = k + (s-k)**2
                    self.assertEqual(feasible(d, m, cv),
                                     s*s*(1+Fraction(j,20)**2)/d < upper)
        self.assertFalse(feasible(3, .1, 2.4))
        self.assertFalse(feasible(5, .1, 2.0))

    def test_rejection_is_bounded(self):
        with self.assertRaises(ValueError):
            sample(3, .45, 1., 10, np.random.default_rng(1))
        with self.assertRaises(RuntimeError):
            sample(11, MEANS[19], 1.25, 1000, np.random.default_rng(1), limit=4096)

    def test_both_sampling_routes_against_syndromes(self):
        rng = np.random.default_rng(447)
        for d in LENGTHS:
            for mean, cv in ((.12,.75), (.28,.6)):
                direct = sample(d, mean, cv, 4, rng)[0]
                projected = boundary_batch(rng, d, mean, cv, 50000)
                self.assertGreater(len(projected), 0)
                p = np.vstack((direct, projected[:4]))
                np.testing.assert_allclose(p.mean(1), mean)
                np.testing.assert_allclose(p.std(1)/mean, cv)
                self.assertTrue(((0 < p) & (p < .5)).all())
                np.testing.assert_allclose(exact_batch(p), [exact(q) for q in p],
                                           rtol=1e-10, atol=0)

    def test_table_integrity(self):
        for d in LENGTHS:
            data = np.genfromtxt(OUT/f"d{d}.csv", delimiter=",", names=True, dtype=None,
                                 encoding="utf-8")
            self.assertEqual(len(data), 2450)
            self.assertEqual(data.dtype.names, tuple(COLUMNS))
            np.testing.assert_allclose(data['mean'], np.repeat(MEANS, 49))
            np.testing.assert_allclose(data['cv'], np.tile(CVS, 50))
            possible = np.array([feasible(d,m,c) for m in MEANS for c in CVS])
            valid = data[possible]
            self.assertTrue(np.all(data['status'][~possible] == 'infeasible'))
            self.assertTrue(np.all(np.isnan(data['aware'][~possible])))
            self.assertTrue(np.all(valid['n'] == np.where(valid['cv']==0,1,1000)))
            self.assertTrue(np.all(valid['aware'] <= valid['majority']))
            self.assertTrue(np.all(valid['aware'] > 0))
            for m, row in zip(MEANS, data[::49]):
                tail = sum(comb(d,k)*m**k*(1-m)**(d-k) for k in range(d//2+1,d+1))
                np.testing.assert_allclose([row['majority'], row['aware']], tail, rtol=1e-10)
            for i,j in [(0, 1), (13,15), (49, 1)]:
                actual = cell((d,i,j))
                original = data[i*49+j]
                np.testing.assert_allclose(actual[7:], [original[k] for k in COLUMNS[7:]],
                                           rtol=1e-8, atol=1e-12)

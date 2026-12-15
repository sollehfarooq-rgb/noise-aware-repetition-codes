"""Compare exact logical error rates across synthetic noise profiles."""
import argparse
import csv
from pathlib import Path

import numpy as np

from decoder import exact
from distance_plot import plot


def uniform_draws(state=20261215):
    """Match the xorshift32 stream used in check.js."""
    mask = (1 << 32) - 1
    while True:
        state ^= (state << 13) & mask
        state ^= state >> 17
        state ^= (state << 5) & mask
        yield state / 2**32


def profile(draws, d, cv):
    """Fix the population CV while keeping all rates below 0.5 at 20% mean."""
    while True:
        a = [next(draws) for _ in range(d)]
        m = sum(a) / d
        sd = (sum((v - m)**2 for v in a) / d)**0.5
        if sd == 0:
            continue
        q = np.array([1 + cv * (v - m) / sd for v in a])
        if q.min() > 0 and q.max() < 2.5:
            return q


def shape_groups():
    """Replay exactly the same profiles for both experiments."""
    draws = uniform_draws()
    for d in (3, 5, 7, 9, 11):
        for cv in (0, 0.25, 0.5, 0.75, 0.9):
            n = 300 if cv else 1
            # Why draw a new profile just because we changed the mean?
            shapes = np.array([profile(draws, d, cv) for _ in range(n)])
            np.testing.assert_allclose(shapes.mean(axis=1), 1)
            np.testing.assert_allclose(shapes.std(axis=1), cv, atol=1e-12)
            yield d, cv, shapes


def sweep():
    for d, cv, shapes in shape_groups():
        n = len(shapes)
        for mean in (0.01, 0.05, 0.10, 0.12, 0.15, 0.20):
            a, b = np.array([exact(mean * q) for q in shapes]).T
            x, y = a.mean(), b.mean()
            ratio = y / x
            se = (b - ratio*a).std(ddof=1) / (x*np.sqrt(n)) if cv else 0
            yield d, cv, mean, x, y, 1-ratio, int((1-b/a > 1e-10).sum()), se


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", help="Optional independent CSV from check.js")
    args = parser.parse_args()
    rows = list(sweep())
    if args.reference:
        ref = np.loadtxt(args.reference, delimiter=",", skiprows=1)
        np.testing.assert_allclose(rows, ref, rtol=1e-9, atol=1e-13)
    Path("results").mkdir(exist_ok=True)
    with open("results/distance.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("d cv mean majority aware reduction improved se".split())
        writer.writerows(rows)
    plot(rows, "results/distance.png")

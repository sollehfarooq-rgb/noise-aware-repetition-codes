"""Relative calibration errors with the physical noise held fixed."""
import csv
from functools import lru_cache
from itertools import product
from pathlib import Path

import numpy as np

from calibration_plot import plot
from decoder import log_weights, tie_tolerance
from distance import shape_groups

MEAN = 0.12
DRAWS = 128
SEED = 20261216
BOUNDS = (*[i / 20 for i in range(20)], 0.99)
RESULTS = Path(__file__).resolve().parent / "results"


@lru_cache(None)
def pairs(d):
    """Represent each syndrome by the candidate with fewer flips."""
    return np.array([e for e in product((0, 1), repeat=d) if sum(e) < d/2])


def pair_masses(p):
    a = pairs(len(p))
    fewer = np.prod(np.where(a, p, 1-p), axis=1)
    more = np.prod(np.where(a, 1-p, p), axis=1)
    return fewer, more


def errors(p, estimates):
    """Exact failure rate for every calibration in a batch."""
    fewer, more = pair_masses(p)
    weights = log_weights(estimates)
    margin = weights @ (1 - 2*pairs(len(p))).T
    # If the decision changes, we now fail on the other member of the pair.
    switch = margin < -tie_tolerance(weights)[..., None]
    return more.sum() + switch @ (fewer - more)


def summarise(d, cv, bound, majority, rates):
    baseline = majority.mean()
    calibrated = rates.mean(axis=1)
    ratio = calibrated.mean() / baseline
    residual = calibrated - ratio * majority
    se = residual.std(ddof=1) / (baseline * np.sqrt(len(majority)))
    delta = rates - majority[:, None]
    tol = 1e-10 * majority[:, None]
    return (d, cv, bound, baseline, calibrated.mean(), 1-ratio, se,
            (delta < -tol).mean(), (delta > tol).mean())


def sweep():
    for d, cv, shapes in shape_groups():
        # The control has only one shape. Repeat it for independent calibration draws.
        p = MEAN * (shapes if cv else np.repeat(shapes, 300, axis=0))
        rng = np.random.default_rng([SEED, d, round(100*cv)])
        offsets = rng.uniform(-1, 1, (len(p), DRAWS, d))
        majority = np.array([pair_masses(row)[1].sum() for row in p])
        for bound in BOUNDS:
            estimates = p[:, None, :] * (1 + bound * offsets)
            rates = np.array([errors(row, est) for row, est in zip(p, estimates)])
            yield summarise(d, cv, bound, majority, rates)


if __name__ == "__main__":
    RESULTS.mkdir(exist_ok=True)
    rows = list(sweep())
    with (RESULTS / "calibration.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow("d cv bound majority aware reduction se better worse".split())
        writer.writerows(rows)
    plot(rows, RESULTS / "calibration.png")

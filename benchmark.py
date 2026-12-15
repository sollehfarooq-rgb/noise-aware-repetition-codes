"""Single-round X errors with ideal adjacent ZZ checks."""
import csv
from pathlib import Path

import numpy as np

from decoder import exact, failures

ROOT = Path(__file__).resolve().parent / 'results'
UNIFORM = np.full(3, 0.12)
END = np.array([0.01, 0.15, 0.20])
SHOTS = 200_000
SEED = 20261215


def wilson(k, n):
    """Estimate and two-sided 95% Wilson limits for one failure count."""
    z = 1.95996398454
    f = k / n
    center = (k + z*z/2) / (n + z*z)
    half = z * np.sqrt(k*(1-f) + z*z/4) / (n + z*z)
    return f, center-half, center+half


def main():
    ROOT.mkdir(exist_ok=True)
    rng = np.random.default_rng(SEED)
    with (ROOT / 'sweep.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['t', 'p1', 'p2', 'p3', 'cv', 'majority', 'aware'])
        for t in np.linspace(0, 1, 101):
            p = UNIFORM + t * (END - UNIFORM)
            writer.writerow([t, *p, p.std()/p.mean(), *exact(p)])

    with (ROOT / 'validation.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['t', 'decoder', 'exact', 'shots', 'failures', 'estimate',
                         'wilson_low', 'wilson_high'])
        for t in (0, 0.5, 1):
            p = UNIFORM + t * (END - UNIFORM)
            # Both decoders get the exact same errors. No point sampling twice.
            errors = (rng.random((SHOTS, 3)) < p).astype(int)
            for name, truth, flag in zip(('majority', 'aware'), exact(p), failures(errors, p)):
                k = int(flag.sum())
                writer.writerow([t, name, truth, SHOTS, k, *wilson(k, SHOTS)])
    from figure import plot
    plot(ROOT)


if __name__ == '__main__':
    main()

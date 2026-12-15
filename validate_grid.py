"""Supplementary checks independent of the grid's random streams."""
import numpy as np

from benchmark import wilson
from decoder import exact, failures
from grid import COLUMNS, OUT, exact_batch, statistics, write
from profiles import LENGTHS, normal_batch, boundary_batch, sample

SEED = 20261217


def convergence():
    for d in LENGTHS:
        for m, cv in ((.05, .5), (.12, .75), (.2, .9)):
            rng = np.random.default_rng([SEED, d, round(100*m)])
            p, _, _ = sample(d, m, cv, 10_000, rng)
            values = exact_batch(p)
            for n in (100, 300, 1000, 5000, 10000):
                yield [d, m, cv, n, *statistics(values[:n])]


def trials(shots=1_000_000):
    for d in LENGTHS:
        for m, cv in ((.12, .75), (.25, .5)):
            rng = np.random.default_rng([SEED, 1, d, round(100*m)])
            p = sample(d, m, cv, 1, rng)[0][0]
            counts = np.zeros(2, dtype=int)
            for start in range(0, shots, 25000):
                n = min(shots-start, 25000)
                e = (rng.random((n, d)) < p).astype(int)
                counts += np.sum(failures(e, p), axis=1)
            for rule, truth, k in zip(("majority", "aware"), exact(p), counts):
                yield [d, m, cv, rule, shots, k, truth, *wilson(int(k), shots),
                       " ".join(map(str, p.tolist()))]


def ks(a, b):
    x = np.sort(np.r_[a, b])
    fa = np.searchsorted(np.sort(a), x, side="right") / len(a)
    fb = np.searchsorted(np.sort(b), x, side="right") / len(b)
    return np.max(abs(fa-fb))


def sampler_check(n=5000):
    # Compare order statistics, not the first two moments fixed by construction.
    for d, m, cv in [(3,.1,1.2), (3,.38,.32), (5,.15,.9), (5,.35,.45),
                     (7,.12,.95), (9,.16,.88), (11,.12,.9), (11,.18,.85)]:
        groups = []
        for index, draw in enumerate((normal_batch, boundary_batch)):
            rng = np.random.default_rng([SEED, 2, d, round(100*m), index])
            blocks = []
            found = 0
            for _ in range(2000):
                batch = draw(rng, d, m, cv, 16384)
                blocks.append(batch)
                found += len(batch)
                if found >= n:
                    break
            if found < n:
                raise RuntimeError((d, m, cv, index, found))
            p = np.vstack(blocks)[:n]
            np.testing.assert_allclose(p.mean(axis=1), m, atol=1e-12)
            np.testing.assert_allclose(p.std(axis=1)/m, cv, atol=1e-10)
            assert np.all((p > 0) & (p < .5))
            groups.append([p.min(axis=1), p.max(axis=1), exact_batch(p)[:, 1]])
        yield [d, m, cv, n, *[ks(a,b) for a,b in zip(*groups)]]


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    write(OUT/"samplers.csv", "d mean cv n ks_min ks_max ks_aware".split(), sampler_check())
    write(OUT/"convergence.csv", ["d","mean","cv","n", *COLUMNS[7:]], convergence())
    write(OUT/"trials.csv", "d mean cv decoder shots failures exact estimate low high p".split(), trials())

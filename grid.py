"""Exact average logical error on a fixed mean and population CV grid."""
import argparse
import csv
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import numpy as np

from profiles import CVS, LENGTHS, MEANS, SEED, feasible, sample

OUT = Path("results/grid")
COLUMNS = ("d mean cv status n direct projected majority aware absolute relative "
           "avg_gain median_gain sd_gain p10_gain p90_gain improved se").split()


@lru_cache(None)
def heavy(d):
    return np.array([i.bit_count() > d//2 for i in range(1 << d)])


def exact_batch(profiles):
    """Split each pattern into the two possibilities for the next qubit."""
    result = []
    for start in range(0, len(profiles), 128):
        block = profiles[start:start+128]
        mass = np.ones((len(block), 1))
        for p in block.T:
            mass = np.hstack((mass*(1-p[:, None]), mass*p[:, None]))
        # Reversing the array pairs each bit string with its complement.
        middle = mass.shape[1] // 2
        aware = np.minimum(mass[:, :middle], mass[:, :middle-1:-1]).sum(axis=1)
        majority = mass[:, heavy(block.shape[1])].sum(axis=1)
        result.append(np.column_stack((majority, aware)))
    return np.vstack(result)


def statistics(values):
    a, b = values.T
    if not (np.all(a > 0) and np.all(b > 0) and np.all(b <= a*(1+1e-12))):
        raise ArithmeticError("Invalid logical error rate")
    # Ignore machine roundoff when both rules make the same decisions.
    b = np.where(abs(a-b) <= a*1e-13, a, b)
    gain = 1-b/a
    ratio = b.mean()/a.mean()
    se = (b-ratio*a).std(ddof=1)/(a.mean()*np.sqrt(len(a))) if len(a)>1 else 0.
    return [a.mean(), b.mean(), (a-b).mean(), 1-ratio, gain.mean(),
            np.median(gain), gain.std(ddof=1) if len(a)>1 else 0.,
            *np.percentile(gain, [10,90]), (gain>1e-10).mean(), se]


def cell(key):
    d, i, j = key
    m, c = MEANS[i], CVS[j]
    if not feasible(d, m, c):
        return [d, m, c, "infeasible", 0, 0, 0] + [""]*11
    n = 1000 if j else 1
    rng = np.random.default_rng([SEED, d, i, j])
    profiles, direct, projected = sample(d, m, c, n, rng)
    return [d, m, c, "sampled" if j else "uniform", n, direct, projected,
            *statistics(exact_batch(profiles))]


def write(path, header, rows):
    with path.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        for row in rows:
            writer.writerow([format(x, ".12g") if isinstance(x, float) else x for x in row])


def main(workers):
    OUT.mkdir(exist_ok=True, parents=True)
    keys = [(d,i,j) for d in LENGTHS for i in range(len(MEANS)) for j in range(len(CVS))]
    # Mix the lengths so the most expensive edge cases don't all run last.
    np.random.default_rng(42).shuffle(keys)
    rows = []
    with Pool(workers) as pool:
        for row in pool.imap_unordered(cell, keys, chunksize=4):
            rows.append(row)
            if len(rows)%500 == 0:
                print(len(rows), "of", len(keys), flush=True)
    for d in LENGTHS:
        write(OUT/f"d{d}.csv", COLUMNS, sorted(r for r in rows if r[0]==d))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    main(parser.parse_args().workers)

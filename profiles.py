"""Sample a centred Gaussian direction conditional on 0 < p_i < 1/2."""
import math
import numpy as np

LENGTHS = (3, 5, 7, 9, 11)
MEANS = np.linspace(.001, .45, 50)
CVS = np.arange(49) / 20
SEED = 20261215


def feasible(d, mean, cv):
    s = 2 * d * mean
    k = math.floor(s)
    return k + (s-k)**2 > s*s*(1+cv**2)/d + 1e-13


def normal_batch(rng, d, mean, cv, size):
    a = rng.standard_normal((size, d))
    a -= a.mean(axis=1, keepdims=True)
    a *= mean * cv / np.sqrt((a*a).mean(axis=1, keepdims=True))
    a += mean
    return a[(a.min(axis=1) > 0) & (a.max(axis=1) < .5)]


def simplex(rng, size, n):
    # Sorting uniforms gives the spacings of a uniform simplex point.
    u = rng.random((size, n))
    u.sort(axis=1)
    return np.diff(u, axis=1, prepend=0.)


def sectors(d, s, q):
    """Enclose projections of the two disjoint sectors described in docs/grid.md."""
    k = math.floor(s)
    r = s-k
    l = d-k-1
    excess = k+r*r-q
    cap = s-q
    low = min(cap, excess/r) if r else cap
    high = min(cap, excess/(1-r))
    # The sum of squared displacements is at most twice max(L,H)^2.
    cost = min(excess, excess/2 + max(low, high)**2)
    if r:
        low = min(low, cost/r)
    high = min(high, cost/(1-r))
    for side, a, b in [('min', l-1, k), ('max', l, k-1)]:
        if min(a,b) < 0:
            continue
        # If the lower endpoint is farther, the pivot is at least max(x)/2.
        # Apply the reflected argument for the upper endpoint.
        if side == 'min':
            low_cap = min(low, cap - (1-r)*q/(2*s))
            high_cap = high
        else:
            low_cap = low
            high_cap = min(high, cap - r*(d-2*s+q)/(2*(d-s)))
        if low_cap <= 0 or high_cap <= 0:
            continue
        # Project away the middle order statistic and the farther endpoint.
        volume = low_cap**a * high_cap**b / (math.factorial(a)*math.factorial(b))
        weighted = math.inf
        if r and a and b:
            weighted = (cost/r)**a * (cost/(1-r))**b / math.factorial(d-2)
        # a low and b high labels can each be exchanged freely.
        weight = min(volume, weighted) * math.comb(d-2, a)
        yield side, a, b, low_cap, high_cap, cost, weighted < volume, weight


def boundary_batch(rng, d, mean, cv, size):
    s = 2*d*mean
    q = s*s*(1+cv*cv)/d
    sigma = 2*mean*cv
    choices = list(sectors(d, s, q))
    weights = np.array([c[-1] for c in choices])
    counts = rng.multinomial(size, weights/weights.sum())
    accepted = []
    r = s % 1
    for count, (side, a, b, low, high, cost, joint, _) in zip(counts, choices):
        if not count:
            continue
        if joint:
            u = simplex(rng, count, d-2)
            x, y = u[:, :a]*(cost/r), u[:, a:]*(cost/(1-r))
        else:
            x = simplex(rng, count, a)*low
            y = simplex(rng, count, b)*high
        # Remaining two values are determined by their sum and sum of squares.
        other = np.hstack((x, 1-y))
        total = s-other.sum(axis=1)
        gap = np.sqrt(np.maximum(0, 2*(q-(other*other).sum(axis=1))-total**2))
        left, right = (total-gap)/2, (total+gap)/2
        lo = x.min(axis=1, initial=1.)
        hi = 1-y.min(axis=1, initial=1.)
        valid = (left > 0) & (right < 1) & (gap >= sigma)
        if side == 'min':
            valid &= (lo >= left) & (x.max(axis=1, initial=0.) <= right)
            if b:
                valid &= (1-y.max(axis=1) >= right) & (gap >= hi-right)
        else:
            valid &= (hi <= right) & (1-y.max(axis=1, initial=0.) >= left)
            if a:
                valid &= (x.max(axis=1) <= left) & (gap > left-lo)
        valid &= rng.random(count)*gap < sigma
        accepted.append(np.column_stack((other[valid], left[valid], right[valid])))
    sample = np.vstack(accepted)
    # Randomise the sector order before truncating the final batch.
    rng.shuffle(sample)
    return rng.permuted(sample, axis=1)/2


def sample(d, mean, cv, n, rng, limit=50_000_000):
    if not feasible(d, mean, cv):
        raise ValueError("No profile in the open physical interval")
    if cv == 0:
        return np.full((n, d), mean), 0, 0
    first = normal_batch(rng, d, mean, cv, 4096)
    chunks = [first]
    found = len(first)
    direct = 4096
    projected = 0
    use_normal = found >= 64
    while found < n:
        tried = direct if use_normal else projected
        rate = (found/direct if use_normal else
                (found-len(first))/projected if projected else .1)
        size = min(32768, max(1024, int(1.1*(n-found)/max(rate, .0001))))
        if tried+size > limit:
            raise RuntimeError((d, mean, cv, found, tried))
        if use_normal:
            new = normal_batch(rng, d, mean, cv, size)
            direct += size
        else:
            new = boundary_batch(rng, d, mean, cv, size)
            projected += size
        chunks.append(new)
        found += len(new)
    p = np.vstack(chunks)[:n]
    if not ((p>0).all() and (p<.5).all()
            and np.max(abs(p.mean(axis=1)-mean)) < 1e-12
            and np.max(abs(p.std(axis=1)/mean-cv)) < 1e-10):
        raise ArithmeticError("Invalid sample")
    return p, direct, projected

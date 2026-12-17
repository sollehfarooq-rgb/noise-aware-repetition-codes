"""Ideal adjacent ZZ checks and two correction rules for odd repetition codes."""
from itertools import product

import numpy as np


def syndrome(errors):
    """Return one bit per adjacent pair. A 1 means their parities changed."""
    errors = np.asarray(errors)
    return errors[..., :-1] ^ errors[..., 1:]


def log_weights(p):
    """Log odds in a form that also works for very small probabilities."""
    return np.log1p(-p) - np.log(p)


def tie_tolerance(weights):
    # Two ways of adding the same log odds can differ by a few ulps.
    scale = np.sum(np.abs(weights), axis=-1)
    return 8 * np.finfo(float).eps * weights.shape[-1] * scale


def decision_margin(rates):
    """Largest cost of a majority correction minus its complement's cost.

    Positive means at least one syndrome benefits from knowing the rates.
    The final axis indexes qubits. The derivation requires positive weights.
    """
    p = np.asarray(rates, dtype=float)
    if (p.ndim == 0 or p.shape[-1] < 3 or p.shape[-1] % 2 == 0
            or not np.all((0 < p) & (p < .5))):
        raise ValueError("Expected odd d >= 3 with physical rates in (0, 0.5)")
    w = np.sort(log_weights(p), axis=-1)
    k = p.shape[-1] // 2
    margin = w[..., -k:].sum(axis=-1) - w[..., :-k].sum(axis=-1)
    return np.where(np.abs(margin) <= tie_tolerance(w), 0., margin)


def decode(s, rates=None):
    """Choose a correction from a syndrome or batch of syndromes."""
    s = np.asarray(s)
    if s.ndim == 0 or s.shape[-1] < 2 or s.shape[-1] % 2:
        raise ValueError("Expected d-1 checks for odd d >= 3")
    if not np.isin(s, [0, 1]).all():
        raise ValueError("Syndrome bits must be 0 or 1")

    # Say the first qubit didn't flip. What does that imply for the rest?
    d = s.shape[-1] + 1
    candidate = np.zeros((*s.shape[:-1], d), dtype=int)
    for i in range(d - 1):
        candidate[..., i+1] = candidate[..., i] ^ s[..., i].astype(int)

    # If we got the first bit wrong, every other bit changes as well.
    fewer_flips = candidate.sum(axis=-1) <= d // 2
    majority = np.where(fewer_flips[..., None], candidate, 1 - candidate)
    if rates is None:
        return majority

    p = np.asarray(rates, dtype=float)
    # A bad calibration can put the estimated rate above 50%.
    if p.shape != (d,) or not np.all((0 < p) & (p < 1)):
        raise ValueError("Supply one rate strictly between 0 and 1 per qubit")

    weights = log_weights(p)
    other = 1 - majority
    switch = (majority - other) @ weights > tie_tolerance(weights)
    return np.where(switch[..., None], other, majority)


def failures(errors, calibration):
    """Return one failure mask per decoder, in majority then likelihood order."""
    s = syndrome(errors)
    corrections = (decode(s), decode(s, calibration))
    return [np.any(correction != errors, axis=-1) for correction in corrections]


def exact(p, calibration=None):
    """Sum probability mass over the errors each decoder gets wrong."""
    p = np.asarray(p, dtype=float)
    if (p.ndim != 1 or len(p) < 3 or len(p) % 2 == 0
            or not np.all((0 < p) & (p < 0.5))):
        raise ValueError("Expected odd d >= 3 with physical rates in (0, 0.5)")
    errors = np.array(list(product((0, 1), repeat=len(p))))
    mass = np.prod(np.where(errors, p, 1 - p), axis=1)

    # We can give the decoder the wrong rates without changing the actual noise.
    flags = failures(errors, p if calibration is None else calibration)
    return np.array([mass[failed].sum() for failed in flags])

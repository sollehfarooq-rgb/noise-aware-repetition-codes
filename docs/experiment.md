# Experiment log · 15 December 2026

## What changed?

Development started with a single three-qubit benchmark script. The next revision separated the decoder from the simulation and replaced the cumulative XOR with the bit-by-bit recurrence in the derivation. Both CSVs matched the original after that change. The outputs were then moved into results, with normalized CSV line endings and no PDF creation timestamp.

## Why hold the mean fixed?

If all three rates went up together, we'd be changing the average noise at the same time. Instead, start at (0.12, 0.12, 0.12) and add t times (−0.11, 0.03, 0.08). The increments sum to zero. The endpoint illustrates a decision reversal. It was chosen deliberately, so the 69.6% reduction doesn't estimate a typical improvement on hardware.

[The sweep](../results/sweep.csv) stores t from 0 to 1 in steps of 0.01, the three rates, population standard deviation divided by mean (cv), then both exact failure probabilities. The first sampled difference occurs at t = 0.77 (CV ≈ 0.516). At t = 0.76 both decoders still agree. This only brackets the crossover along this path.

## Why simulate if we can count all eight patterns?

Enumeration gives the answer directly. Sampling checks that generating independent errors and counting failures reproduces it. Both methods share the decoder, so the tests also compute exact answers separately using the majority polynomial and the smaller probability in each syndrome pair.

With NumPy's default_rng seeded once at 20261215, draw 200,000 rows of three independent uniforms per profile, in the order below. A bit flips when its draw is below its rate. Give both decoders the same rows.

| t | Majority failures | Likelihood failures | Majority estimate | Likelihood estimate |
|---|---:|---:|---:|---:|
| 0 | 7,968 | 7,968 | 3.984% | 3.984% |
| 0.5 | 7,637 | 7,637 | 3.8185% | 3.8185% |
| 1 | 6,601 | 2,021 | 3.3005% | 1.0105% |

[Validation data](../results/validation.csv) includes exact probabilities, counts, estimates and 95% [Wilson limits](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm). For k failures in n shots, set $f=k/n$ and $z=1.95996398454$. The interval is

$$
\frac{k+z^2/2 \pm z\sqrt{nf(1-f)+z^2/4}}{n+z^2}.
$$

The two estimates are paired. Subtracting their separate interval endpoints would ignore that pairing. The headline improvement comes directly from enumeration and has no Monte Carlo sampling uncertainty.

## What if the calibration is wrong?

Keep the true rates at (1%, 15%, 20%) and give the decoder (20%, 15%, 1%). It now trusts qubit 3 in every decision and fails whenever that qubit flips. The exact failure rate rises to 20%. This is one deliberately severe mismatch. It doesn't establish how sensitive the decoder is to small calibration errors.

Run this from the project root to reproduce that check.

```python
from decoder import exact

p = [0.01, 0.15, 0.20]
print(exact(p, calibration=p[::-1]))  # [0.0329 0.2]
```

## Matched comparison added on 17 December

The second panel of [the figure](../results/comparison.png) uses the rates $2\bar p-p_i$ calculated from each row of the original sweep. [figure.py](../figure.py) enumerates the eight error patterns again for these reflected rates. The dotted line in the first panel is a linear interpolation of the zero of the probability difference between patterns 011 and 100 in the two neighbouring rows. It applies only to this path. The [derivation](derivation.md) explains why there is no crossing in the second panel.

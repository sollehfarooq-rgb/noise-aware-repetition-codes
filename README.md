# Noise-aware decoding of repetition codes

How much does knowing the individual bit-flip rates help as the code gets longer? At a fixed 12% mean and coefficient of variation (CV) of 0.75, the relative reduction grew from 33.3% to 81.1% across the five lengths tested. The absolute drop in failure probability got smaller.

![Logical error rates and relative reductions by distance](results/distance.png)

| Bit-flip distance | Majority | Maximum likelihood | Relative reduction | Improved profiles |
|---|---:|---:|---:|---:|
| 3 | 3.0051% | 2.0047% | 33.3% | 177/300 |
| 5 | 0.9465% | 0.4434% | 53.2% | 294/300 |
| 7 | 0.3089% | 0.1105% | 64.2% | 300/300 |
| 9 | 0.1038% | 0.02677% | 74.2% | 300/300 |
| 11 | 0.03541% | 0.006709% | 81.1% | 300/300 |

Each row averages 300 synthetic profiles at that mean and CV. All checks are ideal and the likelihood decoder knows the independent flip rates. The [full sweep](results/distance.csv) covers six means and five CVs. See the [sampling method, uncertainty and validation](docs/distance.md).

## A three-qubit example

If the syndrome is consistent with either one flip or two, why would we ever correct two?

I wanted to see when that decision actually makes sense. I kept the average bit-flip probability at 12% and varied how much the three qubits differ from one another.

![Exact logical error rates along a fixed-mean path](results/comparison.png)

| Independent X error probabilities | Majority | Maximum likelihood |
|---|---:|---:|
| 12%, 12%, 12% | 3.9744% | 3.9744% |
| 6.5%, 13.5%, 16% | 3.7967% | 3.7967% |
| 1%, 15%, 20% | 3.2900% | 1.0000% |

The last row gives a **2.29 percentage point reduction** (69.6% relative). Compare within a row to isolate the decoder effect. Even majority changes across rows because the chance of multiple flips depends on the individual probabilities.

## Why the curves separate

One round of perfect Z₁Z₂ and Z₂Z₃ checks gives syndrome (e₁ XOR e₂, e₂ XOR e₃). Each syndrome has two complementary explanations. Choosing the wrong one leaves X₁X₂X₃, a logical X. Majority takes the explanation with fewer flips. Maximum likelihood minimizes the sum of log((1−pᵢ)/pᵢ) over flipped sites, obtained by taking the negative log of the independent pattern probability and dropping the common constant.

At the final profile only syndrome 10 changes the decision.

| Pattern | Probability | Chosen by |
|---|---:|---|
| 100 | 0.01 × 0.85 × 0.80 = 0.0068 | Majority |
| 011 | 0.99 × 0.15 × 0.20 = 0.0297 | Maximum likelihood |

The difference 0.0297 − 0.0068 explains the entire gain. At this point maximum likelihood always trusts qubit 1, so failure occurs exactly when that qubit flips.

## Reproduce

Tested with Python 3.12. Run from this directory in a fresh environment.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python benchmark.py
python distance.py
```

The distance script regenerates the table data and distance figure. The three-qubit script writes to [results](results/) and overwrites comparison.png, comparison.pdf and two CSV files. All probabilities in the CSVs are fractions.

- **sweep.csv** enumerates all eight patterns at 101 equally spaced interpolation values t from 0 to 1. Rates are (0.12, 0.12, 0.12) + t × (−0.11, 0.03, 0.08). CV uses population standard deviation.
- **validation.csv** checks t = 0, 0.5 and 1 with 200,000 shared trials per profile (NumPy seed 20261215). All six exact rates fall within their individual 95% Wilson intervals. These intervals describe sampling error for each decoder separately.

For equal rates, both fail on two or three flips, giving 3p²(1−p) + p³ = 3p² − 2p³. Tests also check the full sweep against independently grouped syndrome probabilities.

This synthetic example assumes known, independent rates. Reversing the calibration at the final profile raises the noise-aware failure rate to 20% (see test_wrong_calibration). The curve describes one path through profiles. CV alone does not determine the gain. Phase errors, noisy checks and hardware data are outside this experiment.

## Where to start

- [Derivation](docs/derivation.md) works through all four syndromes and the point where the curves separate.
- [Experiment log](docs/experiment.md) records the choices, simulation counts, checks and limitations.
- [decoder.py](decoder.py) reconstructs corrections and sums exact probabilities. [benchmark.py](benchmark.py) generates the data. [figure.py](figure.py) plots the exact sweep.
- [test_benchmark.py](test_benchmark.py) checks the implementation. The [GitHub workflow](.github/workflows/test.yml) runs the tests and compares both regenerated CSVs with the committed data.

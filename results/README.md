# Benchmark outputs

Run `python benchmark.py` from the project root to regenerate these files. Both CSVs use probabilities between 0 and 1.

- [sweep.csv](sweep.csv) gives exact logical error rates at 101 profiles.
- [validation.csv](validation.csv) gives the sampled counts and Wilson intervals for three profiles.
- [comparison.pdf](comparison.pdf) and [comparison.png](comparison.png) plot the exact rates.

Run `python distance.py` to regenerate [distance.csv](distance.csv) and [distance.png](distance.png). The [methods](../docs/distance.md) define the columns and uncertainty estimates.

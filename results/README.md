# Benchmark outputs


The [main grid and heatmaps](grid/README.md) use Gaussian-derived profiles. The following files cover the worked example and supplementary comparisons.
Run `python benchmark.py` from the project root to regenerate these files. Both CSVs use probabilities between 0 and 1.

- [sweep.csv](sweep.csv) gives exact logical error rates at 101 profiles.
- [validation.csv](validation.csv) gives the sampled counts and Wilson intervals for three profiles.
- [comparison.pdf](comparison.pdf) and [comparison.png](comparison.png) plot the exact rates.

Run `python distance.py` to regenerate [distance.csv](distance.csv) and [distance.png](distance.png). The [methods](../docs/distance.md) define the columns and uncertainty estimates.

Run `python calibration.py` to regenerate [calibration.csv](calibration.csv) and [calibration.png](calibration.png). The [analysis](../docs/calibration.md) explains the error model and the paired uncertainties.

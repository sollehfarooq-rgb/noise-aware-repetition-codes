# Full grid data

[Heatmaps](heatmaps.png) · [Methods](../../docs/grid.md) · [d = 3](d3.csv) · [d = 5](d5.csv) · [d = 7](d7.csv) · [d = 9](d9.csv) · [d = 11](d11.csv)

Each length has 2,450 rows ordered by increasing mean and then CV. The 12 significant digits in the files are for numerical comparisons and do not represent experimental precision. All rates, reductions and fractions are dimensionless. Multiply an absolute probability difference by 100 for percentage points.

| Columns | Meaning |
|---|---|
| d, mean, cv | Length, mean physical flip probability and population coefficient of variation |
| status, n | sampled (1,000), uniform (1) or infeasible (0). Blank metrics mean impossible, never zero gain. |
| direct, projected | Number of proposed draws including rejected candidates and unused batch tails, by sampling route |
| majority, aware | Means of the two exact logical error probabilities |
| absolute, relative | Mean absolute decrease A − B and relative decrease in the mean, 1 − mean(B)/mean(A) |
| avg_gain, median_gain, sd_gain | Mean, median and sample standard deviation of the individual relative decreases |
| p10_gain, p90_gain | Tenth and ninetieth percentiles of the individual relative decreases |
| improved | Fraction with a relative decrease above 1e-10 |
| se | Paired standard error of the relative decrease in the mean |

For identical profiles the SD and SE are reported as zero. Relative differences below 1e-13 are treated as arithmetic roundoff. The main tables contain summaries. The deterministic cell generator reproduces the underlying profiles from the cell indices.

- [convergence.csv](convergence.csv) uses the same metrics for nested samples. The [spread figure](spread.png) uses the 10,000-profile rows at a mean of 12% and CV of 0.75.
- [trials.csv](trials.csv) records physical probabilities in the space-separated p column, the decoder, shot count, failure count, exact rate, simulated estimate and pointwise 95% Wilson limits.
- [samplers.csv](samplers.csv) gives two-sample empirical CDF distances for the smallest and largest physical rates and the noise-aware logical error rate.

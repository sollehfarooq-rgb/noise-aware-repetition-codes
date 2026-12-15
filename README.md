# The effect of non-uniform bit-flip probabilities on the decoding of quantum repetition codes

In a three-qubit repetition code, a flip in the first qubit would give us the same syndrome as a simultaneous flip in the second and third qubits. As it is generally less likely for two qubits to flip than it is for one, it would seem reasonable to correct the first qubit. However, how likely would this be if the first qubit were considerably less prone to errors than either of the other two?

The purpose of this project was to determine how much of a difference knowing the individual error probabilities of the qubits would make in correcting these errors. This in turn raises a second question, which is how accurately we would have to determine these probabilities for such a method to be of any use.

## Background and theory

The two logical basis states of the three-qubit repetition code are $|000\rangle$ and $|111\rangle$. By measuring $Z_1Z_2$ and $Z_2Z_3$, we can determine whether the parity of either of the adjacent pairs has changed. This gives rise to four possible syndromes, each of which can be attributed to two different error patterns. Correcting the wrong one would effectively flip all three qubits, resulting in a logical bit flip.

Consider the case where the bit-flip probabilities of the first, second and third qubits are 1%, 15% and 20% respectively. Assuming that the errors occur independently, the two patterns that give rise to the syndrome 10 have the following probabilities.

| Error pattern | Probability of occurrence |
|---|---:|
| Only the first qubit flips | 0.01 × 0.85 × 0.80 = 0.0068 |
| Both the second and third qubits flip | 0.99 × 0.15 × 0.20 = 0.0297 |

As can be seen from the above example, the simultaneous occurrence of two errors is over four times as likely as the occurrence of the single error in question. Majority decoding would still correct the first qubit, whereas maximum-likelihood decoding would correct the second and third qubits. This is the only syndrome for which the two methods differ in this example, thus accounting for the entire decrease in the logical error rate from 3.29% to 1.00%.

![Comparison of the two decoders at a constant mean bit-flip probability](results/comparison.png)

The average probability of a bit flip was kept at 12% throughout the above comparison. An interesting observation is that even the logical error rate of the majority decoder decreases as we move towards the given example. Although the average probability was kept constant, the probability of two or more flips occurring was still subject to change. Hence, to determine the effect of the decoding method alone, both methods were applied to the same set of probabilities at each point.

The [derivation](docs/derivation.md) includes the syndrome table and the calculation of the likelihood weights. The [experiment log](docs/experiment.md) gives the exact and simulated results for the three-qubit code.

## Effect of varying the individual error probabilities

Two sets of qubits may have the same average probability of flipping, with the individual probabilities in one set being fairly similar to one another and those in the other varying considerably. In order to account for this difference, the coefficient of variation (CV) was used, which is the ratio of the population standard deviation of the probabilities to their mean.

The comparison was carried out for lengths of 3, 5, 7, 9 and 11 qubits, at 50 equally spaced mean error rates ranging from 0.1% to 45% and 49 values of CV ranging from 0 to 2.40 in increments of 0.05.

![Mean logical error reduction and proportion of profiles improved at each length](results/grid/heatmaps.png)

Of the 12,250 combinations considered, 6,316 were mathematically impossible with individual probabilities strictly between 0 and 50%. For instance, at a mean of 45%, there is very little room for an increase in the error probability of any one qubit to compensate for a considerable decrease in that of another. This accounts for the grey regions in the figures.

For the 5,684 feasible combinations with non-zero CV, 1,000 profiles each were generated, giving a total of **5,684,000 non-uniform profiles**. A further 250 combinations had identical probabilities across the qubits, for which only one profile each was required. Both decoders were evaluated on every possible error pattern for each profile.

The upper row of figures shows the relative decrease in the average logical error rate. The lower row shows how often there was an improvement at all. As can be seen particularly well for the longer codes, a change in the correction of even a very unlikely error pattern can result in an improvement. The fact that almost all the profiles showed an improvement therefore tells us very little about its magnitude.

The [full results](results/grid/README.md) include the absolute and relative decreases, median, standard deviation, percentiles and proportion of profiles improved. The [methodology](docs/grid.md) explains the restrictions on the probabilities and the two ways in which the same conditional Gaussian distribution was sampled.

## Effect of increasing the number of qubits

In order to compare these results with the initial three-qubit example, a separate calculation was carried out at a mean error rate of exactly 12% and a CV of 0.75. The following values were obtained using 10,000 profiles at each length as part of the [convergence study](results/grid/convergence.csv).

| Bit-flip distance | Majority decoding | Maximum-likelihood decoding | Relative decrease | Standard error of decrease |
|---|---:|---:|---:|---:|
| 3 | 3.0099% | 1.9196% | 36.22% | 0.36 percentage points |
| 5 | 0.9547% | 0.4832% | 49.38% | 0.23 percentage points |
| 7 | 0.3174% | 0.1226% | 61.37% | 0.19 percentage points |
| 9 | 0.1082% | 0.0326% | 69.86% | 0.16 percentage points |
| 11 | 0.03750% | 0.00871% | 76.77% | 0.13 percentage points |

Although the greatest percentage decrease in the above table was observed at a distance of 11, the actual difference between the two error rates was only 0.0288 percentage points, as opposed to 1.0902 percentage points at a distance of 3. This is due to the considerably lower logical error rate of the longer code to begin with.

An [earlier comparison](docs/distance.md) using 300 profiles derived from uniform draws gave an improvement of 81.05% at distance 11. In that comparison the same profiles were scaled to six different means, which in turn restricted the individual error rates to below 30% at a mean of 12%. The present study allows rates up to, but excluding, 50% at the same mean. Both the sampling distribution and the permissible profiles affect the result.

## Effect of inaccurate calibration

For this supplementary experiment I used the [earlier set of profiles](results/distance.csv) at a mean of 12%, so that the effect of inaccurate calibration could be compared directly with the original results.

So far, it has been assumed that the probability of each qubit flipping is known exactly. In order to see how much of the improvement could still be obtained if these probabilities were estimated incorrectly, the physical error rates were kept the same and only the values supplied to the decoder were varied.

For instance, if a qubit had a 10% probability of flipping and the maximum relative error in the estimate was set to 50%, the decoder would be supplied with a value drawn uniformly between 5% and 15%. This was done independently for each qubit, with 128 sets of estimates per profile at each of the 21 bounds considered.

![Effect of errors in the estimated probabilities at two different CVs](results/calibration.png)

The effect of inaccurate calibration can be seen particularly well by comparing the two graphs at a distance of 11. At a CV of 0.50, allowing an error of up to 80% in either direction still resulted in a 7.71% decrease in the average logical error rate. Increasing this bound to 90% resulted in an **11.67% increase** instead. At 85% the difference was smaller than one standard error, making it difficult to favour either method at this point.

At a CV of 0.75, however, even allowing an error of up to 99% resulted in a **43.84% decrease** on average. This did not hold for every individual calibration, as 12.62% of the combinations of profiles and estimates actually gave worse results than majority decoding.

Thus, the accuracy with which the individual error probabilities need to be determined depends in part on how much they differ from one another in the first place. The [calibration analysis](docs/calibration.md) gives the assumptions and limitations of this model along with the [results for all 525 cases](results/calibration.csv).

## Scope of the experiment

All physical probabilities used here are synthetic. The calculations assume independent bit flips and one round of ideal syndrome measurements. The distance refers to protection against bit flips, as a single phase error can still result in a logical phase flip. The calibration experiment considers independent errors in the estimated rates. Errors common to several qubits, time-dependent changes in the noise and faulty measurements have yet to be considered.

## Reproducing the results

Run the following commands from the root of the repository in a Python 3.12 environment.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python grid.py --workers 4
python grid_plot.py
python validate_grid.py
```

The grid calculation distributes cells across CPU processes. The number of workers can be changed without changing the random streams. The [grid tables](results/grid/README.md) and heatmaps are included in the repository. The tests read these tables and independently check feasibility, the uniform controls and selected cells.

The [Monte Carlo check](results/grid/trials.csv) uses one million trials for each of ten profiles. Nineteen of the twenty individual 95% Wilson intervals contained their respective exact probabilities. The [validation notes](docs/grid.md) include the case which fell outside its interval.

To reproduce the original three-qubit example, the uniform-derived comparison and its calibration experiment, run the following commands.

```sh
python benchmark.py
python distance.py
python calibration.py
```

An independent implementation of the uniform-derived comparison is also included. With Node.js installed, run the following in a UTF-8 shell.

```sh
node check.js > reference.csv
python distance.py --reference reference.csv
```

The [automated checks](.github/workflows/test.yml) verify the grid tables and selected cells, repeat the supplementary checks and regenerate the earlier comparisons. The entire grid can be regenerated locally with the commands above.

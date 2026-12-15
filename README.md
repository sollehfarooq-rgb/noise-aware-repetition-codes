# The effect of non-uniform bit-flip probabilities on the decoding of quantum repetition codes

In a three-qubit repetition code, a flip in the first qubit would give us the same syndrome as a simultaneous flip in the second and third qubits. As it is generally less likely for two qubits to flip than it is for one, it would seem reasonable to correct the first qubit. However, how likely would this be if the first qubit were considerably less prone to errors than either of the other two?

The purpose of this project was to determine how much of a difference knowing the individual error probabilities of the qubits would make in correcting these errors. This in turn raises a second question, which is how accurately we would have to determine these probabilities for such a method to be of any use.

## Background and theory

The two logical basis states of the three-qubit repetition code are $|000\\rangle$ and $|111\\rangle$. By measuring $Z_1Z_2$ and $Z_2Z_3$, we can determine whether the parity of either of the adjacent pairs has changed. This gives rise to four possible syndromes, each of which can be attributed to two different error patterns. Correcting the wrong one would effectively flip all three qubits, resulting in a logical bit flip.

Consider the case where the bit-flip probabilities of the first, second and third qubits are 1%, 15% and 20% respectively. Assuming that the errors occur independently, the two patterns that give rise to the syndrome 10 have the following probabilities.

| Error pattern | Probability of occurrence |
|---|---:|
| Only the first qubit flips | 0.01 × 0.85 × 0.80 = 0.0068 |
| Both the second and third qubits flip | 0.99 × 0.15 × 0.20 = 0.0297 |

As can be seen from the above example, the simultaneous occurrence of two errors is over four times as likely as the occurrence of the single error in question. Majority decoding would still correct the first qubit, whereas maximum-likelihood decoding would correct the second and third qubits. This is the only syndrome for which the two methods differ in this example, thus accounting for the entire decrease in the logical error rate from 3.29% to 1.00%.

![Comparison of the two decoders at a constant mean bit-flip probability](results/comparison.png)

The average probability of a bit flip was kept at 12% throughout the above comparison. An interesting observation is that even the logical error rate of the majority decoder decreases as we move towards the given example. Although the average probability was kept constant, the probability of two or more flips occurring was still subject to change. Hence, to determine the effect of the decoding method alone, both methods were applied to the same set of probabilities at each point.

The [derivation](docs/derivation.md) includes the syndrome table and the calculation of the likelihood weights. The [experiment log](docs/experiment.md) gives the exact and simulated results for the three-qubit code.

## Effect of increasing the number of qubits

In order to extend this comparison to larger codes, a measure of how much the error probabilities differed from one another was required. The coefficient of variation (CV) was used for this purpose, as it gives the ratio of the standard deviation of the individual probabilities to their mean.

For each of the five bit-flip distances, 300 profiles were generated at each non-zero CV. The same profiles were then scaled to six different mean error rates ranging from 1% to 20%. The following results were obtained at a mean of 12% and a CV of 0.75, with the decoder having access to the actual error probabilities.

| Distance | Majority decoding | Maximum-likelihood decoding | Relative decrease | Profiles showing a decrease |
|---|---:|---:|---:|---:|
| 3 | 3.0051% | 2.0047% | 33.3% | 177/300 |
| 5 | 0.9465% | 0.4434% | 53.2% | 294/300 |
| 7 | 0.3089% | 0.1105% | 64.2% | 300/300 |
| 9 | 0.1038% | 0.02677% | 74.2% | 300/300 |
| 11 | 0.03541% | 0.006709% | 81.1% | 300/300 |

![Logical error rates and the relative decrease at different coefficients of variation](results/distance.png)

Although the greatest percentage decrease was observed at a distance of 11 in the above table, the actual difference between the two error rates was only 0.0287 percentage points, as opposed to 1.0004 percentage points at a distance of 3. This is due to the considerably lower logical error rate of the longer code to begin with.

The [distance study](docs/distance.md) explains how the profiles were generated and how the uncertainties were calculated. The [complete results](results/distance.csv) include the uniform cases.

## Effect of inaccurate calibration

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
python benchmark.py
python distance.py
python calibration.py
```

The three scripts regenerate the [figures and data](results/README.md). The first also simulates 200,000 trials at each of three profiles. The other two enumerate all physical error patterns for each set of probabilities, with random sampling used to generate the profiles and the calibration errors.

An independent check of the distance study can be carried out with Node.js.

```sh
node check.js > reference.csv
python distance.py --reference reference.csv
```

The [automated checks](.github/workflows/test.yml) run the tests, repeat the calculations and compare them with the results included in this repository.

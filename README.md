# Noise-aware decoding of quantum repetition codes

How much would it help to know which of the qubits in a repetition code were more likely to flip?

I wanted to see how much of a difference this would make while keeping the average probability of a bit flip at 12%. Consider three qubits. If we decrease the probability for the first by 11 percentage points and increase it for the other two by 3 and 8 points respectively, we get the second row below. Reversing each of these changes gives us the third.

| Bit-flip probabilities | Logical error with majority decoding | Logical error with maximum likelihood |
|---|---:|---:|
| 12%, 12%, 12% | 3.9744% | 3.9744% |
| 1%, 15%, 20% | 3.2900% | 1.0000% |
| 23%, 9%, 4% | 3.1844% | 3.1844% |

The last two sets have the same mean and standard deviation. Knowing the individual probabilities makes a considerable difference in one case and none at all in the other.

![The two decoders separate at a CV of about 0.514 along the first path and agree throughout the second.](results/comparison.png)

## Why correct two errors when one would explain the measurement?

The logical basis states are $|000\rangle$ and $|111\rangle$. Suppose we measure $Z_1Z_2$ and $Z_2Z_3$ and find that the parity of the first pair of qubits has changed while that of the second has remained the same. Either the first qubit flipped, or both the second and third did. For the rates in the second row, the probabilities of these two events are

$$
P(100)=0.01(0.85)(0.80)=0.0068,
$$

$$
P(011)=0.99(0.15)(0.20)=0.0297.
$$

Majority decoding corrects the first qubit. Maximum likelihood corrects the second and third. This is the only syndrome for which the corrections differ, so subtracting the two probabilities accounts for the entire **2.29 percentage point** decrease in logical error.

There is a cost to doing this. If the first qubit really was the only one to flip, the likelihood decoder now gets it wrong. We have given up the guarantee of correcting every single bit flip in order to make fewer mistakes on average.

The [derivation](docs/derivation.md) includes the syndrome table and a way to tell whether the two decoders can differ at any odd code length.

## How often does the correction change enough to matter?

I used the coefficient of variation (CV), the population standard deviation of the flip probabilities divided by their mean, to compare sets of qubits at different mean error rates. I evaluated both decoders on the same set of probabilities each time, although only the maximum-likelihood decoder used them to decide which qubits to correct. I calculated the logical error rate by summing the probabilities of all the error patterns each decoder got wrong.

![Relative decrease in mean logical error and fraction of profiles improved for lengths 3 through 11. Hatching marks impossible combinations.](results/grid/heatmaps.png)

For instance, at 11 qubits, a mean flip probability of approximately 12.01% and a CV of 0.25, knowing the rates helped in 990 of the 1,000 cases. The average logical error probability went from 0.07497% to 0.07401%. That amounts to a relative decrease of only **1.28%**. Changing the correction for a syndrome that hardly ever occurs makes very little difference.

The [full grid](results/grid/README.md) covers 5,684,000 nonuniform profiles and 250 uniform controls. The [sampling notes](docs/grid.md) explain the hatched regions. In a separate [comparison at exactly 12%](results/grid/spread.png) and a CV of 0.75, the relative reduction rose from 36.22% at three qubits to 76.77% at eleven. The absolute decrease fell from 1.0902 to 0.0288 percentage points, as the longer code already had a much lower error rate to begin with.

## How accurately would we need to know the rates?

For this part I kept the physical probabilities fixed at a mean of 12% and varied the estimates given to the decoder. For example, with a relative error bound of 50%, a qubit with a 10% chance of flipping could be assigned any value between 5% and 15%, drawn uniformly.

![Effect of inaccurate estimates at CV 0.50 and 0.75. Error bars indicate one paired standard error.](results/calibration.png)

At 11 qubits and a CV of 0.50, an error bound of 80% still gave a 7.71% reduction in mean logical error. At 90%, the error was **11.67% higher** than with majority decoding. At 85% the difference was smaller than one standard error.

This [calibration experiment](docs/calibration.md) used the [earlier sample of 300 profiles per nonzero CV and length](docs/distance.md). The crossover depends on the profiles and the assumed distribution of estimation errors.

## Assumptions and limitations

Going back to the first example, how would we know whether the parity of the first pair of qubits had actually changed or whether we had simply measured it incorrectly? Had none of the qubits flipped and the first measurement alone been wrong, we would have obtained the very same syndrome. For all five code lengths I assumed that every parity measurement was correct.

I considered a single round of independent bit flips. I did not simulate the circuit used to measure the parities, so errors in the gates, crosstalk and leakage were left out. The distance quoted here refers only to bit flips, as a single phase flip can still cause a logical error.

The 76.77% decrease at 11 qubits depends on how the probabilities were chosen. In fact, keeping the mean at 12% and the CV at 0.75, I obtained [81.05% in the earlier comparison](docs/distance.md). Both the way the probabilities were generated and the upper limit imposed on each of them differed. Even though every possible error pattern was accounted for, the averages are still estimates based on a finite sample of synthetic profiles. Neither figure tells us how much of an improvement we would see on a particular device.

For the main comparison I assumed that the individual probabilities were known exactly. In the calibration experiment I varied the estimates independently, keeping the actual probabilities fixed. This leaves out any drift in the rates, a bias common to several qubits and the question of how many measurements we would need to estimate each rate.

I stopped at 11 qubits as each additional qubit doubles the number of error patterns to be considered. This concerns the calculation of the logical error rate. I did not measure the time or memory required to decode a syndrome. These results do not establish a fault-tolerance threshold. I have not extrapolated the results to longer repetition codes or to surface codes.

## Reproducing the figures

From the repository root with Python 3.12, run

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python render.py
```

The tables are included. See the [reproduction instructions](results/README.md) to regenerate them, repeat the Monte Carlo checks or export the plots as PDFs.

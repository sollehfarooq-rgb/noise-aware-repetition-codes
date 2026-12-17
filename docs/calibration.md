# Effect of inaccurate calibration on logical error

Given a physical profile, how much error can we introduce into the estimates before the decoder would have been better off simply correcting the fewest flips?

## Physical rates and estimated rates

The [distance experiment](distance.md) assumes we know the true bit-flip probability of each qubit. Here the physical rates are kept fixed at a mean of 12% and only the rates supplied to the decoder are varied. The true profiles are the very same ones used in that experiment, including their ordering.

For each qubit draw an independent $U_i$ uniformly between −1 and 1. For a given bound $b$, supply the decoder with

$$
\hat p_i=p_i(1+bU_i).
$$

For instance, with $b=0.50$, a qubit with a 10% flip probability can be assigned any value between 5% and 15%. The standard deviation of the relative error is $b/\sqrt{3}$. The mean of the estimates is correct in expectation but can differ from 12% for an individual calibration. We do not rescale the estimates.

The bounds run from 0 to 0.95 in steps of 0.05, followed by 0.99. Each profile has 128 independent calibration vectors. Reusing the same vectors across bounds allows us to examine the effect of increasing the error along the same directions. The generator is NumPy default_rng seeded with [20261216, d, round(100 CV)] for each group. The 300 profile groups per cell are independent. For CV zero we use 300 independent batches of estimates for the same uniform profile.

These are relative errors. With true rates below 0.30, estimates remain strictly between 0 and 0.597. Some severely overestimated rates therefore exceed 0.5. We retain these estimates as supplied. This gives the decoder a negative weight for the corresponding qubit. A decoder that clips or regularises estimates would constitute a different experiment.

## Calculating the logical error

Let $a$ denote the lower-weight member of a complementary pair, and let $A=P_p(a)$ and $B=P_p(1-a)$ be the two true pattern probabilities. The difference in estimated costs between the higher- and lower-weight candidates is

$$
M=\sum_i(1-2a_i)\log\frac{1-\hat p_i}{\hat p_i}.
$$

Majority fails on the second pattern, with contribution $B$. For negative $M$ the decoder selects the second pattern and fails on the first. The code retains majority for ties within the [numerical tolerance](derivation.md). Summing over all pairs gives

$$
P_L(p,\hat p)=\sum_a \left[B+(A-B)\mathbf{1}_{M<0}\right].
$$

When the calibration is exact, each contribution equals the smaller of the two probabilities. This provides a lower bound on the failure rate of any decoder using the same syndrome. Every conditional error rate is enumerated exactly. Only the profiles and calibrations are sampled.

## Interpreting the results

[calibration.csv](../results/calibration.csv) contains 525 rows covering five distances, five CVs and 21 bounds. Each row includes 38,400 profile and calibration combinations. Rows at different bounds are dependent. At zero the 128 estimates per profile coincide.

- **d, cv, bound** give the bit-flip distance, population CV of the physical rates and maximum relative estimation error.
- **majority, aware** give average logical error probabilities. All probabilities and changes are fractions.
- **reduction** equals one minus the ratio of these averages. A negative value means that the estimated rates increased the average logical error compared with majority.
- **better, worse** count the fractions of combinations that lower or raise the logical error relative to majority by more than one part in ten billion. The remaining fraction ties within that tolerance.
- **se** is the paired standard error of the reduction. Average the 128 calibrated failure rates within profile $j$ to get $Y_j$, and write its majority rate as $X_j$. For $r=\bar Y/\bar X$, divide the sample standard deviation of $Y_j-rX_j$ by $\sqrt{300}\,\bar X$. This keeps calibrations sharing a profile together.

For distance 11 and CV 0.50 the reductions at bounds 0.80, 0.85 and 0.90 were 7.71%, −0.52% and −11.67%. The standard errors were 1.24, 1.34 and 1.47 percentage points respectively. The middle estimate is consistent with a tie. These results suggest a crossover between 0.80 and 0.90 under this model. They do not locate an exact threshold.

At the same distance and CV 0.75, the average improvement at 0.99 was 43.84%, although 12.62% of the individual combinations performed worse. A frequency of improvement alone would overlook the sizes of the gains and losses.

## Checks and limitations

Run `python -m unittest -v` and `python calibration.py`. The tests compare the batched computation against the direct syndrome decoder at every distance, including estimates above 0.5. They also check a calibration reversal, an exact tie, uniform noise and a hand-calculated paired standard error. The workflow checks every output row and matches all 25 zero-bound controls against the corresponding distance results.

This one-round model does not include correlated calibration errors, a common bias, calibration shot counts, drift, faulty checks or phase errors. The numerical results apply to the specified synthetic ensembles.

In the [figure](../results/calibration.png) the bars give one paired standard error at each bound. The lines connect the computed points. To compare adjacent bounds formally one would also need to account for the shared random offsets.

# Supplementary comparison using uniform-derived profiles

The [full grid](grid.md) uses Gaussian-derived profiles. This earlier comparison keeps the profile shapes fixed across means and supplies the calibration study.

For odd length $d$, the adjacent checks give $d-1$ bits. Fixing the first error bit determines the rest by XOR. The other choice complements the entire string. This leaves exactly two candidates for each of $2^{d-1}$ syndromes. See the [three-qubit derivation](derivation.md) for an example.

For each pair, majority corrects the lower-weight candidate. Maximum likelihood corrects the more probable candidate. Each decoder fails on the member it did not select. Summing the smaller probability in each pair gives the exact noise-aware logical failure rate under independent flips and perfect checks. This result assumes the decoder knows the true probabilities.

## Controlling the noise

I wanted to vary the mean without accidentally changing which qubits were reliable. For each odd length from 3 to 11 and each nonzero coefficient of variation (CV) in 0.25, 0.50, 0.75 and 0.90, the script draws 300 independent shapes.

1. Draw a vector of independent uniform values with xorshift32, seed 20261215. Subtract its mean and divide by its population standard deviation to obtain $z$.
2. Set $q_i=1+\mathrm{CV}\,z_i$. Redraw the entire vector unless every entry is strictly between 0 and 2.5. Even at the highest mean this keeps every rate below 0.5.
3. Reuse the shape at mean rates of 1%, 5%, 10%, 12%, 15% and 20% by setting $p_i=\bar p q_i$. This gives exactly the target mean and population CV up to rounding.

There are 6,000 random shapes and 36,000 heterogeneous evaluations. One uniform shape per distance adds 30 controls and consumes one draw vector per distance. The same shapes recur across means, so those results are paired. Lengths and CV groups use separate draws. The acceptance condition changes the distribution of feasible shapes. These synthetic profiles do not estimate the distribution on any device.

## Reading the CSV

For each profile let $A$ and $B$ be the exact majority and likelihood failure probabilities. Each row reports d, CV, mean rate, the two sample averages, relative reduction $1-\bar B/\bar A$, the count with $1-B/A>10^{-10}$, and the approximate standard error of the reduction. All rates are fractions.

With $r=\bar B/\bar A$, the paired delta-method standard error is the sample standard deviation of $B-rA$ divided by $\sqrt{n}\,\bar A$. This measures uncertainty across profiles. Enumeration has no shot noise. Uniform controls have zero profile uncertainty.

At 12% mean and CV 0.75, 177 of 300 three-qubit profiles improved. The other 123 had no measurable gain. At distance 11 all 300 improved. The absolute decrease fell from 1.0004 to 0.0287 percentage points because the majority error rate was already small at distance 11.

At distance 3 the estimated reduction fell from 33.3% at CV 0.75 to 29.5% at CV 0.90. Different sampled shapes and sampling uncertainty limit this comparison. CV alone cannot tell us which syndrome decisions change.

## Independent checks

The Python sweep calls the syndrome decoder for every pattern. The JavaScript reference instead builds pattern probabilities by repeated splitting and pairs complementary indices directly. It also computes majority failure by tracking the distribution of the number of flips, adding one Bernoulli trial at a time. The two programs share the sampling design and seed.

Run from the repository root with Node.js and Python dependencies installed. In Windows PowerShell 5 use cmd to redirect Node output as UTF-8 compatible text.

```sh
node check.js > reference.csv
python distance.py --reference reference.csv
```

The comparison uses relative tolerance 1e-9 and absolute tolerance 1e-13. For a Python-only run, use `python distance.py`. Exact enumeration scales exponentially, so this sweep stops at 11.

## Results at a mean flip probability of 12%

![Mean logical error at CV 0.75 and relative decreases at four CVs for the uniform-derived profiles](../results/distance.png)

The error bars in the right panel indicate one paired standard error. At length 11 and CV 0.75 the relative decrease was 81.05%. The corresponding result in the [Gaussian-derived sample](../results/grid/convergence.csv) was 76.77%. The uniform-derived profiles here were required to remain usable at a mean of 20%, which limits each rate at a mean of 12% to below 30%. Both the distribution and this restriction changed between studies, so the difference cannot be attributed to either one in isolation.

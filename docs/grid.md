# Comparing decoders at fixed mean and coefficient of variation

The physical model is the [single-round bit-flip model](derivation.md). The only parameters varied in the main study are the number of qubits, the mean bit-flip probability and the population coefficient of variation. All measurements are ideal. The likelihood decoder knows the true probabilities. [Calibration mismatch](calibration.md) is a separate stress test.

## Experimental design

The 50 mean rates are equally spaced from 0.001 to 0.45 inclusive. There are 49 population CVs from 0 to 2.40 inclusive, spaced by 0.05. For each odd length from 3 to 11 we evaluate every combination. The nominal 12% example is a separate check because the nearest grid point is 12.0122449%.

| Length | Nonuniform cells with 1,000 profiles | Uniform controls | Infeasible cells | Cells using the boundary sampler |
|---|---:|---:|---:|---:|
| 3 | 937 | 50 | 1,463 | 24 |
| 5 | 1,108 | 50 | 1,292 | 277 |
| 7 | 1,207 | 50 | 1,193 | 465 |
| 9 | 1,212 | 50 | 1,188 | 528 |
| 11 | 1,220 | 50 | 1,180 | 577 |
| Total | 5,684 | 250 | 6,316 | 1,871 |

A uniform cell has only one distinct profile. Repeating it 1,000 times would give the same answer. There were no exhausted sampling budgets. Each cell has its own NumPy default_rng stream seeded by [20261215, d, mean index, CV index], with zero-based indices. Scheduling does not affect the results.

## Which cells are possible?

Write $x_i=2p_i$, so that $0<x_i<1$. Let $m$ be the target mean of $p$ and $c$ its CV. Fixing the first two moments gives

$$
s=\sum_i x_i=2dm,\qquad q=\sum_i x_i^2=s^2(1+c^2)/d.
$$

Write $k=\lfloor s\rfloor$ and $r=s-k$. At fixed sum, moving mass from the smaller to the larger of two interior coordinates increases the sum of squares until one reaches a boundary. Thus on the closed box the maximum is attained at a permutation of $v=(0,\ldots,0,r,1,\ldots,1)$ with $k$ ones. The upper endpoint is excluded. Every smaller value down to the uniform minimum can be reached along the segment from the centre to that vertex. We therefore require

$$
s^2/d \le q < k+r^2.
$$

For example, at length 5 with a sufficiently small mean, CV 2 would require four exact zeros. A tolerance of 1e-13 on the strict upper test protects boundary equalities from floating-point rounding. The test suite independently checks all 12,250 classifications using rational arithmetic.

## Generating profiles

The target is the law of independent standard normal draws after centring, dividing by their population standard deviation and transforming them to $p_i=m(1+c z_i)$, conditional on all rates lying strictly between zero and one half. This fixes both moments without clipping. It does not imply that the accepted probabilities are independent random variables. Bit flips are independent **conditional on a profile**.

Every nonuniform cell starts with 4,096 Gaussian proposals. When at least 64 are accepted, direct rejection continues as needed. For rarer cells we keep the accepted points and draw the remainder using the projection algorithm below. The switch uses only the count. Each route has a finite proposal budget of 50 million per cell. Exhausting the budget raises an error, never an infeasibility label.

### Why a second sampling route is needed

Near the maximum CV the sphere of possible directions intersects the allowed box in very small regions. Waiting for ordinary Gaussian draws can be impractical. The centred Gaussian is isotropic on the zero-sum hyperplane. Normalising its length gives uniform surface area on a sphere in that hyperplane. The following direct construction targets that same conditional surface measure.

1. Conceptually order $x$. The pivot $t$ is the entry corresponding to $r$ in the ordered vertex $v$. Partition by whether the minimum or the maximum lies farther from the pivot. Ties have zero surface measure. Remove the pivot and the farther endpoint. There remain $a$ low coordinates and $b$ high coordinates, with $a+b=d-2$.
2. Propose these remaining entries uniformly within the enclosing simplex regions described below. High coordinates are represented by their deficits from one. Let $T$ and $Q$ denote the sum and sum of squares left for the two missing entries. Their gap is $g=\sqrt{2Q-T^2}$ and their values are $(T-g)/2$ and $(T+g)/2$. Reject invalid roots, box violations, inconsistent order or the wrong sector.
3. The gradients of the two moment constraints are the all-ones vector and $2x$. Their Gram determinant is $4(dq-s^2)$, constant on the surface. The two eliminated coordinates contribute the absolute Jacobian determinant $2g$. Thus the target density in projected coordinates is proportional to $1/g$. The farther endpoint is at least half the range away from the pivot. The range is at least twice the population standard deviation, since a bounded variable has variance at most one quarter of the squared range. Accept with probability $2mc/g$.
4. A proposal region of volume $V$ represents $d!/(a!b!)$ labellings because the low and high groups are internally unordered. Choose sectors with weights proportional to $V\binom{d-2}{a}$. Randomly permute the resulting coordinates and shuffle the accepted rows before truncating a batch. This prevents preferential retention of either sector.

### Bounds used to enclose the projection

Let $L$ be the sum below the pivot, $H$ the total deficit above it, $D=s-q$, $E=k+r^2-q$ and $C=rL+(1-r)H$. Then $t=r+H-L$. From $x_i^2\le t x_i$ below the pivot and $(1-x_i)^2\le(1-t)(1-x_i)$ above it, summing gives $q\le k+rt-H$. Consequently

$$
L\le D-(1-r)t,\qquad H\le D-r(1-t),\qquad C\le E.
$$

If the minimum is farther, $t\ge\max(x)/2\ge q/(2s)$. Reflecting all coordinates about one half gives the corresponding lower bound on $1-t$ when the maximum is farther. The implementation uses these bounds to tighten the individual simplex radii.

Also $2C=E+\lVert x-v\rVert^2$, and the squared displacement is at most $L^2+H^2+(H-L)^2\le2\max(L,H)^2$. Substituting the preliminary upper bounds tightens the bound on $C$. Deleting an endpoint only decreases the corresponding nonnegative sum. We choose the smaller volume of the two valid enclosures, either the product of two simplexes or the single weighted simplex from the bound on $C$. Sorted uniform spacings give uniform draws inside a simplex. See [profiles.py](../profiles.py).

## How the probabilities are calculated

For every sampled profile, [grid.py](../grid.py) builds the exact probability mass of all binary error strings. Adding a qubit with rate $p_i$ splits each existing mass into fractions $1-p_i$ and $p_i$. Complementary patterns have the same measured syndrome. Majority loses the mass of strings with more than half of their bits set. Correctly calibrated maximum likelihood loses the smaller mass in each pair. The tests compare this implementation against the syndrome decoder and all uniform controls against binomial tails.

For profile $j$, let $A_j$ and $B_j$ denote the respective failure rates. The two statistics below answer different questions.

- The reduction in mean logical error is $R=1-\bar B/\bar A$. This gives greater weight to profiles with higher baseline error.
- The profile-wise gain is $G_j=1-B_j/A_j$. Its distribution gives each profile equal weight.

The paired standard error of $R$ is the sample standard deviation of $B_j-(\bar B/\bar A)A_j$ divided by $\sqrt n\,\bar A$. This describes finite sampling of profiles, without physical shot noise. It does not include model uncertainty.

## Additional checks

[validate_grid.py](../validate_grid.py) uses a separate seed family rooted at 20261217.

- [Convergence](../results/grid/convergence.csv) uses nested prefixes of 100, 300, 1,000, 5,000 and 10,000 profiles for each length at (mean, CV) of (0.05, 0.50), (0.12, 0.75) and (0.20, 0.90). The largest absolute change in R from 1,000 to 10,000 was 0.92 percentage points across these 15 checks. These comparisons do not establish convergence everywhere.
- [Sampler comparison](../results/grid/samplers.csv) uses 5,000 draws from each route at eight settings where both are practical. The largest two-sample empirical CDF distance across the minimum rate, maximum rate and likelihood failure rate was 0.0286. These are diagnostic comparisons, not a proof of equality of joint distributions.
- [Monte Carlo](../results/grid/trials.csv) tests one profile per length at each of (0.12, 0.75) and (0.25, 0.50). Each receives one million independent physical error draws shared by the two decoders. Of the 20 individual 95% Wilson intervals, 19 contained the enumerated rate. For majority at length 5 and mean 12%, 8,898 failures were observed against 9,130 expected. The interval was 0.8716% to 0.9084%, below the exact 0.9130%. We retained this draw. The intervals are pointwise, and the decoders share trials. They are not a simultaneous guarantee.

See the [data dictionary](../results/grid/README.md) and [reproduction instructions](../README.md).

## Independent checks on the 150,000 convergence profiles

For each profile we also calculate the distribution of the number of flips. Let $f_i(k)$ be the probability of exactly $k$ flips among the first $i$ qubits, starting with $f_0(0)=1$ and zero outside the allowed range. Conditioning on the last qubit gives

$$
f_i(k)=(1-p_i)f_{i-1}(k)+p_i f_{i-1}(k-1).
$$

[check_rates](../validate_grid.py) compares the sum above $d/2$ with the majority error from enumeration. For the other decoder it uses the [decision margin](derivation.md). If the margin is nonpositive, the two error rates must agree to rounding precision. Otherwise the gain must be at least the probability difference for the pair containing the $t=(d-1)/2$ most reliable qubits. This is a lower bound on the total gain. The tests also compare the decisions for individual syndromes with direct products of probabilities.

![Mean logical errors and spread of individual reductions at 12% mean flip rate and CV 0.75](../results/grid/spread.png)

At a mean rate of 12% and CV 0.75, each length uses 10,000 profiles. The horizontal lines in the right panel contain the central 80% of the individual reductions. They describe variation from one set of qubits to another. The standard errors below instead quantify sampling uncertainty in the estimated reduction in the mean.

| Bit-flip distance | Majority | Maximum likelihood | Reduction in mean error | Paired standard error |
|---|---:|---:|---:|---:|
| 3 | 3.0099% | 1.9196% | 36.22% | 0.36 percentage points |
| 5 | 0.9547% | 0.4832% | 49.38% | 0.23 percentage points |
| 7 | 0.3174% | 0.1226% | 61.37% | 0.19 percentage points |
| 9 | 0.1082% | 0.0326% | 69.86% | 0.16 percentage points |
| 11 | 0.03750% | 0.00871% | 76.77% | 0.13 percentage points |

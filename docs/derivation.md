# Why would we correct two flips?

Encode $a|0\rangle+b|1\rangle$ as $a|000\rangle+b|111\rangle$. Both terms have eigenvalue $+1$ under $Z_1Z_2$ and $Z_2Z_3$. An $X$ on one member of a pair anticommutes with its check, reversing the sign. Two flips reverse it twice. Writing $+1$ as 0 and $-1$ as 1 gives

$$
s=(e_1\oplus e_2, e_2\oplus e_3).
$$

We can therefore simulate a classical error vector for this noise model. The checks reveal nothing about $a$ or $b$. Here distance three refers to protection against bit flips. A single phase flip can still act as a logical $Z$.

## What do we know after measuring the syndrome?

Pick $e_1=0$. Then $e_2=e_1\oplus s_1$ and $e_3=e_2\oplus s_2$. Choosing $e_1=1$ complements all three bits. This is why the loop in [decode](../decoder.py) starts with a zero. It doesn't assume qubit 1 is reliable.

| Syndrome | Fewer flips | More flips | Likelihood choice at (1%, 15%, 20%) |
|---|---|---|---|
| 00 | 000 | 111 | 000 |
| 01 | 001 | 110 | 001 |
| 10 | 100 | 011 | 011 |
| 11 | 010 | 101 | 010 |

For correction $c$, the residual $e\oplus c$ is either 000 or 111. The latter swaps the logical basis states. Merely checking that the syndrome vanished would count both outcomes as successes.

## How do we decide?

Since the two candidates share a syndrome, conditioning on it divides both probabilities by the same number. Under independent flips,

$$
P(e)=\prod_i p_i^{e_i}(1-p_i)^{1-e_i}.
$$

Taking a negative logarithm gives

$$
-\log P(e)=-\sum_i\log(1-p_i)+\sum_i e_i\log\frac{1-p_i}{p_i}.
$$

The first sum is identical for the pair. Minimize the second. If all rates are equal and below one half, every weight is the same positive number and we recover majority. The code keeps majority on a tie.

## Where do the curves split?

For syndrome 10, choose 011 when

$$
(1-p_1)p_2p_3 > p_1(1-p_2)(1-p_3).
$$

Equivalently $p_1 < p_2p_3/(1-p_2-p_3+2p_2p_3)$. The left side falls along this sweep and the right side increases. Since qubit 1 has the largest log weight, only that weight can exceed the other two combined. Once it does, every decision trusts qubit 1. The failure rate becomes $p_1$.

For majority, sum the probabilities of 110, 101, 011 and 111 to obtain

$$
P_L=p_1p_2+p_1p_3+p_2p_3-2p_1p_2p_3.
$$

At equal rates this reduces to $3p^2-2p^3$. For the likelihood decoder, independently sum the smaller probability in each row of the table. Even an optimal decoder still gets the less likely member of each pair wrong.

## Can we tell whether knowing the rates will help before decoding?

Let $d=2t+1$ and suppose that $0<p_i<1/2$. Write the log odds in descending order, so that $w_{(1)}$ belongs to the qubit least likely to flip.

$$
w_i=\log\frac{1-p_i}{p_i},\qquad w_{(1)}\ge\ldots\ge w_{(d)}>0.
$$

Suppose majority corrects the qubits in a set $S$. There are at most $t$ of them. As all the weights are positive, the largest possible cost of this correction is the sum of the $t$ largest weights. This bound is attained, since a flip on precisely those $t$ qubits gives a syndrome for which majority chooses that very set.

The other candidate consists of all the remaining qubits. Its cost decreases as the cost of $S$ increases. Hence **a strict improvement is possible if and only if**

$$
\Delta=\sum_{i=1}^{t} w_{(i)}-\sum_{i=t+1}^{2t+1} w_{(i)}>0.
$$

If $\Delta>0$, the complementary pattern is more probable for at least that one syndrome. Switching to it saves the difference between the two pattern probabilities. As maximum likelihood chooses the more probable pattern in every pair, there is no loss elsewhere to offset this saving. For $\Delta\le0$, majority already makes an optimal choice for every syndrome. Equality permits a tie.

This explains why a very small improvement can occur even when $\Delta$ is appreciable. The margin is a log probability **ratio**. Both patterns can be extremely unlikely. The absolute reduction in logical error is the sum of the probability **differences** over the pairs that switch.

[decision_margin](../decoder.py) evaluates this test by sorting the weights. It applies to known physical rates below one half. An estimated rate in the [calibration experiment](calibration.md) can exceed one half, in which case this argument using positive weights no longer applies. The two decoders compare costs pair by pair. In floating-point arithmetic we retain majority within $8d\epsilon\sum_i |w_i|$ of a tie, where $\epsilon$ is double-precision machine epsilon. This numerical convention is separate from the reporting threshold for profile improvements.

## Why the second curve never splits

In the [comparison](../results/comparison.png) each rate in the second panel is the reflection of the corresponding rate in the first about the common mean. For $0\le u\le1$ the second profile is

$$
p=(0.12+0.11u,\ 0.12-0.03u,\ 0.12-0.08u).
$$

The third qubit has the largest weight. The only possible reversal would therefore favour flipping the first two qubits over flipping the third. But throughout this interval,

$$
\frac{p_1}{1-p_1}\frac{p_2}{1-p_2}
\le \frac{0.23}{0.77}\frac{0.12}{0.88}
<\frac{0.04}{0.96}
\le\frac{p_3}{1-p_3}.
$$

Thus even between the 101 plotted points the two decoders agree. Reflecting the rates preserves the mean and the population variance but changes the odds entering the decision.

## Background

The [Error Correction Zoo entry on quantum repetition codes](https://errorcorrectionzoo.org/c/quantum_repetition) covers the encoding and its protection against one type of Pauli error. The [PyMatching documentation](https://pymatching.readthedocs.io/en/stable/api.html) uses the same log-likelihood weights for independent errors. Here each syndrome leaves just two candidate bit strings, so we can compare them directly without a matching library.

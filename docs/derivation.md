# Why would we correct two flips?

Encode $a|0\\rangle+b|1\\rangle$ as $a|000\\rangle+b|111\\rangle$. Both terms have eigenvalue $+1$ under $Z_1Z_2$ and $Z_2Z_3$. An $X$ on one member of a pair anticommutes with its check, reversing the sign. Two flips reverse it twice. Writing $+1$ as 0 and $-1$ as 1 gives

$$
s=(e_1\\oplus e_2, e_2\\oplus e_3).
$$

We can therefore simulate a classical error vector for this noise model. The checks reveal nothing about $a$ or $b$. Here distance three refers to protection against bit flips. A single phase flip can still act as a logical $Z$.

## What do we know after measuring the syndrome?

Pick $e_1=0$. Then $e_2=e_1\\oplus s_1$ and $e_3=e_2\\oplus s_2$. Choosing $e_1=1$ complements all three bits. This is why the loop in [decode](../decoder.py) starts with a zero. It doesn't assume qubit 1 is reliable.

| Syndrome | Fewer flips | More flips | Likelihood choice at (1%, 15%, 20%) |
|---|---|---|---|
| 00 | 000 | 111 | 000 |
| 01 | 001 | 110 | 001 |
| 10 | 100 | 011 | 011 |
| 11 | 010 | 101 | 010 |

For correction $c$, the residual $e\\oplus c$ is either 000 or 111. The latter swaps the logical basis states. Merely checking that the syndrome vanished would count both outcomes as successes.

## How do we decide?

Since the two candidates share a syndrome, conditioning on it divides both probabilities by the same number. Under independent flips,

$$
P(e)=\\prod_i p_i^{e_i}(1-p_i)^{1-e_i}.
$$

Taking a negative logarithm gives

$$
-\\log P(e)=-\\sum_i\\log(1-p_i)+\\sum_i e_i\\log\\frac{1-p_i}{p_i}.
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

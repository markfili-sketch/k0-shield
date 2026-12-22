# Protocol, EXP-1: does K-theory improve predictions?

Frozen by the commit that adds this file, `experiments/exp1_plan.json` and the pilot. The
main runs start after that commit. This is an internal freeze, not an external registration.

## Question

A network of 200 people is known completely. Do the invariants of its group $K_0$ help
predict how often a message spreads in it, once classic network measures are already used?

## Why the comparison must be fair

If $\det(I-A)\neq 0$, the torsion of $K_0$ has order $|\det(I-A)|$, which depends only on
the eigenvalues of $A$ ([proof](ktheory.md)). A model with classic measures but
without this number could lose to a model with $K_0$ for a reason that is not K-theory. So
`log_pdet` belongs to B2. What only $K_0$ can add is the *shape* of the group: how many
cyclic factors it has, how large the largest is, and which primes divide them.

## Networks

Four families of 200 nodes. The main one repeats the construction of SOCIAL MATTER study 3:
four groups of 50, eight ties each, ring lattices whose ties are swapped until a chosen
share crosses the groups. Cross-group share: uniform from 2% to 70%. In half the networks a
further share of inner ties, uniform from 0 to 80%, is replaced inside the groups.

| Family | Difference | Networks | Use |
|---|---|---:|---|
| `lattice` | None | 4,500 | First 3,000 to learn, last 1,500 to test |
| `random` | Starts from random ties | 700 | Test only |
| `unequal` | Groups of 20, 40, 60 and 80 | 700 | Test only |
| `degrees` | Groups with 6, 10, 6 and 10 ties per person | 700 | Test only |

Network seeds start at 200000, never used before. The pilot used seeds from 100000.

## Outcome

For each network, 512 starts: three people of one group, groups in rotation, threshold 2.
The outcome is the percentage of starts that reach at least half of the people outside that
group. Averaging over starts is the setting **most favourable** to $K_0$, which is the same
for every start.

## Predictors

| Set | Content |
|---|---|
| B0 | Mean of the learning networks |
| B1 | Cross-group share, spread of the degrees |
| B2 | B1 plus triangles, squares, distances, nodes with two ties into one other group, and spectral measures including `log_pdet` |
| B3 | B2 plus free rank, number of torsion factors, log of the order, log of the largest factor, and number of factors divisible by 2, 3 and 7 |
| Placebo | B2 plus the $K_0$ columns of *another* network |

The exact list is in `src/k0shield/measures.py`. The learner is gradient boosting with fixed
settings. The pilot chose it on B1 and B2 alone: mean absolute error 3.69 points with B2,
against 3.80 for extra trees and 5.33 for quadratic ridge. We did not look at B3 in the pilot.

## Decision

The gain is the fall of the mean absolute error from B2 to B3, in points, on the 1,500 test
networks, with a 95% bootstrap interval over networks (10,000 draws).

- **Useful**: the lower end is above 1 point.
- **Not useful**: the upper end is below 1 point.
- **Undecided**: anything else.

The one-point threshold comes from the original specification of K0 Shield. Only this
comparison decides. We publish the result whatever its sign.

## Checks

- **Sensitivity.** We add to the outcome a known effect that only $K_0$ carries (plus or minus 0,
  2 or 5 points, by whether 3 divides the torsion). If the 5-point effect is not found
  useful, the experiment cannot see K-theory and a negative result means nothing.
- **Placebo.** Unrelated $K_0$ columns show the gain that noise alone gives.
- **Other outcomes, families and learners**, and **single runs** seen up to step 2, are
  secondary. We report them all, without tests.

A network that cannot be built stays in the file as failed. No network is excluded for its result.

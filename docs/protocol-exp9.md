# Protocol, EXP-9 (Gate 2): K-theory on directed and uneven networks

Frozen by the commit that adds this file and the pilot (900 networks of each main family, seeds from 1900000). The main runs start after that
commit. This is an internal freeze.

## Question

EXP-1 found that $K_0$ does not help on networks with mutual ties and nearly equal degrees. Does it help in the two regimes that EXP-1 left out: directed networks, and networks
in which some people have many more ties than others?

## Networks

200 people, four groups, 1,600 tie ends, built by `uneven`. Each network draws its cross-group share (2 to 70%), inequality of the people
(0 to 1), chance that a tie closes a triangle (0 to 50%) and, if directed, chance that an arc answers another (0 to 50%).

| Regime | Family | Networks | Use |
|---|---|---:|---|
| Directed | `main`, everybody is heard by somebody | 4,500 | First 3,000 to learn, last 1,500 to test |
| Directed | `silent`, 30 people whom nobody hears | 700 | Test only |
| Directed | `unequal`, groups of 20, 40, 60 and 80 | 700 | Test only |
| Uneven, mutual ties | `main` | 4,500 | First 3,000 to learn, last 1,500 to test |
| Uneven, mutual ties | `unequal` | 700 | Test only |

Seeds start at 2000000.

## Outcome

As in EXP-1: 512 starts for each network, three people of one group, threshold 2, percentage of starts that reach at least half of the others. Averaging over
starts favours $K_0$, which does not see who starts. Secondary: five starters, ten with threshold 3, and five with thresholds 1, 2 and 3 mixed.

## Predictors

B1, B2 and B3 for mutual ties are those of EXP-1. For directed networks B2 is a new list of 24 classic measures (`directed.D2`), and the K-theory columns add the rank of $K_1$, which with
sinks is not a copy of $K_0$ ([proofs](ktheory.md#directed-networks)). The size of the torsion is spectral when nobody is a sink and the determinant is not zero, so `log_volume`
is in B2, by THM-23.

The learner is the best of three on B1 and B2 alone in the pilot: extra trees in both regimes (error with B2 4.06 points directed, 3.13 uneven; boosting 4.39 and 3.44; ridge 4.64 and 4.23). The pilot did not
look at B3.

## Decision

The rule of [EXP-1](protocol-exp1.md), for each regime on its own. The gain is the fall of the mean absolute error from B2 to B3 on the 1,500 test networks, with a 95% bootstrap interval.

- **Useful**: the lower end is above 1 point, and the gain is positive in every other family of the regime.
- **Not useful**: the upper end is below 1 point.
- **Undecided**: anything else.

Two regimes give K-theory two chances. We accept this in its favour and report both.

## Checks

- **Parity rule.** An artificial rule for which $K_0$ provably decides the answer (THM-22). If B3 is not found useful there, the instrument is blind to K-theory and a negative result means nothing.
- **Added effect** of 0, 2 or 5 points, by whether 3 divides the torsion, as in EXP-1.
- **Placebo**, other outcomes and learners, and shape after size. Secondary, all reported.

No network is excluded for its result.

# Results of EXP-6 to EXP-9: networks closer to real ones

Protocols: [6](protocol-exp6.md), [7](protocol-exp7.md), [8](protocol-exp8.md), [9](protocol-exp9.md), frozen before the main runs. Everything is simulated. Every review is self-review.
Intervals are bootstrap intervals over networks.

![Left: share of non-checkers reached by an echo. Right: error removed by K-theory in three regimes](../figures/networks.png)

## EXP-9, Gate 2. K-theory does not help here either

11,100 networks in five families. Mean error on 1,500 new networks, in points:

| Regime | Average only | Few measures (B1) | Classic (B2) | Classic and K-theory (B3) | Gain, 95% interval | Verdict |
|---|---:|---:|---:|---:|---|---|
| Directed | 16.50 | 7.67 | 3.51 | 3.55 | −0.04 (−0.07 to −0.01) | Not useful |
| Mutual, uneven ties | 14.09 | 5.18 | 2.91 | 2.94 | −0.03 (−0.06 to 0.00) | Not useful |

The gate asked for a gain above 1 point. K-theory adds nothing measurable, and a little noise. All other outcomes, families and learners say the same.

- **The instrument works.** Under the parity rule, where $K_0$ decides the answer by proof (THM-22), K-theory removes 20.8 points of error in directed networks and 27.2 in the others. An added effect of 5 points is found (2.3 and 2.4). An added effect of 2 points is not (0.3 and 0.4): the test sees large effects only.
- **One gain is not zero:** 0.60 points in the family with 30 people whom nobody hears. The free rank of $K_0$ counts those people, and so does a classic measure. The learner had never met such people. It is below the threshold too.
- **What this does not say.** It holds for these generated networks, this rule of spreading and averages over starts. It is no theorem.

## EXP-7. Checkers among people who differ

The pre-registered tests, in points of cascades, 98.75% intervals:

| Test | Difference |
|---|---|
| H1. Uneven ties, 20% check: best connected first minus random | −96.8 (−98.1 to −95.3) |
| H2. 40% check: strong mix of thresholds minus same threshold | +42.2 (38.2 to 46.4) |
| H3. 40% check: uneven minus equal ties | +6.8 (0.8 to 12.5) |
| H4. True message with five sources, everybody checks: cascades lost | 7.8 (5.8 to 10.0) |

1. **Where ties are uneven, who checks matters most.** With the best connected first, 20 to 30% of checkers bring an echo to at most 5% of cascades in every setting. At random it takes 50%.
2. **People who are easily convinced help the echo**, even when the average person is the same.
3. **Checking has a price, and it is small here.** With one threshold for all it is zero (THM-20). In the strong mix at 50% cross-group ties, 7.8% of true messages stop when everybody checks. At 10 and 20% it is below 1%.

**A warning about our own measure (exploratory, found after the main runs).** A cascade is half of *all* outsiders. Checkers never share an echo, so when half of the people check a cascade is almost impossible, however far the echo goes among the others. We measured again
among those who do not check, at 20% cross-group ties with 50% random checkers:

| Reached among people who do not check | Same threshold | Strong mix |
|---|---:|---:|
| Network of EXP-3 | 3% | 36% |
| Random, equal ties | 10% | 57% |
| Uneven ties | 44% | 66% |

So the finding of EXP-3 is real for the people of EXP-3, and **does not carry over to people who differ**. There half of the network checks, and most of the other half still gets the echo. By this stricter measure random checkers must be 40 to 80%, depending on the
setting. The best connected first need 20 to 30% where ties are uneven.

## EXP-8. When people can stop

Everybody shares, then a random part of the people stops. Percentage needed to end the message, 20% cross-group ties:

| Rule: contacts to start / to go on | Stop once, free to start again | Stop for good |
|---|---:|---:|
| 2 / 1 | 98.6 | 94.7 |
| 2 / 2 | 98.5 | 76.9 |
| 3 / 1 | 93.2 | 94.7 |
| 3 / 2 | 89.7 | 76.9 |
| 3 / 3 | 86.5 | 57.4 |

"Ended" means that less than half share: of all people in the first column, of those who remain in the second. The four pre-registered differences are 21.6, 29.2, 17.9 and 11.9 points, and no interval comes near zero.

1. **Easy to light, hard to put out.** About 6 people held at random light half of the network with threshold 2, and 15 with threshold 3. When all of them let go, the message stays in every run.
2. **Stopping the source does not help** once the message has spread. The share of runs still lit is the same before and after.
3. **Stopping once is almost useless.** The few who go on bring everybody back. People must stay out.

The start is the worst case, everybody shares, and nobody gets tired in this model. So these numbers describe the rule and are not advice for a real crisis.

## EXP-6. Triangles or distance?

Four networks from each of 600 starting networks. Every person keeps the same number of ties into each group. Only the arrangement changes. Points of cascades, 98.75% intervals:

| Cross-group ties | More triangles inside groups | Longer mean distance |
|---:|---|---|
| 10% | +0.6 (−0.3 to 1.4) | +2.3 (1.4 to 3.3) |
| 20% | +4.0 (3.8 to 4.2) | −1.2 (−1.4 to −0.9) |

1. **The two measures do different things**, and an experiment that moves both cannot tell them apart.
2. **Triangles help at 20%**, where a message seldom gets lost between groups. Nothing is claimed at 10%, because the interval contains zero.
3. **Distance changes sign.** A longer distance helps at 10% and harms at 20%. So "shorter distances spread more" is not a rule for messages that need two confirmations.

A possible reason: networks with longer distances also have about 120 more squares, and squares let two people confirm the same message to a third across a group border. That matters most when borders are hard to cross. We did not test this reason.

The effects are small and belong to small changes: about 109 to 142 more triangles, and 0.06 to 0.13 more steps. No set was left out.

## Checks

Networks are built once, by the project's generators, and checked by their properties. Everything after that is computed again by programs that import nothing from `k0shield` for it.

| Experiment | Second implementation |
|---|---|
| EXP-6 | 40 sets: triangles, distance, ties of each person, 163,840 runs |
| EXP-7 | All 1,188,000 runs |
| EXP-8 | 300 networks with every rule, every step of the loop |
| EXP-9 | $K_0$ and $K_1$ of all 11,100 networks: ranks, factors divisible by 2, 3 and 7, order when the determinant is not zero. Spreading on 80 |

`make check` repeats them. The exploratory table of EXP-7 has no second implementation. When the determinant is zero, the exact order and the largest factor rest on FLINT alone.

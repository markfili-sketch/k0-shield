# Protocol, EXP-6: triangles or distance?

Frozen by the commit that adds this file and the pilot (12 sets for each share, seeds from 1000000 and
1100000). The main runs start after that commit. This is an internal freeze, not an external registration.

## Question

Swapping ties changes three things at once: the ties between groups, the triangles inside groups and the mean distance. Which of
the last two changes how often a message spreads, when everything else about each person stays the same?

## Design

Each set starts from one network of 200 people, four groups, eight ties each. `steer` rearranges its ties into four networks:
few or many triangles inside groups, times short or long mean distance. **Every person keeps the same number of ties
into each group**, so degrees, cross-group ties and the people with two ties into one other group are identical in the four networks.

| Cross-group ties | Triangles inside groups | Mean distance |
|---:|---|---|
| 10% | 200 or 350 | 3.18 or 3.32 |
| 20% | 140 or 260 | 2.94 or 3.01 |

Tolerance: 10 triangles and 0.01 steps. Wider contrasts could not be built with these degrees. 300 sets for each share, seeds from 3000000.
512 starts of three people of one group, threshold 2, the same in the four networks.

## Outcome and tests

Percentage of starts that reach at least half of the people outside the first group. Primary: the effect of more triangles (averaged over both distances) and
the effect of a longer distance (averaged over both numbers of triangles), for each share. Four bootstrap intervals over sets at level
98.75%, so that together they err at most 5% of the time. An effect is claimed only if its interval leaves out zero. The interaction, five starters, and
all other measures are descriptive.

## Limits fixed in advance

Other measures still move with the two we steer, above all the number of squares. We report them. The effects belong to these small ranges. If one of the four networks
cannot be built, the whole set is left out and counted.

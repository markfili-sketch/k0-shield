# Protocol, EXP-3: who should check the origins?

Frozen by the commit that adds this file and the pilot (200 networks per setting, seeds
from 600000). The main runs start after that commit. This is an internal freeze.

## Question

In SOCIAL MATTER a person shares after hearing a message from two contacts. Two contacts may
repeat one single source. Suppose some people, the *checkers*, also ask for two distinct
origins. How many are needed to stop an echo, and does it matter who they are?

## Design

1,000 networks for each cross-group share (10, 20 and 50%), as in study 2 of SOCIAL MATTER:
200 people, four groups, eight ties each. Five starters in one group, threshold 2. Behind the
starters there are 1, 2 or 5 distinct origins. Checkers are 0 to 100% of the people, in steps
of 10. They are chosen at random, or **bridges first**: the people with most ties to other
groups. All settings of a network use the same starters. Seeds start at 700000.

A cascade reaches at least half of the people outside the first group.

## What is already proved

[Two statements](model.md#checkers) need no simulation. With one origin a checker never
shares. With five starters of five origins, checkers change nothing at all. The runs must
agree with both, or results are withheld.

## Tests

The outcome is the difference in cascades between random checkers and bridges first, with one
origin. In the pilot it was positive at 10% and 20% cross-group ties and negative at 50%.

| Test | Cross-group ties | Checkers |
|---|---:|---:|
| Primary | 20% | 30% |
| Secondary | 10% | 10% |
| Secondary | 50% | 30% |

The three bootstrap intervals over networks have level 98.33%, so that together they err at
most 5% of the time. A placement is better only if its interval leaves out zero. We also give, with 95%
intervals, the cascades that return when **a second origin** is added and everybody checks.
All other curves are descriptive.

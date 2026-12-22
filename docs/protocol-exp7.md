# Protocol, EXP-7: checkers among people who differ

Frozen by the commit that adds this file and the pilot (60 sets, seeds from 1300000). The main runs start after that commit.
This is an internal freeze.

## Question

In EXP-3 everybody has eight ties and threshold 2, and 40 to 50% of random checkers stop an echo. Is that still true when some people are
convinced more easily than others, and some have many more ties? What does checking cost when the message has five real sources?

## Design

200 people, four groups, 1,600 tie ends. Cross-group ties 10, 20 and 50%. Five starters in one group with one origin (an echo) or five. A checker wants two
distinct origins, whatever the threshold ([model](model.md#own-thresholds-and-directed-ties)).

| Factor | Values |
|---|---|
| Network | `lattice` as in EXP-3; `random` ties, eight each; `uneven` ties, 2 to about 50 each, mean 8 |
| Thresholds | 2 for all; `mild` 10% / 80% / 10% with 1 / 2 / 3; `strong` 25% / 50% / 25% |
| Checkers | 0 to 100% in steps of 10; at random, or the people with most ties first |

Mean threshold is 2 in every mix. 1,000 sets, seeds from 1400000. A set uses the same starters, checkers and thresholds in every setting where possible.
With equal ties the two orders of checkers are the same by construction.

## Already proved

With one origin and everybody checking nobody else shares (THM-20, part 1). With five origins and threshold 2 for all, checkers change nothing (part 2). The program stops
if a run disagrees.

## Tests

The outcome is the difference in cascades, that is, runs that reach at least half of the people outside the first group.

| Test | Setting | Difference |
|---|---|---|
| H1 | Echo, 20% cross, uneven ties, 20% check | Most ties first minus random order |
| H2 | Echo, 20% cross, random ties, 40% check | Strong mix minus same threshold |
| H3 | Echo, 20% cross, same threshold, 40% check | Uneven minus random ties |
| H4 | Five origins, 50% cross, random ties, strong mix | Nobody checks minus everybody checks: true messages lost |

Four bootstrap intervals over sets at level 98.75%. In the pilot: −95, +52, +10 and +7 points. Everything else, with the smallest number of checkers that leaves
at most 5% of echoes, is descriptive.

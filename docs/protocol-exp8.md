# Protocol, EXP-8: when people can stop sharing

Frozen by the commit that adds this file and the pilot (60 sets for each share, seeds from 1500000). The main runs start after that commit.
This is an internal freeze.

## Question

If people may stop, how many must stop to end a message that already fills the network? Does it matter whether they stop once or for good?

## Design

The networks of EXP-3 (200 people, four groups, eight ties each, 10, 20 or 50% cross-group ties) with [reversible sharing](model.md#reversible-sharing). A person starts with `on`
sharing contacts and goes on with `off`: 2 and 1, 2 and 2, 3 and 1, 3 and 2, 3 and 3. 1,000 networks for each share, seeds from 1600000.

1. **Source.** One group holds five starters (ten when `on` is 3) until the run settles. Then they stop, free to start again.
2. **Once.** Everybody shares. A random part of the people stops at the same moment, once, and may start again.
3. **For good.** The same people stop and never share again.
4. **Loop.** 0 to 80 people are held, more and more, then released in the same order.

Parts tested: 0 to 80% in steps of 5, then steps of 2. The message is over when less than half of the people share in the final state, or, for people who left
for good, less than half of those who remain. The number needed is the smallest part from which on this always holds.

## Tests

At 20% cross-group ties, differences in the percentage needed, within networks:

| Test | Difference |
|---|---|
| H1 | on 2, off 2: once minus for good |
| H2 | on 3, off 3: once minus for good |
| H3 | on 2, for good: off 1 minus off 2 |
| H4 | Once: on 2, off 2 minus on 3, off 3 |

Four bootstrap intervals over networks at level 98.75%. The rest is descriptive. Every run must stand still or alternate between two states (THM-21), or the program stops.
Alternating runs count with their mean over the two states, and we report how many there are.

## Limit fixed in advance

Everybody shares at the start of parts 2 and 3. That is the hardest case for whoever wants to end the message. Rules in which people tire with time are not covered.

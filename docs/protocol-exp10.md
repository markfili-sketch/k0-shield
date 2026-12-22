# Protocol, EXP-10: do origins ring earlier than volume?

Frozen by the commit that adds this file, the program and the pilot (100 episodes per kind and stage, seeds from
1100000). The main run starts after that commit, with other seeds (from 1500000) and 2,000 episodes per kind and stage. This is an
internal freeze. It is Gate 3 of the plan for version 2.

## Question

EXP-2 showed that origins separate campaigns from echoes when volume cannot, by construction. Here volume **can** help: campaigns are
larger on average. Does an alarm on $(U, H_S, V)$ still ring earlier than an alarm on $N$, with at most 5% false alarms for both?

## Data

Invented episodes in two domains that share nothing but the formulas. Each has its own model and its own limits.

| | cyber | information |
|---|---|---|
| Unit | 60 minutes, 8 departments | 72 hours, 5 communities |
| Must ring | campaign: 20 to 160 reports, 20% to 80% are origins | event: 30 to 300 posts, 5% to 30% are witnesses |
| Must not | echo: 5 to 120 reports, 1 to 3 origins; quiet: up to 9 | rumour: 10 to 240 posts, 1 to 4 origins; small: up to 15 |
| Shown apart | newsletter: a harmless email with many origins | forged: a rumour with ten invented origins, placed with care |
| Origin lost | 30% | 60% |
| Copy recorded as an origin | 2%, or 10% when worse | 5%, or 15% when worse |

These numbers are choices, not measurements. The result says what happens **if** records look like this.

## Scores

$N$ alone (the reference); a logistic model on volume ($N$, its rise, $H_G$), so that volume gets a fair chance; $U$ alone; a
logistic model on $U$, $H_S$ and $V$ (the candidate). $V$ compares now with 10 minutes or 12 hours before. An alarm rings at the first step
above the limit and stays on. A missing value adds nothing to a score.

Models learn on one group of episodes, limits come from a second (4% false alarms, to leave room for chance under the 5% allowed), results
from a third. Limits come from data of the same quality.

## Rule

In each domain the gate is passed only if **all** hold for the candidate:

1. false alarms at most 5%, for the candidate and for $N$;
2. on episodes that both detect, the mean lead over $N$ is positive (lower end of the 95% bootstrap interval above zero);
3. it detects more episodes than $N$ (same condition);
4. false alarms stay at or below 10% when copies pass for origins more often than in the data used for the limits (the *worse* column).

Rule 4 goes beyond the plan. It is there because EXP-2 found that this damage is the dangerous one, and nobody notices it when it happens.

We always give the number of missed episodes and of episodes detected by both. We also give *saved* time, where a missed episode counts as
zero time left, because a lead on episodes detected by both can hide the missed ones.

If a domain fails, its signals stay descriptive: no alarm in the tools. Whatever the outcome, the tools ship **without**
limits, because these ones belong to invented data.

## Known before the main run

The pilot suggests a clear lead and a failure of rule 4 in both domains. The rule was written before looking at the pilot and was not changed.

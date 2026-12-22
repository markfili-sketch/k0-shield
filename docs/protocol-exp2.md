# Protocol, EXP-2: counting origins or counting reports?

Frozen by the commit that adds this file and the pilot (60 episodes per kind, seeds from
400000). The main runs start after that commit. This is an internal freeze.

## Question

Employees report a suspicious email. Did many people receive it, or did one person's
warning travel around? How good must the provenance be before counting origins helps?

## Data

Invented episodes of 60 minutes in eight departments (`src/k0shield/episodes.py`).

| Kind | Who received the email | Role |
|---|---|---|
| campaign | 20% to 80% of the reporters | Must raise the alarm |
| echo | One to three people | Must not |
| quiet | All reporters, fewer than ten | Must not |
| newsletter | As in a campaign, but the email is harmless | Shown apart |

Campaign and echo draw their size, times and departments from the same distribution.
**So volume cannot separate them, by construction.** That counting origins wins on perfect
data is therefore expected and is not a finding. The questions are how much provenance can
be lost, and which kind of damage is worse.

## Damage to the provenance

- **Lost**: the source of any event is unknown with chance 0, 20, 40, 60, 80, 90 or 95%.
- **False origin**: a copy looks like a direct receipt with chance 5, 10, 20 or 40%.

## Rules

An alarm rings when a score passes its limit, and stays on. Scores: $N$, $H_G$, $U$, the
upper bound of $U$, $H_S$, and a logistic model on $N, H_G, U, H_S, V$. $C$ is left out: it
grades the links and is not evidence of a campaign. The model learns on 1,000 episodes per
kind with perfect provenance. Other episodes set each limit, so that at most 5% of echo and
quiet episodes ring. Limits come either from data of the **same quality** or from **clean
data**, as if nobody had noticed the damage. A third group of episodes, seeds apart, gives
the results. Seeds start at 500000.

## Reading

1. With limits from the same quality: the largest loss, and the largest share of false origins,
   at which $U$ still detects more campaigns than $N$ (95% bootstrap interval above zero).
2. With limits from clean data: false alarms of $U$ under each kind of damage. We call a
   rule **unsafe** at a level when its false alarms pass 10%, twice the target.
3. Newsletters: how often $U$ rings for them. We expect as often as for campaigns, because
   independent reports of a harmless email are still independent.

Minutes gained use only the episodes that both rules detect, and we always give their number.

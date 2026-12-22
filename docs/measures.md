# The six measures

A report or message is an **event** with an id, a time, a group and a *parent*: the event it repeats. The parent
is `null` for a documented origin (a person who received the email directly, a primary document) and `"unknown"` when
nobody knows. Following parents upward gives a chain. The chain ends at a documented origin, or it stays **open**.

| Measure | Definition on a window $[a,b)$ | When it is `missing` |
|---|---|---|
| $N$ | Distinct events. Exact copies with the same id count once | Never |
| $U$ | Distinct documented origins of these events | Never. It is 0 when no origin is known, and the bounds say so |
| $H_G$ | $-\sum_g p_g\ln p_g/\ln M$ over the $M\ge2$ groups fixed in advance | $N=0$ |
| $H_S$ | $-\sum_s q_s\log_2 q_s$ over the known origins, in bits | No known origin |
| $V$ | Change of $U$ and of the number of active groups, divided by the time between windows | First window |
| $C$ | Mean calibrated probability that the estimated links are right | No scores, or no independent calibration |

With a language filter there is also a count of **reactions**: denials, quotations and questions. They are neither confirmations nor copies ([contracts](contracts.md)).

Every value carries a state: `observed`, `derived`, `estimated`, `heuristic` or `missing`. Missing is never zero.

## An example

One warning is forwarded until there are 100 reports, 25 in each of four departments. Then 100 people
receive an email directly, again 25 in each. In both cases $N=100$ and $H_G=1$. In the first $U=1$ and $H_S=0$. In the
second $U=100$ and $H_S=\log_2100\approx6.64$ bits.

## LEM-6. Bounds when origins are lost

**Statement.** Suppose that the known links are right and that different documented origins are
really different. Let $T$ be the number of distinct open ends of the chains of a window with $N>0$. Then the
true number of origins $U^*$ satisfies

$$\max(U,1)\le U^*\le U+T .$$

**Proof.** Every documented origin is a true one, and $N>0$ needs at least one. That gives the left side. Every event goes back to one
true origin. If its chain is closed, that origin is counted in $U$. If it is open, the event has the same origin as the last known step of its chain. So the origins
missing from $U$ are at most as many as the open ends. $\square$

The bounds fail when a copy is recorded as an original. EXP-2 measures that damage.

## LEM-7. Records alone cannot expose a careful forger

**Statement.** Take any records whose known chains end in $U\ge2$ documented origins. They are compatible with $U$ real origins, and also with one real origin and $U-1$ invented
ones. So every function of the records, the six measures included, has the same value in both cases.

**Proof.** The records say that an event is an origin, not whether that is true. Both histories write the same records, and a function of the records depends only on them. $\square$

A careless forger may still leave unusual records. EXP-4 looks for them.

## LEM-8. What checking origins in person proves

Suppose that a person contacts the claimed sources one by one, and that a check never confirms an invented origin.

**Statement.** If $v$ different origins are confirmed, the true number of origins is at least $v$. If only one origin is real, checking any two of them exposes at least one invention. More
generally, with $r$ real and $m$ invented origins, $v\le r+m$ checks chosen at random all succeed with probability $\binom{r}{v}/\binom{r+m}{v}$.

**Proof.** Confirmed origins are real and different, which gives the first claim. The second is the case $r=1$, $v=2$. For the third, count the choices of $v$ origins that are all real. $\square$

If an invented origin passes a check with probability at most $e$, independently of the others, and only one origin is real, then $v$ checks miss every invention with probability at most $e^{v-1}$, because
at least $v-1$ of the checked origins are invented. The hard part is outside the model: a check must reach the source by a channel that the forger does not control.

## What the measures cannot say

- **Independent is not true.** Many people can independently report a harmless newsletter.
- **Different is not independent.** Ten accounts run by one person look like ten origins. The measures cannot see it.
- **No judgement of people.** Groups are departments or communities. There is no score for a person.
- **$C$ needs links checked by hand** that played no part in building the score. Otherwise it stays `missing`.

## File format

`k0-shield measure FILE` reads one JSON file. See [the examples](../examples/emails.json).

```json
{"version": 1, "domain": "cyber", "groups": ["Accounts", "Sales"], "windows": [[0, 60]],
 "events": [{"id": "e1", "time": 0, "group": "Accounts", "parent": null},
            {"id": "e2", "time": 4, "group": "Sales", "parent": "e1"},
            {"id": "e3", "time": 9, "group": "Sales", "parent": "unknown"}]}
```

`domain` is `cyber` or `information`. Two optional fields: `origin` names a source that several documented origins share, `score`
is the raw score of an estimated link. Unknown fields are refused, so names and addresses cannot slip in unnoticed.

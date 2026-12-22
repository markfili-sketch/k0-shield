# EXP-15: does joining equal texts repair the count of origins?

**Result: the rule fails.** It joins no independent text by mistake, but finds only 6 of 57 copies. It stays off by default, and we do not recommend it.

[Protocol](protocol-exp15.md), frozen before the test. Data: 95 answers to five questions, by people who were told to copy, to rewrite or to answer on their
own (Clough and Stevenson 2011). Results: `results/exp15-main`, totals only.

| How the text was written | Joined by the rule | Joined by the rival |
|---|---|---|
| Copied | 3 of 19 | 18 of 19 |
| Changed a little | 2 of 19 | 13 of 19 |
| Rewritten | 1 of 19 | 7 of 19 |
| **Independent (a mistake)** | **0 of 38** | **0 of 38** |

The rule divides the shared pieces by all pieces of the two texts. The rival divides by those of the shorter text.

| Question | True origins | No joining | Rule | Rival |
|---|---|---|---|---|
| a | 10 | 20 | 18.0 | 14.0 |
| b | 10 | 20 | 20.0 | 14.0 |
| c | 8 | 20 | 19.0 | 13.4 |
| d | 7 | 20 | 17.0 | 13.9 |
| e | 8 | 20 | 20.0 | 10.0 |

| Condition | Predicted | Result |
|---|---|---|
| At most 1 of 38 independent answers joined | Yes | Yes, 0. The upper end of the interval is 9.3% |
| Smaller error of $U$ in all five questions | Yes | **No.** Nothing changes in b and e |
| At least half of the copies found | No | **No.** 6 of 57 |

Of 297 real tweets, the rule joined none across different stories, and 3 within a story.

## Why it works on Weibo and not here

On Weibo people repost a whole message, so two copies are almost equal. Here people took a few sentences from a long page. A short piece shares few of
*all* the pieces of a long text, even if every word of it was copied. We expected this for condition 3, but not that condition 2 would fail as well.

## What can be used

- `k0-shield ingest --join-copies` exists as an experiment, only for the domain `information`. It helps when whole messages are passed on. It leaves $U$ too high when people shorten or rewrite.
- **The rival is an idea, not a result.** It found 38 of 57 copies with no mistake, but it was not the rule under test, and it still leaves $U$ too high in every question.
  It needs its own frozen test on other texts. Posts that quote the same short notice could fool it.
- The safe habit does not change: a post without a documented source is `unknown`, not an origin.

## Limits

These are exercises by students, not posts. Five questions are few. A second program gives the same numbers of joined texts, and $U$ within 0.2 with other random orders.

## Reproduction

```
experiments/external_data.sh build/external
python experiments/exp15_run.py build/external build/exp15
python -m replication.copies build/external results/exp15-main
```

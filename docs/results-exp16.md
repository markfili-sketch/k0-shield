# EXP-16: the rival rule on real newspaper stories

**Result: this rule fails too, so joining stays off and we stop here.** It finds a quarter of the derived stories.

[Protocol](protocol-exp16.md), frozen before the data were downloaded, and one run. Data: COUNTER, 600 pairs of an agency story and a newspaper story in Urdu, labelled by experts. Results: `results/exp16-main`, totals only.

| Label by the experts | Pairs | Joined by the rival (under test) | Joined by the rule of EXP-15 |
|---|---|---|---|
| Wholly derived | 135 | 83 | 42 |
| Partially derived | 288 | 23 | 2 |
| **Not derived (a mistake)** | 177 | 6 | 0 |

| Condition | Predicted | Result |
|---|---|---|
| Independent stories joined below 10% | Yes | Yes: 3.4%, upper end 7.2% |
| At least half of the derived stories found | No | **No: 25.1%** |
| Right number of origins more often than never and always joining | No | **No.** 46.2%, against 29.5% if we never join and 70.5% if we always do |

"Always join" wins only because most pairs here are derived. With other data it would do great harm (EXP-13).

## What this means

Equal words reveal a story that was passed on as it is. They do not reveal one that was edited, and most newspapers edit. In EXP-15 the rival looked
much better, 38 of 57. That is why we tested it again on other texts before trusting it. Looking for a lower limit now would mean fitting the rule to these data, so we do not.

## Limits

"Not derived" is the judgement of experts who read the texts. These are pairs in one language, not streams of posts. A second program gives the same counts.

## Reproduction

```
experiments/external_data.sh build/external
python -m pip install pyarrow
python experiments/exp16_run.py build/external build/exp16
python -m replication.news build/external results/exp16-main
```

The data have a licence that forbids commercial use (CC BY-NC-SA 4.0).

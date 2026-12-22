# EXP-14: did the people who confirmed a story have evidence of their own?

Complete PHEME data: 137 stories in English on Twitter, with the evidence of each tweet marked by people. [Protocol](protocol-exp14.md), frozen
before the English part. Results: `results/exp14-main`, totals only.

| Question | Prediction | Result |
|---|---|---|
| Do agreeing replies bring evidence? | At most 30% | **Wrong: 63%** (408 of 645, interval 57% to 70%) |
| Do true stories have more documented origins than false ones? | No | **Not shown.** AUC 0.56, interval 0.45 to 0.67 |
| Does $U$ separate them better than counting? | No | **Not shown.** First tweets 0.54, all supporting messages 0.54 |

AUC is the chance that a true story scores higher than a false one. 0.5 is a coin toss. There are 61 true and 29 false stories with a supporting first tweet, so only large differences could be seen.

## What this means

**A reply that agrees is not always an echo.** We expected nearly all of them to bring nothing. Most point to a link, a
picture, a named source or something seen in person. So a tool that treats every reply as a copy loses real information, just as one that
counts every reply as a confirmation invents it. The way out is the one in the [contracts](contracts.md): record the source if it is there, and write `unknown` if it is not.

**Counting origins does not show what is true.** A true story had 1.2 documented origins on average, a false one 0.9. That is too little to
tell them apart. The [measures](measures.md) already say that independent is not true. Now there is a real example.

## Limits

- "Evidence" is what the tweet says. Nobody checked whether the author really was there or whether the link supports the story. Two replies can give the same link.
- The researchers chose the stories, starting from much shared tweets. Many stories have one first tweet.
- The discussions are largely those of EXP-11, so this is not an independent second sample.
- A second program gives the same counts and the same AUC. It does not repeat the intervals.

## Reproduction

```
experiments/external_data.sh build/external
python experiments/exp14_run.py build/external build/exp14
python -m replication.pheme build/external results/exp14-main
```

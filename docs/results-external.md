# EXP-11 to EXP-13: data of other people

First tests of this project on texts, labels and records that were not invented here. [Protocol and terms of the data](protocol-external.md), frozen
before the main runs. Results: `results/exp11-main` to `exp13-main`, totals only.

| Question | Answer |
|---|---|
| EXP-11. Does the language filter work on labels given by people? | **No.** It makes few mistakes, but finds 11% of the confirmations |
| EXP-12. Are "original" posts really original? | **Often not.** Among 28,814 Weibo posts reported as false and recorded as originals, 68% repeat the text of another account |
| EXP-13. Does counting origins find the truth more often than counting voices? | **Not shown.** 82.8% against 80.0% on 100 books. The interval of the difference includes zero |

## EXP-11. The filter on 4,186 replies labelled by people

The replies belong to 264 Twitter discussions (RumourEval 2017) that were not in the pilot. **Only 13% of the replies support the
rumour.** So a program that counts every reply as a confirmation is wrong seven times out of eight.

| Filter | False origins | Upper end | Confirmations found | Precision | Denials counted as confirmations |
|---|---|---|---|---|---|
| None, every reply counts | 100% | 100% | 100% | 13.3% | 100% |
| Same words, no grammar | 48.5% | 51.0% | 62.2% | 16.5% | 33.6% |
| Small trained classifier | 27.5% | 29.4% | 47.7% | 21.1% | 27.1% |
| **Rules with spaCy** | **3.0%** | **4.1%** | **10.8%** | **35.5%** | **1.4%** |

| Condition | Result |
|---|---|
| False origins below 5% | Yes |
| Precision above no filter | Yes |
| Finds at least half of the confirmations | **No** |

The predictions were right. EXP-5 had found 12% of the confirmations on sentences written by AI, and labels given by people lead to almost the same number. This was the main doubt
about EXP-5. The filter stays off. Even when it says "confirmation", it is wrong two times out of three.

## EXP-12. Copies recorded as originals

| Two posts are copies if they share | Recorded origins | Groups | False origins | Largest group |
|---|---|---|---|---|
| Identical text | 29,060 | 23,131 | 20.4% | 259 |
| 80% of the pieces | 28,887 | 13,562 | 53.1% | 3,061 |
| **60% of the pieces (main)** | **28,814** | **9,363** | **67.5%** | **3,982** |
| 40% of the pieces | 28,775 | 7,121 | 75.3% | 4,857 |

The largest group is one notice about a kidnapped girl, reported as false. **3,982 accounts published it as a post of their own**, some of them as "a friend's child".
Read as the platform records it, this one story has $U=3982$. This is the error that EXP-2 called the
worst, on a real platform, and nobody needed to plan it.

**What follows for the tool.** A post without a documented source must enter as `unknown`, never as an origin (rule 3 of the
[contracts](contracts.md)). Grouping equal texts first helps where whole messages are passed on, as here. [EXP-15](results-exp15.md) shows that it misses shortened copies.

**Checks and limits**

- Copies of copies can join distant texts. We added a stricter count after the freeze, where every post must resemble the first text of its group: 61.8% false origins, largest group 929.
- After the freeze an AI read the start of 50 random pairs from the same groups. All told the same story, some with another place, name or number. No person checked them, and the reading was not blind.
- All posts were reported as false. **The 68% does not hold for ordinary posts.**
- A shared text shows a shared source. It does not show which account wrote first.
- EXP-2 used the chance that a copy looks like an origin. This is the share of origins that are copies, so the two percentages are not the same quantity.
- In 3,387 repost trees 39.7% of 1,275,180 reposts have no words. No text filter can read them. The publishers cleaned the trees, so lost links could not be measured.

## EXP-13. Origins against voices on 100 books

| Choice of the author list | Right on the 100 test books | Right on 1,163 development books |
|---|---|---|
| One store at random | 61.8% | 66.0% |
| Most stores ($N$) | 80.0% | 86.3% |
| **Most origins ($U$)** | **82.8%** | **86.6%** |

| Condition | Result |
|---|---|
| $U$ above $N$, interval above zero | **No.** +2.8 points, from -0.5 to 6.5. Better on 6 books, worse on 2 |
| $U$ above 95% of the placebos | Yes. The placebos stay at 80.0% |

We predicted that both conditions would fail, and the second held. So the groups carry some information, but 100 books are too few to say that counting origins helps.

**Joining too much does harm.** With a loose rule (5 books in common, 30% the same) one group swallowed over a hundred stores, and $U$ was right on
59% of the books, far below $N$. Two honest stores that use the same words are not one source. Of the seven settings, two reached 82.8%, two 80.3% and three stayed below $N$.

## What this changes

| Before | Now |
|---|---|
| Everything was tested on invented data | Three parts were tested on real data |
| The failure of the filter rested on labels by AI | It rests on labels by people too, in English |
| False origins were an assumption of EXP-2 | They are common in one real collection of false posts |
| Counting origins should help to find the truth | Still not shown |

Still missing: links checked by people (so $C$ stays `missing`), business emails and a test with people. The complete PHEME data followed in [EXP-14](results-exp14.md).

## Reproduction

```
experiments/external_data.sh build/external
python experiments/external_run.py language build/external build/exp11
python experiments/external_run.py records build/external build/exp12
python experiments/external_run.py books build/external build/exp13
python -m replication.external build/external results
```

The language part needs `requirements-language.lock`. The second program agrees on the counts of labels, on the groups and on the books. It does not
check the filter itself. The data are not downloaded in CI, because they belong to others and may move.

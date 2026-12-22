# Protocol, EXP-11 to EXP-13: data of other people

Frozen by the commit that adds this file, `experiments/external_run.py` and the pilots. This is an internal freeze. The
rules, limits and settings do not change after it. All results are published, also negative ones.

Until now every message, link and label of this project was invented here. These experiments use texts written by
real people, labels given by other researchers, and records of real sites.

## Data and terms

| Data | Used for | Terms |
|---|---|---|
| RumourEval 2017 (PHEME project): Twitter discussions about rumours, replies labelled by people as support, deny, query, comment | EXP-11 | The PHEME annotations are published as CC BY. The tweets belong to their authors and to Twitter. We use a copy on GitHub that has no licence file |
| Chinese rumour data of THUNLP, Tsinghua University: 31,669 Weibo posts reported as false, and 3,387 repost trees | EXP-12 | No licence file. The authors ask for a citation |
| Book data of Yin and Dong: author lists from online bookstores, with 100 lists checked by hand on the covers | EXP-13 | Published for research by the authors, no licence stated |

**Nothing of these data enters the repository**: no text, name, account or id. `experiments/external_data.sh` downloads fixed
versions, and results hold totals only. The complete PHEME data (evidence given by each first tweet) are on a site
that our environment blocks.

## What was seen before the freeze

- EXP-11: the number of labels of each kind, and a pilot on one tenth of the discussions. The test uses the other nine tenths.
- EXP-12: a pilot on one tenth of the posts, with about 25 posts read. The full run includes the pilot,
  because groups of copies need all posts. So the predictions are weak: the pilot already gave 51%.
- EXP-13: all books except the 100 of the test. Seven settings were tried on them.
  We also know published results: in the source of these data (Dong et al., VLDB 2009), taking copying into account improved the choice of authors with a richer method.

## EXP-11. Does the language filter work on labels given by people?

The filter of EXP-5 (`language.py`, version 1) runs unchanged. The claim is the text of the first tweet. Links and the names at the start of a reply
are removed. A reply labelled *support* is a confirmation, all others are not. Main analysis: discussions whose first tweet is labelled *support*.
Rivals: no filter, the same words without grammar, the small trained classifier.

1. False origins: the upper end of the 95% interval is below 5% (exact binomial or bootstrap over discussions, the worse).
2. Precision is above that of no filter.
3. The filter finds at least half of the confirmations.

**Prediction:** 1 and 2 hold, 3 fails clearly (4% in the pilot). The filter is useful only if all three hold.

## EXP-12. How often is an "original" post a copy?

EXP-2 found that a copy recorded as an origin does more harm than a lost origin. How common is it on a real platform? An **origin** here is what the record says:
a post that is not a repost and quotes no chain. Posts are compared after removing links, account names and punctuation. Two are copies if at least
60% of their pieces of 5 characters are shared (Jaccard). Copies of copies form a group. One group counts as one origin, and only different accounts count. **False origins** are recorded
origins minus groups, as a share of recorded origins. We also give identical texts only, and similarity 0.4 and 0.8.

**Prediction:** at least 10% false origins at 60%, and at least 5% with identical texts only.

Reading: a shared text shows a shared source, not who wrote first. Adapted copies (another town, another telephone number) count as copies. All posts were reported as false, so the share says nothing about ordinary posts.
In the repost trees the publishers removed quoted chains and incomplete branches, so **lost links cannot be measured**. We report only how many reposts have no words, because no text filter can help there.

## EXP-13. Does counting origins find the truth more often than counting voices?

Many bookstores list the authors of a book, often wrongly. $N$ chooses the list given by most stores, $U$ the list given by most *origins*. Nobody
recorded who copied whom, so origins are estimated: two stores share a catalogue if they have at least 10 books in common and write title and authors in
exactly the same way in at least 80% of them (the best of the seven settings on the development books). Lists are compared as sets of names, without initials. Ties count in part.

1. $U$ is right more often than $N$ on the 100 books checked by hand (95% bootstrap interval of the difference above zero).
2. $U$ beats 95% of 200 placebos, in which the stores are put into groups of the same sizes at random.

**Prediction:** both fail. On the development books the gain was 0.3 points, with an interval from -0.3 to 0.9, and the other six settings were all worse than $N$.
These development lists come in part from voting methods, which favours $N$. The 100 test books do not have this problem.

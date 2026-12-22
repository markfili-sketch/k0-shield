# Protocol, EXP-14: did the people who confirmed a story have evidence of their own?

Frozen by the commit that adds this file, `experiments/exp14_run.py` and the pilot. This is an internal freeze. The result
is published whatever it is.

## Data

The complete PHEME data for journalism (figshare 2068650, version 2): 297 English Twitter discussions about 137 stories, and 33 in
German. Annotators marked the evidence of each tweet. Annotations are CC BY, the tweets belong to their authors and to Twitter. **No text, name or id enters the
repository.** These discussions are largely the same as those of EXP-11, so this is new information and not a second sample.

Seen before the freeze: the German part, used as the pilot (12 stories), and for the English part how many first tweets have each
kind of evidence and how many stories turned out true (61) or false (30). We did not look at the two together.

## What counts as an origin

| Label of the evidence | Record |
|---|---|
| Witnessed, or picture attached | Documented origin, one for each account |
| Link given | Documented origin, one for each site. Two tweets that link the same site have one origin |
| Link that cannot be resolved, source quoted, source that cannot be checked, reasoning, none | Unknown |

Only first tweets that support the story count. $U$ is the number of documented origins of a story. $N$ is the number of its supporting messages:
first tweets and replies labelled as agreeing.

## Questions and predictions

1. **Do agreeing replies bring evidence?** Share of them that is witnessed, has a picture, gives a link or names a source. The interval resamples stories.
   Prediction: at most 30%. The pilot gave 53%, on 19 replies only.
2. **Do true stories have more documented origins than false ones?** Chance that a true story has a larger $U$ than a false one, ties count one half
   (AUC). 95% bootstrap interval above 0.5. Prediction: no.
3. **Does $U$ separate them better than counting first tweets, or all messages?** Interval of the difference above zero for both. Prediction: no.

The project never claimed that $U$ shows truth: many people can independently repeat an error (see [measures](measures.md)). Question 2 tests that warning on real stories. With 30 false
stories only large differences can be seen, so "no" will mean "not shown".

## Limits known in advance

The researchers chose the discussions, starting from much shared tweets, so the number of first tweets of a story reflects their choice as well. Many stories have one first tweet. Annotators saw what a tweet
says about its evidence, not whether the author really was there.

# The language filter: EXP-5 and Gate 1

**Result: the filter fails Gate 1 in English and in Italian. It stays off by default and we advise against using it.**
It rarely counts a denial as a confirmation, but only because it recognises almost no confirmations either.

Protocol: [protocol-exp5.md](protocol-exp5.md). Labels: [language-labels.md](language-labels.md). Data: `results/exp5-main`.

## What it does

`src/k0shield/language.py` reads one message and one claim, offline. spaCy gives words, lemmas and grammar. **spaCy does not
recognise denials or quotations**, so written rules do. They return two fields: what the message does, and where its author stands.
Doubtful messages become `ambiguity`. Then `ingest.py`:

- counts an endorsement as an event;
- puts denials, quotations and questions in a separate list, `reactions`. A denial is **not** recorded as a copy, because the person
  who denies may have their own source;
- turns the origin of a doubtful message into `unknown`, never into zero;
- keeps every guessed link as an estimate with a score. $C$ stays `missing`, because nobody has checked such links by hand.

## Results on 600 new sentences

"False origins" are messages that are not endorsements and are counted as endorsements. The limit is 5% for the upper end of
the 95% interval. "Found" is the share of real endorsements that the filter recognises.

| Language | Filter | False origins | Upper end | Found | Correct function |
|---|---|---|---|---|---|
| English | Rules with spaCy | 3.8% | 7.4% | 12.2% | 39.3% |
| English | Same words, no grammar | 31.0% | 37.7% | 70.0% | 57.7% |
| English | Small trained classifier | 26.2% | 32.7% | 50.0% | 51.0% |
| Italian | Rules with spaCy | 4.3% | 8.0% | 11.1% | 38.0% |
| Italian | Same words, no grammar | 39.5% | 46.5% | 75.6% | 54.3% |
| Italian | Small trained classifier | 21.9% | 28.1% | 24.4% | 40.3% |

On the development sentences, on which they were written, the rules were right in 98% (English) and 97% (Italian) of the cases.
On new sentences they were right in 39% and 38%. People
paraphrase, hint and joke, and written rules do not follow them.

| Hard cases, rules | English | Italian |
|---|---|---|
| Irony, correct | 1 of 20 | 1 of 21 |
| Implicit, correct | 4 of 35 | 1 of 30 |
| Quotation of a denial, correct | 17 of 30 | 14 of 30 |

None of these hard cases was counted as a confirmation. Of the 17 false origins, 6 are corrections.

## Effect on the count of origins, with 20% reactions

| Rule | False alarms, English | Campaigns detected, English | False alarms, Italian | Campaigns detected, Italian |
|---|---|---|---|---|
| Number of messages $N$ | 17.0% | 31.9% | 17.0% | 31.9% |
| $U$, no filter | 61.6% | 100.0% | 61.6% | 100.0% |
| $U$, rules with spaCy | 0.0% | 14.0% | 0.0% | 13.0% |
| $U$, reference labels | 5.3% | 96.6% | 5.3% | 96.6% |
| $U$, no filter, source written as "unknown" | 5.3% | 96.6% | 5.3% | 96.6% |

The rules remove the false alarms by removing almost everything. Their estimate of $U$ is no better than without a filter.

**What helps instead costs nothing.** If a post without a documented source is recorded as `unknown` and not as an origin,
reactions do no harm. This holds by construction, and `ingest` already does it when the source is not given.

## Conditions of Gate 1

| Condition | English | Italian |
|---|---|---|
| Agreement of two people | Not measured | Not measured |
| False origins below 5% | No | No |
| No loss of precision | Yes | Yes |
| Fewer false alarms than $N$ and than no filter | Yes | Yes |
| Better estimate of $U$ | No | No |
| Detects within 5 points of the reference labels | No | No |

## About the labels

No person labelled anything. The reference comes from an AI writer and two **simulated annotators (AI)**. On the function field all
three gave the same label to all 600 sentences. People do not agree like that on irony and hints. Three copies
of one model are close to one opinion, and sentences written to fit a label are easier to label than real ones.
We checked file access times and found no sign that the annotators opened the answer files in the repository. For the writers' drafts
the times cannot tell. **So these labels cannot stand in for agreement between two people**.
On English replies labelled by people the filter fails in the same way ([EXP-11](results-external.md)). For Italian the real error is unknown. The failure does not depend on this: it would take very different
labels to turn 12% into an acceptable share.

## Links between messages

`link` joins only long, nearly identical texts. It joined none of 2,700 pairs of different messages about the same claim, and found all copies with
a forward mark or added words, and 376 of 536 copies that had lost one word. Two witnesses who use the same words would still be joined, so the
link is an estimate. In `ingest` a mark such as "FWD:" can also make the rules read the message as a quotation, and
then no link is made.

## Use and reproduction

```
python -m pip install -r requirements-language.lock
python -m pip install --no-deps -e .
k0-shield ingest messages.json --language en
python experiments/exp5_run.py test build/exp5 --seed 1100000 --size 1000
```

The Italian model `it_core_news_sm` has a licence that **forbids commercial use** (CC BY-NC-SA 3.0). The English model has an MIT licence.

A next attempt needs messages labelled by two people, a stronger model that runs offline, and new test sentences: these ones are now known.

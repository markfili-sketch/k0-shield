# Protocol, EXP-5: the language filter (Gate 1)

Frozen by the commit that adds this file, the rules (`src/k0shield/language.py`,
`language_words.py`), the experiment script and the pilot. **The test sentences do not exist yet at
that commit.** The rules are not changed after the test sentences are read. This is an internal freeze.

## Question

When people deny, quote or question a claim, does the filter keep their messages out of the count
of independent confirmations, without losing too many real ones? English and Italian are judged apart.

## Sentences

| Set | Content | Labels |
|---|---|---|
| Development | 14 claims, 161 messages, written together with the rules | One AI author |
| Test | 30 new claims for each language, 10 messages for each claim | Majority of three: the AI writer and two simulated annotators (AI) |

The AI writer sees the labelling guide and the list of development topics to avoid, never the rules.
Each simulated annotator (AI) sees the guide, the claims and the shuffled texts, never the rules, the writer's
labels or the other annotator. Without a majority the reference is `ambiguity`. All three are
language models of the same family: **their agreement is not agreement between two people**, and
is likely higher. All sentences are invented.

## Rivals

`words` uses the same word lists without grammar. `trained` is a small spaCy classifier trained on
the development sentences. If `rules` does not beat `words`, spaCy brings no benefit.

## Effect on the count of origins

Episodes come from EXP-2 (campaign, echo, quiet), read as an information case. Every event takes a
random test sentence that endorses. Then denials, quotations and questions arrive, in equal parts,
as 10, 20 or 40% of all messages, each recorded as a post with no source, which today counts as an
origin. The filter's real label for that sentence decides what happens. Limits come from episodes
without reactions (5% false alarms). `reference` uses the reference labels. `source unknown` uses
no filter: the person who records writes "unknown" instead of "origin" for reactions.

By construction `source unknown` counts perfectly. It shows what careful recording gives without any
language model, and is not a finding.

## Conditions of Gate 1

1. Agreement between **two people** is adequate. Not measured, so **the gate cannot be passed here** and the filter stays off
   by default whatever the other results.
2. False origins: of all messages that are not endorsements, the share the filter counts as
   endorsements. The upper end of the 95% interval must stay below 5% (the worse of the exact binomial and the
   bootstrap over claims).
3. Precision of the counted endorsements is not lower than without a filter.
4. With 20% reactions, fewer false alarms than $N$ and than $U$ without a filter, and a smaller
   mean error of $U$ (95% bootstrap interval above zero).
5. With 20% reactions, campaigns detected at most 5 points less often than with the reference labels.

If one of conditions 2 to 5 fails, the result for that language is "failed". We also report errors on irony,
implicit messages and quoted denials, the stance field, and how often `link` finds near-copies or
joins two different messages. No condition depends on these.

Pilot: `results/exp5-pilot`, development sentences, 200 episodes, seeds from 1000000. The rules were
written on those sentences, so **the pilot only shows that the program runs**. Main run: seeds from 1100000, 1,000 episodes per kind.

# Protocol, EXP-16: the rival rule on real newspaper stories, once

Frozen by the commit that adds this file and `experiments/exp16_run.py`. **At that commit the data had not been downloaded**: we had read only the description of
their fields and labels. The result is published whatever it is. If the rule fails, we stop here and joining stays off.

## Rule under test

The rival of EXP-15, unchanged: `Copies(whole=False)` in `src/k0shield/copies.py`. Two texts are copies if they share at least 60% of the pieces of five
characters of the **shorter** text. In EXP-15 it found 38 of 57 copies and joined 0 of 38 independent texts, but it was not the rule under test.

## Data

COUNTER (Sharjeel, Nawab and Rayson, 2017): 600 pairs of news stories in Urdu. In each pair one story comes from a news agency and one from a newspaper. Experts labelled the second as wholly derived,
partially derived or not derived from the first. These are real publications, in a language and an alphabet that this project never used. The licence is CC BY-NC-SA 4.0: **no commercial use**,
and no text enters the repository.

A derived story leaves **one** origin behind the pair, a story that is not derived leaves **two**. Only the body of the story is compared.

## Conditions

1. Independent stories joined by mistake: the upper end of the 95% interval is below 10%.
2. At least half of the derived stories are found, wholly and partially together.
3. The number of origins is right in more pairs than if we never joined, and in more pairs than if we always joined (both 95% bootstrap intervals above zero).

The rule can be recommended as an option only if all three hold. It would stay off by default even then, because every link is a guess.

**Predictions:** 1 holds. 2 and 3 fail, because a newspaper that takes only part of a story, or edits it, shares less than 60%.

## Limits known in advance

"Not derived" is the judgement of experts who read the texts, not knowledge of what the newspaper really did. Longer texts share more pieces by chance. Pairs of one agency and one
newspaper are simpler than a stream of posts.

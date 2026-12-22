# Protocol, EXP-15: does joining equal texts repair the count of origins?

Frozen by the commit that adds this file, the rule (`src/k0shield/copies.py`) and `experiments/exp15_run.py`. This is an internal freeze.
The result is published whatever it is.

## Question

EXP-12 found many copied posts recorded as originals. The idea of joining equal texts comes from those Weibo posts, so they cannot test it. We test it on texts where
**the true origins are known**, because people were told how to write them.

## The rule

A post becomes a copy of the most similar earlier text if they share at least 60% of all their pieces of five characters (level of EXP-12, unchanged). The link carries a score,
so the measures become `estimated`. Texts under 20 characters are never joined. A parent or a source name written by a person is never changed. It is
refused in the domain `cyber`: in a campaign many people really receive the same email, and joining them would hide the campaign. It is off by default.

## Data

- **Answers.** 95 short answers by 19 people to five questions (Clough and Stevenson 2011), with the five Wikipedia texts they could copy.
  Labels: copied, changed a little, rewritten, independent (38). True origins of a question: the Wikipedia text and every independent answer. We use a copy offered by an online course. It states no licence,
  so no text enters the repository.
- **Tweets.** The 297 first tweets of PHEME. Tweets about different stories cannot be copies of each other.

Seen before the freeze: the labels and their numbers, not the texts of the answers. The program ran only on invented texts. The tweets were used in EXP-11 and EXP-14, where another rule joined 2 of 261.

## Conditions

1. At most 1 of the 38 independent answers is similar to another text of its question.
2. The mean error of $U$ is smaller than without joining in all five questions (200 random orders of arrival, Wikipedia first).
3. At least half of the 57 copies are found (29).

The rule can be **recommended** only if all three hold. With condition 2 alone it stays an option.

**Predictions:** 1 and 2 hold, 3 fails, because people who copy also shorten, and a short piece of a long text shares few of all the pieces. At most 3 tweets are joined across stories.

A rival rule divides by the pieces of the shorter text only. It should find more shortened copies. If it does better here, that is an idea for a next test, not a
reason to change the rule now.

## Limits known in advance

These are exercises by students, not posts. Five questions are few. The rule can never find a story told again in new words.

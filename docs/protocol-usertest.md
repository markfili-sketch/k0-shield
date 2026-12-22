# Protocol of the test with people

**State: open online since 22 December 2026, no result yet.** The rule below was fixed before the first answer. Until people do, we do not know whether K0 Shield helps anybody.

## Question

Two groups see the same messages and the same information about where each one comes from. Group B also sees the summary of K0 Shield. Does the
summary help to tell many sources from one repeated message?

## How to run it in ten minutes

1. Give each participant `usertest/index.html`. It opens without internet and works on a phone. It says what happens to the answers, asks for
   consent and draws the group by lot. Do not say which group is which.
2. At the end the participant saves a file and gives it to you. It holds the answers, seconds per case and an optional note. No name, no address, no
   exact date.
3. Put the files in one folder and run `python usertest/score.py FOLDER`.

Participants are adults, take part freely and may stop at any time. They must not have read this file or the cases. Do not test employees who
might feel obliged by their employer. Do not publish single files, and read the notes for names before you store them. Universities and companies may ask
for an ethics review first.

## Online version

Written before the first answer. The same test is open to any adult at [k0lab.com/test](https://k0lab.com/test/) and
[k0lab.com/it/test](https://k0lab.com/it/test/). The cases, questions, lot and scoring are those of this repository. These things differ:

- The participant presses a button and the answers are stored privately, instead of being saved as a file. The page says so before it asks for consent.
  Nothing is sent before that button.
- There is no optional note, so no free text is stored. What is stored: group, language, answers, sureness, seconds per case and the time of arrival. The
  hosting company handles network addresses, and they are not stored with the answers.
- In the Italian version the names of the groups and of the document are translated too.
- Until both groups have 25 people the author can see only how many took part. The result is computed once, on all the answers present when the author first
  sees that both groups are complete. Later answers do not count.

Two limits are added. The participants chose to come, often from places where people care about security or false news. And nothing stops somebody
from answering twice or at random, because recognising people would need data that we do not collect.

## Measures

Six invented cases, three about emails and three about news: two with one source, two with many, one with two, one where nobody can know.

| Measure | Role |
|---|---|
| Share of cases with the right number of sources | Main |
| Echo taken for four or more sources | Second |
| Checks a source first | Second. The summary of group B says so openly, so it shows whether people follow it, not whether they understand |
| Thinks that the messages prove the claim | Harm. It must not rise in group B |

## Rule, fixed in advance

At least **25 people per group**, all finished. That number finds a difference of 20 points with 80% power if the
shares vary by 25 points between people ($16\cdot0.25^2/0.20^2=25$). The summary *helped* only if the 95% bootstrap interval of the difference in the main measure is above zero,
a two-sided permutation test gives less than 0.05, and the harm measure did not clearly rise. Otherwise we say *no benefit shown*. We do not add people
after looking at the result. With fewer people the program gives numbers and no conclusion.

## What it could not show, even if it goes well

Six short invented cases on a screen are not a working day. The people invited by one author are not a random sample. Choosing an answer is not acting.

## Rehearsal

Language models took the test as text to see whether the instructions, the cases and the scoring work: `results/usertest-rehearsal/`. It found one unclear word, *source*, now explained in the instructions. Their files are marked `simulated`, the
program refuses to mix them with people and gives them no verdict. **This is not a user test.**

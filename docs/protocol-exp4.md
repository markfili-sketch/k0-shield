# Protocol, EXP-4: invented origins

Frozen by the commit that adds this file and the pilot (150 episodes per cell, seeds from 890000). The main
run starts after that commit. This is an internal freeze.

## Question

EXP-2 damaged origins at random. Here somebody invents them on purpose, to make one source look like several. Which of the six measures move, and
can any of them tell invented origins from real confirmation?

## What is already certain

- A forger who places invented origins **exactly as real ones would be** leaves records with the same distribution. No
  measure of the records can see it ([LEM-7](measures.md#lem-7-records-alone-cannot-expose-a-careful-forger)). This arm only checks the program.
- $U$ counts the invented origins. The checkers of EXP-3 are passed with **one**. The alarm of EXP-2 with its clean limit ($U>9$) rings with **nine**.
- $C$ grades estimated links. An invented origin has no link, so $C$ stays `missing`.

The open question is what a **careless** forger leaves behind.

## Design

Real episodes have one first origin and 1, 3 or 10 more, repeated by others as usual. Forged episodes have one true origin and the same number of invented ones, so
$U$ is always equal. Size, times and departments are drawn as in EXP-2. 1,000 episodes per cell, seeds from 900000.

| Forger | Invented origins |
|---|---|
| careful | Placed and repeated like real ones |
| unfollowed | At random times, but nobody repeats them |
| burst | One after the other, in one department, and nobody repeats them |

$V$ is the fastest rise of origins between two windows of 10 minutes. The other measures use the whole hour.

## Reading

For each measure we estimate the chance that a forged episode has a higher value than a real one (ties count half) with a 95%
bootstrap interval. At 0.5 the measure is blind, at 0 or 1 it separates perfectly.

- **Blind**: the interval lies within 0.45 and 0.55.
- **Clear signal**: the interval lies wholly below 0.40 or above 0.60.
- **Weak or undecided**: anything else.

There are 45 intervals and no correction, so a single weak signal means little.
In the pilot, $H_S$ was low for both careless forgers and the other measures were near 0.5.

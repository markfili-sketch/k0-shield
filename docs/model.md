# The model of spreading

A network has $n$ people. Ties are mutual, never repeated, never from a person to
themselves. Starters share at step 0. A person shares at step $t+1$ if at least $k$ **different** neighbours
shared by step $t$. Sharing is permanent.

$$S_{t+1}=S_t\cup\{\,i:|N(i)\cap S_t|\ge k\,\}$$

One neighbour who repeats a message ten times counts once. The model describes sharing. It
does not describe belief, truth or danger.

## Checkers

Every starter has an *origin*. Starters who repeat the same source have the same origin. A person who starts to share
carries all the origins of the neighbours who already shared.

A **checker** shares only if at least $k$ different neighbours share **and** those neighbours together carry at least $k$
distinct origins. We assume that checkers always see the true origins, which is the best case for them.

## THM-4. One origin

**Statement.** If the starters have fewer than $k$ distinct origins in total, no checker who is not a starter ever
shares.

**Proof.** Carried origins are unions of origins of starters, so no set of neighbours carries $k$ of them. $\square$

## THM-5. All origins distinct

**Statement.** If all starters have different origins, checkers change nothing: the steps are the
same whoever checks.

**Proof.** We show by induction on the step that everybody who shares without being a starter carries at least $k$ origins.
Take a person $i$ with at least $k$ neighbours who already share. If all these neighbours are starters, they carry at
least $k$ different origins. Otherwise one of them is not a starter and carries at least $k$ by induction. In both
cases the condition of a checker holds as soon as the condition on contacts holds, and $i$ carries at least $k$. $\square$

**Reading.** In this model, checking origins costs nothing when the sources really are different. It also shows the limit:
once $k$ origins have mixed in one person, that person passes every later check. Whoever can invent $k$ origins defeats the checkers.

Both statements are elementary. Review: self-review. Checked on random networks in `tests/`.

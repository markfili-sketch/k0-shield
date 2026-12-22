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

# Extensions of version 2

EXP-1 to EXP-4 use only what stands above. The rest is used by EXP-6 to EXP-9.

## Own thresholds and directed ties

Person $i$ has a threshold $k_i$. On a directed network $N(i)$ is the set of people whom $i$ **hears**, so an arc from
$j$ to $i$ means that $j$ can influence $i$ and not the reverse.

$$S_{t+1}=S_t\cup\{\,i:|N(i)\cap S_t|\ge k_i\,\}$$

A checker $i$ asks for $m_i$ distinct origins behind the neighbours who already share. If nothing else is said, $m_i=k_i$. This
gives back the model above when all thresholds are equal.

## THM-20. Checkers with own thresholds

**Statement.** Let $k_*=\min_i k_i$, on a directed or undirected network.

1. If the starters have fewer than $m_i$ distinct origins in total, checker $i$ never shares, unless $i$ is a starter.
2. If all starters have different origins and $m_i\le k_*$ for every checker, checkers change nothing.

**Proof.** (1) Carried origins are unions of origins of starters. (2) As in THM-5, by induction on the step: everybody who shares
without being a starter carries at least $k_*$ origins. A person $i$ who meets the threshold has at least $k_i\ge k_*$ sharing
neighbours. If they are all starters, they carry at least $k_*$ different origins. Otherwise one is not a starter and carries at
least $k_*$ by induction. So $m_i\le k_*$ holds for the origins heard whenever the threshold is met. $\square$

**The condition in part 2 is needed.** One starter speaks to two people with threshold 1. Both repeat it to a checker with threshold 2
who wants two origins. The checker hears two people and one origin, and does not share, even if other starters with other origins exist
elsewhere. Without checking, this person would share. So with easily convinced people around, checking can stop a message that does have
independent sources. EXP-7 measures how often.

## Reversible sharing

This is a different model, in its own module (`src/k0shield/reversible.py`). Permanent sharing stays the rule everywhere else. Let $x_i(t)=1$ if $i$ shares at step
$t$ and $c_i(t)=|\{j\in N(i):x_j(t)=1\}|$. With $0\le \mathrm{off}_i\le \mathrm{on}_i$,

$$x_i(t+1)=1\iff c_i(t)\ge\begin{cases}\mathrm{on}_i&x_i(t)=0\\ \mathrm{off}_i&x_i(t)=1.\end{cases}$$

People who are *held* share at every step. With $\mathrm{off}=0$ and nobody held this is permanent sharing. We keep the whole
history, because the first step at which somebody shares does not describe a run that can go back.

## THM-21. Reversible runs settle or alternate

**Statement.** On an undirected network, whoever is held, a run ends in a state that stands still or in two states that alternate.

This is a known result on symmetric threshold networks (REF-010). The proof for this rule is THM-005 of SOCIAL MATTER (REF-007): with $w=A+\operatorname{diag}(\mathrm{on}-\mathrm{off})$ and
$b_i=\mathrm{on}_i-\tfrac12$, the energy $E(t)=-\sum_{ij}w_{ij}x_i(t)x_j(t-1)+\sum_i b_i(x_i(t)+x_i(t-1))$ falls by at least $\tfrac12$ whenever
$x(t+1)\neq x(t-1)$, and it takes finitely many values. The symmetry of $w$ is needed: on a directed ring of five people with on = off = 1, one
message goes round for ever with period five.

## State of the extensions

| ID | Statement | Proof | Checks | Review |
|---|---|---|---|---|
| THM-20 | Checkers with own thresholds | Complete | 100 random directed networks, counterexample as a test | Self-review |
| THM-21 | Period 1 or 2 | Known, proof by reference | 75 random networks, all runs of EXP-8 | Self-review |

# Repetition or Confirmation? Origins, Networks and a Negative Result for K-Theory

**Markiyan Filipchuk**, K₀ Lab ([k0lab.com](https://k0lab.com)). Draft of version 2, 22 December 2026. Not peer reviewed. Most data are synthetic, and six experiments use data of other people.

## Abstract

A hundred reports can be a hundred confirmations, or one message that travelled. K0 Shield is an open laboratory for
telling the two apart. It separates six measures of a stream of reports and studies them with ten simulated experiments whose
protocols were frozen before the main runs. First, we ask whether the operator K-theory of a network, computed exactly, helps to
predict spreading. It does not: on 1,500 new networks it changes the mean error by 0.02 points (95% interval
−0.02 to 0.07), far from the one point we had required. We also show why a careless comparison could mislead, since the size of the torsion of $K_0$ is a
spectral quantity. Second, counting origins still separates wide campaigns from echoes when most origins are lost, if the alarm is tuned on data
of the same quality. Copies that pass for originals are worse: with 10% of them and an alarm tuned on clean data, false alarms
rise to 19%. Third, when some people require two distinct origins before sharing, an echo stops with 40 to 50% of random checkers. Whether it is better to
start with the people who connect groups depends on the network, and a second origin defeats most of the defence. Fourth, no measure can expose a forger who places invented origins with care, while a careless one lowers the entropy of the origins. Checking two sources in person does what the records cannot.

Version 2 adds six simulated experiments. K-theory fails again on directed and on uneven networks. When people differ, random checkers are much weaker than the third experiment suggested, and the best connected people are the ones who should check. An alarm on origins rings earlier than one on volume, but becomes unsafe when disguised copies grow more common. A language filter built on rules fails in English and in Italian.

Six experiments use data of other people. The filter fails again on labels given by people. Two thirds of 28,814 reported posts recorded as originals repeat the text of another account, but joining equal texts misses most shortened or edited copies. On 100 books, counting origins finds the truth no more often than counting voices, as far as we can show. In 137 stories on Twitter most agreeing replies cite some evidence, against our prediction, and the number of origins does not separate true stories from false ones. Effectiveness with real people has not been tested, and we claim no protection.

## 1. Question

In experiments, people judged a claim repeated from one primary source about as credible as a claim with several independent sources
[REF-004]. The confusion matters wherever reports pile up. Our main example is a company where employees
report a suspicious email: did many people receive it, or did one warning go around? The second example is news in online communities.

The work joins two earlier projects. SOCIAL MATTER studied how messages spread when a person needs confirmation from two contacts
[REF-007], a rule known as complex contagion [REF-005]. K₀ Lab studies K-theory. A natural but speculative idea was that
invariants from K-theory could describe networks well enough to predict spreading. We test it and report the answer.

## 2. Origins and six measures

Each event names the event it repeats, or is a documented origin, or has an unknown origin. For a time window we compute
the volume $N$, the number of documented origins $U$, the entropy between groups $H_G$, the entropy of the known origins $H_S$, their rate of change $V$,
and a calibrated confidence $C$ in estimated links. A value that cannot be computed is *missing*, never zero.

If $T$ chains stay open, the true number of origins $U^*$ satisfies $\max(U,1)\le U^*\le U+T$, provided that the known links are right
([proof](../docs/measures.md#lem-6-bounds-when-origins-are-lost)). So a report can say "between 2 and 6 origins" and not a false exact number.

## 3. Networks and K-theory

Let $A$ be the adjacency matrix of a network without isolated people, with every tie read as two opposite arrows. For the $C^*$-algebra of this graph
[REF-001, REF-002],

$$K_0\cong\operatorname{coker}(I-A^{T}),\qquad K_1\cong\ker(I-A^{T}),$$

and here $A^T=A$. The Smith normal form gives both groups exactly.

**The size of the torsion is spectral.** If $\det(I-A)\ne0$ then $|K_0|=|\det(I-A)|=\prod_i|1-\lambda_i|$, which depends only on the eigenvalues of $A$. The
proof is one line from the Smith form, and the [full version](../docs/ktheory.md) treats the case with a kernel. If only the model with K-theory received this number,
it could win for a reason that has nothing to do with K-theory. We gave it to both models. All 6,600 networks of our experiment had a
nonzero determinant, so for them this caution covers the whole size of the group. What remains to $K_0$ is its shape: the number of cyclic factors, the largest one, and the
primes that divide them.

Two facts limit what we can expect. $K_0$ does not see who starts, while the start can decide everything. And for random
graphs, cokernels of related matrices follow universal random laws [REF-003], which suggests that much of the shape is noise. This second remark is a heuristic, because our networks are not those of the theorem.

## 4. Experiment 1: does K-theory improve predictions?

**Design.** 6,600 networks of 200 people in four groups. The share of ties between groups varies from 2 to 70%, and in half the networks ties inside groups are partly rearranged, as in
study 3 of SOCIAL MATTER. For each network, 512 starts of three people in one group, threshold 2. The outcome is the percentage of starts that
reach at least half of the people outside that group. Gradient boosting learns on 3,000 networks and predicts 1,500 new ones, and 2,100 more from three families it has never seen. We
[froze](../docs/protocol-exp1.md) the learner, the measures and the threshold of one point before the main runs.

![Prediction error and gain from K-theory](../figures/exp1.png)

| Predictors | Mean error, points |
|---|---:|
| Average only | 21.05 |
| K-theory only | 19.39 |
| Cross-group ties and spread of degrees | 6.76 |
| All classic measures (B2) | 3.17 |
| Classic measures and K-theory (B3) | 3.14 |

**Result.** K-theory removes 0.02 points of error (95% interval −0.02 to 0.07). The whole interval is below one point, so by our rule it is **not useful**. Every other comparison
in the protocol gives the same verdict: three other outcomes, three other families, two other learners, and single runs observed up to step 2.

**Could the test have seen an effect?** Yes. We added to the outcome an artificial effect of plus or minus 5 points that only $K_0$ carries. The same analysis found a gain of 2.51 points (2.34 to 2.68). With
an effect of 2 points it found 0.51, clearly above zero but below our threshold. So small effects may exist without being useful.

**An exception worth stating.** In the family where groups have different numbers of ties, K-theory removed 0.52 points (0.42 to 0.61), below the
threshold but above zero. An exploratory check, made after seeing the results, traces it to one column, the largest cyclic factor, which alone gives 0.45. When each test network receives the largest factor *of another network* of the same family, 0.40 remains. So most of the gain does
not come from knowing the group of a network. It comes from a shift common to the whole family, which happens to correct a model that predicts 4.8 points too high there.

## 5. Experiment 2: how good must the provenance be?

**Design.** Invented episodes of 60 minutes in eight departments. In a *campaign* 20 to 80% of the reporters received the email. In an *echo* one to three did, and the rest forwarded
the warning. Size, times and departments follow the same distribution, so volume cannot separate them. It is therefore **expected** that origins win on
perfect data. We ask how they fail. An alarm rings when a measure passes a limit, set for at most 5% of false alarms
([protocol](../docs/protocol-exp2.md)).

![Detection when origins are lost or false](../figures/exp2.png)

| Damage | Limit tuned on | Campaigns detected | False alarms |
|---|---|---:|---:|
| None | Clean data | 95.2% | 0.0% |
| 60% of origins lost | Same quality | 89.4% | 3.1% |
| 60% of origins lost | Clean data | 63.0% | 0.0% |
| 90% of origins lost | Same quality | 73.6% | 5.5% |
| 90% of origins lost | Clean data | 3.4% | 0.0% |
| 10% of copies look original | Same quality | 91.1% | 3.7% |
| 10% of copies look original | Clean data | 97.8% | 19.3% |
| 20% of copies look original | Clean data | 98.5% | 38.1% |

Counting reports detects 9.0% of the campaigns in every row, by construction.

**Result.** With a limit tuned on data of the same quality, counting origins beats counting reports at every level we tried, up to 95% of origins lost and up to 40% of false origins. With a limit tuned on clean data the two kinds of damage fail
in opposite ways. Lost origins make the alarm quiet: it misses campaigns but does not ring for echoes. False origins make it ring for echoes, and it becomes unsafe by our definition from
10%. In practice, an honest "unknown" is better than a wrong guess. Using the upper bound $U+T$ as an alarm is also a mistake: with 20% of origins lost and a clean limit it rings for
75.7% of the echoes.

**Independent is not dangerous.** Harmless newsletters, reported independently, trigger the origin alarm as often as campaigns (95.2% on clean data). The measure says how many people saw something themselves. A person must decide
what it is.

## 6. Experiment 3: who should check the origins?

**Design.** In the networks of SOCIAL MATTER a person shares after hearing a message from two contacts. *Checkers* also ask that those contacts carry two distinct origins. Five people
start, with 1, 2 or 5 origins behind them ([protocol](../docs/protocol-exp3.md), 3,000 networks, 198,000 runs).

Two cases are [proved](../docs/model.md#thm-4-one-origin), not simulated. With one origin a checker never shares. With five different origins checkers change nothing at all, because the first people who share already carry two origins. In this
model, checking costs nothing when sources really are different.

![Cascades as more people check](../figures/exp3.png)

**Result.** With one origin, cascades disappear when 40% (at 10% cross-group ties) or 50% (at 20%) of random people check. At 50% cross-group ties, 0.4% of cascades remain with 50% of checkers. Is it better to start with the *bridges*, the people with most ties to other
groups?

| Cross-group ties | Checkers | Extra echoes stopped by bridges first, points | Interval (98.33%) |
|---:|---:|---:|---:|
| 20% (primary) | 30% | 59.8 | 55.7 to 63.7 |
| 10% | 10% | 60.3 | 56.5 to 64.2 |
| 50% | 30% | −16.2 | −20.6 to −12.0 |

When groups are fairly closed, bridges are the right place. When half of all ties cross the groups, choosing them is *worse* than choosing at random. Our explanation, which we did not test, follows the two steps of SOCIAL
MATTER, where spreading peaks at an intermediate share of cross ties, as known before [REF-006]: with few cross ties the message fills its group and fails at the border, so the border is the place to stop it. With many, it struggles to fill its first group, and there people with many outside ties matter least.

**Read this with [experiment 7](#10-experiments-6-to-9-networks-closer-to-real-ones):** when people differ, random checkers are weaker than this.

**The limit.** Two origins are enough to pass. When everybody checks and a second origin exists, cascades return in 83.3%, 89.5% and 77.5% of the networks at 10, 20 and 50% cross-group ties. Whoever can invent a second source defeats most
of this defence.

## 7. Experiment 4: can the measures see an invented source?

**What is certain.** Records say that an event is an origin, not whether that is true. The same records fit several real sources, or one real source and some inventions, so **no measure of the records can expose a careful
forger** ([proof](../docs/measures.md#lem-7-records-alone-cannot-expose-a-careful-forger)). One invented origin passes the checkers of experiment 3. Nine ring the alarm of experiment 2 with its clean limit.

**Design.** A careless forger may leave traces. We compared 1,000 real and 1,000 forged episodes with the same $U$, for 1, 3 and 10 invented origins ([protocol](../docs/protocol-exp4.md)). Nobody repeats the invented origins, which appear either at random times
or in one burst from one department. The table gives the chance that a forged episode has *lower* $H_S$ than a real one. At 50% a measure is blind.

| Invented origins | Random times | One burst | Careful forger |
|---:|---:|---:|---:|
| 1 | 69.5% | 69.9% | 48.3% |
| 3 | 81.5% | 81.0% | 48.4% |
| 10 | 87.0% | 86.6% | 50.9% |

**Result.** Only $H_S$ gives a clear signal, and only against careless forgers. $V$ and $H_G$ move a little, $N$ and $U$ do not help, and $C$ is missing because an invented origin has no link to grade. With one
invented source, the case that matters most, even $H_S$ orders the pair wrongly three times in ten. It is a reason to look closer, not proof. A real source that nobody repeats looks the same.

**What does help.** Contact the claimed sources. If only one is real, checking any two exposes an invention, however many there are
([proof](../docs/measures.md#lem-8-what-checking-origins-in-person-proves)). This holds when a check never confirms an invention, so the contact must use a channel that the forger does not control. We did not test it with people.

## 8. Experiment 5: can a language filter count for us?

Not every message about a claim confirms it. Some deny it, quote it or ask. We wrote rules on top of spaCy that label what a message *does* and where its author *stands*, in English and in Italian,
and froze the pass mark before the test sentences existed ([protocol](../docs/protocol-exp5.md), [full results](../docs/language.md)). Denials, quotations and questions get a count of their own. They are neither confirmations nor copies, since somebody who denies a claim may have a source of
their own.

| 600 new sentences | English | Italian |
|---|---:|---:|
| Other messages counted as endorsements (upper end of the 95% interval must stay below 5%) | 3.8% (up to 7.4%) | 4.3% (up to 8.0%) |
| Real endorsements recognised | 12.2% | 11.1% |
| Campaigns detected with 20% of reactions | 14.0% | 13.0% |
| The same, with the reference labels | 96.6% | 96.6% |

**Result.** The filter **fails** in both languages and stays off by default. On the sentences used to write them the rules were right in 98% and 97% of the cases, on new ones in 39% and 38%. They are safe
only because they recognise almost nothing.

**About the labels.** No person labelled anything. An AI writer invented the sentences, and two *simulated* annotators, also AI, labelled them. They agreed on the function of every sentence, as people do not, so they are close to one opinion.
Agreement between two people was not measured, and the error on real messages is unknown.

## 9. Experiment 10: do origins ring earlier?

**Design.** In experiment 2 volume had no chance. Here real confirmations are larger on average, so volume is a serious rival. We compare an alarm on $N$ with a logistic model on
$U$, $H_S$ and $V$, both set for about 4% false alarms, in two separate domains: emails (60 minutes, 30% of origins lost) and news (72 hours, 60% lost).
2,000 episodes per kind ([protocol](../docs/protocol-exp10.md)). The gate had four conditions. The last asks that the alarm stays under 10% false alarms when copies pass for origins more
often than in the data used to set it: 10% of copies instead of 2% for emails, 15% instead of 5% for news.

![Detection and false alarms of the two rules](../figures/exp10.png)

| | Emails | News |
|---|---:|---:|
| Detected by volume | 35.1% | 29.1% |
| Detected by origins | 96.5% | 75.0% |
| Missed by origins, of 2,000 | 70 | 499 |
| Detected by both, of 2,000 | 703 | 573 |
| Lead of origins on these | 26.5 (25.6 to 27.4) minutes | 33.1 (32.0 to 34.3) hours |
| False alarms of origins | 3.8% | 4.4% |
| The same, with more disguised copies | 23.2% | 27.5% |

**Result.** Origins ring earlier and more often at the same rate of false alarms, in both domains. But the alarm **fails the last condition** in both. When disguised copies become more common and nobody notices, false alarms
rise to about one episode in four. Under the first three conditions alone the gate would have been passed. So we do not offer an alarm: the tools show the measures, set no limit, and leave the judgement to
a person. Using the limits of emails on news also fails, for volume above all (28.4% false alarms), so each domain needs its own.

A rumour with ten well placed invented witnesses rings in 43.4% of the cases, as experiment 4 predicts. The sizes and shares of the episodes are our choices: the experiment says what happens if records look like this, not how often they do.

## 10. Experiments 6 to 9: networks closer to real ones

So far everybody had similar ties, the same threshold, and could not stop. Here we drop these assumptions one at a time. [Full results](../docs/results-networks.md), with the four protocols.

![Echoes among people who do not check, and the gain from K-theory in three regimes](../figures/networks.png)

**K-theory again (9).** We repeated experiment 1 on 11,100 networks, directed or with very uneven ties, and with the $K_0$ and $K_1$ of the directed graph [REF-008]. On 1,500 new networks the gain is −0.04 points (−0.07 to −0.01) for directed networks and −0.03 (−0.06 to 0.00) for uneven ones.
We had asked for more than 1. The instrument works: under an artificial parity rule, where [a proof](../docs/ktheory.md#thm-22-a-rule-in-which-k_0-must-count) says that $K_0$ decides the answer, the same analysis removes 20.8 and 27.2 points of error.
It would miss an effect of 2 points. $K_0$ has now failed in three regimes of threshold spreading. This is evidence about simulated networks, not a theorem.

**Checkers among people who differ (7).** Where ties are uneven, *who* checks matters most. With 20% of checkers, choosing the best connected first instead of at random removes 96.8 points of cascades (95.3 to 98.1). People who are easily convinced help the echo: with 40% of checkers
a strong mix of thresholds adds 42.2 points (38.2 to 46.4) at the same average. And checking is no longer free: in that mix, up to 7.8% of true messages with five sources stop when everybody checks.

**This corrects experiment 3.** A cascade there means half of *all* outsiders. Checkers never share an echo, so with many checkers a cascade becomes almost impossible, however far the echo goes among the others. We noticed this after the main runs. Measured only among people who do not check, with half of the people
checking at random and 20% cross-group ties, an echo still reaches 3% of them in the networks of experiment 3, but 66% when ties and thresholds are uneven. By this stricter measure random checkers must be 40 to 80%, depending on the setting. This part is exploratory.

**When people can stop (8).** We start from the worst case, everybody shares, and let people stop. With threshold 2 to start and 1 to go on, 98.6% must stop at once if they may start again, and 94.7% must stop for good. Stopping the source changes nothing once the message has spread.

**Triangles or distance (6).** Earlier studies changed both at once. In 600 sets of four networks each person kept the same number of ties into every group, and only the arrangement changed. At 20% cross-group ties more triangles inside groups add 4.0 points of cascades (3.8 to 4.2) and
a longer mean distance removes 1.2 (0.9 to 1.4). At 10% a longer distance *adds* 2.3 points (1.4 to 3.3), and nothing can be claimed for triangles. The effects are small, and distance has no fixed sign.

## 11. Experiments 11 to 16: data of other people

So far everything was invented here. These six use texts, labels and records from outside, with a protocol frozen after a pilot ([terms and protocol](../docs/protocol-external.md), [results of 11 to 13](../docs/results-external.md), [14](../docs/results-exp14.md), [15](../docs/results-exp15.md), [16](../docs/results-exp16.md), [summary](../docs/external-summary.md)). Only totals are in the
repository.

**The filter on labels given by people (11).** On 4,186 replies from 264 Twitter discussions about rumours, only 13% of the replies support the rumour. The frozen filter counts 3.0% of the others as confirmations (up to 4.1%) but finds only 10.8% of the confirmations. So
experiment 5 did not fail because its labels came from AI. This covers English only.

**Originals that are copies (12).** Among 28,814 Weibo posts reported as false and recorded as originals, 67.5% repeat the text of another account when 60% of the text must match, and 20.4% when it must be identical. One notice was published by 3,982 accounts, each as a post of its own. The platform
would record 3,982 origins. This is the error that experiment 2 found most harmful. The share holds for posts reported as false, not for ordinary ones, and it is not the same quantity as the 10% of experiment 2.

**Counting origins to find the truth (13).** Online bookstores list the authors of a book, often wrongly. On 100 books checked by hand, the list with most *origins* is right 82.8% of the time and the list with most stores 80.0%. The interval of the difference goes from −0.5 to 6.5 points, so
**no benefit is shown**. Joining too many stores into one origin does harm.

**Evidence in the replies (14).** In 137 English stories on Twitter other researchers marked which tweets cite evidence. We had predicted that at most 30% of the agreeing replies would. **We were wrong:** 63% do (408 of 645, interval 57% to 70%). So an agreeing reply is not always an echo, and treating
every reply as a copy loses real sources. But the number of documented origins does not tell true stories from false ones: a true story has the higher count with chance 0.56 (0.45 to 0.67, where 0.5 is a coin toss). With 61 true and 29 false stories only a large difference could be seen. Nobody
checked the evidence itself, and the discussions largely overlap with those of experiment 11.

**Joining equal texts (15 and 16).** Would it repair the count to join posts with equal texts? On 95 answers written by people who were told to copy, rewrite or answer alone, our rule joined none of the 38 independent answers but found only 6 of the 57 copies. It **fails** and stays off. It suits whole messages passed on, as in experiment 12, and misses
shortened ones. A second rule, which divides by the shorter text, looked better there, so we froze it and tested it once on 600 pairs of real newspaper stories in Urdu. It fails too: it found 106 of 423 derived stories (25.1%) and joined 6 of 177 independent ones.

## 12. Limits

- **Nobody has tested this with people.** We do not know whether seeing $U$ changes a decision. K0 Shield is a laboratory and a set of tools, not a proven defence.
- Experiments 1 to 10 use synthetic data. Experiments 11 to 16 use outside data for a few parts only, and none of it is business email. Real chains must be reconstructed, and that is the hard part. Our checkers always see true origins, the best case.
- Ten accounts run by one person look like ten origins.
- Experiments 1 and 9 cover networks of 200 people and one rule of spreading. They do not say that K-theory is useless for networks in general.
- Experiment 4 has two simple careless forgers. Others may leave different traces, or none.
- In experiment 2 the episodes were built so that volume fails. Real echoes and campaigns may differ in volume or time, which would help volume.
- Freezing the protocols was internal, not an external registration. All reviews are self-reviews. We claim no new theorem.

## 13. Reproduction

`make exp1` to `make exp10` repeat the experiments and compare the files (experiment 5 has its [own steps](../docs/language.md#use-and-reproduction)). A second implementation, which shares only the network generator and the recipe of the starting positions, checked all 6,600 networks for the algebra, 40 networks
(61,440 runs) for the spreading of experiment 1, and all 198,000 runs of experiment 3. Experiments 2, 4 and 10 have a second implementation that shares only the recipe of the random draws. It gives the same numbers, apart from the bootstrap intervals, which it leaves out, and
the logistic model of experiment 2, whose alarm rates agree within 0.8 points because the first program stopped its solver early.
Experiments 6 to 9 have [their own checks](../docs/results-networks.md#checks). Experiments 11 to 16 need [data that we do not distribute](../docs/results-external.md#reproduction), and a second program agrees on their counts. The rules of the language filter have no second implementation. The numbers in this text are compared with the
saved results by `tests/test_paper.py`.

## References

- **REF-001** I. Raeburn, W. Szymański. Cuntz–Krieger algebras of infinite graphs and matrices. *Trans. Amer. Math. Soc.* 356 (2004), 39–59. [doi](https://doi.org/10.1090/S0002-9947-03-03341-5)
- **REF-002** T. M. Carlsen, S. Eilers, M. Tomforde. Index maps in the K-theory of graph algebras. [arXiv:1011.4154](https://arxiv.org/abs/1011.4154)
- **REF-003** M. M. Wood. The distribution of sandpile groups of random graphs. *J. Amer. Math. Soc.* 30 (2017). [doi](https://doi.org/10.1090/jams/866)
- **REF-004** S. R. Yousif, R. Aboody, F. C. Keil. The Illusion of Consensus. *Psychological Science* (2019). [doi](https://doi.org/10.1177/0956797619856844)
- **REF-005** D. Centola, M. Macy. Complex Contagions and the Weakness of Long Ties. *American Journal of Sociology* (2007). [doi](https://doi.org/10.1086/521848)
- **REF-006** A. Nematzadeh, E. Ferrara, A. Flammini, Y.-Y. Ahn. Optimal Network Modularity for Information Diffusion. *Phys. Rev. Lett.* 113 (2014), 088701. [doi](https://doi.org/10.1103/PhysRevLett.113.088701)
- **REF-007** M. Filipchuk. SOCIAL MATTER, version 0.3.0 (2026). [Repository](https://github.com/markfili-sketch/social-matter)
- **REF-008** D. Drinen, M. Tomforde. Computing K-theory and Ext for graph C*-algebras. *Illinois J. Math.* 46 (2002). [arXiv:math/0103036](https://arxiv.org/abs/math/0103036)

What we read of each source is noted in [references.bib](../literature/references.bib). For several it was only the abstract.

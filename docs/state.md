# Decisions and state

## Decisions

| ID | Decision | Reason |
|---|---|---|
| D-1 | Separate repository | The two source projects stay as they are |
| D-2 | `log_pdet` belongs to the classic measures | The size of the torsion of $K_0$ is spectral (THM-1) |
| D-3 | $K_0$ gets seven columns, more than the original specification | The test should favour K-theory if in doubt |
| D-4 | Main example: suspicious emails. Second: news in communities | More concrete and less delicate |
| D-5 | The experiments build on studies 2 and 3 of SOCIAL MATTER | Study 1 compared two shares on opposite sides of the peak |
| D-6 | A structure of 15 roles is postponed. The language filter (EXP-5) was built in version 2 | One person works here |
| D-7 | No license yet. The demo and the test with people are online at [k0lab.com](https://k0lab.com/) | Choice of the author |
| D-8 | $K_0$ of EXP-1 is reported as not useful and stays in the repository | A negative result is a result |
| D-9 | Four stages with a file format each ([contracts](contracts.md)) | A stage can fail or be left out without touching the others |
| D-10 | Denials, quotations and questions are counted apart, neither as confirmations nor as copies | Somebody who denies a claim may have a source of their own |
| D-11 | The first action, in the tool and in the prompt, is to contact two declared origins | Records alone cannot expose a careful forger (LEM-7, LEM-8) |
| D-12 | No alarm in the tools | EXP-10: it rings earlier, but false alarms rise to one in four when disguised copies become more common |
| D-13 | The test with people was rehearsed with language models, whose files are marked and never scored with those of people | A rehearsal finds unclear words. It says nothing about people |
| D-14 | Data of other people stay out of the repository, only totals enter | They belong to others and their copies have no licence |
| D-20 | People who can stop are a separate model (`reversible.py`) | Permanent sharing is what the theorems of the basic model need |
| D-21 | K-theory stays out of the tools | EXP-1 and EXP-9 found no use for it in three kinds of network |
| D-30 | The language filter stays as an experiment, off by default | EXP-5 failed in both languages |

## State

| Part | Checked by | State |
|---|---|---|
| Spreading | Three implementations in Python and one in JavaScript, 4,096 small cases step by step | Done |
| $K_0$ of networks | FLINT against two other methods | Done |
| Six measures | Python against JavaScript, bounds on damaged chains | Done |
| EXP-1 | Protocol, main runs, second implementation: algebra on all networks, spreading on 40 | Done, negative |
| EXP-2 | Protocol, main runs, second implementation of all of it | Done |
| EXP-3 | Protocol, main runs, second implementation on all runs | Done |
| EXP-4 | Protocol, main run, second implementation of all of it | Done |
| EXP-5, language filter | Protocol, main run. Labels by simulated annotators (AI), second count of the origins, none of the rules | Done, negative |
| EXP-6 to EXP-9, networks | Protocols, main runs, second implementations ([results](results-networks.md)) | Done. K-theory negative again |
| EXP-10, early alarm | Protocol, main run, second implementation of all of it | Done. Condition on worse records failed |
| EXP-11 to EXP-13, outside data | Protocol frozen after a pilot, main runs, second program (not for the filter itself) | Done, mixed ([results](results-external.md)) |
| EXP-14, evidence in real stories | Protocol frozen after a pilot, main run, second program without the intervals | Done. One prediction wrong ([results](results-exp14.md)) |
| EXP-15, joining equal texts | Protocol frozen before the test, main run, second program | Done, negative. Off by default ([results](results-exp15.md)) |
| EXP-16, a second rule on newspaper stories | One frozen run, second program | Done, negative. Joining stops here ([results](results-exp16.md), [summary of 11 to 16](external-summary.md)) |
| Hostile texts in the prompt | 19 attacks, in Python and in the page | Done. Lowers the risk, does not remove it |
| Demo | Real browser: values, keyboard, phone width, dark mode, no network request | Done in the engines of Chrome, Firefox and Safari |
| Paper | Numbers compared with the results by a test | Draft, self-review |
| Test with people | [Protocol](protocol-usertest.md), page and scoring ready, open online | **No result yet** |
| Independent review | | **Not done** |

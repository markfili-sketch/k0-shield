# Technical guide

## Use it on a file

Python 3.12 or later. The measures need no other library.

```sh
python -m pip install .
k0-shield measure examples/emails.json
k0-shield prompt examples/news.json --text message.txt
k0-shield ingest messages.json > events.json
k0-shield context network.json
```

The first window of the example has 100 reports and 1 origin. The second has 10 reports and 10 origins.

| Measure | Question |
|---|---|
| $N$ | How many reports? |
| $U$ | How many documented origins, and between which bounds? |
| $H_G$ | How evenly spread over the groups? |
| $H_S$ | How varied are the known origins? |
| $V$ | How fast do origins and groups change? |
| $C$ | How sure are the links? |

Every window ends with the first thing to do: contact two of the declared origins through a channel that does not come from the messages. The prompt repeats it.
The four commands are four separate stages, see [contracts](contracts.md). Definitions: [measures](measures.md). A value that cannot be computed is `missing`, never zero.

## Repeat the work

| Command | What it does |
|---|---|
| `make install` | Installs the locked libraries. Use a virtual environment |
| `make test` | Runs the tests (Node is needed for the demo tests) |
| `make exp1` to `make exp10` | Repeats an experiment and compares the files. Most take a few minutes on 4 cores, experiments 1, 6 and 9 longer. Experiment 5 needs spaCy: [steps](language.md#use-and-reproduction). Experiments 11 to 16 need outside data: [steps](results-external.md#reproduction) |
| `make check` | Compares saved results with the second implementations |
| `make demo`, `make browser` | Builds the demo and the test for people, tries them in a real browser (needs Playwright; `BROWSER=firefox` or `webkit`) |
| `make figures`, `make paper`, `make logo` | Rebuilds figures, PDF and logo |

## Layout

| Path | Content |
|---|---|
| `src/k0shield/` | Measures, networks, spreading, $K_0$, command line |
| `demo/` | The page and its source |
| `experiments/`, `results/`, `figures/` | Sixteen experiments with pilots and main runs |
| `replication/` | Second implementations of every experiment |
| `usertest/` | Ten-minute test for people, open online, [no result yet](protocol-usertest.md) |
| `docs/` | [Model](model.md), [K-theory](ktheory.md), [measures](measures.md), protocols [1](protocol-exp1.md), [2](protocol-exp2.md), [3](protocol-exp3.md), [4](protocol-exp4.md), [5](protocol-exp5.md), [6](protocol-exp6.md), [7](protocol-exp7.md), [8](protocol-exp8.md), [9](protocol-exp9.md), [10](protocol-exp10.md), [11 to 13](protocol-external.md), [14](protocol-exp14.md), [15](protocol-exp15.md), [16](protocol-exp16.md), [decisions and state](state.md) |
| `paper/`, `literature/` | Draft paper and sources |

It joins two projects: [SOCIAL MATTER](https://github.com/markfili-sketch/social-matter), on how messages spread, and
[K₀ Lab](https://github.com/markfili-sketch/k-theory-research-lab), on K-theory. Website of the lab: [k0lab.com](https://k0lab.com).

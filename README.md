<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/logo-dark.svg">
    <img alt="K₀ Shield" src="assets/logo/logo-light.svg" width="380">
  </picture>
</p>

<p align="center"><b>An open lab for telling independent confirmation from repetition in networks.</b><br>
<i>A project of K₀ Lab.</i></p>

A hundred people report a suspicious email. Did a hundred people receive it, or did one warning travel around? The number of
reports cannot tell. Their **origins** can.

## Try it

Download the repository (**Code**, then **Download ZIP**) and open `demo/index.html` in a browser. It works without internet, in English and Italian. Nothing you type leaves the page.

- **Repetition or confirmation?** Two streams with the same reports and departments, and different origins. Hide some origins and watch what can still be said.
- **Who should check the origins?** A network of 200 people, some of whom ask for two different sources before sharing.
- **A careful question** to paste into an external assistant, with the text marked as untrusted.

## What we found

All data are synthetic. Each protocol was frozen before its main runs. Read the [paper](paper/paper.md) ([PDF](paper/paper.pdf)).

**1. K-theory did not help to predict spreading here.** The group $K_0$ of a network, computed exactly, changes the error by 0.02 points when
classic measures are already used. We required 1. The size of that group is a [spectral quantity](docs/ktheory.md), so we gave it to both sides: otherwise K-theory could have won without merit. This covers networks of 200 people and one spreading rule, not every use of K-theory.

![Prediction error and gain from K-theory](figures/exp1.png)

**2. A missing origin is safer than a false one.** When origins are lost, the alarm goes quiet. When copies pass for originals, it rings for echoes: with 10% of them and a limit tuned on clean data, false alarms rise from 0 to 19%.

![Detection when origins are lost or false](figures/exp2.png)

**3. Where to check depends on the network.** With one source, an echo stops when 40 to 50% of random people check. Starting with the people who connect groups is much better in fairly closed groups, and worse in very open ones. A second source, real or invented, passes the check.

![Cascades as more people check](figures/exp3.png)

**4. Records cannot expose a careful forger. Two checks in person can.** One invented source passes the "two sources" test. None of the six measures can see it if it is [placed with care](docs/measures.md#lem-7-records-alone-cannot-expose-a-careful-forger). If nobody repeats it, the
variety of origins $H_S$ drops, but with one invention it still misleads three times in ten. If only one source is real, contacting any two [exposes an invention](docs/measures.md#lem-8-what-checking-origins-in-person-proves), provided the forger cannot answer for them.

**In practice, in this model:** write "unknown" when you do not know, count origins and not reports, and contact two sources before trusting the count.

## What this is not

**Its effectiveness has not been tested with people, and we claim no protection.** Independent does not mean true, and different accounts may belong to one person. There is no score for people, no
judgement of truth, and no automatic action. Every review so far is a self-review. More in [limits and ethics](docs/limits.md).

## Use it on a file

Python 3.12 or later. The measures need no other library.

```sh
python -m pip install .
k0-shield measure examples/emails.json
k0-shield prompt examples/news.json --text message.txt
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

Definitions and file format: [docs/measures.md](docs/measures.md). A value that cannot be computed is `missing`, never zero.

## Repeat the work

| Command | What it does |
|---|---|
| `make install` | Installs the locked libraries. Use a virtual environment |
| `make test` | Runs the tests (Node is needed for the demo tests) |
| `make exp1` to `make exp4` | Repeats an experiment and compares the files: about 10, 4, 1 and 1 minutes on 4 cores |
| `make check` | Compares saved results with the second implementations |
| `make demo`, `make browser` | Builds the demo, tries it in a real browser (needs Playwright) |
| `make figures`, `make paper`, `make logo` | Rebuilds figures, PDF and logo |

## Layout

| Path | Content |
|---|---|
| `src/k0shield/` | Measures, networks, spreading, $K_0$, command line |
| `demo/` | The page and its source |
| `experiments/`, `results/`, `figures/` | Four experiments with pilots and main runs |
| `replication/` | Second implementations of spreading and algebra |
| `docs/` | [Model](docs/model.md), [K-theory](docs/ktheory.md), [measures](docs/measures.md), protocols [1](docs/protocol-exp1.md), [2](docs/protocol-exp2.md), [3](docs/protocol-exp3.md), [4](docs/protocol-exp4.md), [decisions and state](docs/state.md) |
| `paper/`, `literature/` | Draft paper and sources |

It joins two projects: [SOCIAL MATTER](https://github.com/markfili-sketch/social-matter), on how messages spread, and
[K₀ Lab](https://github.com/markfili-sketch/k-theory-research-lab), on K-theory.

## License

None chosen yet, so all rights are reserved.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/logo-dark.svg">
    <img alt="K₀ Shield" src="assets/logo/logo-light.svg" width="380">
  </picture>
</p>

<p align="center"><b>An open lab for telling independent confirmation from repetition in networks.</b><br>
<i>A project of K₀ Lab: <a href="https://k0lab.com">k0lab.com</a></i></p>

A hundred people report a suspicious email. Did a hundred people receive it, or did one warning travel around? Counting the
reports cannot tell you. Asking **where each report comes from** can help.

![The demo: 100 reports from one source, and 100 reports from ten](figures/demo.png)

## Try it

Click **Code**, then **Download ZIP**. Unpack it and open `demo/index.html` in your browser. There is nothing to install, it works without internet, and nothing you type leaves the page. English and Italian.

## What we found

We tested the idea mostly on invented data, and some parts on data of other people. The rules of each test were written down before the main run.

| Question | Answer |
|---|---|
| **What if we do not know where some reports come from?** | Say so. With missing origins the alarm goes quiet, but it does not cry wolf. |
| **What if some copies pass for originals?** | This is worse. With 10% of disguised copies, false alarms rise from 0 to 19%. Better an honest "unknown" than a wrong guess. |
| **Does that happen in reality?** | Yes. Of 28,814 posts reported as false on a Chinese network and recorded as originals, two thirds repeat the text of another account. One notice was posted by 3,982 accounts. |
| **Can people stop an echo by checking sources?** | Partly. In simulated networks of similar people, 40 to 50% of random checkers stop it. When people differ, as they do in life, it can take up to 80%. If some people have many more contacts and they check first, 20 to 30% are enough. |
| **What if someone invents a second source?** | That check fails. If the invention is done with care, no measure of the records can reveal it. A careless one leaves a trace, but the trace misleads three times in ten. |
| **So what helps?** | Contact two of the claimed sources yourself, through a channel nobody else controls. If only one is real, you will find an invention. |
| **Does counting sources find the truth more often than counting voices?** | Not shown. On 100 books listed by online shops: 82.8% against 80.0%, too close to tell. In 90 news stories, the number of sources did not tell true from false. |
| **Is a reply that agrees just an echo?** | Often not. In 137 real stories, 63% of the agreeing replies cited some evidence. We had expected at most 30%. |
| **Does counting sources raise the alarm earlier?** | Yes, but not safely. It rang about 27 minutes earlier on emails and 33 hours earlier on news. When disguised copies become more common, false alarms jump from 4% to about 25%. So the tool sets no alarm. |
| **Can a program recognise who confirms and who denies?** | Ours cannot. It recognised only about one confirmation in nine, in English and in Italian, and no more on 4,186 real replies in English. It stays switched off. So do two rules that join equal texts, which found 6 copies out of 57 and 106 out of 423. |
| **Does advanced mathematics (K-theory) predict how messages spread?** | No, in none of three kinds of network. On new networks of the same kind the best improvement was 0.02 points, and we had asked for at least 1. |

**In short:** count sources, not reports. Write "unknown" when you do not know. Contact two sources before you trust the count.

## What this does not show

- **Nobody has tested whether it helps people.** We claim no protection. A [ten-minute test](docs/protocol-usertest.md) is [open online](https://k0lab.com/test/), and there is no result yet.
- No real company emails were used. The Italian test sentences were invented and labelled by AI, not by people.
- **Independent does not mean true.** Many people can honestly report a harmless newsletter.
- **Ten accounts can be one person.** The tool cannot see that.
- The result on K-theory covers networks of 200 people and one rule of spreading, not every use.
- Nobody outside the project has reviewed it.

The tool gives no scores to people, does not judge truth and takes no action by itself. More in [limits and ethics](docs/limits.md).

## Read more

- [Paper](paper/paper.md) ([PDF](paper/paper.pdf)): methods, numbers and figures
- [Technical guide](docs/technical.md): use it on your own file, repeat the experiments
- [Data of other people](docs/external-summary.md), what is settled and what is not: real replies, posts and book lists, and [137 news stories](docs/results-exp14.md)
- [Networks closer to real ones](docs/results-networks.md): people who differ, people who can stop
- [The language filter](docs/language.md) and why it failed
- [The six measures](docs/measures.md), [the model](docs/model.md), [K-theory](docs/ktheory.md), [decisions and state](docs/state.md)

It joins two projects: [SOCIAL MATTER](https://github.com/markfili-sketch/social-matter), on how messages spread, and
[K₀ Lab](https://github.com/markfili-sketch/k-theory-research-lab), on K-theory.

## License

None chosen yet, so all rights are reserved.

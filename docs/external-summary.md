# Outside data: what is settled and what is not

EXP-11 to EXP-16 use texts, labels and records of other people. "Settled" means settled on the data named here, by one frozen test.

## Settled

| Finding | Evidence | Holds for |
|---|---|---|
| Copies recorded as originals exist in large numbers | 68% of 28,814 posts, 20% with identical text only ([EXP-12](results-external.md)) | Weibo posts reported as false |
| The language filter is not usable | Finds 11% of the confirmations labelled by people ([EXP-11](results-external.md)) | English replies on Twitter, version 1 of the rules |
| Not every reply is a confirmation, and not every confirmation is an echo | 13% of the replies support the rumour (EXP-11). 63% of the agreeing ones cite evidence ([EXP-14](results-exp14.md)) | Twitter discussions about rumours |
| Joining equal texts does not repair the count of origins | 6 of 57 copies ([EXP-15](results-exp15.md)), 106 of 423 for the second rule ([EXP-16](results-exp16.md)) | Shortened and edited texts. Whole reposts are found |

## Not settled

| Question | Why it is open |
|---|---|
| Does counting origins help to find the truth? | No benefit shown: 82.8% against 80.0% on 100 books (EXP-13), AUC 0.56 on 90 stories (EXP-14). Both samples are small |
| How common are false origins among ordinary posts? | The Weibo posts were all reported as false |
| How often are links lost? | The publishers cleaned the repost trees |
| How sure are the links ($C$)? | No links checked by people for this purpose |
| Do the measures work on business emails? | No such data. Everything here is posts, news and shops |
| Do they help people to decide? | No test with people |
| Would an outside expert agree? | No outside review |

## Consequences for the tool

1. A post without a documented source is `unknown`, never an origin. This is the only repair that the tests support.
2. The filter and `--join-copies` stay off by default. They are experiments.
3. K0 Shield does not say which news is false.

Before any commercial use, the terms of each collection need a check. One forbids it, and several copies carry no licence.

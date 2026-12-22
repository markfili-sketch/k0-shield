# Four stages and their data contracts

Each stage reads one file and writes one file. A stage can be replaced or left out without touching the others. Schemas:
`src/k0shield/schemas/*-v1.json`. Unknown fields are refused, so that names and addresses do not enter by accident.

| Stage | Command | Reads | Writes |
|---|---|---|---|
| 1. Ingestion, with an optional language filter | `k0-shield ingest` | `messages-v1` | `events-v1` |
| 2. Provenance | `k0-shield measure` | `events-v1` | `report-v1` |
| 3. Structural context (a side experiment) | `k0-shield context` | `network-v1` | a table of scenarios |
| 4. Prompt for an external assistant | `k0-shield prompt` | `events-v1` | text to paste by hand |

Stage 3 never feeds stages 2 and 4. $K_0$ and spectral quantities enter none of them, because EXP-1 found no benefit. A test checks
that the pipeline does not import them.

## Rules that cross the stages

1. **States travel.** `observed`, `derived`, `estimated`, `heuristic`, `missing`. A guessed link (`score`) makes its chain
   `estimated`. A filter (`filter`) decides which messages count, so it makes every measure `estimated`, even $N$.
2. **Missing is not zero.** A missing value is `null` with a note that says why.
3. **When in doubt, `unknown`.** A lost origin costs little and a false one a lot (EXP-2). No stage may turn an absent or doubtful source
   into `parent: null`.
4. **Domains stay apart.** `cyber` and `information` share the formulas and nothing else: a limit tuned on one is not valid on the other.

## Joining equal texts

`k0-shield ingest --join-copies` turns a post that repeats an earlier text into a copy of it, with a score. It is an experiment, off by default, and it
failed its test ([EXP-15](results-exp15.md)): it finds whole copies and misses shortened ones. It never changes a recorded link or a named source, but an origin without a name can become a copy. It is refused in the domain `cyber`.

## The language filter

A filter is an object with a `name` (and version), `label(text, claim)` and `link(message, earlier)`; see `Filter` in
`src/k0shield/ingest.py`. It is off unless asked for. Two separate fields, because a quotation can contain a denial:

- `function`: `endorsement`, `denial`, `quotation`, `question`, `ambiguity`
- `stance` toward the claim: `supports`, `rejects`, `neutral`, `unclear`

| Label | Result |
|---|---|
| endorsement, supports | Event, with the recorded parent |
| denial, quotation, question, or any text that rejects | `reactions` |
| anything else | Event, but never an origin: `null` becomes `unknown` |

A reaction is **not a confirmation and not a copy**. Somebody who denies a claim may have a source of their own. So reactions have a separate count, and
a message that repeats a reaction has an unknown origin, because its parent is not among the events.

`link` may propose a parent only for a message of unknown origin, always with a score. It can never propose an origin.
$C$ stays missing until links checked by hand, which played no part in building the scorer, are used to calibrate it.

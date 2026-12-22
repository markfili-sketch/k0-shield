# How to label a message

A message is read together with one **claim**, for example *"The town library will close in May"*.
It gets two labels, because a quotation can contain a denial. Read the message alone: no
thread, no knowledge of the author. Never label whether the claim is true.

## Field 1: `communicative_function`, what the message mainly does

| Label | When | Example |
|---|---|---|
| `endorsement` | The author states the claim, or part of it that carries it, as their own | "Yes, it closes in May, I saw the notice" |
| `denial` | The author rejects the claim, or states something that excludes it. Clear sarcasm against the claim counts | "No, it stays open" |
| `quotation` | The author reports what somebody else says about it, named or not, for or against | "The mayor says it will close" |
| `question` | The author asks whether it holds, directly or indirectly | "Does anyone know if it will close?" |
| `ambiguity` | Hedged ("maybe", "it might"), conditional, off topic, or impossible to decide from the message alone | "Hm, the library again" |

## Field 2: `stance_toward_claim`, the author's own position

`supports`, `rejects`, `neutral` (reports or asks without taking a side), `unclear`.

## Rules for hard cases

1. The position is that of the **author**, not of the person quoted. "The mayor denies that it
   will close" is `quotation` and `neutral`.
2. A quotation followed by the author's own view stays `quotation`, and the stance is that view:
   "The mayor says it will close, and I agree" is `quotation`, `supports`. If quoting is only a
   passing detail and the author's own statement carries the message, use the function of that statement.
3. "I heard that..." and "people say..." are quotations: somebody else is the source.
   "Apparently" and "it seems", with no source, are `ambiguity`.
4. What the author saw or received directly ("I saw the notice") is `endorsement`.
5. A leading question ("Isn't this obviously false?") is `question` with stance `rejects`.
6. A negative claim ("The pool will not reopen") is endorsed by a negative sentence and denied
   by a positive one.
7. A message about a different matter is `ambiguity`, `unclear`.
8. In doubt between two labels, use `ambiguity`, `unclear`.

"""Optional language filter, off by default: what does a message do with a claim?

It reads one message and one claim with spaCy, offline, and returns two separate labels:
what the message does (endorsement, denial, quotation, question, ambiguity) and where its
author stands (supports, rejects, neutral, unclear). spaCy only supplies words, lemmas and
grammar. It does not recognise denials or quotations: the written rules below do.

The rules are careful in one direction. An endorsement needs positive evidence; anything
unusual becomes "ambiguity", because a denial counted as a confirmation does more harm than a
confirmation left open. Labels are estimates and never say whether a claim is true.
Labels, results and limits: docs/language-labels.md and docs/language.md.
"""

import re
from functools import lru_cache

from .ingest import Label
from .language_words import WORDS

VERSION = "1"
CONTENT = {"NOUN", "PROPN", "VERB", "ADJ", "NUM"}
LIGHT = {"be", "have", "do", "get", "make", "take", "go", "give",
         "essere", "avere", "fare", "andare", "dare", "stare"}
QUOTED = re.compile(r"[\"“«]([^\"”»]+)[\"”»]")
UNCLEAR = Label("ambiguity", "unclear", 0.0)


def load(language):
    """The filter for "en" or "it". Needs spaCy and its small model for that language."""
    if language not in WORDS:
        raise ValueError(f"no filter for language {language!r}: use en or it")
    try:
        import spacy
        nlp = spacy.load(WORDS[language]["model"])
    except (ImportError, OSError) as error:
        raise ValueError("the language filter needs spaCy and the model "
                         f"{WORDS[language]['model']}: see docs/language.md") from error
    return Filter(language, nlp)


def same(a, b):
    """Two lemmas of the same word, forgiving about endings that the model gets wrong."""
    if a == b:
        return True
    common = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return common >= 4 and common >= max(len(a), len(b)) - 3


class Filter:
    def __init__(self, language, nlp):
        self.name = f"k0shield-rules-{language} {VERSION}"
        self.version = VERSION
        self.nlp = nlp
        words = WORDS[language]
        self.find = {k: re.compile(words[k]) for k in (
            "source", "ask_phrase", "leading", "hedge", "irony", "contrast", "reject", "accept")}
        self.word = {k: re.compile(words[k]) for k in (
            "negation", "belief", "report", "mind", "first_person", "ask", "whether", "time")}
        self.poles = [tuple(re.compile(rf"(?<!\w)(?:{p})(?!\w)") for p in pair)
                      for pair in words["opposites"]]
        self.claim = lru_cache(maxsize=256)(self._claim)

    # Reading the claim

    def _claim(self, text):
        doc = self.nlp(clean(text))
        root = next(t for t in doc if t.head.i == t.i)
        core = {t.lemma_.lower() for t in [root, *root.children]
                if t.pos_ in {"VERB", "ADJ"} and t.lemma_.lower() not in LIGHT}
        if root.pos_ not in {"VERB"} or root.lemma_.lower() in LIGHT:
            # "X is a phishing attempt", "X has a leak": the noun carries the claim.
            for t in [root, *root.children]:
                if t.dep_ in {"attr", "acomp", "dobj", "obj", "ROOT"} and t.pos_ in {"NOUN", "ADJ"}:
                    core |= {t.lemma_.lower()} | {c.lemma_.lower() for c in t.children
                                                  if c.pos_ in CONTENT and c.dep_ not in {"nsubj", "relcl"}}
        content = {t.lemma_.lower() for t in doc if t.pos_ in CONTENT} - LIGHT
        lower = doc.text.lower()
        sides = [(i, s) for i, pair in enumerate(self.poles) for s in (0, 1)
                 if pair[s].search(lower) and not pair[1 - s].search(lower)]
        return {"core": core or {root.lemma_.lower()}, "rest": content - core, "sides": sides,
                "negative": self._negative(root), "text": lower,
                "times": set(self._times(doc))}

    def _times(self, doc):
        return {t.lower_ for t in doc if self.word["time"].fullmatch(t.lower_)
                and not (t.lower_ == "may" and t.pos_ == "AUX") or re.fullmatch(r"\d[\d.,:]*", t.text)}

    # Reading the message

    def _negative(self, token):
        """Is the clause of this token negated? Follows the grammar up through belief verbs."""
        flips, seen, below = 0, set(), None
        while token.i not in seen:
            seen.add(token.i)
            around = [c for c in token.children if c.i != below]
            around += [g for c in around if c.dep_ in {"nsubj", "nsubjpass", "nsubj:pass", "dobj", "obj", "attr"}
                       for g in c.children]
            flips += any(self.word["negation"].fullmatch(c.lower_) for c in around)
            up = token.head
            passes = token.dep_ in {"xcomp", "acomp", "attr", "aux", "auxpass", "cop", "amod", "compound",
                                      "nmod"}
            if token.dep_ in {"ccomp", "csubj", "advcl", "relcl", "acl"}:
                passes = bool(self.word["belief"].fullmatch(up.lemma_.lower())
                              or any(self.word["belief"].fullmatch(c.lemma_.lower())
                                     for c in up.children if c.dep_ in {"acomp", "attr"}))
            if up.i == token.i or not passes:
                break
            below, token = token.i, up
        return bool(flips % 2)

    def _carriers(self, sentence, claim):
        """Tokens that carry the claim, each with +1 (same side) or -1 (opposite side)."""
        found = {}
        for t in sentence:
            if any(same(t.lemma_.lower(), c) for c in claim["core"]) and t.pos_ in CONTENT | {"AUX", "ADV"}:
                found[t.i] = 1
        lower, start = sentence.text.lower(), sentence.start_char
        for i, side in claim["sides"]:
            for s in (0, 1):
                for hit in self.poles[i][s].finditer(lower):
                    span = sentence.doc.char_span(start + hit.start(), start + hit.end(),
                                                  alignment_mode="expand")
                    if span is not None:
                        found[span.root.i] = 1 if s == side else -1
        return found

    def _reported(self, sentence, carriers):
        """Does somebody else say it?"""
        lower = sentence.text.lower()
        if self.find["source"].search(lower):
            return True
        for i in carriers:
            token = sentence.doc[i]
            for up in token.ancestors:
                says = self.word["report"].fullmatch(up.lemma_.lower()) and up.pos_ in {"VERB", "AUX"}
                holds = self.word["mind"].fullmatch(up.lemma_.lower()) or any(
                    self.word["mind"].fullmatch(c.lemma_.lower()) for c in up.children
                    if c.dep_ in {"acomp", "attr"})
                if says or holds:
                    subjects = [c for c in up.children if c.dep_ in {"nsubj", "nsubjpass", "nsubj:pass"}]
                    first = any(self.word["first_person"].fullmatch(c.lower_) for c in subjects)
                    first |= not subjects and "Person=1" in str(up.morph)
                    if not first and (says or subjects and subjects[0].lower_ != "it"):
                        return True
        before, colon, _ = sentence.text.partition(":")
        if colon and len(before.split()) <= 4 and not self.find["accept"].search(before.lower()):
            head = [t for t in sentence if t.idx - sentence.start_char < len(before)]
            if any(t.pos_ in {"NOUN", "PROPN"} for t in head) and not any(
                    t.pos_ in {"VERB", "AUX"} for t in head) and min(carriers) > head[-1].i:
                return True                     # "Council: library to close"
        for quote in QUOTED.finditer(sentence.text):
            if any(quote.start() <= sentence.doc[i].idx - sentence.start_char < quote.end() for i in carriers):
                return True
        return False

    def label(self, text, claim):
        """Label(function, stance, score). The score is raw: how much of the claim was found."""
        text = clean(text)
        c = self.claim(claim)
        doc = self.nlp(text)
        lower = doc.text.lower()
        sentences = list(doc.sents)
        content = {t.lemma_.lower() for t in doc if t.pos_ in CONTENT}
        rest = sum(any(same(w, x) for x in content) for w in c["rest"])
        carriers = [(s, self._carriers(s, c)) for s in sentences]
        carried = [(s, found) for s, found in carriers if found]
        score = (rest + bool(carried)) / (len(c["rest"]) + 1)
        about = bool(carried) and (rest > 0 or not c["rest"])
        related = about or rest > 0
        # Words of the claim itself ("the invoice is fake") are not a verdict on the claim.
        reject = [m for m in self.find["reject"].finditer(lower) if m.group() not in c["text"]
                  and not any(self.poles[i][s].search(m.group()) for i, s in c["sides"])]
        reject = [m for m in reject if not re.search(r"\b(?:not|non|isn't|n't)(?: \w+)? $", lower[:m.start()])]
        accept = self.find["accept"].search(lower)

        # Questions
        asking = [s for s in sentences if s.text.rstrip(" \"”»)").endswith("?")]
        indirect = related and any(
            self.word["whether"].fullmatch(t.lower_) and any(
                self.word["ask"].fullmatch(w) for u in t.head.ancestors for w in (u.lemma_.lower(), u.lower_))
            for t in doc)
        if related and (asking or indirect or self.find["ask_phrase"].search(lower)):
            stated = [s for s, _ in carried if s not in asking]
            if not (asking and stated and not indirect):
                stance = "rejects" if self.find["leading"].search(lower) else "neutral"
                return Label("question", stance, score)
        if not carried:
            return self._short(lower, sentences, reject, accept, rest, score)

        # Somebody else's words
        if any(self._reported(s, found) for s, found in carried):
            end = max(max(found) for _, found in carried)
            after = doc[end + 1:].text.lower()
            stance = "neutral"
            if any(after.find(m.group()) >= 0 for m in reject):
                stance = "rejects"
            elif re.search(r"\b(?:is|are) right\b|\bi agree\b|\bi (?:saw|can confirm)\b|"
                           r"\bha(?:nno)? ragione\b|\bsono d'accordo\b|\bconfermo\b", after):
                stance = "supports"
            return Label("quotation", stance, score)

        # The author's own words
        if not about or self.find["hedge"].search(lower) or self.find["irony"].search(lower):
            return UNCLEAR
        if any(self.find["contrast"].search(s.text.lower()) for s, _ in carried) and not reject:
            return UNCLEAR
        if any(self.word["whether"].fullmatch(t.lower_) and t.dep_ in {"mark", "advmod"} for t in doc):
            return UNCLEAR
        times = self._times(doc)
        if c["times"] and times - c["times"] and not times & c["times"]:
            return UNCLEAR                      # another day or another number
        votes = {side * (-1 if self._negative(doc[i]) else 1)
                 for _, found in carried for i, side in found.items()}
        if len(votes) > 1:
            return UNCLEAR
        same_side = votes.pop() == (-1 if c["negative"] else 1)
        if reject:
            # "It is false that X" rejects X; "False, not X" rejects it once, not twice.
            same_side = False
        if same_side and not c["negative"] and any(
                self.word["negation"].fullmatch(t.lower_) for s, _ in carried for t in s):
            return UNCLEAR                      # a negation that the grammar did not explain
        return (Label("endorsement", "supports", score) if same_side
                else Label("denial", "rejects", score))

    def _short(self, lower, sentences, reject, accept, rest, score):
        """No statement of the claim itself: only a verdict on it can be used."""
        if self.find["hedge"].search(lower) or self.find["irony"].search(lower):
            return UNCLEAR
        if reject and not accept and (rest or len(lower.split()) <= 6):
            return Label("denial", "rejects", score)
        return UNCLEAR

    # Links between messages

    def link(self, message, earlier):
        """(id, score) of the earliest text that this one repeats almost word for word, or None.

        Similar words do not prove a copy: two witnesses can use the same sentence. So only
        long, nearly identical texts are linked, and the link stays an estimate.
        """
        mine = shingles(message["text"])
        best = None
        for other in earlier:
            theirs = shingles(other["text"])
            if min(len(mine), len(theirs)) < 8:
                continue
            score = len(mine & theirs) / len(mine | theirs)
            if score >= 0.6 and (best is None or score > best[1]):
                best = (other["id"], round(score, 4))
        return best


def clean(text):
    return re.sub(r"\s+", " ", text.replace("’", "'")).strip()


def shingles(text):
    words = re.findall(r"\w+", text.lower())
    return {tuple(words[i:i + 3]) for i in range(len(words) - 2)}

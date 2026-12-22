"""Optional step of stage 1, off by default: posts that repeat an earlier text are not new origins.

Two texts are copies if they share enough pieces of five characters. It works in any alphabet and needs no
language model. A shared text shows a shared source, so the link is an estimate, always with a score.
The rule failed its test (EXP-15): it finds whole copies and misses shortened ones.
Rule, test and limits: docs/protocol-exp15.md and docs/results-exp15.md.
"""

import re
import unicodedata
from collections import Counter, defaultdict
from html import unescape

SIZE = 5            # characters in a piece
SHORTEST = 20       # shorter texts are too easy to repeat by chance
LEVEL = 0.6         # shared pieces divided by all pieces of the two texts


def plain(text):
    """Letters and digits only. Links and account names go away."""
    text = unicodedata.normalize("NFKC", unescape(text)).lower()
    text = re.sub(r"https?://[\w./?=&%-]+|@[\w-]+", " ", text)
    return re.sub(r"[\W_]+", "", text)


class Copies:
    """Remembers the texts seen so far."""

    def __init__(self, level=LEVEL, whole=True):
        self.level = level
        self.whole = whole              # False: divide by the pieces of the shorter text only
        self.holders = defaultdict(list)
        self.size = {}

    def find(self, name, text):
        """(id, score) of the most similar earlier text, or None. The earliest wins a tie."""
        text = plain(text)
        if len(text) < SHORTEST:
            return None
        pieces = {text[i:i + SIZE] for i in range(len(text) - SIZE + 1)}
        shared = Counter(other for p in pieces for other in self.holders.get(p, ()))
        best = None
        for other in self.size:         # in order of arrival
            if other in shared:
                n, both = shared[other], (len(pieces), self.size[other])
                score = n / (sum(both) - n if self.whole else min(both))
                if score >= self.level and (best is None or score > best[1]):
                    best = (other, score)
        self.size[name] = len(pieces)
        for p in pieces:
            self.holders[p].append(name)
        return best and (best[0], round(best[1], 4))

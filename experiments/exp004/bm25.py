"""BM25 and Unicode tokenization copied from EXP-002's retrieval.py."""

from collections import Counter
from math import log1p
import re
from unicodedata import normalize


BM25_K1 = 1.2
BM25_B = 0.75


def tokens(text):
    """Whitespace/punctuation-separated Unicode syllables; preserve diacritics."""
    return re.findall(r"[^\W_]+", normalize("NFC", text).casefold())


class BM25:
    def __init__(self, passages):
        self.terms = {item: Counter(tokens(text)) for item, text in passages.items()}
        self.lengths = {item: sum(terms.values()) for item, terms in self.terms.items()}
        self.mean_length = sum(self.lengths.values()) / max(1, len(passages)) or 1.0
        frequency = Counter(term for terms in self.terms.values() for term in terms)
        self.idf = {term: log1p((len(passages) - df + 0.5) / (df + 0.5))
                    for term, df in frequency.items()}

    def score(self, query, eligible):
        terms = set(tokens(query)) & self.idf.keys()
        scores = {}
        for item in eligible:
            norm = BM25_K1 * (1 - BM25_B + BM25_B * self.lengths[item] / self.mean_length)
            scores[item] = sum(
                self.idf[term] * (BM25_K1 + 1) * tf / (tf + norm)
                for term in sorted(terms) if (tf := self.terms[item][term])
            )
        return scores

    @classmethod
    def from_index(cls, rows, statistics):
        model = cls.__new__(cls)
        model.terms = {tuple(row["key"]): Counter(row["terms"]) for row in rows}
        model.lengths = {tuple(row["key"]): row["length"] for row in rows}
        model.mean_length = statistics["mean_length"]
        model.idf = statistics["idf"]
        return model

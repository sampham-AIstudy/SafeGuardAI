"""Shared ranking rules for the typed, vector, and rank-fusion branches."""

from collections import Counter
from hashlib import sha256
from math import log1p
import re
from unicodedata import normalize


BM25_K1 = 1.2
BM25_B = 0.75
RRF_K = 60


def tokens(text):
    """Whitespace/punctuation-separated Unicode syllables; preserve diacritics."""
    return re.findall(r"[^\W_]+", normalize("NFC", text).casefold())


def tie_key(evidence_id):
    return sha256(("exp002-v1:" + repr(evidence_id)).encode("utf-8")).digest()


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


def typed_order(query, index, eligible, exact):
    scores = index.score(query, eligible)
    return sorted(eligible, key=lambda item: (-exact.get(item, 0), -scores[item], tie_key(item)))


def vector_order(eligible, similarities):
    return sorted(eligible, key=lambda item: (-float(similarities[item]), tie_key(item)))


def fuse(*rankings):
    scores = {}
    for ranking in rankings:
        for rank, item in enumerate(dict.fromkeys(ranking), start=1):
            scores[item] = scores.get(item, 0.0) + 1 / (RRF_K + rank)
    return sorted(scores, key=lambda item: (-scores[item], tie_key(item)))

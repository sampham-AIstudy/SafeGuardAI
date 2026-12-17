"""Rebuild a retrieval graph from one conversation's currently visible sources."""

import re
import unicodedata
from collections import Counter, defaultdict
from itertools import pairwise


_LIMIT = 8
_MAX_DEGREE = 4
_LATEST_PARTS = 3
_WORD = re.compile(r"[^\W_]+")
_REFERENCE = re.compile(r"\b(?:[^\W\d_]{1,12}[-_/]?\d{2,}(?:[-_/][^\W_]+)*|\d{6,})\b")
_STOP = frozenset("""
    a an and are as at be by for from in is it of on or that the this to was with
    ai bạn bị các cái cho có của đã đang đây để đến được gì họ hoặc khi là lại
    mà mình một này những như nếu nào nơi ra rằng rồi sau sẽ sự thì theo trên
    trong trước từ và vào về vì với vừa ảnh hình mô tả chữ nội dung văn bản tin
""".split())
_CORRECTION = re.compile(
    r"\b(?:đính chính|phủ nhận|nhầm|sai|không đúng|không phải|không đổi|"
    r"chưa xác nhận|chưa được duyệt|đã xác nhận|đã được duyệt|đã phê duyệt|"
    r"giữ nguyên|hủy|thay thế|correction|incorrect|not approved|"
    r"not changed|unchanged|confirmed|cancelled|canceled)\b"
)


def _normalize(text):
    return unicodedata.normalize("NFKC", text).casefold()


def _features(text):
    words = _WORD.findall(text)
    terms = {word for word in words if 2 <= len(word) <= 40 and word not in _STOP}
    phrases = {f"{a} {b}" for a, b in pairwise(words) if a != b and a in terms and b in terms}
    references = {ref for ref in _REFERENCE.findall(text) if len(ref) <= 40}
    return terms, phrases, references


def _graph(sources, messages, features):
    candidates = {}

    def propose(a, b, priority, reason):
        pair = (min(a, b), max(a, b))
        previous = candidates.get(pair)
        if previous is None or priority > previous[0]:
            candidates[pair] = (priority, reason)

    for parts in messages.values():
        for a, b in pairwise(parts):
            propose(a, b, 4, "Cùng tin nhắn")
        reply = sources[parts[0]]["reply"]
        target = messages.get(reply) if reply else None
        if target and target[0] < parts[0]:
            propose(target[0], parts[0], 3, "Trả lời tin nhắn")

    for feature_index, priority, reason in (
        (2, 2, "Cùng mã hoặc dãy số"), (1, 1, "Cùng cụm từ"),
    ):
        postings = defaultdict(list)
        for i, items in enumerate(features):
            for cue in items[feature_index]:
                postings[cue].append(i)
        for cue, hits in sorted(postings.items()):
            if feature_index == 1 and len({sources[i]["message"] for i in hits}) > 4:
                continue
            for n, b in enumerate(hits):
                for a in hits[max(0, n - 2):n]:
                    if sources[a]["message"] != sources[b]["message"]:
                        propose(a, b, priority, f"{reason} «{cue}»")

    neighbors = [set() for _ in sources]
    edges = []
    for (a, b), (_, reason) in sorted(
        candidates.items(), key=lambda item: (item[1][0], item[0][1], item[0][0]), reverse=True,
    ):
        if len(neighbors[a]) >= _MAX_DEGREE or len(neighbors[b]) >= _MAX_DEGREE:
            continue
        neighbors[a].add(b)
        neighbors[b].add(a)
        edges.append({"a": sources[a]["id"], "b": sources[b]["id"], "reason": reason})
    return edges, neighbors


def _distances(neighbors, seeds):
    distances = {}
    frontier = set(seeds)
    for hop in range(3):
        distances.update((i, hop) for i in frontier)
        frontier = {j for i in frontier for j in neighbors[i]} - distances.keys()
    return distances


def _query_scores(features, query):
    wanted = _features(_normalize(query))
    scores = [0.0] * len(features)
    for feature_index, weight in enumerate((1, 2, 5)):
        hits = [items[feature_index] & wanted[feature_index] for items in features]
        frequency = Counter(cue for cues in hits for cue in cues)
        for i, cues in enumerate(hits):
            scores[i] += sum(weight / frequency[cue] ** 0.5 for cue in sorted(cues))
    return scores


def select(sources: list[dict], query: str = "", *, focus=None) -> dict:
    """Return source edges and up to eight source IDs, in chronological order.

    Pass a single authorized conversation, oldest first, with unique source IDs.
    Image text must already contain a description or transcription. Neither the
    input nor any previous graph is retained. Links are retrieval cues.
    """
    if not sources:
        return {"edges": [], "selected": []}

    messages = defaultdict(list)
    for i, source in enumerate(sources):
        messages[source["message"]].append(i)

    normalized = [_normalize(source["text"]) for source in sources]
    features = [_features(text) for text in normalized]
    edges, neighbors = _graph(sources, messages, features)

    latest = messages[sources[-1]["message"]]
    # Keep both modalities of the latest message when present. Reserve room for history.
    latest_by_kind = {sources[i]["kind"]: i for i in latest}
    chosen = set(latest_by_kind.values())
    other_parts = [i for i in reversed(latest) if i not in chosen]
    chosen.update(other_parts[:_LATEST_PARTS - len(chosen)])
    if focus:
        chosen.update(i for i, source in enumerate(sources) if source["id"] == focus)
    context = _distances(neighbors, chosen)

    scores = _query_scores(features, query) if query else [0.0] * len(sources)
    matches = sorted((i for i, score in enumerate(scores) if score), key=lambda i: (scores[i], i), reverse=True)
    search = _distances(neighbors, matches[:2])
    if matches:
        # Protect the strongest older hit and keep the preceding conversational turn.
        hit = next((i for i in matches if i not in chosen), matches[0])
        chosen.add(hit)
        if latest[0]:
            chosen.add(latest[0] - 1)

    def rank(i):
        query_relevance = 2 * scores[i] + 3 - search.get(i, 3)
        return query_relevance, 3 - context.get(i, 3), i

    # Keep a connected correction or confirmation in view when one is identifiable.
    corrections = [
        i for i in context.keys() | search.keys()
        if sources[i]["message"] != sources[-1]["message"] and _CORRECTION.search(normalized[i])
    ]
    if corrections:
        chosen.add(max(corrections, key=rank))

    ranked = sorted((i for i in range(len(sources)) if i not in chosen), key=rank, reverse=True)
    chosen.update(ranked[:_LIMIT - len(chosen)])
    return {"edges": edges, "selected": [sources[i]["id"] for i in sorted(chosen)]}

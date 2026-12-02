"""Scoped retrieval strategies over an immutable job boundary."""

from dataclasses import dataclass
import re
import unicodedata


_TOKEN = re.compile(r"[^\W_]+(?:[-_][^\W_]+)*", re.UNICODE)
_CONCEPTS = (
    ("payment", "deposit", "transfer", "prepay", "chuyển khoản", "đặt cọc", "trả trước", "tiền"),
    ("receipt", "invoice", "proof of payment", "biên lai", "hóa đơn", "chứng từ"),
    ("account", "beneficiary", "recipient", "payee", "tài khoản", "người nhận", "thụ hưởng"),
    ("verify", "authentic", "official", "confirmed", "xác minh", "chính thức", "đối chiếu"),
    ("delivery", "courier", "shipping", "parcel", "giao hàng", "vận chuyển", "bưu kiện"),
    ("credentials", "password", "otp", "code", "mật khẩu", "mã xác thực", "mã bảo mật"),
)
_STOP = frozenset(
    "the is this these there that what about and or was were has with of for are from you your they "
    "their have can some please we will them then into just been says message when here she him "
    "được trong bạn này của các không đang mình nhé rồi cho với một những nếu biết tôi phải nào".split()
)


def tokens(value):
    return tuple(dict.fromkeys(_TOKEN.findall(unicodedata.normalize("NFC", value).casefold())))


def _expanded(text):
    query = set(tokens(text))
    expanded = []
    for concept in _CONCEPTS:
        if any(set(tokens(phrase)) <= query for phrase in concept):
            for phrase in concept:
                expanded.extend(token for token in tokens(phrase) if token not in _STOP)
    return tuple(dict.fromkeys(expanded))


@dataclass(frozen=True, slots=True)
class ContextWindow:
    observations: tuple
    recent_through: int


@dataclass(frozen=True, slots=True)
class ScopedContextView:
    """Limit a context selector to one job and its authorized input window."""

    store: object
    job: object
    kinds: frozenset[str]
    first_position: int
    allow_outgoing: bool

    def view(self, job, **selection):
        if job != self.job:
            raise ValueError("invalid_context_job")
        selection["include_outgoing"] = self.allow_outgoing and selection.get("include_outgoing", True)
        selection["kinds"] = self.kinds
        selection["first_position"] = self.first_position
        return self.store.view(job, **selection)


@dataclass(frozen=True, slots=True)
class RecentContext:
    recent: int = 12

    def load(self, store, job, notice, *, allow_outgoing=False):
        anchors = tuple(ref for claim in notice.claims for ref in claim.refs) if notice else ()
        tail = store.view(job, recent=self.recent, include_outgoing=allow_outgoing)
        observations = store.view(job, recent=self.recent, anchors=anchors,
                                  include_outgoing=allow_outgoing) if anchors else tail
        return ContextWindow(observations, tail[0].position if tail else job.position)


@dataclass(frozen=True, slots=True)
class ReferenceContext:
    recent: int = 6
    matches: int = 6
    expand_concepts: bool = True
    rank_matches: bool = True
    short_history_backstop: int = 12

    def expand(self, store, job, before, *, allow_outgoing=False):
        historical = store.view(job, recent=8, before=before, include_outgoing=allow_outgoing)
        return ContextWindow(historical, historical[0].position if historical else 1)

    def lookup(self, store, job, text, *, allow_outgoing=False):
        """Earlier observations that share identifiers or distinctive words with derived evidence text.

        Tokens with a digit (order codes) are preferred; other words of four or more letters, such as a shop or
        product name, are a bounded secondary match.
        """
        words = tuple(dict.fromkeys(token for token in tokens(text) if len(token) >= 3 and token not in _STOP))
        codes = tuple(token for token in words if any(ch.isdecimal() for ch in token))[:12]
        names = tuple(token for token in words if len(token) >= 4 and token not in codes)[:24]
        if not codes and not names:
            return ContextWindow((), job.position)
        found = store.view(job, recent=0, terms=(*codes, *names), preferred_terms=codes, matches=self.matches,
                           include_outgoing=allow_outgoing)
        return ContextWindow(found, job.position)

    def load(self, store, job, notice, *, allow_outgoing=False):
        anchors = tuple(ref for claim in notice.claims for ref in claim.refs) if notice else ()
        tail = store.view(job, recent=self.recent, include_outgoing=allow_outgoing)
        floor = tail[0].position if tail else job.position
        if len(tail) == job.position:
            return ContextWindow(tail, floor)
        present = {item.message_id for item in tail}
        related = tuple(dict.fromkeys(
            relation.message_id for item in tail for relation in getattr(item, "relations", ())
            if relation.message_id and relation.message_id not in present))[:32]
        recent_text = [" ".join(part.body for part in item.parts if part.kind == "text") for item in tail[-2:]]
        trigger = next((text for text in reversed(recent_text) if text.strip()), "")
        direct = tuple(token for token in tokens(trigger) if len(token) >= 3 and token not in _STOP)
        direct_codes = tuple(token for token in direct if any(ch.isdecimal() for ch in token))
        reference_language = trigger.casefold()
        if not direct_codes and job.position <= self.short_history_backstop and any(
            phrase in reference_language
            for phrase in ("earlier", "ages ago", "last time", "previously", "lúc trước", "trước đây", "lần trước")
        ):
            full = store.view(job, recent=self.short_history_backstop, anchors=anchors, include_outgoing=allow_outgoing,
                              **({"related": related} if related else {}))
            return ContextWindow(full, floor)
        alternatives = _expanded(trigger) if self.expand_concepts else ()
        query = tuple(dict.fromkeys((*direct[:12], *alternatives)))[:36]
        pool = min(128, self.matches * 3) if self.rank_matches else self.matches
        observations = store.view(job, recent=self.recent, anchors=anchors, terms=query,
                                  preferred_terms=direct_codes[:12] if self.rank_matches else (), matches=pool,
                                  include_outgoing=allow_outgoing, **({"related": related} if related else {}))
        if self.rank_matches:
            keep = {item.message_id for item in tail} | {ref.message_id for ref in anchors} | set(related)
            alternatives = set(alternatives)
            direct_set = set(direct)

            def relevance(item):
                words = {word for part in item.parts if part.kind == "text" for word in tokens(part.body)}
                overlap = direct_set & words
                exact = sum(1 for word in overlap if any(ch.isdecimal() for ch in word))
                return exact, len(overlap) * 3 + len(alternatives & words), item.position

            ranked = sorted((item for item in observations if item.message_id not in keep),
                            key=relevance, reverse=True)
            keep.update(item.message_id for item in ranked[:self.matches])
            observations = tuple(item for item in observations if item.message_id in keep)
        return ContextWindow(observations, floor)

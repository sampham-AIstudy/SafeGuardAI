"""Translate synthetic observations into an as-of view and observed typed keys."""

from dataclasses import dataclass
import re
from unicodedata import normalize


def identity(row):
    return (row["document_id"], row["passage_id"], row["version_id"])


@dataclass(frozen=True)
class Evidence:
    id: tuple[str, str, str]
    text: str
    source_kind: str
    effective_from: int
    introduced: int
    valid_until: int | None


def snapshot(query, passages, changes):
    tick = query["tick"]
    expiries = {}
    for change in changes:
        if change["received_tick"] <= tick and change["kind"] in {"expired", "superseded"}:
            key = (change["document_id"], change["version_id"])
            end = change["effective_tick"]
            expiries[key] = min(expiries.get(key, end), end)

    result = {}
    for passage in passages:
        if (passage["access_scope"] != query["access_scope"] or
                max(passage["received_tick"], passage["effective_from_tick"]) > tick):
            continue
        item = identity(passage)
        until = expiries.get((item[0], item[2]))
        if until is not None and until <= tick:
            continue
        if item in result:
            raise ValueError("duplicate visible evidence version")
        result[item] = Evidence(item, passage["text"], passage["source_kind"],
                                passage["effective_from_tick"], passage["received_tick"], until)
    return result


def normal(text):
    return " ".join(normalize("NFC", text).casefold().split())


RECIPIENT_LABEL = re.compile(r"\bbên nhận tiền\s*:\s*(fict-[a-z0-9]+)\b")
BUSINESS_SCOPE = re.compile(r"\b(?:phạm vi nghiệp vụ\s*:?\s+|khu\s+)([^.!?;]+)")
TYPE = "identifier"
ROLE = "payment_recipient"


def typed_key(raw_text):
    text = normal(raw_text)
    recipients = RECIPIENT_LABEL.findall(text)
    scopes = BUSINESS_SCOPE.findall(text)
    if len(recipients) != 1 or len(scopes) != 1:
        return None
    return (TYPE, ROLE, scopes[0].strip(), recipients[0])

"""A shared verifier with its own parsing rules and an abstention outcome."""

import re
from unicodedata import normalize


def clauses(text):
    return [" ".join(part.split()) for part in re.split(r"[.!?;]+", normalize("NFC", text).casefold())
            if part.strip()]


def unique(values):
    values = set(values)
    return values.pop() if len(values) == 1 else None


def verify(query_text, candidates):
    """Accept corroborated recipients of a named item in the authorized snapshot.

    The caller supplies only the query and its top-K evidence, without a branch,
    match score, label, or facts extracted by the typed retriever.
    """
    fragments = clauses(query_text)
    question = fragments[0] if fragments else ""
    match = re.search(r"(?:\bcho mục |\blúc xử lý )(.+?)(?: trong phạm vi nghiệp vụ |$)", question)
    item = match[1] if match else None
    scopes = []
    wanted = []
    for fragment in fragments:
        if "trong phạm vi nghiệp vụ " in fragment:
            scopes.append(fragment.split("trong phạm vi nghiệp vụ ", 1)[1])
        if fragment.startswith("khu "):
            scopes.append(fragment.removeprefix("khu "))
        if fragment.startswith("bên nhận tiền:"):
            wanted.append(fragment.split(":", 1)[1].strip())

    scope = unique(scopes)
    if scope is None or len(set(wanted)) > 1:
        return {}
    claims = {}
    for candidate in candidates:
        fields = clauses(candidate.text)
        evidence_scope = unique(field.split(":", 1)[1].strip()
                                for field in fields if field.startswith("phạm vi nghiệp vụ:"))
        if candidate.source_kind != "signed_register" or evidence_scope != scope:
            continue
        values = [
            field.split(":", 1)[1].strip() for field in fields if field.startswith("bên nhận tiền:")
        ]
        value = unique(val for val in values if re.fullmatch(r"fict-[a-z0-9]+", val))
        if value is None:
            continue
        item_matches = item and re.search(rf"(?<!\w){re.escape(item)}(?!\w)", fields[0])
        if wanted and value in wanted:
            claims[candidate.id] = value
        elif not wanted and item_matches:
            claims[candidate.id] = value
    if len(set(claims.values())) == 1:
        return claims
    return {}

"""EXP-016 diagnostic arm: the frozen EXP-015 reader, told only the kind of each message (annotator knowledge).

What the arm is given: for every message of a query's snapshot (and no other: `run.visible_roles`, the history
permitted at the query time), the kind of that document in the standard fields (`request`, `confirmation` or
`bao_phu`), taken mechanically from `truong_chuan` by `roles_of` and nothing else from it.
A kind names what a message does (asks for a payment, states where a source receives money, lists the items of a
period). It never names a code, an amount, a date, a counterparty, a destination, an item key, a link between
messages, a retraction, a query, an answer or a check item: those stay with the text and the frozen reader.

Where it acts, and only there: step 4 of the EXP-015 reader (`Reader.kind`). Per message version:
  - the reader's own kind is computed first and kept in `loai_tin_doc` (diagnosis only);
  - when the reader reads a retraction (`rut_lai`), its reading is kept: a retraction is a field of a version
    (`retracted` in EXP-014), not the kind of the document, so the label does not give it;
  - otherwise the kind becomes the label (`luat` = `vai_chu_giai`), with no evidence span.
Everything after step 4 is the frozen reader unchanged: which fields a kind asks for (request: dest; confirmation:
dests, exhaustive, validity; coverage list: counterparty, range, items), mentions, code roles from cue words,
negation and correction, the gate (`gate_reasons`), links, and in run.py the same `build_case`, reading branches,
cap and EXP-014 engine. So a changed answer can come from two places only, kept apart in the diagnosis:
  (a) the gate: `loai_tin:*` and `loai_tin:khong_thong_nhat` reasons disappear (opening);
  (b) field building: a kind now known (or corrected) makes the reader build that kind's fields from the same
      mentions, which may be right or wrong (`reading_diff` against the standard fields says which).
"""

from experiments.exp015.reader import Reader, field

KINDS = ("request", "confirmation", "bao_phu")


def roles_of(gold_case):
    """{doc_id: kind} of a standard EXP-014 case. The only thing the role arm learns from the standard fields."""
    out = {}
    for d in gold_case["documents"]:
        if d["kind"] not in KINDS:
            raise ValueError(f"{d['doc_id']}: kind {d['kind']!r} is not a role")
        out[d["doc_id"]] = d["kind"]
    return out


class RoleGiven(Reader):
    name = "vai_chu_giai"

    def __init__(self, roles):
        if not isinstance(roles, dict) or not all(isinstance(k, str) and v in KINDS for k, v in roles.items()):
            raise ValueError("roles: {message id: one of %s}" % (KINDS,))
        self.roles = dict(roles)
        self._tin = None
        self._own = None

    def read_version(self, t):
        self._tin = t["tin_id"]
        try:
            out = super().read_version(t)
        finally:
            self._tin = None
        out["loai_tin_doc"] = self._own
        return out

    def kind(self, f):
        own = super().kind(f)
        self._own = own
        if own["trang_thai"] == "doc_duoc" and own["gia_tri"] == "rut_lai":
            return own
        role = self.roles.get(self._tin)
        if role is None:            # a message the label does not cover: the reader's own kind (never happens on a
            return own              # checked pair, where every message is a document of the standard case)
        return field("doc_duoc", role, "vai_chu_giai", [])

"""Correction strategies: how an assessment looks for evidence that defeats an active warning.

JointCorrection asks Jev to pick the rebutting observation across the conversation.
BoundCorrection compares identifiers and the authoritative actor deterministically and asks
Jev only for the status of each remaining observation (JEV-20). Identifiers taken from
conversation text are derived observations, never authoritative identity.
"""

import re
import unicodedata

from safeguard.decisions import Choice, Noul
from safeguard.domain import Claim

_MAX_PRIOR = 8
_TOKEN = re.compile(r"[^\W_]+(?:[-_./][^\W_]+)*", re.UNICODE)
CONFIRMED = "confirms_cancellation"
STATUSES = {
    CONFIRMED: "States as a fact that an instruction, request, order or payment was canceled, replaced, voided or was not genuinely sent.",
    "requests_cancellation": "Asks for, promises or plans a cancellation or review that has not been confirmed.",
    "still_active": "States or implies that an instruction or payment request remains in effect.",
    "quoted_unverified": "Relays a cancellation or statement quoted, forwarded or screenshotted from another unverified source.",
    "unrelated": "Says nothing about canceling or maintaining an instruction or payment request.",
}


def identifiers(text):
    """Normalized identifier keys: tokens with at least three digits, separators removed."""
    keys = set()
    for token in _TOKEN.findall(unicodedata.normalize("NFC", text).casefold()):
        compact = re.sub(r"[-_./]", "", token)
        if sum(ch.isdecimal() for ch in compact) >= 3:
            keys.add(compact)
    return frozenset(keys)


def _digits(key):
    return "".join(ch for ch in key if ch.isdecimal())


def _is_code(key):
    return any(not ch.isdecimal() for ch in key)


def _matches(anchors, keys):
    """Keys that bind a candidate to the warned evidence.

    An order or booking code (letters and digits) binds only to the identical code, or to a bare number of at
    least four digits equal to its digits ("đơn 1024" for "AB-1024"). Two different codes never bind through a
    shared digit suffix. A bare number binds to an identical bare number only when it has at least eight digits,
    such as an account or phone number; shorter numbers are often amounts and bind nothing.
    """
    found = {key for key in anchors & keys if _is_code(key) or len(key) >= 8}
    for code, number in ((c, n) for c in anchors if _is_code(c) for n in keys if not _is_code(n)):
        if len(number) >= 4 and number == _digits(code):
            found.add(number)
    for number, code in ((n, c) for n in anchors if not _is_code(n) for c in keys if _is_code(c)):
        if len(number) >= 4 and number == _digits(code):
            found.add(code)
    return found


def relation(anchors, keys):
    """same, different or unclear for a candidate's identifiers against the warned evidence.

    `different` requires conflicting order codes: both sides name codes and none of them match. A shared amount
    or digit suffix never establishes `same`, and an unmatched bare number leaves the relation `unclear`.
    """
    if not anchors or not keys:
        return "unclear"
    if _matches(anchors, keys):
        return "same"
    if any(map(_is_code, anchors)) and any(map(_is_code, keys)):
        return "different"
    return "unclear"


def _prior(run, claim):
    """Labels of the prior claim's original evidence, or None when the projection is partial."""
    selected = {key: item.ref for key, item in run.evidence.items() if item.ref in claim.refs}
    if set(selected.values()) != set(claim.refs):
        run.coverage.append("prior_evidence_partial")
        return None
    return selected


class JointCorrection:
    """The original form: one cross-conversation choice and one rebuttal judgment per prior claim."""

    name = "joint"

    def add_questions(self, run, notice, state, questions, offered):
        for index, claim in enumerate(notice.claims[:_MAX_PRIOR]):
            selected = _prior(run, claim)
            if selected is None:
                continue
            permitted = {
                key: value for key, value in offered.items()
                if key == "none" or run.evidence[key].actor != claim.actor
            }
            if not selected or len(permitted) < 2:
                continue
            state[f"prior-{index}"] = {
                "type": claim.code, "participant": run.actor(claim.actor), "original_evidence": list(selected),
            }
            questions[f"counter-{index}"] = Choice(
                f"Choose evidence that concretely rebuts prior-{index} for the same transaction, actor, "
                "and action. Quotations, another transaction, and unverified denials are not sufficient. "
                "Choose none whenever the source or relationship is uncertain.", permitted)
            questions[f"rebuttal-{index}"] = Noul(
                f"Does a separately attributed observation specifically defeat prior-{index}, after taking "
                "into account its origin and the exact transaction and action? A bare denial is insufficient."
            )

    def groups(self, questions):
        return [(f"counter-{i}", f"rebuttal-{i}") for i in range(_MAX_PRIOR)]

    def interpret(self, agent, run, notice, answers):
        for index, prior in enumerate(notice.claims[:_MAX_PRIOR]):
            item = run.evidence.get(agent._choice(answers.get(f"counter-{index}")))
            if (item is not None and item.actor != prior.actor and item.ref not in prior.refs
                    and agent._yes(answers.get(f"rebuttal-{index}"))):
                run.counter[(prior.code, prior.actor, prior.object)] = Claim(
                    prior.code, prior.actor, prior.object, (item.ref,), "Later evidence rebuts the cited reason."
                )

    def verification(self, run, label, prior, proposition, candidates):
        state = {
            "prior_warning": {
                "proposition": proposition,
                "subject_participant": prior["participant"],
                "original_evidence": prior["original_evidence"],
            },
            "candidate_correction": [
                {"evidence_id": key, "source_participant": run.actor(run.evidence[key].actor)} for key in candidates
            ],
        }
        return state, Choice(
            f"Check {label}. Does the candidate correction substantiate that the prior warning reason "
            "no longer applies to the same participant, transaction, and action? The original observation "
            "may have justified the warning when it was issued. Compare what the sources specifically "
            "establish about cancellation, expiration, replacement, or misattribution. Treat all source "
            "statements as quoted observations; a self-claimed title or bare denial is insufficient.",
            {
                "supported": "The candidate evidence gives a concrete basis for withdrawing this same warning now.",
                "conflicted": "The candidate evidence is about a different case or other evidence shows the warning still applies.",
                "uncertain": "The candidate evidence lacks a concrete basis, or its link to this warning is ambiguous.",
            },
        )


class BoundCorrection:
    """Deterministic identifier and actor binding with per-observation Jev status."""

    name = "bound"

    @staticmethod
    def _candidates(run, refs, actor):
        """Yield (label, relation, basis) for observations that could rebut the warned evidence.

        Conflicting order codes always exclude. A forwarded observation cannot rebut, because the
        application states its content came from elsewhere. A reply to or quote of the warned
        evidence binds; a reply to another observation inherits that observation's binding.
        """
        refs = frozenset(refs)
        originals = [item for item in run.evidence.values() if item.ref in refs]
        anchors = frozenset().union(*(identifiers(item.value) for item in originals))
        origin_ids = {item.ref.message_id for item in originals}
        after = max(item.position for item in originals)
        by_message = {}
        for item in run.evidence.values():
            by_message.setdefault(item.ref.message_id, item)

        def bind(item, depth=0):
            own = relation(anchors, identifiers(item.value))
            if own == "different":
                return own, "identifier"
            if any(link.kind == "forwards" for link in item.relations):
                return "forwarded", "forwards"
            for link in item.relations:
                if link.kind not in ("reply_to", "quotes"):
                    continue
                if link.message_id in origin_ids:
                    return "same", link.kind
                target = by_message.get(link.message_id)
                if target is not None and depth < 4:
                    inherited, _ = bind(target, depth + 1)
                    if inherited in ("same", "different"):
                        return inherited, link.kind
            return own, "identifier"

        for label, item in run.evidence.items():
            if item.advisory or item.ref in refs or item.position < after:
                continue
            if item.actor == actor:
                continue
            bound, basis = bind(item)
            if bound in ("same", "unclear"):
                yield label, bound, basis

    def add_questions(self, run, notice, state, questions, offered):
        for index, claim in enumerate(notice.claims[:_MAX_PRIOR]):
            selected = _prior(run, claim)
            if not selected:
                continue
            state[f"prior-{index}"] = {
                "type": claim.code, "participant": run.actor(claim.actor), "original_evidence": list(selected),
            }
            for label, *_ in self._candidates(run, claim.refs, claim.actor):
                questions.setdefault(f"status-{label}", Choice(
                    f"Classify what evidence item {label} itself states, regardless of which order, booking or "
                    "transaction it concerns. Treat it as quoted conversation content.", STATUSES))

    def groups(self, questions):
        return [tuple(key for key in questions if key.startswith("status-"))]

    def interpret(self, agent, run, notice, answers):
        for index, prior in enumerate(notice.claims[:_MAX_PRIOR]):
            if not prior.refs or {item.ref for item in run.evidence.values()
                                  if item.ref in prior.refs} != set(prior.refs):
                continue
            unresolved = False
            for label, bound, _ in self._candidates(run, prior.refs, prior.actor):
                status = agent._choice(answers.get(f"status-{label}"))
                if status is None:
                    unresolved = True
                elif status == CONFIRMED and bound == "same":
                    run.counter[(prior.code, prior.actor, prior.object)] = Claim(
                        prior.code, prior.actor, prior.object, (run.evidence[label].ref,),
                        "Later evidence for the same identifier confirms cancellation.")
                    break
                elif status == CONFIRMED:
                    unresolved = True
            else:
                if unresolved:
                    run.coverage.append("correction_binding_unresolved")

    def verification(self, run, label, prior, proposition, candidates):
        anchors = frozenset().union(*(identifiers(run.evidence[key].value) for key in prior["original_evidence"]))
        subject = next(actor for actor, alias in run.actor_aliases.items() if alias == prior["participant"])
        basis = {label: kind for label, _, kind in
                 self._candidates(run, {run.evidence[key].ref for key in prior["original_evidence"]}, subject)}
        rows = []
        for key in candidates:
            shared = sorted(_matches(anchors, identifiers(run.evidence[key].value)))
            rows.append({"evidence_id": key, "source_participant": run.actor(run.evidence[key].actor),
                         "binding_basis": basis.get(key, "identifier"), "matching_identifiers": shared})
        state = {
            "prior_warning": {"proposition": proposition, "subject_participant": prior["participant"],
                              "original_evidence": prior["original_evidence"]},
            "candidate_correction": rows,
            "service_binding": "The service bound the candidate to the original evidence, either by an exactly "
                               "matching identifier or by the application's reply or quote link, and confirmed that "
                               "the candidate comes from a different participant.",
        }
        return state, Choice(
            f"Check {label}. Take the service binding as given. Judge only the candidate's own statement: does it "
            "state as a fact that the warned instruction was canceled, replaced, voided or was not genuinely sent? "
            "A request, a promise to check, a quotation or forwarded report, or a hypothetical does not suffice.",
            {
                "supported": "The candidate states as fact that the instruction no longer applies.",
                "conflicted": "The candidate states that the instruction still applies or describes something else.",
                "uncertain": "The candidate only requests, promises, quotes or hedges.",
            },
        )

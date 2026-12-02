"""Warning rules operate on claims and leave publication to the store."""

from dataclasses import dataclass

from safeguard.domain import NoticeProposal


def claim_identity(claim):
    return claim.code, claim.actor, claim.object


@dataclass(frozen=True, slots=True)
class EvidenceWarningPolicy:
    def evaluate(self, job, assessment, prior, defeated_before=()):
        """`defeated_before` holds claims an earlier correction removed; the same claim on the same evidence
        is not reasserted. New evidence for the same code and actor still warns."""
        if assessment.status == "unavailable":
            return None
        defeated = {claim_identity(claim) for claim in assessment.counter}
        withdrawn = {(claim_identity(claim), frozenset(claim.refs)) for claim in defeated_before}
        current = {claim_identity(claim): claim for claim in prior.claims} if prior else {}
        retained = {key: claim for key, claim in current.items() if key not in defeated}
        for claim in assessment.claims:
            key = claim_identity(claim)
            if key not in defeated and (key, frozenset(claim.refs)) not in withdrawn:
                retained.setdefault(key, claim)
        if prior is None:
            if not retained:
                return None
            return NoticeProposal(0, "created", job.id, tuple(retained.values()), "supported_risk")
        if tuple(retained) == tuple(current):
            return None
        if not retained:
            return NoticeProposal(prior.version, "retracted", prior.id, (), "supported_correction")
        return NoticeProposal(prior.version, "updated", prior.id, tuple(retained.values()), "material_change")

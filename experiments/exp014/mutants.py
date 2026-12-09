"""Deliberately broken versions of the assignment generator. The labels (and the dev expectations) must catch each.

PartialAsComplete    on running out of budget, hands the assignments found so far to EXP-013 as if complete
CoverageAnyScope     applies a coverage statement to every document with a usable observation, ignoring its scope
CoverageIgnoresTime  uses the latest version of every coverage statement, even one not yet known at the query time
RevokedEvidence      uses observations, coverage statements and links whose access grant has been revoked
PairIgnored          ignores `cung_khoan` / `khac_khoan` links
StaleObservation     reads the first known version of each document instead of the current one (ignores corrections)
"""

from experiments.exp014.engine import Generate, Limited


class PartialAsComplete(Limited):
    name = "PartialAsComplete"

    def classify(self, variables, domain, constraints, options, finished, stats):
        return super().classify(variables, domain, constraints, options, True, stats)


class CoverageAnyScope(Generate):
    name = "CoverageAnyScope"

    def in_scope(self, statement, obs):
        return True


class CoverageIgnoresTime(Generate):
    name = "CoverageIgnoresTime"

    def coverage(self, case, at, revoked):
        return super().coverage(case, 10 ** 12, revoked)


class RevokedEvidence(Generate):
    name = "RevokedEvidence"

    def evidence_revoked(self, case, at):
        return set()


class PairIgnored(Generate):
    name = "PairIgnored"

    def links(self, case, at, revoked, variables):
        return []


class StaleObservation(Generate):
    name = "StaleObservation"

    def observed(self, case, doc_id, at, revoked):
        doc = case["documents"][doc_id]
        known = [v for v in doc["versions"] if v["known_at"] <= at]
        if not known or known[0].get("retracted") or doc["access"] in revoked:
            return None
        return known[0]["obs"]


MUTANTS = (PartialAsComplete, CoverageAnyScope, CoverageIgnoresTime, RevokedEvidence, PairIgnored, StaleObservation)

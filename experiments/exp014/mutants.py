"""Deliberately broken versions of the assignment generator. The labels (and the dev expectations) must catch each.

PartialAsComplete      on running out of budget, hands the assignments found so far to EXP-013 as if complete
CoverageAnyScope       applies a coverage statement to every item, ignoring its counterparty and date range
CoverageIgnoresTime    uses the latest version of every coverage statement, even one not yet known at the query time
RevokedEvidence        uses observations, coverage statements and links whose access grant has been revoked
PairIgnored            ignores `cung_khoan` / `khac_khoan` links
StaleObservation       reads the first known version of each other document instead of the current one
LocalUnknown           the e0bd36b reading of items outside the ledger: any two unnamed outside items satisfy both
                       "same item" and "different items", and observations on an unnamed item are not merged
LatestRequestVersion   the e0bd36b reading of request versions: every version's claim uses the current version's
                       observation
AnonNameAsInfo         the 96bf736 choice of what to ask: compares each asked document's raw item token across worlds,
                       so the number of an unnamed outside item (a name internal to one world) counts as information
"""

from experiments.exp013.engine import Certain
from experiments.exp014.engine import Generate, Limited, PerVersion, is_anon


class PartialAsComplete(Limited):
    name = "PartialAsComplete"

    def classify(self, variables, ledger, constraints, options, finished, stats):
        return super().classify(variables, ledger, constraints, options, True, stats)


class CoverageAnyScope(Generate):
    name = "CoverageAnyScope"

    def in_scope(self, statement, ben, ngay):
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

    def observed(self, case, doc_id, at, revoked, version=None):
        doc = case["documents"][doc_id]
        if version is not None:
            return super().observed(case, doc_id, at, revoked, version)
        known = [v for v in doc["versions"] if v["known_at"] <= at]
        if not known or known[0].get("retracted") or doc["access"] in revoked:
            return None
        return known[0]["obs"]


class LocalUnknown(Generate):
    name = "LocalUnknown"

    @staticmethod
    def pair_ok(kind, x, y):
        if is_anon(x) and is_anon(y):
            return True
        return Generate.pair_ok(kind, x, y)

    def item_ok(self, item, docs, facts, ledger, statements):
        if is_anon(item):
            return all(super(LocalUnknown, self).item_ok(item, [d], facts, ledger, statements) for d in docs)
        return super().item_ok(item, docs, facts, ledger, statements)


class LatestRequestVersion(Generate):
    name = "LatestRequestVersion"

    def request_version(self, case, query, version):
        return self.current(case["documents"][query["request"]], query["at"])


class RawTokens(PerVersion):
    deciding_sets = Certain.deciding_sets


class AnonNameAsInfo(Generate):
    name = "AnonNameAsInfo"
    words_engine = RawTokens


MUTANTS = (PartialAsComplete, CoverageAnyScope, CoverageIgnoresTime, RevokedEvidence, PairIgnored, StaleObservation,
           LocalUnknown, LatestRequestVersion, AnonNameAsInfo)

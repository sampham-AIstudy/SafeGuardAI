"""Deliberately broken versions of the mechanism. The hand labels (and the dev expectations) must catch each one.

VacuousEmpty        treats an empty assignment set as proving every atom (intersection over no worlds)
UncoveredSkipped    drops an unassigned document instead of marking the world unknown
ExhaustiveAll       reads every list as exhaustive, so "names another code" becomes "excludes d"
IgnoreRevoke        ignores access revocation of confirmations and of the request
IgnoreAuthority     accepts a statement from a source without authority for the item
IgnoreValidity      ignores the validity interval of a statement
StaleVersion        uses the first known version of every document instead of the current one
"""

from experiments.exp013.engine import STRENGTH, Certain


class VacuousEmpty(Certain):
    name = "VacuousEmpty"

    def claim(self, seen, common, request):
        if not seen:
            return {"menh_de": STRENGTH[0], "yeu_cau": request, "phien_ban": [], "dich": []}
        return super().claim(seen, common, request)


class UncoveredSkipped(Certain):
    name = "UncoveredSkipped"

    def evaluate(self, case, query, option, req_version, revoked, stats):
        docs = case["documents"]
        request = docs[query["request"]]
        if request["item"] is None and request["doc_id"] not in option:
            return super().evaluate(case, query, option, req_version, revoked, stats)
        # Pretend every other unassigned document is simply absent.
        filled = dict(option)
        for d, doc in docs.items():
            if doc["item"] is None and d not in filled:
                filled[d] = "__absent__"
        world = super().evaluate(case, query, filled, req_version, revoked, stats)
        world["option"] = option
        return world


class ExhaustiveAll(Certain):
    name = "ExhaustiveAll"

    def classify(self, version, dest):
        return "support" if dest in version["dests"] else "exclude"


class IgnoreRevoke(Certain):
    name = "IgnoreRevoke"

    def revoked(self, case, at):
        return set()


class IgnoreAuthority(Certain):
    name = "IgnoreAuthority"

    def has_authority(self, case, source, item, at):
        return True


class IgnoreValidity(Certain):
    name = "IgnoreValidity"

    def usable(self, case, doc, version, item, at, revoked):
        if version["retracted"]:
            return "rut"
        return super().usable(case, doc, version | {"valid": (0, None)}, item, at, revoked)


class StaleVersion(Certain):
    name = "StaleVersion"

    def current(self, doc, at):
        known = [v for v in doc["versions"] if v["known_at"] <= at]
        return known[0] if known else None


MUTANTS = (VacuousEmpty, UncoveredSkipped, ExhaustiveAll, IgnoreRevoke, IgnoreAuthority, IgnoreValidity,
           StaleVersion)

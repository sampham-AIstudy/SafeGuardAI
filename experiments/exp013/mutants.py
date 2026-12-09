"""Deliberately broken versions of the mechanism. The hand labels (and the dev expectations) must catch each one.

VacuousEmpty        treats an empty assignment set as proving every atom (intersection over no worlds)
UncoveredSkipped    drops an unassigned document instead of marking the world unknown
ExhaustiveAll       reads every list as exhaustive, so "names another code" becomes "excludes d"
IgnoreRevoke        ignores access revocation of confirmations and of the request
IgnoreAuthority     accepts a statement from a source without authority for the item
IgnoreValidity      ignores the validity interval of a statement
StaleVersion        uses the first known version of every document instead of the current one
VerdictLink         chooses links by internal verdict and over every variable, known yet or not (aba9679 behaviour)
LeakRevoked         exports the version history of a request that may not be used (aba9679 behaviour)
"""

from experiments.exp013.engine import STRENGTH, Certain


class VacuousEmpty(Certain):
    name = "VacuousEmpty"

    def claim(self, query, common, dests, case):
        if not common:
            current = self.current(case["documents"][query["request"]], query["at"])
            return {"yeu_cau": query["request"], "gia_dinh_ban_mo": False, "menh_de_theo_ban": [
                {"phien_ban": current["version"], "dich": current["dest"], "menh_de": STRENGTH[0]}]}
        return super().claim(query, common, dests, case)


class UncoveredSkipped(Certain):
    name = "UncoveredSkipped"

    def uncovered(self, case, query, option):
        request = query["request"]
        return [request] if case["documents"][request]["item"] is None and request not in option else []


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


class VerdictLink(Certain):
    name = "VerdictLink"

    def outcome(self, world, request):
        return world["verdict"]

    def available(self, case, query, variables, seen):
        names = list(variables)
        if len({w["version"] for w in seen}) > 1:
            names.append(f"{query['request']}#phien_ban")
        return names


class LeakRevoked(Certain):
    name = "LeakRevoked"

    def unusable_request(self, case, query, options, variables, empty, stats):
        out = super().unusable_request(case, query, options, variables, empty, stats)
        request = case["documents"][query["request"]]
        known = [v for v in request["versions"] if v["known_at"] <= query["at"]]
        if len({v["dest"] for v in known}) > 1:
            out["issues"]["phien_ban"] = {"phien_ban": [v["version"] for v in known],
                                          "dich": sorted({v["dest"] for v in known}), "neo": query["anchored"]}
        return out


MUTANTS = (VacuousEmpty, UncoveredSkipped, ExhaustiveAll, IgnoreRevoke, IgnoreAuthority, IgnoreValidity,
           StaleVersion, VerdictLink, LeakRevoked)

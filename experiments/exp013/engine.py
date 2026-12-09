"""EXP-013 mechanism: the narrow claim about a request's destination that every admissible assignment proves.

A world is one admissible assignment of documents to items (plus, when the advice cannot be pinned to a request
version, one known version of the request). In each world the destination d of the request is compared with the
usable authoritative statements about the request's item:

  usable statement  the confirmation's current version is not retracted, its access grant is not revoked, its source
                    has authority for the item at the query time, and the query time lies in its validity interval
  khop              some usable statement lists d and none excludes it
  lech              some usable exhaustive list excludes d and none lists it
  xung_dot          one usable statement lists d and a usable exhaustive list excludes it
  chua_xac_nhan     only non-exhaustive statements naming other codes
  thieu_can_cu      no usable statement about the item at all
  chua_ro           the request or a known confirmation has no item in this world (assignment does not cover it)
  khong_dung_duoc   the request itself may not be used (access revoked)

Each verdict proves a small set of atoms (ATOMS). The certain claim is the strongest atom in the intersection over
all worlds. An empty world set proves nothing: it is reported as `gan: rong`, never as a vacuous truth. When worlds
disagree, the minimum sets of variables whose values decide the verdict are the links to check.
"""

from collections import Counter
from itertools import combinations

from experiments.exp013.contract import contains

STRENGTH = ("d_duoc_xac_nhan", "d_bi_loai", "nguon_xung_dot", "d_chua_duoc_xac_nhan")
ATOMS = {
    "khop": frozenset({"d_duoc_xac_nhan"}),
    "lech": frozenset({"d_bi_loai", "d_chua_duoc_xac_nhan"}),
    "chua_xac_nhan": frozenset({"d_chua_duoc_xac_nhan"}),
    "thieu_can_cu": frozenset({"d_chua_duoc_xac_nhan"}),
    "xung_dot": frozenset({"nguon_xung_dot"}),
    "chua_ro": frozenset(),
    "khong_dung_duoc": frozenset(),
}
CHECK_FOR_CLAIM = {"d_duoc_xac_nhan": None, "d_bi_loai": "dich", "nguon_xung_dot": "xung_dot",
                   "d_chua_duoc_xac_nhan": "can_cu"}
MISSING = "?"


def version_var(request):
    return f"{request}#phien_ban"


class Certain:
    """Enumerate every admissible world and keep what all of them prove."""

    name = "tat_ca"
    early_stop = False

    # ---- what is known at the query time -----------------------------------------------------------------
    def current(self, doc, at):
        known = [v for v in doc["versions"] if v["known_at"] <= at]
        return known[-1] if known else None

    def revoked(self, case, at):
        out = set()
        for row in case["access"]:
            if row["known_at"] <= at:
                (out.add if row["op"] == "revoke" else out.discard)(row["grant"])
        return out

    def assignment(self, case, at):
        known = [s for s in case["assignments"] if s["known_at"] <= at]
        return known[-1] if known else None

    def request_versions(self, case, query):
        request = case["documents"][query["request"]]
        known = [v for v in request["versions"] if v["known_at"] <= query["at"]]
        return [self.current(request, query["at"])] if query["anchored"] else known

    def options(self, case, query):
        """(options, variables, empty?) for the assignment set known at the query time."""
        current = self.assignment(case, query["at"])
        if current is None:
            return [{}], [], False
        return current["options"], current["variables"], not current["options"]

    def worlds(self, case, query):
        options, _, _ = self.options(case, query)
        return [(o, v) for o in options for v in self.request_versions(case, query)]

    # ---- one world ---------------------------------------------------------------------------------------
    def has_authority(self, case, source, item, at):
        return any(item in g["items"] and contains(g["valid"], at) for g in case["sources"][source])

    def usable(self, case, doc, version, item, at, revoked):
        if version["retracted"]:
            return "rut"
        if doc["access"] in revoked:
            return "mat_quyen"
        if not self.has_authority(case, doc["source"], item, at):
            return "khong_tham_quyen"
        if not contains(version["valid"], at):
            return "het_hieu_luc"
        return None

    def classify(self, version, dest):
        if dest in version["dests"]:
            return "support"
        return "exclude" if version["exhaustive"] else "other"

    def evaluate(self, case, query, option, req_version, revoked, stats):
        at, docs = query["at"], case["documents"]
        request = docs[query["request"]]
        known = {d: self.current(doc, at) for d, doc in docs.items() if doc["kind"] == "confirmation"}
        known = {d: v for d, v in known.items() if v is not None}
        open_known = [d for d in [query["request"], *sorted(known)] if docs[d]["item"] is None]
        uncovered = sorted(d for d in open_known if d not in option)
        world = {"option": option, "version": req_version["version"], "dest": req_version["dest"],
                 "item": request["item"] or option.get(request["doc_id"]), "uncovered": uncovered,
                 "support": [], "exclude": [], "other": [], "rejected": {}, "conflict": []}
        stats["worlds_evaluated"] += 1
        if request["access"] in revoked:
            world["rejected"][request["doc_id"]] = "mat_quyen"
            world["verdict"] = "khong_dung_duoc"
            return world
        if uncovered:
            world["verdict"] = "chua_ro"
            return world
        item, dest, usable = world["item"], world["dest"], []
        for d in sorted(known):
            doc = docs[d]
            if (doc["item"] or option.get(d)) != item:
                continue
            stats["doc_checks"] += 1
            reason = self.usable(case, doc, known[d], item, at, revoked)
            if reason is not None:
                world["rejected"][d] = reason
                continue
            usable.append(d)
            world[self.classify(known[d], dest)].append(d)
        # Two usable statements conflict when one is an exhaustive list and the other names a code outside it.
        conflict = set()
        for e in usable:
            if known[e]["exhaustive"]:
                for x in usable:
                    if x != e and not set(known[x]["dests"]) <= set(known[e]["dests"]):
                        conflict |= {e, x}
        world["conflict"] = sorted(conflict)
        if world["support"] and world["exclude"]:
            world["verdict"] = "xung_dot"
        elif world["support"]:
            world["verdict"] = "khop"
        elif world["exclude"]:
            world["verdict"] = "lech"
        elif world["other"]:
            world["verdict"] = "chua_xac_nhan"
        else:
            world["verdict"] = "thieu_can_cu"
        return world

    # ---- across worlds -----------------------------------------------------------------------------------
    def deciding_sets(self, seen, variables, request, stats):
        """All minimum-size variable sets whose values determine the verdict over the worlds seen."""
        def value(world, var):
            return world["version"] if var == version_var(request) else world["option"].get(var, MISSING)

        for size in range(1, len(variables) + 1):
            found = []
            for subset in combinations(variables, size):
                stats["subset_checks"] += 1
                table, ok = {}, True
                for w in seen:
                    key = tuple(value(w, v) for v in subset)
                    if table.setdefault(key, w["verdict"]) != w["verdict"]:
                        ok = False
                        break
                if ok:
                    found.append(list(subset))
            if found:
                return found
        return [list(variables)]

    def answer(self, case, query, detail=False):
        stats = {"worlds_evaluated": 0, "doc_checks": 0, "subset_checks": 0, "stopped_early": False}
        request = query["request"]
        revoked = self.revoked(case, query["at"])
        options, variables, empty = self.options(case, query)
        worlds = self.worlds(case, query)
        seen, common = [], None
        for option, req_version in worlds:
            world = self.evaluate(case, query, option, req_version, revoked, stats)
            seen.append(world)
            common = ATOMS[world["verdict"]] if common is None else common & ATOMS[world["verdict"]]
            if self.early_stop and not common and len(seen) < len(worlds):
                stats["stopped_early"] = True
                break
        claim = self.claim(seen, common, request)
        check = self.check(case, query, seen, claim, variables, empty, stats)
        issues = self.issues(case, query, seen, empty, revoked)
        out = {"query_id": query["query_id"], "at": query["at"], "claim": claim, "check": check, "issues": issues,
               "diagnostics": {"worlds": len(worlds), "verdicts": dict(sorted(Counter(w["verdict"] for w in seen)
                                                                               .items())),
                               "rejected": self.rejected(seen)},
               "stats": stats}
        if detail:
            out["diagnostics"]["per_world"] = [{k: w[k] for k in ("option", "version", "item", "verdict", "support",
                                                                   "exclude", "other", "uncovered")} for w in seen]
        return out

    def claim(self, seen, common, request):
        if not seen or not common:
            return None
        atom = next(a for a in STRENGTH if a in common)
        return {"menh_de": atom, "yeu_cau": request, "phien_ban": sorted({w["version"] for w in seen}),
                "dich": sorted({w["dest"] for w in seen})}

    def check(self, case, query, seen, claim, variables, empty, stats):
        request, entries = query["request"], set()
        if empty:
            entries.add(("gan", tuple(variables)))
        uncovered = sorted({d for w in seen for d in w["uncovered"]})
        if uncovered:
            entries.add(("gan", tuple(uncovered)))
        if len({w["verdict"] for w in seen}) > 1:
            names = list(variables)
            if len({w["version"] for w in seen}) > 1:
                names.append(version_var(request))
            if stats["stopped_early"]:
                versions = self.request_versions(case, query)
                if len({v["version"] for v in versions}) > 1 and version_var(request) not in names:
                    names.append(version_var(request))
                entries.add(("phan_biet", tuple(names)))
            else:
                for subset in self.deciding_sets(seen, names, request, stats):
                    entries.add(("phan_biet", tuple(subset)))
        if claim is not None:
            kind = CHECK_FOR_CLAIM[claim["menh_de"]]
            if kind == "xung_dot":
                entries.add(("xung_dot", tuple(sorted({d for w in seen for d in w["support"] + w["exclude"]}))))
            elif kind is not None:
                entries.add((kind, (request,)))
        if seen and all(w["verdict"] == "khong_dung_duoc" for w in seen):
            entries.add(("quyen", (request,)))
        return [{"loai": kind, "muc": list(muc)} for kind, muc in sorted(entries)]

    def issues(self, case, query, seen, empty, revoked):
        request = case["documents"][query["request"]]
        uncovered = sorted({d for w in seen for d in w["uncovered"]})
        conflicts = {}
        for w in seen:
            if w["conflict"]:
                conflicts.setdefault(w["item"], set()).update(w["conflict"])
        quyen = {d for w in seen for d, why in w["rejected"].items() if why == "mat_quyen"}
        known = [v for v in request["versions"] if v["known_at"] <= query["at"]]
        dests = sorted({v["dest"] for v in known})
        return {
            "thieu_can_cu": sorted({w["item"] for w in seen if w["verdict"] in ("chua_xac_nhan", "thieu_can_cu")}),
            "xung_dot": [{"item": k, "docs": sorted(v)} for k, v in sorted(conflicts.items())],
            "gan": {"trang_thai": "rong" if empty else ("thieu_phu" if uncovered else "du"), "thieu": uncovered},
            "quyen": sorted(quyen),
            "phien_ban": ({"phien_ban": [v["version"] for v in known], "dich": dests, "neo": query["anchored"]}
                          if len(dests) > 1 else None),
        }

    def rejected(self, seen):
        out = {}
        for w in seen:
            for d, why in w["rejected"].items():
                out.setdefault(d, set()).add(why)
        return {d: sorted(v) for d, v in sorted(out.items())}


class EarlyStop(Certain):
    """Cost variant: stop at the first world that leaves no common atom. It cannot then name the deciding link."""

    name = "dung_som"
    early_stop = True

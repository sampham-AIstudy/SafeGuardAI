"""EXP-013 mechanism: the narrow claims about a request's destination that every admissible assignment proves.

A world is one admissible assignment of documents to items plus one request version: the current version when the
advice can be pinned to a version (`anchored`), otherwise each known version in turn. In each world the destination d
of that version is compared with the usable authoritative statements about the request's item:

  usable statement  the confirmation's current version is not retracted, its access grant is not revoked, its source
                    has authority for the item at the query time, and the query time lies in its validity interval
  khop              some usable statement lists d and none excludes it
  lech              some usable exhaustive list excludes d and none lists it
  xung_dot          one usable statement lists d and a usable exhaustive list excludes it
  chua_xac_nhan     only non-exhaustive statements naming other codes
  thieu_can_cu      no usable statement about the item at all
  chua_ro           the request or a known confirmation has no item in this world (assignment does not cover it)

Each verdict proves a set of atoms (ATOMS). The only entailment between atoms is d_bi_loai => d_chua_duoc_xac_nhan;
the other atoms are unrelated. For every request version in scope the claim is the strongest atom in the intersection
over that version's worlds; the intersection always has a unique strongest atom (see plan §3). An empty world set
proves nothing: it is reported as `gan: rong`, never as a vacuous truth.

What the user can be told and asked is a function of each world's outcome: the strongest atom it proves and the check
it requires. Two worlds that differ only in an internal verdict (chua_xac_nhan vs thieu_can_cu) have the same outcome.
When outcomes differ, the links to check are the minimum sets of variables known at the query time whose values
decide the outcome; each set is an alternative, and the variables inside one set must be checked together.

Export contract (G9): when the request itself may not be used, no value from it (versions, codes, number of versions)
reaches any exported field, diagnostics included. Values of revoked confirmations are never exported either.
"""

from collections import Counter
from itertools import combinations

from experiments.exp013.contract import contains

STRENGTH = ("d_duoc_xac_nhan", "d_bi_loai", "nguon_xung_dot", "d_chua_duoc_xac_nhan")
ENTAILS = {"d_bi_loai": frozenset({"d_chua_duoc_xac_nhan"})}
ATOMS = {
    "khop": frozenset({"d_duoc_xac_nhan"}),
    "lech": frozenset({"d_bi_loai", "d_chua_duoc_xac_nhan"}),
    "chua_xac_nhan": frozenset({"d_chua_duoc_xac_nhan"}),
    "thieu_can_cu": frozenset({"d_chua_duoc_xac_nhan"}),
    "xung_dot": frozenset({"nguon_xung_dot"}),
    "chua_ro": frozenset(),
}
CHECK_FOR_ATOM = {"d_duoc_xac_nhan": None, "d_bi_loai": "dich", "nguon_xung_dot": "xung_dot",
                  "d_chua_duoc_xac_nhan": "can_cu"}
MISSING = "?"


def version_var(request):
    return f"{request}#phien_ban"


def strongest(atoms):
    return next((a for a in STRENGTH if a in atoms), None)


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

    def assumes_open_version(self, case, query):
        """True when the claim is presented as being about the version the user has open without anchoring."""
        return False

    def options(self, case, query):
        """(options, variables, empty?) for the assignment set known at the query time."""
        current = self.assignment(case, query["at"])
        if current is None:
            return [{}], [], False
        return current["options"], current["variables"], not current["options"]

    def worlds(self, case, query):
        options, _, _ = self.options(case, query)
        return [(o, v) for o in options for v in self.request_versions(case, query)]

    def known_docs(self, case, at):
        return {d for d, doc in case["documents"].items() if any(v["known_at"] <= at for v in doc["versions"])}

    def uncovered(self, case, query, option):
        """Known documents with no item in this option. Depends on the option only, never on request content."""
        docs, known = case["documents"], self.known_docs(case, query["at"])
        relevant = {d for d in known if d == query["request"] or docs[d]["kind"] == "confirmation"}
        return sorted(d for d in relevant if docs[d]["item"] is None and d not in option)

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
        world = {"option": option, "version": req_version["version"], "dest": req_version["dest"],
                 "item": request["item"] or option.get(request["doc_id"]),
                 "uncovered": self.uncovered(case, query, option),
                 "support": [], "exclude": [], "other": [], "rejected": {}, "conflict": []}
        stats["worlds_evaluated"] += 1
        if world["uncovered"]:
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

    def outcome(self, world, request):
        """What this world lets us say and what it asks the user to do. Equal outcomes need no distinguishing."""
        atom = strongest(ATOMS[world["verdict"]])
        if world["verdict"] == "chua_ro":
            return atom, (("gan", tuple(world["uncovered"])),)
        kind = CHECK_FOR_ATOM[atom]
        if kind is None:
            return atom, ()
        if kind == "xung_dot":
            return atom, (("xung_dot", tuple(sorted(world["support"] + world["exclude"]))),)
        return atom, ((kind, (request,)),)

    # ---- across worlds -----------------------------------------------------------------------------------
    def deciding_sets(self, seen, variables, request, stats):
        """All minimum-size variable sets whose values determine the outcome over the worlds seen."""
        def value(world, var):
            return world["version"] if var == version_var(request) else world["option"].get(var, MISSING)

        for size in range(1, len(variables) + 1):
            found = []
            for subset in combinations(variables, size):
                stats["subset_checks"] += 1
                table, ok = {}, True
                for w in seen:
                    key = tuple(value(w, v) for v in subset)
                    if table.setdefault(key, w["outcome"]) != w["outcome"]:
                        ok = False
                        break
                if ok:
                    found.append(list(subset))
            if found:
                return found
        return [list(variables)]

    def answer(self, case, query, detail=False):
        stats = {"worlds_evaluated": 0, "doc_checks": 0, "subset_checks": 0, "stopped_early": False}
        request = case["documents"][query["request"]]
        revoked = self.revoked(case, query["at"])
        options, variables, empty = self.options(case, query)
        if request["access"] in revoked:
            return self.unusable_request(case, query, options, variables, empty, stats)
        worlds = self.worlds(case, query)
        versions = sorted({v["version"] for _, v in worlds})
        seen, common = [], {}
        for option, req_version in worlds:
            world = self.evaluate(case, query, option, req_version, revoked, stats)
            world["outcome"] = self.outcome(world, query["request"])
            seen.append(world)
            v, atoms = world["version"], ATOMS[world["verdict"]]
            common[v] = atoms if v not in common else common[v] & atoms
            if (self.early_stop and len(seen) < len(worlds) and len(common) == len(versions)
                    and not any(common.values())):
                stats["stopped_early"] = True
                break
        dests = {w["version"]: w["dest"] for w in seen}
        claim = self.claim(query, common, dests, case)
        overall = None
        for atoms in common.values():
            overall = atoms if overall is None else overall & atoms
        check = self.check(case, query, seen, overall or frozenset(), variables, empty, stats)
        issues = self.issues(case, query, seen, empty)
        out = {"query_id": query["query_id"], "at": query["at"], "claim": claim, "check": check, "issues": issues,
               "diagnostics": {"worlds": len(worlds),
                               "verdicts": dict(sorted(Counter(w["verdict"] for w in seen).items())),
                               "rejected": self.rejected(seen)},
               "stats": stats}
        if detail:
            out["diagnostics"]["per_world"] = [{k: w[k] for k in ("option", "version", "item", "verdict", "support",
                                                                   "exclude", "other", "uncovered")} for w in seen]
        return out

    def unusable_request(self, case, query, options, variables, empty, stats):
        """G9: the request may not be used. Nothing derived from it is evaluated or exported."""
        request = query["request"]
        uncovered = sorted({d for o in options for d in self.uncovered(case, query, o)}) if not empty else []
        entries = {("quyen", (request,))}
        if empty:
            entries.add(("gan", tuple(variables)))
        if uncovered:
            entries.add(("gan", tuple(uncovered)))
        return {"query_id": query["query_id"], "at": query["at"],
                "claim": {"yeu_cau": request, "menh_de_theo_ban": [], "gia_dinh_ban_mo": False},
                "check": self.render_check(entries, []),
                "issues": {"thieu_can_cu": [], "xung_dot": [],
                           "gan": {"trang_thai": "rong" if empty else ("thieu_phu" if uncovered else "du"),
                                   "thieu": uncovered},
                           "quyen": [request], "phien_ban": None},
                "diagnostics": {"worlds": 0, "verdicts": {}, "rejected": {request: ["mat_quyen"]}},
                "stats": stats}

    def claim(self, query, common, dests, case):
        items = [{"phien_ban": v, "dich": dests[v], "menh_de": strongest(common[v])}
                 for v in sorted(common) if strongest(common[v]) is not None]
        return {"yeu_cau": query["request"], "menh_de_theo_ban": items,
                "gia_dinh_ban_mo": bool(items) and self.assumes_open_version(case, query)}

    def available(self, case, query, variables, seen):
        known = self.known_docs(case, query["at"])
        names = [v for v in variables if v in known]
        if len({w["version"] for w in seen}) > 1:
            names.append(version_var(query["request"]))
        return names

    def check(self, case, query, seen, overall, variables, empty, stats):
        request, entries, alternatives = query["request"], set(), []
        if empty:
            entries.add(("gan", tuple(variables)))
        uncovered = sorted({d for w in seen for d in w["uncovered"]})
        if uncovered:
            entries.add(("gan", tuple(uncovered)))
        if len({w["outcome"] for w in seen}) > 1:
            names = self.available(case, query, variables, seen)
            alternatives = [names] if stats["stopped_early"] else self.deciding_sets(seen, names, request, stats)
        atom = strongest(overall)
        if seen and atom is not None:
            kind = CHECK_FOR_ATOM[atom]
            if kind == "xung_dot":
                entries.add(("xung_dot", tuple(sorted({d for w in seen for d in w["support"] + w["exclude"]}))))
            elif kind is not None:
                entries.add((kind, (request,)))
        return self.render_check(entries, alternatives)

    @staticmethod
    def render_check(entries, alternatives):
        out = [{"loai": kind, "muc": list(muc)} for kind, muc in sorted(entries)]
        if alternatives:
            out.append({"loai": "phan_biet", "lua_chon": sorted(sorted(a) for a in alternatives)})
        return sorted(out, key=lambda e: e["loai"])

    def issues(self, case, query, seen, empty):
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
    """Cost variant: stop once no version has a common atom left. It cannot then name the minimum deciding link."""

    name = "dung_som"
    early_stop = True

"""EXP-014 mechanism: form the assignment set from evidenced constraints, keep "not in the ledger" as a value, and tell
a search limit apart from a real contradiction. The claim is then derived by the EXP-013 mechanism, unchanged.

Per query, at its time `at`:

  variables    every request and confirmation with a version known at `at` (all start unassigned)
  domain       the ledger items known at `at`, plus `?` = "an item not in the ledger" (open world)
  constraints  each with an id and an observed basis, used only if that basis is usable at `at` (known, current
               version not retracted, access grant not revoked):
                 khoa:D            D's current version names item i  -> D = i  (or D = ? if i is not in the ledger)
                 so_tien:D, ben:D  D's observed amount / counterparty -> D is an item with that value (or unrecorded),
                                   or ?
                 bao_phu:C:D       coverage statement C lists *all* items of its counterparty in its date range, and D's
                                   observed counterparty and date fall in that scope -> D is one of the listed items
                                   (removes ?; apart from a key naming a ledger item, and pair links to such a
                                   document, nothing else removes ?)
                 cung_khoan:L      link L says A and B share an item -> A = B, or both are ? (two unknown documents may
                                   share an unknown item)
                 khac_khoan:L      link L says A and B are different items -> not (A = B and A is a ledger item)

The search enumerates every assignment that satisfies all usable constraints, depth first in variable order, values in
sorted order with `?` first. It counts one node per value tried. Three outcomes, never conflated:

  xet_het      the search finished; the set is every assignment compatible with the usable constraints
  mau_thuan    the search finished and no assignment fits: a real contradiction in the evidence; a minimal conflicting
               subset of constraint ids is reported (deletion filter in id order)
  gioi_han     the node budget ran out first: a limit of this method, not a property of the evidence; nothing is claimed

Only `xet_het` sets are handed to EXP-013 (`experiments.exp013.engine.Certain`), as a derived EXP-013 case in which `?`
for document D becomes the item token `ngoai:D`: a separate item with no source authority, so a request in it can never
be confirmed or excluded, and a confirmation in it never speaks about another item. The derived case passes the
EXP-013 contract.
"""

from experiments.exp013.contract import check_case as check_case_013, contains
from experiments.exp013.engine import Certain
from experiments.exp014.contract import UNKNOWN_PREFIX

UNKNOWN = "?"
BUDGET = 200_000          # node budget of the full search (and of each check while minimising a conflict)
SMALL_BUDGET = 200        # node budget of the limited variant `sinh_mo_gioi_han`


def empty_claim(request):
    return {"yeu_cau": request, "menh_de_theo_ban": [], "gia_dinh_ban_mo": False}


def new_stats():
    return {"nodes": 0, "mus_checks": 0, "options": 0, "worlds_evaluated": 0, "doc_checks": 0, "subset_checks": 0,
            "stopped_early": False, "conflict_minimal": None}


class Generate:
    """Generate every assignment compatible with the evidenced constraints; keep `?` unless coverage removes it."""

    name = "sinh_mo"
    open_world = True
    budget = BUDGET

    # ---- what is known and usable at the query time ------------------------------------------------------
    def current(self, doc, at):
        known = [v for v in doc["versions"] if v["known_at"] <= at]
        return known[-1] if known else None

    def revoked(self, case, at):
        out = set()
        for row in case["access"]:
            if row["known_at"] <= at:
                (out.add if row["op"] == "revoke" else out.discard)(row["grant"])
        return out

    def evidence_revoked(self, case, at):
        """Grants whose observations may not be used as linking evidence. The same as revoked access."""
        return self.revoked(case, at)

    def known_items(self, case, at):
        return sorted(i for i, row in case["items"].items() if row["known_at"] <= at)

    def variables(self, case, at):
        return sorted(d for d, doc in case["documents"].items()
                      if doc["kind"] in ("request", "confirmation") and self.current(doc, at) is not None)

    def observed(self, case, doc_id, at, revoked):
        doc = case["documents"][doc_id]
        version = self.current(doc, at)
        if version is None or version.get("retracted") or doc["access"] in revoked:
            return None
        return version["obs"]

    def coverage(self, case, at, revoked):
        out = []
        for d, doc in sorted(case["documents"].items()):
            if doc["kind"] != "bao_phu" or doc["access"] in revoked:
                continue
            version = self.current(doc, at)
            if version is not None and not version["retracted"]:
                out.append((d, version))
        return out

    def in_scope(self, statement, obs):
        return obs["ben"] == statement["ben"] and obs["ngay"] is not None and contains(statement["ngay"], obs["ngay"])

    def links(self, case, at, revoked, variables):
        return [link for link in case["links"] if link["known_at"] <= at and link["access"] not in revoked
                and set(link["docs"]) <= set(variables)]

    def constraints(self, case, query, variables, items):
        at = query["at"]
        revoked = self.evidence_revoked(case, at)
        out = []
        statements = self.coverage(case, at, revoked)
        for d in variables:
            obs = self.observed(case, d, at, revoked)
            if obs is None:
                continue
            if obs["ref"] is not None:
                out.append({"id": f"khoa:{d}", "doc": d,
                            "allowed": frozenset({obs["ref"]} if obs["ref"] in items else {UNKNOWN})})
            for field in ("so_tien", "ben"):
                if obs[field] is not None:
                    fits = {i for i in items if case["items"][i][field] in (None, obs[field])}
                    out.append({"id": f"{field}:{d}", "doc": d, "allowed": frozenset(fits | {UNKNOWN})})
            for c, statement in statements:
                if self.in_scope(statement, obs):
                    out.append({"id": f"bao_phu:{c}:{d}", "doc": d, "allowed": frozenset(statement["items"])})
        for link in self.links(case, at, revoked, variables):
            a, b = link["docs"]
            out.append({"id": f"{link['loai']}:{link['link_id']}", "pair": link["loai"], "a": a, "b": b})
        return sorted(out, key=lambda c: c["id"])

    def domain(self, items):
        return ([UNKNOWN] if self.open_world else []) + list(items)

    # ---- search -----------------------------------------------------------------------------------------
    @staticmethod
    def pair_ok(kind, x, y):
        if kind == "cung_khoan":
            return x == y
        return not (x == y and x != UNKNOWN)

    def search(self, variables, domain, constraints, budget, first_only=False):
        """(options, nodes, finished). Options are dicts variable -> value, in enumeration order."""
        allowed = {v: list(domain) for v in variables}
        for c in constraints:
            if "doc" in c:
                allowed[c["doc"]] = [x for x in allowed[c["doc"]] if x in c["allowed"]]
        position = {v: i for i, v in enumerate(variables)}
        checks = {v: [] for v in variables}
        for c in constraints:
            if "pair" in c:
                checks[max(c["a"], c["b"], key=position.get)].append(c)
        options, state = [], {"nodes": 0, "finished": True}

        def walk(i, current):
            if i == len(variables):
                options.append(dict(current))
                return not first_only
            var = variables[i]
            for value in allowed[var]:
                state["nodes"] += 1
                if state["nodes"] > budget:
                    state["finished"] = False
                    return False
                current[var] = value
                if all(self.pair_ok(c["pair"], current[c["a"]], current[c["b"]]) for c in checks[var]):
                    if not walk(i + 1, current):
                        return False
                del current[var]
            return True

        walk(0, {})
        return options, state["nodes"], state["finished"]

    def minimal_conflict(self, variables, domain, constraints, stats):
        """Deletion filter in id order: drop a constraint if the rest still admits no assignment."""
        kept, minimal = list(constraints), True
        for c in list(constraints):
            trial = [k for k in kept if k is not c]
            found, nodes, finished = self.search(variables, domain, trial, self.budget, first_only=True)
            stats["mus_checks"] += 1
            stats["nodes"] += nodes
            if not finished:
                minimal = False
            elif not found:
                kept = trial
        return sorted(k["id"] for k in kept), minimal

    def assignment_set(self, case, query, stats):
        at = query["at"]
        items, variables = self.known_items(case, at), self.variables(case, at)
        constraints = self.constraints(case, query, variables, items)
        domain = self.domain(items)
        options, nodes, finished = self.search(variables, domain, constraints, self.budget)
        stats["nodes"] += nodes
        return self.classify(variables, domain, constraints, options, finished, stats)

    def classify(self, variables, domain, constraints, options, finished, stats):
        tap = {"trang_thai": "xet_het", "bien": variables, "cach_gan": [], "mau_thuan": []}
        if not finished:
            tap["trang_thai"] = "gioi_han"
        elif not options:
            tap["trang_thai"] = "mau_thuan"
            tap["mau_thuan"], minimal = self.minimal_conflict(variables, domain, constraints, stats)
            stats["conflict_minimal"] = minimal
        else:
            tap["cach_gan"] = canonical(options)
        stats["options"] = len(tap["cach_gan"])
        return tap, [c["id"] for c in constraints]

    # ---- the answer -------------------------------------------------------------------------------------
    def derived_case(self, case, query, variables, options):
        """The EXP-013 case for this query: same documents without observations, and the generated set."""
        docs = []
        for d, doc in sorted(case["documents"].items()):
            if doc["kind"] == "request":
                docs.append({"doc_id": d, "kind": "request", "item": None, "access": doc["access"],
                             "versions": [{"version": v["version"], "known_at": v["known_at"], "dest": v["dest"]}
                                          for v in doc["versions"]]})
            elif doc["kind"] == "confirmation":
                versions = []
                for v in doc["versions"]:
                    base = {"version": v["version"], "known_at": v["known_at"]}
                    versions.append(base | ({"retracted": True} if v["retracted"] else
                                            {"dests": v["dests"], "exhaustive": v["exhaustive"],
                                             "valid": list(v["valid"])}))
                docs.append({"doc_id": d, "kind": "confirmation", "item": None, "access": doc["access"],
                             "source": doc["source"], "versions": versions})
        token = {v: UNKNOWN_PREFIX + v for v in variables}
        raw = {"purpose": "derived from EXP-014 observations", "items": sorted(case["items"]) + sorted(token.values()),
               "sources": {s: [{"items": g["items"], "valid": list(g["valid"])} for g in grants]
                           for s, grants in case["sources"].items()},
               "documents": docs, "access": [dict(a) for a in case["access"]],
               "assignments": [{"known_at": query["at"], "variables": variables,
                                "options": [{v: token[v] if x == UNKNOWN else x for v, x in o.items()}
                                            for o in options]}],
               "queries": [dict(query)]}
        return check_case_013(raw, f"derived:{query['query_id']}")

    def answer(self, case, query, detail=False):
        stats = new_stats()
        tap, used = self.assignment_set(case, query, stats)
        if tap["trang_thai"] == "xet_het":
            derived = self.derived_case(case, query, tap["bien"], tap["cach_gan"])
            inner = Certain().answer(derived, derived["queries"][0], detail=detail)
            claim, check, issues, diagnostics = inner["claim"], inner["check"], inner["issues"], inner["diagnostics"]
            stats.update({k: inner["stats"][k] for k in ("worlds_evaluated", "doc_checks", "subset_checks",
                                                         "stopped_early")})
        else:
            claim, issues = empty_claim(query["request"]), None
            muc = tap["mau_thuan"] if tap["trang_thai"] == "mau_thuan" else tap["bien"]
            check = [{"loai": tap["trang_thai"], "muc": muc}]
            diagnostics = {"worlds": 0, "verdicts": {}, "rejected": {}}
        diagnostics = diagnostics | {"rang_buoc": used}
        return {"query_id": query["query_id"], "at": query["at"], "tap_gan": tap, "claim": claim, "check": check,
                "issues": issues, "diagnostics": diagnostics, "stats": stats}


def canonical(options):
    """Options as sorted dicts, the list sorted and without duplicates: the form labels use."""
    rows = {tuple(sorted(o.items())) for o in options}
    return [dict(r) for r in sorted(rows)]


class Closed(Generate):
    """Ablation: the same search without `?`: every document must be a ledger item (closed world)."""

    name = "sinh_dong"
    open_world = False


class Limited(Generate):
    """Cost variant: the open search with a small node budget. When it runs out it says so and claims nothing."""

    name = "sinh_mo_gioi_han"
    budget = SMALL_BUDGET

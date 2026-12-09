"""EXP-014 mechanism: form the assignment set from evidenced constraints, as concrete realisations, keep items outside
the ledger with their identity, and tell a search limit apart from a real contradiction. The claim is then derived by
the EXP-013 mechanism (`Certain`, unchanged), with each request version paired only with its own assignments.

Revision after D18 FIX FIRST at e0bd36b. Every returned assignment is a *concrete realisation*: a map from documents
to items in which

  items      are ledger items known at `at`; `ngoai:ma:<key>` = the one item outside the ledger whose key was read on a
             document (two documents with the same such key share it, different keys are different items); or
             `ngoai:an:<n>` = the n-th distinct unnamed item outside the ledger in this assignment (numbered by first
             appearance in variable order, so each realisation has exactly one canonical form)
  identity   `cung_khoan` is equality and `khac_khoan` is inequality of items, for every kind of item
  attributes an item has one amount, one counterparty and one date: every usable observation on a document assigned
             to it must agree with the others and with the ledger's recorded value (a null recorded value is free)
  coverage   a usable coverage statement C says its listed items are all items of counterparty C.ben dated in C.ngay:
             every item of the realisation whose (merged) counterparty and date fall in that scope must be listed

So every assignment returned satisfies all usable evidence at once; no assignment rests on a local `?` that two
constraints read differently.

Per query, at its time `at`, and per request version in scope (the current one when `anchored`, otherwise every known
version): the request's observation is that version's own observation; every other document uses its current version.

  variables    every request and confirmation with a version known at `at`
  constraints  each with an id and an observed basis, used only if that basis is usable at `at` (known, current
               version not retracted, access grant not revoked):
                 khoa:D            D's item is the item with the key read on D
                 so_tien:D, ben:D, ngay:D
                                   D's item has that amount / counterparty / date
                 bao_phu:C         coverage statement C (see above)
                 cung_khoan:L, khac_khoan:L
                                   L's two documents have the same / different items
               ids of the queried request's observations carry its version: `khoa:R@2`

The search enumerates every realisation depth first in variable order (values: unnamed outside items, named outside
items, ledger items), one node per value tried. Per version, three outcomes, never conflated:

  xet_het      the search finished; the set is every realisation compatible with the usable constraints
  mau_thuan    the search finished and none fits: a real contradiction; a minimal conflicting subset of constraint
               ids is reported (deletion filter in id order)
  gioi_han     the node budget ran out first: a limit of this method, not a property of the evidence

The query's status is `mau_thuan` if any version in scope is, else `gioi_han` if any is, else `xet_het`. Only then is
anything handed to EXP-013: a derived EXP-013 case in which every item token is an item (outside items have no source
authority) and `PerVersion` pairs each request version only with the assignments formed from that version.
"""

from itertools import combinations

from experiments.exp013.contract import check_case as check_case_013, contains
from experiments.exp013.engine import MISSING, Certain, version_var
from experiments.exp014.contract import ANON_PREFIX, NAMED_PREFIX, UNKNOWN_PREFIX

BUDGET = 200_000          # node budget of the full search (and of each check while minimising a conflict)
SMALL_BUDGET = 200        # node budget of the limited variant `sinh_mo_gioi_han`
FIELDS = ("so_tien", "ben", "ngay")
LEDGER_FIELDS = ("so_tien", "ben")
UNNAMED = "ngoai:an"      # what an unnamed outside item looks like when asked about: unnamed, without its number


def named(key):
    return NAMED_PREFIX + key


def anon(n):
    return f"{ANON_PREFIX}{n}"


def is_anon(value):
    return value.startswith(ANON_PREFIX)


def is_outside(value):
    return value.startswith(UNKNOWN_PREFIX)


def empty_claim(request):
    return {"yeu_cau": request, "menh_de_theo_ban": [], "gia_dinh_ban_mo": False}


def new_stats():
    return {"nodes": 0, "mus_checks": 0, "options": 0, "worlds_evaluated": 0, "doc_checks": 0, "subset_checks": 0,
            "stopped_early": False, "conflict_minimal": None}


def overall_status(entries):
    statuses = {e["trang_thai"] for e in entries}
    return next(s for s in ("mau_thuan", "gioi_han", "xet_het") if s in statuses or s == "xet_het")


class PerVersion(Certain):
    """EXP-013's `Certain` (file unchanged); the only difference: request version v is paired only with the
    assignments formed from version v's own observation, instead of every assignment with every version."""

    def __init__(self, per_version):
        self.per_version = per_version

    def worlds(self, case, query):
        return [(o, v) for v in self.request_versions(case, query) for o in self.per_version[v["version"]]]

    @staticmethod
    def observed_answer(world, group, request):
        """What asking about `group` would show in this world: the request version (if asked), each document's
        identifiable item (a ledger item or a named outside key; '?' when the method left it unassigned), and which of
        the asked documents share an unnamed outside item. The number n of `ngoai:an:n` is a name internal to one
        world and carries no information, so it never enters the answer; the answer does not depend on the order of
        the group or on document names beyond the group's membership."""
        shown, shared = [], {}
        for var in group:
            if var == version_var(request):
                shown.append((var, world["version"]))
                continue
            x = world["option"].get(var, MISSING)
            if x != MISSING and is_anon(x):
                shared.setdefault(x, set()).add(var)
                x = UNNAMED
            shown.append((var, x))
        return tuple(sorted(shown, key=lambda p: p[0])), frozenset(frozenset(g) for g in shared.values())

    def deciding_sets(self, seen, variables, request, stats):
        """All minimum-size groups whose observable answers (above) determine the outcome over the worlds seen."""
        for size in range(1, len(variables) + 1):
            found = []
            for group in combinations(variables, size):
                stats["subset_checks"] += 1
                table, ok = {}, True
                for w in seen:
                    if table.setdefault(self.observed_answer(w, group, request), w["outcome"]) != w["outcome"]:
                        ok = False
                        break
                if ok:
                    found.append(sorted(group))
            if found:
                return found
        return [list(variables)]


class Generate:
    """Generate every concrete realisation compatible with the evidenced constraints."""

    name = "sinh_mo"
    open_world = True
    budget = BUDGET
    words_engine = PerVersion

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

    def ledger(self, case, at):
        return {i: case["items"][i] for i in self.known_items(case, at)}

    def variables(self, case, at):
        return sorted(d for d, doc in case["documents"].items()
                      if doc["kind"] in ("request", "confirmation") and self.current(doc, at) is not None)

    def scope_versions(self, case, query):
        request = case["documents"][query["request"]]
        known = [v for v in request["versions"] if v["known_at"] <= query["at"]]
        return [known[-1]] if query["anchored"] else known

    def request_version(self, case, query, version):
        """The request version whose observation is used for claims about `version` (itself)."""
        return version

    def observed(self, case, doc_id, at, revoked, version=None):
        doc = case["documents"][doc_id]
        if doc["access"] in revoked:
            return None
        version = version if version is not None else self.current(doc, at)
        if version is None or version.get("retracted"):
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

    def in_scope(self, statement, ben, ngay):
        return ben == statement["ben"] and ngay is not None and contains(statement["ngay"], ngay)

    def links(self, case, at, revoked, variables):
        return [link for link in case["links"] if link["known_at"] <= at and link["access"] not in revoked
                and set(link["docs"]) <= set(variables)]

    def constraints(self, case, query, variables, ledger, version):
        at = query["at"]
        revoked = self.evidence_revoked(case, at)
        out = []
        for d in variables:
            mine = d == query["request"]
            obs = self.observed(case, d, at, revoked, self.request_version(case, query, version) if mine else None)
            if obs is None:
                continue
            tag = f"{d}@{version['version']}" if mine else d
            if obs["ref"] is not None:
                out.append({"id": f"khoa:{tag}", "kind": "khoa", "doc": d,
                            "value": obs["ref"] if obs["ref"] in ledger else named(obs["ref"])})
            for field in FIELDS:
                if obs[field] is not None:
                    out.append({"id": f"{field}:{tag}", "kind": field, "doc": d, "value": obs[field]})
        for c, statement in self.coverage(case, at, revoked):
            out.append({"id": f"bao_phu:{c}", "kind": "bao_phu", "ben": statement["ben"], "ngay": statement["ngay"],
                        "items": frozenset(statement["items"])})
        for link in self.links(case, at, revoked, variables):
            a, b = link["docs"]
            out.append({"id": f"{link['loai']}:{link['link_id']}", "kind": link["loai"], "a": a, "b": b})
        return sorted(out, key=lambda c: c["id"])

    # ---- one realisation ---------------------------------------------------------------------------------
    @staticmethod
    def pair_ok(kind, x, y):
        return x == y if kind == "cung_khoan" else x != y

    def item_ok(self, item, docs, facts, ledger, statements):
        """All observations on the documents of `item` agree with each other and the ledger; coverage holds."""
        merged = {f: ledger[item][f] for f in LEDGER_FIELDS if item in ledger and ledger[item][f] is not None}
        for d in docs:
            for field, value in facts[d].items():
                if merged.setdefault(field, value) != value:
                    return False
        return all(item in s["items"] or not self.in_scope(s, merged.get("ben"), merged.get("ngay"))
                   for s in statements)

    # ---- search -----------------------------------------------------------------------------------------
    def search(self, variables, ledger, constraints, budget, first_only=False):
        """(options, nodes, finished). Options are dicts variable -> item token, in enumeration order."""
        keyed, facts, statements = {}, {v: {} for v in variables}, []
        position = {v: i for i, v in enumerate(variables)}
        pairs = {v: [] for v in variables}
        for c in constraints:
            if c["kind"] == "khoa":
                keyed[c["doc"]] = c["value"]
            elif c["kind"] in FIELDS:
                facts[c["doc"]][c["kind"]] = c["value"]
            elif c["kind"] == "bao_phu":
                statements.append(c)
            else:
                pairs[max(c["a"], c["b"], key=position.get)].append(c)
        names = sorted({x for x in keyed.values() if is_outside(x)}) if self.open_world else []
        static = {}
        for v in variables:
            values = [v_ for v_ in names + sorted(ledger) if keyed.get(v, v_) == v_]
            static[v] = values
        options, members, current = [], {}, {}
        state = {"nodes": 0, "finished": True}

        def walk(i, anons):
            if i == len(variables):
                options.append(dict(current))
                return not first_only
            var = variables[i]
            values = static[var]
            if self.open_world and var not in keyed:
                values = [anon(n) for n in range(1, anons + 2)] + values
            for value in values:
                state["nodes"] += 1
                if state["nodes"] > budget:
                    state["finished"] = False
                    return False
                current[var] = value
                members.setdefault(value, []).append(var)
                if (self.item_ok(value, members[value], facts, ledger, statements)
                        and all(self.pair_ok(c["kind"], current[c["a"]], current[c["b"]]) for c in pairs[var])):
                    grown = anons + 1 if value == anon(anons + 1) else anons
                    if not walk(i + 1, grown):
                        return False
                members[value].pop()
                del current[var]
            return True

        walk(0, 0)
        return options, state["nodes"], state["finished"]

    def minimal_conflict(self, variables, ledger, constraints, stats):
        """Deletion filter in id order: drop a constraint if the rest still admits no realisation."""
        kept, minimal = list(constraints), True
        for c in list(constraints):
            trial = [k for k in kept if k is not c]
            found, nodes, finished = self.search(variables, ledger, trial, self.budget, first_only=True)
            stats["mus_checks"] += 1
            stats["nodes"] += nodes
            if not finished:
                minimal = False
            elif not found:
                kept = trial
        return sorted(k["id"] for k in kept), minimal

    def classify(self, variables, ledger, constraints, options, finished, stats):
        entry = {"trang_thai": "xet_het", "cach_gan": [], "mau_thuan": []}
        if not finished:
            entry["trang_thai"] = "gioi_han"
        elif not options:
            entry["trang_thai"] = "mau_thuan"
            entry["mau_thuan"], minimal = self.minimal_conflict(variables, ledger, constraints, stats)
            stats["conflict_minimal"] = minimal and stats["conflict_minimal"] is not False
        else:
            entry["cach_gan"] = canonical(options)
        stats["options"] += len(entry["cach_gan"])
        return entry

    def assignment_set(self, case, query, stats):
        at = query["at"]
        ledger, variables = self.ledger(case, at), self.variables(case, at)
        entries, used = [], set()
        for version in self.scope_versions(case, query):
            constraints = self.constraints(case, query, variables, ledger, version)
            options, nodes, finished = self.search(variables, ledger, constraints, self.budget)
            stats["nodes"] += nodes
            entry = self.classify(variables, ledger, constraints, options, finished, stats)
            entries.append({"phien_ban": version["version"]} | entry)
            used |= {c["id"] for c in constraints}
        return {"trang_thai": overall_status(entries), "bien": variables, "theo_ban": entries}, sorted(used)

    # ---- the answer -------------------------------------------------------------------------------------
    def derived_case(self, case, query, variables, per_version):
        """The EXP-013 case for this query: same documents without observations; every token an item."""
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
        union = canonical([o for options in per_version.values() for o in options])
        tokens = sorted({x for o in union for x in o.values() if x not in case["items"]})
        raw = {"purpose": "derived from EXP-014 observations", "items": sorted(case["items"]) + tokens,
               "sources": {s: [{"items": g["items"], "valid": list(g["valid"])} for g in grants]
                           for s, grants in case["sources"].items()},
               "documents": docs, "access": [dict(a) for a in case["access"]],
               "assignments": [{"known_at": query["at"], "variables": variables, "options": union}],
               "queries": [dict(query)]}
        return check_case_013(raw, f"derived:{query['query_id']}")

    def words(self, case, query, tap, detail=False):
        """EXP-013 claim/check/issues for a searched-to-the-end set: version v only with its own assignments."""
        per_version = {e["phien_ban"]: e["cach_gan"] for e in tap["theo_ban"]}
        derived = self.derived_case(case, query, tap["bien"], per_version)
        return self.words_engine(per_version).answer(derived, derived["queries"][0], detail=detail)

    def answer(self, case, query, detail=False):
        stats = new_stats()
        tap, used = self.assignment_set(case, query, stats)
        if tap["trang_thai"] == "xet_het":
            inner = self.words(case, query, tap, detail)
            claim, check, issues, diagnostics = inner["claim"], inner["check"], inner["issues"], inner["diagnostics"]
            stats.update({k: inner["stats"][k] for k in ("worlds_evaluated", "doc_checks", "subset_checks",
                                                         "stopped_early")})
        else:
            claim, issues = empty_claim(query["request"]), None
            if tap["trang_thai"] == "mau_thuan":
                muc = sorted({i for e in tap["theo_ban"] for i in e["mau_thuan"]})
            else:
                muc = tap["bien"]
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
    """Ablation: the same search with no item outside the ledger (closed world)."""

    name = "sinh_dong"
    open_world = False


class Limited(Generate):
    """Cost variant: the open search with a small node budget. When it runs out it says so and claims nothing."""

    name = "sinh_mo_gioi_han"
    budget = SMALL_BUDGET

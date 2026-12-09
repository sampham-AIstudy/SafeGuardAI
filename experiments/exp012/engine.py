"""EXP-012 incremental linker: index by code, derive co-mention links, keep proof paths, retract and rederive.

Derivation rule (the same rule the full-recompute baseline implements independently):

  Two current, usable mentions a, b support the link {artifact(a), artifact(b)} on key (scope, namespace, value)
  when the artifacts differ, the keys are equal, the valid intervals intersect and the roots differ.

A mention is usable when its current version is not a tombstone, its access grant is not revoked and, for a copy,
its source mention is usable and still states the same key. The root of an original mention is its `origin`; a copy
inherits the root of its source, so a copy never counts as independent support. A copy chain that loops has no
root. A proof stores both paths down to their roots and the intersected valid interval.

Maintenance is delete-and-rederive restricted to what an event can change: the mention whose version changed, or the
mentions under a grant that changed, plus every copy below them. Their proofs are retracted through a proof index
(this is how links on the old key are found after a correction), then each still-usable mention looks up its current
key in the index. Proofs between untouched mentions are kept, so a link with another proof survives.
"""

from collections import defaultdict

from experiments.exp012.contract import intersect, union


def key_of(record):
    return record["scope"], record["namespace"], record["value"]


def tag(record):
    return f"{record['mention_id']}@{record['version']}"


def edge_view(edge, proofs):
    scope, namespace, value, a, b = edge
    items = sorted(proofs.values(), key=lambda p: (p["a"], p["b"]))
    return {"artifacts": [a, b], "scope": scope, "namespace": namespace, "value": value,
            "valid": union([p["valid"] for p in items]), "proofs": items}


def cause_of(event, had_previous):
    if event["op"] == "mention":
        return "sua" if had_previous else "moi"
    return {"delete": "rut", "revoke": "mat_quyen", "grant": "cap_lai_quyen"}[event["op"]]


class Incremental:
    name = "incremental"

    def __init__(self):
        self.seen = set()
        self.versions = {}                 # mention_id -> {version: record or None (tombstone)}
        self.current = {}                  # mention_id -> live current record
        self.revoked = set()
        self.index = defaultdict(set)      # key -> mention ids whose current record has that key
        self.by_access = defaultdict(set)  # grant -> mention ids
        self.children = defaultdict(set)   # source mention id -> copies whose current record points to it
        self.proofs = {}                   # edge -> {(mention_a, mention_b): proof}
        self.touching = defaultdict(set)   # mention id -> {(edge, proof id)}
        self.history = []                  # per applied event: known_at and the edges it changed
        self.direct = set()                # mentions the current event touches itself (for counters only)

    # ---- version and grant bookkeeping -------------------------------------------------------------------
    def _unlink(self, record):
        mid = record["mention_id"]
        self.index[key_of(record)].discard(mid)
        self.by_access[record["access"]].discard(mid)
        if record["derived_from"] is not None:
            self.children[record["derived_from"]].discard(mid)

    def _link(self, record):
        mid = record["mention_id"]
        self.index[key_of(record)].add(mid)
        self.by_access[record["access"]].add(mid)
        if record["derived_from"] is not None:
            self.children[record["derived_from"]].add(mid)

    def _seeds(self, event, stats):
        """Mentions whose own state the event changes; None when nothing changes."""
        if event["op"] in ("revoke", "grant"):
            grant = event["grant"]
            if (event["op"] == "revoke") == (grant in self.revoked):
                stats["noop"] = True
                return None
            (self.revoked.add if event["op"] == "revoke" else self.revoked.discard)(grant)
            return set(self.by_access[grant])
        if event["op"] == "mention":
            record = event["mention"]
            mid, version = record["mention_id"], record["version"]
        else:
            record, mid, version = None, event["mention_id"], event["version"]
        known = self.versions.setdefault(mid, {})
        if version in known:
            stats["duplicate"] = "version"
            return None
        known[version] = record
        if version != max(known):
            stats["stale_version"] = True
            return None
        previous = self.current.pop(mid, None)
        stats["had_previous"] = previous is not None
        if previous is not None:
            self._unlink(previous)
            stats["old_key"] = list(key_of(previous))
        if record is not None:
            self.current[mid] = record
            self._link(record)
            stats["new_key"] = list(key_of(record))
        return {mid}

    def _below(self, seeds):
        dirty, stack = set(seeds), list(seeds)
        while stack:
            for child in self.children.get(stack.pop(), ()):
                if child not in dirty:
                    dirty.add(child)
                    stack.append(child)
        return dirty

    # ---- roots, retraction, derivation -------------------------------------------------------------------
    def _root(self, mid, memo, stack=()):
        if mid in memo:
            return memo[mid]
        record, result = self.current.get(mid), None
        if record is not None and record["access"] not in self.revoked and mid not in stack:
            source = record["derived_from"]
            if source is None:
                result = (record["origin"], [tag(record)])
            else:
                above = self._root(source, memo, stack + (mid,))
                if above is not None and key_of(self.current[source]) == key_of(record):
                    result = (above[0], [tag(record)] + above[1])
        memo[mid] = result
        return result

    def _save(self, before, edge):
        if edge not in before:
            before[edge] = edge_view(edge, self.proofs[edge]) if edge in self.proofs else None

    def _retract(self, dirty, before, stats):
        for mid in dirty:
            for edge, pid in self.touching.pop(mid, set()):
                if pid not in self.proofs.get(edge, {}):
                    continue
                self._save(before, edge)
                del self.proofs[edge][pid]
                stats["proofs_retracted"] += 1
                # Direct when an endpoint was itself touched by the event; otherwise it lost support only
                # because a mention above it in a copy chain changed.
                direct = pid[0] in self.direct or pid[1] in self.direct
                stats["proofs_retracted_direct" if direct else "proofs_retracted_via_copy"] += 1
                other = pid[1] if pid[0] == mid else pid[0]
                self.touching[other].discard((edge, pid))
                if not self.proofs[edge]:
                    del self.proofs[edge]

    def _derive(self, dirty, before, stats):
        memo = {}
        for mid in sorted(dirty):
            mine = self._root(mid, memo)
            if mine is None:
                continue
            stats["rechecked"] += 1
            record = self.current[mid]
            for other in sorted(self.index[key_of(record)]):
                if other == mid:
                    continue
                # One visit per index entry met, directed: a pair whose two ends both changed is met twice,
                # and a partner that is not usable is still met.
                stats["candidate_visits"] += 1
                if other in dirty and other < mid:
                    continue                      # this undirected pair was checked from `other` already
                theirs = self._root(other, memo)
                if theirs is None:
                    continue
                # One check per undirected pair of usable mentions with the same key: the baseline's unit.
                stats["pair_checks"] += 1
                partner = self.current[other]
                valid = intersect(record["valid"], partner["valid"])
                if partner["artifact"] == record["artifact"] or valid is None or theirs[0] == mine[0]:
                    continue
                (ra, pa), (rb, pb) = sorted([(record, mine), (partner, theirs)], key=lambda x: x[0]["artifact"])
                edge = (*key_of(record), ra["artifact"], rb["artifact"])
                pid = (ra["mention_id"], rb["mention_id"])
                self._save(before, edge)
                self.proofs.setdefault(edge, {})[pid] = {"a": pa[1], "b": pb[1], "roots": [pa[0], pb[0]],
                                                         "valid": valid}
                self.touching[pid[0]].add((edge, pid))
                self.touching[pid[1]].add((edge, pid))
                stats["proofs_added"] += 1

    # ---- shared interface --------------------------------------------------------------------------------
    def apply(self, event):
        stats = {"event_id": event["event_id"], "op": event["op"], "known_at": event["known_at"],
                 "duplicate": None, "stale_version": False, "noop": False,
                 "direct": 0, "via_copies": 0, "dirty": 0, "rechecked": 0,
                 "candidate_visits": 0, "pair_checks": 0, "proofs_retracted": 0,
                 "proofs_retracted_direct": 0, "proofs_retracted_via_copy": 0, "proofs_added": 0,
                 "edges_added": [], "edges_removed": [], "support_changed": [], "cause": None}
        if event["event_id"] in self.seen:
            stats["duplicate"] = "event"
            return stats
        self.seen.add(event["event_id"])
        seeds = self._seeds(event, stats)
        changes = {}
        if seeds is not None:
            dirty = self._below(seeds)
            # Sets, not counts: every mention the event touches is direct, including a copy that carries the
            # revoked grant itself; only mentions reached solely by walking down copy chains are via_copies.
            self.direct = set(seeds)
            stats["direct"] = len(self.direct)
            stats["via_copies"] = len(dirty - self.direct)
            stats["dirty"] = len(dirty)
            before = {}
            self._retract(dirty, before, stats)
            self._derive(dirty, before, stats)
            for edge, old in before.items():
                new = edge_view(edge, self.proofs[edge]) if edge in self.proofs else None
                if new == old:
                    continue
                changes[edge] = new
                label = list(edge)
                if old is None:
                    stats["edges_added"].append(label)
                elif new is None:
                    stats["edges_removed"].append(label)
                else:
                    stats["support_changed"].append(label)
            stats["cause"] = cause_of(event, stats.pop("had_previous", False))
        stats.pop("had_previous", None)
        self.history.append({"known_at": event["known_at"], "event_id": event["event_id"], "changes": changes})
        return stats

    def state(self):
        return [edge_view(edge, self.proofs[edge]) for edge in sorted(self.proofs)]

    def as_of(self, known_at):
        """Links as known at `known_at`, rebuilt from the change log only (no later event can leak in)."""
        edges = {}
        for entry in self.history:
            if entry["known_at"] > known_at:
                break
            for edge, view in entry["changes"].items():
                if view is None:
                    edges.pop(edge, None)
                else:
                    edges[edge] = view
        return [edges[edge] for edge in sorted(edges)]

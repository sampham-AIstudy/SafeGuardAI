"""V3 candidate memory: one accumulating, revisable information network per conversation.

Unlike v2_graph, which rebuilds a capped graph from the visible sources on every call, a Memory keeps
components, links and claims across updates and maintains them when the platform projection changes.

Units. A node is one information component, identified by (message, part), not by message. A message
edit renames every component (the version is part of the source ID); a component only counts as edited
when its content fingerprint changes: the file sha256 (rows from v2_agent.project(session, assets=True))
or the text. Without an asset an image cannot be compared, so a renamed image is treated as edited.

Links are retrieval cues, never conclusions:
  structure  same message, or reply (message level in the platform), derived from the current rows
  cue        shared code/number or phrase between components, including inside one message
             (inherited from v2_graph features), maintained incrementally per cue
  asserted   relations proposed by System 1 or any linker through add_links, each with proofs that pin
             the exact versions of both endpoints and every supporting source (EXP-012 style)

Claims are dependencies of an assessment on exact source versions (depend). They are kept apart from
links: they never enter retrieval, so a conclusion cannot reinforce the network it was drawn from.

Maintenance (delete and rederive restricted to what changed, as in EXP-012):
  hidden     a component left the authorized projection (withdrawn or permission removed). Its text,
             the reasons of proofs and the notes of claims through it are dropped; the links and claims
             become unavailable but keep their pins, so they are valid again on restoration.
  restored   it came back with the same content: links and claims through it are valid again.
  edited     content changed: proofs pinned to the old content become stale and need re-assertion;
             claims become stale. Cue links are rederived from the new content.
  renamed    a new version ID with unchanged content: proofs and claims follow the new ID.
A link stays usable while any of its proofs is valid.

Not thread-safe: call under the Lab lock. All content in tests is fictional.
"""

from hashlib import sha256
from itertools import combinations
import re

from simulator.lab import v2_graph

_ID = re.compile(r"^(?P<message>[^.\s]+)\.v(?P<version>\d+)\.(?P<part>[^.\s]+)$")
_PHRASE_MESSAGES = 4                       # as v2_graph: a phrase in more messages is too common to link
_WEIGHT = {"asserted": .9, "same_message": .6, "reply": .8, "reference": .7, "phrase": .4}
_COUNTER = frozenset({"contradicts", "updates", "corrects", "refutes"})
_LINK_KEYS = {"a", "b", "reason", "support"}
_LINK_OPTIONAL = {"relation", "score", "by"}
_EVENTS_KEPT = 500


def parse(source_id):
    match = _ID.match(source_id) if isinstance(source_id, str) else None
    if not match:
        raise ValueError(f"source ID must be <message>.v<version>.<part>: {source_id!r}")
    return match["message"], int(match["version"]), match["part"]


def _fingerprint(row):
    if row.get("asset"):
        return "asset:" + row["asset"]
    if row["kind"] == "text":
        return "text:" + sha256(row["text"].encode()).hexdigest()
    return None                            # image without asset: content cannot be compared


def _cues(text):
    _, phrases, references = v2_graph._features(v2_graph._normalize(text))
    return {("reference", c) for c in references} | {("phrase", c) for c in phrases}


def _combine(weights):
    rest = 1.0
    for w in weights:
        rest *= 1 - w
    return 1 - rest


class Memory:
    def __init__(self):
        self.nodes = {}            # key -> node; key is "message/part"
        self.order = []            # current keys, chronological
        self.cue_index = {}        # cue -> set of active keys
        self.cue_links = {}        # (key_a, key_b) chronological -> set of cues
        self.cue_pairs = {}        # cue -> pairs it links
        self.structure = {}        # (key_a, key_b) -> same_message | reply, from the current rows
        self.position = {}
        self.adjacent = None       # cache of usable links per key, rebuilt after any change
        self.asserted = {}         # link id -> link
        self.asserted_by_pair = {}  # (relation, key_a, key_b) sorted -> link id
        self.touching = {}         # key -> set of (kind, id) for asserted links and claims that pin it
        self.claims = {}
        self.events = []
        self.semantic = []
        self.seq = 0
        self.last_retrieval = None

    # ---- projection updates --------------------------------------------------------------------------
    def sync(self, rows):
        """Apply the full current authorized projection of this conversation, oldest first.

        Rows follow v2_agent.project: id, message, kind (text|image), text, sender, reply; optional part
        and asset (project(session, assets=True)). Image text may hold a reading once available.
        Returns the changes of this update."""
        if not isinstance(rows, list):
            raise TypeError("rows must be a list")
        current, seen_ids = {}, set()
        for row in rows:
            if not isinstance(row, dict) or not {"id", "message", "kind", "text"} <= row.keys():
                raise ValueError("each row needs id, message, kind and text")
            message, version, part = parse(row["id"])
            if message != row["message"] or row.get("part", part) != part or row["kind"] not in ("text", "image"):
                raise ValueError(f"inconsistent row {row['id']}")
            if row["id"] in seen_ids:
                raise ValueError(f"duplicate source ID {row['id']}")
            seen_ids.add(row["id"])
            current[f"{message}/{part}"] = (row, version)

        self.seq += 1
        changes = {k: [] for k in ("created", "renamed", "edited", "reading", "hidden", "restored")}
        touched = {}               # key -> old cues to retract
        for key in self.order:
            node = self.nodes[key]
            if key not in current and node["status"] == "active":
                touched[key] = node["cues"]
                node.update(status="hidden", text=None, cues=set())
                changes["hidden"].append(node["id"])
        status_changed = set(touched)
        for key, (row, version) in current.items():
            fp, text = _fingerprint(row), row["text"]
            node = self.nodes.get(key)
            same = node is not None and fp is not None and fp == node["fp"] and row["kind"] == node["kind"]
            if node is None:
                node = self.nodes[key] = dict(key=key, message=row["message"], part=key.split("/", 1)[1],
                                              kind=row["kind"], id=row["id"], version=version, fp=fp,
                                              status="hidden", text=None, cues=set(), history=[], edits=0,
                                              ids={}, first_seen=self.seq)
                change = "created"
            elif node["status"] == "hidden":
                change = "restored" if same else "edited"
            elif row["id"] == node["id"]:
                # Same version: only an image reading can change. Text content is fixed per version.
                if text == node["text"] and fp == node["fp"]:
                    change = None
                else:
                    change = "reading" if row["kind"] == "image" == node["kind"] and fp == node["fp"] else "edited"
            else:
                change = "renamed" if same and (row["kind"] == "image" or text == node["text"]) else "edited"
            if node["id"] != row["id"]:
                node["history"].append(node["id"])
            if change == "edited":
                node["edits"] += 1
            old_cues = node["cues"]
            node.update(id=row["id"], version=version, kind=row["kind"], fp=fp, status="active", text=text,
                        sender=row.get("sender"), reply=row.get("reply") or "", cues=_cues(text))
            node["ids"][row["id"]] = fp
            if change:
                changes[change].append(row["id"])
            if change in ("created", "restored", "edited"):
                status_changed.add(key)
            if change in ("created", "restored", "edited") or old_cues != node["cues"]:
                touched.setdefault(key, old_cues)
        self.order = list(current)
        self.position = {key: i for i, key in enumerate(self.order)}
        self.structure = self._structure()

        self._maintain_cues(touched)
        changes.update(self._recheck(status_changed))
        self.adjacent = None
        self.semantic = []  # Re-derive even when only a third source changed.
        self.last_retrieval = None
        for kind, ids in changes.items():
            for source_id in ids:
                self._log(kind, source_id)
        return changes

    def _structure(self):
        by_message = {}
        for key in self.order:
            by_message.setdefault(self.nodes[key]["message"], []).append(key)
        pairs = {}
        for keys in by_message.values():
            for a, b in combinations(keys, 2):
                pairs[(a, b)] = "same_message"
        for keys in by_message.values():
            target = self.nodes[keys[0]]["reply"]
            for a in by_message.get(target, []):
                for b in keys:
                    if a != b:
                        pairs.setdefault(tuple(sorted((a, b), key=self.position.get)), "reply")
        return pairs

    def _maintain_cues(self, touched):
        """Retract and rederive cue links only for cues of components whose content changed."""
        affected = set()
        for key, old in touched.items():
            for cue in old:
                self.cue_index.get(cue, set()).discard(key)
            node = self.nodes[key]
            for cue in node["cues"]:
                self.cue_index.setdefault(cue, set()).add(key)
            affected |= old | node["cues"]
        for cue in affected:
            for pair in self.cue_pairs.pop(cue, ()):
                self.cue_links[pair].discard(cue)
                if not self.cue_links[pair]:
                    del self.cue_links[pair]
            keys = sorted(self.cue_index.get(cue, set()), key=self.position.get)
            if not keys:
                self.cue_index.pop(cue, None)
                continue
            if cue[0] == "phrase" and len({self.nodes[k]["message"] for k in keys}) > _PHRASE_MESSAGES:
                continue
            pairs = self.cue_pairs[cue] = set(combinations(keys, 2))
            for pair in pairs:
                self.cue_links.setdefault(pair, set()).add(cue)

    # ---- asserted links and claims -----------------------------------------------------------------------
    def _pin(self, source_id):
        """Return (key, pinned record) for a current active source ID or raise a reason code."""
        try:
            message, _, part = parse(source_id)
        except ValueError:
            raise LookupError("id_khong_hop_le") from None
        node = self.nodes.get(f"{message}/{part}")
        if node is None:
            raise LookupError("khong_ton_tai")
        if node["status"] != "active":
            raise LookupError("khong_con_quyen_hoac_da_thu_hoi")
        if node["id"] != source_id:
            raise LookupError("khong_phai_phien_ban_hien_hanh")
        return node["key"], dict(id=source_id, fp=node["fp"], version=node["version"])

    def _proof_status(self, pins):
        status = "valid"
        for key, pin in pins.items():
            node = self.nodes[key]
            if pin["fp"] is None and node["version"] != pin["version"] or node["fp"] != pin["fp"]:
                return "stale"
            if node["status"] != "active":
                status = "unavailable"
        return status

    def add_links(self, links):
        """Add relations from System 1 or another linker. Each item: a, b, reason, support (source IDs,
        third parties included); optional relation (default "related"; contradicts, updates, corrects
        and refutes mark counter-evidence), score in (0, 1] and by (producer name).
        Returns one result per item: accepted with the link ID, or rejected with a reason. Nothing is
        dropped silently. Re-asserting the same pair and relation with new support adds a proof."""
        if not isinstance(links, list):
            raise TypeError("links must be a list")
        results = []
        for n, item in enumerate(links):
            try:
                if not isinstance(item, dict) or not _LINK_KEYS <= item.keys() or item.keys() - _LINK_KEYS - _LINK_OPTIONAL:
                    raise LookupError("truong_khong_hop_le")
                relation, score = item.get("relation", "related"), item.get("score", 1.0)
                if not isinstance(item["reason"], str) or not item["reason"].strip() or not isinstance(relation, str) \
                        or not isinstance(item["support"], list) or not all(isinstance(s, str) for s in item["support"]) \
                        or isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 < score <= 1:
                    raise LookupError("truong_khong_hop_le")
                (ka, pa), (kb, pb) = self._pin(item["a"]), self._pin(item["b"])
                if ka == kb:
                    raise LookupError("hai_dau_trung_nhau")
                pins = {ka: pa, kb: pb}
                for source_id in item["support"]:
                    key, pin = self._pin(source_id)
                    pins[key] = pin
            except LookupError as exc:
                results.append(dict(index=n, status="rejected", reason=str(exc.args[0])))
                continue
            pair = (relation, *sorted((ka, kb)))
            link_id = self.asserted_by_pair.get(pair)
            if link_id is None:
                link_id = self.asserted_by_pair[pair] = f"a{len(self.asserted) + 1}"
                self.asserted[link_id] = dict(id=link_id, a=ka, b=kb, relation=relation, proofs=[])
            link = self.asserted[link_id]
            proof = dict(pins=pins, reason=item["reason"].strip(), score=float(score), by=item.get("by", ""),
                         asserted=self.seq, status="valid")
            same = next((p for p in link["proofs"] if p["pins"] == pins), None)
            if same:
                same.update(proof)
            else:
                link["proofs"].append(proof)
            for key in pins:
                self.touching.setdefault(key, set()).add(("link", link_id))
            self.adjacent = None
            self._log("asserted", link_id)
            results.append(dict(index=n, status="accepted", link=link_id))
        return results

    def retire_claims(self):
        """Remove prior conclusions before an independent assessment."""
        self.claims.clear()
        for key, pins in self.touching.items():
            self.touching[key] = {pair for pair in pins if pair[0] != "claim"}

    def depend(self, claim, sources, note=""):
        """Record that a claim (for example an assessment revision) depends on exact source versions.
        Claims are not links: they never affect retrieval. Raises LookupError for a source that is not
        current, so a claim is never recorded on unseen or stale content."""
        pins = {}
        for source_id in sources:
            key, pin = self._pin(source_id)
            pins[key] = pin
        self.claims[claim] = dict(id=claim, pins=pins, note=note, status="current", since=self.seq)
        for key in pins:
            self.touching.setdefault(key, set()).add(("claim", claim))
        return self._claim_view(self.claims[claim])

    def _recheck(self, keys):
        out = {"links_valid": [], "links_unavailable": [], "links_stale": [],
               "claims_current": [], "claims_withdrawn": [], "claims_stale": []}
        names = {"valid": "links_valid", "unavailable": "links_unavailable", "stale": "links_stale"}
        claim_names = {"valid": "claims_current", "unavailable": "claims_withdrawn", "stale": "claims_stale"}
        for kind, ident in sorted({t for k in keys for t in self.touching.get(k, ())}):
            if kind == "link":
                link = self.asserted[ident]
                before = self._link_status(link)
                for proof in link["proofs"]:
                    if proof["status"] != "stale":     # stale is final until re-asserted
                        proof["status"] = self._proof_status(proof["pins"])
                    if proof["status"] != "valid":
                        proof["reason"] = None         # may describe content that is no longer authorized
                after = self._link_status(link)
                if after != before:
                    out[names[after]].append(ident)
            else:
                claim = self.claims[ident]
                if claim["status"] == "stale":
                    continue
                status = self._proof_status(claim["pins"])
                status = {"valid": "current", "unavailable": "withdrawn", "stale": "stale"}[status]
                if status != "current":
                    claim["note"] = None
                if status != claim["status"]:
                    claim["status"] = status
                    out[claim_names[{"current": "valid", "withdrawn": "unavailable", "stale": "stale"}[status]]].append(ident)
        return out

    @staticmethod
    def _link_status(link):
        states = {p["status"] for p in link["proofs"]}
        return next(s for s in ("valid", "unavailable", "stale") if s in states)

    # ---- retrieval ---------------------------------------------------------------------------------------
    def replace_semantic(self, links):
        """One validated association batch. Preserve direction and parallel interpretations."""
        from copy import deepcopy
        for link in links:
            if not {link["a"], link["b"]} <= set(link["support"]):
                raise ValueError("Missing endpoint")
            for sid in link["support"]:
                self._pin(sid)
        self.semantic = deepcopy(links)
        self.adjacent = self.last_retrieval = None

    def neighbors(self, key):
        """Usable links of an active component: (other key, weight, link label, counter)."""
        if self.adjacent is None:
            adjacent = {}

            def add(a, b, weight, label, counter=False):
                if self.nodes[a]["status"] == self.nodes[b]["status"] == "active":
                    adjacent.setdefault(a, []).append((b, weight, label, counter))
                    adjacent.setdefault(b, []).append((a, weight, label, counter))

            for (a, b), relation in self.structure.items():
                add(a, b, _WEIGHT[relation], relation)
            for (a, b), cues in self.cue_links.items():
                add(a, b, _combine(_WEIGHT[kind] for kind, _ in cues), "cue " + ", ".join(sorted(c for _, c in cues)))
            for ident, link in self.asserted.items():
                if self._link_status(link) == "valid":
                    score = _WEIGHT["asserted"] * max(p["score"] for p in link["proofs"] if p["status"] == "valid")
                    add(link["a"], link["b"], score, f"{ident} {link['relation']}", link["relation"] in _COUNTER)
            # Search can traverse either way. Direction stays in the record.
            for i, link in enumerate(self.semantic):
                a, b = (self._pin(link[k])[0] for k in ("a", "b"))
                add(a, b, _WEIGHT["asserted"], f"semantic:{i}")
            self.adjacent = adjacent
        return self.adjacent.get(key, [])

    def retrieve(self, query="", seeds=(), *, hops=2, min_strength=.3, limit=None):
        """Return current source IDs, strongest first, reachable from seeds and query matches.

        Each start gets strength 1 (seed) or 0.5 to 1 (query match by relative score). A path multiplies
        link weights, up to `hops` links. Counter-evidence links (contradicts, updates, corrects, refutes)
        are followed once before limiting. Semantic path support can exceed limit.
        Seeds may be older IDs of components whose content did not change. The trace of this call is in
        snapshot()["retrieval"]."""
        active = [k for k in self.order if self.nodes[k]["status"] == "active"]
        start, unresolved = {}, []
        for source_id in seeds:
            key = self._resolve(source_id)
            if key is None:
                unresolved.append(source_id)
            else:
                start[key] = (1.0, "seed")
        if query.strip():
            features = [v2_graph._features(v2_graph._normalize(self.nodes[k]["text"] or "")) for k in active]
            scores = v2_graph._query_scores(features, query)
            top = max(scores, default=0)
            for key, score in zip(active, scores):
                if score and key not in start:
                    start[key] = (.5 + .5 * score / top, "query")
        best = {k: dict(strength=s, role=role, path=[k], via=[]) for k, (s, role) in start.items()}
        frontier = list(best)
        for _ in range(hops):
            nxt = []
            for key in frontier:
                for other, weight, label, _ in self.neighbors(key):
                    strength = best[key]["strength"] * weight
                    if strength < min_strength or strength <= best.get(other, {}).get("strength", 0):
                        continue
                    best[other] = dict(strength=strength, role="linked", path=best[key]["path"] + [other],
                                       via=best[key]["via"] + [label])
                    nxt.append(other)
            frontier = nxt
        for key in list(best):
            for other, weight, label, counter in self.neighbors(key):
                if counter and other not in best:
                    best[other] = dict(strength=best[key]["strength"] * weight, role="counter",
                                       path=best[key]["path"] + [other], via=best[key]["via"] + [label])
        ranked = sorted(best, key=lambda k: (-best[k]["strength"], self.position[k]))[:limit]
        ids = [self.nodes[k]["id"] for k in ranked]
        self.last_retrieval = dict(query=query, seeds=list(seeds), unresolved=unresolved, results=[
            dict(id=self.nodes[k]["id"], strength=round(best[k]["strength"], 4), role=best[k]["role"],
                 path=[self.nodes[p]["id"] for p in best[k]["path"]], via=best[k]["via"]) for k in ranked])
        # Ranking keeps one best path, but every interpretation of a selected
        # pair needs its own support, including pairs reached by structure.
        chosen = set(ids)
        needed = chosen.union(*(row["path"] for row in self.last_retrieval["results"]))
        while True:
            before = len(needed)
            for link in self.semantic:
                if link["a"] in needed and link["b"] in needed:
                    needed.update(link["support"])
            if len(needed) == before:
                break
        extra = needed - chosen
        ids.extend(self.nodes[k]["id"] for k in active if self.nodes[k]["id"] in extra)
        self.last_retrieval["with_support"] = ids[:]
        return ids

    def _resolve(self, source_id):
        try:
            message, version, part = parse(source_id)
        except ValueError:
            return None
        node = self.nodes.get(f"{message}/{part}")
        if node is None or node["status"] != "active":
            return None
        fp = node["ids"].get(source_id)
        return node["key"] if node["id"] == source_id or fp is not None and fp == node["fp"] else None

    # ---- views -------------------------------------------------------------------------------------------
    def _claim_view(self, claim):
        return dict(id=claim["id"], status=claim["status"], note=claim["note"],
                    sources=[p["id"] for p in claim["pins"].values()],
                    now=[self.nodes[k]["id"] if self.nodes[k]["status"] == "active" else None for k in claim["pins"]])

    def _log(self, kind, ident):
        self.events.append(dict(seq=self.seq, event=kind, id=ident))
        del self.events[:-_EVENTS_KEPT]

    def snapshot(self):
        """JSON-ready state for the Inspector. Hidden components keep IDs and status only, no content."""
        def label(key):
            node = self.nodes[key]
            return node["id"] if node["status"] == "active" else None

        nodes = [dict(id=n["id"], component=n["key"], message=n["message"], part=n["part"], kind=n["kind"],
                      status=n["status"], previous=list(n["history"]), edits=n["edits"])
                 for n in sorted(self.nodes.values(), key=lambda n: (n["first_seen"], n["key"]))]
        links = []
        for (a, b), relation in self.structure.items():
            links.append(dict(id=f"s:{a}|{b}", kind="structure", relation=relation, a=label(a), b=label(b),
                              status="valid", reason="Cùng tin nhắn" if relation == "same_message" else "Trả lời tin nhắn"))
        for (a, b), cues in sorted(self.cue_links.items()):
            links.append(dict(id=f"c:{a}|{b}", kind="cue", relation="shared_cue", a=label(a), b=label(b),
                              status="valid", reason=", ".join(sorted(f"{k} «{c}»" for k, c in cues))))
        for link in self.asserted.values():
            links.append(dict(id=link["id"], kind="asserted", relation=link["relation"], a=label(link["a"]),
                              b=label(link["b"]), status=self._link_status(link), counter=link["relation"] in _COUNTER,
                              proofs=[dict(status=p["status"], reason=p["reason"], score=p["score"], by=p["by"],
                                           pinned=[q["id"] for q in p["pins"].values()]) for p in link["proofs"]]))
        return dict(schema="v3-memory/1", update=self.seq, nodes=nodes, links=links,
                    semantic=list(self.semantic), claims=[self._claim_view(c) for c in self.claims.values()],
                    events=list(self.events), retrieval=self.last_retrieval)

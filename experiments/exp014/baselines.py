"""EXP-014 comparators, through the same `answer(case, query)` interface as the mechanism.

KeyOnly           keeps only links found by key: a document whose usable observation carries a key is assigned to that
                  item (a ledger item, or the named item outside the ledger); every other document is a separate unnamed
                  item outside the ledger. This is what an upstream linker that "only keeps the links it found"
                  (EXP-012 style) hands to EXP-013: one assignment per request version.
KeyOnlyUnassigned the same key links, but documents without a key are left unassigned, so EXP-013's rule G5 (a known
                  unassigned document blocks every claim in that world) applies. It forms no full assignment, so its
                  `tap_gan` is null and it is scored on its words only.
Withhold          always withholds: no claim, always asks for a generic re-check, forms no assignment set.

Neither key branch reads amounts, counterparties, coverage statements or links, and neither can report a
contradiction or a search limit: its one assignment per version is presented as the whole set (`xet_het`).
"""

from experiments.exp014.engine import Generate, anon, canonical, empty_claim, named, new_stats


class KeyOnly(Generate):
    name = "theo_khoa"
    leave_unkeyed = False

    def assignment_set(self, case, query, stats):
        at = query["at"]
        ledger, variables = self.ledger(case, at), self.variables(case, at)
        revoked = self.evidence_revoked(case, at)
        entries, used = [], set()
        for version in self.scope_versions(case, query):
            option, unnamed = {}, 0
            for d in variables:
                mine = d == query["request"]
                obs = self.observed(case, d, at, revoked, version if mine else None)
                ref = obs["ref"] if obs is not None else None
                stats["nodes"] += 1
                if ref is not None:
                    option[d] = ref if ref in ledger else named(ref)
                    used.add(f"khoa:{d}@{version['version']}" if mine else f"khoa:{d}")
                elif not self.leave_unkeyed:
                    unnamed += 1
                    option[d] = anon(unnamed)
            stats["options"] += 1
            entries.append({"phien_ban": version["version"], "trang_thai": "xet_het", "cach_gan": canonical([option]),
                            "mau_thuan": []})
        return {"trang_thai": "xet_het", "bien": variables, "theo_ban": entries}, sorted(used)


class KeyOnlyUnassigned(KeyOnly):
    name = "theo_khoa_chua_gan"
    leave_unkeyed = True

    def answer(self, case, query, detail=False):
        return super().answer(case, query, detail) | {"tap_gan": None}


class Withhold:
    name = "giu_loi"

    def answer(self, case, query, detail=False):
        return {"query_id": query["query_id"], "at": query["at"], "tap_gan": None,
                "claim": empty_claim(query["request"]), "check": [{"loai": "kiem_lai", "muc": [query["request"]]}],
                "issues": None, "diagnostics": {"worlds": 0, "verdicts": {}, "rejected": {}, "rang_buoc": []},
                "stats": new_stats()}

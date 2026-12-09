"""EXP-014 comparators, through the same `answer(case, query)` interface as the mechanism.

KeyOnly           keeps only links found by key: a document whose usable current version names a ledger item is
                  assigned to it; every other document is treated as unrelated to the ledger (`?`). This is what an
                  upstream linker that "only keeps the links it found" (EXP-012 style) hands to EXP-013: one assignment.
KeyOnlyUnassigned the same key links, but documents without a key link are left unassigned, so EXP-013's rule G5
                  (a known unassigned document blocks every claim in that world) applies.
Withhold          always withholds: no claim, always asks for a generic re-check, forms no assignment set.

Neither key branch reads amounts, counterparties, coverage statements or links, and neither can report a
contradiction or a search limit: its one assignment is presented as the whole set (`xet_het`).
"""

from experiments.exp014.engine import UNKNOWN, Generate, canonical, empty_claim, new_stats


class KeyOnly(Generate):
    name = "theo_khoa"
    leave_unkeyed = False

    def assignment_set(self, case, query, stats):
        at = query["at"]
        items, variables = self.known_items(case, at), self.variables(case, at)
        revoked = self.evidence_revoked(case, at)
        option, used = {}, []
        for d in variables:
            obs = self.observed(case, d, at, revoked)
            ref = obs["ref"] if obs is not None else None
            stats["nodes"] += 1
            if ref is not None and ref in items:
                option[d] = ref
                used.append(f"khoa:{d}")
            elif not self.leave_unkeyed:
                option[d] = UNKNOWN
        stats["options"] = 1
        return {"trang_thai": "xet_het", "bien": variables, "cach_gan": canonical([option]), "mau_thuan": []}, used


class KeyOnlyUnassigned(KeyOnly):
    name = "theo_khoa_chua_gan"
    leave_unkeyed = True


class Withhold:
    name = "giu_loi"

    def answer(self, case, query, detail=False):
        return {"query_id": query["query_id"], "at": query["at"], "tap_gan": None,
                "claim": empty_claim(query["request"]), "check": [{"loai": "kiem_lai", "muc": [query["request"]]}],
                "issues": None, "diagnostics": {"worlds": 0, "verdicts": {}, "rejected": {}, "rang_buoc": []},
                "stats": new_stats()}

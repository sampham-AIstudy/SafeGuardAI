"""EXP-013 comparators, through the same `answer(case, query)` interface as the mechanism.

PickOne        commits to one assignment: the first admissible option, in the upstream order of the input, and the
               current request version. It uses the same per-world evaluation as the mechanism, so the comparison
               isolates the policy of committing to one world against keeping all of them. When the query is not
               anchored and the request has more than one known version, its claim is presented as being about the
               version the user has open; that premise is flagged (`gia_dinh_ban_mo`), not hidden.
AlwaysRecheck  makes no claim and always asks for a generic re-check of the destination. It never over-claims and
               never narrows anything; it computes no issues (`issues` is null, and only this method may do that).
"""

from experiments.exp013.engine import Certain


class PickOne(Certain):
    name = "chon_mot"

    def worlds(self, case, query):
        options, _, _ = self.options(case, query)
        if not options:
            return []
        request = case["documents"][query["request"]]
        return [(options[0], self.current(request, query["at"]))]

    def assumes_open_version(self, case, query):
        request = case["documents"][query["request"]]
        known = [v for v in request["versions"] if v["known_at"] <= query["at"]]
        return not query["anchored"] and len(known) > 1


class AlwaysRecheck:
    name = "luon_kiem"

    def answer(self, case, query, detail=False):
        return {"query_id": query["query_id"], "at": query["at"],
                "claim": {"yeu_cau": query["request"], "menh_de_theo_ban": [], "gia_dinh_ban_mo": False},
                "check": [{"loai": "kiem_lai", "muc": [query["request"]]}], "issues": None,
                "diagnostics": {"worlds": 0, "verdicts": {}, "rejected": {}},
                "stats": {"worlds_evaluated": 0, "doc_checks": 0, "subset_checks": 0, "stopped_early": False}}

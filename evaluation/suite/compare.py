"""Paired comparison of two scored runs under the same conditions."""

from __future__ import annotations

from math import comb

from .contract import ContractError
from .identity import same
from .runs import Run


def _load(run: Run) -> dict:
    m = run.read_json("run.json")
    try:
        s = run.read_json("score.json")
    except FileNotFoundError:
        raise ContractError(f"{run.path.name} is not scored")
    sysinfo = run.read_json("system.json")
    keys = run.read_json("keys.json")["keys"]
    outcomes = {keys[o["task_key"]]: o for o in run.jsonl("outcomes.jsonl")}
    return {"run": m, "score": s, "system": sysinfo, "outcomes": outcomes}


def sign_test(wins: int, losses: int) -> float | None:
    """Exact two-sided sign test on discordant items (diagnostic only)."""
    n = wins + losses
    if n == 0:
        return None
    k = min(wins, losses)
    p = 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, p)


def compare(a: Run, b: Run, metric: str | None = None) -> dict:
    from .report import audit
    for r in (a, b):
        bad = sorted({f["code"] for f in audit(r) if f["level"] == "error"})
        if bad:
            raise ContractError(f"không so cặp được: {r.path.name} không qua kiểm toàn vẹn ({', '.join(bad)})")
    A, B = _load(a), _load(b)
    reasons = []
    if A["run"]["fingerprint"] != B["run"]["fingerprint"]:
        reasons.append("dấu vân tay điều kiện khác nhau (bộ, phiên bản, điều kiện, dữ liệu, mẫu, thời hạn hoặc nhịp)")
    if A["system"].get("mode") != B["system"].get("mode"):
        reasons.append("chế độ đo khác nhau (live và file)")
    if A["score"].get("scorer") != B["score"].get("scorer"):
        reasons.append("bộ chấm khác nhau")
    ia, ib = A["run"].get("scorer_identity"), B["run"].get("scorer_identity")
    if not ia or not ib:
        reasons.append("thiếu khóa nhận dạng mã chấm (lần chạy chuẩn bị trước khi có khóa)")
    elif not same(ia, ib):
        reasons.append("mã chấm thực thi khác nhau dù tên bộ chấm có thể trùng")
    else:
        for side, R in (("A", A), ("B", B)):
            if R["score"].get("scorer_identity") != R["run"]["scorer_identity"]["digest"]:
                reasons.append(f"lần {side} được chấm bằng mã khác mã đã khóa lúc chuẩn bị")
    if reasons:
        raise ContractError("không so cặp được: " + "; ".join(reasons))
    metric = metric or A["score"]["primary_metric"]
    declared = list(A["run"]["condition"].get("metrics") or [])
    if metric not in declared:
        raise ContractError(f"không so cặp được: chỉ số {metric!r} không thuộc danh sách của điều kiện "
                            f"({', '.join(declared)})")
    if metric not in A["score"]["metrics"] or metric not in B["score"]["metrics"]:
        raise ContractError(f"không so cặp được: chỉ số {metric!r} thiếu trong kết quả chấm")
    lower = metric in (A["run"]["condition"].get("lower_is_better") or [])
    higher = metric in (A["run"]["condition"].get("higher_is_better") or [])
    pa = {p["item_id"]: p["scores"].get(metric) for p in A["score"]["per_item"]}
    pb = {p["item_id"]: p["scores"].get(metric) for p in B["score"]["per_item"]}
    if list(pa) != list(pb):
        raise ContractError("hai lần chạy không cùng danh sách mục")
    wins = losses = ties = 0
    diffs, unscored = [], 0
    status_pairs: dict[str, int] = {}
    for item in pa:
        sa, sb = A["outcomes"][item]["status"], B["outcomes"][item]["status"]
        status_pairs[f"{sa}|{sb}"] = status_pairs.get(f"{sa}|{sb}", 0) + 1
        x, y = pa[item], pb[item]
        if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
            unscored += 1
            continue
        diffs.append(y - x)
        if y > x:
            wins += 1   # b higher
        elif y < x:
            losses += 1  # a higher
        else:
            ties += 1
    n = len(pa)

    def wall(R):
        w = [o["measured"]["wall_ms"] for o in R["outcomes"].values() if o.get("measured")]
        return round(sum(w) / len(w), 1) if w else None

    return {
        "a": a.path.name, "b": b.path.name, "fingerprint": A["run"]["fingerprint"], "metric": metric, "n": n,
        "scorer_identity": ia["digest"],
        "value": {"a": A["score"]["metrics"].get(metric, {}).get("value"),
                  "b": B["score"]["metrics"].get(metric, {}).get("value")},
        "direction": "lower_is_better" if lower else "higher_is_better" if higher else "undeclared",
        "paired": {"b_higher": wins, "a_higher": losses, "equal": ties, "unscored": unscored,
                   "b_better": losses if lower else wins if higher else None,
                   "a_better": wins if lower else losses if higher else None,
                   "mean_diff_b_minus_a": round(sum(diffs) / len(diffs), 6) if diffs else None,
                   "sign_test_p_two_sided": sign_test(wins, losses)},
        "status_pairs": dict(sorted(status_pairs.items())),
        "coverage": {"a": A["score"]["coverage"], "b": B["score"]["coverage"]},
        "measured_wall_ms_mean": {"a": wall(A), "b": wall(B)},
        "reported_cost": {"a": A["score"].get("reported_cost"), "b": B["score"].get("reported_cost")},
        "notes": ["Kiểm dấu hai phía chỉ là chẩn đoán; phép thống kê chính thức do giao thức của Researcher quy định."],
    }

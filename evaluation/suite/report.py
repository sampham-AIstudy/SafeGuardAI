"""Hand scored runs to the Designer's renderer, or write a minimal summary."""

from __future__ import annotations

from pathlib import Path

from .registry import optional_hook
from .runs import Run


def bundle(run: Run) -> dict:
    try:
        score = run.read_json("score.json")
    except FileNotFoundError:
        score = None
    return {"dir": run.path, "run": run.read_json("run.json"), "score": score,
            "outcomes": run.jsonl("outcomes.jsonl"), "state": run.jsonl("state.jsonl")}


def _fmt(v):
    return "chưa đo" if v is None else (f"{v:.4f}" if isinstance(v, float) else str(v))


def minimal(runs: list[dict], out_dir: Path) -> list[Path]:
    """Plain summary without answers, predictions, raw errors or private paths."""
    lines = ["# Tóm tắt lần chạy Evaluation", "",
             "Bản tối giản của bộ chạy. Không có câu trả lời, nhãn hay nội dung lỗi thô.", ""]
    for r in runs:
        m, s = r["run"], r["score"]
        lines += [f"## {m['run_id']}", "",
                  f"- Bộ và điều kiện: `{m['benchmark']['id']}` v{m['benchmark']['version']} · `{m['condition']['id']}`",
                  f"- Bộ chấm: `{m['condition']['scorer']}` ({m['condition']['scorer_status']})",
                  f"- Mẫu: {m['sample']['n']}/{m['sample']['population']} mục, hạt giống `{m['sample']['seed']}`",
                  f"- Dấu vân tay điều kiện: `{m['fingerprint'][:16]}`",
                  f"- Trạng thái: {r['state'][-1]['state'] if r['state'] else 'không rõ'}"]
        if s:
            cov = ", ".join(f"{k} {v}" for k, v in s["coverage"].items())
            lines.append(f"- Độ bao phủ: {cov}")
            for name, v in s["metrics"].items():
                lines.append(f"- {name}: {_fmt(v.get('value'))} ({v.get('numerator', '?')}/{v.get('denominator')})")
            lines.append(f"- Thời gian đo tại bộ chạy, trung bình: {_fmt(s['measured']['wall_ms_mean'])} ms")
            rc = s.get("reported_cost") or {}
            lines.append(f"- Chi phí hệ tự khai: {rc.get('totals') or 'không khai'}")
        else:
            lines.append("- Chưa chấm.")
        lines.append("")
    out_dir.mkdir(parents=True, exist_ok=True)
    p = out_dir / "summary.md"
    p.write_text("\n".join(lines))
    return [p]


def _guard(runs: list[Run]):
    from .contract import ContractError
    for r in runs:
        bad = sorted({f["code"] for f in audit(r) if f["level"] == "error"})
        if bad:
            raise ContractError(f"không lập báo cáo: {r.path.name} không qua kiểm toàn vẹn ({', '.join(bad)})")


def _write(out_dir: Path, name: str, html: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    p = out_dir / name
    p.write_text(html, encoding="utf-8")
    return p


def render(runs: list[Run], out_dir: Path) -> tuple[str, list[Path]]:
    """One page per run. Refuses runs that fail integrity or audit checks."""
    _guard(runs)
    bundles = [bundle(r) for r in runs]
    page = optional_hook("evaluation.suite.reports", "render_run")
    if page:
        return "reports", [_write(out_dir, f"{b['run']['run_id']}.html", page(b)) for b in bundles]
    legacy = optional_hook("evaluation.suite.reports", "render")
    if legacy:
        return "reports", list(legacy(bundles, out_dir))
    return "minimal", minimal(bundles, out_dir)


def render_comparison(a: Run, b: Run, result: dict, out_dir: Path) -> tuple[str, list[Path]]:
    """Comparison page. The result is recomputed from the runs; a stale or foreign result is refused."""
    from .compare import compare
    from .contract import ContractError
    _guard([a, b])
    fresh = compare(a, b, result.get("metric"))
    if fresh != result:
        raise ContractError("kết quả so cặp không khớp với hai lần chạy hiện tại")
    page = optional_hook("evaluation.suite.reports", "render_compare")
    if page:
        return "reports", [_write(out_dir, f"compare-{a.path.name}-{b.path.name}.html",
                                  page(result, bundle(a), bundle(b)))]
    import json
    return "minimal", [_write(out_dir, f"compare-{a.path.name}-{b.path.name}.json",
                              json.dumps(result, ensure_ascii=False, indent=1))]


def audit(run: Run) -> list[dict]:
    findings = [dict(f, source="integrity") for f in run.integrity()]
    hook = optional_hook("evaluation.suite.audit", "check")
    if hook:
        findings += [dict(f, source="audit") for f in hook(run.path)]
    return findings

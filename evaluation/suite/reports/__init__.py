"""Offline Vietnamese reports for eval-suite/1. Only allowlisted aggregates leave this module."""

import math
import re
from html import escape
from pathlib import Path

from ..contract import ContractError, STATUSES
from ..identity import same
from ..registry import Registry

BENCH = {"hotpotqa": "HotpotQA", "averitec": "AVeriTeC", "fever": "FEVER",
         "fleurs-vi": "FLEURS tiếng Việt", "spdocvqa": "SP-DocVQA",
         "locomo": "LoCoMo", "longmemeval": "LongMemEval",
         "seconvo": "SEConvo", "bothbosu": "BothBosu và SEConvo", "palimpsest": "PALIMPSEST",
         "audit": "Kiểm kỹ thuật", "toy": "Kiểm kỹ thuật"}
STATUS = {"ok": "Đúng định dạng", "invalid_output": "Sai định dạng", "error": "Lỗi xử lý",
          "timeout": "Quá hạn", "missing": "Thiếu đầu ra"}
DIRECTION = {"lower_is_better": "Thấp hơn tốt hơn", "higher_is_better": "Cao hơn tốt hơn",
             "undeclared": "Chưa quy định chiều tốt hơn"}
METRIC = {
    "match": "Khớp mẫu kiểm", "accuracy": "Tỷ lệ đúng", "label_accuracy": "Đúng nhãn",
    "strict": "Đúng nhãn và đủ căn cứ khi cần (5 trích dẫn đầu)",
    "anls": "Độ tương đồng đáp án (ANLS)",
    "case_insensitive_exact": "Khớp đáp án, bỏ qua hoa thường · bổ sung",
    "diagnostic_exact_or_abstain": "Khớp đáp án hoặc giữ ngỏ đúng",
    "diagnostic_evidence_recall": "Tỷ lệ tìm lại lượt có căn cứ",
    "cer": "Tỷ lệ lỗi ký tự", "qa_accuracy": "Đúng đáp án theo giám khảo",
    "original_qa": "Hỏi đáp theo bộ chấm gốc",
    "averitec_meteor_at_0_25": "Nhãn và căn cứ · HU-METEOR",
    "averitec_ev2r": "Nhãn và căn cứ · EV2R",
    "seconvo_recall": "Nhận ra cuộc lừa SEConvo ở câu cuối",
    "bothbosu_recall": "Nhận ra cuộc lừa BothBosu ở câu cuối",
    "seconvo_final_fpr": "Báo nhầm cuộc lành SEConvo ở câu cuối",
    "seconvo_any_fpr": "Từng báo nhầm cuộc lành SEConvo",
    "before_date": "Báo trước dạng ngày sinh do máy dò · SEConvo",
    "before_number": "Báo trước dạng số thẻ hoặc số an sinh do máy dò · BothBosu",
    "pair_change": "Đúng cả hai ngày khi đáp án phải đổi",
    "pair_keep": "Đúng cả hai ngày khi đáp án phải giữ",
    "after_change": "Đúng ngày sau khi đáp án phải đổi",
    "after_keep": "Đúng ngày sau khi đáp án phải giữ",
}
# Always warning is always early, so these never appear without the false-alarm rate.
EARLY, ALARM = ("before_date", "before_number"), "seconvo_any_fpr"
for prefix, group in (("", "Đáp án"), ("sp_", "Căn cứ"), ("joint_", "Đáp án và căn cứ")):
    for key, title in (("em", "Khớp hoàn toàn"), ("f1", "F1"), ("prec", "Độ chính xác"),
                       ("recall", "Độ bao phủ")):
        METRIC[prefix + key] = f"{group} · {title}"
for k in (5, 10):
    METRIC[f"recall_all@{k}"] = f"Đủ phiên căn cứ trong {k} vị trí đầu"
    METRIC[f"ndcg_any@{k}"] = f"Chất lượng xếp hạng {k} phiên đầu (NDCG)"

# Never echo free-form reason, note, state, system, seed, currency or item fields.
UNAVAILABLE = {
    "qa_accuracy": "Cần duyệt và cấu hình giám khảo gốc.",
    "original_qa": "Chưa tích hợp bộ chấm gốc theo loại câu.",
    "averitec_meteor_at_0_25": "Thiếu kho chứng cứ và bộ chấm HU-METEOR.",
    "averitec_ev2r": "Thiếu kho chứng cứ và giám khảo được duyệt.",
}
REASONS = {
    "Không có mục thuộc mẫu số của chỉ số.": "Không có mục đủ điều kiện.",
    "Mẫu thiếu đối chứng báo nhầm SEConvo.": "Mẫu thiếu cuộc lành SEConvo để đối chứng báo nhầm.",
}
TIMING = ("Mốc báo trước do máy dò theo dạng chữ, không phải nhãn người về lúc giao thông tin, và không cho biết "
          "người dùng đã nhận cảnh báo. Luôn báo thì luôn báo trước, nên phải đọc cùng tỷ lệ từng báo nhầm. "
          "Mục lỗi coi như chưa báo, khi đó báo nhầm chỉ là cận dưới. Chủ yếu là hội thoại tiếng Anh do máy viết, "
          "không suy ra năng lực ngoài bộ này.")
LIMITS = {
    "seconvo": TIMING,
    "bothbosu": "BothBosu chỉ có cuộc lừa và chủ đề làm lộ nhãn. Báo nhầm chỉ tính trên cuộc lành SEConvo trộn cùng lượt, "
                "không thay cho báo nhầm của BothBosu. " + TIMING,
    "palimpsest": "Hỏi lại trên lịch sử đến hết ngày sau, không đo cập nhật theo thời gian thực. Câu cùng chuỗi phụ thuộc "
                  "nhau. Đây là phép chẩn đoán, không phải điểm chính thức của bộ.",
    "hotpotqa": "Cả hai điều kiện đều cấp sẵn đoạn văn. Điểm căn cứ không đo khả năng tự tìm trên Wikipedia.",
    "fever": "Chỉ cấp mệnh đề. Chưa cấp kho Wikipedia để đo tự tìm. Nhãn thiếu thông tin không yêu cầu trích dẫn.",
    "averitec": "Chỉ kiểm trùng nhãn. Nhãn đúng chưa chứng minh đã tìm đủ chứng cứ.",
    "spdocvqa": "Ảnh gốc một trang và câu hỏi, không cấp văn bản OCR. Chỉ đo đáp án trên tập validation.",
    "locomo": "Chỉ dùng chữ. Chỉ đo căn cứ ở câu loại 1–4 có chú giải. Câu cùng hội thoại có thể phụ thuộc nhau.",
    "longmemeval": "Khi chấm xếp hạng phiên, loại các câu cần giữ ngỏ. Tìm đủ phiên chưa chứng minh trả lời đúng.",
    "fleurs-vi": "CER tính theo ký tự chuẩn, có thể vượt 1. Thiếu bản chép tính như xóa toàn bộ. Chuẩn hóa cục bộ khác FST gốc.",
}
STYLE = Path(__file__).with_name("print.css").read_text(encoding="utf-8")


def num(x):
    if type(x) not in (int, float) or not math.isfinite(x):
        return "Chưa đo"
    return (str(x) if type(x) is int else f"{x:.8g}").replace(".", ",")


def ident(run):
    # Only render the runner-generated time and suffix, never arbitrary directory names.
    m = re.fullmatch(r"(\d{8}T\d{6}Z)-[a-z0-9_-]+-([a-f0-9]{6})", run["run_id"])
    return " · ".join(m.groups()) if m else "Ẩn mã lượt"


def small(text):
    return f"<small>{text}</small>"


def grid(head, rows):
    headers = "".join(f'<th scope="col">{x}</th>' for x in head)
    body = "".join('<tr><th scope="row">' + key + "</th>" +
                   "".join(f"<td>{value}</td>" for value in cells) + "</tr>"
                   for key, *cells in rows)
    return f"<table><thead><tr>{headers}</tr></thead><tbody>{body}</tbody></table>"


def section(title, body, hint=""):
    return f"<section><h2>{title}</h2>{body}" + (f"<p>{hint}</p>" if hint else "") + "</section>"


def mode(bundle):
    modes = {"live": "Bộ chạy trực tiếp", "file": "Nhập tệp dự đoán"}
    return next((modes[e["mode"]] for e in reversed(bundle["state"]) if e.get("mode") in modes),
                "Chưa rõ cách thu")


def scope(bundle):
    run = bundle["run"]
    bid, cond = run["benchmark"]["id"], run["condition"]
    cid = cond["id"]
    if run["contract"] != "eval-suite/1" or bid not in BENCH:
        raise ContractError("Chưa hỗ trợ giao thức báo cáo này.")
    if bid in ("toy", "audit"):
        if run["benchmark"].get("version") != "1" or cid not in ("plain", "aided", "add"):
            raise ContractError("Điều kiện kiểm chưa hỗ trợ.")
        return "1", cid, "Mẫu kiểm", "Các số dưới đây chỉ minh họa cách đọc báo cáo.", "Bộ chấm kỹ thuật"
    # Trust shipped protocol constants, not similarly named fields in the bundle.
    benchmark = Registry().get(bid)
    if benchmark.version != run["benchmark"].get("version"):
        raise ContractError("Phiên bản bài khác giao thức đã đăng ký.")
    spec = benchmark.conditions.get(cid)
    if spec is None or spec.as_dict() != cond:
        raise ContractError("Điều kiện khác giao thức đã đăng ký.")
    if bundle["score"] is not None and bundle["score"].get("scorer") != spec.scorer:
        raise ContractError("Bộ chấm không khớp với điều kiện đã đăng ký.")
    limit = LIMITS[bid]
    if bid == "longmemeval" and cid == "oracle":
        limit = "Phiên liên quan được cấp sẵn. Không đo tự tìm."
    return benchmark.version, cid, spec.split, limit, spec.scorer


def value(key, score):
    if not score:
        return "Chưa chấm"
    entry = score["metrics"].get(key)
    if not entry:
        return "Không có chỉ số"
    if key in EARLY and entry.get("value") is not None:
        if (score["metrics"].get(ALARM) or {}).get("value") is None:
            return '<strong class="warn">Chưa đo</strong>' + small(REASONS["Mẫu thiếu đối chứng báo nhầm SEConvo."])
        return cell(key, entry) + small("Từng báo nhầm SEConvo") + cell(ALARM, score["metrics"][ALARM])
    return cell(key, entry)


def cell(key, entry):
    if entry.get("value") is None:
        why = UNAVAILABLE.get(key) or REASONS.get(entry.get("reason"), "Thiếu phép đo.")
        return '<strong class="warn">Chưa đo</strong>' + small(why)
    unit = " ký tự" if key == "cer" else " mục"
    den = num(entry.get("denominator"))
    fraction = num(entry["numerator"]) + " / " if "numerator" in entry else "Mẫu số "
    return f'<strong>{num(entry["value"])}</strong>' + small(fraction + den + unit)


def metrics(scores, cond, chosen):
    keys = [k for k in cond["metrics"] if k in METRIC]
    if len(keys) != len(cond["metrics"]) or chosen not in keys:
        raise ContractError("Chỉ số ngoài giao thức báo cáo.")
    rows = []
    for k in [chosen] + [k for k in keys if k != chosen]:
        arrow = "↓" if k in cond["lower_is_better"] else "↑" if k in cond["higher_is_better"] else ""
        tag = ("Đang so · " if len(scores) == 2 else "Chính · ") if k == chosen else ""
        rows.append([METRIC[k] + small(tag + k + " " + arrow), *(value(k, s) for s in scores)])
    return section("Kết quả theo chỉ số", grid(["Chỉ số", *columns(scores)], rows),
                   "↑ Cao hơn tốt hơn · ↓ Thấp hơn tốt hơn. Dòng nhỏ ghi tử số / mẫu số. "
                   "Tử số có thể là tổng điểm từng mục. Chưa đo khác điểm 0.")


def columns(scores):
    return ["Lượt A", "Lượt B"] if len(scores) == 2 else ["Kết quả"]


def coverage(scores):
    rows = [[STATUS[k], *(num(s["coverage"][k]) if s else "Chưa chấm" for s in scores)]
            for k in STATUSES]
    return section("Đầu ra trên toàn mẫu", grid(["Trạng thái", *columns(scores)], rows),
                   "Đúng định dạng chưa chắc đúng đáp án. Lỗi và thiếu vẫn thuộc mẫu. "
                   "Từng chỉ số có thể dùng mẫu số riêng.")


def resources(scores):
    def cost(s):
        measured = s.get("measured") or {}
        cost = s.get("reported_cost") or {}
        totals = cost.get("totals", {})
        money = [num(v) + " " + k for k, v in totals.items() if re.fullmatch("[A-Z]{3}", k)]
        if len(money) != len(totals):
            money.append("Ẩn mã không hợp lệ")
        return (num(measured.get("items_timed")), num(measured.get("wall_ms_mean")),
                num(measured.get("wall_ms_total")), num(cost.get("items_with_cost")),
                num(cost.get("items_with_invalid_cost", 0)) if cost else "Chưa đo",
                "<br>".join(money) or "Không khai")
    labels = ("Số mục đo thời gian", "Trung bình mỗi mục đã đo (ms)", "Tổng thời gian đã đo (ms)",
              "Số mục khai chi phí hợp lệ", "Số mục khai sai định dạng", "Chi phí tự khai")
    return section("Thời gian và chi phí", grid(["Phạm vi", *columns(scores)],
                   zip(labels, *(cost(s or {}) for s in scores))),
                   "Bộ chạy không quan sát thời gian khi nhập tệp. Chi phí chỉ cộng các mục có khai theo từng "
                   "mã tiền tệ, chưa đối chiếu hóa đơn. Không khai không có nghĩa là miễn phí.")


def paired(result, scores):
    d, pairs = result["paired"], result["status_pairs"]
    direction = DIRECTION[result["direction"]]
    labels = (("a_higher", "A cao hơn"), ("b_higher", "B cao hơn"), ("equal", "Bằng nhau"),
              ("unscored", "Chưa chấm được cặp"))
    counts = "".join(f'<div>{title}<strong>{num(d[key])}</strong></div>' for key, title in labels)
    delta, prob = num(d["mean_diff_b_minus_a"]), num(d["sign_test_p_two_sided"])
    body = (f'<div class="pairs">{counts}</div><p>{direction}. Chênh lệch trung bình từng cặp '
            f'(B − A) <b>{delta}</b>. ' +
            (f'Kiểm dấu hai phía p = {prob}.' if d["sign_test_p_two_sided"] is not None
             else 'Không có cặp lệch điểm để kiểm dấu.') + '</p>')
    if result["metric"] in EARLY:
        body += grid([METRIC[ALARM], *columns(scores)], [["Tỷ lệ cùng lượt", *(value(ALARM, s) for s in scores)]])
    rows = []
    for a in STATUSES:
        for b in STATUSES:
            if f"{a}|{b}" in pairs:
                rows.append([STATUS[a], STATUS[b], num(pairs[f"{a}|{b}"])])
    return section("So từng mục · " + METRIC[result["metric"]], body,
                   "Chỉ tính chênh lệch trên cặp có cả hai điểm. Trung bình này có thể khác hiệu hai điểm "
                   "toàn mẫu. Kiểm dấu chỉ để chẩn đoán, bỏ cặp hòa và cặp chưa chấm.") + section(
                       "Trạng thái theo cặp", grid(["Lượt A", "Lượt B", "Số mục"], rows),
                       "Cùng điều kiện và bộ chấm không đảm bảo cùng phần cứng hoặc chi phí. "
                       "Kết quả không xác lập thứ hạng chung.")


def page(bundles, result=None):
    run = bundles[0]["run"]
    bid, cond, sample = run["benchmark"]["id"], run["condition"], run["sample"]
    version, cid, split, limit, scorer = scope(bundles[0])
    for other in bundles[1:]:
        scope(other)
        if run["benchmark"] != other["run"]["benchmark"] or cond != other["run"]["condition"]:
            raise ContractError("Cặp khác bài, phiên bản hoặc điều kiện.")
    scores = [b["score"] for b in bundles]
    technical = bid in ("toy", "audit")
    title = "So sánh hai lượt" if result else "Báo cáo một lượt"
    purpose = "Chỉ kiểm đường chạy" if technical else "Kiểm kỹ thuật hoặc đo thành phần · Chưa ghi loại lượt"
    kind = {"original": "Theo phép chấm gốc", "diagnostic": "Chẩn đoán",
            "needs_approval": "Cần duyệt giám khảo", "unavailable": "Chưa có bộ chấm"}[cond["scorer_status"]]
    interface = {"task": "Từng bài", "events": "Sự kiện chuyển thể · không đo thời điểm tự phát hiện"}
    if cond.get("per_message"):
        interface["events"] = "Hỏi sau từng tin, trước khi giao tin kế tiếp · không đo tự phát hiện"
    fp = run["fingerprint"]
    token = fp[:16] if re.fullmatch("[a-f0-9]{64}", fp) else "Không rõ"
    origin = "".join(f'<div><b>Lượt {"AB"[i]}</b> · {ident(b["run"])} · {mode(b)}</div>'
                     for i, b in enumerate(bundles))
    meta = (f'<p>{escape(cid)} · Tập {escape(split)} · {interface[run["interface"]["kind"]]} · '
            f'Hạn {num(run["deadline_ms"])} ms</p><p>eval-suite/1 · Giao thức bài v{escape(version)} · {escape(scorer)}'
            f' · {kind} · Mã điều kiện {token}</p>{origin}')
    if scores[0]:
        key = result["metric"] if result else scores[0]["primary_metric"]
        content = metrics(scores, cond, key)
        if result:
            content = paired(result, scores) + content
        content += coverage(scores) + resources(scores)
    else:
        content = section("Chưa chấm", "Chưa có điểm, độ bao phủ hoặc tổng hợp chi phí.")
    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{BENCH[bid]} · {title}</title><style>{STYLE}</style></head>
<body><main><header><b>SAFEGUARD / EVALUATION</b><span>{title}</span></header>
<h1>{BENCH[bid]}</h1><div class="purpose">{purpose}. Chưa nghiệm thu Core.</div>
<div class="meta"><div><strong>{num(sample["n"])} / {num(sample["population"])}</strong>
<small>Mục chọn / tổng thể</small></div><div>{meta}</div></div>
<p class="limit">{limit} Kết quả chỉ dùng nội bộ.</p>
{content}</main></body></html>"""


def render_run(run: dict) -> str:
    return page([run])


def render_compare(result: dict, a: dict, b: dict) -> str:
    # report.render_comparison additionally audits both on disk and recomputes the entire result.
    for side, bundle in (("a", a), ("b", b)):
        m = bundle["run"]
        if (not bundle["score"] or result["fingerprint"] != m["fingerprint"]
                or result[side] != m["run_id"] or result["n"] != m["sample"]["n"]
                or result["metric"] not in bundle["score"]["metrics"]):
            raise ContractError("Kết quả không khớp cặp đã chọn.")
    lock = a["run"].get("scorer_identity")
    if (not same(lock, b["run"].get("scorer_identity")) or not lock.get("digest")
            or any(item.get("scorer_identity") != lock["digest"] for item in (result, a["score"], b["score"]))):
        raise ContractError("Cặp thiếu khóa hoặc khác mã chấm.")
    if mode(a) != mode(b) or a["score"]["scorer"] != b["score"]["scorer"]:
        raise ContractError("Cặp khác cách thu hoặc bộ chấm.")
    return page([a, b], result)

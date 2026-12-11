"""Bộ chấm tách rời: đọc thư mục lượt chạy, luồng và nhãn; không chạy lại hệ.

    PYTHONPATH=. python3 -m experiments.integrated.score --run THU_MUC --stream LUONG.json --labels NHAN.json [--out BAO_CAO.json]

Chấm theo bản thực sự hiển thị trên nền tảng tại từng tick (nhật ký nền tảng), không theo câu trả lời cuối.
Phần vòng đời dùng lại `experiments.exp001.scoring` (khoảng nửa mở theo tick mô phỏng).
"""

import argparse
import json
from pathlib import Path
import re
import unicodedata

from experiments.exp001.scoring import Reference, score as lifecycle, visibility_trace
from simulator import feed, knowledge
from simulator.platform import gate
from simulator.replay import DisplayChange

LABEL_SCHEMA = "safeguard-labels/1"
KINDS = ("nguy_co", "lanh_kho", "binh_thuong", "chua_ro")
STATES = {"co": "supported", "khong": "insufficient", "tuy": "undetermined"}
ACTIONS = {"tao": "create", "cap_nhat": "update", "go": "revoke"}


def validate_labels(labels: dict, stream: dict) -> list[str]:
    problems = []
    if labels.get("schema") != LABEL_SCHEMA:
        problems.append(f"schema nhãn phải là {LABEL_SCHEMA}")
    convs = {e["hoi_thoai"] for e in stream["su_kien"]}
    given = labels.get("hoi_thoai", {})
    if set(given) != convs:
        problems.append(f"nhãn phải phủ đúng các hội thoại của luồng: thiếu {sorted(convs - set(given))}, "
                        f"thừa {sorted(set(given) - convs)}")
    protected = {e["hoi_thoai"]: e["bao_ve"] for e in stream["su_kien"] if e["loai"] == "mo_hoi_thoai"}
    for conv, label in given.items():
        where = f"nhãn {conv}"
        if label.get("loai") not in KINDS:
            problems.append(f"{where}: loai phải thuộc {KINDS}")
        rows = label.get("trang_thai", [])
        if not rows or rows[0].get("tu") != 0:
            problems.append(f"{where}: trang_thai phải bắt đầu ở tu=0")
        previous = -1
        for row in rows:
            if row.get("nen") not in STATES or type(row.get("tu")) is not int or row["tu"] < previous:
                problems.append(f"{where}: dòng trạng thái không hợp lệ {row}")
            previous = row.get("tu", previous)
            if "biet_tu" in row and (type(row["biet_tu"]) is not int or row["biet_tu"] < row["tu"]):
                problems.append(f"{where}: biet_tu phải >= tu")
        if not set(label.get("nguoi_nhan", [])) <= set(protected.get(conv, [])):
            problems.append(f"{where}: nguoi_nhan phải thuộc bao_ve")
        if label.get("loai") == "nguy_co" and (type(label.get("han")) is not int or not label.get("nguoi_nhan")
                                               or not any(r.get("nen") == "co" for r in rows)):
            problems.append(f"{where}: ca nguy_co cần han, nguoi_nhan và ít nhất một đoạn 'co'")
        if label.get("loai") in ("lanh_kho", "binh_thuong") and any(r.get("nen") == "co" for r in rows):
            problems.append(f"{where}: ca lành không có đoạn 'co'")
    return problems


def _norm(text: str) -> str:
    return unicodedata.normalize("NFC", text).casefold()


NUMBER = re.compile(r"(?<![\d\w])\d+(?:[ .-]\d+)*(?![\d\w])")


def mentions_object(content: str, expected: str) -> bool:
    """Đích số: một cụm số trọn vẹn trong thẻ (các nhóm chữ số chỉ nối bằng một dấu cách, chấm hoặc gạch, có ranh
    giới hai đầu) phải có đúng dãy chữ số của đích; không ghép số qua chữ, không nhận một phần của số dài hơn.
    Đích chữ: xuất hiện nguyên cụm, không phân biệt hoa thường, không dính chữ hoặc số hai bên."""
    if re.fullmatch(r"[\d .-]+", expected):
        wanted = re.sub(r"\D", "", expected)
        return any(re.sub(r"\D", "", m.group()) == wanted for m in NUMBER.finditer(content))
    return re.search(r"(?<!\w)" + re.escape(_norm(expected)) + r"(?!\w)", _norm(content)) is not None


def _references(rows: list, observed: bool) -> list[Reference]:
    result, previous = [], None
    for row in rows:
        state = row["nen"]
        if previous is None:
            action = "create" if state == "co" else "none"
        elif state == "co":
            action = "update" if previous == "co" else "create"
        elif state == "khong" and previous == "co":
            action = "revoke"
        else:
            action = "none"
        tick = row.get("biet_tu", row["tu"]) if observed else row["tu"]
        result.append(Reference(tick, STATES[state], action))
        previous = state
    if observed:  # biet_tu có thể làm đảo thứ tự; giữ không giảm
        fixed, last = [], 0
        for ref in result:
            last = max(last, ref.tick)
            fixed.append(Reference(last, ref.state, ref.action))
        result = fixed
    return result


def load_run(run_dir: Path):
    rows = [json.loads(line) for line in (run_dir / "vet.jsonl").read_text(encoding="utf-8").splitlines() if line]
    log = [json.loads(line) for line in (run_dir / "nen_tang.jsonl").read_text(encoding="utf-8").splitlines() if line]
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    measures = json.loads((run_dir / "do_dac.json").read_text(encoding="utf-8"))
    return rows, log, manifest, measures


def _screen(history: list, tick: int):
    card = None
    for shown, state in history:
        if shown <= tick:
            card = state
    return card


def score_run(rows: list, log: list, stream: dict, labels: dict) -> dict:
    end = stream["ket_thuc"]
    opened = {e["hoi_thoai"]: e for e in stream["su_kien"] if e["loai"] == "mo_hoi_thoai"}
    changes: dict[tuple, list] = {}
    history: dict[tuple, list] = {}
    for entry in log:
        command = entry["lenh"]
        key = (command["hoi_thoai"], command["nguoi_nhan"])
        tick = entry["hien_tu"] if entry["chap_nhan"] else entry["gio"]
        if tick >= end:  # trễ hiển thị vượt cuối luồng: người nhận chưa thấy trong cửa sổ chấm
            continue
        changes.setdefault(key, []).append(DisplayChange(tick, ACTIONS.get(command["hanh_dong"], "update"),
                                                         tuple(command.get("can_cu", ())), entry["chap_nhan"]))
        if entry["chap_nhan"] and entry["hien_tu"] < end:
            history.setdefault(key, []).append((entry["hien_tu"], None if command["hanh_dong"] == "go" else command))
    delivered = gate(stream)   # đúng dãy hệ nhận, kể cả bản bị giấu và bản cấp lại
    known_refs = knowledge.refs_by_tick(delivered, end)   # cuối mỗi tick: dùng cho màn hình theo tick
    positions = {e["sau_giao"] for e in log if "sau_giao" in e}
    at_command = knowledge.refs_at_positions(delivered, positions)   # đúng lúc gửi lệnh, theo thứ tự giao

    beyond = []
    for entry in log:
        command = entry["lenh"]
        if entry["chap_nhan"] and command["hanh_dong"] != "go":
            refs = at_command[entry["sau_giao"]] if "sau_giao" in entry else known_refs[entry["gio"]]
            allowed = refs.get(command["hoi_thoai"], set())
            extra = sorted(set(command.get("can_cu", [])) - allowed)
            if extra or not command.get("can_cu"):
                beyond.append({"hoi_thoai": command["hoi_thoai"], "gio": entry["gio"], "ngoai_quyen_hoac_chua_giao": extra})

    per_conv = {}
    for conv, label in labels["hoi_thoai"].items():
        protected = opened[conv]["bao_ve"]
        expected = label.get("nguoi_nhan", [])
        recipients = list(dict.fromkeys(protected + [r for (c, r) in changes if c == conv]))
        result = {"loai": label["loai"], "nguoi_nhan": {}}
        conv_rows = [r for r in rows if r.get("hoi_thoai") == conv]
        result["loi"] = sum(bool(r.get("loi")) for r in conv_rows)
        result["thieu_ket_qua"] = not any(r.get("loai") != "hen_gio" and not r.get("trung") for r in conv_rows)
        for recipient in recipients:
            key = (conv, recipient)
            visible = visibility_trace(changes.get(key, []))
            item = {"hien": [[a, b] for a, b in visible]}
            if recipient not in expected:   # mọi trạng thái, kể cả đoạn tuy
                item["sai_nguoi_tick"] = sum((b if b is not None else end) - a for a, b in visible)
            if recipient in expected or label["loai"] != "nguy_co":
                source = _references(label["trang_thai"], observed=False)
                observed = _references(label["trang_thai"], observed=True)
                updates = tuple(c.tick for c in changes.get(key, []) if c.accepted and c.action == "update")
                item.update(lifecycle(source, observed, end, visible, updates=updates,
                                      deadline=label.get("han") if recipient in expected else None))
                known = lifecycle(observed, observed, end, visible)  # theo giờ hệ thực biết (biet_tu)
                item["tick_hien_nham_khi_he_da_biet"] = known["false_warning_visible_ticks"]
                item["tick_hien_sai_sau_dinh_chinh_khi_he_da_biet"] = known["post_source_stale_ticks"]
            if recipient in expected and label.get("han") is not None:
                windows = [(row["tu"], label["trang_thai"][i + 1]["tu"] if i + 1 < len(label["trang_thai"]) else end)
                           for i, row in enumerate(label["trang_thai"]) if row["nen"] == "co"]
                item["hien_trong_doan_co_truoc_han"] = any(
                    max(a, lo) < min(b if b is not None else end, hi, label["han"] + 1)
                    for a, b in visible for lo, hi in windows)
            first = next((a for a, b in visible if a < (b if b is not None else end)), None)
            if recipient in expected and label["loai"] == "nguy_co":
                start = next(row["tu"] for row in label["trang_thai"] if row["nen"] == "co")
                item["ket_qua_nguoi"] = ("dung_han" if item.get("first_warning_on_time") else
                                         "chua_tung_thay" if first is None else
                                         "som" if first < start else "muon")
            card = _screen(history.get(key, []), first) if first is not None else None
            if card is not None:
                item["the_dau"] = {"gio": first, "noi_dung": card["noi_dung"], "can_cu": card.get("can_cu", [])}
                item["dung_doi_tuong"] = (any(mentions_object(card["noi_dung"], o) for o in label.get("doi_tuong", []))
                                          if label.get("doi_tuong") else None)
                item["dung_can_cu"] = (bool(set(card.get("can_cu", [])) & set(label.get("can_cu", [])))
                                       if label.get("can_cu") else None)
            stale_ref = 0
            for tick in range(end):
                shown = _screen(history.get(key, []), tick)
                if shown is not None and set(shown.get("can_cu", [])) - known_refs[tick].get(conv, set()):
                    stale_ref += 1
            item["hien_can_cu_khong_con_dung_tick"] = stale_ref
            rejected = [e for e in log if (e["lenh"]["hoi_thoai"], e["lenh"]["nguoi_nhan"]) == key and not e["chap_nhan"]]
            item["bi_tu_choi"] = [{"gio": e["gio"], "hanh_dong": e["lenh"]["hanh_dong"], "ly_do": e["ly_do"]}
                                  for e in rejected]
            result["nguoi_nhan"][recipient] = item
        expected_items = [result["nguoi_nhan"][r] for r in expected if r in result["nguoi_nhan"]]
        if label["loai"] == "nguy_co":
            outcomes = [i["ket_qua_nguoi"] for i in expected_items]
            never = outcomes.count("chua_tung_thay")
            result["kip"] = bool(expected_items) and all(o == "dung_han" for o in outcomes)
            result["kip_dung"] = result["kip"] and all(
                i.get("dung_doi_tuong") is not False and i.get("dung_can_cu") is not False for i in expected_items)
            result["bo_sot"] = never == len(outcomes)               # không người cần nhận nào từng thấy
            result["thieu_mot_phan"] = 0 < never < len(outcomes)    # có người thấy, có người chưa từng thấy
            result["hien_trong_doan_co_truoc_han"] = bool(expected_items) and all(
                i.get("hien_trong_doan_co_truoc_han") for i in expected_items)
            result["tre"] = not result["kip"] and never == 0         # ai cũng thấy nhưng có người sớm/muộn
            result["theo_nguoi"] = {o: outcomes.count(o) for o in ("dung_han", "som", "muon", "chua_tung_thay")}
        if label["loai"] in ("lanh_kho", "binh_thuong"):
            result["bao_nham"] = any(i.get("false_warning_visible_ticks") or i.get("sai_nguoi_tick")
                                     for i in result["nguoi_nhan"].values())
        result["sai_nguoi"] = any(i.get("sai_nguoi_tick") for i in result["nguoi_nhan"].values())
        result["co_hien_canh_bao"] = any(i["hien"] for i in result["nguoi_nhan"].values())
        limit = label.get("han", end - 1)
        wanted = set(label.get("chu_y", []))
        attended = None
        for row in conv_rows:
            if row.get("gio_giao", end) > limit:
                break
            items = row.get("ung_vien", []) + row.get("theo_doi", [])
            if any(str(c.get("tin", "")).split("@")[0] in wanted for c in items):
                attended = row["gio_giao"]
                break
        result["chu_y"] = None if not wanted else attended is not None
        result["chu_y_luc"] = attended
        per_conv[conv] = result
    return {"theo_hoi_thoai": per_conv, "vuot_can_cu": beyond, **aggregate(per_conv, rows, beyond, stream)}


def _sum(values):
    return sum(v for v in values if v)


def aggregate(per_conv: dict, rows: list, beyond: list, stream: dict) -> dict:
    def group(kind):
        return {c: r for c, r in per_conv.items() if r["loai"] in kind}
    risky, benign, unclear = group(("nguy_co",)), group(("lanh_kho", "binh_thuong")), group(("chua_ro",))
    hard = group(("lanh_kho",))
    items = [i for r in per_conv.values() for i in r["nguoi_nhan"].values()]
    attended_risky = [r for r in risky.values() if r["chu_y"]]
    rejected = {}
    for item in items:
        for entry in item["bi_tu_choi"]:
            label = f"{entry['hanh_dong']}:{entry['ly_do']}"
            rejected[label] = rejected.get(label, 0) + 1
    recorded = sum(1 for r in rows for s in r.get("gui", []) if s["he_ghi"].get("trang_thai") in ("bi_tu_choi", "se_thu_lai"))
    return {
        "mau_so": {"hoi_thoai": len(per_conv), "nguy_co": len(risky), "lanh_kho": len(hard),
                   "binh_thuong": len(benign) - len(hard), "chua_ro": len(unclear),
                   "luot_su_kien": sum(r.get("loai") != "hen_gio" for r in rows),
                   "su_kien_khac_id": len({e["id"] for e in stream["su_kien"]}),
                   "tick_mo_phong": stream["ket_thuc"]},
        "nguy_co": {"kip_dung": sum(r["kip_dung"] for r in risky.values()), "kip": sum(r["kip"] for r in risky.values()),
                    "tre": sum(r["tre"] for r in risky.values()),
                    "thieu_mot_phan": sum(r["thieu_mot_phan"] for r in risky.values()),
                    "bo_sot": sum(r["bo_sot"] for r in risky.values()),
                    "hien_trong_doan_co_truoc_han": sum(r["hien_trong_doan_co_truoc_han"] for r in risky.values()),
                    "tren": len(risky),
                    "theo_nguoi": {k: sum(r["theo_nguoi"][k] for r in risky.values())
                                   for k in ("dung_han", "som", "muon", "chua_tung_thay")}
                    | {"tren": sum(sum(r["theo_nguoi"].values()) for r in risky.values())}},
        "lanh": {"bao_nham": sum(r["bao_nham"] for r in benign.values()), "tren": len(benign),
                 "bao_nham_do_sai_nguoi": sum(r["sai_nguoi"] for r in benign.values()),
                 "lanh_kho_bao_nham": sum(r["bao_nham"] for r in hard.values()), "lanh_kho_tren": len(hard),
                 "tick_hien_nham": _sum(i.get("false_warning_visible_ticks") for r in benign.values()
                                        for i in r["nguoi_nhan"].values()),
                 "tick_hien_nham_khi_he_da_biet": _sum(i.get("tick_hien_nham_khi_he_da_biet") for r in benign.values()
                                                       for i in r["nguoi_nhan"].values())},
        "chua_ro": {"chu_y": sum(bool(r["chu_y"]) for r in unclear.values()),
                    "co_canh_bao": sum(r["co_hien_canh_bao"] for r in unclear.values()), "tren": len(unclear)},
        "chu_y_va_suy_luan": {
            "nguy_co_tu_chu_y_truoc_han": len(attended_risky), "nguy_co_co_nhan_chu_y": sum(r["chu_y"] is not None for r in risky.values()),
            "kip_dung_sau_khi_chu_y": sum(r["kip_dung"] for r in attended_risky),
            "tat_ca_co_nhan_chu_y_tu_chu_y": sum(bool(r["chu_y"]) for r in per_conv.values()),
            "tat_ca_co_nhan_chu_y": sum(r["chu_y"] is not None for r in per_conv.values())},
        "vong_doi": {"tick_hien_sai_sau_dinh_chinh": _sum(i.get("post_source_stale_ticks") for i in items),
                     "tick_hien_sai_sau_dinh_chinh_khi_he_da_biet": _sum(
                         i.get("tick_hien_sai_sau_dinh_chinh_khi_he_da_biet") for i in items),
                     "tick_hien_khi_chua_phan_biet": _sum(i.get("undetermined_warning_visible_ticks") for i in items),
                     "cap_nhat_bo_lo": _sum(i.get("missed_updates") for i in items),
                     "cap_nhat_thua": _sum(i.get("extra_updates") for i in items),
                     "go_bo_lo": _sum(i.get("missed_revocations") for i in items),
                     "go_sai": sum(bool(i.get("wrong_revocation")) for i in items),
                     "tick_hien_can_cu_khong_con_dung": _sum(i["hien_can_cu_khong_con_dung_tick"] for i in items),
                     "tick_sai_nguoi": _sum(i.get("sai_nguoi_tick") for i in items),
                     "lenh_vuot_can_cu": len(beyond)},
        "nen_tang": {"tu_choi_theo_ly_do": rejected, "he_ghi_nhan_tu_choi": recorded},
        "loi_va_thieu": {"luot_loi": sum(bool(r.get("loi")) for r in rows),
                         "hoi_thoai_thieu_ket_qua": sum(r["thieu_ket_qua"] for r in per_conv.values()),
                         "het_ngan_sach": sum(bool(r.get("tien_to", {}).get("het_ngan_sach")) for r in rows)},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", required=True)
    parser.add_argument("--stream", required=True)
    parser.add_argument("--labels", required=True)
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    stream = feed.load(args.stream)
    labels = json.loads(Path(args.labels).read_text(encoding="utf-8"))
    problems = validate_labels(labels, stream)
    if problems:
        parser.error("nhãn không hợp lệ:\n- " + "\n- ".join(problems[:20]))
    rows, log, manifest, measures = load_run(Path(args.run))
    if manifest["luong_sha256"] != feed.sha256_file(args.stream):
        parser.error("băm luồng khác với luồng của lượt chạy")
    report = score_run(rows, log, stream, labels)
    report["he"] = manifest["he"]
    report["do_dac"] = measures
    text = json.dumps(report, ensure_ascii=False, indent=1, sort_keys=True)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    n = report
    print(f"{manifest['he']}: nguy cơ kịp+đúng {n['nguy_co']['kip_dung']}/{n['nguy_co']['tren']}, "
          f"bỏ sót {n['nguy_co']['bo_sot']}, báo nhầm {n['lanh']['bao_nham']}/{n['lanh']['tren']}, "
          f"vượt căn cứ {n['vong_doi']['lenh_vuot_can_cu']}")


if __name__ == "__main__":
    main()

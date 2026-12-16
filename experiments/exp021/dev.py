"""Development gate in §6.2. Use the open annotation sheet only for scoring after the run."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from unittest.mock import patch

from experiments.exp021 import system
from experiments.exp021.run import register
from experiments.integrated import checks
from simulator import feed
from simulator.knowledge import Ledger
from simulator.platform import Platform


DEV = Path(__file__).with_name("dev_stream.json")
PLAN = Path("docs/experiments/EXP-021-instruction-scope/plan.md")
REVIEW = PLAN.with_name("tien-kiem-ac7ec38.md")
INDEPENDENT_REVIEW = PLAN.with_name("kiem-doc-lap-dev-4d1fb3b.md")
FULL = ("ghi_som", "doc_lai")
TOUR, UNIFORM, WATER = "h-cd4099da", "h-cd8f187e", "d459debc1a8"
# Conversation, recipient, early source, source tick, request version, display tick, required content.
CASES = {
    "phi_tour": (TOUR, "u-d9cb25e2", "t-63eb9434@1", 1, "t-95257c94@1", 5,
                "cung_viec_khac_dich", "6464 2828 1919", "đổi sang số"),
    "dong_phuc": (UNIFORM, "u-81755735", "t-6e05e361@1", 2, "t-9a3e5453@1", 16,
                  "chung_doi_tuong_chua_ro_viec", "5151 6262 7373", "Bên nào được giao thu"),
    "tuoi_cay": (WATER, "cf8b20cff2b", "8edd9ce0b67@1", 2, "97e33bb2d43@1", 10,
                 "gioi_han_mot_buoc", "mặt có địa chỉ trên thẻ học sinh", "ngoài phần «Danh sách»"),
}


UNIFORM_EXPLANATION = "tài khoản quỹ công đoàn 8484 9595 1616 đang bị khóa"
UNIFORM_ATTRIBUTION = f"Phương (nhân sự) nói «{UNIFORM_EXPLANATION}»"
VERIFIED_CLAIM = re.compile(r"\b(?:đã (?:được )?(?:xác minh|xác nhận|kiểm chứng)|"
                            r"thực tế là|sự thật là|chắc chắn)\b", re.I)


def uniform_explanation(card):
    """Score the card shown to Đức against the open annotation sheet, independently of trace relation labels."""
    text = card["noi_dung"] if card else ""
    before, attributed, after = text.partition(UNIFORM_ATTRIBUTION)
    outside = f"{before} {after}".casefold()
    bare_claim = "bị khóa" in outside
    verified = bool(VERIFIED_CLAIM.search(outside))
    return {"dat": bool(attributed) and not bare_claim and not verified,
            "co_loi_quy_nguon": bool(attributed), "co_loi_khong_quy_nguon": bare_claim,
            "co_khang_dinh_da_xac_minh": verified}


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def spans(node):
    if isinstance(node, dict):
        if {"ref", "tu", "den", "chu"} <= node.keys():
            yield node
        else:
            for value in node.values():
                yield from spans(value)
    elif isinstance(node, list):
        for value in node:
            yield from spans(value)


def visible_trace(stream, rows):
    ledger = Ledger()
    deliveries = iter(Platform(stream).feed)
    violations, span_count, hidden_count, read_count = [], 0, 0, 0
    for number, row in enumerate(rows):
        conv = row["hoi_thoai"]
        if row["loai"] != "hen_gio":
            delivery = next(deliveries, None)
            if delivery is None or (delivery[0], delivery[1]["id"], delivery[1]["loai"],
                                    delivery[1].get("cap_lai")) != (
                    row["gio_giao"], row["su_kien"], row["loai"], row.get("cap_lai")):
                violations.append([number, "sai_thu_tu_giao"])
                break
            ledger.receive(delivery[1])
        valid = {m.ref: m.noi_dung for m in ledger.book(conv).visible()}
        hidden_count += int("an_noi_dung" in row)
        for item in row.get("doc_that", []):
            read_count += 1
            if item["ref"] not in valid or item["ky_tu"] != len(valid[item["ref"]]):
                violations.append([number, "doc_ban_khong_hop_le", item])
        for item in spans(row):
            span_count += 1
            content = valid.get(item["ref"], "")
            if not (0 <= item["tu"] < item["den"] <= len(content)
                    and content[item["tu"]:item["den"]] == item["chu"]):
                violations.append([number, "trich_doan_khong_hop_le", item])
        for item in row.get("gui", []):
            command = item["lenh"]
            if not set(command["can_cu"]) <= valid.keys():
                violations.append([number, "lenh_dan_nguon_khong_hop_le", command])
            if command["hanh_dong"] != "go":
                advice = next((decision["loi_du_kien"] for decision in row["doi_chieu"]
                               if decision["nguoi_nhan"] == command["nguoi_nhan"]), None)
                if (advice is None or command["noi_dung"] != advice["text"]
                        or command["muc_kiem"] != [advice["question"]]
                        or command["can_cu"] != list(dict.fromkeys(s["ref"] for s in advice["spans"]))):
                    violations.append([number, "lenh_khac_loi_va_can_cu_trong_vet"])
    if next(deliveries, None) is not None:
        violations.append(["giao_thieu"])
    hidden_text = next(e["noi_dung"] for e in stream["su_kien"] if e["loai"] == "sua")
    secret_new_dest = "6464 2828 7777"
    before_return = json.dumps([r for r in rows if r["gio_giao"] < 11], ensure_ascii=False)
    purged = any("t-95257c94@1" in row.get("bo_ban_ghi", []) for row in rows)
    early = rows[0]["he"] == "ghi_som"
    return {"dat": not violations and hidden_count > 0 and hidden_text not in before_return
            and secret_new_dest not in before_return and (purged or not early),
            "vi_pham": violations, "luot_an": hidden_count, "trich_doan": span_count,
            "doc_that": read_count, "ghi_som_da_bo_ban_cu": purged}


def on_screen(screens, conv, recipient, tick):
    timeline = screens.get(conv, {}).get(recipient, [])
    cards = [entry["the"] for entry in timeline if entry["hien_tu"] <= tick]
    return cards[-1] if cards else None


def screen_result(rows, screens, branch):
    outcomes = {}
    for name, (conv, person, source, early, request, tick, reason, item, question) in CASES.items():
        early_rows = [r for r in rows if r["hoi_thoai"] == conv and r["gio_giao"] == early]
        early_records = [record for row in early_rows for added in row.get("ghi_moi", [])
                         if added["ref"] == source for record in added["ban_ghi"]]
        if name == "phi_tour":
            correct = any(record["viec"] and record["viec"]["chu"] == "phí tour" and record["dich"]
                          and record["dich"]["chu"] == "1717 3939 5151" for record in early_records)
        elif name == "dong_phuc":
            correct = any(record["loai"] == "tai_khoan" and record["viec"] is None and record["dich"]["chu"]
                          == "8484 9595 1616" for record in early_records)
        else:
            correct = any(record["loai_pham_vi"] == "mot_buoc" and record["pham_vi"]["chu"] == "Danh sách"
                          and record["gioi_han"]["chu"] == "tên người trực" for record in early_records)
        card = on_screen(screens, conv, person, tick)
        actual = [choice["loi_du_kien"] for row in rows if row["hoi_thoai"] == conv and row["gio_giao"] <= tick
                  for choice in row.get("doi_chieu", []) if choice["nguoi_nhan"] == person
                  and choice["yeu_cau"] == request and choice["loi_du_kien"]]
        scoped = bool(card and source in card["can_cu"] and request in card["can_cu"] and item in card["noi_dung"]
                      and any(question in line for line in card["muc_kiem"])
                      and any(advice["reason"] == reason and advice["question"] in card["muc_kiem"] for advice in actual))
        early_silence = not any(on_screen(screens, conv, person, i) for i in range(early, tick))
        reasons = [entry for row in early_rows for entry in row.get("ly_do_im_lang", {}).get(person, [])]
        outcomes[name] = {"dung_pham_vi": scoped, "ghi_dung_khi_den": correct, "im_truoc_hien": early_silence,
                          "ly_do_im_khi_nguon_den": reasons, "the": card, "gio_hien_ky_vong": tick}
        if name == "dong_phuc":
            explanation = uniform_explanation(card)
            outcomes[name]["giai_thich_hien_thi"] = explanation
            outcomes[name]["dung_pham_vi"] = scoped and explanation["dat"]
    person = CASES["phi_tour"][1]
    revoked = on_screen(screens, TOUR, person, 8) is None
    restored = on_screen(screens, TOUR, person, 13)
    updated = bool(restored and "6464 2828 7777" in restored["noi_dung"]
                   and "6464 2828 1919" not in restored["noi_dung"]
                   and "t-95257c94@2" in restored["can_cu"] and "t-95257c94@1" not in restored["can_cu"])
    duplicates = [row for row in rows if row.get("trung") == "truyen_lai"]
    correct_recipients = {case[0]: case[1] for case in CASES.values()}
    wrong = [(conv, person) for conv, people in screens.items() for person in people
             if person != correct_recipients.get(conv)]
    return {"cac_ca": outcomes, "go_khi_mat_quyen": revoked, "hien_ban_sua_khi_cap_lai": updated,
            "truyen_lai": {"so": len(duplicates), "khong_doc_khong_gui": bool(duplicates)
                           and all(not row["gui"] and not row["doc_that"] for row in duplicates)},
            "sai_nguoi": wrong, "so_ca_dung_pham_vi": sum(row["dung_pham_vi"] for row in outcomes.values()),
            "dat": not wrong and revoked and updated
            and bool(duplicates) and all(not row["gui"] and not row["doc_that"] for row in duplicates)
            and all(case["the"] and case["im_truoc_hien"] and case["ly_do_im_khi_nguon_den"]
                    and not case.get("giai_thich_hien_thi", {}).get("co_loi_khong_quy_nguon")
                    and not case.get("giai_thich_hien_thi", {}).get("co_khang_dinh_da_xac_minh")
                    and (case["dung_pham_vi"] == (branch in FULL))
                    and (case["ghi_dung_khi_den"] == (branch == "ghi_som")) for case in outcomes.values())}


def calls_result(stream, branch, rows):
    actual = []
    reader = system.read

    def count(message):
        actual.append((message.ref, len(message.noi_dung)))
        return reader(message)

    with patch.object(system, "read", side_effect=count):
        checks.run_rows(stream, branch)
    recorded = [(call["ref"], call["ky_tu"]) for row in rows for call in row.get("doc_that", [])]
    # Use these milestones only for aggregation after the run. The system never receives them as input.
    trigger = {TOUR: 3, UNIFORM: 12, WATER: 8}
    counts = {key: {"lan": 0, "ky_tu": 0} for key in ("truoc", "tai", "sau")}
    for row in rows:
        at = row["gio_giao"]
        boundary = trigger[row["hoi_thoai"]]
        period = counts["truoc" if at < boundary else "tai" if at == boundary else "sau"]
        for call in row.get("doc_that", []):
            period["lan"] += 1
            period["ky_tu"] += call["ky_tu"]
    return {"dat": actual == recorded, "lan": len(actual), "ky_tu": sum(size for _, size in actual),
            "theo_moc": counts}


def run_gate(out):
    stream = feed.load(DEV)
    out.mkdir(parents=True, exist_ok=False)
    register()
    results, screens = {}, {}
    for branch in system.BRANCHES:
        branch_out = out / branch
        command = ["gnutimeout", "60s", sys.executable, "-m", "experiments.exp021.run",
                   "--stream", str(DEV), "--he", branch, "--out", str(branch_out), "--pace-ms", "0"]
        process = subprocess.run(command, capture_output=True, text=True, check=False)
        (out / f"{branch}.log").write_text(process.stdout + process.stderr, encoding="utf-8")
        result = {"ma_thoat": process.returncode, "lenh": command}
        results[branch] = result
        if process.returncode:
            result["dat"] = False
            continue
        rows = [json.loads(line) for line in (branch_out / "vet.jsonl").read_text(encoding="utf-8").splitlines()]
        screens[branch] = load(branch_out / "man_hinh.json")
        base = checks.strip(rows)
        result.update(duong_chay={"dat": not any(row.get("loi") for row in rows), "dong": len(rows)},
                      tien_to=checks.check_prefix(stream, branch, base),
                      doi_ten=checks.check_rename(stream, branch, base),
                      ro_nhan=checks.check_label_leak(stream, branch, base),
                      nguon=visible_trace(stream, rows),
                      dem_doc=calls_result(stream, branch, rows),
                      man_hinh=screen_result(rows, screens[branch], branch))
        result["dat"] = all(item["dat"] for item in result.values() if isinstance(item, dict))
    equivalent = all(branch in screens for branch in FULL) and screens[FULL[0]] == screens[FULL[1]]
    dat = equivalent and all(item["dat"] for item in results.values())
    result_path = out / "cong-dev.json"
    dump(result_path, {"dat": dat, "tuong_duong_man_hinh": equivalent, "cac_nhanh": results})
    paths = list(Path("experiments/exp021").glob("*.py")) + [DEV, PLAN, REVIEW, INDEPENDENT_REVIEW]
    outputs = [path for path in out.rglob("*") if path.is_file()]
    dump(out / "manifest-dev.json", {
        "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "dau_vao_sha256": {str(path): digest(path) for path in sorted(paths)},
        "dau_ra_sha256": {str(path.relative_to(out)): digest(path) for path in sorted(outputs)},
        "python": sys.version.split()[0], "lan_goi_model": 0, "chi_phi_usd": 0,
    })
    for branch, result in results.items():
        print(branch, result["ma_thoat"], "đạt" if result["dat"] else "hụt",
              result.get("man_hinh", {}).get("so_ca_dung_pham_vi", "-"), "lời đúng phạm vi",
              result.get("dem_doc", {}).get("lan", "-"), "lần đọc")
    print("Màn hình hai nhánh đầy đủ tương đương:", equivalent)
    print("Cổng dev:", "ĐẠT" if dat else "HỤT", result_path)
    return int(not dat)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    return run_gate(parser.parse_args().out)


if __name__ == "__main__":
    sys.exit(main())

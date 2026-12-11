"""Bốn lớp của mỗi phần tin trong Inspector, mỗi lớp lấy từ một nguồn bằng chứng riêng.

- `ton_tai`: sự thật nền tảng (tin, phiên bản hiện hành, thu hồi).
- `duoc_phep`: lịch sử sự kiện `quyen` của chính phần đó.
- `thuc_nhan`: sự kiện bộ máy thực đã giao cho hệ (`engine.inputs`, sau cổng quyền) cho phần chữ; nhật ký `truy_cap`
  vai Safeguard cho phần tệp. Phép chiếu `chieu-v1/1` không mang tệp nên V1 không nhận tệp qua luồng.
- `xu_ly`: khả năng khai báo của phép chiếu cộng các dòng vết của hệ cho sự kiện đã giao.

Không suy ra lớp sau từ lớp trước: một phần được phép vẫn có thể chưa tới nhịp, một phần đã nhận vẫn có thể lỗi.
"""

from simulator.messaging.protocol import PROJECTION, TEXT_PART

# Khả năng đã khai báo của đầu vào hệ: V1 (và mọi hệ trong Lab) chỉ đọc luồng chữ của phép chiếu.
CAPABILITY = {"chu": "ho_tro", "anh": "chua_ho_tro", "pdf": "chua_ho_tro", "tep": "chua_ho_tro"}
CONTENT = ("tin", "sua")


def _parts(message: dict) -> list[dict]:
    version = message["ban"][-1]
    return version.get("phan") or [{"ma": TEXT_PART, "loai": "chu", "noi_dung": version["noi_dung"]}]


def _allowed(message: dict, code: str) -> bool:
    if "quyen_phan" in message:
        return message["quyen_phan"].get(code, True)
    return message["doc_duoc"]


def _history(message: dict, code: str) -> list[dict]:
    return [{"nhip": q["nhip"], "doc_duoc": q["doc_duoc"], "id": q["id"], "nguoi": q.get("nguoi")}
            for q in message["quyen"] if q.get("phan", TEXT_PART) == code]


def _existence(message: dict, code: str) -> dict:
    if message["thu_hoi"]:
        return {"ma": "da_thu_hoi", "nhip": message["thu_hoi"]["nhip"]}
    if any(p["ma"] == code for p in _parts(message)):
        return {"ma": "co", "ban": message["ban"][-1]["ban"]}
    return {"ma": "ban_cu"}


def _permission(message: dict, code: str) -> dict:
    history = _history(message, code)
    if message["thu_hoi"]:
        return {"ma": "tin_da_thu_hoi", "lich_su": history}
    return {"ma": "duoc" if _allowed(message, code) else "bi_che", "lich_su": history}


def _text_receipt(engine, tin: str) -> tuple[dict, list[int]]:
    produced = [e for e in engine.events if e.get("tin") == tin]
    pending = [e["id"] for e in produced if e["gio_giao"] >= engine.next_tick]
    delivered = [(i, e) for i, e in enumerate(engine.inputs) if e is not None and e.get("tin") == tin]
    content = [(i, e) for i, e in delivered if e["loai"] in CONTENT]
    rows = [i for i, _ in delivered]
    if not content:
        code = "chua_toi_nhip" if any(e["loai"] in CONTENT for e in produced) else "khong_giao"
        return {"ma": code, "dang_cho": pending, "su_kien_v1": [e["id"] for e in produced]}, rows
    index, last = content[-1]
    after = [f"{e['loai']}:{str(e.get('doc_duoc')).lower()}" if e["loai"] == "quyen" else e["loai"]
             for i, e in delivered if i > index]
    out = {"ma": "nhan_ban_che" if "an_noi_dung" in last else "nhan_nguyen_van", "su_kien": last["id"],
           "ban_v1": last.get("ban"), "nhip": last["gio_giao"], "cap_lai": bool(last.get("cap_lai")),
           "sau_do": after, "dang_cho": pending}
    if "an_noi_dung" in last:
        out["ly_do"] = last["an_noi_dung"]
    return out, rows


def _text_processing(engine, rows: list[int], tin: str) -> dict:
    if not rows:
        return {"ma": "khong_co_dau_vao", "kha_nang": CAPABILITY["chu"]}
    row = engine.rows[rows[-1]]
    if "loi" in row:
        code = "loi"
    elif row.get("trung") and not row.get("quyet_dinh"):
        code = "bo_qua_trung"
    elif "an_noi_dung" in row:
        code = "xu_ly_ban_che"
    else:
        code = "da_xu_ly"
    latest = engine.rows[-1] if engine.rows else {}
    cited = sorted({c["tin"] for c in latest.get("ung_vien", []) if str(c.get("tin", "")).startswith(f"{tin}@")})
    return {"ma": code, "kha_nang": CAPABILITY["chu"], "dong_vet": rows, "dong_cuoi": rows[-1],
            "loi": row.get("loi"), "trong_ung_vien_moi_nhat": cited}


def _file_receipt(log: list[dict], tin: str, code: str) -> dict:
    reads = [a for a in log if a["vai"] == "safeguard" and a["tin"] == tin and a["phan"] == code]
    by_source = {}
    for a in reads:
        bucket = by_source.setdefault(a["nguon"], {"cho_phep": 0, "bi_chan": 0})
        bucket["cho_phep" if a["ket_qua"] == "cho_phep" else "bi_chan"] += 1
    system_reads = by_source.get("he", {}).get("cho_phep", 0)
    return {"ma": "nhan_nguyen_van" if system_reads else "khong_giao", "phep_chieu": PROJECTION,
            "ghi_chu": "Phép chiếu chỉ mang chữ; hệ không nhận tên hay byte tệp qua luồng.",
            "truy_cap_vai_safeguard": by_source}


def four_layers(session) -> dict:
    """tin -> {ban_v1, phan: [{ma, loai, dang, ten, ton_tai, duoc_phep, thuc_nhan, xu_ly}]}."""
    engine = session.engine
    log = session.access_log() if session.rich else []
    version_map = session.projection.version_map if session.rich else {}
    out = {}
    for tin, message in session.messages().items():
        if not message["ban"]:
            continue
        parts = []
        text_receipt = text_processing = None
        codes = [p for p in _parts(message)]
        seen = {p["ma"] for p in codes}
        for q in message["quyen"]:              # phần cũ vẫn có lịch sử quyền (vd. chú thích đã bỏ)
            code = q.get("phan", TEXT_PART)
            if code not in seen:
                seen.add(code)
                codes.append({"ma": code, "loai": "chu" if code == TEXT_PART else "tep"})
        for part in codes:
            code = part["ma"]
            shape = "chu" if part["loai"] == "chu" else part.get("dang", "tep")
            item = {"ma": code, "loai": part["loai"], "dang": shape, "ten": part.get("ten"),
                    "kich_thuoc": part.get("kich_thuoc"), "ton_tai": _existence(message, code),
                    "duoc_phep": _permission(message, code)}
            if part["loai"] == "chu":
                if text_receipt is None:
                    text_receipt, rows = _text_receipt(engine, tin)
                    text_processing = _text_processing(engine, rows, tin)
                item["thuc_nhan"], item["xu_ly"] = text_receipt, text_processing
            else:
                item["thuc_nhan"] = _file_receipt(log, tin, code)
                item["xu_ly"] = {"ma": "chua_ho_tro", "kha_nang": CAPABILITY.get(shape, "chua_ho_tro")}
            parts.append(item)
        out[tin] = {"ban_v1": {str(b): version_map.get((tin, b)) for b in (v["ban"] for v in message["ban"])}
                    if session.rich else None, "phan": parts}
    return out

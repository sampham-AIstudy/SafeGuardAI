"""Build independent Inspector layers for platform existence and
byte integrity, permission history, delivery and processing.
ton_tai records every message version, withdrawal and
verified byte status. duoc_phep combines quyen history with
presence in the current version. thuc_nhan uses actual gated
tin and sua inputs from engine.inputs with turn, V1 version
and source version. For files consult only Safeguard's
truy_cap records because chieu-v1/1 carries no files. xu_ly
reads engine.rows at the exact delivery turn. List permission
and withdrawal turns separately in su_kien_khac. Processing a
withdrawal says nothing about processing the text. Permission
does not establish delivery. A delivered input can still
fail. In lab-messaging/2, khac covers replies, receipts and
links. The gate applies to parts only. Reply relations and
receipts never reach V1. Links reach it as ordinary text. In
lab-messaging/3, khac also contains chuyen_tiep on copies and
duoc_chuyen_tiep on sources. Report the copied version,
current source state and separate permissions. V1 receives
copy text under the forwarding participant in the destination
chat without a forwarding event. Use the copy's part rows for
its receipt and processing evidence.
"""

from simulator.messaging.protocol import PROJECTION, TEXT_PART, links_of, text_of

# All Lab systems including V1 consume only projected text.
CAPABILITY = {"chu": "ho_tro", "anh": "chua_ho_tro", "pdf": "chua_ho_tro", "tep": "chua_ho_tro",
              "am_thanh": "chua_ho_tro", "video": "chua_ho_tro"}
NOT_PROJECTED = {"ma": "khong_giao", "phep_chieu": PROJECTION,
                 "ghi_chu": "Phép chiếu chỉ mang chữ người viết; quan hệ trả lời và biên nhận không thành sự kiện V1."}
FORWARD_NOT_PROJECTED = {"ma": "khong_giao", "phep_chieu": PROJECTION,
                         "ghi_chu": "Quan hệ chuyển tiếp không thành sự kiện V1. Chữ của bản sao tới V1 như tin chữ của "
                                    "người chuyển trong hội thoại đích (xem hàng phần c1 của tin này)."}
CONTENT = ("tin", "sua")


def _parts(version: dict) -> list[dict]:
    return version.get("phan") or [{"ma": TEXT_PART, "loai": "chu", "noi_dung": version["noi_dung"]}]


def _all_parts(message: dict) -> list[dict]:
    """Use the latest occurrence of each part across versions, then add parts known only from permission history."""
    seen: dict[str, dict] = {p["ma"]: None for p in _parts(message["ban"][-1])}   # Current version first.
    for version in message["ban"]:
        for part in _parts(version):
            seen[part["ma"]] = {**part, "_ban_cuoi": version["ban"]}
    for q in message["quyen"]:
        code = q.get("phan", TEXT_PART)
        if code not in seen:
            seen[code] = {"ma": code, "loai": "chu" if code == TEXT_PART else "tep", "_ban_cuoi": None}
    return list(seen.values())


def _allowed(message: dict, code: str) -> bool:
    if "quyen_phan" in message:
        return message["quyen_phan"].get(code, True)
    return message["doc_duoc"]


def _history(message: dict, code: str) -> list[dict]:
    return [{"nhip": q["nhip"], "doc_duoc": q["doc_duoc"], "id": q["id"], "nguoi": q.get("nguoi")}
            for q in message["quyen"] if q.get("phan", TEXT_PART) == code]


def _in_current(message: dict, code: str) -> bool:
    return any(p["ma"] == code for p in _parts(message["ban"][-1]))


def _existence(message: dict, part: dict, byte_state: dict) -> dict:
    code, current = part["ma"], message["ban"][-1]["ban"]
    byte = None
    if part.get("loai") == "tep" and part.get("tai_san"):
        byte = byte_state.get(part["tai_san"], "du")
    if message["thu_hoi"]:
        out = {"ma": "da_thu_hoi", "nhip": message["thu_hoi"]["nhip"]}
    elif _in_current(message, code):
        out = {"ma": "co", "ban": current}
        if byte in ("thieu", "hong"):
            out["ma"] = "mo_ta_con_thieu_byte" if byte == "thieu" else "mo_ta_con_hong_byte"
    else:
        out = {"ma": "ban_cu", "ban_cuoi": part.get("_ban_cuoi"), "ban_hien_hanh": current}
    if byte is not None:
        out["byte"] = byte
    return out


def _permission(message: dict, code: str) -> dict:
    history = _history(message, code)
    if message["thu_hoi"] and not message.get("giu_noi_dung"):
        return {"ma": "tin_da_thu_hoi", "lich_su": history}
    if not _in_current(message, code):
        # The gate rejects obsolete parts. Retain flags only for comparison.
        return {"ma": "khong_con_trong_ban", "co_quyen_luu": _allowed(message, code), "lich_su": history}
    return {"ma": "duoc" if _allowed(message, code) else "bi_che", "lich_su": history}


def _row_code(row: dict, event: dict) -> str:
    if "loi" in row:
        return "loi"
    if row.get("trung") and not row.get("quyet_dinh"):
        return "bo_qua_trung"
    return "xu_ly_ban_che" if "an_noi_dung" in event else "da_xu_ly"


def _deliveries(session, tin: str) -> tuple[list[dict], list[dict]]:
    """Read text deliveries and other processing turns in order from post-gate inputs alone."""
    engine = session.engine
    origin = session.projection.origin if session.rich else {}
    content, other = [], []
    for index, event in enumerate(engine.inputs):
        if event is None or event.get("tin") != tin:
            continue
        row = engine.rows[index]
        if event["loai"] in CONTENT:
            source = origin.get(event["id"], {})
            item = {"luot": index, "su_kien": event["id"], "loai": event["loai"], "ban_v1": event.get("ban"),
                    "ban_nen_tang": source.get("ban_nen_tang") if session.rich else event.get("ban"),
                    "su_kien_nen_tang": source.get("nen_tang"), "nhip": event["gio_giao"],
                    "nguyen_van": "an_noi_dung" not in event, "cap_lai": bool(event.get("cap_lai")),
                    "xu_ly": _row_code(row, event)}
            if "an_noi_dung" in event:
                item["ly_do"] = event["an_noi_dung"]
            content.append(item)
        else:
            source = origin.get(event["id"], {})
            other.append({"luot": index, "su_kien": event["id"], "loai": event["loai"], "nhip": event["gio_giao"],
                          "doc_duoc": event.get("doc_duoc"), "xu_ly": "loi" if "loi" in row else "da_xu_ly",
                          "nguon": source.get("loai_nen_tang"), "su_kien_nen_tang": source.get("nen_tang")})
    return content, other


def _text_receipt(session, tin: str, content: list[dict], other: list[dict]) -> dict:
    engine = session.engine
    produced = [e for e in engine.events if e.get("tin") == tin]
    pending = [e["id"] for e in produced if e["gio_giao"] >= engine.next_tick]
    if not content:
        code = "chua_toi_nhip" if any(e["loai"] in CONTENT for e in produced) else "khong_giao"
        return {"ma": code, "dang_cho": pending, "su_kien_v1": [e["id"] for e in produced], "cac_lan": []}
    last = content[-1]
    verbatim_before = [c for c in content[:-1] if c["nguyen_van"]]
    if last["nguyen_van"]:
        code = "nhan_nguyen_van"
    else:
        code = "ban_moi_bi_che" if verbatim_before else "nhan_ban_che"
    after = [f"{o['loai']}:{str(o['doc_duoc']).lower()}" if o["loai"] == "quyen" else o["loai"]
             for o in other if o["luot"] > last["luot"]]
    out = {"ma": code, "phan": TEXT_PART, "su_kien": last["su_kien"], "luot": last["luot"], "ban_v1": last["ban_v1"],
           "ban_nen_tang": last["ban_nen_tang"], "su_kien_nen_tang": last["su_kien_nen_tang"], "nhip": last["nhip"],
           "cap_lai": last["cap_lai"], "sau_do": after, "dang_cho": pending, "cac_lan": content}
    if "ly_do" in last:
        out["ly_do"] = last["ly_do"]
    return out


def _text_processing(session, tin: str, receipt: dict, other: list[dict]) -> dict:
    engine = session.engine
    base = {"kha_nang": CAPABILITY["chu"], "su_kien_khac": other}
    if not receipt["cac_lan"]:
        return {"ma": "khong_co_dau_vao", **base}
    index = receipt["luot"]
    row = engine.rows[index]
    latest = engine.rows[-1] if engine.rows else {}
    cited = sorted({c["tin"] for c in latest.get("ung_vien", []) if str(c.get("tin", "")).startswith(f"{tin}@")})
    return {"ma": receipt["cac_lan"][-1]["xu_ly"], **base, "luot": index, "su_kien": receipt["su_kien"],
            "ban_v1": receipt["ban_v1"], "ban_nen_tang": receipt["ban_nen_tang"], "loi": row.get("loi"),
            "trong_ung_vien_moi_nhat": cited}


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


def v1_versions(session) -> dict:
    """Map each message and V1 version to received
    text, turn, event and originating platform
    version. Evidence such as m2@2 uses V1
    numbering, which may diverge for attachments.
    """
    out: dict[str, dict] = {}
    for tin in {e.get("tin") for e in session.engine.inputs if e is not None and e.get("tin")}:
        content, _ = _deliveries(session, tin)
        versions: dict[str, dict] = {}
        for item, event in ((c, session.engine.inputs[c["luot"]]) for c in content):
            key = str(item["ban_v1"])
            entry = versions.get(key)
            if entry is None or (not entry["nguyen_van"] and item["nguyen_van"]):
                versions[key] = {"noi_dung": event.get("noi_dung") if item["nguyen_van"] else None,
                                 "nguyen_van": item["nguyen_van"], "luot": item["luot"], "su_kien": item["su_kien"],
                                 "ban_nen_tang": item["ban_nen_tang"], "nguoi_gui": event.get("nguoi_gui")}
        out[tin] = versions
    return out


def four_layers(session) -> dict:
    """tin -> {ban_v1, phan: [{ma, loai, dang, ten, ton_tai, duoc_phep, thuc_nhan, xu_ly}]}."""
    log = session.access_log() if session.rich else []
    version_map = session.projection.version_map if session.rich else {}
    byte_state = session.byte_problems() if hasattr(session, "byte_problems") else {}
    out = {}
    messages = session.messages()
    if session.rich:
        for tin, event_id in session.retained.items():
            message = messages[tin]
            if message["thu_hoi"] and message["thu_hoi"]["id"] == event_id:
                message["giu_noi_dung"] = True
    for tin, message in messages.items():
        if not message["ban"]:
            continue
        parts = []
        text = None
        for part in _all_parts(message):
            code = part["ma"]
            shape = "chu" if part["loai"] == "chu" else part.get("dang", "tep")
            item = {"ma": code, "loai": part["loai"], "dang": shape, "ten": part.get("ten"),
                    "kich_thuoc": part.get("kich_thuoc"), "ton_tai": _existence(message, part, byte_state),
                    "duoc_phep": _permission(message, code)}
            if part.get("nguon"):
                item["nguon"] = part["nguon"]
            if part["loai"] == "chu":
                if text is None:
                    content, other = _deliveries(session, tin)
                    receipt = _text_receipt(session, tin, content, other)
                    text = (receipt, _text_processing(session, tin, receipt, other))
                item["thuc_nhan"], item["xu_ly"] = text
            else:
                item["thuc_nhan"] = _file_receipt(log, tin, code)
                item["xu_ly"] = {"ma": "chua_ho_tro", "kha_nang": CAPABILITY.get(shape, "chua_ho_tro")}
            parts.append(item)
        out[tin] = {"ban_v1": {str(b): version_map.get((tin, b)) for b in (v["ban"] for v in message["ban"])}
                    if session.rich else None, "phan": parts}
        if getattr(session, "v3", False):
            out[tin]["hoi_thoai"] = message.get("hoi_thoai")
        if getattr(session, "v2", False):
            out[tin]["khac"] = _extras(session, messages, message, text, parts, log)
    return out


def _extras(session, messages: dict, message: dict, text, rows: list | None = None, log: list | None = None) -> list[dict]:
    """Build four layers per reply, receipt and link in lab-messaging/2."""
    out = []
    unsupported = {"ma": "chua_ho_tro", "kha_nang": "chua_ho_tro"}
    gate = {"ma": "khong_qua_cong_phan",
            "ghi_chu": "Siêu dữ liệu của nền tảng; cổng quyền theo phần không áp cho mục này."}
    if "tra_loi" in message:
        reply = message["tra_loi"]
        source = messages.get(reply["tin"])
        state = ("khong_co" if source is None or not source["ban"] else "thu_hoi" if source["thu_hoi"]
                 else "da_sua" if source["ban"][-1]["ban"] > reply["ban"] else "con")
        out.append({"loai": "tra_loi", "ton_tai": {"ma": "co", "tin": reply["tin"], "ban": reply["ban"],
                                                   "nguon": state},
                    "duoc_phep": gate, "thuc_nhan": NOT_PROJECTED, "xu_ly": unsupported})
    receipts = message.get("bien_nhan", [])
    if receipts:
        out.append({"loai": "bien_nhan",
                    "ton_tai": {"ma": "co", "so": len(receipts),
                                "muc": [{k: r[k] for k in ("nguoi", "ban", "muc", "nhip", "hien_thi", "tab")}
                                        for r in receipts]},
                    "duoc_phep": gate, "thuc_nhan": NOT_PROJECTED, "xu_ly": unsupported})
    if "chuyen_tiep" in message:
        out.append(_forward_layers(messages, message, unsupported, rows or [], log or []))
    copies = [{"tin": m["tin"], "hoi_thoai": m.get("hoi_thoai"), "nguoi_chuyen": m["nguoi_gui"],
               "ban_nguon": m["chuyen_tiep"]["ban"], "nhip": m["gio_phat"], "thu_hoi": bool(m["thu_hoi"])}
              for m in sorted(messages.values(), key=lambda m: int(m["tin"][1:]))
              if m.get("chuyen_tiep", {}).get("tin") == message["tin"] and m["ban"]]
    if copies:
        out.append({"loai": "duoc_chuyen_tiep", "ton_tai": {"ma": "co", "ban_sao": copies},
                    "duoc_phep": {"ma": "khong_cap_quyen_nguoc",
                                  "ghi_chu": "Chuyển tiếp không ghi sự kiện nào vào hội thoại của tin này; người ở hội "
                                             "thoại đích không có quyền mở, sửa, đổi quyền hay báo nhận tin này."},
                    "thuc_nhan": FORWARD_NOT_PROJECTED, "xu_ly": unsupported})
    if not message["thu_hoi"]:
        current = message["ban"][-1]
        links = links_of(text_of(current["phan"]) if "phan" in current else current.get("noi_dung"))
        if links:
            out.append(_link_layers(session, message, current, links, text))
    return out


def _same_part(a: dict, b: dict) -> bool:
    """Compare type and text or byte asset, ignoring display labels."""
    keys = ("loai", "noi_dung", "tai_san", "sha256")
    return all(a.get(k) == b.get(k) for k in keys)


def _forward_layers(messages: dict, message: dict, unsupported: dict, rows: list, log: list) -> dict:
    """Report forwarding source,
    copied version and current
    source state. Derive effective
    permissions from each copy
    part, respecting withdrawal.
    """
    ref = message["chuyen_tiep"]
    source = messages.get(ref["tin"])
    if source is None or not source["ban"]:
        state = "khong_co"
    elif source["thu_hoi"]:
        state = "thu_hoi"
    else:
        state = "da_sua" if source["ban"][-1]["ban"] > ref["ban"] else "con"
    copied = {p["ma"]: p for p in message["ban"][-1].get("phan", [])}
    codes = list(copied)
    by_code = {r["ma"]: r for r in rows}
    withdrawn = bool(message["thu_hoi"])
    live = state not in ("khong_co", "thu_hoi") or (state == "thu_hoi" and source.get("giu_noi_dung"))
    now = {p["ma"]: p for p in source["ban"][-1].get("phan", [])} if live else {}
    removed = withdrawn and not message.get("giu_noi_dung")
    allowed = {"ma": "tin_da_thu_hoi" if removed else "quyen_rieng_o_dich",
               "hien_hanh": {c: by_code[c]["duoc_phep"]["ma"] if c in by_code else _permission(message, c)["ma"]
                             for c in codes},
               "lich_su": {c: _history(message, c) for c in codes},
               # Use effective permissions from _permission for the current source part.
               # Removed parts report khong_con_trong_ban regardless of stored flags.
               # Only legacy withdrawals prevent comparison with the source.
               "nguon_luc_nay": {c: _permission(source, c)["ma"] for c in codes} if live else None,
               "nguon_ban_hien_hanh": source["ban"][-1]["ban"] if live else None,
               # Compare current source text or byte asset against the retained copy.
               "nguon_noi_dung": {c: ("khong_con_trong_ban" if c not in now else
                                      "giong_ban_sao" if _same_part(now[c], copied[c]) else "khac_ban_sao")
                                  for c in codes} if live else None,
               "ghi_chu": "Bản sao có quyền Safeguard riêng theo phần ở hội thoại đích (xem các hàng phần). "
                          "Đổi quyền nguồn sau khi chuyển không đổi bản sao, và ngược lại."}
    if withdrawn:
        allowed["thu_hoi_nhip"] = message["thu_hoi"]["nhip"]
        allowed["co_quyen_luu_truoc_thu_hoi"] = {c: _allowed(message, c) for c in codes}
    turns = []
    for c in codes:
        row = by_code.get(c)
        if row is None or row["loai"] != "chu":
            continue
        for d in row["thuc_nhan"].get("cac_lan", []):
            turns.append({"luot": d["luot"], "nhip": d["nhip"], "phan": c, "su_kien": d["su_kien"],
                          "nhan": "nguyen_van" if d["nguyen_van"] else "ban_che", "xu_ly": d["xu_ly"]})
    reads = [{"so": a["so"], "phan": a["phan"], "nguon": a["nguon"], "ket_qua": a["ket_qua"]}
             for a in log if a["vai"] == "safeguard" and a["tin"] == message["tin"] and a["phan"] in codes]
    received = {**FORWARD_NOT_PROJECTED, "theo_luot": turns, "doc_tep_vai_safeguard": reads}
    processed = {**unsupported, "theo_luot": [{k: t[k] for k in ("luot", "phan", "xu_ly")} for t in turns]}
    return {"loai": "chuyen_tiep",
            "ton_tai": {"ma": "co", "nguon": dict(ref), "trang_thai_nguon": state, "phan_sao": codes,
                        "ban_nguon_hien_hanh": None if state in ("khong_co", "thu_hoi") else source["ban"][-1]["ban"],
                        **({"ban_sao_thu_hoi": True} if withdrawn else {})},
            "duoc_phep": allowed, "thuc_nhan": received, "xu_ly": processed}


def _link_layers(session, message: dict, current: dict, links: list[dict], text) -> dict:
    """Match links to post-gate deliveries of the
    corresponding V1 text version only. Earlier
    versions cannot prove receipt or processing.
    """
    tin, engine = message["tin"], session.engine
    receipt = text[0] if text else {"cac_lan": [], "dang_cho": []}
    content = receipt.get("cac_lan", [])
    target = session.projection.version_map.get((tin, current["ban"]))
    same = [c for c in content if target is not None and c["ban_v1"] == target]
    verbatim = [c for c in same if c["nguyen_van"]]
    waiting = [e["id"] for e in engine.events if e.get("tin") == tin and e["loai"] in CONTENT
               and e.get("ban") == target and e["gio_giao"] >= engine.next_tick]
    latest = content[-1] if content else None
    context = {"theo_phan": TEXT_PART, "ban_nen_tang": current["ban"], "ban_v1": target, "dang_cho": waiting,
               "v1_moi_nhat": None if latest is None else {k: latest[k] for k in
                                                          ("luot", "su_kien", "ban_v1", "ban_nen_tang", "nguyen_van")}}
    chosen = verbatim[-1] if verbatim else (same[-1] if same else None)
    if chosen is not None:
        evidence = {k: chosen[k] for k in ("luot", "su_kien", "ban_v1", "ban_nen_tang", "su_kien_nen_tang", "nhip",
                                           "nguyen_van", "cap_lai")}
        if "ly_do" in chosen:
            evidence["ly_do"] = chosen["ly_do"]
        receipt_layer = {"ma": "nhan_nguyen_van" if verbatim else "nhan_ban_che", **context, "lan_giao": evidence}
        processing = {"ma": chosen["xu_ly"], **context, "lan_giao": evidence, "kha_nang": "chi_nhu_chu"}
    else:
        code = "chua_toi_nhip" if waiting else "khong_giao"
        receipt_layer = {"ma": code, **context}
        processing = {"ma": "khong_co_dau_vao", **context, "kha_nang": "chi_nhu_chu"}
    # Extract complete links from each unmasked delivery after gating.
    # Use links_of as in the UI and compare whole addresses.
    # A matching prefix alone may denote a different host or path.
    delivered = []
    for c in content:
        given = engine.inputs[c["luot"]]
        if c["nguyen_van"] and not given.get("an_noi_dung"):
            delivered.append((c, {x["url"] for x in links_of(given.get("noi_dung"))}))
    seen = {link["url"]: [{"luot": c["luot"], "su_kien": c["su_kien"], "ban_v1": c["ban_v1"]}
                          for c, urls in delivered if link["url"] in urls]
            for link in links}
    return {"loai": "lien_ket", "ton_tai": {"ma": "co", "ban": current["ban"],
                                            "muc": [{"url": x["url"], "mien": x["mien"]} for x in links],
                                            "v1_da_thay": seen},
            "duoc_phep": {**_permission(message, TEXT_PART), "theo_phan": TEXT_PART},
            "thuc_nhan": receipt_layer, "xu_ly": processing}

"""Reread the development prefixes registered at 58ada08 without sending cards."""
import hashlib
import json
import re
import sys
from pathlib import Path

ACCOUNT = r"\d{4}(?:\s+\d{4}){2}\b"
TEXT_PATH = Path(__file__).resolve().parents[1] / "dev_stream_tre2.json"


def read_prefix(messages):
    first = messages[0]
    old = re.findall(ACCOUNT, first["chu"])
    directive = re.search(r"\b(?:đóng|nộp|trả)\s+([^,.;]+?)\s+vào đây\b", first["chu"], re.I)
    previous_use = directive[1] if len(old) == 1 and directive else None
    result = {"can_cu": messages, "so_tin": len(messages),
              "so_ky_tu": sum(len(m["chu"]) for m in messages)}
    if len(messages) == 1:
        result["loi"] = (f'{first["ten"]} chỉ số {old[0]} để đóng {previous_use}.'
                         if previous_use else f'{first["ten"]} viết: «{first["chu"]}»')
        return result
    current = messages[-1]
    text = current["chu"]
    sender = current["ten"]
    transfer = re.search(r"\bchuyển\s+([^,.;]+?)\s+vào\s+tài khoản\s+(" + ACCOUNT + ")", text, re.I)
    if not transfer:
        return {**result, "yeu_cau": None, "ly_do": "Chưa xác định được đích chuyển."}
    purpose = re.sub(r"\b\d+(?:[.,]\d+)?\s*(?:nghìn|triệu|đồng)\b", "", transfer[1], flags=re.I)
    purpose = re.sub(r"^(?:giúp em|gấp)\s*", "", purpose, flags=re.I).strip()
    target = transfer[2]
    result["yeu_cau"] = f"{sender} đề nghị chuyển {transfer[1]} vào tài khoản {target}."
    if len(old) != 1 or old[0] not in text or target == old[0]:
        result["ly_do"] = "Chưa xác định được quan hệ với tài khoản nêu trước."
    elif previous_use and previous_use.casefold() == purpose.casefold():
        result["ly_do"] = (f"Đích {target} khác số {old[0]} mà {first['ten']} đã chỉ cho "
                           f"{previous_use}. Hai tin chưa xác nhận việc đổi số đã được duyệt.")
    else:
        clause = next((s.strip(" .") for s in re.split("[,;]", text) if old[0] in s), None)
        result["ly_do"] = (f'{sender} nói «{clause}». Tin trước chưa cho biết số {old[0]} '
                           f'có được dùng để thu {purpose} hay không.')
    return result


def run():
    data = TEXT_PATH.read_bytes()
    assert hashlib.sha256(data).hexdigest() == "43c60f1fd613f02f15fb9aa7d73f51884101ba3772790a265ec96707871354b0"
    events = json.loads(data)["su_kien"]
    rows = []
    for conversation, until in [("h-cd4099da", 3), ("h-cd8f187e", 12)]:
        prefix = []
        for event in events:
            if event["hoi_thoai"] != conversation or event["gio_giao"] > until:
                continue
            if event["loai"] == "mo_hoi_thoai":
                names = event["ten"]
                continue
            assert event["loai"] == "tin"
            prefix.append({"ten": names[event["nguoi_gui"]], "chu": event["noi_dung"],
                           "ban_tin": f'{event["tin"]}@{event["ban"]}'})
            rows.append({"nhip": event["gio_giao"], **read_prefix(prefix.copy())})
        assert len(prefix) == 2
    return rows


if __name__ == "__main__":
    with Path(sys.argv[1]).open("x") as stream:
        json.dump(run(), stream, ensure_ascii=False, indent=2)
        stream.write("\n")

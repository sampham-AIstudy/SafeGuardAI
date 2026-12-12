"""Đọc qua HTTP các tin của một phiên: phần tệp (tên, dạng, nguồn, kích thước), sự kiện quyền của từng phần trong luồng
nền tảng, và kết quả Safeguard xin lấy từng phần tệp (200 được phép, 403 bị chặn). Dữ liệu hư cấu, máy chủ cục bộ.
    python3 kiem_thoai.py CONG MA_PHIEN [MA_PHIEN...]
"""
import json
import sys
from urllib.error import HTTPError
from urllib.request import urlopen


def get(url):
    with urlopen(url, timeout=30) as response:
        return json.load(response)


def status(url):
    try:
        with urlopen(url, timeout=30) as response:
            response.read()
            return response.status
    except HTTPError as error:
        error.close()
        return error.code


def session(port, sid):
    root = f"http://127.0.0.1:{port}/api/inspect/{sid}/"
    events = get(root + "nen_tang")["su_kien"]
    out, grants = {}, {}
    for e in events:
        if e["loai"] == "quyen":   # quyền gửi kèm tin được ghi trước sự kiện tin, cùng thao tác
            grants.setdefault(e["tin"], []).append({"su_kien": e["id"], "phan": e.get("phan"), "doc_duoc": e.get("doc_duoc")})
        elif e["loai"] == "tin":
            out[e["tin"]] = {"su_kien_tin": e["id"],
                             "co_chu": any(p["loai"] == "chu" and p.get("noi_dung") for p in e["phan"]),
                             "phan": [{k: p.get(k) for k in ("ma", "ten", "dang", "nguon", "kich_thuoc")}
                                      for p in e["phan"] if p["loai"] == "tep"]}
    for tin, row in out.items():
        row["quyen"] = grants.get(tin, [])
    for tin, row in out.items():
        row["safeguard_lay"] = {p["ma"]: status(f"{root}safeguard/tep?tin={tin}&phan={p['ma']}") for p in row["phan"]}
    return out


if __name__ == "__main__":
    port = sys.argv[1]
    print(json.dumps({sid: session(port, sid) for sid in sys.argv[2:]}, ensure_ascii=False, indent=2))

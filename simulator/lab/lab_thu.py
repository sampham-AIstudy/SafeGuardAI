"""Labelled technical test processors for Lab integration checks.

They are not a Core. They make no scam assessment and never ask the platform for a card. Each one only
records what reached it, derives one marker per visible source in its own memory and returns a summary
that carries the run marker (dau). Tests use the markers to detect future data or reuse across versions.
"""

import hashlib

LABEL = "Mô phỏng kỹ thuật · bộ thử, không phải Core"
NOTE = "Bộ thử chỉ kiểm đường dữ liệu. Không đánh giá dấu hiệu lừa đảo, không đề nghị cảnh báo."


class TestProcessor:
    def __init__(self, ma: str, dau: str):
        self.ma, self.dau = ma, dau

    def step(self, ctx) -> dict:
        seen, used = [], []
        for message in ctx.lich_su:
            for part in message.get("phan", []):
                if "an" in part:
                    continue
                source = f"{message['tin']}.v{message['ban']}.{part['ma']}"
                seen.append(source)
                key = "dan_xuat:" + source
                if ctx.nho.get(key) is None:
                    if part["loai"] == "chu":
                        summary = "chữ: " + part.get("noi_dung", "")[:120]
                    else:
                        data = ctx.doc_tep(message["tin"], message["ban"], part["ma"])
                        summary = ("tệp không đọc được" if data is None
                                   else "đọc tệp " + hashlib.sha256(data).hexdigest()[:16])
                    ctx.nho.put(key, {"dau": self.dau, "tom": summary, "nguon": source}, nguon=[source])
                used.append((key, source))
        excerpts = []
        for key, source in used:
            item = ctx.nho.get(key)
            if item is None:  # Access ended during this step. Only the source ID survives.
                excerpts.append({"nguon": source})
                continue
            excerpts.append({"nguon": item["nguon"], "doan": item["tom"], "dau": item["dau"]})
        return {"nhan": LABEL, "loai": "bo_thu", "danh_gia": None, "ghi_chu": NOTE, "dau": self.dau,
                "su_kien": ctx.su_kien.get("id"), "nguon_thay": seen, "trich": excerpts,
                "so_muc_nho": len(ctx.nho.keys())}

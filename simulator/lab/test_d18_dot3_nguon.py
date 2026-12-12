"""Hồi quy lỗi còn lại của D18 đợt 3 tại `79c3da5` (evaluation/messaging/d18-79c3da5/README.md).

Hàng “chuyển tiếp (bản sao)” trong Inspector ghi “nguồn lúc này” theo trạng thái có mặt và quyền **hiệu lực** của từng
phần trong bản nguồn hiện hành, đúng như hàng phần của chính tin nguồn: chú thích đã bỏ khỏi nguồn là “không còn trong
bản”, không phải cờ quyền còn lưu (“c1 được”). Thêm lại chú thích với nội dung mới thì ghi quyền hiệu lực và “nội dung
khác bản sao”. Nội dung, quyền và lịch sử theo lượt của bản sao giữ riêng. Đi qua máy chủ HTTP thật; chữ Inspector chạy
đúng `static/inspect-core.js` bằng Node; kiểm cả sau khi mở lại SQLite và phát lại.

    python3 -m unittest -v simulator.lab.test_d18_dot3_nguon
"""

import json
import subprocess
import unittest

from simulator.lab.layers import four_layers
from simulator.lab.session import Session, Store
from simulator.lab.test_d18_dot3 import H1, H2, HERE, NODE, TEXT, Base, b64

NEW_TEXT = "Chú thích mới hư cấu cho hóa đơn hội sách"

EVIDENCE_JS = r"""
const fs = require("node:fs"), path = require("node:path"), vm = require("node:vm");
const c = vm.createContext({ URL });
for (const n of ["common.js", "inspect-core.js"]) vm.runInContext(fs.readFileSync(path.join(process.argv[1], n), "utf8"), c, { filename: n });
const I = vm.runInContext("({ forwardEvidence })", c);
const row = JSON.parse(fs.readFileSync(0, "utf8"));
process.stdout.write(JSON.stringify(I.forwardEvidence("duoc_phep", row.duoc_phep, row, (id) => id)));
"""


def evidence(row):
    """Câu “Được phép” Inspector viết cho hàng chuyển tiếp."""
    done = subprocess.run([NODE, "-e", EVIDENCE_JS, str(HERE / "static")], input=json.dumps(row),
                          capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise AssertionError(done.stderr)
    return json.loads(done.stdout)


def source_clause(text):
    """Đoạn “nguồn lúc này …” của câu Được phép (tới dấu · kế tiếp)."""
    start = text.find(" · nguồn")
    end = text.find(" · ", start + 3)
    return text[start:end if end > 0 else text.find(". ", start)]


class SourcePartAfterEdit(Base):
    def forward_row(self, copy_tin, layers=None):
        layers = layers or self.ok(f"{self.insp}/trang_thai")["bon_lop"]
        row = next(r for r in layers[copy_tin]["khac"] if r["loai"] == "chuyen_tiep")
        source_rows = {p["ma"]: p["duoc_phep"]["ma"] for p in layers[row["ton_tai"]["nguon"]["tin"]]["phan"]}
        return row, source_rows

    def assert_matches_source(self, row, source_rows):
        """“nguồn lúc này” của hàng bản sao trùng hàng phần của tin nguồn, từng phần đã sao."""
        self.assertEqual(row["duoc_phep"]["nguon_luc_nay"], {c: source_rows[c] for c in row["ton_tai"]["phan_sao"]})

    def copy_view(self, copy_tin):
        return next(m for m in self.state(self.c)["tin"] if m["tin"] == copy_tin)

    def test_drop_then_readd_caption_allow_block_withdraw_reopen_replay(self):
        sent = self.ok(f"{self.b}/gui", {"ma_yeu_cau": "g1", "hoi_thoai": H1, "noi_dung": TEXT,
                                         "tep": [b64("bien-ban-hu-cau.docx"), b64("hoa-don-hu-cau.png")]})
        tin = sent["tin"]
        self.tick()
        made = self.ok(f"{self.a}/chuyen_tiep", {"ma_yeu_cau": "ct1", "tin": tin, "den": H2, "phan": ["c1", "f1", "f2"], "ban": 1})
        copy_tin = made["tin"]
        self.tick()
        copied_view = self.copy_view(copy_tin)
        self.assertEqual(copied_view["noi_dung"], TEXT)

        row, src = self.forward_row(copy_tin)
        self.assert_matches_source(row, src)
        self.assertEqual(row["duoc_phep"]["nguon_luc_nay"], {"c1": "duoc", "f1": "duoc", "f2": "duoc"})
        self.assertEqual(row["duoc_phep"]["nguon_noi_dung"], {"c1": "giong_ban_sao", "f1": "giong_ban_sao", "f2": "giong_ban_sao"})

        # 1. Sỏi bỏ chú thích: bản nguồn 2 chỉ còn hai tệp
        self.ok(f"{self.b}/sua", {"ma_yeu_cau": "s1", "tin": tin, "noi_dung": ""})
        self.tick()
        row, src = self.forward_row(copy_tin)
        self.assertEqual(src["c1"], "khong_con_trong_ban")
        self.assert_matches_source(row, src)
        allowed = row["duoc_phep"]
        self.assertEqual((allowed["nguon_ban_hien_hanh"], allowed["nguon_luc_nay"]["c1"], allowed["nguon_noi_dung"]["c1"]),
                         (2, "khong_con_trong_ban", "khong_con_trong_ban"))
        self.assertEqual(allowed["hien_hanh"], {"c1": "duoc", "f1": "duoc", "f2": "duoc"})   # bản sao giữ quyền riêng
        text = evidence(row)
        self.assertIn("nguồn lúc này (bản 2): c1 không còn trong bản, f1 được, f2 được", text)
        self.assertNotIn("c1 được", source_clause(text))                      # 79c3da5: “nguồn lúc này: c1 được”
        self.assertEqual(self.copy_view(copy_tin)["noi_dung"], TEXT)               # bản sao giữ chú thích bản 1
        dropped = allowed

        # 2. Sỏi thêm lại chú thích với nội dung mới: quyền hiệu lực của c1 ở bản 3, nội dung khác bản sao
        self.ok(f"{self.b}/sua", {"ma_yeu_cau": "s2", "tin": tin, "noi_dung": NEW_TEXT})
        self.tick()
        row, src = self.forward_row(copy_tin)
        self.assert_matches_source(row, src)
        self.assertEqual((row["duoc_phep"]["nguon_ban_hien_hanh"], row["duoc_phep"]["nguon_luc_nay"]["c1"],
                          row["duoc_phep"]["nguon_noi_dung"]["c1"]), (3, "duoc", "khac_ban_sao"))
        self.assertIn("c1 được (nội dung khác bản sao)", evidence(row))

        # 3. Sỏi chặn rồi cho phép lại chữ của bản 3; bản sao không đổi
        self.ok(f"{self.b}/quyen", {"ma_yeu_cau": "q1", "tin": tin, "doc_duoc": False, "phan": "c1"})
        self.tick()
        row, src = self.forward_row(copy_tin)
        self.assertEqual(src["c1"], "bi_che")
        self.assert_matches_source(row, src)
        self.assertIn("nguồn lúc này (bản 3): c1 chặn (nội dung khác bản sao), f1 được, f2 được", evidence(row))
        self.assertEqual(row["duoc_phep"]["hien_hanh"]["c1"], "duoc")
        self.assertEqual(row["duoc_phep"]["lich_su"]["c1"], [])                # lịch sử quyền của bản sao riêng
        self.ok(f"{self.b}/quyen", {"ma_yeu_cau": "q2", "tin": tin, "doc_duoc": True, "phan": "c1"})
        self.tick()
        row, src = self.forward_row(copy_tin)
        self.assert_matches_source(row, src)
        self.assertEqual(row["duoc_phep"]["nguon_luc_nay"]["c1"], "duoc")

        # lịch sử theo lượt của bản sao: chỉ chữ bản sao (bản 1 của nguồn), nguyên văn, một lượt; V1 không nhận chữ mới
        turns = row["thuc_nhan"]["theo_luot"]
        self.assertEqual([(t["phan"], t["nhan"]) for t in turns], [("c1", "nguyen_van")])
        delivered = [t["su_kien"] for t in self.ok(f"{self.insp}/dau_vao")["luot"]
                     if t["su_kien"] and t["su_kien"].get("tin") == copy_tin]
        self.assertFalse(any(NEW_TEXT in json.dumps(e, ensure_ascii=False) for e in delivered))
        self.assertEqual(self.copy_view(copy_tin)["noi_dung"], TEXT)

        # 4. Mở lại SQLite: cùng hàng sau khi bỏ chú thích và lúc này
        before = self.ok(f"{self.insp}/trang_thai")["bon_lop"]
        replay = self.ok(f"{self.insp}/phat_lai", {})
        self.assertTrue(replay["tuong_duong"]["khop"])
        self.assertTrue(all(replay["tuong_duong"]["nen_tang"].values()))
        self.stop()
        self.httpd = None
        store = Store(self.path)
        try:
            reopened = json.loads(json.dumps(four_layers(Session(store, self.sid))))
        finally:
            store.close()
        row_now, src_now = self.forward_row(copy_tin, reopened)
        self.assertEqual(row_now, next(r for r in before[copy_tin]["khac"] if r["loai"] == "chuyen_tiep"))
        self.assert_matches_source(row_now, src_now)
        self.assertEqual(dropped["nguon_luc_nay"]["c1"], "khong_con_trong_ban")

    def test_drop_caption_then_source_withdrawn_and_copy_withdrawn(self):
        tin = self.source()                                                    # c1 được, f1 (DOCX) chặn, f2 được
        made = self.ok(f"{self.a}/chuyen_tiep", {"ma_yeu_cau": "ct1", "tin": tin, "den": H2, "phan": ["c1", "f2"], "ban": 1})
        copy_tin = made["tin"]
        self.tick()
        self.ok(f"{self.b}/sua", {"ma_yeu_cau": "s1", "tin": tin, "noi_dung": ""})
        self.tick()
        self.ok(f"{self.a}/thu_hoi", {"ma_yeu_cau": "t1", "tin": copy_tin})  # bản sao thu hồi: nguồn vẫn so đúng
        self.tick()
        row, src = self.forward_row(copy_tin)
        self.assert_matches_source(row, src)
        text = evidence(row)
        self.assertTrue(text.startswith("bản sao đã thu hồi"))
        self.assertIn("nguồn lúc này (bản 2): c1 không còn trong bản, f2 được", text)
        # nguồn thu hồi: không còn quyền nguồn để so; bản sao giữ nguyên lịch sử
        self.ok(f"{self.b}/thu_hoi", {"ma_yeu_cau": "t2", "tin": tin})
        self.tick()
        row, src = self.forward_row(copy_tin)
        self.assertEqual(set(src.values()), {"tin_da_thu_hoi"})
        self.assertEqual((row["duoc_phep"]["nguon_luc_nay"], row["duoc_phep"]["nguon_noi_dung"],
                          row["ton_tai"]["trang_thai_nguon"]), (None, None, "thu_hoi"))
        self.assertIn(" · nguồn không còn phần nào được giao", evidence(row))
        self.assertEqual(row["duoc_phep"]["co_quyen_luu_truoc_thu_hoi"], {"c1": True, "f2": True})


if __name__ == "__main__":
    unittest.main()

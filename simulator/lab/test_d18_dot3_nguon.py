"""D18 forwarding regression at 79c3da5. Compare current source permissions against copied parts.

    python3 -m unittest -v simulator.lab.test_d18_dot3_nguon
"""

import json
import subprocess
import unittest

from simulator.lab.fixtures import legacy_access
from simulator.lab.fixtures.retired import check_platform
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
    """Render the permission text for the forwarding row."""
    done = subprocess.run([NODE, "-e", EVIDENCE_JS, str(HERE / "static")], input=json.dumps(row),
                          capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise AssertionError(done.stderr)
    return json.loads(done.stdout)


def source_clause(text):
    """Extract the current source clause up to the next separator."""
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
        """Compare current source text with each corresponding source part."""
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

        # Remove the caption, leaving two files in source version 2.
        self.ok(f"{self.b}/sua", {"ma_yeu_cau": "s1", "tin": tin, "noi_dung": ""})
        self.tick()
        row, src = self.forward_row(copy_tin)
        self.assertEqual(src["c1"], "khong_con_trong_ban")
        self.assert_matches_source(row, src)
        allowed = row["duoc_phep"]
        self.assertEqual((allowed["nguon_ban_hien_hanh"], allowed["nguon_luc_nay"]["c1"], allowed["nguon_noi_dung"]["c1"]),
                         (2, "khong_con_trong_ban", "khong_con_trong_ban"))
        self.assertEqual(allowed["hien_hanh"], {"c1": "duoc", "f1": "duoc", "f2": "duoc"})   # Keep copy permissions independent.
        text = evidence(row)
        self.assertIn("nguồn lúc này (bản 2): c1 không còn trong bản, f1 được, f2 được", text)
        self.assertNotIn("c1 được", source_clause(text))                      # 79c3da5 showed c1 as allowed.
        self.assertEqual(self.copy_view(copy_tin)["noi_dung"], TEXT)               # Retain the original caption.
        dropped = allowed

        # Restore a changed caption and check effective c1 access in version 3.
        self.ok(f"{self.b}/sua", {"ma_yeu_cau": "s2", "tin": tin, "noi_dung": NEW_TEXT})
        self.tick()
        row, src = self.forward_row(copy_tin)
        self.assert_matches_source(row, src)
        self.assertEqual((row["duoc_phep"]["nguon_ban_hien_hanh"], row["duoc_phep"]["nguon_luc_nay"]["c1"],
                          row["duoc_phep"]["nguon_noi_dung"]["c1"]), (3, "duoc", "khac_ban_sao"))
        self.assertIn("c1 được (nội dung khác bản sao)", evidence(row))

        # Toggle version 3 text access without changing the copy.
        with self.lab.lock:
            legacy_access.permission(self.lab.session(self.sid), "B", tin, False, "q1", "c1")
        self.tick()
        row, src = self.forward_row(copy_tin)
        self.assertEqual(src["c1"], "bi_che")
        self.assert_matches_source(row, src)
        self.assertEqual(row["duoc_phep"]["nguon_noi_dung"]["c1"], "khac_ban_sao")
        self.assertIn("nguồn lúc này (bản 3): c1 chặn (nội dung khác bản sao), f1 được, f2 được", evidence(row))
        self.assertEqual(row["duoc_phep"]["hien_hanh"]["c1"], "duoc")
        self.assertEqual(row["duoc_phep"]["lich_su"]["c1"], [])                # Copy permission history stays independent.
        with self.lab.lock:
            legacy_access.permission(self.lab.session(self.sid), "B", tin, True, "q2", "c1")
        self.tick()
        row, src = self.forward_row(copy_tin)
        self.assert_matches_source(row, src)
        self.assertEqual(row["duoc_phep"]["nguon_luc_nay"]["c1"], "duoc")

        # Record the copied text from source version 1 once, verbatim.
        turns = row["thuc_nhan"]["theo_luot"]
        self.assertEqual([(t["phan"], t["nhan"]) for t in turns], [("c1", "nguyen_van")])
        delivered = [t["su_kien"] for t in self.ok(f"{self.insp}/dau_vao")["luot"]
                     if t["su_kien"] and t["su_kien"].get("tin") == copy_tin]
        self.assertFalse(any(NEW_TEXT in json.dumps(e, ensure_ascii=False) for e in delivered))
        self.assertEqual(self.copy_view(copy_tin)["noi_dung"], TEXT)

        # Reopen SQLite and compare rows before and after caption changes.
        before = self.ok(f"{self.insp}/trang_thai")["bon_lop"]
        self.assertEqual(self.call(f"{self.insp}/phat_lai", {}), (410, {"loi": "core_cu_da_tat"}))
        with self.lab.lock:
            self.assertTrue(all(check_platform(self, self.lab.session(self.sid))[0].values()))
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

    def test_legacy_drop_caption_then_source_withdrawn_and_copy_withdrawn(self):
        tin = self.source()
        made = self.ok(f"{self.a}/chuyen_tiep", {"ma_yeu_cau": "ct1", "tin": tin, "den": H2, "phan": ["c1", "f2"], "ban": 1})
        copy_tin = made["tin"]
        self.tick()
        self.ok(f"{self.b}/sua", {"ma_yeu_cau": "s1", "tin": tin, "noi_dung": ""})
        self.tick()
        with self.lab.lock:
            legacy_access.withdraw(self.lab.session(self.sid), "A", copy_tin, "t1")
        self.tick()
        row, src = self.forward_row(copy_tin)
        self.assert_matches_source(row, src)
        text = evidence(row)
        self.assertTrue(text.startswith("bản sao đã thu hồi"))
        self.assertIn("nguồn lúc này (bản 2): c1 không còn trong bản, f2 được", text)
        # Legacy withdrawal removes comparable permissions while preserving copy history.
        with self.lab.lock:
            legacy_access.withdraw(self.lab.session(self.sid), "B", tin, "t2")
        self.tick()
        row, src = self.forward_row(copy_tin)
        self.assertEqual(set(src.values()), {"tin_da_thu_hoi"})
        self.assertEqual((row["duoc_phep"]["nguon_luc_nay"], row["duoc_phep"]["nguon_noi_dung"],
                          row["ton_tai"]["trang_thai_nguon"]), (None, None, "thu_hoi"))
        self.assertIn(" · nguồn không còn phần nào được giao", evidence(row))
        self.assertEqual(row["duoc_phep"]["co_quyen_luu_truoc_thu_hoi"], {"c1": True, "f2": True})


if __name__ == "__main__":
    unittest.main()

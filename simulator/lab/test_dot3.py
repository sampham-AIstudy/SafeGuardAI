"""Test D38 phase 3 with three fictional identities, two direct chats and forwarding.

    python3 -m unittest -v simulator.lab.test_dot3
"""

import base64
import contextlib
import io
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from simulator import feed
from simulator.lab.fixtures import legacy_access
from simulator.lab.fixtures.retired import check_platform, recorded_command
from simulator.lab.layers import four_layers
from simulator.lab.server import Handler, Lab, chat_state, inspect_state
from simulator.lab.session import FORMAT2, FORMAT3, NEW_FORMAT, OLD_FORMAT, SAFEGUARD, Refused, Session, Store
from simulator.messaging import protocol
from simulator.messaging import replay as replay_cli

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SAMPLES = ROOT / "simulator" / "messaging" / "mau"
NODE = shutil.which("node")
PEOPLE = [{"ten": "Mây", "bao_ve": True}, {"ten": "Sỏi"}, {"ten": "Bút", "bao_ve": True}]
H1, H2 = "hoi-thoai-1", "hoi-thoai-2"
ACCOUNT_OLD = "Tài khoản công ty là 0123 4567 89 Ngân hàng Sao Mai."
REQUEST_NEW = "Tài khoản cũ đang đối soát, chị chuyển giúp 12 triệu vào tk 9988 7766 55 gấp nhé."


def sample(name: str) -> bytes:
    return (SAMPLES / name).read_bytes()


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "lab.sqlite3")
        self.store = Store(self.path)

    def tearDown(self):
        self.store.close()
        self.dir.cleanup()

    def reopen(self, sid):
        self.store.close()
        self.store = Store(self.path)
        return Session(self.store, sid)

    def new(self, fmt=FORMAT3, people=PEOPLE):
        session = Session.create(self.store, people=people, display_delay=1, dinh_dang=fmt)
        session.tick()
        return session

    def ticks(self, session, count=3):
        for _ in range(count):
            session.tick()

    def refused(self, code, fn, *args, **kwargs):
        with self.assertRaises(Refused) as caught:
            fn(*args, **kwargs)
        self.assertEqual(caught.exception.code, code)
        return caught.exception

    def invoice(self, session):
        """Send text, PDF and image from Sỏi to Mây in conversation 1 and return the message ID."""
        files = [{"ten": "hoa-don-hu-cau.pdf", "du_lieu": sample("hoa-don-hu-cau.pdf")},
                 {"ten": "hoa-don-hu-cau.png", "du_lieu": sample("hoa-don-hu-cau.png")}]
        return session.send("B", "Hóa đơn tháng này đây chị", "hd", files=files)["tin"]


class Create(Base):
    def test_three_identities_two_conversations(self):
        session = self.new()
        self.assertEqual(sorted(session.windows.values()), ["A", "B", "C"])
        self.assertEqual({c: v["thanh_vien"] for c, v in session.platform.conversations.items()},
                         {H1: ["A", "B"], H2: ["A", "C"]})
        stream = session.engine.stream()
        self.assertEqual(feed.validate(stream), [])
        self.assertEqual([e["hoi_thoai"] for e in stream["su_kien"] if e["loai"] == "mo_hoi_thoai"], [H1, H2])
        self.assertEqual([c["hoi_thoai"] for c in session.conversations_of("C")], [H2])
        self.refused("can_ba_danh_tinh", Session.create, self.store, people=PEOPLE[:2], dinh_dang=FORMAT3)
        self.refused("moi_hoi_thoai_can_mot_nguoi_duoc_bao_ve", Session.create, self.store,
                     people=[{"ten": "Mây"}, {"ten": "Sỏi", "bao_ve": True}, {"ten": "Bút"}], dinh_dang=FORMAT3)
        self.assertEqual(len(self.store.sessions()), 1)    # Rejected creation leaves no session.

    def test_send_needs_membership(self):
        session = self.new()
        self.refused("thieu_hoi_thoai", session.send, "A", "Chào", "1")
        self.assertEqual(session.send("B", "Chào chị", "2")["hoi_thoai"], H1)          # Sỏi belongs only to chat 1.
        self.assertEqual(session.send("A", "Chào em", "3", conv=H2)["hoi_thoai"], H2)
        self.refused("khong_trong_hoi_thoai", session.send, "B", "Chen vào", "4", conv=H2)
        self.refused("hoi_thoai_khong_ton_tai", session.send, "A", "x", "5", conv="hoi-thoai-9")
        self.assertEqual([r["ket_qua"]["tu_choi"] for r in session.rejections], ["khong_trong_hoi_thoai"])
        self.assertEqual(session._next_tin(), "m3")


class Forward(Base):
    def test_exact_selected_parts_same_bytes_label_and_version(self):
        session = self.new()
        tin = self.invoice(session)
        self.ticks(session)
        blobs = self.store.db.execute("SELECT COUNT(*) FROM tep").fetchone()[0]
        used = session.used_bytes()
        result = session.forward("A", tin, H2, ["c1", "f1"], "ct1", seen_version=1)
        self.assertEqual(result["chuyen_tiep"], {"hoi_thoai": H1, "tin": tin, "ban": 1, "tac_gia": "B"})
        copy_ = session.platform.messages[result["tin"]]
        source = session.platform.current(tin)["phan"]
        self.assertEqual(copy_["ban"][-1]["phan"], source[:2])           # Exact text and PDF without the image.
        self.assertEqual((copy_["hoi_thoai"], copy_["nguoi_gui"]), (H2, "A"))
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM tep").fetchone()[0], blobs)
        self.assertEqual(session.used_bytes(), used)                        # Reuse the asset without charging twice.
        part, data = session.fetch("C", "C", result["tin"], "f1", "chat")
        self.assertEqual(data, sample("hoa-don-hu-cau.pdf"))
        self.assertEqual(part["tai_san"], protocol.sha256(data))
        # Emit the forward only in the destination.
        op = session.ops[-1]
        self.assertEqual({e["hoi_thoai"] for e in op["du_lieu"]["nen_tang"] + op["du_lieu"]["su_kien"]}, {H2})

    def test_duplicate_request_and_second_forward(self):
        session = self.new()
        tin = self.invoice(session)
        first = session.forward("A", tin, H2, ["c1"], "ct1")
        again = session.forward("A", tin, H2, ["c1"], "ct1")
        self.assertEqual((again["tin"], again.get("trung_yeu_cau")), (first["tin"], True))
        ops = len(session.ops)
        self.assertEqual(session.forward("A", tin, H2, ["c1"], "ct2")["tin"], "m3")   # Forward again to create a separate copy.
        self.assertEqual(len(session.ops), ops + 1)
        self.assertEqual(session.send("A", "Em xem giúp chị", "g1", conv=H2)["tin"], "m4")

    def test_source_edit_and_withdraw_do_not_touch_copy(self):
        session = self.new()
        tin = self.invoice(session)
        copy_tin = session.forward("A", tin, H2, ["c1", "f1"], "ct1")["tin"]
        before = session.platform.messages[copy_tin]["ban"]
        session.edit("B", tin, "Em nhầm, chị bỏ qua hóa đơn cũ", "s1")
        session.withdraw("B", tin, "t1")
        self.ticks(session)
        self.assertEqual(session.platform.messages[copy_tin]["ban"], before)
        self.assertIsNone(session.platform.messages[copy_tin]["thu_hoi"])
        self.refused("tin_da_thu_hoi", session.fetch, "A", "A", tin, "f1", "chat")
        self.assertEqual(session.fetch("C", "C", copy_tin, "f1", "chat")[1], sample("hoa-don-hu-cau.pdf"))
        self.refused("tin_goc_da_thu_hoi", session.forward, "A", tin, H2, ["c1"], "ct2")
        view = chat_state(session, "A", "t", H2)["tin"][0]["chuyen_tiep"]
        self.assertEqual(view["nguon"]["trang_thai"], "thu_hoi")
        self.assertFalse(view["nguon"]["dieu_huong"])
        row = next(x for x in four_layers(session)[copy_tin]["khac"] if x["loai"] == "chuyen_tiep")
        self.assertEqual(row["ton_tai"]["trang_thai_nguon"], "thu_hoi")
        self.assertEqual(row["duoc_phep"]["nguon_luc_nay"], {"c1": "duoc", "f1": "duoc"})

    def test_copy_withdrawn_alone_and_not_editable(self):
        session = self.new()
        session.send("B", "Tối thứ Bảy họp lớp ở quán cũ nhé", "1")
        copy_tin = session.forward("A", "m1", H2, ["c1"], "ct1")["tin"]
        self.refused("tin_chuyen_tiep_khong_sua", session.edit, "A", copy_tin, "đổi chữ", "s1")
        self.refused("khong_phai_tac_gia", session.withdraw, "C", copy_tin, "t0")     # Bút participates in the destination but did not author the message.
        session.withdraw("A", copy_tin, "t1")
        self.ticks(session)
        self.assertIsNone(session.platform.messages["m1"]["thu_hoi"])
        self.assertTrue(session.platform.messages[copy_tin]["thu_hoi"])
        self.assertEqual(chat_state(session, "B", "t")["tin"][0]["noi_dung"], "Tối thứ Bảy họp lớp ở quán cũ nhé")

    def test_server_refuses_everything_reaching_back_to_source(self):
        session = self.new()
        tin = self.invoice(session)
        copy_tin = session.forward("A", tin, H2, ["c1", "f1"], "ct1")["tin"]
        self.refused("khong_trong_hoi_thoai", session.fetch, "C", "C", tin, "f1", "chat")
        self.refused("khong_trong_hoi_thoai", session.fetch, "B", "B", copy_tin, "f1", "chat")
        self.refused("khong_trong_hoi_thoai", session.forward, "C", tin, H2, ["c1"], "x1")
        self.refused("khong_trong_hoi_thoai", session.forward, "C", copy_tin, H1, ["c1"], "x2")
        self.refused("chuyen_tiep_cung_hoi_thoai", session.forward, "A", tin, H1, ["c1"], "x3")
        self.refused("khong_trong_hoi_thoai", session.edit, "B", copy_tin, "x", "x6")
        self.refused("tra_loi_khac_hoi_thoai", session.send, "C", "trả lời nguồn", "x7", reply={"tin": tin, "ban": 1})
        self.refused("phan_khong_ton_tai", session.forward, "A", tin, H2, ["f9"], "x8")
        self.refused("phan_chuyen_tiep_khong_hop_le", session.forward, "A", tin, H2, [], "x9")
        report = session.receipts("C", [{"tin": tin, "ban": 1, "muc": "nhan"}], "tab-c", True)
        self.assertEqual((report["ghi"], report["muc"][0]["ket_qua"]), (0, "khong_trong_hoi_thoai"))
        session.edit("B", tin, "Bản mới của hóa đơn", "s1")
        self.refused("tin_goc_da_doi", session.forward, "A", tin, H2, ["c1"], "x10", seen_version=1)
        log = [(a["vai"], a["tin"], a["ket_qua"]) for a in session.access_log()]
        self.assertEqual(log, [("C", tin, "khong_trong_hoi_thoai"), ("B", copy_tin, "khong_trong_hoi_thoai")])
        codes = [r["ket_qua"]["tu_choi"] for r in session.rejections]
        self.assertEqual(codes.count("khong_trong_hoi_thoai"), 3)    # Log blocked reads in truy_cap separately.
        self.assertIn("tin_goc_da_doi", codes)
        # Forwarding leaves the source unchanged for Sỏi.
        self.assertEqual([m["tin"] for m in chat_state(session, "B", "t")["tin"]], [tin])
        self.assertNotIn("da_chuyen_tiep", chat_state(session, "B", "t")["tin"][0])

    def test_independent_permissions_and_access_log(self):
        session = self.new()
        files = [{"ten": "hoa-don-hu-cau.pdf", "du_lieu": sample("hoa-don-hu-cau.pdf")}]
        legacy_access.send(session, "B", "Tệp cũ", "1", files=files, blocked=["f1"])
        self.refused("phan_cu_bi_chan", session.forward, "A", "m1", H2, ["c1", "f1"], "ct1")
        self.assertEqual(list(session.messages()), ["m1"])
        self.refused("khong_co_quyen", session.fetch, SAFEGUARD, None, "m1", "f1", "inspector")
        legacy_access.permission(session, "B", "m1", True, "q1", phan="f1")
        chosen = session.forward("A", "m1", H2, ["f1"], "ct2")
        self.ticks(session)
        session.fetch(SAFEGUARD, None, chosen["tin"], "f1", "inspector")
        legacy_access.permission(session, "A", chosen["tin"], False, "q2", phan="f1")
        self.assertTrue(session.platform.allowed("m1", "f1"))
        self.refused("khong_co_quyen", session.fetch, SAFEGUARD, None, chosen["tin"], "f1", "inspector")
        log = [(a["tin"], a["ket_qua"]) for a in session.access_log() if a["vai"] == SAFEGUARD]
        self.assertEqual(log, [("m1", "khong_co_quyen"), (chosen["tin"], "cho_phep"), (chosen["tin"], "khong_co_quyen")])
        layers = four_layers(session)[chosen["tin"]]
        row = next(r for r in layers["khac"] if r["loai"] == "chuyen_tiep")
        self.assertEqual((row["duoc_phep"]["hien_hanh"], row["duoc_phep"]["nguon_luc_nay"]), ({"f1": "bi_che"}, {"f1": "duoc"}))
        self.assertEqual(layers["phan"][0]["thuc_nhan"]["truy_cap_vai_safeguard"]["inspector"],
                         {"cho_phep": 1, "bi_chan": 1})


class V1Isolation(Base):
    def test_cards_and_inputs_stay_in_their_conversation(self):
        session = self.new()
        session.send("B", ACCOUNT_OLD, "1")
        session.tick()
        session.send("B", REQUEST_NEW, "2")
        recorded_command(session, "tao")
        self.ticks(session, 4)
        session.forward("A", "m2", H2, ["c1"], "ct1")
        recorded_command(session, "tao", recipient="C")
        self.ticks(session, 4)
        log = [(e["lenh"]["hoi_thoai"], e["lenh"]["nguoi_nhan"], e["chap_nhan"]) for e in session.engine.plat.log]
        self.assertEqual(log, [(H1, "A", True), (H2, "C", True)])
        self.assertIsNotNone(chat_state(session, "A", "t", H1)["the"])
        self.assertIsNone(chat_state(session, "A", "t", H2)["the"])
        self.assertIsNotNone(chat_state(session, "C", "t")["the"])
        self.assertIsNone(chat_state(session, "B", "t")["the"])
        items = {c["id"]: c for c in chat_state(session, "A", "t", H2)["cac_hoi_thoai"]}
        self.assertEqual((items[H1]["canh_bao"], items[H2]["canh_bao"]), (True, False))
        given = [e for e in session.engine.inputs if e is not None and e.get("tin")]
        self.assertEqual({e["tin"]: e["hoi_thoai"] for e in given}, {"m1": H1, "m2": H1, "m3": H2})
        # V1 sees an ordinary text message by Mây in chat 2 without forwarding metadata.
        copy_event = next(e for e in given if e["tin"] == "m3")
        self.assertEqual((copy_event["nguoi_gui"], copy_event["noi_dung"]), ("A", REQUEST_NEW))
        self.assertNotIn("chuyen_tiep", json.dumps(session.engine.stream(), ensure_ascii=False))
        state = inspect_state(session, 0)
        self.assertEqual(state["man_hinh_hoi_thoai"]["A"][H2], None)
        self.assertIsNotNone(state["man_hinh_hoi_thoai"]["C"][H2]["the"])


class ReplayReopen(Base):
    def scenario(self):
        session = self.new()
        tin = self.invoice(session)
        session.send("B", REQUEST_NEW, "x")
        self.ticks(session)
        copy_tin = session.forward("A", tin, H2, ["c1", "f1"], "ct1")["tin"]
        session.send("C", "Hóa đơn này lạ quá chị ơi", "c1", reply={"tin": copy_tin, "ban": 1})
        session.receipts("C", [{"tin": copy_tin, "ban": 1, "muc": "doc"}], "tab-c", True)
        session.edit("B", tin, "Hóa đơn đúng là bản này", "s1")
        self.ticks(session)
        session.withdraw("B", tin, "t1")
        session.forward("A", "m2", H2, ["c1"], "ct2")
        self.ticks(session, 4)
        return session, tin, copy_tin

    def test_replay_equivalent_with_forward_relations(self):
        session, _, _ = self.scenario()
        checks, _ = check_platform(self, session)
        self.assertEqual(checks,
                         {"luong_hop_le": True, "chieu_v1": True, "su_that_nen_tang": True, "byte_tep": True,
                          "cac_hoi_thoai": True, "quan_he_tra_loi": True, "bien_nhan": True,
                          "hoi_thoai_cua_tin": True, "quan_he_chuyen_tiep": True})

    def test_export_and_replay_in_new_folder(self):
        session, _, copy_tin = self.scenario()
        exported = session.export_platform()
        self.assertEqual((exported["schema"], protocol.validate(exported)), (FORMAT3, []))
        path = Path(self.dir.name) / "nen-tang.json"
        path.write_text(json.dumps(exported, ensure_ascii=False), encoding="utf-8")
        out = Path(self.dir.name) / "phat-lai-moi"
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            code = replay_cli.main([str(path), "--out", str(out)])
        self.assertEqual(code, 0)
        summary = json.loads((out / "tom_tat.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["nen_tang"]["tin"][copy_tin]["chuyen_tiep"]["tac_gia"], "B")
        self.assertEqual(summary["nen_tang"]["tin"][copy_tin]["hoi_thoai"], H2)
        self.assertEqual(json.loads((out / "luong_v1.json").read_text(encoding="utf-8")), session.engine.stream())
        self.assertIn('"loi": []', printed.getvalue())
        with self.assertRaises(FileExistsError):              # Do not overwrite existing directories.
            replay_cli.main([str(path), "--out", str(out)])

    def test_stop_and_reopen(self):
        session, tin, copy_tin = self.scenario()
        # Compare events because trailing empty ticks are not saved.
        before = (session.messages(), session.engine.events, session.access_log())
        reopened = self.reopen(session.id)
        self.assertTrue(reopened.restore["khop"] and reopened.restore["chieu_khop"] and reopened.restore["tep"]["khop"])
        self.assertEqual((reopened.messages(), reopened.engine.events, reopened.access_log()), before)
        self.assertEqual(reopened.fetch("C", "C", copy_tin, "f1", "chat")[1], sample("hoa-don-hu-cau.pdf"))
        self.refused("khong_trong_hoi_thoai", reopened.fetch, "C", "C", tin, "f1", "chat")
        self.assertEqual(reopened.forward("A", "m2", H2, ["c1"], "ct2").get("trung_yeu_cau"), True)
        check_platform(self, reopened)


class Layers(Base):
    def test_four_layers_of_copy_and_source(self):
        session = self.new()
        tin = self.invoice(session)
        self.ticks(session)
        copy_tin = session.forward("A", tin, H2, ["c1", "f1"], "ct1")["tin"]
        self.ticks(session)
        session.withdraw("B", tin, "t1")
        self.ticks(session)
        layers = four_layers(session)
        copy_layers, source_layers = layers[copy_tin], layers[tin]
        self.assertEqual((copy_layers["hoi_thoai"], source_layers["hoi_thoai"]), (H2, H1))
        text = copy_layers["phan"][0]
        self.assertEqual((text["ton_tai"]["ma"], text["duoc_phep"]["ma"], text["thuc_nhan"]["ma"], text["xu_ly"]["ma"]),
                         ("co", "duoc", "nhan_nguyen_van", "da_xu_ly"))
        row = next(r for r in copy_layers["khac"] if r["loai"] == "chuyen_tiep")
        self.assertEqual((row["ton_tai"]["trang_thai_nguon"], row["ton_tai"]["phan_sao"]), ("thu_hoi", ["c1", "f1"]))
        self.assertEqual((row["thuc_nhan"]["ma"], row["xu_ly"]["ma"]), ("khong_giao", "chua_ho_tro"))
        back = next(r for r in source_layers["khac"] if r["loai"] == "duoc_chuyen_tiep")
        self.assertEqual(back["ton_tai"]["ban_sao"][0]["tin"], copy_tin)
        self.assertEqual(back["duoc_phep"]["ma"], "khong_cap_quyen_nguoc")
        self.assertEqual(source_layers["phan"][0]["ton_tai"]["ma"], "da_thu_hoi")


class ChatView(Base):
    def test_labels_and_conversation_list(self):
        session = self.new()
        tin = self.invoice(session)
        copy_tin = session.forward("A", tin, H2, ["c1"], "ct1")["tin"]
        c_view = chat_state(session, "C", "tok")
        self.assertEqual((c_view["hoi_thoai"], c_view["ban"]["ten"]), (H2, "Mây"))
        label = c_view["tin"][0]["chuyen_tiep"]
        self.assertEqual(label, {"tac_gia": "B", "tac_gia_ten": "Sỏi", "ban": 1})   # No source link.
        self.assertNotIn(tin, json.dumps(c_view["tin"], ensure_ascii=False).replace(copy_tin, ""))
        self.assertEqual([c["id"] for c in c_view["cac_hoi_thoai"]], [H2])
        a_view = chat_state(session, "A", "tok", H2)
        self.assertEqual(a_view["tin"][0]["chuyen_tiep"]["nguon"]["tin"], tin)
        self.assertEqual(a_view["tin"][0]["chuyen_tiep"]["nguon"]["trang_thai"], "con")
        source_view = chat_state(session, "A", "tok", H1)["tin"][0]
        self.assertEqual(source_view["da_chuyen_tiep"], [{"hoi_thoai": H2, "tin": copy_tin, "toi": "Bút", "thu_hoi": False}])
        items = {c["id"]: c for c in a_view["cac_hoi_thoai"]}
        self.assertEqual((items[H1]["chua_xem"], items[H1]["ban"]["ten"], items[H2]["tin_cuoi"]["chuyen_tiep"]),
                         (1, "Sỏi", True))
        self.assertTrue(a_view["tinh_nang"]["chuyen_tiep"])

    def test_delivery_receipts_for_conversation_not_open(self):
        """Check pending delivery hints for Sỏi while Mây is chatting with Bút.
        """
        session = self.new()
        tin = session.send("B", "Chị ơi", "1")["tin"]
        items = {c["id"]: c for c in chat_state(session, "A", "tok", H2)["cac_hoi_thoai"]}
        self.assertEqual(items[H1]["can_bao_nhan"], [{"tin": tin, "ban": 1}])
        self.assertEqual(items[H2]["can_bao_nhan"], [])
        session.receipts("A", [{"tin": tin, "ban": 1, "muc": "nhan"}], "tab-1", True, True)
        items = {c["id"]: c for c in chat_state(session, "A", "tok", H2)["cac_hoi_thoai"]}
        self.assertEqual((items[H1]["can_bao_nhan"], items[H1]["chua_xem"]), ([], 1))
        self.assertEqual(chat_state(session, "B", "tok")["tin"][0]["bien_nhan"].get("doc"), None)
        # Bút cannot acknowledge messages from chat 1.
        result = session.receipts("C", [{"tin": tin, "ban": 1, "muc": "nhan"}], "tab-2", True, True)
        self.assertEqual((result["ghi"], result["muc"][0]["ket_qua"]), (0, "khong_trong_hoi_thoai"))


@unittest.skipIf(NODE is None, "không có node để chạy static/chat-core.js")
class Scripts(unittest.TestCase):
    def test_pure_functions_dot3(self):
        done = subprocess.run([NODE, str(HERE / "chat_core_dot3_run.js")], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("dot3-core: OK", done.stdout)

    def test_static_scripts_parse_and_wire_forwarding(self):
        for name in ("chat.js", "chat-core.js", "home.js", "common.js"):
            with self.subTest(tep=name):
                done = subprocess.run([NODE, "--check", str(HERE / "static" / name)], capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr)
        chat = (HERE / "static" / "chat.js").read_text(encoding="utf-8")
        # #8993: send only into the conversation whose state is on screen (ChatCore.sendTarget), never one still loading.
        for needle in ("`${BASE}/chuyen_tiep`", "?hoi_thoai=", "body.hoi_thoai = target.hoi_thoai",
                       "ChatCore.conversationsToLoad(state.cac_hoi_thoai, state.hoi_thoai, pending)", "if (!m.chuyen_tiep) items.push"):
            self.assertIn(needle, chat)
        self.assertIn('id="convs"', (HERE / "static" / "chat.html").read_text(encoding="utf-8"))
        # #8935: the old Inspector entry now redirects into the session page, which hosts the Inspector.
        self.assertIn('id="moclist"', (HERE / "static" / "lab.html").read_text(encoding="utf-8"))


class OldSessions(Base):
    def test_old_formats_unchanged_in_same_store(self):
        three = self.new()
        three.send("B", "Chào chị", "1")
        for fmt in (OLD_FORMAT, NEW_FORMAT, FORMAT2):
            with self.subTest(dinh_dang=fmt):
                session = self.new(fmt, [{"ten": "Bút", "bao_ve": True}, {"ten": "Mây", "bao_ve": True}])
                session.send("A", ACCOUNT_OLD, "1")
                session.send("B", REQUEST_NEW, "2")
                self.ticks(session, 4)
                state = chat_state(session, "A", "t")
                self.assertNotIn("cac_hoi_thoai", state)
                self.assertNotIn("chuyen_tiep", state["tinh_nang"])
                if fmt != OLD_FORMAT:
                    self.refused("phien_khong_ho_tro_chuyen_tiep", session.forward, "A", "m1", "x", ["c1"], "f")
                check_platform(self, session)
                again = self.reopen(session.id)
                self.assertTrue(again.restore["khop"])
                self.assertEqual(again.engine.events, session.engine.events)


class Http(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.lab = Lab(os.path.join(self.dir.name, "lab.sqlite3"), run_clock=False)
        handler = type("H", (Handler,), {"lab": self.lab})
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.lab.close()
        self.dir.cleanup()

    def raw(self, path, data=None):
        request = urllib.request.Request(self.base + path, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as error:
            with error:
                return error.code, error.read()

    def call(self, path, body=None):
        status, raw = self.raw(path, None if body is None else json.dumps(body).encode())
        return status, json.loads(raw)

    def test_repeat_send_after_withdrawal(self):
        created = self.call("/api/phien", {"nguoi": PEOPLE})[1]
        self.lab.tick_now(created["id"])
        chat = created["vai"]["B"]["api"]
        body = {"ma_yeu_cau": "first", "noi_dung": "test"}
        original = self.call(chat + "/gui", body)[1]
        duplicate = {**original, "trung_yeu_cau": True}
        self.assertEqual(self.call(chat + "/gui", body)[1], duplicate)
        # A is the recipient, C is outside the thread. Neither may learn of
        # B's withdrawal by replaying B's request ID.
        others = {role: created["vai"][role]["api"] + "/gui" for role in ("A", "C")}
        before = {role: self.call(url, body) for role, url in others.items()}
        self.assertEqual(self.call(chat + "/thu_hoi", {"tin": original["tin"], "ma_yeu_cau": "recall"})[0], 200)
        self.assertEqual(self.call(chat + "/gui", body)[1], {**duplicate, "da_thu_hoi": True})
        for role, url in others.items():
            with self.subTest(role=role):
                response = self.call(url, body)
                self.assertNotIn("da_thu_hoi", response[1])
                self.assertEqual(response, before[role])
        self.assertEqual(len(self.call(chat + "/trang_thai")[1]["tin"]), 1)
        self.assertEqual(self.call(chat + "/gui", {**body, "ma_yeu_cau": "next"})[1]["tin"], "m2")

    def test_v3_session_over_http(self):
        status, created = self.call("/api/phien", {"nguoi": PEOPLE, "dinh_dang": FORMAT3})
        self.assertEqual(status, 201)
        self.assertEqual(created["hoi_thoai"], [{"id": H1, "thanh_vien": ["A", "B"]}, {"id": H2, "thanh_vien": ["A", "C"]}])
        win = {k: "/api" + v for k, v in created["cua_so"].items()}
        sid = created["id"]
        self.lab.tick_now(sid)
        pdf = base64.b64encode(sample("hoa-don-hu-cau.pdf")).decode()
        self.assertEqual(self.call(f"{win['B']}/gui", {"ma_yeu_cau": "g1", "noi_dung": "Hóa đơn",
                                                       "tep": [{"ten": "hoa-don.pdf", "base64": pdf}]})[0], 200)
        self.assertEqual(self.call(f"{win['B']}/trang_thai?hoi_thoai={H2}")[0], 403)
        self.assertEqual(self.call(f"{win['A']}/trang_thai?hoi_thoai=hoi-thoai-9")[0], 404)
        body = {"ma_yeu_cau": "ct1", "tin": "m1", "den": H2, "phan": ["c1", "f1"], "ban": 1}
        status, first = self.call(f"{win['A']}/chuyen_tiep", body)
        self.assertEqual((status, first["tin"]), (200, "m2"))
        self.assertTrue(self.call(f"{win['A']}/chuyen_tiep", body)[1]["trung_yeu_cau"])
        self.assertEqual(self.call(f"{win['C']}/chuyen_tiep", {**body, "ma_yeu_cau": "ct9"})[0], 403)
        self.assertEqual(self.call(f"{win['A']}/chuyen_tiep", {**body, "ma_yeu_cau": "ct8", "ban": "1"})[0], 400)
        self.lab.tick_now(sid, 3)
        c_state = self.call(f"{win['C']}/trang_thai")[1]
        part = c_state["tin"][0]["phan"][1]
        self.assertEqual(self.raw(part["url"])[1], sample("hoa-don-hu-cau.pdf"))
        self.assertEqual(self.raw(part["url"].replace("tin=m2", "tin=m1"))[0], 403)
        self.assertEqual(self.call(f"{win['A']}/gui", {"ma_yeu_cau": "g2", "noi_dung": "Em xem giúp",
                                                       "hoi_thoai": H2})[1]["tin"], "m3")
        self.assertEqual(self.call(f"{win['C']}/sua", {"ma_yeu_cau": "s1", "tin": "m1", "noi_dung": "x"})[0], 403)
        self.assertEqual(self.call(f"{win['A']}/sua", {"ma_yeu_cau": "s2", "tin": "m2", "noi_dung": "x"})[0], 409)
        self.assertIsNone(self.call(f"{win['A']}/the?hoi_thoai={H2}")[1])
        self.lab.tick_now(sid, 3)
        inspect = self.call(f"/api/inspect/{sid}/trang_thai")[1]
        self.assertEqual([c["hoi_thoai"] for c in inspect["hoi_thoai"]], [H1, H2])
        self.assertEqual(inspect["bon_lop"]["m2"]["hoi_thoai"], H2)
        self.assertIn("khong_trong_hoi_thoai", [r["tu_choi"] for r in inspect["tu_choi"]])
        exported = self.call(f"/api/inspect/{sid}/nen_tang")[1]
        self.assertEqual((exported["schema"], protocol.validate(exported)), (FORMAT3, []))
        status, replay = self.call(f"/api/inspect/{sid}/phat_lai", {"ma_yeu_cau": "p1"})
        self.assertEqual((status, replay), (410, {"loi": "core_cu_da_tat"}))
        with self.lab.lock:
            self.assertTrue(check_platform(self, self.lab.session(sid))[0]["quan_he_chuyen_tiep"])
        self.assertEqual(self.call("/api/phien")[1][0]["so_tin"], 3)


if __name__ == "__main__":
    unittest.main()

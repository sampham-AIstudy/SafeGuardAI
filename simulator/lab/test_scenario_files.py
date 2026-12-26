"""Version 2 scenario files: attachments, voice, three people and forwarding over HTTP.

Only the made-up sample files in simulator/messaging/mau and a few hand-made bytes. No Core or model runs.
"""
import base64
from copy import deepcopy
import json
import os
import re
import time
from unittest.mock import patch
import urllib.error
import urllib.request
from http.client import HTTPConnection
import tempfile
import unittest
from urllib.parse import urlencode

from simulator.lab import scenario
from simulator.lab.core_runs import NORMAL, TEST, platform_events
from simulator.lab.lab_thu import TestProcessor as Probe
from simulator.lab.test_core_runs import HttpBase, PEOPLE3, SAMPLES

ROOT = "/api/kich_ban/"
PNG, PDF, MP4, VOICE = ((SAMPLES / name).read_bytes() for name in
                        ("hoa-don-hu-cau.png", "hoa-don-hu-cau.pdf", "clip-hu-cau.mp4", "tin-thoai-hu-cau.wav"))
PEOPLE2 = [{"ten": "Mây", "bao_ve": True}, {"ten": "Bút", "bao_ve": True}]


def attach(name, data, source=None):
    return {"ten": name, "base64": base64.b64encode(data).decode(), **({"nguon": source} if source else {})}


def unpack(raw):
    """Split a version 2 file into its document and the bytes of each file."""
    start = len(scenario.MAGIC) + 8
    length = int.from_bytes(raw[len(scenario.MAGIC):start], "big")
    doc = json.loads(raw[start:start + length])
    blobs, offset = {}, start + length
    for item in doc["tep"]:
        blobs[item["sha256"]] = raw[offset:offset + item["kich_thuoc"]]
        offset += item["kich_thuoc"]
    return doc, blobs


def repack(doc, blobs, extra=b""):
    text = json.dumps(doc, ensure_ascii=False).encode()
    return (scenario.MAGIC + len(text).to_bytes(8, "big") + text
            + b"".join(blobs.get(item["sha256"], b"") for item in doc["tep"]) + extra)


class Files(HttpBase):
    mode = NORMAL

    def ok(self, path, body=None):
        code, data = self.call("GET" if body is None else "POST", path, body)
        self.assertIn(code, (200, 201), data)
        return data

    def upload(self, action, raw, request="open", name="Mẫu.kichban"):
        query = "" if action == "kiem" else "?" + urlencode({"ma_yeu_cau": request, "ten_tep": name})
        sent = urllib.request.Request(self.base + ROOT + action + query, data=raw, method="POST",
                                      headers={"Content-Type": "application/octet-stream",
                                               "Cookie": f"lab_dk={self.key}"})
        try:
            response = urllib.request.urlopen(sent, timeout=30)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            return response.status, json.loads(response.read())

    def opened(self, raw, request="open"):
        code, data = self.upload("mo", raw, request)
        self.assertEqual(code, 200, data)
        return data["id"]

    def create(self, people):
        data = self.ok("/api/phien", {"nguoi": people})
        return data["id"], {pid: role["api"] for pid, role in data["vai"].items()}

    def chats(self, sid):
        return {pid: role["api"] for pid, role in self.ok("/api/lab/" + sid)["vai"].items()}

    def post(self, chat, action, **body):
        body.setdefault("ma_yeu_cau", f"{action}-{time.monotonic_ns()}")
        return self.ok(f"{chat}/{action}", body)

    def times(self, sid):
        return [step["luc"] for step in self.ok(ROOT + sid + "/luu")["su_kien"]]

    def save(self, sid):
        code, raw = self.call("POST", ROOT + sid + "/luu", {"gio": self.times(sid)})
        self.assertEqual(code, 200, raw)
        self.assertIsInstance(raw, bytes)
        return raw

    def step(self, sid, position, every=False):
        return self.ok(ROOT + sid + "/phat", {"buoc": position, "het": every})

    def view(self, chat, conv=None):
        """What one role sees, without tokens and server clocks. Downloads each file to compare its bytes."""
        state = self.ok(chat + "/trang_thai" + (f"?hoi_thoai={conv}" if conv else ""))
        rows = []
        for message in state["tin"]:
            parts = []
            for part in message.get("phan", []):
                part = dict(part)
                url = part.pop("url", None)
                if url:
                    part["byte"] = self.request("GET", url)[1]
                parts.append(part)
            forward = message.get("chuyen_tiep") or {}
            rows.append({"tin": message["tin"], "nguoi_gui": message["nguoi_gui"], "thu_hoi": message["thu_hoi"],
                         "noi_dung": message["noi_dung"], "phan": parts,
                         "tra_loi": (message.get("tra_loi") or {}).get("tin"),
                         "chuyen_tiep": (forward.get("tac_gia"), (forward.get("nguon") or {}).get("tin"))})
        return rows

    def two_person_session(self):
        sid, chat = self.create(PEOPLE2)
        self.post(chat["A"], "gui", noi_dung="Ảnh hóa đơn nè", tep=[attach("hóa đơn.png", PNG)])
        self.post(chat["B"], "gui", tep=[attach("phiếu.pdf", PDF), attach("clip.mp4", MP4), attach("lại.png", PNG)])
        self.post(chat["A"], "gui", tep=[attach("loi-nhan.wav", VOICE, "ghi_am")])
        self.post(chat["B"], "gui", noi_dung="Đã nghe", tra_loi={"tin": "m3"})
        self.post(chat["A"], "thu_hoi", tin="m1")
        self.post(chat["A"], "thu_hoi", tin="m3")
        return sid, chat

    def three_person_session(self):
        sid, chat = self.create(PEOPLE3)
        one, two = "hoi-thoai-1", "hoi-thoai-2"
        self.post(chat["A"], "gui", noi_dung="Chị xem giúp", hoi_thoai=one,
                  tep=[attach("thư.pdf", PDF), attach("ảnh.png", PNG), attach("phim.mp4", MP4)])
        self.post(chat["C"], "gui", noi_dung="Chào", hoi_thoai=two)
        self.post(chat["A"], "chuyen_tiep", tin="m1", den=two, phan=["c1", "f1"])
        self.post(chat["A"], "chuyen_tiep", tin="m1", den=two, phan=["f1"])
        self.post(chat["C"], "gui", noi_dung="Đợi chút", tra_loi={"tin": "m3"}, hoi_thoai=two)
        self.post(chat["A"], "sua", tin="m1", noi_dung="Chị xem giúp em")
        self.post(chat["A"], "thu_hoi", tin="m1")
        self.post(chat["B"], "gui", tep=[attach("tiếng.wav", VOICE, "ghi_am")], hoi_thoai=one)
        return sid, chat

    def test_two_people_with_files_round_trip(self):
        sid, chat = self.two_person_session()
        before = {pid: self.view(api) for pid, api in chat.items()}
        raw = self.save(sid)
        doc, blobs = unpack(raw)
        self.assertEqual((doc["schema"], len(doc["tep"])), ("lab-scenario/2", 4))   # The same PNG is stored once.
        self.assertEqual(sorted(blobs.values()), sorted([PNG, PDF, MP4, VOICE]))
        self.assertNotIn(b"den", json.dumps(doc["su_kien"]).encode())
        code, summary = self.upload("kiem", raw)
        self.assertEqual((code, summary["so_tin"], summary["tong"], summary["tep"]),
                         (200, 4, 6, {"anh": 2, "tep": 2, "thoai": 1}))
        self.assertNotIn("so_cuoc", summary)
        again = self.opened(raw)
        self.assertEqual(self.opened(raw), again)   # A retry after a lost reply.
        self.assertEqual(self.upload("mo", raw, name="Khác.kichban")[0], 409)
        self.assertEqual(self.lab.session(again).name, "Mẫu")
        play = self.chats(again)
        self.assertEqual(self.view(play["A"]), [])
        for position in range(4):
            self.step(again, position)
        # Recalled content shows until the recall step arrives.
        self.assertEqual([m["thu_hoi"] for m in self.view(play["B"])], [False] * 4)
        self.assertEqual(self.view(play["B"])[0]["phan"][1]["byte"], PNG)
        self.stop_server()   # The next step is still the right one after a restart.
        self.start_server()
        self.assertEqual(self.step(again, 3)["buoc"], 4)
        self.assertEqual(self.step(again, 4)["buoc"], 5)
        self.assertEqual(self.step(again, 4)["buoc"], 5)
        self.step(again, 5)
        self.assertEqual({pid: self.view(api) for pid, api in play.items()}, before)
        self.assertEqual(self.save(again), raw)

    def test_three_people_forwarding_round_trip(self):
        sid, chat = self.three_person_session()
        views = [("A", "hoi-thoai-1"), ("B", None), ("A", "hoi-thoai-2"), ("C", None)]
        before = [self.view(chat[pid], conv) for pid, conv in views]
        raw = self.save(sid)
        doc, _ = unpack(raw)
        self.assertEqual([step.get("den") for step in doc["su_kien"]], ["B", "A", "C", "C", "A", None, "A"])
        self.assertEqual(doc["su_kien"][2]["chuyen_tiep"], {"tin": "m1", "phan": ["c1", "f1"]})
        self.assertEqual(doc["su_kien"][3]["chuyen_tiep"], {"tin": "m1", "phan": ["f1"]})
        self.assertEqual(doc["su_kien"][0]["chu"], "Chị xem giúp em")   # The final wording.
        code, summary = self.upload("kiem", raw)
        self.assertEqual((code, summary["so_cuoc"], summary["so_tin"], summary["tong"], summary["tep"]),
                         (200, 2, 6, 7, {"anh": 1, "tep": 4, "thoai": 1}))
        code, data = self.upload("mo", raw)
        self.assertEqual(code, 200)
        again = data["id"]
        self.assertTrue(data["lab"].endswith("?vai=A"))
        play = self.chats(again)
        for position in range(7):
            status = self.step(again, position)
            if position == 2:
                self.assertEqual(status["hoi_thoai"], "hoi-thoai-2")
                self.assertEqual(self.view(play["C"])[-1]["noi_dung"], "Chị xem giúp em")
            if position == 3:
                self.stop_server()
                self.start_server()
        self.assertEqual(status["hoi_thoai"], "hoi-thoai-1")
        after = [self.view(play[pid], conv) for pid, conv in views]
        for old, new in zip(before, after):
            # Only the copy differs: the file carries the final wording of its source.
            for message in old:
                if message["tin"] == "m3":
                    message["noi_dung"] = "Chị xem giúp em"
                    message["phan"][0]["noi_dung"] = "Chị xem giúp em"
            self.assertEqual(new, old)
        self.assertEqual(self.save(again), raw)
        # Manual chat goes on in either conversation.
        self.post(play["B"], "gui", noi_dung="Tiếp nhé")
        self.assertEqual(len(unpack(self.save(again))[0]["su_kien"]), 8)

    def test_chat_of_a_session_from_a_file_carries_story_times_for_the_list(self):
        sid, chat = self.three_person_session()
        typed = self.ok(chat["A"] + "/trang_thai")
        self.assertNotIn("ngay_truyen", typed)
        self.assertNotIn("luc", typed["cac_hoi_thoai"][0]["tin_cuoi"])
        # The conversation between A and C ends the day before the newest step.
        days = [f"2026-03-01T21:{n:02d}" if n < 5 else f"2026-03-02T09:{n:02d}" for n in range(len(self.times(sid)))]
        code, raw = self.call("POST", ROOT + sid + "/luu", {"gio": days})
        self.assertEqual(code, 200, raw)
        again = self.opened(raw)
        play = self.chats(again)
        self.step(again, 0, every=True)
        state = self.ok(play["A"] + "/trang_thai")
        self.assertEqual(state["ngay_truyen"], "2026-03-02")
        self.assertEqual([c["tin_cuoi"]["luc"][:16] for c in state["cac_hoi_thoai"]],
                         ["2026-03-02T09:06", "2026-03-01T21:04"])
        # Like a phone's date, the story's day is the same for someone outside the newest step.
        self.assertEqual(self.ok(play["C"] + "/trang_thai")["ngay_truyen"], "2026-03-02")
        # Chat after the last step goes on from the story clock, also in the list.
        self.post(play["C"], "gui", noi_dung="Tiếp nhé", hoi_thoai="hoi-thoai-2")
        state = self.ok(play["A"] + "/trang_thai?hoi_thoai=hoi-thoai-2")
        self.assertEqual(state["cac_hoi_thoai"][1]["tin_cuoi"]["luc"], state["tin"][-1]["luc"])
        self.assertTrue(state["tin"][-1]["luc"].startswith("2026-03-02T09:0"), state["tin"][-1]["luc"])

    def test_session_list_says_how_far_a_session_from_a_file_has_played(self):
        sid, _ = self.three_person_session()
        again = self.opened(self.save(sid))

        def row(target):
            return next(s for s in self.ok("/api/phien") if s["id"] == target)

        self.assertNotIn("kich_ban", row(sid))
        self.assertEqual(row(again)["kich_ban"], {"buoc": 0, "tong": 7})
        self.step(again, 0)
        self.step(again, 1)
        self.assertEqual(row(again)["kich_ban"], {"buoc": 2, "tong": 7})
        self.step(again, 2, every=True)
        self.post(self.chats(again)["B"], "gui", noi_dung="Tiếp nhé", hoi_thoai="hoi-thoai-1")
        self.assertEqual(row(again)["kich_ban"], {"buoc": 7, "tong": 7})

    def test_time_table_hides_recalled_files(self):
        sid, chat = self.two_person_session()
        steps = self.ok(ROOT + sid + "/luu")["su_kien"]
        self.assertEqual(steps[0]["xem_truoc"], "Tin đã thu hồi")
        self.assertEqual(steps[2]["xem_truoc"], "Tin đã thu hồi")
        for step in (steps[0], steps[2]):
            self.assertNotIn("tep", step)
        self.assertNotIn("hóa đơn", json.dumps([steps[0], steps[2], steps[4]], ensure_ascii=False))
        self.assertEqual([f["dang"] for f in steps[1]["tep"]], ["pdf", "video", "anh"])
        self.assertNotIn("xem_truoc", steps[1])
        sid, _ = self.three_person_session()
        steps = self.ok(ROOT + sid + "/luu")["su_kien"]
        self.assertEqual(steps[2]["chuyen_tiep"], "m1")
        self.assertEqual((steps[2]["xem_truoc"], steps[2]["tep"][0]["ten"]), ("Chị xem giúp em", "thư.pdf"))
        self.assertNotIn("xem_truoc", steps[3])
        self.assertEqual((steps[5]["thu_hoi"], steps[5].get("den")), ("m1", "B"))
        self.assertEqual(steps[6]["tep"][0]["nguon"], "ghi_am")
        self.assertNotIn("sha256", json.dumps(steps))

    def test_long_session_uses_version_two(self):
        # Exercise the file boundary without running thousands of clock ticks.
        sid, chat = self.create(PEOPLE2)
        self.post(chat["A"], "gui", noi_dung="Một")
        session = self.lab.session(sid)
        with self.lab.lock:
            event = next(e for op in session.ops for e in op["du_lieu"].get("nen_tang", []) if e["loai"] == "tin")
            events = [dict(event, tin=f"m{i}") for i in range(1, 2002)]
            with patch.object(session, "ops", [{"du_lieu": {"nen_tang": events}}]):
                doc = scenario.export(session)
        self.assertEqual(doc["schema"], scenario.SCHEMA2)
        code, summary = self.upload("kiem", scenario.pack(doc))
        self.assertEqual((code, summary["tong"]), (200, 2001))

    def test_removed_forwarded_text_blocks_saving(self):
        sid, chat = self.create(PEOPLE3)
        self.post(chat["A"], "gui", noi_dung="Số này", tep=[attach("a.png", PNG)], hoi_thoai="hoi-thoai-1")
        self.post(chat["A"], "chuyen_tiep", tin="m1", den="hoi-thoai-2", phan=["c1", "f1"])
        self.post(chat["A"], "sua", tin="m1", noi_dung="")
        blocked = "Bước 2 chuyển tiếp phần chữ của tin 1, nhưng phần đó đã bị xóa khi sửa. Chưa lưu được."
        for body in (None, {"gio": []}):
            code, data = self.call("GET" if body is None else "POST", ROOT + sid + "/luu", body)
            self.assertEqual(code, 400)
            self.assertEqual(data["loi"], blocked + " Để lưu được, đóng vai Mây, trong cuộc với Sỏi, bấm “Thêm chú thích” "
                             "ở tin của bước 1 rồi gõ lại chữ.")
        # Following that advice is enough.
        self.post(chat["A"], "sua", tin="m1", noi_dung="Số này")
        self.save(sid)
        # A recalled source cannot be given its text back, and no way is suggested.
        self.post(chat["A"], "sua", tin="m1", noi_dung="")
        self.post(chat["A"], "thu_hoi", tin="m1")
        code, data = self.call("GET", ROOT + sid + "/luu")
        self.assertEqual((code, data["loi"]), (400, blocked + " Tin gốc đã thu hồi nên không gõ lại được chữ đó."))
        # Forwarding only the file is not affected.
        sid, chat = self.create(PEOPLE3)
        self.post(chat["A"], "gui", noi_dung="Số này", tep=[attach("a.png", PNG)], hoi_thoai="hoi-thoai-1")
        self.post(chat["A"], "chuyen_tiep", tin="m1", den="hoi-thoai-2", phan=["f1"])
        self.post(chat["A"], "sua", tin="m1", noi_dung="")
        raw = self.save(sid)
        again = self.opened(raw)
        self.step(again, 0, True)
        self.assertEqual(self.save(again), raw)

    def test_lost_bytes_are_named_before_saving(self):
        sid, chat = self.create(PEOPLE2)
        self.post(chat["A"], "gui", noi_dung="Một")
        self.post(chat["B"], "gui", tep=[attach("hoa-don.png", PNG)])
        self.lab.store.db.execute("UPDATE tep SET du_lieu=?", (b"x" * len(PNG),))
        for body in (None, {"gio": [None, None]}):
            if body:
                body["gio"] = ["2026-01-05T09:00", "2026-01-05T09:01"]
            code, data = self.call("GET" if body is None else "POST", ROOT + sid + "/luu", body)
            self.assertEqual(code, 400)
            self.assertEqual(data["loi"], "Bước 2: hoa-don.png đã bị đổi trong kho. Hãy gửi lại tệp gốc rồi thử lưu lại.")
        self.post(chat["B"], "thu_hoi", tin="m2")
        code, data = self.call("GET", ROOT + sid + "/luu")
        self.assertEqual(code, 400)
        self.assertNotIn("hoa-don", data["loi"])
        self.assertIn("Bước 2", data["loi"])

    def test_lost_bytes_stop_playback_at_the_step_that_needs_them(self):
        sid, chat = self.create(PEOPLE2)
        self.post(chat["A"], "gui", noi_dung="Một")
        self.post(chat["B"], "gui", noi_dung="Hai", tep=[attach("hoa-don.png", PNG)])
        play = self.opened(self.save(sid))
        self.step(play, 0)
        chats, store = self.chats(play), self.lab.store
        before = self.view(chats["A"])
        for damage in ("UPDATE tep SET du_lieu=x'00'", "DELETE FROM tep"):
            store.db.execute("PRAGMA foreign_keys=OFF")
            store.db.execute(damage)
            for every in (False, True):
                code, data = self.call("POST", ROOT + play + "/phat", {"buoc": 1, "het": every})
                self.assertEqual((code, data["loi"]),
                                 (400, "Bước 2: một tệp không còn đủ dữ liệu trong Lab nên chưa hiện được."))
                # Nothing of the step reaches the chat, and playback stays where it was.
                self.assertEqual(self.view(chats["A"]), before)
                self.assertEqual(store.sessions()[0]["kich_ban"], {"buoc": 1, "tong": 2})

    def empty_store(self):
        self.stop_server()
        self.tmp.cleanup()
        self.tmp = tempfile.TemporaryDirectory()
        self.start_server()

    def assert_nothing_stored(self):
        db = self.lab.store.db
        self.assertEqual(self.lab.store.sessions(), [])
        for table in ("tep", "tep_cho", "kich_ban", "thao_tac"):
            self.assertEqual(db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0], 0, table)

    def test_damaged_and_hostile_files_create_nothing(self):
        sid, chat = self.create(PEOPLE2)
        self.post(chat["A"], "gui", tep=[attach("hoa-don.png", PNG), attach("phiếu.pdf", PDF)])
        raw = self.save(sid)
        doc, blobs = unpack(raw)
        png, pdf = (item["sha256"] for item in doc["tep"])
        self.empty_store()

        def changed(edit):
            copy = deepcopy(doc)
            edit(copy)
            return repack(copy, blobs)

        files = lambda d: d["su_kien"][0]["tep"]
        text = json.dumps(doc, ensure_ascii=False).encode()
        cases = [
            (raw[:-1], "Bước 1 thiếu hoặc hỏng phiếu.pdf. Hãy chọn bản gốc của tệp."),
            (raw[:-len(PDF) - 1], "Bước 1 thiếu hoặc hỏng hoa-don.png."),
            (repack(doc, {**blobs, png: b"\0" * len(PNG)}), "Bước 1 thiếu hoặc hỏng hoa-don.png."),
            (raw.replace(PDF, b""), "Bước 1 thiếu hoặc hỏng phiếu.pdf."),
            (raw + b"\0", "bị cắt hoặc hỏng"),
            (raw[:12], "bị cắt hoặc hỏng"),
            (raw[:40], "bị cắt hoặc hỏng"),
            (scenario.MAGIC + (2 ** 63).to_bytes(8, "big") + b"{}", "bị cắt hoặc hỏng"),
            (scenario.MAGIC + (1).to_bytes(8, "big") + b"\xff", "bị cắt hoặc hỏng"),
            (changed(lambda d: d["tep"][0].update(kieu="application/pdf")), "Bước 1 thiếu hoặc hỏng hoa-don.png."),
            (changed(lambda d: d["tep"][0].update(kich_thuoc=10 * 1024 * 1024 + 1)), "Tệp quá lớn."),
            (changed(lambda d: d["tep"][0].update(kich_thuoc=True)), "không phải tệp hội thoại"),
            (changed(lambda d: d["tep"][0].update(sha256="../../etc/passwd")), "không phải tệp hội thoại"),
            (changed(lambda d: d["tep"][0].update(ten="../x")), "không phải tệp hội thoại"),
            (changed(lambda d: d["tep"].append(d["tep"][0])), "không phải tệp hội thoại"),
            (changed(lambda d: files(d).pop()), "dữ liệu không thuộc tin nào"),
            (changed(lambda d: files(d)[0].update(sha256="0" * 64)), "không có trong danh sách"),
            (changed(lambda d: files(d)[0].update(ten="../x.png")), "tên tệp không hợp lệ"),
            (changed(lambda d: files(d)[0].update(ten="a\u202e.png")), "tên tệp không hợp lệ"),
            (changed(lambda d: files(d)[0].update(ten="x" * 121)), "tên tệp không hợp lệ"),
            (changed(lambda d: files(d)[0].update(nguon="ghi_am")), "tin thoại không phải tệp âm thanh"),
            (changed(lambda d: files(d)[0].update(duong_dan="/x")), "không có trong danh sách"),
            (changed(lambda d: files(d).extend([files(d)[0]] * 9)), "từ 1 đến 10 tệp"),
            (changed(lambda d: d["su_kien"][0].update(chu=" ")), "Bước 1 cần"),
            (changed(lambda d: d["su_kien"][0].update(chuyen_tiep={"tin": "m1", "phan": ["f1"]})), "Bước 1"),
            (changed(lambda d: d["su_kien"][0].update(den="B")), "phần chưa hỗ trợ"),
            (changed(lambda d: d.update(schema="lab-scenario/3")), "không phải tệp hội thoại"),
            (changed(lambda d: d["nguoi"].append({"id": "C", "ten": "C"})), "Bước 1 ghi sai người nhận"),
            (changed(lambda d: [p.pop("bao_ve") for p in d["nguoi"]]), "được bảo vệ"),
            (scenario.MAGIC + (len(text) + 14).to_bytes(8, "big") + text.replace(b'{', b'{"hu_cau":true,', 1)
             + b"".join(blobs.values()), "bị lặp"),
            (repack(doc, blobs).replace(b'"schema": "lab-scenario/2"', b'"schema": "lab-scenario/1"'), "không phải"),
            (b"x" * (scenario.MAX_BYTES + 1), "Tệp quá lớn."),
            (b"\x89PNG\r\n\x1a\n\xff", "Không đọc được tệp"),
        ]
        for number, (bad, reason) in enumerate(cases):
            with self.subTest(number=number, reason=reason):
                for action in ("kiem", "mo"):
                    code, data = self.upload(action, bad)
                    self.assertEqual(code, 400, data)
                    self.assertIn(reason, data["loi"])
        self.assert_nothing_stored()
        # A JSON route never accepts version 2: its bytes would be missing.
        self.assertEqual(self.call("POST", ROOT + "mo", {"tep": json.dumps(doc), "ma_yeu_cau": "j"})[0], 400)
        connection = HTTPConnection("127.0.0.1", self.httpd.server_address[1], timeout=10)
        self.addCleanup(connection.close)
        connection.putrequest("POST", ROOT + "kiem")
        connection.putheader("Content-Type", "application/octet-stream")
        connection.putheader("Content-Length", str(10 * scenario.MAX_PACKAGE))
        connection.putheader("Cookie", f"lab_dk={self.key}")
        connection.endheaders()
        response = connection.getresponse()
        self.assertEqual((response.status, json.loads(response.read())["loi"]), (413, scenario.TOO_LARGE))
        self.assert_nothing_stored()
        self.assertEqual(self.upload("mo", raw)[0], 200)

    def test_an_empty_file_is_named_plainly(self):
        for raw in (b"", b" \n", "\ufeff".encode()):
            for action in ("kiem", "mo"):
                self.assertEqual(self.upload(action, raw),
                                 (400, {"loi": "Tệp này trống. Hãy chọn tệp đã lưu bằng nút Lưu thành tệp."}), (raw, action))

    def test_limits_of_one_message_and_one_session(self):
        person = [{"id": "A", "ten": "A", "bao_ve": True}, {"id": "B", "ten": "B"}]
        size = 10 * 1024 * 1024
        item = lambda i, size=size: {"sha256": f"{i:064x}", "kich_thuoc": size, "kieu": "image/png"}
        doc = {"schema": scenario.SCHEMA2, "hu_cau": True, "mui_gio": "+07:00", "nguoi": person, "tep": [], "su_kien": []}
        refs = lambda items: [{"sha256": x["sha256"], "ten": "a.png"} for x in items]

        def check(groups):
            doc["tep"] = [x for group in groups for x in group]
            doc["su_kien"] = [{"tu": "A", "luc": "2026-01-05T09:00", "tin": f"m{i}", "tep": refs(group)}
                              for i, group in enumerate(groups, 1)]
            scenario.validate(doc)

        pairs = [[item(i), item(i + 1)] for i in range(0, 20, 2)]
        check(pairs)   # Exactly 200 MiB.
        with self.assertRaisesRegex(scenario.Invalid, "Tệp quá lớn"):
            check(pairs + [[item(99, 1)]])
        with self.assertRaisesRegex(scenario.Invalid, "25 MiB"):
            check([[item(1), item(2), item(3)]])

    def test_failed_opening_leaves_no_bytes(self):
        sid, chat = self.create(PEOPLE2)
        self.post(chat["A"], "gui", tep=[attach("a.png", PNG), attach("b.pdf", PDF)])
        raw = self.save(sid)
        png, pdf = (item["sha256"] for item in unpack(raw)[0]["tep"])
        self.empty_store()
        with patch.object(self.lab.runs, "_choose", side_effect=RuntimeError("setup")):
            code, data = self.upload("mo", raw)
        self.assertEqual((code, data["loi"]), (500, "Không xử lý được tệp. Hãy thử lại."))
        self.assert_nothing_stored()
        # A stop in the middle of an opening is cleaned up on the next start. Bytes in use by then stay.
        sid, chat = self.create(PEOPLE2)
        self.post(chat["A"], "gui", tep=[attach("a.png", PNG)])
        db = self.lab.store.db
        db.execute("INSERT INTO tep VALUES (?,?,?,?)", (pdf, len(PDF), "application/pdf", PDF))
        db.executemany("INSERT INTO tep_cho VALUES (?)", [(png,), (pdf,)])
        self.stop_server()
        self.start_server()
        db = self.lab.store.db
        self.assertEqual([row[0] for row in db.execute("SELECT sha256 FROM tep")], [png])
        self.assertEqual(db.execute("SELECT COUNT(*) FROM tep_cho").fetchone()[0], 0)
        self.opened(raw)

    @unittest.skipUnless(os.environ.get("LAB_BIG"), "Set LAB_BIG=1 to run the 200 MiB round trip.")
    def test_two_hundred_mib_round_trip(self):
        size = 10 * 1024 * 1024
        sid, chat = self.create(PEOPLE2)
        for i in range(20):
            head = f"%PDF-1.4\n%{i:02d}\n".encode()
            self.post(chat["A"], "gui", tep=[attach(f"giay-{i}.pdf", head + os.urandom(size - len(head)))])
        raw = self.save(sid)
        self.assertGreater(len(raw), 20 * size)
        self.empty_store()
        self.assertEqual(self.upload("kiem", raw)[0], 200)
        again = self.opened(raw)
        self.step(again, 0, True)
        self.assertEqual(self.save(again), raw)

    def test_opening_and_saving_do_not_hold_the_lab_lock(self):
        sid, chat = self.create(PEOPLE2)
        self.post(chat["A"], "gui", tep=[attach("a.png", PNG)])
        raw = self.save(sid)
        read, holds = scenario.read, []

        def checked(stream, size):
            holds.append(self.lab.lock._is_owned())
            return read(stream, size)

        with patch.object(scenario, "read", checked):
            self.upload("kiem", raw)
        self.assertEqual(holds, [False])


class ProcessorInput(HttpBase):
    mode = TEST

    def setUp(self):
        super().setUp()
        self.inputs = []
        step = Probe.step

        def capture(probe, ctx):
            result = step(probe, ctx)
            self.inputs.append(deepcopy((ctx.moc, ctx.su_kien, ctx.lich_su, ctx.hoi_thoai,
                                         ctx.nho.moc, ctx.nho.reads, sorted(ctx.nho.writes))))
            return result

        hook = patch.object(Probe, "step", capture)
        hook.start()
        self.addCleanup(hook.stop)

    def wait_for(self, count):
        end = time.monotonic() + 10
        while len(self.inputs) < count and time.monotonic() < end:
            time.sleep(.01)
        self.assertEqual(len(self.inputs), count)

    upload, opened = Files.upload, Files.opened
    ok, create, chats, post, times, save, step = (Files.ok, Files.create, Files.chats, Files.post, Files.times,
                                                   Files.save, Files.step)

    def delivered_times(self, sid):
        with self.lab.lock:
            count = len(platform_events(self.lab.session(sid)))
        self.wait_for(count)
        found = []

        def collect(value):
            if isinstance(value, dict):
                found.extend([value["luc"]] if "luc" in value else [])
                value = value.values()
            if isinstance(value, (list, tuple, type({}.values()))):
                for item in value:
                    collect(item)

        for _, event, history, *_ in self.inputs:
            rows = [row for row in [event, *history] if row.get("loai") != "mo_hoi_thoai"]
            self.assertEqual([row for row in rows if "luc" not in row], [])
        collect(self.inputs)
        self.inputs = []
        return found

    def test_edited_and_file_messages_of_three_people_give_minute_times(self):
        sid, chat = self.create(PEOPLE3)
        one, two = "hoi-thoai-1", "hoi-thoai-2"
        self.post(chat["A"], "gui", noi_dung="Xem", tep=[attach("a.png", PNG)], hoi_thoai=one)
        self.post(chat["C"], "gui", noi_dung="Chào", hoi_thoai=two)
        self.post(chat["A"], "sua", tin="m1", noi_dung="Xem giúp")
        self.post(chat["A"], "chuyen_tiep", tin="m1", den=two, phan=["c1", "f1"])
        self.post(chat["B"], "gui", tep=[attach("t.wav", VOICE, "ghi_am")], hoi_thoai=one)
        self.post(chat["A"], "thu_hoi", tin="m1")
        typed = self.delivered_times(sid)
        again = self.opened(self.save(sid))
        self.step(again, 0, True)
        for found in (typed, self.delivered_times(again)):
            self.assertGreater(len(found), 8)
            for value in found:
                self.assertRegex(value, re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}\+07:00$"))

    def test_same_input_step_by_step_and_all_at_once(self):
        people = [{"id": pid, "ten": p["ten"], **({"bao_ve": True} if p.get("bao_ve") else {})}
                  for pid, p in zip("ABC", PEOPLE3)]
        sha = scenario.protocol.sha256(PNG)
        doc = {"schema": scenario.SCHEMA2, "hu_cau": True, "mui_gio": "+07:00", "nguoi": people,
               "tep": [{"sha256": sha, "kich_thuoc": len(PNG), "kieu": "image/png"}], "su_kien": [
                   {"tu": "A", "den": "B", "luc": "2026-01-05T09:00", "tin": "m1", "chu": "Xem",
                    "tep": [{"sha256": sha, "ten": "tên-riêng.png"}]},
                   {"tu": "A", "den": "C", "luc": "2026-01-05T09:01", "tin": "m2",
                    "chuyen_tiep": {"tin": "m1", "phan": ["c1", "f1"]}},
                   {"tu": "A", "luc": "2026-01-06T09:00", "thu_hoi": "m1"},
                   {"tu": "C", "den": "A", "luc": "2026-01-06T09:05", "tin": "m3", "chu": "Chưa hiện"}]}
        raw = repack(doc, {sha: PNG})
        first = self.opened(raw, "one")
        path = ROOT + first + "/phat"
        for position in range(4):
            self.assertEqual(self.call("POST", path, {"buoc": position, "het": False})[0], 200)
            if position == 2:
                self.wait_for(5)
                self.assertNotIn("Chưa hiện", str(self.inputs))
        with self.lab.lock:
            count = len(platform_events(self.lab.session(first)))
        self.wait_for(count)
        one, self.inputs = self.inputs, []
        second = self.opened(raw, "all")
        self.assertEqual(self.call("POST", ROOT + second + "/phat", {"buoc": 0, "het": True})[0], 200)
        self.wait_for(count)
        by_chat = lambda row: row[1]["hoi_thoai"]
        self.assertEqual(sorted(self.inputs, key=by_chat), sorted(one, key=by_chat))
        for hidden in ("tên-riêng", "Mẫu", "kichban", "lab-scenario"):
            self.assertNotIn(hidden, str(one))


if __name__ == "__main__":
    unittest.main()

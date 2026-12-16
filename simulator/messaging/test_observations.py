"""Check per-part delivery from local Lab exports."""

import json
from pathlib import Path
import unittest

from experiments.media_scope_probe import sign_png
from simulator.lab.session import FORMAT3, Session, Store
from simulator.messaging.observations import ObservationReplay
from simulator.messaging.replay import v1_stream


class ObservationReplayTests(unittest.TestCase):
    def setUp(self):
        store = Store(":memory:")
        self.addCleanup(store.close)
        self.session = Session.create(
            store, people=[{"ten": "Mây", "bao_ve": True}, {"ten": "Sỏi"}, {"ten": "Bút", "bao_ve": True}],
            dinh_dang=FORMAT3,
        )
        self.session.tick()

    def send(self, image, permissions=None):
        tin = self.session.send("B", "Bảng phí của Mây", "bang-phi",
                                files=[{"ten": "bang-phi.png", "du_lieu": image}],
                                permissions=permissions)["tin"]
        self.session.tick()
        return tin

    def permission(self, tin, enabled, request):
        self.session.permission("B", tin, enabled, request, phan="f1")
        self.session.tick()

    def first_message(self, replay):
        self.assertEqual(next(replay)["hoi_thoai"], "hoi-thoai-1")
        self.assertEqual(next(replay)["hoi_thoai"], "hoi-thoai-2")
        frame = next(replay)
        self.assertEqual(frame["loai"], "tin")
        return frame

    def test_revoke_restore_replace_and_withdraw_image(self):
        image = sign_png("A", "B")
        tin = self.send(image)
        self.permission(tin, False, "thu-quyen")
        self.permission(tin, True, "cap-lai")
        self.session.edit("B", tin, "Bảng phí đã giải thích", "sua")
        self.session.tick()
        self.session.withdraw("B", tin, "thu-hoi")
        self.session.tick()
        stream = self.session.export_platform()
        replay = ObservationReplay(stream)

        sent = self.first_message(replay)
        text_ref, image_ref = [row["tham_chieu"] for row in sent["nhan"]]
        self.assertEqual(replay.read(text_ref), "Bảng phí của Mây")
        self.assertEqual(replay.read(image_ref), image)
        revoked = next(replay)
        self.assertEqual(revoked["nhan"], [])
        self.assertEqual(revoked["bi_che"], ["f1"])
        self.assertEqual(revoked["mat"], [{"tham_chieu": image_ref, "ly_do": "khong_co_quyen"}])
        self.assertEqual(replay.read(text_ref), "Bảng phí của Mây")
        with self.assertRaises(PermissionError):
            replay.read(image_ref)
        revived = next(replay)["nhan"][0]["tham_chieu"]
        self.assertEqual(revived["ban"], image_ref["ban"])
        self.assertNotEqual(revived["lan_giao"], image_ref["lan_giao"])
        self.assertFalse(replay.is_current(image_ref))
        self.assertEqual(replay.read(revived), image)
        edited = next(replay)
        self.assertEqual([lost["ly_do"] for lost in edited["mat"]], ["doi_ban", "doi_ban"])
        self.assertFalse(replay.is_current(revived))
        changed_text, changed_image = [row["tham_chieu"] for row in edited["nhan"]]
        self.assertEqual(replay.read(changed_text), "Bảng phí đã giải thích")
        self.assertEqual(replay.read(changed_image), image)
        self.assertEqual(next(replay)["mat"], [
            {"tham_chieu": changed_text, "ly_do": "tin_da_thu_hoi"},
            {"tham_chieu": changed_image, "ly_do": "tin_da_thu_hoi"},
        ])
        self.assertFalse(replay.is_current(changed_image))
        self.assertEqual(list(replay), [])
        _, _, v1 = v1_stream(stream)
        self.assertEqual(v1.produced[revoked["su_kien"]], [])
        self.assertEqual(v1.produced[revived["lan_giao"]], [])

    def test_same_bytes_do_not_bypass_source_permission(self):
        sample = Path(__file__).with_name("mau") / "tin-thoai-hu-cau.wav"
        audio = sample.read_bytes()
        tin = self.session.send("B", "", "tin-thoai", files=[{"ten": sample.name, "du_lieu": audio}],
                                permissions={"f1": False})["tin"]
        self.session.tick()
        self.session.forward("A", tin, "hoi-thoai-2", ["f1"], "chuyen-tiep", permissions={"f1": True})
        self.session.tick()
        replay = ObservationReplay(self.session.export_platform())
        sent = self.first_message(replay)
        self.assertEqual(sent["nhan"], [])
        self.assertEqual(sent["bi_che"], ["f1"])
        self.assertNotIn(sample.name, json.dumps(sent))
        forwarded = next(replay)
        ref = forwarded["nhan"][0]["tham_chieu"]
        self.assertEqual(ref["hoi_thoai"], "hoi-thoai-2")
        self.assertEqual(replay.read(ref), audio)
        with self.assertRaises(PermissionError):
            replay.read({**ref, "tin": tin, "hoi_thoai": "hoi-thoai-1"})
        with self.assertRaises(PermissionError):
            replay.read({**ref, "hoi_thoai": "hoi-thoai-1"})

    def test_switching_sessions_cannot_read_the_same_local_reference(self):
        self.send(sign_png("A", "B"))
        stream = self.session.export_platform()
        replay = ObservationReplay(stream)
        ref = self.first_message(replay)["nhan"][1]["tham_chieu"]
        other = ObservationReplay({**stream, "phien": "phien-hu-cau-khac"})
        current_ref = self.first_message(other)["nhan"][1]["tham_chieu"]
        self.assertEqual({**ref, "phien": current_ref["phien"]}, current_ref)
        self.assertFalse(other.is_current(ref))
        self.assertFalse(other.is_current({"tin": []}))
        with self.assertRaises(PermissionError):
            other.read(ref)

    def test_asset_without_verified_bytes_is_not_readable(self):
        self.send(sign_png("B", "A"))
        stream = self.session.export_platform(with_bytes=False)
        replay = ObservationReplay(stream)
        ref = self.first_message(replay)["nhan"][1]["tham_chieu"]
        with self.assertRaises(FileNotFoundError):
            replay.read(ref)

    def test_rejects_delayed_input_before_replaying(self):
        self.send(sign_png("B", "A"))
        self.session.tick()
        stream = self.session.export_platform()
        stream["su_kien"][-1]["gio_giao"] += 1
        with self.assertRaisesRegex(ValueError, "within the emission tick"):
            ObservationReplay(stream)


if __name__ == "__main__":
    unittest.main()

"""Small technical cases for the V2 graph and retrieval contract."""

import unittest
from collections import Counter

from simulator.lab.v2_graph import select


def source(source_id, text, *, message=None, reply="", kind="text", sender="A"):
    return dict(id=source_id, sender=sender, text=text, message=message or source_id, reply=reply, kind=kind)


class Graph(unittest.TestCase):
    def test_edited_source_kept_for_both_passes(self):
        rows = [source(str(i), str(i)) for i in range(12)]
        for query in ("", "6"):
            chosen = select(rows, query, focus="0")["selected"]
            self.assertEqual(len(chosen), 8)
            self.assertIn("0", chosen)
            self.assertIn("11", chosen)

    def test_links_have_visible_endpoints_and_rebuild_after_removal(self):
        image = source("scan", "Phiếu PN-4821. Bàn giao thiết bị.", kind="image")
        bridge = source("bridge", "Kiểm tra pn-4821.")
        text = source("latest-text", "Mình xem nhé.", message="latest", reply="bridge")
        attachment = source("latest-image", "Ảnh bìa.", message="latest", reply="bridge", kind="image")
        rows = [image, bridge, text, attachment]
        result = select(rows)
        self.assertEqual(result["selected"], ["scan", "bridge", "latest-text", "latest-image"])
        self.assertEqual({(e["a"], e["b"], e["reason"]) for e in result["edges"]}, {
            ("scan", "bridge", "Cùng mã hoặc dãy số «pn-4821»"),
            ("bridge", "latest-text", "Trả lời tin nhắn"),
            ("latest-text", "latest-image", "Cùng tin nhắn"),
        })
        rebuilt = select([image, text, attachment], "PN-4821")
        self.assertEqual(rebuilt["edges"], [{"a": "latest-text", "b": "latest-image", "reason": "Cùng tin nhắn"}])
        self.assertNotIn("bridge", rebuilt["selected"])
        self.assertEqual(select([]), {"edges": [], "selected": []})

    def test_shared_phrase_and_sender_alone(self):
        rows = [
            source("scan", "Danh sách máy chiếu", kind="image"),
            source("weather", "Trời có mưa"),
            source("question", "Ai cần MÁY CHIẾU?", sender="B"),
        ]
        self.assertEqual(select(rows)["edges"], [
            {"a": "scan", "b": "question", "reason": "Cùng cụm từ «máy chiếu»"},
        ])

    def test_repeated_cues_do_not_flood_and_latest_part_survives(self):
        rows = [source(f"s{i}", "Máy chiếu PX-4492") for i in range(24)]
        result = select(rows)
        degrees = Counter(end for edge in result["edges"] for end in (edge["a"], edge["b"]))
        self.assertTrue(degrees)
        self.assertLessEqual(max(degrees.values()), 4)
        self.assertTrue(all("PX-4492".lower() in edge["reason"] for edge in result["edges"]))
        self.assertEqual(len(result["selected"]), 8)
        self.assertEqual(result["selected"][-1], "s23")
        self.assertEqual(result, select(rows))

    def test_supplemental_query_finds_old_image_and_keeps_latest_turn(self):
        scan = source("scan", "Biên bản JS-9201 của tổ A", kind="image")
        unrelated = [source(f"s{i}", "Trời có gió") for i in range(10)]
        latest = [source("caption", "Mình gửi tiếp nhé", message="latest")]
        latest += [source(f"img{i}", "Ảnh bìa", message="latest", kind="image") for i in range(9)]
        rows = [scan, *unrelated, *latest]
        original = select(rows)
        self.assertNotIn("scan", original["selected"])
        found = select(rows, "biên bản JS-9201")
        self.assertEqual(found["edges"], original["edges"])
        self.assertLessEqual(len(found["selected"]), 8)
        self.assertTrue({"scan", "s9", "caption", "img8"}.issubset(found["selected"]))
        self.assertEqual(found["selected"], [row["id"] for row in rows if row["id"] in found["selected"]])
        self.assertEqual(select(rows, "từ-khóa-vắng"), original)

    def test_reserves_room_for_linked_correction_two_hops_away(self):
        original = source("old", "Phiếu QC-4109 đã gửi.")
        bridge = source("bridge", "Mình đã xem.", reply="old")
        recent = [source(f"p{n}-{i}", f"Phiếu PX-{n}") for n in range(4492, 4495) for i in range(2)]
        latest = [source(f"latest{i}", f"Mã PX-{n}", message="latest", reply="bridge")
                  for i, n in enumerate(range(4492, 4495))]
        rows = [original, bridge, *recent, *latest]
        self.assertNotIn("old", select(rows)["selected"])
        correction = dict(original, text="Đính chính, phiếu QC-4109 đã hủy.")
        found = select([correction, *rows[1:]])["selected"]
        self.assertIn("old", found)
        self.assertEqual(found[-3:], ["latest0", "latest1", "latest2"])
        self.assertEqual(len(found), 8)


if __name__ == "__main__":
    unittest.main()

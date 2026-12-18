import json
import unittest
from unittest.mock import Mock

from simulator.lab.v3_association import AssociationError, associate, score_clef_pairs


def projected(source_id, text="", kind="text", reply=""):
    return {"id": source_id, "message": source_id.split(".")[0], "reply": reply,
            "sender": "A", "kind": kind, "text": text}


def link(a, b, *context, status="supported", relation="reference", reason="Chi tiết đối chiếu"):
    return {"a": a, "b": b, "relation": relation, "status": status, "reason": reason,
            "evidence": [{"id": sid, "cue": f"Chi tiết {index}"} for index, sid in enumerate((a, b, *context))]}


class AssociationTest(unittest.TestCase):
    def test_direct_images_keep_component_identity_and_competing_references(self):
        left, right, text_id = "m1.v1.f1", "m1.v1.f2", "m2.v1.t"
        rows = [projected(left, "OCR to exclude", "image"), projected(right, "", "image"),
                dict(projected(text_id, "Cái dài kia", reply="m1"), previous_status="exclude this assessment")]
        images = {right: {"data": b"right", "mime": "image/webp"},
                  left: {"data": b"left", "mime": "image/png"}}

        def fake_infer(prompt, originals, schema):
            self.assertEqual(list(originals), [left, right])
            self.assertEqual(originals, images)
            sent = json.loads(prompt.rsplit("\nDữ liệu nguồn (JSON):\n", 1)[1])
            self.assertEqual([row["id"] for row in sent], [left, right, text_id])
            self.assertEqual(sent[-1]["reply"], "m1")
            self.assertNotIn("text", sent[0])
            self.assertNotIn("exclude this assessment", prompt)
            self.assertEqual(schema["properties"]["links"]["items"]["properties"]["a"]["enum"],
                             [left, right, text_id])
            return {"links": [link(text_id, left, status="hypothesis"), link(text_id, right, status="hypothesis"),
                              link(left, right, status="hypothesis", relation="same_referent", reason="Hai góc nhìn"),
                              link(left, right, status="hypothesis", relation="contrast", reason="Hai bản khác nhau")]}

        links = associate(rows, images, fake_infer)
        self.assertEqual([(row["a"], row["b"], row["status"]) for row in links],
                         [(text_id, left, "hypothesis"), (text_id, right, "hypothesis"),
                          (left, right, "hypothesis"), (left, right, "hypothesis")])
        self.assertEqual(links[0]["support"], [text_id, left])
        self.assertEqual([row["reason"] for row in links[2:]], ["Hai góc nhìn", "Hai bản khác nhau"])

    def test_late_source_links_old_endpoints_and_later_snapshot_can_drop_link(self):
        a, b, bridge, correction = "m1.v1.t", "m2.v1.t", "m3.v1.t", "m4.v1.t"
        rows = [projected(a, "Hoa"), projected(b, "Nắng"), projected(bridge, "Hai tên của một thuyền"),
                projected(correction, "Đính chính: hai thuyền khác nhau")]
        infer = Mock(side_effect=[{"links": []}, {"links": [link(a, b, bridge, relation="same_referent")]},
                                  {"links": [link(a, b, bridge, correction, relation="contrast")]}, {"links": []}])

        self.assertEqual(associate(rows[:2], {}, infer), [])
        [old_pair] = associate(rows[:3], {}, infer)
        self.assertEqual((old_pair["a"], old_pair["b"], old_pair["support"]), (a, b, [a, b, bridge]))
        [revised] = associate(rows, {}, infer)
        self.assertEqual(revised["relation"], "contrast")
        self.assertEqual(revised["support"], [a, b, bridge, correction])
        self.assertEqual(associate(rows[:2], {}, infer), [])
        self.assertNotIn(bridge, infer.call_args.args[0])

    def test_incomplete_or_stale_image_sets_never_dispatch(self):
        sid = "m1.v2.f1"
        rows = [projected(sid, kind="image"), projected("m2.v1.t", "Chữ")]
        photo = {"data": b"pixels", "mime": "image/png"}
        infer = Mock()
        for images in ({}, {"m1.v1.f1": photo}, {sid: photo, "m1.v1.f2": photo}):
            with self.subTest(images=images), self.assertRaises(AssociationError):
                associate(rows, images, infer)
        self.assertEqual(associate(rows[1:], {}, infer), [])
        infer.assert_not_called()

    def test_invalid_model_provenance_fails_the_snapshot(self):
        a, b = "m1.v1.t", "m2.v2.t"
        rows = [projected(a), projected(b)]
        invalid = [link(a, b, "m2.v1.t"), link(a, b, a), link(a, a),
                   dict(link(a, b), evidence=[{"id": a, "cue": "Some cue"}]),
                   dict(link(a, b), risk="Excluded from System 1")]
        for item in invalid:
            with self.subTest(item=item), self.assertRaises(AssociationError):
                associate(rows, {}, Mock(return_value={"links": [link(a, b), item]}))

    def test_clef_comparator_preserves_uncertainty_and_order_without_graph_links(self):
        a, b, c = "m1.v1.f1", "m1.v1.f2", "m2.v1.t"
        rows = [projected(a, kind="image"), projected(b, kind="image"), projected(c, "Cái dài kia")]
        images = {b: {"data": b"b", "mime": "image/png"}, a: {"data": b"a", "mime": "image/jpeg"}}
        unclear = {"related": 0.15, "unrelated": 0.05, "undetermined": 0.8}
        related = {"related": 0.85, "unrelated": 0.05, "undetermined": 0.1}
        decide = Mock(return_value={"answers": {"q1": {"probabilities": related}, "q0": {"probabilities": unclear}}})

        self.assertEqual(score_clef_pairs(rows, images, [(c, a), (c, b)], decide),
                         [{"a": c, "b": a, "probabilities": unclear}, {"a": c, "b": b, "probabilities": related}])
        [payload] = decide.call_args.args
        self.assertEqual(payload["state"]["image_order"], [a, b])
        self.assertEqual(payload["images"], ["data:image/jpeg;base64,YQ==", "data:image/png;base64,Yg=="])
        self.assertEqual(payload["questions"]["q0"]["type"], "choice")
        with self.assertRaises(AssociationError):
            score_clef_pairs(rows, images, [(c, a)], Mock(return_value={"answers": {}}))


if __name__ == "__main__":
    unittest.main()

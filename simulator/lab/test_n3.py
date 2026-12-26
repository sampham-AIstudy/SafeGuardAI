"""Isolation at the actual processor boundary, including service calls."""
import json
from unittest.mock import patch

from simulator.lab.test_core_runs import Base, H1, PNG, TestProcessor

H2 = "hoi-thoai-2"
PHOTO = [{"ten": "x.png", "du_lieu": PNG}]


class Separate(Base):
    def observe(self, target, noise):
        other = H2 if target == H1 else H1
        seen = []
        step = TestProcessor.step

        def watch(processor, ctx):
            if ctx.su_kien["hoi_thoai"] != target:
                ctx.nho.put("foreign", "other")
                return step(processor, ctx)
            processor.dau = "fixed-run"
            result = step(processor, ctx)
            files = [ctx.doc_tep(f"m{i}", 1, "f1") is not None for i in range(1, 6)]
            seen.append(json.dumps([ctx.moc, ctx.hoi_thoai, ctx.su_kien, ctx.lich_su, ctx.nho.get("foreign"),
                                    sorted(ctx.nho.keys()), ctx.nho.reads, files, result], sort_keys=True).encode())
            return result

        with patch.object(TestProcessor, "step", watch), patch("time.time_ns", return_value=1780000000000000000):
            s = self.create()
            if noise:
                self.send(s, "A", "elsewhere", files=PHOTO, conv=other)
                self.edit(s, "A", "m1", "different")
                with self.lab.lock:
                    s.withdraw("A", "m1", "withdraw")
                    self.lab.runs.after_change(s)
                self.send(s, "A", "other", files=PHOTO, conv=other)
                self.caught_up(s, "thu-a")
            self.send(s, "A", "here", conv=target)
            self.send(s, "A", "photo", files=PHOTO, conv=target)
            self.caught_up(s, "thu-a")
        self.assertEqual(len(seen), 3)
        return seen

    def test_bytes_both_ways(self):
        for target in (H1, H2):
            with self.subTest(target=target):
                self.assertEqual(self.observe(target, False), self.observe(target, True))

    def test_previous_shared_run_cannot_be_inspected_as_isolated(self):
        s = self.create()
        self.send(s, "C", "old", conv=H2)
        self.caught_up(s, "thu-a")
        self.select(s, "thu-b")
        self.caught_up(s, "thu-b")
        with self.lab.lock:
            self.lab.store.db.execute("DELETE FROM core_rieng WHERE luot LIKE 'thu-a-%'")
        self.lab.close()
        self.lab = self.open_lab()
        s = self.lab.session(s.id)
        self.caught_up(s, "thu-b")
        runs = self.lab.runs
        with self.lab.lock:
            self.assertEqual(runs.step_view(s, "thu-a", 3, True)["ly_do"], "lich_su_chung_cu")
            self.assertTrue(all(r["trang_thai"] == "chua_xu_ly" for r in runs.steps(s, "thu-a")["buoc"]))
            self.assertFalse(runs.decisions(s, "thu-a")["quyet_dinh"])
        self.select(s, "thu-a")
        self.caught_up(s, "thu-a")
        with self.lab.lock:
            rebuilt = runs.step_view(s, "thu-a", 3, True)
            self.assertEqual(rebuilt["che_do_xu_ly"], "dung_lai")
            self.assertEqual(rebuilt["dau_vao"]["moc"], 2)

    def test_stalled_then_failed_conversation_does_not_hold_the_other(self):
        s = self.create()
        self.caught_up(s, "thu-a")
        self.holds.hold("thu-a", 3)
        self.failing.add(("thu-a", 3))
        self.send(s, "A", "blocked")
        self.assertTrue(self.holds.reached["thu-a", 3].wait(3))
        self.send(s, "C", "first", conv=H2)
        self.wait(lambda: self.rows(s, "thu-a").get(4, {}).get("trang_thai") == "xong", 2)
        self.holds.release("thu-a", 3)
        self.wait(lambda: not self.lab.runs.busy(s.id))
        self.assertEqual(self.rows(s, "thu-a")[3]["trang_thai"], "loi")
        self.lab.close()
        self.lab = self.open_lab()
        s = self.lab.session(s.id)
        self.send(s, "C", "second", conv=H2)
        self.wait(lambda: self.rows(s, "thu-a").get(5, {}).get("trang_thai") == "xong", 2)
        self.failing.clear()
        self.select(s, "thu-a")
        self.caught_up(s, "thu-a")
        self.assertEqual(self.rows(s, "thu-a")[4]["lan"], 1)

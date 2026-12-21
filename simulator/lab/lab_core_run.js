// Test static/lab-core.js (pure helpers of the Lab session page) under Node.
// Run: node simulator/lab/lab_core_run.js  -> prints "lab-core: OK" or exits 1.
"use strict";
const assert = require("node:assert/strict");
const C = require("./static/lab-core.js");

// Late responses: only the newest request of a kind may render.
const g = C.gate();
const first = g.begin("step");
const second = g.begin("step");
assert.equal(g.current("step", first), false, "older request must be dropped");
assert.equal(g.current("step", second), true);
g.bump("step");                                  // Core selection changed while a request was in flight.
assert.equal(g.current("step", second), false, "selection change invalidates pending requests");
assert.equal(g.current("index", 1), false, "kinds are independent");

// A step must match session, Core version and mốc, so an old B answer never shows under A.
const want = { phien: "p1", core: "thu-a", moc: 8 };
assert.equal(C.stepMatches({ phien: "p1", core: { ma: "thu-a" }, moc: 8 }, want), true);
assert.equal(C.stepMatches({ phien: "p1", core: { ma: "thu-b" }, moc: 8 }, want), false);
assert.equal(C.stepMatches({ phien: "p1", core: { ma: "thu-a" }, moc: 10 }, want), false);
assert.equal(C.stepMatches({ phien: "p2", core: { ma: "thu-a" }, moc: 8 }, want), false);
assert.equal(C.stepMatches(null, want), false);

// Mốc of a message is the latest send or edit event, not the message number.
const index = {
  moc: [
    { moc: 1, loai: "mo_hoi_thoai", hoi_thoai: "h1" },
    { moc: 3, loai: "tin", tin: "m1", ban: 1, hoi_thoai: "h1", nguoi: "B", phan: [{ ma: "c1", loai: "chu" }] },
    { moc: 8, loai: "tin", tin: "m6", ban: 1, hoi_thoai: "h1", nguoi: "B" },
    { moc: 12, loai: "sua", tin: "m6", ban: 2, hoi_thoai: "h1", nguoi: "B" },
    { moc: 13, loai: "quyen", tin: "m6", hoi_thoai: "h1" },
  ],
  theo_tin: { m6: [{ moc: 8, loai: "tin" }, { moc: 12, loai: "sua" }, { moc: 13, loai: "quyen" }] },
};
assert.equal(C.mocForTin(index, "m6"), 12);
assert.equal(C.mocForTin(index, "m99"), null);
assert.equal(C.convOfTin(index, "m6"), "h1");

// Role switch for a source: keep the current role if it is a member, else the first member.
const convs = [{ id: "h1", thanh_vien: ["A", "B"] }, { id: "h2", thanh_vien: ["A", "C"] }];
assert.equal(C.roleForConv(convs, "h1", "B"), "B");
assert.equal(C.roleForConv(convs, "h1", "C"), "A");
assert.equal(C.roleForConv(convs, "h9", "C"), "C");

// Source ids.
assert.deepEqual(C.parseSource("m2.v1.f1"), { tin: "m2", ban: 1, phan: "f1" });
assert.equal(C.parseSource("not-a-source"), null);

// Input horizon: newest event in the input, and a flag if it lies after the mốc.
const step = (moc, ids, ev) => ({ moc, dau_vao: { lich_su: ids.map((id) => ({ su_kien: id })), su_kien: { id: ev } } });
assert.deepEqual(C.inputHorizon(step(8, ["p3", "p4"], "p8")), { moc: 8, ok: true });
assert.deepEqual(C.inputHorizon(step(8, ["p3", "p10"], "p8")), { moc: 10, ok: false });
assert.equal(C.inputHorizon({ moc: 8 }), null);

// ---- #8993 finding 4: "Xem trong Inspector" opens the exact version clicked ----
// Index read before the edit only has m4 bản 1 at mốc 6; after the edit, bản 2 is at mốc 15.
const before = { moc: [], theo_tin: { m4: [{ moc: 6, loai: "tin", ban: 1 }] } };
const after = { moc: [], theo_tin: { m4: [{ moc: 6, loai: "tin", ban: 1 }, { moc: 15, loai: "sua", ban: 2 }, { moc: 16, loai: "quyen", ban: 2 }] } };
assert.deepEqual(C.mocForVersion(after, "m4", 2), { moc: 15, ban: 2, exact: true }, "edited version opens its own mốc");
assert.deepEqual(C.mocForVersion(after, "m4", 1), { moc: 6, ban: 1, exact: true }, "an older version keeps its mốc");
assert.deepEqual(C.mocForVersion(before, "m4", 2), { moc: 6, ban: 1, exact: false }, "stale index: says it is another version");
assert.deepEqual(C.mocForVersion(after, "m4", null), { moc: 15, ban: 2, exact: true });
assert.equal(C.mocForVersion(after, "m9", 1), null);

// ---- #8993 finding 3: send only to the conversation on screen ----
const vm = require("node:vm"), fs = require("node:fs"), path = require("node:path");
const chatCtx = vm.createContext({});
vm.runInContext(fs.readFileSync(path.join(__dirname, "static", "chat-core.js"), "utf8") + "\nthis.ChatCore = ChatCore;", chatCtx);
const T = chatCtx.ChatCore.sendTarget;
const many = { hoi_thoai: "hoi-thoai-1", cac_hoi_thoai: [{ id: "hoi-thoai-1" }, { id: "hoi-thoai-2" }] };
assert.equal(T(many, "hoi-thoai-2"), null, "Sỏi still on screen while Bút loads: no send (Enter or button)");
assert.equal(T(many, "hoi-thoai-1").hoi_thoai, "hoi-thoai-1");
assert.equal(T({ ...many, hoi_thoai: "hoi-thoai-2" }, "hoi-thoai-2").hoi_thoai, "hoi-thoai-2", "send once Bút's state is shown");
assert.equal(T(null, "hoi-thoai-1"), null, "nothing loaded yet");
assert.equal(T({ hoi_thoai: null }, null).hoi_thoai, null, "single chat keeps working");
// Answers: Sỏi → Bút (slow) → Sỏi → Bút again. A Bút answer to request 1 arrives after request 5 was applied.
const A = chatCtx.ChatCore.freshAnswer;
assert.equal(A("hoi-thoai-1", "hoi-thoai-2", 3, 2), false, "answer for Sỏi after switching to Bút is dropped");
assert.equal(A("hoi-thoai-2", "hoi-thoai-2", 1, 5), false, "Bút answer sent before leaving and coming back is older than one applied");
assert.equal(A("hoi-thoai-2", "hoi-thoai-2", 6, 5), true);
assert.equal(A(null, null, 1, 0), true, "first load without a chosen conversation");

// ---- Plain failure text ----
assert.equal(C.failText({ status: 503, code: "test-unavailable" }), "máy chủ trả lỗi HTTP 503 (test-unavailable)");
assert.equal(C.failText(new TypeError("Failed to fetch")), "mất kết nối tới máy chủ");
assert.equal(C.previewBlocked("thu_quyen"), "đã thu quyền đọc");

// ---- #9074/#9076: permission revision carried by every Lab response ----
assert.equal(C.revisionOf("11", { phien_ban_quyen: 11 }), 11);
assert.equal(C.revisionOf("10", null), 10, "image bytes: header only");
assert.equal(C.revisionOf(null, { phien_ban_quyen: 7 }), 7);
assert.equal(C.revisionOf("11", { phien_ban_quyen: 10 }), null, "contradiction counts as no number");
assert.equal(C.revisionOf(null, { loi: "x" }), null, "missing number");
assert.equal(C.revisionOf("abc", null), null);
assert.equal(C.revisionOf("", { phien_ban_quyen: -1 }), null);
assert.equal(C.failText({ status: 200, code: "khong_co_phien_ban_quyen" }), "phản hồi thiếu hoặc mâu thuẫn số phiên bản quyền");

// Missing-source reason matched on tin, ban and phan of the step itself (#9051: no more "không biết lý do").
const gapStep = { thieu_nguon: [{ tin: "m2", ban: 1, phan: "f1", loai: "tep", ly_do: "thu_quyen_tai_moc" }, { tin: "m5", ban: 2, phan: "f1", loai: "tep", ly_do: "khong_co_quyen_tai_moc" }] };
assert.equal(C.missingFor(gapStep, "m2", 1, "f1"), "thu_quyen_tai_moc");
assert.equal(C.missingFor(gapStep, "m5", 1, "f1"), null, "another version of the message does not count");
assert.equal(C.missingFor(gapStep, "m2", 1, "c1"), null);
assert.equal(C.missingText("thu_quyen_tai_moc"), "Đã có quyền rồi bị rút, đến mốc này chưa được cấp lại");
assert.equal(C.missingText("khong_co_quyen_tai_moc"), "Chưa được cấp quyền đọc từ lúc gửi đến mốc này");
assert.equal(C.hiddenText("khong_co_quyen").includes("không biết"), false);

// A tiny model of lab.js: request(start) -> response {rev, at}; check() = /quyen sent now.
function page() {
  const R = C.revisions(3000);
  let now = 0;
  const net = {
    R,
    at: (ms) => { now = ms; },
    now: () => now,
    start: () => R.tick(),
    // The answer to a request started at "start" arrives carrying revision "rev".
    arrive(start, rev) { R.see(rev, start, now); return { rev, at: R.tick() }; },
    check(rev) { const s = R.tick(); return R.see(rev, s, now); },
    shown: (m) => R.ok(m, now),
  };
  return net;
}

async function main() {
  // (a) Second Lab window withdraws image m2 at p11 while this page's image request (prepared at p10) is held.
  //     The 200 arrives after the server's 403 for a newer request; it must never be drawn.
  {
    const p = page();
    p.check(10);                                   // Page knows 10 events, confirmed.
    const s = p.start();                           // Image request m2.v1.f1 at mốc 8.
    // ... other window revokes, server now at 11; the held 200 (rev 10) arrives:
    const img = p.arrive(s, 10);
    assert.equal(p.shown(img), false, "late 200 is not drawn before a check sent after it arrived");
    assert.equal(p.R.why(img, p.now()), "cho");
    const grew = p.check(11);                      // /quyen sent after arrival answers 11.
    assert.equal(grew, "grew");
    assert.equal(p.shown(img), false, "revision 10 < 11: dropped, never drawn (6/6 case in delayed.json)");
    assert.equal(p.R.why(img, p.now()), "cu");
    // Same request when nothing changed: drawn right after the check.
    const s2 = p.start();
    const img2 = p.arrive(s2, 11);
    assert.equal(p.shown(img2), false);
    p.check(11);
    assert.equal(p.shown(img2), true);
    // A check that was already in flight before the bytes arrived does not count.
    const q = p.start();
    const s3 = p.start();
    const img3 = p.arrive(s3, 11);
    p.R.see(11, q, p.now());
    assert.equal(p.shown(img3), false, "a /quyen sent before arrival does not confirm it");
  }
  // (b) The Inspector itself gets 403 (rev 11) for the image while /core answers 503 (no number):
  //     the record (rev 10) with its file-read mark is hidden at once, without waiting for /core.
  {
    const p = page();
    const s = p.start();
    const step = p.arrive(s, 10);
    p.check(10);
    assert.equal(p.shown(step), true, "record with f1 read mark shown");
    p.at(300);
    assert.equal(p.R.see(null, p.start(), p.now()), "none", "/core 503 carries no number and changes nothing");
    const denied = p.arrive(p.start(), 11);         // 403 thu_quyen, X-Lab-Revision: 11.
    assert.equal(p.shown(step), false, "403 with a newer number hides the record and file-read marks now");
    assert.ok(denied.rev === 11);
    // Even a 403 at the same number invalidates everything read before it.
    const p2 = page();
    const st2 = p2.arrive(p2.start(), 10); p2.check(10);
    assert.equal(p2.shown(st2), true);
    p2.arrive(p2.start(), 10);                      // 403 at 10.
    p2.R.invalidate();
    assert.equal(p2.shown(st2), false, "any 403 invalidates every source-derived item read before it");
    const again = p2.arrive(p2.start(), 10); p2.check(10);
    assert.equal(p2.shown(again), true, "the record read after the 403 is drawn");
  }
  // (c) A late list (rev 10, still with text m2) next to a detail at rev 11 (masked): the list is not drawn.
  {
    const p = page();
    const listReq = p.start();                     // /moc held at p10.
    const detail = p.arrive(p.start(), 11);        // Detail after the text was revoked.
    const list = p.arrive(listReq, 10);
    p.check(11);
    assert.equal(p.shown(detail), true);
    assert.equal(p.shown(list), false, "list and detail are only drawn at the same, newest revision");
    const list2 = p.arrive(p.start(), 11); p.check(11);
    assert.equal(p.shown(list2), true);
  }
  // (d) Reopening the Inspector, or a chat frame changing access: nothing read before is drawn again.
  {
    const p = page();
    const st = p.arrive(p.start(), 8); p.check(8);
    p.R.invalidate();                              // setOpen(true)
    assert.equal(p.shown(st), false, "hidden right after reopening even if the number did not change");
    const p2 = page();
    const s2 = p2.arrive(p2.start(), 9); p2.check(9);
    p2.R.before();
    const during = p2.arrive(p2.start(), 9); p2.check(9);
    assert.equal(p2.shown(during), false, "hidden while the chat frame's permission request is in flight");
    p2.R.after();
    assert.equal(p2.shown(s2) || p2.shown(during), false);
    const fresh = p2.arrive(p2.start(), 10); p2.check(10);
    assert.equal(p2.shown(fresh), true);
  }
  // (e) No confirmation for more than 3 s (503 or lost connection on /quyen): stop showing what was shown.
  {
    const p = page();
    const st = p.arrive(p.start(), 5); p.check(5);
    p.at(2900);
    assert.equal(p.shown(st), true);
    p.at(3100);
    assert.equal(p.shown(st), false, "no check answered for 3.1 s: hidden");
    assert.equal(p.R.why(st, p.now()), "mat");
    p.check(5);
    assert.equal(p.shown(st), true, "a new confirmation of the same number shows it again");
  }
  // (f) An old response arriving late never lowers the number or confirms anything.
  {
    const p = page();
    const old = p.start();
    p.check(12);
    const item = p.arrive(p.start(), 12);
    assert.equal(p.R.see(11, old, p.now()), "old");
    assert.equal(p.R.v.max, 12);
    assert.equal(p.shown(item), false, "an old answer is not a confirmation");
  }
  // One request in flight per key; a request started before the last invalidation is not reused.
  {
    const R = C.revisions();
    const single = C.single();
    let release;
    const slow = new Promise((r) => { release = r; });
    const first = single.run("thu-a@13", R.v.floor + 1, () => R.tick(), async (s) => { await slow; return s; });
    assert.equal(single.run("thu-a@13", R.v.floor + 1, () => R.tick(), async (s) => s), first, "poll reuses the request in flight");
    R.invalidate();
    const next = single.run("thu-a@13", R.v.floor + 1, () => R.tick(), async (s) => s);
    assert.notEqual(next, first, "after an invalidation a new request starts");
    release();
    await first.promise;
    let t = 0;
    const timed = C.single(3000, () => t);
    let hang;
    const stuck = timed.run("k", 1, () => 5, () => new Promise((r) => { hang = r; }));
    t = 2900;
    assert.equal(timed.run("k", 1, () => 6, async () => 6), stuck, "a 1.8–2.9 s answer is still reused");
    t = 3100;
    assert.notEqual(timed.run("k", 1, () => 7, async () => 7), stuck, "a stuck request no longer blocks a fresh read");
    await Promise.resolve(); hang();
  }

  // ---- #9074 finding 3: reply draft keeps its link across Sỏi → Bút → Sỏi ----
  {
    const RS = chatCtx.ChatCore.replyStatus;
    const reply = { tin: "m1", ban: 1, nguoi_gui: "soi", chu: "hi" };
    const soi = { hoi_thoai: "h-soi", cac_hoi_thoai: [{ id: "h-soi" }, { id: "h-but" }], tin: [{ tin: "m1", ban: 1 }, { tin: "m2", ban: 1 }] };
    const but = { hoi_thoai: "h-but", cac_hoi_thoai: soi.cac_hoi_thoai, tin: [{ tin: "m3", ban: 1 }] };
    assert.equal(RS(but, "h-soi", reply), "cho", "back on Sỏi while Bút's state is still shown: not judged, link kept");
    assert.equal(RS(soi, "h-soi", reply), "con", "Sỏi loaded: source still there");
    assert.equal(RS({ ...soi, tin: [{ tin: "m1", ban: 1, thu_hoi: true }] }, "h-soi", reply), "mat", "really withdrawn: dropped");
    assert.equal(RS({ ...soi, tin: [] }, "h-soi", reply), "mat");
    assert.equal(RS(null, "h-soi", reply), "cho");
    assert.equal(RS(soi, "h-soi", null), null);
    assert.equal(RS({ hoi_thoai: null, tin: [{ tin: "m1", ban: 1 }] }, null, reply), "con", "single chat");
  }
  console.log("lab-core: OK");
}
main().catch((error) => { console.error(error); process.exit(1); });

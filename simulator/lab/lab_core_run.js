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

// ---- #8993 finding 1: nothing derived is drawn before access is checked again ----
const ev = (moc, loai, extra = {}) => ({ moc, loai, ...extra });
const idx = (n, extra = []) => ({ moc: [...Array.from({ length: n }, (_, i) => ev(i + 1, "tin")), ...extra].sort((a, b) => a.moc - b.moc).filter((e, i, l) => l.findIndex((x) => x.moc === e.moc) === i) });
const withRevoke = (n, at) => ({ moc: Array.from({ length: n }, (_, i) => (i + 1 === at ? ev(at, "quyen", { doc_duoc: false }) : ev(i + 1, "tin"))) });
assert.equal(C.lastReduce(withRevoke(14, 12)), 12);
assert.equal(C.lastReduce({ moc: [ev(3, "thu_hoi_tin"), ev(5, "quyen", { doc_duoc: true })] }), 3, "granting access is not a loss");

async function main() {
  // 503 on reopen: record of B at mốc 8 was read with 11 events known. Inspector closed, image m2 revoked at p12.
  {
    const F = C.freshness();
    F.seeEvents(11); F.applyIndex(idx(11), F.startIndex());
    const stamp = F.stamp();
    assert.equal(F.trusted(stamp), true, "record read with current access is shown");
    F.seeEvents(12);                        // Poll learns of p12 while closed.
    assert.equal(F.trusted(stamp), false, "an unclassified event hides the record at once");
    F.recheck();                            // Reopen.
    F.applyIndex(withRevoke(12, 12), F.startIndex());
    assert.equal(F.pending(), false);
    assert.equal(F.trusted(stamp), false, "read before the revocation: never drawn again");
    // The detail request fails with 503: no new stamp, so nothing derived can be drawn; the page shows the error.
    assert.equal(F.trusted(-1), false);
  }
  // Reopen with nothing new: hidden only until an index read after reopening, then the same record is fine.
  {
    const F = C.freshness();
    F.seeEvents(8); F.applyIndex(idx(8), F.startIndex());
    const stamp = F.stamp();
    const early = F.startIndex();           // Index request already in flight before reopening.
    F.recheck();
    assert.equal(F.trusted(stamp), false, "hidden right after reopening, even for one frame");
    F.applyIndex(idx(8), early);
    assert.equal(F.trusted(stamp), false, "an index asked before reopening does not count");
    F.applyIndex(idx(8), F.startIndex());
    assert.equal(F.trusted(stamp), true);
  }
  // Slow detail (1.8 s) with a poll every second: one request, never cancelled; the masked answer replaces the old one.
  {
    const F = C.freshness();
    F.seeEvents(13); F.applyIndex(idx(13), F.startIndex());
    const oldStamp = F.stamp();             // Image m5 opened at p13.
    F.seeEvents(14);                        // Revoked at p14, known before reopening.
    F.recheck();
    F.applyIndex(withRevoke(14, 14), F.startIndex());
    assert.equal(F.trusted(oldStamp), false, "old image and its file-read mark are gone before the slow answer");
    const single = C.single();
    let calls = 0, release;
    const slow = new Promise((r) => { release = r; });
    const ask = () => single.run("thu-a@13", F.v.lastReduce, () => F.stamp(), async (stamp) => { calls += 1; await slow; return stamp; });
    const first = ask();
    for (let tick = 0; tick < 3; tick++) assert.equal(ask(), first, `poll ${tick + 1} reuses the request in flight`);
    await Promise.resolve();
    release();
    const got = await first.promise;
    assert.equal(calls, 1, "a slow answer is not dropped by polling");
    assert.equal(F.trusted(got), true, "the answer asked after p14 is drawn");
  }
  // Old answer arriving after the revocation is known: never drawn, and polling starts a new request.
  {
    const F = C.freshness();
    F.seeEvents(10); F.applyIndex(idx(10), F.startIndex());
    const single = C.single();
    let release;
    const slow = new Promise((r) => { release = r; });
    const old = single.run("thu-b@8", F.v.lastReduce, () => F.stamp(), async (stamp) => { await slow; return stamp; });
    F.seeEvents(11); F.applyIndex(withRevoke(11, 11), F.startIndex());
    const next = single.run("thu-b@8", F.v.lastReduce, () => F.stamp(), async (stamp) => stamp);
    assert.notEqual(next, old, "a request from before the revocation is not reused");
    release();
    assert.equal(F.trusted(await old.promise), false, "late answer from before the revocation is dropped");
    assert.equal(F.trusted(await next.promise), true);
  }
  // A chat frame changes access: hidden from the click until an index read after the change.
  {
    const F = C.freshness();
    F.seeEvents(9); F.applyIndex(idx(9), F.startIndex());
    const stamp = F.stamp();
    F.before();
    assert.equal(F.trusted(stamp), false, "hidden while the permission request is in flight");
    const during = F.startIndex();
    F.after();
    F.applyIndex(idx(9), during);
    assert.equal(F.pending(), true, "an index asked during the change does not release");
    F.seeEvents(10);
    F.applyIndex(withRevoke(10, 10), F.startIndex());
    assert.equal(F.trusted(stamp), false, "the revocation is now known: the earlier record stays hidden");
  }
  // A plain new message hides derived data only until the index shows it took no access away.
  {
    const F = C.freshness();
    F.seeEvents(5); F.applyIndex(idx(5), F.startIndex());
    const stamp = F.stamp();
    F.seeEvents(6);
    assert.equal(F.trusted(stamp), false);
    const a = F.startIndex(), b = F.startIndex();
    assert.equal(F.applyIndex(idx(6), b), true);
    assert.equal(F.applyIndex(idx(5), a), false, "an older index arriving late is ignored");
    assert.equal(F.trusted(stamp), true, "no access lost: the record is shown again without a new request");
  }
  console.log("lab-core: OK");
}
main().catch((error) => { console.error(error); process.exit(1); });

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

console.log("lab-core: OK");

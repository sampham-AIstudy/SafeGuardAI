// Test static/lab-core.js (pure helpers of the Lab session page) under Node.
// Run: node simulator/lab/lab_core_run.js  -> prints "lab-core: OK" or exits 1.
"use strict";
const assert = require("node:assert/strict");
const C = require("./static/lab-core.js");
const css = require("node:fs").readFileSync(require.resolve("./static/lab.css"), "utf8");
assert.match(css, /@media\s*\(max-width:\s*600px\)\s*\{\s*\.dai\s*\{\s*display:\s*none\b/, "hide the marker strip on phones");
assert.equal(C.chatProgress({}, false).noCore, true);
assert.ok(!C.chatProgress(null, false).noCore);
// A session in trouble says so in plain words; it does not look like a session with a Core.
assert.deepEqual(C.faultLines({}), []);
// A full disk: free room and stop messaging. Never a raw error, and never "restart" while nothing can be written.
assert.match(C.faultLines({ su_co: { luu: "o_day" } })[0], /^Ổ đĩa đầy.*giải phóng.*tạm ngừng nhắn.*không cần tắt mở lại/);
assert.match(C.faultLines({ su_co: { luu: "khac" } })[0], /^Lab chưa ghi được.*tạm ngừng nhắn/);
for (const found of [{ luu: "o_day" }, { luu: "khac" }, { dong_ho: "loi" }]) {
  assert.doesNotMatch(C.faultLines({ su_co: found })[0], /Error|disk|full|o_day|khac/);
}
assert.equal(C.chatProgress({ su_co: { luu: "o_day" } }, false).noCore, true);
for (const why of ["chieu", "vet", "ban_ghi", "thu_tu", "tep"]) {
  const line = C.faultLines({ su_co: { lech: why } })[0];
  if (why === "tep") assert.match(line, /bị đổi.*gửi lại tệp gốc/);
  else assert.match(line, /đã lệch.*dừng phân tích.*tạo phiên mới.*tệp đã lưu từ trước khi dữ liệu lệch/);
  assert.doesNotMatch(line, /Lưu thành tệp/, "saving a diverged session is not a cure");
}
assert.match(C.failText({code: "buoc_hong", status: 500}), /bị hỏng.*xem bước khác/);
assert.equal(C.progressText({ trang_thai: "lech" }, []), "dừng: dữ liệu lệch");
// A version that stopped because nothing could be written says so, and the chosen one is never called unchosen.
assert.match(C.faultLines({ su_co: { core: "o_day" } })[0], /ổ đĩa đầy.*tự thử lại/);
assert.match(C.faultLines({ su_co: { core: "loi" } })[0], /dừng vì lỗi/);
assert.match(C.progressText({ trang_thai: "loi_ghi", dang_chon: true }), /chưa ghi được kho/);
assert.equal(C.progressText({ trang_thai: "dung", dang_chon: true }), "đã dừng");
assert.equal(C.progressText({ trang_thai: "dung", dang_chon: false }), "đã dừng · không được chọn");

for (const [loai, kha_dung, trang_thai, live] of [
  ["thu", true, "theo_kip", false], ["that", true, "loi", false], ["that", false, "theo_kip", false],
  ["that", true, "dang_xu_ly", true], ["that", true, "theo_kip", true],
]) {
  const block = { dang_chon: "a", ds: [{ ma: "a", loai, kha_dung, trang_thai }] };
  assert.equal(C.chatProgress(block, false).live, live);
  assert.equal(C.chatProgress(block, false).noCore, loai === "thu");
  assert.equal(C.chatProgress(block, true).status, "offline");
}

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

// #9235: nothing about Core is shown unless the session has a Lab Core mode or a legacy Core.
assert.equal(C.hasCore({}), false, "empty /core block: no Core outside the technical test mode");
assert.equal(C.hasCore(null), false);
assert.equal(C.hasCore({ che_do_lab: "kiem_thu", tinh_trang: "ok" }), true);
assert.equal(C.hasCore({ core_cu: { ma: "cu" } }), true);

// #9552: a Lab without a Core shows Chat only for sessions whose processors are gone, and says which kind they were.
{
  const gone = (ma) => ({ ma, kha_dung: false });
  const old = { che_do_lab: "thuong", dang_chon: "thu-a", tinh_trang: "khong_kha_dung", ds: [gone("thu-a"), gone("thu-b")] };
  assert.equal(C.chatOnly(old), "thu");
  assert.equal(C.chatOnly({ core_cu: { ma: "v1" }, ds: [] }), "cu");
  assert.equal(C.chatOnly({ ...old, ds: [{ ma: "thu-a", kha_dung: true }] }), null, "test mode keeps its controls");
  assert.equal(C.chatOnly({ ...old, ds: [gone("thu-a"), { ma: "core-1", kha_dung: true }] }), null, "a Core can still be chosen");
  assert.equal(C.chatOnly({ ...old, ds: [gone("thu-a"), gone("core-1")] }), null, "saved records of a real Core stay readable");
  assert.equal(C.chatOnly({ ...old, dang_chon: "core-1", ds: [gone("core-1")] }), null);
  assert.equal(C.chatOnly({}), null);
  assert.equal(C.chatOnly(null), null);
}

// Platform decision as two rows: the rebuild row is recorded only; the live row explains why it is empty.
{
  const decided = (mode) => ({ trang_thai: "xong", che_do_xu_ly: mode, nen_tang: { che_do_xu_ly: mode, quyet_dinh: "khong_canh_bao", ly_do: "ket_qua_bo_thu_khong_phat_the", phat_vao_chat: false } });
  const re = C.platformRows(decided("dung_lai"));
  assert.equal(re.pending, null);
  assert.deepEqual(re.rows.map((r) => r.k), ["Dựng lại", "Trực tiếp"]);
  assert.equal(re.rows[0].v, "Không cảnh báo");
  assert.match(re.rows[0].note, /bộ thử không phát thẻ/);
  assert.match(re.rows[0].note, /không gửi vào Chat/);
  assert.match(re.rows[0].note, /hồi tố/, "a rebuilt decision never becomes a retroactive warning");
  assert.equal(re.rows[1].empty, true);
  assert.match(re.rows[1].v, /chưa chọn bản này/);
  const live = C.platformRows(decided("truc_tiep"));
  assert.equal(live.rows[1].v, "Không cảnh báo");
  assert.equal(live.rows[0].empty, true);
  assert.doesNotMatch(live.rows[1].note, /hồi tố/);
  const dropped = C.platformRows({ trang_thai: "xong", che_do_xu_ly: "dung_lai", nen_tang: null, ly_do_chua_xet: "dung_lai_khong_xet_canh_bao" });
  assert.match(dropped.rows[0].v, /không có cảnh báo hồi tố/);
  assert.match(C.platformRows({ trang_thai: "xong", che_do_xu_ly: "truc_tiep", nen_tang: null, ly_do_chua_xet: "bo_chon_truoc_khi_xong" }).rows[1].v, /bị bỏ chọn/);
  assert.ok(C.platformRows({ trang_thai: "dang_xu_ly" }).pending);
}

// Strip cells are content-free codes from the event kinds and the /buoc row.
{
  const ev = { moc: 4, loai: "tin", tin: "m2", giao_core: ["chu", "tep"], phan: [{ ma: "c1", loai: "chu" }, { ma: "f1", loai: "tep", an: true }] };
  const done = { moc: 4, trang_thai: "xong", che_do_xu_ly: "dung_lai", can_xet_lai: false, an_sau_xu_ly: [], nhan_dinh: { co: false }, nen_tang: { quyet_dinh: "khong_canh_bao" } };
  assert.deepEqual(C.cells(ev, done), { inp: "part", as: "khong", pf: "khong", re: true, rv: false, st: "xong" });
  const revoked = { ...done, can_xet_lai: true, an_sau_xu_ly: ["m2.v1.f1"] };
  assert.equal(C.cells({ ...ev, phan: [{ ma: "c1", loai: "chu" }] }, revoked).inp, "part", "removed after processing counts as partial");
  assert.equal(C.cells(ev, revoked).as, "xet", "needs re-review hides the assessment value");
  assert.equal(C.cells(ev, { ...done, nhan_dinh: { co: true }, nen_tang: { quyet_dinh: "canh_bao" }, che_do_xu_ly: "truc_tiep" }).pf, "canh_bao");
  assert.deepEqual(C.cells(ev, null), { inp: "none", as: "none", pf: "none", re: false, rv: false, st: "chua_xu_ly" });
  assert.equal(C.cells(ev, { moc: 4, trang_thai: "dang_xu_ly" }).inp, "dang");
  assert.equal(C.cells({ moc: 5, loai: "bien_nhan" }, null).inp, "na");
  for (const value of Object.values(C.cells(ev, done))) assert.notEqual(typeof value, "object", "cells carry no nested data");
  assert.equal(C.cellWord("as", "xet"), "cần xét lại");
  assert.equal(C.cellWord("pf", "none"), "không có quyết định");
}

// Input lane uses the server's missing count over the whole input, history included (/buoc so_thieu, #9293).
{
  const ev = { moc: 7, loai: "tin", tin: "m4", giao_core: ["chu"], phan: [{ ma: "c1", loai: "chu" }] };
  const row = { moc: 7, trang_thai: "xong", che_do_xu_ly: "truc_tiep", an_sau_xu_ly: [], nhan_dinh: { co: false }, nen_tang: null };
  assert.equal(C.cells(ev, { ...row, so_thieu: 1 }).inp, "part", "an image missing in the history makes the lane partial");
  assert.equal(C.cells(ev, { ...row, so_thieu: 0 }).inp, "ok");
  assert.equal(C.cells(ev, row).inp, "chua_ro", "never claim complete without the count");
  assert.equal(C.cells(ev, { ...row, so_thieu: 0, an_sau_xu_ly: ["m2.v1.f1"] }).inp, "part", "removed after processing");
  assert.equal(C.cellWord("inp", "part"), "có phần thiếu/gỡ");
  assert.notEqual(C.cellWord("inp", "chua_ro"), "đủ phần");
}

// Lines follow how each mốc was handled, not the choice point (#9293: A→B→A).
{
  const live = (moc) => ({ moc, che: "truc_tiep" }), re = (moc) => ({ moc, che: "dung_lai" });
  // A handled 1-4 live; B was chosen at 3 and A again at 3: no rebuild, only the choice.
  const aba = C.modeMarks([live(1), live(2), live(3), live(4)], 3, "Bộ thử A");
  assert.deepEqual(aba, [{ at: 3.5, text: "Chọn Bộ thử A sau mốc 3", mode: false }]);
  for (const m of aba) assert.doesNotMatch(m.text, /dựng lại/);
  // A live 1-3, B chosen, A chosen again after 8: 4-8 rebuilt, 9 live.
  const both = C.modeMarks([live(1), live(2), live(3), re(4), re(5), re(6), re(7), re(8), live(9)], 8, "A");
  assert.deepEqual(both.map((m) => [m.at, m.text, m.mode]), [
    [3.5, "A dựng lại từ đây", true], [8.5, "Chọn A sau mốc 8 · A xử lý trực tiếp từ đây", true]]);
  // B chosen after 5 with 1-5 rebuilt: one line before 1, one at the switch to live.
  assert.deepEqual(C.modeMarks([re(1), re(2), re(5), live(6), { moc: 7, che: null }], 5, "B").map((m) => m.at), [0.5, 5.5]);
  for (const m of [...aba, ...both]) assert.doesNotMatch(m.text, /trên là|trước vạch/);
  assert.deepEqual(C.modeMarks([], null, "A"), []);
  // Receipts 4-6 are not on the strip: the line keeps its place after 6 but names mốc 3, the last one shown (#9455).
  assert.deepEqual(C.modeMarks([re(1), re(3), live(7)], 6, "B").map((m) => [m.at, m.text]),
    [[0.5, "B dựng lại từ đây"], [6.5, "Chọn B sau mốc 3 · B xử lý trực tiếp từ đây"]]);
  assert.equal(C.modeMarks([live(7)], 6, "B")[0].text, "Chọn B trước mốc đầu tiên");
  assert.deepEqual(C.modeMarks([], 6, "B"), [], "no list yet, no sentence");
  assert.equal(C.cutShown([{ moc: 1 }, { moc: 3 }, { moc: 7 }], 6), 3);
  assert.equal(C.cutShown([{ moc: 7 }], 6), null);
}

// Messages are counted once: the history already holds the event's own message (#9293, edits too).
{
  assert.deepEqual(C.inputCounts({ lich_su: [{ tin: "m1" }], su_kien: { loai: "tin", tin: "m1" } }), { msgs: 1, before: 0, current: true, other: false, history: 1 });
  assert.equal(C.inputCounts({ lich_su: [{ tin: "m1" }], su_kien: { loai: "sua", tin: "m1", ban: 2 } }).before, 0, "an edit of m1 has no message before it");
  assert.equal(C.inputCounts({ lich_su: [{ tin: "m1" }, { tin: "m2" }], su_kien: { loai: "quyen", tin: "m2" } }).before, 2);
  assert.equal(C.facts({ trang_thai: "xong", dau_vao: { lich_su: [{ tin: "m1" }], su_kien: { loai: "tin", tin: "m1" } } })[0].v, "1 tin");
}

// Progress counts mốc given to Core, as the strip does (receipts are not Core mốc).
{
  const entry = { trang_thai: "theo_kip", da_xu_ly_den: 19, moc_dich: 18 };
  const mocs = [1, 2, 3, 6, 7, 8, 10, 12, 14, 16, 18];
  assert.equal(C.progressText(entry, mocs), "theo kịp · 11/11 mốc");
  assert.equal(C.progressText({ ...entry, trang_thai: "dang_xu_ly", da_xu_ly_den: 9 }, mocs), "đang xử lý · 6/11 mốc");
  assert.equal(C.progressText(entry), "theo kịp", "without the list, never show the raw event number");
  assert.equal(C.progressText({ ...entry, trang_thai: "loi", loi: { moc: 7 }, da_xu_ly_den: 6 }, mocs), "lỗi ở mốc 7 · dừng ở 4/11 mốc");
}

// Cut between rebuilt and live mốc: only for the version currently selected.
assert.equal(C.cutAt({ dang_chon: "thu-b", lan_chon: { tai_moc: 9 } }), 9);
assert.equal(C.cutAt({ dang_chon: null, lan_chon: { tai_moc: 9 } }), null);
assert.equal(C.cutAt({ dang_chon: "thu-b" }), null);
assert.equal(C.cutAt(null), null);

// #9386: when the Lab chose a version again because its code changed, the page does not call it the reader's choice.
assert.equal(C.codeChanged({ lan_chon: { ly_do: "ma_core_doi" } }), true);
assert.equal(C.codeChanged({ lan_chon: { ly_do: "nguoi_dung_chon" } }), false);
assert.equal(C.codeChanged(null), false);
assert.equal(C.modeMarks([{ moc: 1, che: "dung_lai" }], 1, "A", true)[0].text, "A dựng lại từ đây");
assert.equal(C.modeMarks([{ moc: 1, che: "dung_lai" }], 1, "A", true)[1].text, "Chọn lại vì mã A đổi, sau mốc 1");

// Platform lines in Chat carry no message text.
{
  const people = [{ id: "A", ten: "Mây" }, { id: "B", ten: "Sỏi" }];
  assert.equal(C.systemLine({ loai: "mo_hoi_thoai" }, people), "Nền tảng mở hội thoại");
  assert.equal(C.systemLine({ loai: "quyen", nguoi: "B", tin: "m2", phan: "f1", doc_duoc: false }, people), "Sỏi rút quyền đọc tệp m2");
  assert.equal(C.systemLine({ loai: "quyen", nguoi: "B", tin: "m2", phan: "c1", doc_duoc: true }, people), "Sỏi cấp lại quyền đọc chữ m2");
  assert.equal(C.systemLine({ loai: "thu_hoi_tin", nguoi: "B", tin: "m5" }, people), "Sỏi thu hồi m5");
  // An edit line names the message and version, never its content.
  assert.equal(C.systemLine({ loai: "sua", nguoi: "B", tin: "m1", ban: 2, phan: [{ ma: "c1", loai: "chu", noi_dung: "KÍN" }] }, people), "Sỏi sửa m1 → bản 2");
}

// Mốc that lost a source because of a withdrawal or a recall.
{
  const steps = { buoc: [{ moc: 4, an_sau_xu_ly: ["m2.v1.f1"] }, { moc: 5, an_sau_xu_ly: ["m2.v1.f1", "m3.v1.c1"] }, { moc: 6, an_sau_xu_ly: ["m2.v1.c1"] }, { moc: 7 }] };
  assert.deepEqual(C.affectedBy({ loai: "quyen", tin: "m2", phan: "f1" }, steps), [4, 5]);
  assert.deepEqual(C.affectedBy({ loai: "thu_hoi_tin", tin: "m2" }, steps), [4, 5, 6]);
  assert.deepEqual(C.affectedBy({ loai: "tin", tin: "m2" }, steps), []);
  assert.deepEqual(C.affectedBy({ loai: "quyen", tin: "m2", phan: "f1" }, null), []);
}

// The three fact cells state parts, never a verdict.
{
  const step = { trang_thai: "xong", che_do_xu_ly: "dung_lai", an_sau_xu_ly: ["m2.v1.f1"], thieu_nguon: [],
    dau_vao: { lich_su: [{ tin: "m1" }, { tin: "m0" }], su_kien: { loai: "tin", tin: "m2" } },
    ket_qua: { loai: "bo_thu" }, nen_tang: { quyet_dinh: "khong_canh_bao" } };
  const f = C.facts(step);
  assert.deepEqual(f.map((x) => x.k), ["Đầu vào", "Nhận định", "Nền tảng"]);
  assert.equal(f[0].v, "3 tin");
  assert.equal(f[0].s, "1 phần đã gỡ");
  assert.equal(f[1].v, "Không có");
  assert.equal(f[1].s, "bộ thử không đánh giá");
  assert.equal(f[2].v, "Không cảnh báo");
  assert.match(f[2].s, /chỉ ghi lại/);
  const pending = C.facts({ trang_thai: "dang_xu_ly" });
  assert.deepEqual(pending.map((x) => x.v), ["Chưa có", "Chưa có", "Chưa có"]);
  assert.equal(C.facts({ ...step, dau_vao: { lich_su: [], su_kien: { loai: "quyen", tin: "m2" } } })[0].v, "0 tin + 1 sự kiện");
}

// A bounded request that ran out of time is reported as such, not as a lost connection.
assert.doesNotMatch(C.failText(new SyntaxError("bad JSON")), /kết nối/);
assert.equal(C.failText(Object.assign(new Error("t"), { name: "TimeoutError" })), "máy chủ không trả lời kịp");
assert.equal(C.failText(new TypeError("Failed to fetch")), "mất kết nối tới máy chủ");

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

const vm = require("node:vm"), fs = require("node:fs"), path = require("node:path");
async function labStatus() {
  // Exercise the actual role button, including the label read by assistive technology.
  const target = { addEventListener() {} };
  let button;
  const page = vm.createContext({
    LabCore: C, URLSearchParams, AbortController, location: { pathname: "/lab/test", search: "" },
    ResizeObserver: class { observe() {} },
    document: { ...target, getElementById: () => target }, window: target, matchMedia: () => target,
    uiStore: () => new Map(), icon: name => name, el: (tag, attrs, ...children) => ({ tag, attrs, children }),
    replaceKeepingPlace: (_, roles) => { button = roles.children[0][0]; },
  });
  const run = code => vm.runInContext(code, page);
  run(fs.readFileSync(path.join(__dirname, "static", "lab.js"), "utf8").replace(/\nstart\(\);\s*$/, ""));
  run('S.lab = {nguoi:[{id:"A", ten:"Mây", bao_ve:true}], vai:{A:{}}}; S.core = {}; renderRoles()');
  assert.match(button.attrs["aria-label"], /chưa có Core/);
  assert.ok(!button.children.includes("shield"));
  run('S.core = {dang_chon:"x", ds:[{ma:"x", loai:"that", kha_dung:true, trang_thai:"loi"}]}; renderRoles()');
  assert.equal(button.attrs["aria-label"], "Đóng vai Mây · vai cần bảo vệ");
  assert.ok(!button.children.includes("shield"));
  run('S.core.ds[0].trang_thai = "theo_kip"; S.core.ds[0].da_xu_ly_den = 3; renderRoles()');
  assert.ok(button.children.includes("shield"));
  const span = {};
  target.querySelector = selector => selector === ".core-progress" ? span : null;
  target.replaceChildren = () => {};
  page.nodes = (...children) => children;
  page.renderOverview = page.refreshProgress;
  assert.equal(run('pendingChats.add("A"); chatProgress().pending'), true);
  page.refreshProgress();
  assert.equal(span.textContent, "Chưa rõ đã kiểm tra đến đâu.");
  assert.equal(run('pendingChats.clear(); chatProgress().pending'), false);
  assert.equal(run('S.ix = {moc:[{giao_core:true, moc:4}]}; chatProgress().pending'), true);
  page.refreshProgress();
  assert.equal(span.textContent, "Chưa rõ đã kiểm tra đến đâu.");

  run("S.ix = null; refreshProgress()");
  page.labFetch = async () => { throw Object.assign(new Error("Mất kết nối với Lab."), { name: "NetworkError" }); };
  await page.pollCore();
  assert.equal(span.textContent, "theo kịp");
  await page.pollCore();
  assert.equal(run("chatProgress().status"), "offline");
  assert.match(span.textContent, /mất kết nối/i);
  assert.doesNotMatch(target.title, /theo kịp/);
  page.labFetch = async () => ({ data: run("S.core") });
  await page.pollCore();
  assert.equal(span.textContent, "theo kịp");
  assert.match(target.title, /theo kịp/);
  page.labFetch = async () => { throw Object.assign(new Error("Máy chủ gặp lỗi"), { status: 500 }); };
  await page.pollCore();
  await page.pollCore();
  assert.match(span.textContent, /Máy chủ gặp lỗi/);
}

// The Lab page stops autorun whenever the presenter looks elsewhere, and says where a played step took the screen.
async function labPlayback() {
  const listeners = {}, elements = new Map(), posted = [], frames = new Map();
  const node = (tag, attrs, children) => {
    const made = { tag, ...attrs, attrs, children, dataset: attrs?.dataset || {}, classList: { toggle() {} },
      setAttribute() {}, append() {}, replaceChildren() {}, focus() {}, addEventListener() {} };
    if (tag === "iframe") {
      made.contentWindow = { postMessage: message => posted.push([attrs.dataset.vai, message]) };
      frames.set(attrs.dataset.vai, made);
    }
    return made;
  };
  const get = id => {
    if (!elements.has(id)) elements.set(id, node("div", {}, []));
    return elements.get(id);
  };
  const listen = (type, fn) => { listeners[type] = fn; };
  let roles;
  const page = vm.createContext({
    LabCore: C, URLSearchParams, AbortController, setTimeout: () => 0, clearTimeout() {}, requestAnimationFrame() {},
    location: { pathname: "/lab/test", search: "", origin: "test" }, ResizeObserver: class { observe() {} },
    document: { getElementById: get, addEventListener: listen, visibilityState: "visible", body: node("body", {}, []) },
    window: { addEventListener: listen }, matchMedia: () => ({ matches: false, addEventListener() {} }),
    uiStore: () => new Map(), icon: name => name, el: (tag, attrs = {}, ...children) => node(tag, attrs, children),
    replaceKeepingPlace: (_, box) => { roles = box.children[0]; },
  });
  const run = code => vm.runInContext(code, page);
  run(fs.readFileSync(path.join(__dirname, "static", "lab.js"), "utf8").replace(/\nstart\(\);\s*$/, ""));
  for (const name of ["writeUrl", "renderOverview", "announce", "renderCore", "refreshProgress"]) page[name] = () => {};
  let stops = 0;
  const heard = [];
  page.player = { pause: () => stops++, offline: () => stops++, fromChat: data => heard.push(data.type) };
  run(`scenario = player; S.core = {}; S.vai = "B"; S.lab = {
    nguoi: [{ id: "A", ten: "Mây", bao_ve: true }, { id: "B", ten: "Bút" }, { id: "C", ten: "Cò" }],
    vai: { A: { chat: "/c/a" }, B: { chat: "/c/b" }, C: { chat: "/c/c" } },
    hoi_thoai: [{ id: "h1", thanh_vien: ["A", "B"] }, { id: "h2", thanh_vien: ["A", "C"] }] }; renderRoles()`);
  const role = id => roles.find(button => button.dataset.vai === id);
  const stopped = (act, what) => {
    const before = stops;
    act();
    assert.equal(stops, before + 1, what);
  };

  // A step in the conversation on screen changes nothing and says nothing.
  const said = () => get("viewing").textContent;
  page.showStep({ buoc: 1, tin: "m1", hoi_thoai: "h1" });
  assert.equal(said(), undefined);
  // A step of the other conversation takes a role outside it to A, the member of both.
  assert.equal(page.showStep({ buoc: 2, tin: "m2", hoi_thoai: "h2" }), true);
  assert.equal(run("S.vai"), "A");
  assert.equal(said(), "Đang xem vai Mây · cuộc với Cò");
  assert.equal(frames.get("A")._queued.hoi_thoai, "h2");
  // Same role, other conversation.
  run('ui.set("conv:A", "h2")');
  assert.equal(page.showStep({ buoc: 3, tin: "m3", hoi_thoai: "h1" }), true);
  assert.equal(said(), "Cuộc giữa Mây và Bút");

  frames.get("A").dataset.ready = "1";
  stopped(() => role("B").onclick(), "changing role stops autorun");
  assert.ok(posted.some(([vai, message]) => vai === "A" && message.type === "lab-quiet"), "the role left goes quiet");
  const before = stops;
  run("renderRoles()");
  role("B").onclick();
  assert.equal(stops, before, "the role already on screen changes nothing");
  listeners.message({ origin: "test", source: frames.get("B").contentWindow, data: { type: "lab-user" } });
  assert.deepEqual(heard, ["lab-user"], "Chat reports that its reader switched conversation");
  run(`S.core = { che_do_lab: "thu", dang_chon: "x", ds: [{ ma: "x", loai: "that", kha_dung: true }] }; S.lab.phien = { lab_moi: true }`);
  stopped(() => page.setView("dong"), "Dòng mốc covers Chat");
  assert.equal(run("S.view"), "dong");
  stopped(() => { page.document.visibilityState = "hidden"; listeners.visibilitychange(); }, "a hidden tab stops autorun");
  page.labFetch = async () => { throw Object.assign(new Error("Mất kết nối với Lab."), { name: "NetworkError" }); };
  const lost = stops;
  await page.pollCore();
  await page.pollCore();
  assert.ok(stops > lost, "a lost connection stops autorun");
}

// The session page says a lost or silent server in Vietnamese, never in the browser's own words.
async function labErrors() {
  const elements = new Map();
  const node = () => ({ textContent: "", extra: [], dataset: {}, classList: { add() {}, toggle() {} },
    addEventListener() {}, setAttribute() {}, replaceChildren() {}, append(...items) { this.extra.push(...items); } });
  const get = id => {
    if (!elements.has(id)) elements.set(id, node());
    return elements.get(id);
  };
  const page = vm.createContext({
    URLSearchParams, AbortController, AbortSignal, performance, setTimeout: () => 0, clearTimeout() {},
    requestAnimationFrame() {}, location: { pathname: "/lab/test", search: "", origin: "test" },
    ResizeObserver: class { observe() {} }, LabCore: C, matchMedia: () => ({ matches: false, addEventListener() {} }),
    document: { getElementById: get, addEventListener() {}, visibilityState: "visible", body: node() },
    window: { addEventListener() {} },
  });
  const run = code => vm.runInContext(code, page);
  run(fs.readFileSync(path.join(__dirname, "static", "common.js"), "utf8"));
  Object.assign(page, { uiStore: () => new Map(), icon: name => name, el: (tag, attrs, ...children) => ({ tag, attrs, children }) });
  run(fs.readFileSync(path.join(__dirname, "static", "lab.js"), "utf8").replace(/\nstart\(\);\s*$/, ""));
  const named = (name, message) => () => { throw Object.assign(new Error(message), { name }); };
  const lost = named("TypeError", "Failed to fetch");
  const silent = named("TimeoutError", "signal timed out");
  const answer = body => () => ({ ok: true, status: 200, headers: { get: () => null }, json: async () => body() });
  const opened = async reply => {
    get("smeta").extra = [];
    page.fetch = async () => reply();
    await page.start();
    assert.equal(get("sname").textContent, "Không mở được phiên");
    return [get("smeta").textContent, ...get("smeta").extra.filter(x => x.tag).map(x => x.children.join(""))];
  };
  assert.deepEqual(await opened(lost), ["Mất kết nối với Lab.", "Tải lại phiên"]);
  assert.deepEqual(await opened(silent), ["Máy chủ không trả lời kịp."]);
  assert.deepEqual(await opened(answer(silent)), ["Máy chủ không trả lời kịp."], "the answer stops half way");
  assert.deepEqual(await opened(answer(named("SyntaxError", "Unexpected token"))), ["Không đọc được phản hồi của Lab."]);
  // The status poll of an open page.
  page.renderCore = page.refreshProgress = () => {};
  run("S.core = {}");
  for (const [reply, text] of [[lost, "Mất kết nối."], [silent, "Máy chủ không trả lời kịp."]]) {
    page.fetch = async () => reply();
    await page.pollCore();
    await page.pollCore();
    assert.equal(run("coreError"), text);
  }
}

// ---- #8993 finding 3: send only to the conversation on screen ----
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
assert.equal(C.failText({ status: 200, code: "khong_co_phien_ban_quyen" }), "phản hồi thiếu hoặc mâu thuẫn số kiểm nguồn");

// Missing-source reason matched on tin, ban and phan of the step itself (#9051: no more "không biết lý do").
const gapStep = { thieu_nguon: [{ tin: "m2", ban: 1, phan: "f1", loai: "tep", ly_do: "thu_quyen_tai_moc" }, { tin: "m5", ban: 2, phan: "f1", loai: "tep", ly_do: "khong_co_quyen_tai_moc" }] };
assert.equal(C.missingFor(gapStep, "m2", 1, "f1"), "thu_quyen_tai_moc");
assert.equal(C.missingFor(gapStep, "m5", 1, "f1"), null, "another version of the message does not count");
assert.equal(C.missingFor(gapStep, "m2", 1, "c1"), null);
assert.equal(C.missingText("thu_quyen_tai_moc"), "Đã có quyền rồi bị rút, đến mốc này chưa được cấp lại");
assert.equal(C.missingText("khong_co_quyen_tai_moc"), "Chưa được cấp quyền đọc từ lúc gửi đến mốc này");
assert.equal(C.hiddenText("khong_co_quyen").includes("không biết"), false);
assert.equal(C.hiddenText("thieu_nguon"), "Core không nhận phần này");       // Steps stored since #9409.

// A tiny model of lab.js: request(start) -> response {rev, at}; check() = /quyen sent now (or at "sent").
function page() {
  const R = C.revisions();          // 500 ms from the send of the confirming check (#9131), hidden at 450 (#9155)
  let now = 0;
  const net = {
    R,
    at: (ms) => { now = ms; },
    now: () => now,
    start: () => R.tick(),
    // The answer to a request started at "start" (sent at wall "sent") arrives now carrying revision "rev".
    arrive(start, rev, sent = now) { R.see(rev, start, sent); return { rev, at: R.tick() }; },
    // A /quyen check sent at "sent" answered now (default: sent and answered now).
    check(rev, sent = now, start = R.tick()) { return R.see(rev, start, sent); },
    shown: (m) => R.ok(m, now),
  };
  return net;
}

async function main() {
  await labStatus();
  assert.equal(C.revisions().validMs, 500);
  assert.equal(C.revisions().marginMs, 50, "content leaves at send + 450 ms so it is gone from every frame before 500");
  // (a) Second Lab window withdraws image m2 at p11 while this page's image request (prepared at p10) is held.
  //     The 200 arrives after the server's 403 for a newer request; it must never be drawn.
  {
    const p = page();
    p.check(10);                                   // Page knows 10 events, confirmed.
    const s = p.start();                           // Image request m2.v1.f1 at mốc 8.
    const img = p.arrive(s, 10);
    assert.equal(p.shown(img), false, "late 200 is not drawn before a check sent after it arrived");
    assert.equal(p.R.why(img, p.now()), "cho");
    assert.equal(p.check(11), "grew");             // /quyen sent after arrival answers 11.
    assert.equal(p.shown(img), false, "revision 10 < 11: dropped, never drawn");
    assert.equal(p.R.why(img, p.now()), "cu");
    const img2 = p.arrive(p.start(), 11);
    assert.equal(p.shown(img2), false);
    p.check(11);
    assert.equal(p.shown(img2), true);
    // A check that was already in flight before the bytes arrived does not count.
    const q = p.start();
    const img3 = p.arrive(p.start(), 11);
    p.check(11, p.now(), q);
    assert.equal(p.shown(img3), false, "a /quyen sent before arrival does not confirm it");
  }
  // (b) The Inspector itself gets 403 (rev 11) for the image while /core answers 503 (no number):
  //     the record (rev 10) with its file-read mark is hidden at once, without waiting for /core.
  {
    const p = page();
    const step = p.arrive(p.start(), 10);
    p.check(10);
    assert.equal(p.shown(step), true, "record with f1 read mark shown");
    p.at(100);
    assert.equal(p.R.see(null, p.start(), p.now()), "none", "/core 503 carries no number and changes nothing");
    p.arrive(p.start(), 11);                       // 403 thu_quyen, X-Lab-Revision: 11.
    assert.equal(p.shown(step), false, "403 with a newer number hides the record and file-read marks now");
    const p2 = page();
    const st2 = p2.arrive(p2.start(), 10); p2.check(10);
    assert.equal(p2.shown(st2), true);
    p2.arrive(p2.start(), 10);                      // 403 at 10: labFetch invalidates.
    p2.R.invalidate();
    assert.equal(p2.shown(st2), false, "any 403 invalidates every source-derived item read before it");
    const again = p2.arrive(p2.start(), 10); p2.check(10);
    assert.equal(p2.shown(again), true, "the record read after the 403 is drawn");
  }
  // (c) A late list (rev 10, still with text m2) next to a detail at rev 11 (masked): the list is not drawn.
  {
    const p = page();
    const listReq = p.start();
    const detail = p.arrive(p.start(), 11);
    const list = p.arrive(listReq, 10);
    p.check(11);
    assert.equal(p.shown(detail), true);
    assert.equal(p.shown(list), false, "list and detail are only drawn at the same, newest revision");
  }
  // (d) Reopening the Inspector, or a chat frame changing access: nothing read before is drawn again.
  {
    const p = page();
    const st = p.arrive(p.start(), 8); p.check(8);
    p.R.invalidate();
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
  // (e) #9131: confirmation 320 ms late. Check sent at t=0 (server at 10), withdrawal recorded at t=10,
  //     answer "10" arrives at t=320. It may show only until t=450 (send + 500 minus the 50 ms margin), so it has
  //     left the page, timer and next frame included, before send + 500.
  {
    const p = page();
    p.check(10);
    const img = p.arrive(p.start(), 10);           // bytes at t=0
    const q = p.start();                            // check sent at t=0 (after arrival)
    p.at(320); p.check(10, 0, q);                   // its late answer
    assert.equal(p.shown(img), true, "shown on a confirmation sent 320 ms ago");
    p.at(449.9); assert.equal(p.shown(img), true);
    p.at(450); assert.equal(p.shown(img), false, "a late answer does not extend validity past send + 450 ms");
    assert.equal(p.R.why(img, p.now()), "mat");
    assert.equal(p.R.until(), 450);
    // The next check (sent at 150, after the withdrawal) answers 11 at 470: hidden even earlier.
    const p2 = page();
    p2.check(10);
    const im2 = p2.arrive(p2.start(), 10);
    const q1 = p2.start(); const q2 = p2.start();
    p2.at(320); p2.check(10, 0, q1);
    assert.equal(p2.shown(im2), true);
    p2.at(470); assert.equal(p2.check(11, 150, q2), "grew");
    assert.equal(p2.shown(im2), false);
  }
  // (f) Confirmation later than 450 ms (here 650, and 460): never drawn on it.
  {
    const p = page();
    p.check(10);
    const img = p.arrive(p.start(), 10);
    const q = p.start();
    p.at(650); p.check(10, 0, q);
    assert.equal(p.shown(img), false, "an answer arriving 650 ms after its send never shows anything");
    assert.equal(p.R.why(img, p.now()), "mat");
    const p2 = page();
    p2.check(10);
    const im2 = p2.arrive(p2.start(), 10);
    const q2 = p2.start();
    p2.at(460); p2.check(10, 0, q2);
    assert.equal(p2.shown(im2), false, "cost of the margin: an answer 460 ms late no longer shows anything");
  }
  // (g) Network stalled: no answer at all. What was shown leaves at last send + 450 (the page's timer re-renders).
  {
    const p = page();
    const st = p.arrive(p.start(), 5);
    p.at(40); p.check(5, 40);
    assert.equal(p.shown(st), true);
    p.at(489.9); assert.equal(p.shown(st), true);
    p.at(490); assert.equal(p.shown(st), false, "stalled: hidden 450 ms after the last confirmed send");
    p.at(900); p.check(5);
    assert.equal(p.shown(st), true, "a new confirmation of the same number shows it again");
  }
  // (h) An old response arriving late never lowers the number or confirms anything.
  {
    const p = page();
    const old = p.start();
    p.check(12);
    const item = p.arrive(p.start(), 12);
    assert.equal(p.R.see(11, old, p.now()), "old");
    assert.equal(p.R.v.max, 12);
    assert.equal(p.shown(item), false, "an old answer is not a confirmation");
  }
  // (i) The Lab page refused (403 without a number, operator access lost): nothing shown, even data confirmed
  //     a moment ago; after access returns, only data read and confirmed again is shown.
  {
    const p = page();
    const st = p.arrive(p.start(), 7); p.check(7);
    assert.equal(p.shown(st), true);
    p.R.block(true);
    assert.equal(p.shown(st), false);
    assert.equal(p.R.why(st, p.now()), "chan");
    p.check(7);
    assert.equal(p.shown(st), false, "a 200 in flight from before the refusal does not lift it");
    p.R.block(false);
    assert.equal(p.shown(st), false, "access back: old data stays hidden");
    const again = p.arrive(p.start(), 7); p.check(7);
    assert.equal(p.shown(again), true);
    // Bounded probing while refused: 2, 4, 8, 16, then 30 s.
    assert.deepEqual([0, 1, 2, 3, 4, 5, 9].map(C.denyWait), [2000, 4000, 8000, 16000, 30000, 30000, 30000]);
    assert.equal(C.denyWait(-1), 2000);
  }
  // (j) Cadence vs margin: checks every 100 ms (lab.js CHECK_EVERY), every answer L ms late. Content stays on
  //     screen without a gap while L <= 350 (as before the margin, with checks every 150 ms); at 400 it blinks.
  for (const [lag, gapless] of [[0, true], [320, true], [350, true], [400, false]]) {
    const p = page();
    p.check(10);
    const img = p.arrive(p.start(), 10);
    const sends = [];
    for (let t = 0; t <= 3000; t += 100) sends.push({ t, start: p.start() });
    let gap = false, seen = false;
    for (let now = 0; now <= 3000; now += 1) {
      p.at(now);
      for (const q of sends) if (q.t + lag === now) p.check(10, q.t, q.start);
      const on = p.shown(img);
      if (on) seen = true; else if (seen) gap = true;
    }
    assert.equal(seen, true, `lag ${lag}: shown`);
    assert.equal(!gap, gapless, `lag ${lag}: ${gapless ? "no gap" : "gaps"}`);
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
  // ---- #9509: recalled messages keep their content; the state is said in words ----
  {
    const part = { phan: "c1", loai: "chu", chu: "x" }, hidden = { phan: "c1", loai: "chu", an: true };
    const log = (kept) => ({ theo_tin: { m1: [
      { moc: 3, tin: "m1", loai: "tin", phan: [part] }, { moc: 5, tin: "m1", loai: "sua", phan: [part, part] },
      { moc: 7, tin: "m1", loai: "thu_hoi_tin", ...(kept ? { giu_noi_dung: true } : {}) }] } });
    assert.deepEqual(C.recallAfter(log(true), "m1", 3), { moc: 7, kept: true }, "a mốc before the recall can point to it");
    assert.equal(C.recallAfter(log(true), "m1", 7), null, "at the recall itself nothing comes later");
    assert.equal(C.recallAfter(null, "m1", 3), null);
    assert.equal(C.recallInStep({ tin: "m1" }, log(true), 3), null, "no mark in the input before the recall");
    assert.deepEqual(C.recallInStep({ tin: "m1", thu_hoi: true, moc_thu_hoi: 7, giu_noi_dung: true }, null, 9), { moc: 7, kept: true });
    assert.deepEqual(C.recallInStep({ tin: "m1", thu_hoi: true, moc_thu_hoi: 5, giu_noi_dung: true }, log(true), 9),
      { moc: 7, kept: true }, "use the platform offset including receipts");
    assert.deepEqual(C.recallInStep({ tin: "m1", thu_hoi: true }, log(false), 9), { moc: 7, kept: false }, "old record: mốc from the index");
    assert.deepEqual(C.recallInStep({ tin: "m1", thu_hoi: true }, null, 9), { moc: null, kept: false });
    assert.equal(C.recallText({ moc: 7, kept: true }, [part, hidden]), "Đã thu hồi ở mốc 7 · Safeguard giữ nội dung");
    assert.equal(C.recallText({ moc: 7, kept: true }, [hidden]), "Đã thu hồi ở mốc 7 · Safeguard không đọc được", "blocked parts are not claimed as kept");
    assert.equal(C.recallText({ moc: null, kept: false }), "Đã thu hồi · đã gỡ khỏi bản ghi", "really removed still says so");
    assert.equal(C.lastParts(log(true), "m1").length, 2, "parts of the version at the recall");
    assert.equal(C.lastParts(log(true), "m9"), null);
    const input = (extra) => C.facts({ trang_thai: "xong", dau_vao: { lich_su: [{ tin: "m1", ...extra }, { tin: "m2" }], su_kien: { loai: "tin", tin: "m3" } } })[0];
    assert.match(Object.values(input({ thu_hoi: true, giu_noi_dung: true })).join(" "), /1 tin đã thu hồi/);
    assert.doesNotMatch(Object.values(input({})).join(" "), /thu hồi/);
  }
  await labPlayback();
  await labErrors();
  await require("./scenario_run.js")();
  console.log("lab-core: OK");
}
main().catch((error) => { console.error(error); process.exit(1); });

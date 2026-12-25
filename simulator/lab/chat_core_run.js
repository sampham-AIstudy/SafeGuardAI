// Test phase 2 static/chat-core.js under Node with handwritten expectations.
// test_dot2.py invokes node simulator/lab/chat_core_run.js and expects chat-core: OK or exit 1.
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const context = vm.createContext({ URL });
vm.runInContext(fs.readFileSync(path.join(__dirname, "static", "chat-core.js"), "utf8"), context, { filename: "chat-core.js" });
const C = vm.runInContext("ChatCore", context);
const plain = (value) => JSON.parse(JSON.stringify(value));
const names = { A: "Bút", B: "Mây" };
const name = (id) => names[id] || id;
const clock = (ns) => (ns ? `t${ns}` : "?");

{
  const status = { status: "theo_kip", kind: "thu", through: 4 };
  const last = { tin: "m1", ban: 2, moc: 4 };
  assert.match(C.guardText(null), /Chưa rõ/);
  assert.match(C.guardText({ status: "offline", failure: "Máy chủ gặp lỗi" }), /Máy chủ gặp lỗi/);
  assert.match(C.guardText({ status: "loi", errorAt: 8 }), /lỗi ở mốc 8/);
  assert.equal(C.unindexed({ tin: [last] }, []).size, 1);
  assert.equal(C.unindexed({ tin: [{ ...last, ban: 3 }] }, [last]).size, 1);
  assert.equal(C.unindexed({ tin: [{ ...last, thu_hoi: true }] }, [last]).size, 1);
  assert.match(C.guardText(status, !C.unindexed({ tin: [last] }, [last]).size), /không đánh giá/);
  assert.match(C.guardText({ ...status, pending: true }, true), /Chưa rõ/);
  assert.match(C.guardText({ ...status, kind: "that", live: true }, true), /Chưa rõ mức độ/);
}

{
  const raw = "<img src=x>";
  assert.deepEqual(plain(C.readDraft({ text: raw, files: [raw, {}], replyTo: {} })), { text: raw, files: [raw], replyTo: null });
  assert.equal(C.readDraft(null).text, "");
  const pending = { signature: "same", id: "sent" };
  assert.equal(C.retryId(pending, "same", () => "new"), "sent");
  assert.equal(C.retryId(pending, "changed", () => "new"), "new");
}

{
  const listeners = {};
  const player = {
    currentTime: 0, duration: 4, paused: true,
    addEventListener: (type, fn) => { listeners[type] = fn; },
    removeEventListener: type => { delete listeners[type]; },
  };
  C.measureVoice(player);
  listeners.loadedmetadata();
  assert.equal(player.currentTime, 0);
  player.duration = Infinity;
  C.measureVoice(player);
  listeners.loadedmetadata();
  assert.ok(player.currentTime > 120);
  player.duration = 6;
  listeners.durationchange();
  assert.equal(player.currentTime, 0);
  assert.ok(!listeners.durationchange);
}

// Punycode, missing schemes and malformed links.
assert.equal(C.linkHost("https://Example.COM/x"), "example.com");
assert.equal(C.linkHost("www.ví-dụ.vn"), "www.xn--v-d-rma6749a.vn");
assert.equal(C.linkHost("vcb-xacthuc.com/dang-nhap"), "vcb-xacthuc.com");
assert.equal(C.linkHost("http://"), null);

// Split using server links even when emoji precede the URL.
assert.deepEqual(plain(C.splitLinks("Vào https://a.vn/x nhé", [{ url: "https://a.vn/x", mien: "a.vn" }])),
  [{ chu: "Vào " }, { url: "https://a.vn/x", mien: "a.vn" }, { chu: " nhé" }]);
assert.deepEqual(plain(C.splitLinks("😀 a.vn", [{ url: "a.vn", mien: "a.vn" }])), [{ chu: "😀 " }, { url: "a.vn", mien: "a.vn" }]);
assert.deepEqual(plain(C.splitLinks("không có", [])), [{ chu: "không có" }]);
assert.deepEqual(plain(C.splitLinks("x", [{ url: "b.vn", mien: "b.vn" }])), [{ chu: "x" }]);

// Quote original, edited, withdrawn, absent and voice targets. An old read flag adds no lock mark (#9409).
let q = C.quoteView({ tin: "m1", ban: 1, nguoi_gui: "B", trang_thai: "da_sua", noi_dung: "Thứ Bảy", tep: [], safeguard_doc_duoc: false }, name);
assert.deepEqual(plain(q), { tieu_de: "Trả lời Mây", chu: "Thứ Bảy", ghi_chu: "bản 1 · tin gốc đã sửa sau đó", dieu_huong: true, mat: false });
q = C.quoteView({ tin: "m1", ban: 2, nguoi_gui: "B", trang_thai: "thu_hoi" }, name);
assert.deepEqual(plain(q), { tieu_de: "Trả lời Mây", chu: "Tin gốc đã thu hồi", ghi_chu: null, dieu_huong: false, mat: true });
assert.equal(C.quoteView({ tin: "m9", ban: 1, trang_thai: "khong_co" }, name).dieu_huong, false);
q = C.quoteView({ tin: "m2", ban: 1, nguoi_gui: "A", trang_thai: "con", noi_dung: null, tep: [{ dang: "am_thanh", ten: "t.webm", nguon: "ghi_am" }], safeguard_doc_duoc: true }, name);
assert.equal(q.chu, "🎤 Tin thoại");
assert.equal(C.fileSummary([{ dang: "anh", ten: "a.png" }, { dang: "pdf", ten: "b.pdf" }, { dang: "tep", ten: "c.zip" }]), "🖼 Ảnh và 2 tệp khác");
assert.equal(C.quoteView({ tin: "m1", ban: 1, nguoi_gui: "A", trang_thai: "con", noi_dung: "x".repeat(200), tep: [] }, name).chu.length, 140);

// Describe only confirmed receipt signals.
let r = C.receiptText({ ban: 1, luu: 5 }, "Mây", clock);
assert.equal(r.nhan, "Đã gửi");
assert.match(r.chi_tiet, /Chưa có ứng dụng nào của Mây báo đã nhận/);
r = C.receiptText({ ban: 1, luu: 5, nhan: { wall: 6, hien_thi: "hidden" } }, "Mây", clock);
assert.equal(r.nhan, "Đã nhận (tab nền)");
r = C.receiptText({ ban: 2, luu: 5, nhan: { wall: 6, hien_thi: "visible" }, doc: { wall: 7, hien_thi: "visible" } }, "Mây", clock);
assert.equal(r.nhan, "Đã xem");
assert.match(r.chi_tiet, /không chắc là Mây đã đọc/);
// Sessions played from a file show story time, so receipts leave the machine times out.
const untimed = C.receiptText({ ban: 1, luu: 5, nhan: { wall: 6, hien_thi: "visible" }, doc: { wall: 7, hien_thi: "visible" } }, "Mây", null);
assert.equal(untimed.nhan, "Đã xem");
assert.doesNotMatch(untimed.chi_tiet, / lúc /);
assert.match(untimed.chi_tiet, /^Máy chủ đã lưu bản 1\. Ứng dụng của Mây đã nhận bản này\. /);
r = C.receiptText({ ban: 2, luu: 5, ban_cu: { ban: 1, muc: "doc" } }, "Mây", clock);
assert.equal(r.nhan, "Đã gửi");
assert.equal(r.ban_cu, "bản 1 đã xem");

// Pending receipts
const msgs = [
  { tin: "m1", ban: 1, cua_toi: false, thu_hoi: false, da_bao: [] },
  { tin: "m2", ban: 2, cua_toi: false, thu_hoi: false, da_bao: ["nhan"] },
  { tin: "m3", ban: 1, cua_toi: true, thu_hoi: false },
  { tin: "m4", ban: 1, cua_toi: false, thu_hoi: true },
  { tin: "m5", ban: 1, cua_toi: false, thu_hoi: false, da_bao: ["nhan", "doc"] },
];
assert.deepEqual(plain(C.receiptsToSend(msgs, new Set(["m1@1", "m2@2", "m5@1"]), false, new Set())), [{ tin: "m1", ban: 1, muc: "nhan" }]);
assert.deepEqual(plain(C.receiptsToSend(msgs, new Set(["m1@1", "m2@2", "m5@1"]), true, new Set(["m1@1:nhan"]))),
  [{ tin: "m1", ban: 1, muc: "doc" }, { tin: "m2", ban: 2, muc: "doc" }]);
assert.deepEqual(plain(C.receiptsToSend(msgs, new Set(["m2@1"]), true, new Set())), [{ tin: "m1", ban: 1, muc: "nhan" }]);

// Attachment tray
const limits = { tep_moi_tin: 10, tep_toi_da: 10485760, tin_tep_toi_da: 26214400, con_lai: 1000000 };
assert.equal(C.trayCheck([{ name: "a", size: 10 }], limits).ok, true);
assert.equal(C.trayCheck(Array.from({ length: 11 }, (_, i) => ({ name: `f${i}`, size: 1 })), limits).ok, false);
let t = C.trayCheck([{ name: "lon.bin", size: 10485761 }], limits);
assert.deepEqual(plain(t.errors), ["lon.bin quá 10.0 MB."]);
t = C.trayCheck([{ name: "a", size: 9000000 }, { name: "b", size: 9000000 }, { name: "c", size: 9000000 }], limits);
assert.match(t.errors[0], /vượt 25.0 MB mỗi tin/);
t = C.trayCheck([{ name: "a", size: 2000000 }], limits);
assert.equal(t.ok, true);
assert.equal(t.warnings.length, 1);
assert.equal(C.trayCheck([{ name: "a", size: 2 }, { name: "b", size: 2 }], { tep_moi_tin: 1, tep_toi_da: 10, con_lai: 100 }).ok, false);

// micro
assert.match(C.micError("NotAllowedError"), /bị chặn/);
assert.match(C.micError("NotFoundError"), /Không tìm thấy micro/);
assert.match(C.micError("LaError"), /LaError/);
assert.equal(C.recorderType((t) => t === "audio/ogg;codecs=opus"), "audio/ogg;codecs=opus");
assert.equal(C.recorderType(() => false), "");
assert.equal(C.extensionOf("audio/webm;codecs=opus"), "webm");
assert.equal(C.fmtDuration(65.7), "1:05");

const CP = new Proxy(C, { get: (t, k) => (...a) => plain(t[k](...a.map(plain))) });   // Convert to this realm before deep comparison.
// Respect server batch limits for 201 pending messages.
const many = Array.from({ length: 201 }, (_, i) => ({ tin: `m${i + 1}`, ban: 1, muc: "nhan" }));
assert.deepEqual(CP.receiptBatches(many, 200).map((b) => b.length), [200, 1]);
assert.deepEqual(CP.receiptBatches(many, 200).flat(), many);
assert.deepEqual(CP.receiptBatches([], 200), []);
// Keep nhan and doc for a message version together.
const pairs = Array.from({ length: 101 }, (_, i) => [{ tin: `m${i + 1}`, ban: 1, muc: "nhan" }, { tin: `m${i + 1}`, ban: 1, muc: "doc" }]).flat();
const split = CP.receiptBatches(pairs, 3);
assert.ok(split.every((b) => b.length <= 3));
assert.deepEqual(split.flat(), pairs);
for (const b of split) assert.ok(b[0].muc === "nhan", "lô không bắt đầu bằng doc mồ côi");
assert.deepEqual(CP.receiptBatches(pairs, 200).map((b) => b.length), [200, 2]);
assert.deepEqual(CP.receiptBatches(pairs.slice(0, 2), 1).map((b) => b.length), [1, 1]);
assert.deepEqual(CP.receiptsToRetry({ muc: [
  { tin: "m1", ban: 1, muc: "nhan", ket_qua: "ghi" }, { tin: "m1", ban: 1, muc: "doc", ket_qua: "doc_can_tab_dang_hien" },
  { tin: "m2", ban: 1, muc: "nhan", ket_qua: "tin_da_thu_hoi" }, { tin: "m3", ban: 2, muc: "nhan", ket_qua: "da_co" }] }), ["m1@1:doc"]);
assert.deepEqual(CP.receiptsToRetry(null), []);

// #9354: an edit after the version changed keeps its own place. Read the chat as [mốc or mark text] from top to bottom.
{
  const it = (moc, loai, tin, conv = "h1") => ({ moc, loai, tin, hoi_thoai: conv, dong: loai === "tin" ? null : `${loai} ${tin || ""}`.trim(), rv: false });
  const read = (items, marks, tins) => {
    const { sent, lines } = C.placeMoc(items, marks, "h1"), queue = [...lines], out = [];
    const flush = (to) => { while (queue.length && queue[0].at < to) { const q = queue.shift(); out.push(q.mark ? q.mark.text : q.item.moc); } };
    for (const tin of tins) { flush(sent.get(tin).moc); out.push(sent.get(tin).moc); }
    flush(Infinity);
    return out;
  };
  const base = [it(1, "mo_hoi_thoai"), it(2, "mo_hoi_thoai", null, "h2"), it(3, "tin", "m1"), it(4, "sua", "m1")];
  // m1 on A, choose B, edit m1: B rebuilds 1–3 and handles the edit live.
  assert.deepEqual(read(base, [{ at: 0.5, text: "B dựng lại" }, { at: 3.5, text: "B trực tiếp" }], ["m1"]), ["B dựng lại", 1, 3, "B trực tiếp", 4]);
  // Back to A, then send m2: A rebuilds only the edit.
  const more = [...base, it(5, "tin", "m2")];
  assert.deepEqual(read(more, [{ at: 3.5, text: "A dựng lại" }, { at: 4.5, text: "A trực tiếp" }], ["m1", "m2"]), [1, 3, "A dựng lại", 4, "A trực tiếp", 5]);
  // Several edits of an old message after a newer one, then a recall: each mốc once, in order.
  const many = [...more, it(6, "sua", "m1"), it(7, "sua", "m1"), it(8, "thu_hoi_tin", "m1")];
  assert.deepEqual(read(many, [], ["m1", "m2"]), [1, 3, 4, 5, 6, 7, 8]);
  // Malformed marks are dropped; no list means no marks at all.
  assert.deepEqual(read(base, [null, { at: "1", text: "x" }, { at: 1 }], ["m1"]), [1, 3, 4]);
  assert.deepEqual(plain(C.placeMoc(null, undefined, "h1").lines), []);
}

// #9552: the warning card after a recall. The server says which cited messages are gone.
{
  const card = (refs, gone, more = {}) => ({ can_cu: refs, trang_thai_can_cu: refs.map((r, i) => ({ tin: r.split(/[@.]/)[0], thu_hoi: gone[i], moc_thu_hoi: gone[i] ? 6 : null })), co_tin_thu_hoi: gone.some(Boolean), ...more });
  const plain = (x) => JSON.parse(JSON.stringify(x));
  assert.deepEqual(plain(C.cardBasis(card(["m1@2", "m2.v1.c1", "m2.v1.f1", "m3"], [true, false, false, false]))), [
    { ref: "m1@2", tin: "m1", ban: "2", gone: true }, { ref: "m2.v1.c1", tin: "m2", ban: "1", gone: false }, { ref: "m3", tin: "m3", ban: null, gone: false }], "parts of one message are one button");
  assert.deepEqual(plain(C.cardBasis({ can_cu: ["m1@1"] })), [{ ref: "m1@1", tin: "m1", ban: "1", gone: false }], "older answers without states");
  assert.equal(C.recallNote(card(["m1@1"], [false])), "");
  assert.equal(C.recallNote(card(["m1@1"], [false], { loi_chung: true })), "Safeguard đã rút gọn lời cảnh báo này.");
  assert.equal(C.recallNote(card([], [], { loi_chung: true, loai_the: "hoi" })), "Safeguard đã rút gọn câu hỏi này.");
  assert.equal(C.recallNote(card([], [], { loi_chung: true, co_tin_thu_hoi: true })), "Hội thoại này có tin đã được thu hồi.");
  assert.equal(C.recallNote(card(["m1@1"], [true], { loi_chung: true })), "Tin liên quan đã được thu hồi.");
  assert.equal(C.recallNote(card(["m1@1"], [true])), "Tin liên quan đã được thu hồi.");
  assert.equal(C.recallNote(card(["m1@1", "m2@1"], [true, true])), "Các tin liên quan đã được thu hồi.");
  assert.equal(C.recallNote(card(["m1@1", "m2@1"], [true, false])), "Có tin liên quan đã được thu hồi.");
  assert.match(C.recallNote(card([], [], { co_tin_thu_hoi: true })), /^Hội thoại này có tin đã được thu hồi\./, "no basis: never point at one message");
}

// Run the actual keyboard and scroll handlers with a small event surface.
// Layout, paint and real focus are checked separately in a browser.
function chatPage(embedded = false, storage = new Map()) {
  const handlers = {};
  const node = { addEventListener(type, fn) { if (type === "submit") handlers.submit = fn; },
    replaceChildren() {}, setAttribute() {}, removeAttribute() {} };
  const page = vm.createContext({
    ChatCore: C, crypto: require("node:crypto").webcrypto, TextEncoder,
    location: { pathname: "/chat/test", hash: "", search: "?nhung=1" }, URLSearchParams,
    window: node, document: {
      documentElement: { classList: { add() {} } }, visibilityState: "visible", addEventListener(type, fn) { handlers[type] = fn; },
      getElementById: () => node, querySelector: selector => selector === ".lightbox" ? null : node,
    },
    CSS: { escape: String }, uiStore: () => storage, setInterval() {}, api: () => new Promise(() => {}),
  });
  page.window.parent = embedded ? { postMessage() {} } : page.window;
  page.window.frameElement = { hidden: embedded };
  const evaluate = code => vm.runInContext(code, page);
  evaluate(fs.readFileSync(path.join(__dirname, "static", "chat.js"), "utf8"));
  return { page, node, handlers, evaluate };
}

{
  const { page, node, evaluate } = chatPage(true);
  page.el = (_, attrs, shield, label) => ({ shield, label });
  page.icon = name => name;
  node.replaceChildren = badge => { node.badge = badge; };
  for (const [input, label, shield] of [
    [{ live: false, noCore: true }, "Vai cần bảo vệ · chưa có Core", null],
    [{ live: false, kind: "that", status: "loi" }, "Vai cần bảo vệ", null],
    [{ status: "offline" }, "Vai cần bảo vệ", null],
    [{ live: true }, "Được bảo vệ", "shield"],
  ]) {
    page.input = input;
    evaluate("progress = input; renderProtection({bao_ve:true}, {})");
    assert.deepEqual(node.badge, { label, shield });
  }
}

{
  const { node, evaluate } = chatPage(true);
  const reports = [];
  node.parent.postMessage = message => reports.push(plain(message));
  evaluate('labCore = true; state = {tin: [{tin:"m1", ban:1}, {tin:"m2", ban:1}]}; labMoc = {items: [{tin:"m1", ban:1, moc:3}, {tin:"m2", ban:1, moc:4}]}; progress = {status:"theo_kip", kind:"thu", through:4}');
  const guard = () => { evaluate("renderGuard({bao_ve:true})"); return node.textContent; };
  assert.match(guard(), /đã chạy xong/);
  evaluate("state.tin[0].ban++");
  assert.doesNotMatch(guard(), /đã chạy xong/, "an earlier message was edited");
  assert.deepEqual(reports, [{ type: "lab-pending", pending: true }]);
  evaluate("state.tin = []");
  assert.doesNotMatch(guard(), /đã chạy xong/, "switching chats cannot confirm an edit");
  assert.equal(reports.length, 1);
  evaluate('labMoc.items.push({tin:"m1", ban:2, moc:5, loai:"sua"})');
  assert.doesNotMatch(guard(), /đã chạy xong/);
  assert.deepEqual(reports[1], { type: "lab-pending", pending: false });
  evaluate("progress.through = 5");
  assert.match(guard(), /đã chạy xong/);
  evaluate('state.cac_hoi_thoai = [{tin_cuoi:{tin:"m3"}}]');
  assert.doesNotMatch(guard(), /đã chạy xong/, "another conversation changed");
  evaluate('progress.kind = "that"; progress.live = true');
  assert.doesNotMatch(guard(), /Đã xử lý/);
  evaluate('labMoc.items.push({tin:"m3", ban:1, moc:6}); progress.through = 6');
  assert.match(guard(), /Đã xử lý/);
}

{
  const { handlers, node, evaluate } = chatPage();
  let preventScroll = false;
  node.focus = options => { preventScroll = options?.preventScroll; };
  evaluate('render = () => {}; menuFor = "m1"; unseenNew = 3');
  handlers.keydown({ key: "Escape", preventDefault() {} });
  assert.equal(evaluate("followEnd"), false);
  assert.equal(preventScroll, true);
  evaluate('state = {tin: [{tin: "m1"}]}; editing = "m1"; let calls = 0; showEditor = () => calls++');
  evaluate('toEnd(); editing = "other"; toEnd()');
  assert.equal(evaluate("calls"), 1);
}

{
  const { page, evaluate } = chatPage();
  let calls = 0;
  page.act = () => calls++;
  page.confirm = message => { assert.match(message, /Safeguard vẫn giữ nội dung/); return false; };
  evaluate('withdraw("m1")');
  assert.equal(calls, 0);
  page.confirm = () => true;
  evaluate('withdraw("m1")');
  assert.equal(calls, 1);
}

{
  const { evaluate, page } = chatPage(true);
  assert.equal(evaluate("acting()"), false);
  // Even before the parent's deactivation message arrives, a hidden frame cannot act.
  assert.equal(evaluate("embedActive = true; acting()"), false);
  page.window.frameElement.hidden = false;
  assert.equal(evaluate("acting()"), true);
  page.document.visibilityState = "hidden";
  assert.equal(evaluate("acting()"), false);
}

{
  const { page, evaluate } = chatPage();
  page.el = (tag, attrs, children) => ({ tag, children });
  const note = evaluate('state = {}; messageMenu({}).children.at(-1)');
  assert.equal(note.tag, "span");
  assert.equal(note.children, "Chuyển tiếp cần phiên 3 người.");
  assert.equal(evaluate('state.cac_hoi_thoai = [{}]; messageMenu({}).children.length'), 0);
}

async function cardReports() {
  const { page, evaluate } = chatPage();
  const queue = [];
  let attempts = 0;
  page.requestAnimationFrame = fn => queue.push(fn);
  page.ApiError = class extends Error {};
  page.api = async () => {
    attempts++;
    if (attempts === 1) throw Error("offline");
    if (attempts === 3) throw new page.ApiError();
  };
  async function poll() {
    evaluate("reportCard(); reportCard()");
    while (queue.length) await queue.shift()();
  }
  evaluate("state = {the: {so: 1}}");
  await poll(); await poll(); await poll();
  assert.equal(attempts, 2, "retry network loss and stop after one success");
  evaluate("state.the.so = 2");
  await poll(); await poll();
  assert.equal(attempts, 3, "do not retry a refusal");
  evaluate("state.the.so = 3; reportCard(); state.the = null");
  await poll();
  assert.equal(attempts, 3, "skip a card that disappeared before paint");
}

async function chatFailures() {
  // The real transport and request IDs under the real Chat handlers.
  const { page, node, evaluate } = chatPage();
  vm.runInContext(fs.readFileSync(path.join(__dirname, "static", "common.js"), "utf8"), page);
  const notes = [], sent = [], made = [];
  page.setTimeout = fn => fn();
  page.toast = message => notes.push(message);
  const lost = () => { throw new TypeError("Failed to fetch"); };
  const answer = (status, body) => () => ({ ok: status === 200, status, headers: { get: () => "application/json" },
    json: async () => { if (body === undefined) throw new SyntaxError("not JSON"); return body; } });
  let reply = lost;
  page.fetch = async (url, init) => { sent.push(JSON.parse(init.body || "{}")); return reply(); };
  page.render = page.refresh = page.focusOverlay = async () => {};

  // Only a lost connection is called one; a refusal keeps its own reason.
  const said = async (answered, path = "sua") => {
    reply = answered;
    notes.length = 0;
    await page.actNow(path, {});
    return notes.join("");
  };
  assert.equal(await said(lost), "Mất kết nối với Lab. Chưa nhận được xác nhận. Hãy thử lại khi có kết nối.");
  for (const refused of [answer(409, { loi: "phien_khong_ho_tro_tra_loi" }), answer(500)]) {
    const text = await said(refused);
    assert.match(text, /^Không thực hiện được: /);
    assert.doesNotMatch(text, /kết nối|xác nhận/);
  }

  // Forwarding again from the same box repeats the request; another choice is a new one.
  page.el = (tag, attrs, ...children) => { const made1 = { tag, ...attrs, children, isConnected: true, remove() {},
    replaceChildren(...items) { this.children = items; }, querySelector: () => null }; made.push(made1); return made1; };
  page.HTMLInputElement = class {};
  page.document.body = { append() {} };
  node.focus = () => {};
  evaluate('state = { toi: {ten: "Mây"}, hoi_thoai: "h1", tin: [], cac_hoi_thoai: [{ id: "h1", ban: { id: "B", ten: "Bút" } }, { id: "h2", ban: { id: "C", ten: "Cò" } }] }');
  page.openForward({ tin: "m1", ban: 1, cua_toi: true, phan: [{ ma: "c1", loai: "chu", noi_dung: "Một" }, { ma: "c2", loai: "chu", noi_dung: "Hai" }] });
  const press = async answered => {
    reply = answered;
    notes.length = sent.length = 0;
    await made.filter(n => n.id === "fwd-send").at(-1).onclick();
    return { ids: [...new Set(sent.map(body => body.ma_yeu_cau).filter(Boolean))], text: notes.join("") };
  };
  const first = await press(lost);
  assert.equal(first.text, "Mất kết nối với Lab. Chưa nhận được xác nhận. Hãy bấm lại trong hộp này.");
  assert.equal(first.ids.length, 1, "the transport's own retries repeat one request");
  assert.deepEqual((await press(lost)).ids, first.ids, "pressing again repeats it");
  const refused = await press(answer(500));
  assert.deepEqual(refused.ids, first.ids);
  assert.match(refused.text, /^Không chuyển tiếp được: /);
  assert.doesNotMatch(refused.text, /kết nối|xác nhận/);
  made.find(n => n.type === "checkbox" && n.value === "c2").onchange();
  const changed = await press(lost);
  assert.notDeepEqual(changed.ids, first.ids, "another choice of parts is another request");
}

async function draftRetry() {
  const storage = new Map();
  const first = chatPage(false, storage);
  first.evaluate('conv = "ab"; text.value = "draft B"; rememberDraft(); conv = "ac"; text.value = "draft C"; rememberDraft()');
  let id = 0;
  const attempts = [], storedAtSend = [], notes = [];
  function reload() {
    const { page, node, handlers, evaluate } = chatPage(false, storage);
    evaluate('conv = "ab"; restoreDraft(conv); state = {hoi_thoai: conv, cac_hoi_thoai: [], tin: []}');
    assert.equal(node.value, "draft B");
    page.requestId = () => String(++id);
    page.toast = message => notes.push(message);
    page.setAttachment = page.render = page.toEnd = () => {};
    page.act = async (path, body) => {
      storedAtSend.push(storage.get("draft:ab:gui")?.id);
      attempts.push(body.ma_yeu_cau);
      if (attempts.length === 1) return null; // Lost reply, followed by reload.
      if (attempts.length === 2) {
        // The state refresh can fail even though the duplicate reply arrived.
        return { tin: "m1", trung_yeu_cau: true, da_thu_hoi: true };
      }
      return { tin: "m2" };
    };
    return { node, evaluate, send: () => handlers.submit({ preventDefault() {} }) };
  }
  await reload().send();
  assert.deepEqual(storedAtSend, ["1"], "save the request before sending");
  const chat = reload();
  await Promise.all([chat.send(), chat.send()]);
  assert.deepEqual(attempts, ["1", "1"]);
  assert.equal(chat.node.value, "draft B", "a recalled duplicate must keep the draft");
  assert.match(notes.at(-1), /thu hồi.*Gửi/);
  await chat.send();
  assert.deepEqual(attempts, ["1", "1", "2"]);
  assert.deepEqual(storedAtSend, attempts);
  assert.equal(chat.node.value, "");
  chat.evaluate('restoreDraft("ac")');
  assert.equal(chat.node.value, "draft C");
}

async function voiceRetry() {
  const { page, evaluate } = chatPage();
  const attempts = [], notes = [], revoked = [];
  let id = 0;
  page.requestId = () => String(++id);
  page.toast = message => notes.push(message);
  page.URL = { revokeObjectURL: url => revoked.push(url) };
  page.renderRecorder = page.render = page.toEnd = () => {};
  page.readBase64 = async () => "YQ==";
  page.act = async (path, body) => {
    assert.equal(path, "gui");
    assert.equal(body.tep[0].nguon, "ghi_am");
    attempts.push(body.ma_yeu_cau);
    if (attempts.length === 1) return null;
    if (attempts.length === 2) return { tin: "m1", trung_yeu_cau: true, da_thu_hoi: true };
    return { tin: "m2" };
  };
  evaluate('state = {tin: []}; rec = {stage: "nghe_lai", audio: {}, url: "blob:test", blob: {type: "audio/ogg"}}');
  const preview = evaluate("rec.audio");
  await page.sendVoice();
  await Promise.all([page.sendVoice(), page.sendVoice()]);
  assert.deepEqual(attempts, ["1", "1"]);
  assert.deepEqual(revoked, [], "keep the recording playable after a recalled duplicate");
  assert.equal(evaluate("rec?.audio"), preview);
  assert.match(notes.at(-1), /thu hồi.*Bản ghi.*Gửi tin thoại/);
  await page.sendVoice();
  assert.deepEqual(attempts, ["1", "1", "2"]);
  assert.deepEqual(revoked, ["blob:test"]);
  assert.equal(evaluate("rec"), null);
}

Promise.all([cardReports(), chatFailures(), draftRetry(), voiceRetry()]).then(() => process.stdout.write("chat-core: OK\n"));

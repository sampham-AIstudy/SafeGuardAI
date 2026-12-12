// Kiểm phần thuần của cửa sổ nhắn tin đợt 2 (static/chat-core.js) bằng Node, kết quả mong đợi viết tay.
// Dùng trong test_dot2.py: node simulator/lab/chat_core_run.js → in "chat-core: OK" hoặc lỗi đầu tiên (mã thoát 1).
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

// liên kết: tên miền punycode, không giao thức, hỏng
assert.equal(C.linkHost("https://Example.COM/x"), "example.com");
assert.equal(C.linkHost("www.ví-dụ.vn"), "www.xn--v-d-rma6749a.vn");
assert.equal(C.linkHost("vcb-xacthuc.com/dang-nhap"), "vcb-xacthuc.com");
assert.equal(C.linkHost("http://"), null);

// cắt chữ theo liên kết máy chủ đã tách; chữ có emoji trước liên kết vẫn đúng chỗ
assert.deepEqual(plain(C.splitLinks("Vào https://a.vn/x nhé", [{ url: "https://a.vn/x", mien: "a.vn" }])),
  [{ chu: "Vào " }, { url: "https://a.vn/x", mien: "a.vn" }, { chu: " nhé" }]);
assert.deepEqual(plain(C.splitLinks("😀 a.vn", [{ url: "a.vn", mien: "a.vn" }])), [{ chu: "😀 " }, { url: "a.vn", mien: "a.vn" }]);
assert.deepEqual(plain(C.splitLinks("không có", [])), [{ chu: "không có" }]);
assert.deepEqual(plain(C.splitLinks("x", [{ url: "b.vn", mien: "b.vn" }])), [{ chu: "x" }]);

// trích dẫn: đúng bản, sửa sau đó, thu hồi, không còn, tin thoại, khóa Safeguard
let q = C.quoteView({ tin: "m1", ban: 1, nguoi_gui: "B", trang_thai: "da_sua", noi_dung: "Thứ Bảy", tep: [], safeguard_doc_duoc: false }, name);
assert.deepEqual(plain(q), { tieu_de: "Trả lời Mây", chu: "Thứ Bảy", ghi_chu: "bản 1 · tin gốc đã sửa sau đó", dieu_huong: true, khoa: true, mat: false });
q = C.quoteView({ tin: "m1", ban: 2, nguoi_gui: "B", trang_thai: "thu_hoi" }, name);
assert.deepEqual(plain(q), { tieu_de: "Trả lời Mây", chu: "Tin gốc đã thu hồi", ghi_chu: null, dieu_huong: false, khoa: false, mat: true });
assert.equal(C.quoteView({ tin: "m9", ban: 1, trang_thai: "khong_co" }, name).dieu_huong, false);
q = C.quoteView({ tin: "m2", ban: 1, nguoi_gui: "A", trang_thai: "con", noi_dung: null, tep: [{ dang: "am_thanh", ten: "t.webm", nguon: "ghi_am" }], safeguard_doc_duoc: true }, name);
assert.equal(q.chu, "🎤 Tin thoại");
assert.equal(C.fileSummary([{ dang: "anh", ten: "a.png" }, { dang: "pdf", ten: "b.pdf" }, { dang: "tep", ten: "c.zip" }]), "🖼 Ảnh và 2 tệp khác");
assert.equal(C.quoteView({ tin: "m1", ban: 1, nguoi_gui: "A", trang_thai: "con", noi_dung: "x".repeat(200), tep: [] }, name).chu.length, 140);

// biên nhận: chỉ nói điều tín hiệu chứng minh
let r = C.receiptText({ ban: 1, luu: 5 }, "Mây", clock);
assert.equal(r.nhan, "Đã gửi");
assert.match(r.chi_tiet, /Chưa có ứng dụng nào của Mây báo đã nhận/);
r = C.receiptText({ ban: 1, luu: 5, nhan: { wall: 6, hien_thi: "hidden" } }, "Mây", clock);
assert.equal(r.nhan, "Đã nhận (tab nền)");
r = C.receiptText({ ban: 2, luu: 5, nhan: { wall: 6, hien_thi: "visible" }, doc: { wall: 7, hien_thi: "visible" } }, "Mây", clock);
assert.equal(r.nhan, "Đã xem");
assert.match(r.chi_tiet, /không chắc là Mây đã đọc/);
r = C.receiptText({ ban: 2, luu: 5, ban_cu: { ban: 1, muc: "doc" } }, "Mây", clock);
assert.equal(r.nhan, "Đã gửi");
assert.equal(r.ban_cu, "bản 1 đã xem");

// biên nhận cần gửi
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

// khay tệp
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

const CP = new Proxy(C, { get: (t, k) => (...a) => plain(t[k](...a.map(plain))) });   // kết quả về realm chính để so sâu
// chia lô biên nhận theo giới hạn máy chủ (D18 đợt 2: 201 tin tồn đọng)
const many = Array.from({ length: 201 }, (_, i) => ({ tin: `m${i + 1}`, ban: 1, muc: "nhan" }));
assert.deepEqual(CP.receiptBatches(many, 200).map((b) => b.length), [200, 1]);
assert.deepEqual(CP.receiptBatches(many, 200).flat(), many);
assert.deepEqual(CP.receiptBatches([], 200), []);
// nhan + doc của cùng tin@bản không bị tách qua hai lô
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

// quyền từng tệp trong khay, gửi cùng tin
assert.deepEqual(CP.sendPermissions([false, true], true, true), { f1: false, f2: true, c1: true });
assert.deepEqual(CP.sendPermissions([false, true], false, false), { f1: false, f2: true });
assert.deepEqual(CP.sendPermissions([], true, false), { c1: false });
// bỏ mục giữa: quyền đi theo mục, các mục sau dồn số mà giữ quyền của chính chúng
const trayItems = [{ n: "a.pdf", doc: false }, { n: "b.mp4", doc: true }, { n: "c.png", doc: false }];
trayItems.splice(0, 1);
assert.deepEqual(CP.sendPermissions(trayItems.map((t) => t.doc), false, true), { f1: true, f2: false });
assert.deepEqual(CP.shareLabel(true, []), { text: "🛡 Safeguard đọc", off: false });
assert.deepEqual(CP.shareLabel(false, []), { text: "🔒 Safeguard không đọc", off: true });
assert.deepEqual(CP.shareLabel(true, [false]), { text: "🛡 Safeguard đọc chữ", off: true });
assert.deepEqual(CP.shareLabel(false, [true, true]), { text: "🛡 Safeguard đọc tệp", off: true });
assert.deepEqual(CP.shareLabel(true, [false, true]), { text: "🛡 Safeguard đọc chữ + 1/2 tệp", off: true });
assert.deepEqual(CP.shareLabel(false, [false, false]), { text: "🔒 Safeguard không đọc", off: true });

// bản thu chờ gửi giữ quyền riêng: giá trị hiện ở nhãn/ô "tệp" cũng là giá trị gửi, khay giữ nguyên quyền của mình
const pdfOff = [{ n: "x.pdf", doc: false }];
for (const [trayDoc, recDoc] of [[false, true], [true, false]]) {
  const t = [{ n: "x.pdf", doc: trayDoc }], r = { stage: "nghe_lai", doc: recDoc };
  assert.deepEqual(CP.pendingFileFlags(t, r), [trayDoc, recDoc]);
  assert.deepEqual(CP.voicePermissions(r), { f1: recDoc });
  assert.equal(CP.shareLabel(true, CP.pendingFileFlags(t, r)).text, "🛡 Safeguard đọc chữ + 1/2 tệp");
  assert.deepEqual(CP.sendPermissions(t.map((x) => x.doc), true, true), { f1: trayDoc, c1: true });
}
assert.deepEqual(CP.pendingFileFlags(pdfOff, null), [false]);
assert.deepEqual(CP.pendingFileFlags(pdfOff, { stage: "dang_thu", doc: true }), [false], "chưa nghe lại thì chưa có bản thu chờ gửi");
assert.deepEqual(CP.pendingFileFlags([], { stage: "nghe_lai", doc: false }), [false]);
assert.deepEqual(CP.voicePermissions({ stage: "nghe_lai", doc: false }), { f1: false });
assert.equal(CP.shareLabel(true, CP.pendingFileFlags([], { stage: "nghe_lai", doc: false })).text, "🛡 Safeguard đọc chữ");

process.stdout.write("chat-core: OK\n");

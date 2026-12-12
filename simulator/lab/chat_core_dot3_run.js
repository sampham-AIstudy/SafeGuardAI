// Kiểm phần thuần đợt 3 của cửa sổ nhắn tin (static/chat-core.js) và của Inspector (static/inspect-core.js) bằng Node,
// kết quả mong đợi viết tay. Dùng trong test_dot3.py: node simulator/lab/chat_core_dot3_run.js → in "dot3-core: OK"
// hoặc lỗi đầu tiên (mã thoát 1).
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const load = (names) => {
  const context = vm.createContext({ URL });
  for (const name of names) vm.runInContext(fs.readFileSync(path.join(__dirname, "static", name), "utf8"), context, { filename: name });
  return context;
};
const C = vm.runInContext("ChatCore", load(["chat-core.js"]));
const insp = load(["common.js", "inspect-core.js"]);
const I = vm.runInContext("({ visibleRows, inConversation, screenHistory, forwardEvidence, LAYER })", insp);
const plain = (value) => JSON.parse(JSON.stringify(value));
const names = { A: "Mây", B: "Sỏi", C: "Bút" };
const who = (id) => names[id] || id;

// ---- danh sách hội thoại ----
const conv = (id, last, extra = {}) => ({ id, ban: { id: "B", ten: "Sỏi" }, tin_cuoi: last, chua_xem: 0, can_bao_nhan: [], canh_bao: false, ...extra });
assert.equal(C.conversationPreview(conv("hoi-thoai-1", null), "A"), "Chưa có tin nào");
assert.equal(C.conversationPreview(conv("hoi-thoai-1", { nguoi_gui: "A", thu_hoi: false, chu: "Chào", tep: [] }), "A"), "Bạn: Chào");
assert.equal(C.conversationPreview(conv("hoi-thoai-1", { nguoi_gui: "B", thu_hoi: true, chu: null, tep: [] }), "A"), "Tin đã được thu hồi");
assert.equal(C.conversationPreview(conv("hoi-thoai-2", { nguoi_gui: "A", thu_hoi: false, chuyen_tiep: true, chu: null, tep: [{ dang: "pdf", ten: "hoa-don.pdf" }] }), "A"),
  "Bạn: ↪ 📄 hoa-don.pdf");

// "đã nhận" chỉ cho hội thoại đang không mở, bỏ mục tab này đã gửi hoặc đang gửi
const convs = [conv("hoi-thoai-1", null, { can_bao_nhan: [{ tin: "m1", ban: 1 }] }),
  conv("hoi-thoai-2", null, { can_bao_nhan: [{ tin: "m2", ban: 2 }, { tin: "m3", ban: 1 }] })];
assert.deepEqual(plain(C.otherReceipts(convs, "hoi-thoai-1", new Set(["m3@1:nhan"]))), [{ tin: "m2", ban: 2, muc: "nhan" }]);
assert.deepEqual(plain(C.otherReceipts(undefined, "hoi-thoai-1", new Set())), []);

// ---- nhãn bản sao: người ở đích không có `nguon`, nên không có đường về ----
assert.deepEqual(plain(C.forwardLabel({ tac_gia: "B", tac_gia_ten: "Sỏi", ban: 1 }, "C")),
  { tieu_de: "↪ Chuyển tiếp · tin của Sỏi", ban: "bản 1", nguon: null, dieu_huong: false });
assert.deepEqual(plain(C.forwardLabel({ tac_gia: "B", tac_gia_ten: "Sỏi", ban: 1, nguon: { trang_thai: "con", ban_hien_hanh: 1, dieu_huong: true } }, "A")),
  { tieu_de: "↪ Chuyển tiếp · tin của Sỏi", ban: "bản 1", nguon: "Xem tin gốc", dieu_huong: true });
assert.equal(C.forwardLabel({ tac_gia: "B", tac_gia_ten: "Sỏi", ban: 1, nguon: { trang_thai: "da_sua", ban_hien_hanh: 2, dieu_huong: true } }, "A").nguon,
  "tin gốc đã sửa (nay là bản 2)");
const gone = C.forwardLabel({ tac_gia: "A", tac_gia_ten: "Mây", ban: 3, nguon: { trang_thai: "thu_hoi", ban_hien_hanh: null, dieu_huong: false } }, "A");
assert.equal(gone.tieu_de, "↪ Chuyển tiếp · tin của bạn");
assert.equal(gone.nguon, "tin gốc đã thu hồi");
assert.equal(gone.dieu_huong, false);
assert.equal(C.forwardLabel(undefined, "A"), null);

// ---- hộp chuyển tiếp: mặc định theo quyền hiện tại của nguồn; thân yêu cầu giữ thứ tự và bản đang thấy ----
const message = { tin: "m4", ban: 2, phan: [{ ma: "c1", loai: "chu" }, { ma: "f1", loai: "tep" }, { ma: "f2", loai: "tep" }], quyen_phan: { c1: true, f1: false, f2: true } };
const choices = C.forwardDefaults(message);
assert.deepEqual(plain(choices), [{ ma: "c1", chon: true, doc: true }, { ma: "f1", chon: true, doc: false }, { ma: "f2", chon: true, doc: true }]);
assert.equal(C.forwardBody(message, choices, null), null);
choices[0].chon = false;
choices[2].doc = false;
assert.deepEqual(plain(C.forwardBody(message, choices, "hoi-thoai-2")),
  { tin: "m4", den: "hoi-thoai-2", phan: ["f1", "f2"], quyen: { f1: false, f2: false }, ban: 2 });
assert.equal(C.forwardBody(message, choices.map((c) => ({ ...c, chon: false })), "hoi-thoai-2"), null);
assert.deepEqual(plain(C.forwardDefaults({ tin: "m1", ban: 1, phan: [{ ma: "c1", loai: "chu" }] })), [{ ma: "c1", chon: true, doc: true }]);

// ---- Inspector: lọc lượt theo hội thoại, thẻ theo hội thoại, bằng chứng chuyển tiếp ----
const rows = [
  { i: 0, dau_vao: { loai: "tin", hoi_thoai: "hoi-thoai-1", tin: "m1" }, dong: { gio_giao: 1 } },
  { i: 1, dau_vao: { loai: "tin", hoi_thoai: "hoi-thoai-2", tin: "m2" }, dong: { gio_giao: 2, gui: [{ lenh: { hoi_thoai: "hoi-thoai-2", nguoi_nhan: "C" } }] } },
  { i: 2, dau_vao: null, dong: { gio_giao: 3, gui: [{ lenh: { hoi_thoai: "hoi-thoai-1", nguoi_nhan: "A" } }] } },
];
assert.deepEqual(plain(I.visibleRows(rows, { hoi_thoai: "hoi-thoai-1" }).map((r) => r.i)), [0, 2]);
assert.deepEqual(plain(I.visibleRows(rows, { hoi_thoai: "hoi-thoai-2" }).map((r) => r.i)), [1]);
assert.deepEqual(plain(I.visibleRows(rows, {}).map((r) => r.i)), [0, 1, 2]);

// A có thẻ ở hội thoại 1 (lệnh #0), không có thẻ ở hội thoại 2: bảng theo hội thoại không lẫn thẻ của hội thoại kia
const commands = [{ so: 0, chap_nhan: true, da_ap_dung: true, hien_tu: 2, lenh: { hoi_thoai: "hoi-thoai-1", nguoi_nhan: "A", hanh_dong: "tao", noi_dung: "x" }, moc: {} }];
const people = [{ id: "A" }, { id: "C" }];
const h2 = I.screenHistory({ gio_giao: 3 }, commands, people, 5, "hoi-thoai-2");
assert.ok(h2.hang.every((line) => line.o.every((o) => o.the === null)));
const h1 = I.screenHistory({ gio_giao: 3 }, commands, people, 5, "hoi-thoai-1");
assert.equal(h1.hang[0].o[0].so, 0);
assert.equal(I.screenHistory({ gio_giao: 3 }, commands, people, 5).hang[0].o[0].so, 0);   // phiên một hội thoại: như trước

const fwd = { loai: "chuyen_tiep" };
const exist = { ma: "co", nguon: { hoi_thoai: "hoi-thoai-1", tin: "m1", ban: 1, tac_gia: "B" }, trang_thai_nguon: "da_sua", phan_sao: ["c1", "f1"], ban_nguon_hien_hanh: 2 };
assert.equal(I.forwardEvidence("ton_tai", exist, fwd, who), "sao c1, f1 từ m1@1 của Sỏi (hoi-thoai-1); tin nguồn đã sửa, nay là bản 2");
const allowed = { ma: "quyen_rieng_o_dich", ban_sao: { c1: true, f1: false }, nguon_luc_nay: { c1: false, f1: true }, ghi_chu: "Độc lập." };
assert.equal(I.forwardEvidence("duoc_phep", allowed, fwd, who), "bản sao: c1 được, f1 chặn · nguồn lúc này: c1 chặn, f1 được. Độc lập.");
assert.equal(I.forwardEvidence("duoc_phep", { ...allowed, nguon_luc_nay: null }, fwd, who), "bản sao: c1 được, f1 chặn · nguồn không còn phần nào được giao. Độc lập.");
const copies = { ma: "co", ban_sao: [{ tin: "m3", hoi_thoai: "hoi-thoai-2", nguoi_chuyen: "A", ban_nguon: 1, nhip: 4, thu_hoi: true }] };
assert.equal(I.forwardEvidence("ton_tai", copies, { loai: "duoc_chuyen_tiep" }, who), "m3 ở hoi-thoai-2, sao từ bản 1, Mây chuyển ở nhịp 4 (bản sao đã thu hồi riêng)");
assert.deepEqual(plain(I.LAYER.quyen_rieng_o_dich), ["quyền riêng ở đích", "ok"]);
assert.deepEqual(plain(I.LAYER.khong_cap_quyen_nguoc), ["không cấp quyền ngược", "ok"]);

console.log("dot3-core: OK");

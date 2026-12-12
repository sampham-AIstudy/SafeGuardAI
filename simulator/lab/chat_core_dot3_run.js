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

// Sửa D18 tại e056c09 (ca 4): danh sách chỉ có mã và bản, nên nó không sinh biên nhận; nó chỉ cho biết hội thoại nào
// cần tải. Biên nhận "đã nhận" chỉ sinh từ tin có trong phản hồi đã tải, đúng bản trong phản hồi đó, không có "đã xem".
const convs = [conv("hoi-thoai-1", null, { can_bao_nhan: [{ tin: "m1", ban: 1 }] }),
  conv("hoi-thoai-2", null, { can_bao_nhan: [{ tin: "m6", ban: 1 }, { tin: "m7", ban: 1 }] })];
assert.deepEqual(plain(C.conversationsToLoad(convs, "hoi-thoai-1", new Set())), ["hoi-thoai-2"]);
assert.deepEqual(plain(C.conversationsToLoad(convs, "hoi-thoai-1", new Set(["m6@1:nhan", "m7@1:nhan"]))), []);
assert.deepEqual(plain(C.conversationsToLoad(convs, "hoi-thoai-1", new Set(["m6@1:nhan"]))), ["hoi-thoai-2"]);
assert.deepEqual(plain(C.conversationsToLoad(undefined, "hoi-thoai-1", new Set())), []);
assert.equal(typeof C.otherReceipts, "undefined");
// phản hồi đã tải mới có nội dung: m6 (không còn là tin cuối) và m7 đều có trong `tin`; m6 vừa sửa thành bản 2 thì
// báo đúng bản 2 đã tải, không báo bản 1 trong danh sách cũ; bong bóng chưa hiện thì không có "đã xem"
const loadedTin = [{ tin: "m6", ban: 2, cua_toi: false, thu_hoi: false, da_bao: [] },
  { tin: "m7", ban: 1, cua_toi: false, thu_hoi: false, da_bao: [] }, { tin: "m8", ban: 1, cua_toi: true, thu_hoi: false }];
assert.deepEqual(plain(C.receiptsToSend(loadedTin, new Set(["m6@2"]), false, new Set())),
  [{ tin: "m6", ban: 2, muc: "nhan" }, { tin: "m7", ban: 1, muc: "nhan" }]);

// ---- Sửa D18 ca 2: quyền Safeguard của tin sắp gửi đi theo bản nháp từng hội thoại ----
const drafts = new Map();
assert.deepEqual(plain(C.draftOf(drafts, "hoi-thoai-2")), { text: "", replyTo: null, tray: [], share: { chu: true, tep: true } });
const share = { chu: false, tep: false };                       // Mây chặn chữ ở bản nháp gửi Bút
drafts.set("hoi-thoai-2", { text: "Bản nháp riêng Mây và Bút", replyTo: null, tray: [], share: { ...share } });
Object.assign(share, C.draftOf(drafts, "hoi-thoai-1").share);  // sang Sỏi: bản nháp mới, mặc định
share.chu = true;                                               // cho đọc chữ ở hội thoại với Sỏi
drafts.set("hoi-thoai-1", { text: "", replyTo: null, tray: [], share: { ...share } });
const back = C.draftOf(drafts, "hoi-thoai-2");
assert.deepEqual(plain(back.share), { chu: false, tep: false });
back.share.chu = true;                                          // bản trả về là bản sao, không đổi bản đã lưu
assert.equal(drafts.get("hoi-thoai-2").share.chu, false);
assert.deepEqual(plain(C.sendPermissions([], true, C.draftOf(drafts, "hoi-thoai-2").share.chu)), { c1: false });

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
assert.deepEqual(plain(choices), [{ ma: "c1", chon: true, doc: true, chu_dong: false }, { ma: "f1", chon: true, doc: false, chu_dong: false },
  { ma: "f2", chon: true, doc: true, chu_dong: false }]);
assert.equal(C.forwardBody(message, choices, null), null);
// giữ nguyên mặc định: không gửi `quyen`, máy chủ lấy quyền nguồn lúc ghi bản sao (sửa D18 ca 1)
assert.deepEqual(plain(C.forwardBody(message, choices, "hoi-thoai-2")), { tin: "m4", den: "hoi-thoai-2", phan: ["c1", "f1", "f2"], ban: 2 });
// nguồn thu quyền f2 khi hộp đang mở: ô chưa chỉnh đổi theo; ô đã chỉnh giữ lựa chọn chủ động
choices[0].chon = false;
choices[1].doc = true; choices[1].chu_dong = true;
assert.equal(C.forwardLive(choices, { c1: true, f1: false, f2: false }), true);
assert.deepEqual(plain(choices.map((c) => [c.ma, c.doc, c.chu_dong])), [["c1", true, false], ["f1", true, true], ["f2", false, false]]);
assert.equal(C.forwardLive(choices, { c1: true, f1: false, f2: false }), false);
assert.deepEqual(plain(C.forwardBody(message, choices, "hoi-thoai-2")),
  { tin: "m4", den: "hoi-thoai-2", phan: ["f1", "f2"], quyen: { f1: true }, ban: 2 });
// chủ động chọn đúng bằng giá trị mặc định vẫn là lựa chọn chủ động
choices[2].doc = false; choices[2].chu_dong = true;
assert.deepEqual(plain(C.forwardBody(message, choices, "hoi-thoai-2").quyen), { f1: true, f2: false });
assert.equal(C.forwardBody(message, choices.map((c) => ({ ...c, chon: false })), "hoi-thoai-2"), null);
assert.deepEqual(plain(C.forwardDefaults({ tin: "m1", ban: 1, phan: [{ ma: "c1", loai: "chu" }] })), [{ ma: "c1", chon: true, doc: true, chu_dong: false }]);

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
const allowed = { ma: "quyen_rieng_o_dich", hien_hanh: { c1: "duoc", f1: "bi_che" }, lich_su: { c1: [], f1: [{ nhip: 4, doc_duoc: false, id: "p13" }] },
  nguon_luc_nay: { c1: false, f1: true }, ghi_chu: "Độc lập." };
assert.equal(I.forwardEvidence("duoc_phep", allowed, fwd, who),
  "bản sao lúc này: c1 được, f1 chặn · nguồn lúc này: c1 chặn, f1 được · lịch sử quyền bản sao: f1 thu ở nhịp 4 (p13). Độc lập.");
assert.equal(I.forwardEvidence("duoc_phep", { ...allowed, lich_su: {}, nguon_luc_nay: null }, fwd, who), "bản sao lúc này: c1 được, f1 chặn · nguồn không còn phần nào được giao. Độc lập.");
// Sửa D18 ca 3: bản sao đã thu hồi không còn "f1 được"; cờ cũ chỉ hiện như lịch sử
const gonePerm = { ma: "tin_da_thu_hoi", hien_hanh: { c1: "tin_da_thu_hoi", f1: "tin_da_thu_hoi" }, lich_su: { c1: [{ nhip: 3, doc_duoc: false, id: "p5" }], f1: [] },
  thu_hoi_nhip: 9, co_quyen_luu_truoc_thu_hoi: { c1: false, f1: true }, nguon_luc_nay: null, ghi_chu: "Độc lập." };
const goneText = I.forwardEvidence("duoc_phep", gonePerm, fwd, who);
assert.equal(goneText, "bản sao đã thu hồi ở nhịp 9: không phần nào được giao · nguồn không còn phần nào được giao · lịch sử quyền bản sao: c1 thu ở nhịp 3 (p5) · lịch sử: cờ quyền lưu trước thu hồi c1 chặn, f1 được. Độc lập.");
assert.ok(!/bản sao: [^·]*f1 được/.test(goneText));
// Sửa D18 79c3da5: nguồn lúc này theo quyền hiệu lực của phần trong bản nguồn hiện hành
const live = { ma: "quyen_rieng_o_dich", hien_hanh: { c1: "duoc", f1: "duoc" }, lich_su: {}, ghi_chu: "Độc lập.", nguon_ban_hien_hanh: 2,
  nguon_luc_nay: { c1: "khong_con_trong_ban", f1: "duoc" }, nguon_noi_dung: { c1: "khong_con_trong_ban", f1: "giong_ban_sao" } };
const dropped = I.forwardEvidence("duoc_phep", live, fwd, who);
assert.equal(dropped, "bản sao lúc này: c1 được, f1 được · nguồn lúc này (bản 2): c1 không còn trong bản, f1 được. Độc lập.");
assert.ok(!/nguồn lúc này[^·]*c1 được/.test(dropped));
assert.equal(I.forwardEvidence("duoc_phep", { ...live, nguon_ban_hien_hanh: 3, nguon_luc_nay: { c1: "bi_che", f1: "duoc" },
  nguon_noi_dung: { c1: "khac_ban_sao", f1: "giong_ban_sao" } }, fwd, who),
  "bản sao lúc này: c1 được, f1 được · nguồn lúc này (bản 3): c1 chặn (nội dung khác bản sao), f1 được. Độc lập.");
const recv = { ma: "khong_giao", ghi_chu: "Không thành sự kiện V1.", theo_luot: [{ luot: 4, nhip: 3, phan: "c1", su_kien: "e5", nhan: "ban_che", xu_ly: "xu_ly_ban_che" }],
  doc_tep_vai_safeguard: [{ so: 2, phan: "f1", nguon: "inspector", ket_qua: "cho_phep" }, { so: 7, phan: "f1", nguon: "inspector", ket_qua: "bi_chan" }, { so: 9, phan: "f1", nguon: "inspector", ket_qua: "tin_da_thu_hoi" }] };
assert.equal(I.forwardEvidence("thuc_nhan", recv, fwd, who),
  "Không thành sự kiện V1. Theo lượt từ bản sao: #4 c1 bản che (e5, nhịp 3). Vai Safeguard đọc tệp bản sao: f1 đọc #2 qua inspector: cho phép; f1 đọc #7 qua inspector: bị chặn; f1 đọc #9 qua inspector: tin đã thu hồi.");
assert.equal(I.forwardEvidence("xu_ly", { ma: "chua_ho_tro", theo_luot: [{ luot: 4, phan: "c1", xu_ly: "xu_ly_ban_che" }] }, fwd, who),
  "hệ không có đầu vào riêng cho quan hệ này. Theo lượt từ bản sao: #4 c1 xử lý bản che.");
const copies = { ma: "co", ban_sao: [{ tin: "m3", hoi_thoai: "hoi-thoai-2", nguoi_chuyen: "A", ban_nguon: 1, nhip: 4, thu_hoi: true }] };
assert.equal(I.forwardEvidence("ton_tai", copies, { loai: "duoc_chuyen_tiep" }, who), "m3 ở hoi-thoai-2, sao từ bản 1, Mây chuyển ở nhịp 4 (bản sao đã thu hồi riêng)");
assert.deepEqual(plain(I.LAYER.quyen_rieng_o_dich), ["quyền riêng ở đích", "ok"]);
assert.deepEqual(plain(I.LAYER.khong_cap_quyen_nguoc), ["không cấp quyền ngược", "ok"]);

console.log("dot3-core: OK");

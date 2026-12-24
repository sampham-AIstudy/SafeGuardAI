// Run phase 3 chat pure functions under Node.
// Use handwritten expectations from test_dot3.py via node simulator/lab/chat_core_dot3_run.js.
// Print dot3-core: OK or exit 1 on the first failure.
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
const plain = (value) => JSON.parse(JSON.stringify(value));

assert.equal(C.unreadCount({ cac_hoi_thoai: [{ chua_xem: 1 }, { chua_xem: 2 }] }), 3);
assert.equal(C.unreadCount({ tin: [
  { da_bao: [] }, { da_bao: ["nhan"] }, { da_bao: ["nhan", "doc"] },
  { cua_toi: true, da_bao: [] }, { thu_hoi: true, da_bao: [] }, {},
] }), 2);

// Conversation list
const conv = (id, last, extra = {}) => ({ id, ban: { id: "B", ten: "Sỏi" }, tin_cuoi: last, chua_xem: 0, can_bao_nhan: [], canh_bao: false, ...extra });
assert.equal(C.conversationPreview(conv("hoi-thoai-1", null), "A"), "Chưa có tin nào");
assert.equal(C.conversationPreview(conv("hoi-thoai-1", { nguoi_gui: "A", thu_hoi: false, chu: "Chào", tep: [] }), "A"), "Bạn: Chào");
assert.equal(C.conversationPreview(conv("hoi-thoai-1", { nguoi_gui: "B", thu_hoi: true, chu: null, tep: [] }), "A"), "Tin đã được thu hồi");
assert.equal(C.conversationPreview(conv("hoi-thoai-2", { nguoi_gui: "A", thu_hoi: false, chuyen_tiep: true, chu: null, tep: [{ dang: "pdf", ten: "hoa-don.pdf" }] }), "A"),
  "Bạn: ↪ 📄 hoa-don.pdf");

// D18 e056c09 case 4. IDs and versions in the list are fetch hints only.
// Acknowledge only loaded messages and never infer reads from the list.
const convs = [conv("hoi-thoai-1", null, { can_bao_nhan: [{ tin: "m1", ban: 1 }] }),
  conv("hoi-thoai-2", null, { can_bao_nhan: [{ tin: "m6", ban: 1 }, { tin: "m7", ban: 1 }] })];
assert.deepEqual(plain(C.conversationsToLoad(convs, "hoi-thoai-1", new Set())), ["hoi-thoai-2"]);
assert.deepEqual(plain(C.conversationsToLoad(convs, "hoi-thoai-1", new Set(["m6@1:nhan", "m7@1:nhan"]))), []);
assert.deepEqual(plain(C.conversationsToLoad(convs, "hoi-thoai-1", new Set(["m6@1:nhan"]))), ["hoi-thoai-2"]);
assert.deepEqual(plain(C.conversationsToLoad(undefined, "hoi-thoai-1", new Set())), []);
assert.equal(typeof C.otherReceipts, "undefined");
// The response contains m6 and m7, including the edited m6.
// Acknowledge loaded version 2, not stale version 1. Wait for bubble visibility before marking read.
const loadedTin = [{ tin: "m6", ban: 2, cua_toi: false, thu_hoi: false, da_bao: [] },
  { tin: "m7", ban: 1, cua_toi: false, thu_hoi: false, da_bao: [] }, { tin: "m8", ban: 1, cua_toi: true, thu_hoi: false }];
assert.deepEqual(plain(C.receiptsToSend(loadedTin, new Set(["m6@2"]), false, new Set())),
  [{ tin: "m6", ban: 2, muc: "nhan" }, { tin: "m7", ban: 1, muc: "nhan" }]);

// Each conversation keeps its own draft. Reading access is no longer part of a draft (#9409).
const drafts = new Map();
assert.deepEqual(plain(C.draftOf(drafts, "hoi-thoai-2")), { text: "", replyTo: null, tray: [] });
drafts.set("hoi-thoai-2", { text: "Bản nháp riêng Mây và Bút", replyTo: { tin: "m1", ban: 1 }, tray: [{ n: "a.png" }] });
assert.deepEqual(plain(C.draftOf(drafts, "hoi-thoai-1")), { text: "", replyTo: null, tray: [] });
assert.deepEqual(plain(C.draftOf(drafts, "hoi-thoai-2")), { text: "Bản nháp riêng Mây và Bút", replyTo: { tin: "m1", ban: 1 }, tray: [{ n: "a.png" }] });
for (const removed of ["sendPermissions", "forwardLive", "pendingFileFlags", "voicePermissions", "shareLabel"]) assert.equal(C[removed], undefined);

// Destination-only readers lack nguon and cannot navigate to the source.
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

// Forwarding picks parts only. An old session's quyen_phan is ignored, and no access field is ever sent (#9409).
const message = { tin: "m4", ban: 2, phan: [{ ma: "c1", loai: "chu" }, { ma: "f1", loai: "tep" }, { ma: "f2", loai: "tep" }], quyen_phan: { c1: true, f1: false, f2: true } };
const choices = C.forwardDefaults(message);
assert.deepEqual(plain(choices), [{ ma: "c1", chon: true }, { ma: "f1", chon: true }, { ma: "f2", chon: true }]);
assert.equal(C.forwardBody(message, choices, null), null);
assert.deepEqual(plain(C.forwardBody(message, choices, "hoi-thoai-2")), { tin: "m4", den: "hoi-thoai-2", phan: ["c1", "f1", "f2"], ban: 2 });
choices[0].chon = false;
assert.deepEqual(plain(C.forwardBody(message, choices, "hoi-thoai-2")), { tin: "m4", den: "hoi-thoai-2", phan: ["f1", "f2"], ban: 2 });
assert.equal(C.forwardBody(message, choices.map((c) => ({ ...c, chon: false })), "hoi-thoai-2"), null);

console.log("dot3-core: OK");

// Cầu nối cho test_d18_dot3.py: chạy đúng các hàm thuần mà cửa sổ nhắn tin (static/chat.js) gọi, trên phản hồi HTTP
// thật của máy chủ, để kiểm thử đi qua luồng sử dụng bình thường mà không cần trình duyệt.
//   node simulator/lab/d18_dot3_run.js < {"buoc": [...]}   → in JSON kết quả từng bước
// Mỗi bước: {op, ...}. Trạng thái giữa các bước (bản nháp, quyền tin sắp gửi, hộp chuyển tiếp) giữ trong tiến trình.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const context = vm.createContext({ URL });
vm.runInContext(fs.readFileSync(path.join(__dirname, "static", "chat-core.js"), "utf8"), context, { filename: "chat-core.js" });
const C = vm.runInContext("ChatCore", context);
const plain = (value) => JSON.parse(JSON.stringify(value === undefined ? null : value));

const input = JSON.parse(fs.readFileSync(0, "utf8"));
const drafts = new Map();
const share = { chu: true, tep: true };
let current = input.hoi_thoai_dau || null;
let dialog = null;
const out = [];
for (const step of input.buoc) {
  if (step.op === "mo_hop") {                // Mây bấm "⋯ → Chuyển tiếp" trên tin `tin` của trạng thái vừa tải
    const m = step.trang_thai.tin.find((x) => x.tin === step.tin);
    dialog = { source: { tin: m.tin, ban: m.ban, phan: m.phan, quyen_phan: m.quyen_phan }, choices: C.forwardDefaults(m) };
    out.push(plain(dialog.choices));
  } else if (step.op === "chon_phan") {       // chỉ giữ các phần trong `phan`
    for (const c of dialog.choices) c.chon = step.phan.includes(c.ma);
    out.push(plain(dialog.choices));
  } else if (step.op === "bam_quyen") {       // bấm ô quyền của một phần (thành lựa chọn chủ động)
    const c = dialog.choices.find((x) => x.ma === step.ma);
    c.doc = !c.doc;
    c.chu_dong = true;
    out.push(plain(dialog.choices));
  } else if (step.op === "lam_moi_hop") {     // lượt hỏi trạng thái khi hộp đang mở (forwardRedraw)
    const now = step.trang_thai.tin.find((x) => x.tin === dialog.source.tin);
    out.push({ doi: now ? C.forwardLive(dialog.choices, now.quyen_phan) : false, o: plain(dialog.choices) });
  } else if (step.op === "gui_hop") {         // bấm "Chuyển tiếp": thân yêu cầu cửa sổ gửi
    out.push(plain(C.forwardBody(dialog.source, dialog.choices, step.den)));
  } else if (step.op === "dat_quyen_chu") {   // ô "chữ" trong menu "🛡 Safeguard đọc"
    share.chu = step.gia_tri;
    out.push(plain(share));
  } else if (step.op === "doi_hoi_thoai") {   // switchConversation (chữ nháp do kiểm thử đưa vào)
    const next = C.switchDraft(drafts, current, step.den, { text: step.chu_dang_soan || "", replyTo: null, tray: [], share });
    Object.assign(share, next.share);
    current = step.den;
    out.push({ chu: next.text, share: plain(share) });
  } else if (step.op === "gui_tin") {         // thân yêu cầu gửi tin chữ (không tệp) của cửa sổ
    out.push({ quyen: plain(C.sendPermissions([], true, share.chu)), hoi_thoai: current });
  } else if (step.op === "bien_nhan") {       // biên nhận flushReceipts sẽ gửi
    const loaded = new Map(Object.entries(step.da_tai || {}));
    out.push({ can_tai: plain(C.conversationsToLoad(step.trang_thai.cac_hoi_thoai, step.trang_thai.hoi_thoai, new Set(step.dang_gui || []))),
      muc: plain(C.windowReceipts(step.trang_thai, new Set(step.dang_thay || []), !!step.tab_hien, new Set(step.dang_gui || []), loaded)) });
  } else {
    throw new Error("bước lạ: " + step.op);
  }
}
process.stdout.write(JSON.stringify(out));

// Bridge test_d18_dot3.py to the chat's pure functions.
// Use server responses to exercise the normal interaction sequence.
// Pass a JSON object with buoc on stdin to node simulator/lab/d18_dot3_run.js.
// Each step has op and arguments. Retain drafts and permissions between steps.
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
  if (step.op === "mo_hop") {                // Mây opens forwarding for tin in the latest state.
    const m = step.trang_thai.tin.find((x) => x.tin === step.tin);
    dialog = { source: { tin: m.tin, ban: m.ban, phan: m.phan, quyen_phan: m.quyen_phan }, choices: C.forwardDefaults(m) };
    out.push(plain(dialog.choices));
  } else if (step.op === "chon_phan") {       // Keep selected phan only.
    for (const c of dialog.choices) c.chon = step.phan.includes(c.ma);
    out.push(plain(dialog.choices));
  } else if (step.op === "bam_quyen") {       // Record an explicit permission choice.
    const c = dialog.choices.find((x) => x.ma === step.ma);
    c.doc = !c.doc;
    c.chu_dong = true;
    out.push(plain(dialog.choices));
  } else if (step.op === "lam_moi_hop") {     // Poll while the dialog is open (forwardRedraw).
    const now = step.trang_thai.tin.find((x) => x.tin === dialog.source.tin);
    out.push({ doi: now ? C.forwardLive(dialog.choices, now.quyen_phan) : false, o: plain(dialog.choices) });
  } else if (step.op === "gui_hop") {         // Build the forwarding payload.
    out.push(plain(C.forwardBody(dialog.source, dialog.choices, step.den)));
  } else if (step.op === "dat_quyen_chu") {   // Toggle text access in the Safeguard menu.
    share.chu = step.gia_tri;
    out.push(plain(share));
  } else if (step.op === "doi_hoi_thoai") {   // Call switchConversation with the supplied draft.
    const next = C.switchDraft(drafts, current, step.den, { text: step.chu_dang_soan || "", replyTo: null, tray: [], share });
    Object.assign(share, next.share);
    current = step.den;
    out.push({ chu: next.text, share: plain(share) });
  } else if (step.op === "gui_tin") {         // Build the outgoing text-only request.
    out.push({ quyen: plain(C.sendPermissions([], true, share.chu)), hoi_thoai: current });
  } else if (step.op === "bien_nhan") {       // Collect receipts scheduled by flushReceipts.
    const loaded = new Map(Object.entries(step.da_tai || {}));
    out.push({ can_tai: plain(C.conversationsToLoad(step.trang_thai.cac_hoi_thoai, step.trang_thai.hoi_thoai, new Set(step.dang_gui || []))),
      muc: plain(C.windowReceipts(step.trang_thai, new Set(step.dang_thay || []), !!step.tab_hien, new Set(step.dang_gui || []), loaded)) });
  } else {
    throw new Error("Unknown step: " + step.op);
  }
}
process.stdout.write(JSON.stringify(out));

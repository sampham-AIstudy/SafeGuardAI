// Chạy phần bốn lớp, chú giải căn cứ và thông báo khôi phục của Inspector (static/inspect-core.js) trên dữ liệu
// /api/inspect/<phiên>/trang_thai thật. Dùng trong test_media.py và bằng chứng sửa D18 đợt 1:
//   node simulator/lab/inspect_layers_run.js <trang_thai.json> → JSON ra stdout.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const context = vm.createContext({});
for (const name of ["common.js", "inspect-core.js"]) {
  vm.runInContext(fs.readFileSync(path.join(__dirname, "static", name), "utf8"), context, { filename: name });
}
const core = vm.runInContext("({ LAYER, layerEvidence, refNote, restoreNotes })", context);

const state = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const names = Object.fromEntries(state.phien.nguoi.map((p) => [p.id, p.ten]));
const who = (id) => (id in names ? names[id] : id ?? "—");
const KEYS = ["ton_tai", "duoc_phep", "thuc_nhan", "xu_ly"];
const refs = new Set();
for (const r of state.dong) {
  for (const c of r.dong.ung_vien || []) refs.add(c.tin);
  for (const s of r.dong.gui || []) for (const ref of s.lenh.can_cu || []) refs.add(ref);
}

process.stdout.write(JSON.stringify({
  bon_lop: Object.fromEntries(Object.entries(state.bon_lop || {}).map(([tin, info]) => [tin, info.phan.map((x) => ({
    ma: x.ma,
    nhan: Object.fromEntries(KEYS.map((k) => [k, (core.LAYER[x[k].ma] || [x[k].ma])[0]])),
    bang_chung: Object.fromEntries(KEYS.map((k) => [k, core.layerEvidence(k, x[k], who)])),
  }))])),
  can_cu: Object.fromEntries([...refs].sort().map((ref) => [ref, core.refNote(ref, state.ban_v1_nhan, who)])),
  khoi_phuc: core.restoreNotes(state.phien.khoi_phuc, state.byte),
}));

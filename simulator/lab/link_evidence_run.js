// Chạy chú giải bốn lớp của liên kết trong Inspector (static/inspect-core.js `linkEvidence`) trên dữ liệu
// /api/inspect/<phiên>/trang_thai thật. Dùng trong test_d18_dot2.py và bằng chứng sửa D18 tại 6ecb482:
//   node simulator/lab/link_evidence_run.js <trang_thai.json> → JSON {tin: {nhan, bang_chung}} ra stdout.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const context = vm.createContext({});
for (const name of ["common.js", "inspect-core.js"]) {
  vm.runInContext(fs.readFileSync(path.join(__dirname, "static", name), "utf8"), context, { filename: name });
}
const core = vm.runInContext("({ LAYER, linkEvidence })", context);
const state = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const KEYS = ["ton_tai", "duoc_phep", "thuc_nhan", "xu_ly"];
const out = {};
for (const [tin, info] of Object.entries(state.bon_lop || {})) {
  const link = (info.khac || []).find((x) => x.loai === "lien_ket");
  if (!link) continue;
  out[tin] = {
    nhan: Object.fromEntries(KEYS.map((k) => [k, (core.LAYER[link[k].ma] || [link[k].ma])[0]])),
    bang_chung: Object.fromEntries(KEYS.map((k) => [k, core.linkEvidence(k, link[k])])),
  };
}
process.stdout.write(JSON.stringify(out));

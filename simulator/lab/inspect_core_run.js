// Chạy phần thuần của Inspector (static/inspect-core.js) trên dữ liệu /api/inspect/<phiên>/trang_thai thật.
// Dùng trong test_lab.py: node simulator/lab/inspect_core_run.js <trang_thai.json> [<ca_chi_tiet.json>] → JSON ra stdout.
// <ca_chi_tiet.json>: danh sách { loc: {only, tin}, chon, tu_chon } để tính lượt được trình bày ở cột chi tiết.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const context = vm.createContext({});
for (const name of ["common.js", "inspect-core.js"]) {
  vm.runInContext(fs.readFileSync(path.join(__dirname, "static", name), "utf8"), context, { filename: name });
}
const core = vm.runInContext("({ visibleRows, followTarget, deliveredView, commandIntent, commandOutcome })", context);
// detailTarget có từ bản sửa tái kiểm D18; thiếu thì ghi null để kiểm thử báo lỗi bằng phép so, không bằng ngoại lệ.
core.detailTarget = vm.runInContext("typeof detailTarget === 'function' ? detailTarget : null", context);
// screenHistory có từ bản sửa tái kiểm D18 tại dc7d10c; thiếu thì ghi null như trên.
core.screenHistory = vm.runInContext("typeof screenHistory === 'function' ? screenHistory : null", context);

const state = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const rows = state.dong;
const names = Object.fromEntries(state.phien.nguoi.map((p) => [p.id, p.ten]));
const who = (id) => (id in names ? names[id] : id ?? "—");
const cases = process.argv[3] ? JSON.parse(fs.readFileSync(process.argv[3], "utf8")) : [];
const filters = { tat_ca: {}, chi_hanh_dong: { only: true }, ...Object.fromEntries(state.tin.map((m) => [`tin_${m.tin}`, { tin: m.tin }])) };

process.stdout.write(JSON.stringify({
  theo_moi_nhat: Object.fromEntries(Object.entries(filters).map(([k, f]) => [k, core.followTarget(rows, f)])),
  dang_hien: Object.fromEntries(Object.entries(filters).map(([k, f]) => [k, core.visibleRows(rows, f).map((r) => r.i)])),
  dau_vao: rows.map((r) => (r.dau_vao ? core.deliveredView(r.dau_vao, r.dong, who) : null)),
  y_dinh: state.lenh.map((c) => core.commandIntent(c.lenh, who(c.lenh.nguoi_nhan))),
  ket_qua: state.lenh.map((c) => core.commandOutcome(c, who(c.lenh.nguoi_nhan))),
  chi_tiet: cases.map((c) => (core.detailTarget ? core.detailTarget(rows, c.loc, c.chon, c.tu_chon) : null)),
  lich_su: rows.map((r) => (core.screenHistory ? core.screenHistory(r.dong, state.lenh, state.phien.nguoi, state.phien.nhip) : null)),
}));

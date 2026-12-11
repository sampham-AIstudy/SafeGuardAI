// Phần thuần của Inspector: chọn lượt, khung đầu vào, ý định và kết quả lệnh. Không đụng DOM và không đọc biến
// toàn cục của trang, để kiểm được bằng Node (simulator/lab/test_inspect_core.js). Cần `nhan` của common.js.
"use strict";

// ---- chọn lượt ----
function interesting(r) {
  return (r.dong.ung_vien || []).length || (r.dong.gui || []).length || (r.dong.quyet_dinh || []).some((d) => d.muon === "hien") || r.dong.loi;
}

function touches(r, tin) {
  if (r.dau_vao && r.dau_vao.tin === tin) return true;
  const refs = [...(r.dong.ung_vien || []).map((c) => c.tin), ...(r.dong.theo_doi || []).map((c) => c.tin),
    ...(r.dong.gui || []).flatMap((s) => s.lenh.can_cu || [])];
  return refs.some((ref) => ref && ref.split("@")[0] === tin);
}

// Các lượt đang hiển thị ở cột giữa, theo thứ tự cũ → mới.
function visibleRows(rows, { only = false, tin = null } = {}) {
  return rows.filter((r) => (!only || interesting(r)) && (!tin || touches(r, tin)));
}

// "Tự chọn lượt mới nhất": lượt mới nhất trong danh sách đang hiển thị (null nếu danh sách rỗng).
function followTarget(rows, filter) {
  const list = visibleRows(rows, filter);
  return list.length ? list[list.length - 1].i : null;
}

// ---- khung "Nền tảng đã giao cho Safeguard": chỉ dựng từ bản giao thật `e` ----
function deliveredView(e, row, who) {
  const view = { kv: [["Sự kiện", `${e.id} · ${nhan(e.loai)}`], ["Nhịp giao", String(e.gio_giao)]], quote: null, notes: [] };
  if (e.tin) view.kv.push(["Tin", e.ban ? `${e.tin}@${e.ban}` : e.tin]);
  if (e.loai === "tin" || e.loai === "sua") {
    if (e.an_noi_dung) {
      view.notes.push({ cls: "redacted", text: `🔒 Bản che: ${nhan(e.an_noi_dung)}. Bản giao chỉ có siêu dữ liệu, không có nội dung và người gửi.` });
      view.notes.push({ cls: "small muted", text: "Nguyên văn chỉ nằm ở cột Hội thoại (sự thật nền tảng), ngoài đầu vào của Safeguard." });
    } else {
      view.kv.push(["Người gửi", who(e.nguoi_gui)]);
      view.quote = e.noi_dung;
      if (e.cap_lai) view.notes.push({ cls: "badge violet", text: "↻ Nền tảng giao lại bản mới nhất sau khi cấp quyền" });
    }
  }
  if (e.loai === "quyen") view.notes.push({ cls: "", text: e.doc_duoc ? "Nền tảng cấp lại quyền đọc tin này cho Safeguard." : "Nền tảng thu quyền đọc: Safeguard phải bỏ nội dung đã giữ." });
  if (e.loai === "thu_hoi_tin") view.notes.push({ cls: "", text: `${who(e.nguoi_gui)} thu hồi tin; nội dung không còn được dùng làm căn cứ.` });
  if (e.loai === "mo_hoi_thoai") view.notes.push({ cls: "", text: `Thành viên: ${e.thanh_vien.map(who).join(", ")} · được bảo vệ: ${e.bao_ve.map(who).join(", ")}` });
  if (row.trung) view.notes.push({ cls: "badge amber", text: nhan(row.trung) });
  if (row.ghi_chu) view.notes.push({ cls: "small muted", text: "Safeguard ghi chú khi nhận: " + nhan(row.ghi_chu.replace(/^an_noi_dung:/, "")) });
  return view;
}

// ---- lệnh: ý định (điều Safeguard yêu cầu) tách khỏi kết quả thực tế ----
function commandIntent(command, name) {
  if (command.hanh_dong === "go") return `Yêu cầu gỡ thẻ khỏi màn hình ${name}`;
  if (command.hanh_dong === "cap_nhat") return `Yêu cầu cập nhật thẻ của ${name} thành:`;
  if (command.hanh_dong === "tao") return `Yêu cầu tạo thẻ cho ${name}:`;
  return `Yêu cầu ${nhan(command.hanh_dong)} cho ${name}`;
}

// `cmd` là một phần tử của `lenh` trong /trang_thai (có `ket_qua` do máy chủ tính). Trả
// { cls, text, seen?: { label, card } }; `card` null nghĩa là người nhận không có thẻ.
function commandOutcome(cmd, name) {
  const k = cmd.ket_qua || {};
  const go = cmd.lenh.hanh_dong === "go";
  const what = go ? `gỡ thẻ khỏi màn hình ${name}` : `áp thẻ${cmd.phien_ban ? ` bản ${cmd.phien_ban}` : ""} lên màn hình ${name}`;
  if (k.ma === "tu_choi") {
    return { cls: "bad", text: `Nền tảng từ chối (${nhan(cmd.ly_do)}). Màn hình của ${name} không đổi vì lệnh này.`,
      seen: { label: `Lúc đó (nhịp ${k.nhip}) ${name} vẫn thấy`, card: k.van_thay || null } };
  }
  if (k.ma === "cho_ap_dung") {
    return { cls: "wait", text: `Nền tảng đã nhận, chờ áp dụng ở nhịp ${cmd.hien_tu}. Trước nhịp đó màn hình của ${name} chưa đổi.`,
      seen: { label: `Bây giờ (nhịp ${k.nhip}) ${name} vẫn thấy`, card: k.van_thay || null } };
  }
  if (k.ma === "da_ap_dung_chua_xac_nhan") {
    return { cls: "wait", text: `Máy chủ đã ${what} ở nhịp ${k.nhip}. Cửa sổ ${name} chưa xác nhận đã vẽ (tab đóng, ẩn hoặc chưa tải lại).` };
  }
  if (k.ma === "da_ap_dung_da_xac_nhan") {
    const hidden = cmd.moc && cmd.moc.tab === "hidden" ? " khi tab đang ẩn" : "";
    return { cls: "ok", text: `Máy chủ đã ${what} ở nhịp ${k.nhip}. Cửa sổ ${name} xác nhận đã vẽ${hidden}.` };
  }
  return { cls: "wait", text: "Chưa có kết quả từ nền tảng." };
}

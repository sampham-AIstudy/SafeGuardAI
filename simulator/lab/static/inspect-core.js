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

// Lượt được trình bày ở cột chi tiết. Chỉ trình bày lượt đang có trong danh sách hiển thị, để chi tiết không
// bao giờ thuộc về lượt ngoài bộ lọc. Khi tự chọn: lượt mới nhất của danh sách, hoặc không có gì khi danh sách
// rỗng. Khi chọn tay: giữ `selected`; lượt bị bộ lọc ẩn thì tạm không trình bày và hiện lại khi bỏ lọc.
// Trả { i, ly_do }: `ly_do` là "rong" (không có lượt khớp), "ngoai_bo_loc" hoặc "chua_chon" khi i là null.
function detailTarget(rows, filter, selected, follow) {
  const list = visibleRows(rows, filter);
  if (!list.length) return { i: null, ly_do: "rong" };
  if (follow) return { i: list[list.length - 1].i, ly_do: null };
  if (selected === null || selected === undefined) return { i: null, ly_do: "chua_chon" };
  return list.some((r) => r.i === selected) ? { i: selected, ly_do: null } : { i: null, ly_do: "ngoai_bo_loc" };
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

// Xác nhận vẽ của trạng thái thẻ máy chủ đang giữ (`ket_qua.xac_nhan`, theo lệnh đã tạo ra trạng thái đó).
// Chỉ nói điều tab đã báo; không suy ra người dùng đã thấy.
function ackText(ack, name, card) {
  const state = card ? `thẻ bản ${card.phien_ban}` : "trạng thái không có thẻ";
  const source = ack && ack.lenh !== undefined ? ` (lệnh #${ack.lenh})` : "";
  const hidden = ack && ack.tab === "hidden" ? ", khi tab đang ẩn" : "";
  if (!ack || ack.ma === "khong_co_lenh") return `Chưa từng có lệnh nào được áp cho ${name}: không có trạng thái thẻ nào để tab xác nhận.`;
  if (ack.ma === "chua_xac_nhan") return `Tab ${name} chưa xác nhận đã vẽ ${state}${source}. Không biết ${name} có đang thấy trạng thái này hay không.`;
  if (ack.ma === "xac_nhan_sau") return `Tại thời điểm này tab ${name} chưa xác nhận ${state}${source}; tab chỉ báo đã vẽ sau đó, lúc ${fmtWall(ack.luc)}${hidden}.`;
  return `Tab ${name} đã xác nhận vẽ ${state}${source} lúc ${fmtWall(ack.luc)}${hidden}.`;
}

// Bảng "Thẻ máy chủ giữ cho từng người theo thời điểm" của một lượt. `next` là nhịp đang mở (`phien.nhip`): máy chủ
// mới xử lý xong các nhịp < next. Chỉ dựng hàng cho nhịp đã xử lý, nên một hàng đã hiện không đổi giá trị khi đồng hồ
// chạy tiếp. Nhịp hiện lệnh còn ở tương lai chỉ vào `cho` (lịch dự kiến, không kèm thẻ).
// Trả { hang: [{ nhip, nhan, o: [{ nguoi, the, so, trinh_duyet }] }], cho: [{ so, nhip, nguoi }] }.
function screenHistory(row, commands, people, next) {
  const now = next - 1;
  const labels = new Map();
  const add = (tick, label) => labels.set(tick, [...(labels.get(tick) || []), label]);
  const cho = [];
  add(row.gio_giao, `Cuối nhịp ${row.gio_giao} (lúc xử lý)`);
  for (const s of row.gui || []) {
    const at = s.nen_tang && s.nen_tang.chap_nhan ? s.nen_tang.hien_tu : null;
    if (at === null || at === undefined || at <= row.gio_giao) continue;
    if (at <= now) add(at, `Nhịp ${at} (khi lệnh #${s.so} hiện)`);
    else cho.push({ so: s.so, nhip: at, nguoi: s.lenh.nguoi_nhan });
  }
  if (now >= row.gio_giao) add(now, `Bây giờ (nhịp ${now})`);
  const held = (person, tick) => {
    let last = null;
    for (const c of commands) {
      if (c.chap_nhan && c.da_ap_dung && c.lenh.nguoi_nhan === person && c.hien_tu <= tick && tick <= now) last = c;
    }
    return last;
  };
  const hang = [...labels.keys()].sort((a, b) => a - b).map((tick) => ({
    nhip: tick, nhan: labels.get(tick).join(" · "),
    o: people.map((p) => {
      const c = held(p.id, tick);
      return { nguoi: p.id, the: c && c.lenh.hanh_dong !== "go" ? c.lenh : null, so: c ? c.so : null,
        trinh_duyet: c && c.moc ? c.moc.trinh_duyet || null : null };
    }),
  }));
  return { hang, cho };
}

// `cmd` là một phần tử của `lenh` trong /trang_thai (có `ket_qua` do máy chủ tính). Trả
// { cls, text, held?: { label, card }, ack?: string }; `card` null nghĩa là máy chủ không giữ thẻ nào.
function commandOutcome(cmd, name) {
  const k = cmd.ket_qua || {};
  const go = cmd.lenh.hanh_dong === "go";
  const what = go ? `gỡ thẻ khỏi màn hình ${name}` : `áp thẻ${cmd.phien_ban ? ` bản ${cmd.phien_ban}` : ""} lên màn hình ${name}`;
  const card = k.the_may_chu || null;
  if (k.ma === "tu_choi") {
    return { cls: "bad", text: `Nền tảng từ chối (${nhan(cmd.ly_do)}). Lệnh này không đổi thẻ máy chủ giữ cho ${name}.`,
      held: { label: `Thẻ máy chủ giữ cho ${name} ở nhịp ${k.nhip}${k.lenh_the !== null && k.lenh_the !== undefined ? ` (từ lệnh #${k.lenh_the})` : ""}`, card },
      ack: ackText(k.xac_nhan, name, card) };
  }
  if (k.ma === "cho_ap_dung") {
    return { cls: "wait", text: `Nền tảng đã nhận, chờ áp dụng ở nhịp ${cmd.hien_tu}. Máy chủ chưa đổi thẻ của ${name} trước nhịp đó.`,
      held: { label: `Thẻ máy chủ đang giữ cho ${name} ở nhịp ${k.nhip}${k.lenh_the !== null && k.lenh_the !== undefined ? ` (từ lệnh #${k.lenh_the})` : ""}`, card },
      ack: ackText(k.xac_nhan, name, card) };
  }
  if (k.ma === "da_ap_dung_chua_xac_nhan") {
    return { cls: "wait", text: `Máy chủ đã ${what} ở nhịp ${k.nhip}. Tab ${name} chưa xác nhận đã vẽ trạng thái do lệnh này tạo ra (tab đóng, ẩn hoặc chưa tải lại).` };
  }
  if (k.ma === "da_ap_dung_da_xac_nhan") {
    const hidden = cmd.moc && cmd.moc.tab === "hidden" ? " khi tab đang ẩn" : "";
    return { cls: "ok", text: `Máy chủ đã ${what} ở nhịp ${k.nhip}. Tab ${name} xác nhận đã vẽ trạng thái do lệnh này tạo ra${hidden}.` };
  }
  return { cls: "wait", text: "Chưa có kết quả từ nền tảng." };
}

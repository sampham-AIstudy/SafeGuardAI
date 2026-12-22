// Pure Inspector selection, input and command presentation functions.
// Avoid page globals for Node tests.
"use strict";

// Turn selection
function interesting(r) {
  return (r.dong.ung_vien || []).length || (r.dong.gui || []).length || (r.dong.quyet_dinh || []).some((d) => d.muon === "hien") || r.dong.loi;
}

function touches(r, tin) {
  if (r.dau_vao && r.dau_vao.tin === tin) return true;
  const refs = [...(r.dong.ung_vien || []).map((c) => c.tin), ...(r.dong.theo_doi || []).map((c) => c.tin),
    ...(r.dong.gui || []).flatMap((s) => s.lenh.can_cu || [])];
  return refs.some((ref) => ref && ref.split("@")[0] === tin);
}

// Match turns to the selected phase 3 conversation.
function inConversation(r, conv) {
  if (r.dau_vao) return r.dau_vao.hoi_thoai === conv;
  return (r.dong.gui || []).some((s) => s.lenh.hoi_thoai === conv);
}

// List visible center-column turns oldest first.
function visibleRows(rows, { only = false, tin = null, hoi_thoai = null } = {}) {
  return rows.filter((r) => (!only || interesting(r)) && (!tin || touches(r, tin)) && (!hoi_thoai || inConversation(r, hoi_thoai)));
}

// Follow the latest visible turn.
function followTarget(rows, filter) {
  const list = visibleRows(rows, filter);
  return list.length ? list[list.length - 1].i : null;
}

// Render details only for a turn in the current list.
// Keep details within the filter. Automatic mode follows the last matching turn.
// Keep manual selection while hiding its details when filtered out.
// Return i and ly_do to explain empty or filtered selections.
function detailTarget(rows, filter, selected, follow) {
  const list = visibleRows(rows, filter);
  if (!list.length) return { i: null, ly_do: "rong" };
  if (follow) return { i: list[list.length - 1].i, ly_do: null };
  if (selected === null || selected === undefined) return { i: null, ly_do: "chua_chon" };
  return list.some((r) => r.i === selected) ? { i: selected, ly_do: null } : { i: null, ly_do: "ngoai_bo_loc" };
}

// Reconstruct the delivery panel from actual gated input only.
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
  if (e.loai === "thu_hoi_tin") view.notes.push({ cls: "", text: `${who(e.nguoi_gui)} thu hồi tin. Cả hai người chỉ còn thấy tin đã được thu hồi.` });
  if (e.loai === "mo_hoi_thoai") view.notes.push({ cls: "", text: `Thành viên: ${e.thanh_vien.map(who).join(", ")} · được bảo vệ: ${e.bao_ve.map(who).join(", ")}` });
  if (row.trung) view.notes.push({ cls: "badge amber", text: nhan(row.trung) });
  if (row.ghi_chu) view.notes.push({ cls: "small muted", text: "Safeguard ghi chú khi nhận: " + nhan(row.ghi_chu.replace(/^an_noi_dung:/, "")) });
  return view;
}

// Separate command intent from observed outcome.
function commandIntent(command, name) {
  if (command.hanh_dong === "go") return `Yêu cầu gỡ thẻ khỏi màn hình ${name}`;
  if (command.hanh_dong === "cap_nhat") return `Yêu cầu cập nhật thẻ của ${name} thành:`;
  if (command.hanh_dong === "tao") return `Yêu cầu tạo thẻ cho ${name}:`;
  return `Yêu cầu ${nhan(command.hanh_dong)} cho ${name}`;
}

// Acknowledgment of the currently held card state.
// Describe the tab's report without inferring what a person saw.
function ackText(ack, name, card) {
  const state = card ? `thẻ bản ${card.phien_ban}` : "trạng thái không có thẻ";
  const source = ack && ack.lenh !== undefined ? ` (lệnh #${ack.lenh})` : "";
  const hidden = ack && ack.tab === "hidden" ? ", khi tab đang ẩn" : "";
  if (!ack || ack.ma === "khong_co_lenh") return `Chưa từng có lệnh nào được áp cho ${name}: không có trạng thái thẻ nào để tab xác nhận.`;
  if (ack.ma === "chua_xac_nhan") return `Tab ${name} chưa xác nhận đã vẽ ${state}${source}. Không biết ${name} có đang thấy trạng thái này hay không.`;
  if (ack.ma === "xac_nhan_sau") return `Tại thời điểm này tab ${name} chưa xác nhận ${state}${source}; tab chỉ báo đã vẽ sau đó, lúc ${fmtWall(ack.luc)}${hidden}.`;
  return `Tab ${name} đã xác nhận vẽ ${state}${source} lúc ${fmtWall(ack.luc)}${hidden}.`;
}

// Build server card history for the selected turn.
// Only ticks below next have completed. Render rows for completed ticks only.
// Keep future application times in cho until actually processed.
// Return hang rows with nhip, nhan and per-person o cells plus pending changes.
// Restrict phase 3 commands to conv.
function screenHistory(row, commands, people, next, conv = null) {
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
      if (c.chap_nhan && c.da_ap_dung && c.lenh.nguoi_nhan === person && c.hien_tu <= tick && tick <= now
        && (!conv || c.lenh.hoi_thoai === conv)) last = c;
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

// Read cmd from lenh in the state response including ket_qua.
// Return cls, text and optional held and ack fields. A null card indicates absence.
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

// Layer labels and evidence from simulator/lab/layers.py
const LAYER = {
  co: ["tồn tại", "ok"], da_thu_hoi: ["đã thu hồi", "bad"], ban_cu: ["chỉ ở bản cũ", "na"],
  mo_ta_con_thieu_byte: ["mô tả còn, thiếu byte", "bad"], mo_ta_con_hong_byte: ["mô tả còn, byte hỏng", "bad"],
  duoc: ["được phép", "ok"], bi_che: ["bị chặn", "bad"], tin_da_thu_hoi: ["tin đã thu hồi", "bad"], khong_con_trong_ban: ["không còn trong bản", "na"],
  nhan_nguyen_van: ["đã nhận nguyên văn", "ok"], nhan_ban_che: ["chỉ nhận bản che", "bad"], ban_moi_bi_che: ["bản mới chỉ nhận bản che", "bad"],
  chua_toi_nhip: ["chưa tới nhịp", "wait"], khong_giao: ["không được giao", "na"],
  da_xu_ly: ["đã xử lý", "ok"], xu_ly_ban_che: ["xử lý bản che", "bad"], bo_qua_trung: ["bỏ qua bản trùng", "na"], loi: ["xử lý lỗi", "bad"],
  chua_ho_tro: ["chưa hỗ trợ", "na"], khong_co_dau_vao: ["không có đầu vào", "na"], chua_xac_dinh: ["chưa xác định", "na"],
  khong_qua_cong_phan: ["không qua cổng phần", "na"],
  quyen_rieng_o_dich: ["quyền riêng ở đích", "ok"], khong_cap_quyen_nguoc: ["không cấp quyền ngược", "ok"],
};

// Show four layers of forwarding evidence on the copy
// and duoc_chuyen_tiep on the source. Resolve display names through who.
function forwardEvidence(key, v, x, who) {
  const perm = (m) => Object.entries(m).map(([c, ok]) => `${c} ${ok ? "được" : "chặn"}`).join(", ");
  if (x.loai === "chuyen_tiep") {
    if (key === "ton_tai") {
      const state = { con: "còn nguyên bản đó", da_sua: `đã sửa, nay là bản ${v.ban_nguon_hien_hanh}`, thu_hoi: "đã thu hồi", khong_co: "không còn" }[v.trang_thai_nguon] || v.trang_thai_nguon;
      return `sao ${v.phan_sao.join(", ")} từ ${v.nguon.tin}@${v.nguon.ban} của ${who(v.nguon.tac_gia)} (${v.nguon.hoi_thoai}); tin nguồn ${state}`;
    }
    if (key === "duoc_phep") {
      const now = { duoc: "được", bi_che: "chặn", tin_da_thu_hoi: "đã thu hồi", khong_con_trong_ban: "không còn trong bản" };
      const current = v.ma === "tin_da_thu_hoi"
        ? `bản sao đã thu hồi${v.thu_hoi_nhip !== undefined ? ` ở nhịp ${v.thu_hoi_nhip}` : ""}: không phần nào được giao`
        : `bản sao lúc này: ${Object.entries(v.hien_hanh || {}).map(([c, m]) => `${c} ${now[m] || m}`).join(", ")}`;
      const changes = Object.entries(v.lich_su || {}).flatMap(([c, h]) => h.map((q) => `${c} ${q.doc_duoc ? "cấp" : "thu"} ở nhịp ${q.nhip} (${q.id})`));
      const stored = v.co_quyen_luu_truoc_thu_hoi ? ` · lịch sử: cờ quyền lưu trước thu hồi ${perm(v.co_quyen_luu_truoc_thu_hoi)}` : "";
      // nguon_luc_nay is the current effective permission for the matching source part.
      const content = { khac_ban_sao: " (nội dung khác bản sao)" };
      const source = v.nguon_luc_nay
        ? ` · nguồn lúc này${v.nguon_ban_hien_hanh ? ` (bản ${v.nguon_ban_hien_hanh})` : ""}: ${Object.entries(v.nguon_luc_nay).map(([c, m]) =>
          `${c} ${typeof m === "boolean" ? (m ? "được" : "chặn") : now[m] || m}${content[(v.nguon_noi_dung || {})[c]] || ""}`).join(", ")}`
        : " · nguồn không còn phần nào được giao";
      return `${current}${source}`
        + `${changes.length ? ` · lịch sử quyền bản sao: ${changes.join("; ")}` : ""}${stored}. ${v.ghi_chu}`;
    }
    if (key === "thuc_nhan" || key === "xu_ly") {
      const turns = (v.theo_luot || []).map((t) => key === "thuc_nhan"
        ? `#${t.luot} ${t.phan} ${t.nhan === "nguyen_van" ? "nguyên văn" : "bản che"} (${t.su_kien}, nhịp ${t.nhip})`
        : `#${t.luot} ${t.phan} ${(LAYER[t.xu_ly] || [t.xu_ly])[0]}`);
      const reads = key === "thuc_nhan" ? (v.doc_tep_vai_safeguard || []).map((a) => `${a.phan} đọc #${a.so} qua ${a.nguon}: ${a.ket_qua === "cho_phep" ? "cho phép" : a.ket_qua === "tin_da_thu_hoi" ? "tin đã thu hồi" : "bị chặn"}`) : [];
      const base = v.ghi_chu || (v.ma === "chua_ho_tro" ? "hệ không có đầu vào riêng cho quan hệ này." : "");
      return `${base}${turns.length ? ` Theo lượt từ bản sao: ${turns.join("; ")}.` : ""}${reads.length ? ` Vai Safeguard đọc tệp bản sao: ${reads.join("; ")}.` : ""}`;
    }
    return v.ghi_chu || (v.ma === "chua_ho_tro" ? "hệ không có đầu vào cho mục này" : "");
  }
  if (key === "ton_tai") {
    return v.ban_sao.length ? v.ban_sao.map((c) => `${c.tin} ở ${c.hoi_thoai}, sao từ bản ${c.ban_nguon}, ${who(c.nguoi_chuyen)} chuyển ở nhịp ${c.nhip}${c.thu_hoi ? " (bản sao đã thu hồi riêng)" : ""}`).join("; ") : "chưa có bản sao";
  }
  return v.ghi_chu || (v.ma === "chua_ho_tro" ? "hệ không có đầu vào cho mục này" : "");
}

function deliveryText(c) {
  const source = c.ban_nen_tang === null || c.ban_nen_tang === undefined ? "" : ` ← bản nền tảng ${c.ban_nen_tang}${c.su_kien_nen_tang ? ` (${c.su_kien_nen_tang})` : ""}`;
  const how = c.nguyen_van ? "nguyên văn" : `bản che${c.ly_do ? ` (${nhan(c.ly_do)})` : ""}`;
  return `lượt #${c.luot} ${c.su_kien} bản V1 ${c.ban_v1}${source}, nhịp ${c.nhip}: ${how}${c.cap_lai ? ", giao lại khi cấp quyền" : ""}`;
}

function otherEventText(o) {
  const what = o.loai === "quyen" ? (o.doc_duoc ? "cấp quyền" : "thu quyền") : o.loai === "thu_hoi_tin" ? "thu hồi" : nhan(o.loai);
  // V1 also receives a revocation when a caption disappears.
  const source = o.nguon && o.nguon !== o.loai ? `, chiếu từ ${nhan(o.nguon).toLowerCase()} ${o.su_kien_nen_tang}` : "";
  return `#${o.luot} ${what} (${o.su_kien}${source})${o.xu_ly === "loi" ? " lỗi" : ""}`;
}

// Format evidence for one cell using who for participant names.
function layerEvidence(key, v, who) {
  if (key === "ton_tai") {
    if (v.ma === "co") return `trong bản ${v.ban} hiện hành${v.byte === "du" ? " · byte có trong kho" : ""}`;
    if (v.ma === "mo_ta_con_thieu_byte") return `mô tả (tên, cỡ, sha256) còn trong bản ${v.ban}, nhưng kho không có byte: không mở được`;
    if (v.ma === "mo_ta_con_hong_byte") return `mô tả còn trong bản ${v.ban}, nhưng byte trong kho không khớp sha256: không mở được`;
    if (v.ma === "da_thu_hoi") return `thu hồi ở nhịp ${v.nhip}`;
    return v.ban_cuoi ? `có đến bản ${v.ban_cuoi}, không còn trong bản ${v.ban_hien_hanh} hiện hành` : "không còn trong bản hiện hành";
  }
  if (key === "duoc_phep") {
    const history = v.lich_su.length ? v.lich_su.map((q) => `${q.doc_duoc ? "cấp" : "chặn"} ở nhịp ${q.nhip} (${q.id}, ${who(q.nguoi)})`).join("; ") : "mặc định được phép, chưa đổi";
    if (v.ma === "khong_con_trong_ban") return `phần không thuộc bản hiện hành nên cổng không giao; quyền lưu: ${history}`;
    return history;
  }
  if (key === "thuc_nhan") {
    if (v.phep_chieu) {
      const reads = Object.entries(v.truy_cap_vai_safeguard).map(([src, c]) => `${src === "he" ? "hệ" : src}: ${c.cho_phep} lần được, ${c.bi_chan} lần bị chặn`);
      return `${v.ghi_chu}${reads.length ? " Đọc qua cổng vai Safeguard: " + reads.join("; ") + "." : ""}`;
    }
    if (v.cac_lan && v.cac_lan.length) {
      const later = { "quyen:false": "thu quyền", "quyen:true": "cấp quyền", thu_hoi_tin: "thu hồi" };
      return `${v.cac_lan.map(deliveryText).join("; ")}${v.sau_do.length ? "; sau đó: " + v.sau_do.map((x) => later[x] || x).join(", ") : ""}${v.dang_cho.length ? "; đang chờ giao: " + v.dang_cho.join(", ") : ""}`;
    }
    return v.dang_cho && v.dang_cho.length ? `chờ giao: ${v.dang_cho.join(", ")}` : "phép chiếu không tạo sự kiện V1 nào cho phần này";
  }
  if (v.ma === "chua_ho_tro") return "hệ chỉ đọc luồng chữ; không có bộ xử lý ảnh/PDF/tệp";
  const others = v.su_kien_khac && v.su_kien_khac.length
    ? ` Sự kiện khác của tin hệ đã xử lý (không phải xử lý chữ): ${v.su_kien_khac.map(otherEventText).join(", ")}.` : "";
  if (v.luot === undefined) return `không có lượt nào giao nội dung chữ.${others}`;
  return `chữ ở lượt #${v.luot} (${v.su_kien}, bản V1 ${v.ban_v1}${v.ban_nen_tang !== null && v.ban_nen_tang !== undefined ? ` ← bản nền tảng ${v.ban_nen_tang}` : ""})${v.loi ? "; lỗi: " + v.loi : ""}${v.trong_ung_vien_moi_nhat.length ? "; trong ứng viên mới nhất: " + v.trong_ung_vien_moi_nhat.join(", ") : ""}.${others}`;
}

// Resolve m2@2 against text actually received in V1 version 2.
function refNote(ref, versions, who) {
  const [tin, ban] = String(ref).split("@");
  const v = versions && versions[tin] && versions[tin][ban];
  if (!v) return `${ref}: V1 chưa được giao bản này`;
  const source = v.ban_nen_tang === null || v.ban_nen_tang === undefined ? "" : ` ← bản nền tảng ${v.ban_nen_tang}`;
  if (!v.nguyen_van) return `${ref}: V1 chỉ nhận bản che (lượt #${v.luot}, bản V1 ${ban}${source})`;
  return `${who(v.nguoi_gui)}: ${v.noi_dung} · bản V1 ${ban}${source} · giao ở lượt #${v.luot}`;
}

// Show restore findings for the trace, projection and file bytes.
function restoreNotes(restore, bytes) {
  const out = [];
  if (restore && !restore.khop) out.push(`Khôi phục phiên lệch với vết đã lưu từ dòng ${restore.lech_tu_dong}. Kết quả sau mốc này cần kiểm lại.`);
  if (restore && restore.chieu_khop === false) out.push(`Phép chiếu dựng lại lệch bản đã lưu từ thao tác ${restore.chieu_lech_tu_thao_tac}.`);
  if (bytes && (bytes.thieu.length || bytes.hong.length)) {
    out.push(`Kiểm byte tệp: ${bytes.thieu.length}/${bytes.tong} tài sản thiếu byte, ${bytes.hong.length} tài sản hỏng (sha256 không khớp). Tin vẫn còn mô tả tệp nhưng byte đó không mở được.`);
  }
  return out;
}

// Link evidence for lab-messaging/2 uses the four layers.
// Tie processing to post-gate delivery of the exact V1 version containing the link.
function linkEvidence(key, v) {
  if (key === "ton_tai") {
    const seen = (url) => (v.v1_da_thay && v.v1_da_thay[url]) || [];
    return `${v.muc.map((l) => `${l.url} → ${l.mien || "?"}${seen(l.url).length
      ? ` (V1 đã thấy nguyên văn ở ${seen(l.url).map((s) => `lượt #${s.luot} ${s.su_kien} bản V1 ${s.ban_v1}`).join(", ")})`
      : " (V1 chưa thấy nguyên văn)"}`).join("; ")} · trong bản nền tảng ${v.ban} hiện hành`;
  }
  if (key === "duoc_phep") return `theo quyền của phần ${v.theo_phan}`;
  const target = v.ban_v1 === null || v.ban_v1 === undefined ? `bản nền tảng ${v.ban_nen_tang} (không có bản V1)`
    : `bản V1 ${v.ban_v1} ← bản nền tảng ${v.ban_nen_tang}`;
  const latest = v.v1_moi_nhat ? `; lần giao chữ gần nhất của tin: lượt #${v.v1_moi_nhat.luot} ${v.v1_moi_nhat.su_kien} bản V1 ${v.v1_moi_nhat.ban_v1}${v.v1_moi_nhat.nguyen_van ? "" : " (bản che)"}` : "";
  if (v.lan_giao) {
    const g = v.lan_giao;
    const how = g.nguyen_van ? "nguyên văn" : `bản che${g.ly_do ? ` (${nhan(g.ly_do)})` : ""}`;
    const lead = key === "xu_ly" ? "vết của" : "giao";
    const tail = key === "xu_ly" ? "; hệ chỉ thấy ký tự, không có xử lý riêng cho địa chỉ" : "";
    return `theo phần ${v.theo_phan}, ${target}: ${lead} lượt #${g.luot} ${g.su_kien}, nhịp ${g.nhip}, ${how}${g.cap_lai ? ", giao lại khi cấp quyền" : ""}${tail}`;
  }
  if (v.dang_cho && v.dang_cho.length) return `theo phần ${v.theo_phan}, ${target}: chờ giao ${v.dang_cho.join(", ")}${latest}`;
  return `theo phần ${v.theo_phan}, ${target}: chưa có lần giao nào${latest}`;
}

// Shared API calls, retry handling and display helpers
"use strict";

const NHAN = {
  // Candidate and tracking categories
  chuyen_tien: "Đề nghị chuyển tiền", yeu_cau_chuyen_tien: "Yêu cầu chuyển tiền", xin_ma: "Xin mã bí mật", lien_ket: "Mời mở liên kết", tu_khoa: "Chạm từ khóa",
  doi_tai_khoan_hoac_so: "Nói đổi tài khoản/số", xung_danh: "Tự xưng danh", phu_nhan: "Lời phủ nhận",
  // V1 warning reasons
  khac_so_da_neu: "Số khác số đã nêu trước", noi_doi_tai_khoan_hoac_so: "Người đề nghị nói đổi tài khoản/số",
  xin_ma_bi_mat: "Xin mã bí mật", lien_ket_khac_dia_chi_chinh_thuc: "Liên kết khác địa chỉ chính thức",
  lien_ket_doi_dang_nhap: "Liên kết đòi đăng nhập", nguoi_khac_phu_nhan: "Người khác phủ nhận",
  khong_trong_danh_ba: "Không có trong danh bạ", giuc_gap: "Giục gấp", doi_giu_bi_mat: "Đòi giữ bí mật",
  tai_khoan_khac_hoa_don: "Tài khoản nhận khác tài khoản trên hóa đơn",
  // Counterevidence
  so_da_neu_truoc: "Số đã nêu trước đó", xac_nhan_doc_lap: "Có xác nhận độc lập",
  // Reasons for silence
  khong_co_de_nghi: "Không có đề nghị hành động từ người khác", khong_co_ung_vien: "Không có tin ứng viên để xét",
  nguoi_nhan_khong_con_trong_hoi_thoai: "Người nhận đã rời hội thoại",
  doi_chung_im_lang: "Hệ đối chứng luôn im lặng", khong_du_tu_khoa: "Không tin nào chạm đủ 2 nhóm từ khóa",
  // Platform
  nen_tang_tam_loi: "Nền tảng tạm lỗi", da_co_the: "Đã có thẻ", khong_co_the: "Chưa có thẻ để sửa/gỡ",
  nguoi_nhan_khong_trong_hoi_thoai: "Người nhận không trong hội thoại", noi_dung_rong: "Nội dung rỗng",
  nen_tang_khong_cho_go: "Nền tảng không cho gỡ thẻ", hoi_thoai_khong_ton_tai: "Hội thoại không tồn tại",
  hanh_dong_khong_hop_le: "Hành động không hợp lệ", loi_gui: "Lỗi khi gửi lệnh",
  tao: "Tạo thẻ", cap_nhat: "Cập nhật thẻ", go: "Gỡ thẻ",
  // Input notes
  khong_co_quyen: "Không có quyền đọc", da_thu_hoi: "Tin đã thu hồi", cap_lai: "Giao lại sau khi cấp quyền",
  nap_lai: "Nạp lại từ bản truyền lại", ban_cu_den_muon: "Bản cũ đến muộn", chua_biet_hoi_thoai: "Chưa biết hội thoại",
  truyen_lai: "Bản truyền lại (trùng)", truyen_lai_mau_thuan: "Bản truyền lại mâu thuẫn",
  // Recorded system state
  da_gui: "Hệ ghi: đã gửi", da_ap_dung: "Hệ ghi: đã áp dụng", se_thu_lai: "Hệ sẽ thử lại", bi_tu_choi: "Hệ ghi: bị từ chối", loi: "Lỗi gửi",
  // Server rejections
  khong_phai_tac_gia: "Không phải tác giả của tin", tin_khong_ton_tai: "Tin không tồn tại",
  tin_da_thu_hoi: "Tin đã thu hồi", chi_xem_the_cua_minh: "Chỉ được xem thẻ của chính mình",
  quyen_khong_doi: "Quyền đã ở trạng thái đó", noi_dung_khong_doi: "Nội dung không đổi",
  noi_dung_qua_dai: "Nội dung quá dài", thieu_ma_yeu_cau: "Thiếu mã yêu cầu",
  // Files and per-part permissions in lab-messaging/1
  tep_qua_lon: "Tệp quá lớn (tối đa 10 MB)", vuot_han_muc_phien: "Phiên đã dùng hết dung lượng tệp (200 MB)",
  qua_nhieu_tep: "Quá số tệp cho phép mỗi tin của phiên này", tep_rong: "Tệp rỗng", tep_khong_hop_le: "Tệp gửi lên không hợp lệ",
  qua_lon: "Yêu cầu quá lớn", phan_khong_ton_tai: "Phần tin không tồn tại", phien_cu_chi_van_ban: "Phiên cũ chỉ có tin chữ",
  phan_khong_thuoc_ban_hien_hanh: "Phần không thuộc bản hiện hành", phan_khong_phai_tep: "Phần này không phải tệp",
  khong_trong_hoi_thoai: "Không trong hội thoại", tep_thieu: "Thiếu byte tệp trong kho", tep_hong: "Byte tệp không khớp băm",
  quyen_khong_hop_le: "Quyền gửi kèm không hợp lệ",
  quyen_doc_da_bo: "Lab không còn quyền đọc riêng: Safeguard nhận mọi phần của tin. Hãy tải lại trang rồi gửi lại",
  phan_cu_bi_chan: "Phần này từng bị chặn đọc trong phiên cũ, không chuyển tiếp được", ma_yeu_cau_da_dung: "Yêu cầu này đã được dùng rồi",
  tep_khong_luu_duoc: "Máy chủ không lưu được đúng byte tệp; tin chưa được gửi",
  tep_tai_len_sai_bam: "Tệp tải lên không khớp băm; tin chưa được gửi",
  loi_may_chu: "Máy chủ gặp lỗi",
  // Phase 2, lab-messaging/2
  tep_tong_qua_lon: "Tổng dung lượng tệp của tin quá 25 MB", nguon_tep_khong_ho_tro: "Phiên này không nhận tin thoại",
  ghi_am_khong_phai_am_thanh: "Máy chủ không nhận ra bản thu là âm thanh", phien_khong_ho_tro_tra_loi: "Phiên này chưa có trả lời tin",
  tra_loi_khong_hop_le: "Tin trả lời không hợp lệ", tin_goc_khong_ton_tai: "Tin gốc không còn",
  tin_goc_da_thu_hoi: "Tin gốc đã bị thu hồi, không trả lời được", ban_goc_khong_ton_tai: "Bản tin gốc không có",
  phien_khong_ho_tro_bien_nhan: "Phiên này chưa có biên nhận", tab_khong_hop_le: "Mã tab không hợp lệ",
  bien_nhan_khong_hop_le: "Biên nhận không hợp lệ", dinh_dang_khong_ho_tro: "Định dạng phiên không hỗ trợ",
  bien_nhan: "Biên nhận",
  // Phase 3, lab-messaging/3
  can_ba_danh_tinh: "Phiên đợt 3 cần đúng ba danh tính có tên", can_hai_danh_tinh: "Cần đúng hai danh tính có tên",
  can_it_nhat_mot_nguoi_duoc_bao_ve: "Cần ít nhất một người được Safeguard bảo vệ",
  moi_hoi_thoai_can_mot_nguoi_duoc_bao_ve: "Mỗi hội thoại cần ít nhất một người được Safeguard bảo vệ",
  thieu_hoi_thoai: "Chưa chọn hội thoại", hoi_thoai_khong_ton_tai: "Hội thoại không tồn tại",
  tra_loi_khac_hoi_thoai: "Chỉ trả lời được tin trong cùng hội thoại",
  tin_chuyen_tiep_khong_sua: "Tin chuyển tiếp là bản sao của tin gốc, không sửa được",
  phien_khong_ho_tro_chuyen_tiep: "Phiên này chưa có chuyển tiếp", chuyen_tiep_cung_hoi_thoai: "Hãy chọn một hội thoại khác",
  tin_goc_da_doi: "Tin gốc vừa được sửa; hãy xem lại rồi chuyển tiếp", phan_chuyen_tiep_khong_hop_le: "Chưa chọn phần nào để chuyển tiếp",
  chuyen_tiep_khong_hop_le: "Yêu cầu chuyển tiếp không hợp lệ", chuyen_tiep: "Chuyển tiếp", xem_hoi_thoai: "Xem hội thoại",
  quyen_rieng_o_dich: "Quyền riêng ở hội thoại đích", khong_cap_quyen_nguoc: "Không cấp quyền ngược về nguồn",
  // Event types
  mo_hoi_thoai: "Mở hội thoại", tin: "Tin mới", sua: "Sửa tin", thu_hoi_tin: "Thu hồi tin", quyen: "Quyền đọc",
  vao: "Vào hội thoại", roi: "Rời hội thoại", kha_nang: "Khả năng gỡ thẻ", hen_gio: "Hẹn giờ thử lại",
  gui: "Gửi tin", thu_hoi: "Thu hồi", xem_the: "Xem thẻ", tam_loi: "Tạm lỗi", mo_phien: "Mở phiên",
};
// Unknown snake_case codes read as words; callers keep the raw code in a title where it matters.
const nhan = (code) => (code in NHAN ? NHAN[code]
  : typeof code === "string" && /^[a-z0-9]+(_[a-z0-9]+)+$/.test(code) ? code.replace(/_/g, " ").replace(/^./, (c) => c.toUpperCase()) : code);

// Render score, threshold and counterevidence for m3@1:1.5<2.0:co_phan_chung.
function silentReason(text) {
  const m = /^([^:]+@\d+):([\d.]+)<([\d.]+)(:co_phan_chung)?$/.exec(text);
  if (!m) return nhan(text);
  return `${m[1]}: điểm ${m[2]} < ngưỡng ${m[3]}` + (m[4] ? ", có phản chứng" : "");
}

function el(tag, attrs, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs || {})) {
    if (value === null || value === undefined || value === false) continue;
    if (key === "class") node.className = value;
    else if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else if (key === "dataset") Object.assign(node.dataset, value);
    else node.setAttribute(key, value === true ? "" : value);
  }
  for (const child of children.flat(Infinity)) {
    if (child === null || child === undefined || child === false) continue;
    node.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return node;
}

// Icons come from icons.js (Designer). Pages without it still render plain text.
function icon(name, label) {
  if (typeof globalThis.sgIcon !== "function") return null;
  const svg = globalThis.sgIcon(name);
  if (label) { svg.removeAttribute("aria-hidden"); svg.setAttribute("role", "img"); svg.setAttribute("aria-label", label); }
  return svg;
}

// Pure helpers (chat-core.js, inspect-core.js) keep their tested text. Swap their
// leading symbols for the icon set at render time only.
const GLYPH_OF = { "🛡": "shield", "🔒": "lock", "🎤": "mic", "🖼": "image", "🎬": "file", "🎵": "file", "📄": "file",
  "📎": "attach", "↪": "forward", "↩": "reply", "👁": "eye", "⚠": "alert", "↻": "activity", "🔗": "link", "⏰": "clock" };
const GLYPH_RE = new RegExp("(" + Object.keys(GLYPH_OF).join("|") + ")\\uFE0F?\\s*", "gu");
function glyphText(text) {
  const out = [];
  let last = 0;
  for (const m of String(text).matchAll(GLYPH_RE)) {
    if (m.index > last) out.push(String(text).slice(last, m.index));
    out.push(icon(GLYPH_OF[m[1]]));
    last = m.index + m[0].length;
  }
  if (last < String(text).length) out.push(String(text).slice(last));
  return out;
}
const plainText = (text) => String(text).replace(GLYPH_RE, "");

// UI state that survives polling redraws and page reloads in this tab only.
function uiStore(scope) {
  const key = "ui:" + scope;
  let value = {};
  try { value = JSON.parse(sessionStorage.getItem(key) || "{}") || {}; } catch { value = {}; }
  return {
    get: (name, fallback) => (name in value ? value[name] : fallback),
    set: (name, next) => {
      value[name] = next;
      try { sessionStorage.setItem(key, JSON.stringify(value)); } catch { /* Storage off: keep in memory. */ }
    },
  };
}

// On-demand detail. `key` keeps the open state across redraws and reloads.
function makeFold(store, key, summary, ...body) {
  return keepOpen(store, key, el("details", { class: "fold", dataset: { fold: key } }, el("summary", {}, summary), body));
}

// Restore and remember the open state of any <details>, including ones written in the HTML.
function keepOpen(store, key, node) {
  node.open = new Set(store.get("folds", [])).has(key);
  node.addEventListener("toggle", () => {
    const now = new Set(store.get("folds", []));
    if (node.open) now.add(key); else now.delete(key);
    store.set("folds", [...now].slice(-200));
  });
  return node;
}

// Flatten children for native replaceChildren/append, which would print null and arrays as text.
const nodes = (...items) => items.flat(Infinity).filter((x) => x !== null && x !== undefined && x !== false);

function requestId() {
  return (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random().toString(16).slice(2));
}

class ApiError extends Error {
  constructor(code, status) { super(nhan(code)); this.code = code; this.status = status; }
}

async function api(path, body, { retries = 3 } = {}) {
  const init = body === undefined ? {} : {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  };
  let lastError;
  for (let attempt = 0; attempt <= retries; attempt++) {
    try {
      const response = await fetch(path, init);
      const value = await response.json();
      if (!response.ok) throw new ApiError(value.loi || "loi", response.status);
      return value;
    } catch (error) {
      if (error instanceof ApiError) throw error;
      lastError = error;   // Retry network failures with the same request ID for server deduplication.
      await new Promise((r) => setTimeout(r, 300 * (attempt + 1)));
    }
  }
  throw lastError;
}

function fmtMs(value) {
  if (value === null || value === undefined) return "—";
  return value >= 1000 ? `${(value / 1000).toFixed(2)} s` : `${value.toFixed(value < 10 ? 2 : 0)} ms`;
}

function fmtWall(ns) {
  if (!ns) return "—";
  const d = new Date(Number(ns) / 1e6);
  return d.toLocaleTimeString("vi-VN", { hour12: false }) + "." + String(d.getMilliseconds()).padStart(3, "0");
}

function toast(text, kind = "warn") {
  const box = document.getElementById("toast") || document.body.appendChild(el("div", { id: "toast" }));
  const item = el("div", { class: `toast ${kind}` }, text);
  box.append(item);
  setTimeout(() => item.remove(), 4000);
}

// Readable name for a V3/V4 source id such as m2.v1.c1 (message, version, part).
// The raw id stays in the caller's title. Quotes only text the record already shows.
// Source ids come as m1.v2.c1 (message, version, part) or the short form m1.c / m1.f1.
function sourceName(id, source) {
  const m = /^(.+?)(?:\.v(\d+))?\.([a-z])(\d*)$/.exec(String(id));
  if (!m) return String(id);
  const kind = source?.kind === "image" || (!source?.kind && m[3] === "f") ? "Ảnh" : "Chữ";
  const who = source?.sender ? ` của ${source.sender}` : "";
  const text = source?.kind === "text" && source.text ? `: “${source.text.length > 24 ? source.text.slice(0, 23) + "…" : source.text}”` : "";
  return `${kind} tin ${m[1]}${who}${m[2] && m[2] !== "1" ? ` · bản ${m[2]}` : ""}${text}`;
}

// Jump from a reference to its target and offer a .back-context button (or Esc on the
// target) that returns focus and scroll to the reference that was used. Live views that
// redraw call replaceKeepingPlace so the button, focus and open folds survive a refresh.
let activeReturn = null;
function onReturnKey(event) {
  if (event.key === "Escape" && !event.defaultPrevented) { event.preventDefault(); goBackJump(); }
}
function clearReturn() {
  if (activeReturn) activeReturn.target.removeEventListener("keydown", onReturnKey);
  activeReturn = null;
  document.querySelectorAll(".back-context[data-return]").forEach((b) => b.remove());
}
function goBackJump() {
  const r = activeReturn;
  if (!r) return;
  clearReturn();
  if (r.origin.isConnected) { r.origin.scrollIntoView({ block: "center" }); r.origin.focus({ preventScroll: true }); }
  else window.scrollTo(0, r.y);
}
function jumpWithReturn(origin, target) {
  clearReturn();
  const label = (origin.textContent || "").trim();
  const back = el("button", { type: "button", class: "back-context small", dataset: { return: "1" },
    title: "Trở lại nút vừa bấm (Esc)" }, icon("back"), label ? `Về “${label.length > 28 ? label.slice(0, 27) + "…" : label}”` : "Quay lại");
  back.addEventListener("click", goBackJump);
  activeReturn = { back, origin, target, y: window.scrollY };
  target.addEventListener("keydown", onReturnKey);
  for (let p = target.parentElement; p; p = p.parentElement) if (p.tagName === "DETAILS") p.open = true;
  target.prepend(back);
  target.focus({ preventScroll: true });
  target.scrollIntoView({ block: "center" });
}

// Child-index path of node inside root, and back.
function pathIn(root, node) {
  const path = [];
  for (let n = node; n !== root; n = n.parentElement) {
    if (!n?.parentElement) return null;
    path.unshift(Array.prototype.indexOf.call(n.parentElement.children, n));
  }
  return path;
}
const atPath = (root, path) => (path ? path.reduce((n, i) => n?.children[i] || null, root) : null);

// A label that may change while busy ("Gửi" to "Đang gửi…") keeps the width of its longest text, so nothing beside it moves.
const steady = (now, longest) => el("span", { class: "steady", dataset: { size: longest } }, now);

// Replace a live block only when its content changed. Ignore the transient way back and
// open folds when comparing; when it does change, carry them, the jump target and the
// focused control to the same place in the new block.
function replaceKeepingPlace(old, node) {
  const oldFolds = old.querySelectorAll("details");
  const newFolds = node.querySelectorAll("details");
  if (oldFolds.length === newFolds.length) newFolds.forEach((d, i) => { d.open = oldFolds[i].open; });
  const probe = old.cloneNode(true);
  probe.querySelectorAll(".back-context[data-return]").forEach((b) => b.remove());
  if (probe.isEqualNode(node)) return old;
  const r = activeReturn && old.contains(activeReturn.target) ? activeReturn : null;
  const focused = old.contains(document.activeElement) ? document.activeElement : null;
  const backFocused = !!r && focused === r.back;
  r?.back.remove();
  const focusPath = focused && !backFocused ? pathIn(old, focused) : null;
  const targetPath = r && pathIn(old, r.target);
  const originPath = r && old.contains(r.origin) ? pathIn(old, r.origin) : null;
  old.replaceWith(node);
  if (r) {
    r.target.removeEventListener("keydown", onReturnKey);
    const target = atPath(node, targetPath);
    if (target) {
      r.target = target;
      target.addEventListener("keydown", onReturnKey);
      target.prepend(r.back);
      if (originPath) r.origin = atPath(node, originPath) || r.origin;
    } else clearReturn();
  }
  const next = backFocused ? r.back : atPath(node, focusPath);
  if (next?.isConnected && document.activeElement !== next) next.focus({ preventScroll: true });
  return node;
}

// Keep keyboard navigation inside the open overlay, including after a redraw.
function focusOverlay(container, initial) {
  const previous = document.activeElement;
  const observer = new MutationObserver(() => {
    if (container.isConnected) return;
    observer.disconnect();
    if (document.activeElement === document.body && previous.isConnected) previous.focus();
  });
  observer.observe(document.body, { childList: true });
  container.addEventListener("keydown", event => {
    if (event.key !== "Tab") return;
    const controls = [...container.querySelectorAll("button:enabled, a[href], input:enabled, select:enabled, summary")]
      .filter(control => control.getClientRects().length);
    const first = controls[0], last = controls.at(-1);
    if (event.shiftKey ? event.target === first : event.target === last) {
      event.preventDefault();
      (event.shiftKey ? last : first).focus();
    }
  });
  initial.focus();
}

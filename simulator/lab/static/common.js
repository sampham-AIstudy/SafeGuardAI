// Shared API calls, retry handling and display helpers
"use strict";

const NHAN = {
  // Candidate and tracking categories
  lien_ket: "Mời mở liên kết", tu_khoa: "Chạm từ khóa",
  // Platform
  nen_tang_tam_loi: "Nền tảng tạm lỗi", da_co_the: "Đã có thẻ", khong_co_the: "Chưa có thẻ để sửa/gỡ",
  nguoi_nhan_khong_trong_hoi_thoai: "Người nhận không trong hội thoại", noi_dung_rong: "Nội dung rỗng",
  nen_tang_khong_cho_go: "Nền tảng không cho gỡ thẻ", hoi_thoai_khong_ton_tai: "Hội thoại không tồn tại",
  hanh_dong_khong_hop_le: "Hành động không hợp lệ", loi_gui: "Lỗi khi gửi lệnh",
  tao: "Tạo thẻ", cap_nhat: "Cập nhật thẻ", go: "Gỡ thẻ",
  // Input notes
  khong_co_quyen: "Không có quyền đọc", da_thu_hoi: "Tin đã thu hồi", cap_lai: "Giao lại sau khi cấp quyền",
  // Recorded system state
  da_ap_dung: "Hệ ghi: đã áp dụng", se_thu_lai: "Hệ sẽ thử lại", loi: "Lỗi gửi",
  // Server rejections
  khong_phai_tac_gia: "Không phải tác giả của tin", tin_khong_ton_tai: "Tin không tồn tại",
  tin_da_thu_hoi: "Tin đã thu hồi", chi_xem_the_cua_minh: "Chỉ được xem thẻ của chính mình",
  noi_dung_khong_doi: "Nội dung không đổi",
  noi_dung_qua_dai: "Nội dung quá dài", thieu_ma_yeu_cau: "Thiếu mã yêu cầu",
  // Files and per-part permissions in lab-messaging/1
  tep_qua_lon: "Tệp quá lớn (tối đa 10 MB)", vuot_han_muc_phien: "Phiên đã dùng hết dung lượng tệp (200 MB)",
  qua_nhieu_tep: "Quá số tệp cho phép mỗi tin của phiên này", tep_rong: "Tệp rỗng", tep_khong_hop_le: "Tệp gửi lên không hợp lệ",
  qua_lon: "Yêu cầu quá lớn", phan_khong_ton_tai: "Phần tin không tồn tại", phien_cu_chi_van_ban: "Phiên cũ chỉ có tin chữ", du_lieu_phien_lech: "Dữ liệu lưu của phiên này đã lệch, không nhắn thêm được. Hãy tạo phiên mới, hoặc mở lại từ tệp đã lưu từ trước khi lệch",
  phan_khong_thuoc_ban_hien_hanh: "Phần không thuộc bản hiện hành", phan_khong_phai_tep: "Phần này không phải tệp",
  khong_trong_hoi_thoai: "Không trong hội thoại", tep_thieu: "Không tìm thấy tệp trong kho. Hãy gửi lại tệp gốc", tep_hong: "Tệp trong kho đã bị đổi. Hãy gửi lại tệp gốc",
  quyen_doc_da_bo: "Lab không còn quyền đọc riêng: Safeguard nhận mọi phần của tin. Hãy tải lại trang rồi gửi lại",
  phan_cu_bi_chan: "Phần này từng bị chặn đọc trong phiên cũ, không chuyển tiếp được", ma_yeu_cau_da_dung: "Yêu cầu này đã được dùng rồi",
  tep_khong_luu_duoc: "Máy chủ không lưu được đúng byte tệp; tin chưa được gửi",
  tep_tai_len_sai_bam: "Tệp tải lên không khớp băm; tin chưa được gửi",
  loi_may_chu: "Máy chủ gặp lỗi",
  ky_tu_hong: "Có ký tự bị lỗi nên Lab chưa lưu. Hãy xóa ký tự đó, gõ lại rồi gửi",
  buoc_hong: "Không đọc được kết quả đã lưu của bước này. Hãy xem bước khác hoặc mở bản sao lưu",
  khong_luu_o_day: "Ổ đĩa đầy nên chưa lưu được. Hãy giải phóng chỗ trống, tạm ngừng nhắn rồi thử lại",
  khong_luu_duoc: "Lab chưa ghi được vào kho phiên nên chưa lưu. Hãy thử lại sau ít giây",
  kho_loi: "Lab chưa đọc được kho phiên",
  phien_hong: "Không đọc được phiên này vì dữ liệu lưu đã hỏng. Hãy mở bản sao lưu hoặc dùng phiên khác",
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

// Pure helpers (chat-core.js) keep their tested text. Swap their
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

// Scope the ID to one form or dialog. A changed payload is a new operation.
function retryBody() {
  let previous, id;
  return body => {
    const signature = JSON.stringify(body);
    if (signature !== previous) {
      previous = signature;
      id = requestId();
    }
    return { ...body, ma_yeu_cau: id };
  };
}

// Translate only failures from fetch or reading its body. Keep server rejections separate.
function requestFailure(error) {
  if (error.name === "TypeError") throw Object.assign(new Error("Mất kết nối với Lab."), { name: "NetworkError" });
  if (error.name === "TimeoutError") throw Object.assign(new Error("Máy chủ không trả lời kịp."), { name: error.name });
  if (error.name === "SyntaxError") throw new Error("Không đọc được phản hồi của Lab.");
  throw error;
}

class ApiError extends Error {
  constructor(code, status) { super(nhan(code)); this.code = code; this.status = status; }
}

// An object body is sent as JSON and a chosen file (Blob) is sent as it is. With blob, a binary
// answer comes back as a Blob while errors still arrive as JSON. timeout is how long to wait for the answer
// to start, and again for its body, plus a second for each MiB of it. A timed-out request is not repeated.
async function api(path, body, { retries = 3, blob = false, timeout = 0 } = {}) {
  const file = typeof Blob === "function" && body instanceof Blob;
  const init = body === undefined ? {} : {
    method: "POST", headers: { "Content-Type": file ? "application/octet-stream" : "application/json" },
    body: file ? body : JSON.stringify(body),
  };
  for (let attempt = 0; attempt <= retries; attempt++) {
    const limit = timeout && typeof AbortController === "function" ? new AbortController() : null;
    let timer;
    const wait = (ms) => { clearTimeout(timer); timer = setTimeout(() => limit.abort(), ms); };
    try {
      if (limit) { init.signal = limit.signal; wait(timeout); }
      const response = await fetch(path, init).catch(requestFailure);
      if (limit) wait(timeout + Math.ceil(Number(response.headers?.get("Content-Length") || 0) / 1048576) * 1000);
      const binary = blob && response.ok && response.headers?.get("Content-Type") === "application/octet-stream";
      const value = await (binary ? response.blob() : response.json()).catch(error => {
        if (!response.ok) throw new ApiError("loi_may_chu", response.status);
        requestFailure(error);
      });
      if (!response.ok) throw new ApiError(value?.loi || "loi_may_chu", response.status);
      return value;
    } catch (error) {
      if (limit?.signal.aborted && !(error instanceof ApiError)) requestFailure({ name: "TimeoutError" });
      if (error.name !== "NetworkError" || attempt === retries) throw error;
      // Retry network failures with the same request ID for server deduplication.
      await new Promise((r) => setTimeout(r, 300 * (attempt + 1)));
    } finally {
      if (timer !== undefined) clearTimeout(timer);
    }
  }
}

function fmtWall(ns) {
  if (!ns) return "—";
  const d = new Date(Number(ns) / 1e6);
  return d.toLocaleTimeString("vi-VN", { hour12: false }) + "." + String(d.getMilliseconds()).padStart(3, "0");
}

// A repeated Escape may produce a non-cancelable native close. Handle the key
// before that happens, even while all dialog buttons are disabled.
function guardScenarioDialog(dialog, cancel) {
  dialog.setAttribute("closedby", "none");
  document.addEventListener("keydown", event => {
    if (!dialog.open || event.key !== "Escape" || event.defaultPrevented || event.isComposing) return;
    event.preventDefault();
    if (!event.repeat) cancel();
  }, true);
  dialog.oncancel = event => { event.preventDefault(); cancel(); };
}

function toast(text, kind = "warn", duration = 4000) {
  const box = document.getElementById("toast") || document.body.appendChild(el("div", { id: "toast" }));
  const item = el("div", { class: `toast ${kind}` }, text);
  box.append(item);
  setTimeout(() => item.remove(), duration);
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

// Replace a live block only when its content changed. Ignore open folds when comparing;
// when it does change, carry them and the focused control to the same place in the new block.
function replaceKeepingPlace(old, node) {
  const oldFolds = old.querySelectorAll("details");
  const newFolds = node.querySelectorAll("details");
  if (oldFolds.length === newFolds.length) newFolds.forEach((d, i) => { d.open = oldFolds[i].open; });
  if (old.isEqualNode(node)) return old;
  const focused = old.contains(document.activeElement) ? document.activeElement : null;
  const focusPath = focused ? pathIn(old, focused) : null;
  old.replaceWith(node);
  const next = atPath(node, focusPath);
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

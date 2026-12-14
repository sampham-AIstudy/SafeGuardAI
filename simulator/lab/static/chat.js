"use strict";

const TOKEN = location.pathname.split("/").filter(Boolean)[1];
const BASE = `/api/chat/${TOKEN}`;
let state = null;
let editing = null;          // mã tin đang sửa
let menuFor = null;          // mã tin đang mở menu ⋯
let lastSignature = "";
const acked = new Set();     // lệnh đã xác nhận vẽ (mỗi hội thoại có thẻ riêng, nên nhớ theo từng lệnh)
let highlight = new Set();
let tray = [];               // [{file, url}] tệp chờ gửi, theo đúng thứ tự sẽ gửi
let sending = false;
let replyTo = null;          // {tin, ban, nguoi_gui, chu}: bản tin đang trả lời (bản người dùng thấy lúc bấm Trả lời)
let rec = null;              // thu tin thoại: {stage: xin_quyen | dang_thu | nghe_lai | loi, ...}
const share = { chu: true, tep: true };   // Safeguard được đọc phần nào của tin sắp gửi
const images = new Map();    // url tải -> Promise<blob URL>: mỗi ảnh chỉ tải một lần trong tab
const loaded = new Map();    // url tải -> blob URL đã có (vẽ lại không nhấp nháy)
const mediaNodes = new Map(); // url tải -> khối phát âm thanh/video, giữ qua các lần vẽ lại để không ngắt khi đang phát
// Biên nhận (lab-messaging/2): mỗi tab một mã; "doc" chỉ khi bong bóng ≥ 50% trong vùng nhìn và tab đang hiện.
const TAB = "tab-" + (crypto.randomUUID ? crypto.randomUUID().slice(0, 8) : Math.random().toString(16).slice(2, 10));
const seen = new Set();      // "tin@ban" của bong bóng người kia đang trong vùng nhìn
const pending = new Set();   // "tin@ban:muc" tab này đã gửi hoặc đang gửi
let observer = null;
let flushing = false;
let otherCount = null;       // số tin người kia ở lần vẽ trước (để hiện "↓ Tin mới" khi đang cuộn lên)
let unseenNew = 0;
// Đợt 3 (lab-messaging/3): hội thoại đang mở nằm trong địa chỉ (#hoi-thoai-2) để tải lại trang vẫn đúng chỗ. Mỗi hội
// thoại giữ bản nháp riêng (chữ, tin đang trả lời, khay tệp, quyền Safeguard của tin sắp gửi) khi đổi qua lại.
let conv = decodeURIComponent(location.hash.slice(1)) || null;
const drafts = new Map();
// Hội thoại không mở có bản chưa báo nhận: tải chính hội thoại đó rồi mới báo "đã nhận" cho đúng bản đã tải.
const otherViews = new Map();   // hội thoại -> danh sách tin trong phản hồi đã tải
const loadingOthers = new Set();
let forwardRedraw = null;       // hộp chuyển tiếp đang mở: cập nhật ô quyền chưa chỉnh khi nguồn đổi
let pendingJump = null;      // tin cần cuộn tới sau khi hội thoại vừa chọn tải xong
let resetScroll = false;     // vừa đổi hội thoại: vẽ xong thì về cuối

const rich = () => !!state && String(state.dinh_dang).startsWith("lab-messaging/");
const feature = (key) => !!(state && state.tinh_nang && state.tinh_nang[key]);
const nameOf = (id) => (state.toi.id === id ? "bạn" : state.ban.id === id ? state.ban.ten : id);

function fmtSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(bytes < 10240 ? 1 : 0)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

function fmtClock(ns) {
  if (!ns) return "";
  return new Date(Number(ns) / 1e6).toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit", hour12: false });
}

function fmtClockSec(ns) {
  if (!ns) return "?";
  return new Date(Number(ns) / 1e6).toLocaleTimeString("vi-VN", { hour12: false });
}

async function refresh() {
  const asked = conv;
  let next;
  try {
    next = await api(`${BASE}/trang_thai${asked ? `?hoi_thoai=${encodeURIComponent(asked)}` : ""}`, undefined, { retries: 0 });
  } catch (error) {
    if (asked && error instanceof ApiError && (error.status === 403 || error.status === 404)) {
      conv = null;   // địa chỉ trỏ tới hội thoại không có hoặc không thuộc về mình: mở hội thoại mặc định
      history.replaceState(null, "", location.pathname);
      toast("Không mở được hội thoại này: " + error.message);
      return;
    }
    document.getElementById("clock").textContent = "mất kết nối máy chủ…";
    return;
  }
  if (asked !== conv) return;   // đã đổi hội thoại trong lúc chờ: bỏ kết quả của hội thoại cũ
  state = next;
  if (state.hoi_thoai && conv !== state.hoi_thoai) {
    conv = state.hoi_thoai;
    history.replaceState(null, "", `#${conv}`);
  }
  document.getElementById("clock").textContent = `nhịp ${state.nhip}`;
  const signature = JSON.stringify([state.hoi_thoai, state.cac_hoi_thoai, state.tin, state.the, editing, menuFor, state.gioi_han, replyTo]);
  if (signature !== lastSignature) {
    lastSignature = signature;
    if (editing !== null && document.querySelector(".editor")) renderGuard(state.toi);   // giữ chữ đang sửa
    else render();
  }
  if (forwardRedraw) forwardRedraw();
  loadOthers();
  flushReceipts();
}

// Tải các hội thoại không mở còn bản chưa báo nhận (không ghi gì phía máy chủ), giữ đúng phản hồi đã tải để báo
// "đã nhận" cho chính các bản trong đó. Mỗi hội thoại một yêu cầu đang chạy.
function loadOthers() {
  if (!state || !feature("bien_nhan")) return;
  for (const id of ChatCore.conversationsToLoad(state.cac_hoi_thoai, state.hoi_thoai, pending)) {
    if (loadingOthers.has(id)) continue;
    loadingOthers.add(id);
    api(`${BASE}/trang_thai?hoi_thoai=${encodeURIComponent(id)}`, undefined, { retries: 0 })
      .then((view) => { if (view.hoi_thoai === id) { otherViews.set(id, view.tin); flushReceipts(); } })
      .catch(() => {})
      .finally(() => loadingOthers.delete(id));
  }
}

function render() {
  const me = state.toi, peer = state.ban;
  document.title = `${me.ten} · nhắn tin`;
  const avatar = document.getElementById("avatar");
  avatar.textContent = me.ten.slice(0, 1).toUpperCase();
  avatar.className = `avatar ${me.id}`;
  document.getElementById("me").textContent = me.ten;
  document.getElementById("protect").replaceChildren(me.bao_ve ? el("span", { class: "badge green" }, "được Safeguard bảo vệ") : el("span", { class: "badge" }, "không được bảo vệ"));
  document.getElementById("peer").textContent = state.cac_hoi_thoai ? `Đang nhắn với ${peer.ten}` : `Đang nhắn với ${peer.ten} · ${state.ten_phien}`;
  const many = rich() && state.gioi_han.tep_moi_tin > 1;
  document.getElementById("attach").hidden = !rich();
  document.getElementById("attach").title = rich() ? `Đính kèm ${many ? `tối đa ${state.gioi_han.tep_moi_tin} tệp` : "ảnh hoặc tệp"}: ${quotaText()}` : "Phiên cũ chỉ có tin chữ";
  document.getElementById("file").multiple = many;
  document.getElementById("mic").hidden = !feature("ghi_am");
  document.getElementById("hint").textContent = !rich() ? "Enter để gửi · Shift+Enter xuống dòng · phiên cũ chỉ có tin chữ"
    : many ? `Enter để gửi · Shift+Enter xuống dòng · kéo thả hoặc dán tệp vào đây (tối đa ${state.gioi_han.tep_moi_tin} tệp)`
      : "Enter để gửi · Shift+Enter xuống dòng · kéo thả hoặc dán ảnh vào đây";
  renderAttachment();
  renderReplyBar();
  renderGuard(me);
  renderConversations();
  renderMessages();
}

// ---- đợt 3: danh sách hội thoại ----
function renderConversations() {
  const aside = document.getElementById("convs");
  const list = state.cac_hoi_thoai || [];
  aside.hidden = list.length < 2;   // người chỉ có một hội thoại thấy cửa sổ như trước
  if (aside.hidden) return;
  document.getElementById("convlist").replaceChildren(...list.map((c) => {
    const active = c.id === state.hoi_thoai;
    const unread = !active && c.chua_xem > 0;
    return el("button", { type: "button", class: `conv${active ? " active" : ""}${unread ? " unread" : ""}`, dataset: { hoiThoai: c.id },
      "aria-current": active ? "true" : null, title: `Nhắn với ${c.ban.ten}`, onclick: () => switchConversation(c.id) },
    el("span", { class: `avatar ${c.ban.id}` }, c.ban.ten.slice(0, 1).toUpperCase()),
    el("span", { class: "conv-text" },
      el("span", { class: "conv-name" }, el("b", {}, c.ban.ten)),
      el("span", { class: "conv-preview" }, ChatCore.conversationPreview(c, state.toi.id))),
    el("span", { class: "conv-side" },
      el("span", { class: "time" }, c.tin_cuoi ? fmtClock(c.tin_cuoi.wall) : ""),
      c.canh_bao ? el("span", { class: "warn", title: "Safeguard đang có cảnh báo cho bạn trong hội thoại này" }, "⚠") : null,
      c.cau_hoi ? el("span", { title: "Safeguard cần làm rõ thông tin trong hội thoại này" }, "?") : null,
      unread ? el("span", { class: "dot-count", title: `${c.chua_xem} tin chưa xem` }, String(c.chua_xem)) : null));
  }));
}

// Đổi hội thoại: cất bản nháp của hội thoại đang mở, lấy bản nháp của hội thoại mới, bỏ menu và chế độ sửa, rồi tải
// trạng thái hội thoại mới. `jumpTo`: tin cần cuộn tới sau khi tải (đường về tin gốc, bản sao đã chuyển tiếp).
function switchConversation(id, jumpTo) {
  if (!state || !state.cac_hoi_thoai) return;
  if (id === state.hoi_thoai && id === conv) { if (jumpTo) jump(jumpTo); return; }
  if (rec) { toast("Đang có tin thoại chưa gửi: gửi hoặc hủy trước khi đổi hội thoại."); return; }
  if (sending) return;
  const next = ChatCore.switchDraft(drafts, conv || state.hoi_thoai, id, { text: text.value, replyTo, tray, share });
  text.value = next.text;
  replyTo = next.replyTo;
  tray = next.tray;
  Object.assign(share, next.share);   // quyền Safeguard của bản nháp hội thoại mới, không mang theo từ hội thoại cũ
  editing = null;
  menuFor = null;
  pendingJump = jumpTo || null;
  resetScroll = true;
  otherCount = null;
  unseenNew = 0;
  seen.clear();
  if (observer) observer.disconnect();
  document.getElementById("share-menu").hidden = true;
  conv = id;
  history.replaceState(null, "", `#${id}`);
  lastSignature = "";
  renderAttachment();
  refresh();
}

window.addEventListener("hashchange", () => {
  const wanted = decodeURIComponent(location.hash.slice(1));
  if (wanted && wanted !== conv) switchConversation(wanted);
});

// Hạn mức hiện trước khi gửi: mỗi tệp và dung lượng tệp còn lại của phiên (tệp đã có trong phiên không tính lại).
function quotaText() {
  const g = state.gioi_han;
  const perMessage = g.tin_tep_toi_da ? ` · tổng ${fmtSize(g.tin_tep_toi_da)} mỗi tin` : "";
  return `tối đa ${fmtSize(g.tep_toi_da)} mỗi tệp${perMessage} · phiên đã dùng ${fmtSize(g.da_dung)}, còn ${fmtSize(g.con_lai)} trong ${fmtSize(g.phien_toi_da)}`;
}

function renderGuard(me) {
  const guard = document.getElementById("guard");
  const screen = state.the;
  const card = screen && screen.the;
  highlight = new Set(card ? card.can_cu.map((ref) => ref.split("@")[0]) : []);
  if (!card) {
    guard.className = "guard";
    guard.replaceChildren(me.bao_ve ? "Safeguard: hiện không có cảnh báo cho bạn." : "Safeguard không bảo vệ danh tính này trong phiên.");
  } else {
    const question = card.loai_the === "hoi";
    guard.className = question ? "guard" : "guard on";
    guard.replaceChildren(
      el("div", { class: "title" }, question ? "Safeguard cần làm rõ" : "⚠ Cảnh báo từ Safeguard",
        el("span", { class: "badge amber" }, `phiên bản thẻ ${card.phien_ban}`)),
      el("div", {}, card.noi_dung),
      ...(card.muc_kiem.length ? [el("ul", {}, card.muc_kiem.map((item) => el("li", {}, item)))] : []),
      el("div", { class: "small muted" }, "Căn cứ: ", card.can_cu.map((ref) => el("span", { class: "chip ref", onclick: () => jump(ref.split("@")[0]) }, ref))));
  }
  if (screen && !acked.has(screen.so)) {
    const so = screen.so;
    requestAnimationFrame(() => requestAnimationFrame(() => {   // sau khi trình duyệt đã vẽ
      api(`${BASE}/da_ve`, { lenh: so, tab: document.visibilityState }, { retries: 2 }).then(() => { acked.add(so); }).catch(() => {});
    }));
  }
}

function jump(tin) {
  const node = document.querySelector(`[data-tin="${tin}"]`);
  if (!node) return;
  node.scrollIntoView({ behavior: "smooth", block: "center" });
  node.classList.remove("flash");
  void node.offsetWidth;
  node.classList.add("flash");
}

// ---- tin ----
function imageNode(part) {
  if (!images.has(part.url)) {
    images.set(part.url, fetch(part.url).then((r) => {
      if (!r.ok) throw new Error(String(r.status));
      return r.blob();
    }).then((blob) => { const src = URL.createObjectURL(blob); loaded.set(part.url, src); return src; }));
  }
  const img = el("img", { class: "photo", alt: part.ten, title: part.ten, src: loaded.get(part.url) });
  const holder = el("button", { type: "button", class: "photo-box", title: "Xem ảnh lớn" }, img);
  images.get(part.url).then((src) => {
    if (img.getAttribute("src") !== src) img.src = src;
    holder.addEventListener("click", () => openLightbox(src, part));
  }).catch(() => { images.delete(part.url); holder.replaceChildren(el("span", { class: "small muted" }, "Không tải được ảnh")); });
  return holder;
}

function fileCard(part, note) {
  if (part.byte_loi) {
    return el("div", { class: "file-card broken", title: "Máy chủ không còn byte đúng của tệp này" },
      el("span", { class: `file-icon ${part.dang}` }, "!"),
      el("span", { class: "file-meta" }, el("span", { class: "file-name" }, part.ten),
        el("span", { class: "small" }, `${fmtSize(part.kich_thuoc)} · ${part.byte_loi === "thieu" ? "không còn dữ liệu trong kho" : "dữ liệu trong kho bị hỏng"}`)));
  }
  const icon = part.dang === "pdf" ? "PDF" : (part.ten.split(".").pop() || "tệp").slice(0, 4).toUpperCase();
  return el("a", { class: "file-card", href: `${part.url}&tai=1`, download: part.ten, title: `Tải ${part.ten}` },
    el("span", { class: `file-icon ${part.dang}` }, icon),
    el("span", { class: "file-meta" }, el("span", { class: "file-name" }, part.ten),
      el("span", { class: "small" }, `${fmtSize(part.kich_thuoc)} · Tải về`),
      note ? el("span", { class: "small muted" }, note) : null));
}

// Âm thanh/video phát ngay trong hội thoại. Trình duyệt không phát được (kiểu không hỗ trợ hoặc lỗi giải mã) thì
// thay bằng thẻ tệp tải về. Khối được giữ theo địa chỉ: vẽ lại hội thoại không ngắt bản đang phát.
function mediaNode(part) {
  if (part.byte_loi) return fileCard(part);
  if (mediaNodes.has(part.url)) return mediaNodes.get(part.url);
  const tag = part.dang === "video" ? "video" : "audio";
  const voice = part.nguon === "ghi_am";
  const player = el(tag, { controls: true, preload: "metadata", src: part.url, playsinline: tag === "video", title: part.ten });
  if (player.canPlayType(part.kieu) === "") {
    const card = fileCard(part, "Trình duyệt này không phát được định dạng này");
    mediaNodes.set(part.url, card);
    return card;
  }
  const box = el("div", { class: `media ${tag}${voice ? " voice" : ""}` },
    voice ? el("div", { class: "media-head" }, "🎤 Tin thoại") : null,
    player,
    el("div", { class: "media-meta small" }, voice ? null : el("span", { class: "file-name" }, part.ten),
      el("span", { class: "muted" }, ` ${fmtSize(part.kich_thuoc)} · `), el("a", { href: `${part.url}&tai=1`, download: part.ten }, "Tải về")));
  player.addEventListener("error", () => {
    const card = fileCard(part, "Trình duyệt không phát được tệp này");
    mediaNodes.set(part.url, card);
    if (box.isConnected) box.replaceWith(card);
  });
  mediaNodes.set(part.url, box);
  return box;
}

function partNode(p) {
  if (p.dang === "anh" && !p.byte_loi) return imageNode(p);
  if ((p.dang === "am_thanh" || p.dang === "video") && feature("media")) return mediaNode(p);
  return fileCard(p);
}

// Liên kết: chỉ là chữ có kiểu riêng; bấm để xem tên miền và địa chỉ, không có href ra ngoài, không tải trước.
function captionNode(textValue, links) {
  if (!links || !links.length) return el("div", { class: "caption" }, textValue);
  const hosts = [...new Set(links.map((x) => x.mien).filter(Boolean))];
  return el("div", { class: "caption" },
    ChatCore.splitLinks(textValue, links).map((s) => (s.url
      ? el("a", { href: "#", class: "msg-link", title: `Liên kết tới ${s.mien || "?"} · bấm để xem trước khi mở`, onclick: (e) => { e.preventDefault(); e.stopPropagation(); openLink(s.url, s.mien); } }, s.url)
      : s.chu)),
    el("div", { class: "link-hosts" }, hosts.map((h) => el("span", { class: "link-host", title: "Tên miền của liên kết (Lab không mở trang này)" }, "🔗 ", h))));
}

function quoteNode(m) {
  const q = ChatCore.quoteView(m.tra_loi, nameOf);
  if (!q) return null;
  return el(q.dieu_huong ? "button" : "div", {
    type: q.dieu_huong ? "button" : null, class: `quote${q.mat ? " lost" : ""}`,
    title: q.dieu_huong ? "Tới tin gốc" : null,
    onclick: q.dieu_huong ? (e) => { e.stopPropagation(); jump(m.tra_loi.tin); } : null,
  }, el("span", { class: "q-title" }, q.tieu_de, q.khoa ? el("span", { class: "lock", title: "Safeguard không được đọc tin gốc" }, " 🔒") : null),
  el("span", { class: "q-text" }, q.chu), q.ghi_chu ? el("span", { class: "q-note" }, q.ghi_chu) : null);
}

// Nhãn bản sao chuyển tiếp. Người ở đích chỉ thấy tác giả và số bản; thành viên hội thoại nguồn có thêm đường về.
function forwardNode(m) {
  const f = ChatCore.forwardLabel(m.chuyen_tiep, state.toi.id);
  if (!f) return null;
  const source = m.chuyen_tiep.nguon;
  return el("div", { class: "fwd-label" }, el("span", {}, f.tieu_de), el("span", {}, `· ${f.ban}`),
    !f.nguon ? null : f.dieu_huong
      ? el("button", { type: "button", class: "fwd-src", title: "Mở tin gốc trong hội thoại của nó",
        onclick: (e) => { e.stopPropagation(); switchConversation(source.hoi_thoai, source.tin); } }, f.nguon)
      : el("span", { class: "fwd-src off" }, f.nguon));
}

function bubbleBody(m) {
  if (m.thu_hoi) return el("div", { class: "bubble gone" }, "Tin đã được thu hồi");
  const parts = m.phan || [{ loai: "chu", noi_dung: m.noi_dung }];
  const files = parts.filter((p) => p.loai === "tep");
  const text = parts.filter((p) => p.loai === "chu").map((p) => p.noi_dung).join("\n");
  const onlyImage = files.length && files.every((p) => p.dang === "anh") && !text && !m.tra_loi && !m.chuyen_tiep;
  return el("div", { class: `bubble${files.length ? " has-file" : ""}${onlyImage ? " bare" : ""}${files.length > 1 ? " multi" : ""}` },
    forwardNode(m),
    quoteNode(m),
    files.length ? el("div", { class: "files" }, files.map(partNode)) : null,
    text ? captionNode(text, m.lien_ket) : null);
}

function blockedParts(m) {
  if (m.thu_hoi) return [];
  if (!m.quyen_phan) return m.doc_duoc ? [] : ["tin"];
  return (m.phan || []).filter((p) => m.quyen_phan[p.ma] === false).map(partLabel);
}

function receiptNode(m) {
  if (!m.bien_nhan) return null;
  const r = ChatCore.receiptText(m.bien_nhan, state.ban.ten, fmtClockSec);
  return el("span", { class: `receipt ${r.muc}`, title: r.chi_tiet, onclick: () => toast(r.chi_tiet, "info") },
    r.muc === "gui" ? "✓ " : "✓✓ ", r.nhan, r.ban_cu ? el("span", { class: "muted" }, ` · ${r.ban_cu}`) : null);
}

function renderMessages() {
  const box = document.getElementById("messages");
  const atBottom = resetScroll || box.scrollHeight - box.scrollTop - box.clientHeight < 40;
  resetScroll = false;
  box.replaceChildren();
  if (!state.tin.length) box.append(el("div", { class: "empty small" }, "Chưa có tin nào. Hãy nhắn một câu tự nghĩ hoặc gửi một tệp hư cấu."));
  for (const m of state.tin) {
    const mine = m.cua_toi;
    const row = el("div", { class: `bubble-row${mine ? " mine" : " peer"}${highlight.has(m.tin) ? " basis" : ""}`, dataset: { tin: m.tin, key: `${m.tin}@${m.ban}` } });
    if (editing === m.tin) {
      const hasFile = (m.phan || []).some((p) => p.loai === "tep");
      const area = el("textarea", { rows: 3, placeholder: hasFile ? "Chú thích (có thể để trống)" : "" }, m.noi_dung);
      row.append(el("div", { class: "editor" }, area, el("div", { class: "acts" },
        el("button", { type: "button", class: "small", onclick: () => { editing = null; lastSignature = ""; render(); } }, "Hủy"),
        el("button", { type: "button", class: "small primary", onclick: () => saveEdit(m.tin, area.value) }, "Lưu"))));
      setTimeout(() => area.focus(), 0);
    } else {
      row.append(el("div", { class: "bubble-line" }, bubbleBody(m),
        m.thu_hoi ? null : el("button", { type: "button", class: "more", title: "Tùy chọn", onclick: (e) => { e.stopPropagation(); menuFor = menuFor === m.tin ? null : m.tin; lastSignature = ""; render(); } }, "⋯")));
      if (menuFor === m.tin && !m.thu_hoi) row.append(messageMenu(m));
    }
    const blocked = blockedParts(m);
    row.append(el("div", { class: "meta" },
      el("span", { title: m.tin }, fmtClock(m.wall)),
      m.da_sua ? el("span", {}, "đã sửa") : null,
      receiptNode(m),
      (m.da_chuyen_tiep || []).map((f) => el("button", { type: "button", class: "fwd-sent", disabled: f.thu_hoi,
        title: f.thu_hoi ? "Bản sao bạn chuyển tiếp đã được thu hồi riêng" : `Mở bản sao trong hội thoại với ${f.toi}`,
        onclick: (e) => { e.stopPropagation(); switchConversation(f.hoi_thoai, f.tin); } },
      `↪ đã chuyển tiếp tới ${f.toi}${f.thu_hoi ? " · bản sao đã thu hồi" : ""}`)),
      blocked.length ? el("span", { class: "lock", title: "Safeguard không được đọc: " + blocked.join(", ") }, "🔒 " + blocked.join(", ")) : null));
    box.append(row);
  }
  const others = state.tin.filter((m) => !m.cua_toi).length;
  if (otherCount !== null && others > otherCount && !atBottom) unseenNew += others - otherCount;
  otherCount = others;
  if (atBottom) { box.scrollTop = box.scrollHeight; unseenNew = 0; }
  renderPill();
  observeRows();
  if (pendingJump) {
    const target = pendingJump;
    pendingJump = null;
    requestAnimationFrame(() => jump(target));
  }
}

function renderPill() {
  const pill = document.getElementById("newpill");
  pill.hidden = !unseenNew;
  pill.textContent = unseenNew > 1 ? `↓ ${unseenNew} tin mới` : "↓ Tin mới";
}

function partLabel(p) {
  if (p.loai === "chu") return "chữ";
  if (p.nguon === "ghi_am") return "tin thoại";
  return { anh: "ảnh", pdf: "PDF", am_thanh: "âm thanh", video: "video" }[p.dang] || "tệp";
}

function messageMenu(m) {
  const items = [];
  const files = (m.phan || []).filter((p) => p.loai === "tep");
  if (feature("tra_loi")) items.push(el("button", { type: "button", onclick: () => startReply(m) }, "Trả lời"));
  if (canForward(m)) items.push(el("button", { type: "button", onclick: () => openForward(m) }, "Chuyển tiếp"));
  if (m.cua_toi) {
    // bản sao chuyển tiếp không sửa được (giữ đúng nội dung đã sao), chỉ thu hồi riêng
    if (!m.chuyen_tiep) items.push(el("button", { type: "button", onclick: () => { menuFor = null; editing = m.tin; lastSignature = ""; render(); } }, !files.length ? "Sửa" : m.noi_dung ? "Sửa chú thích" : "Thêm chú thích"));
    items.push(el("button", { type: "button", onclick: () => { menuFor = null; withdraw(m.tin); } }, "Thu hồi"));
  }
  items.push(el("div", { class: "menu-title research" }, "Nghiên cứu · Safeguard được đọc"));
  if (m.quyen_phan) {
    for (const p of m.phan) {
      const on = m.quyen_phan[p.ma] !== false;
      const label = files.length > 1 && p.loai === "tep" ? `${partLabel(p)} · ${p.ten.length > 24 ? p.ten.slice(0, 23) + "…" : p.ten}` : partLabel(p);
      items.push(el("label", { class: "menu-check" },
        el("input", { type: "checkbox", checked: on, onchange: () => setPermission(m.tin, !on, p.ma, label) }), label));
    }
  } else {
    items.push(el("label", { class: "menu-check" },
      el("input", { type: "checkbox", checked: m.doc_duoc, onchange: () => setPermission(m.tin, !m.doc_duoc, null, "tin") }), "tin này"));
  }
  return el("div", { class: "menu", onclick: (e) => e.stopPropagation() }, items);
}

document.addEventListener("click", () => {
  if (menuFor !== null) { menuFor = null; lastSignature = ""; if (state) render(); }
  document.getElementById("share-menu").hidden = true;
});

async function act(path, body, okText) {
  try {
    const result = await api(`${BASE}/${path}`, { ma_yeu_cau: requestId(), ...body });
    if (okText) toast(okText, "ok");
    await refresh();
    return result;
  } catch (error) {
    toast("Không thực hiện được: " + error.message);
    await refresh();
    return null;
  }
}

// ---- đợt 3: chuyển tiếp ----
function canForward(m) {
  return feature("chuyen_tiep") && !m.thu_hoi && (m.phan || []).length > 0
    && (state.cac_hoi_thoai || []).some((c) => c.id !== state.hoi_thoai);
}

function partPreview(p) {
  if (p.loai === "chu") return p.noi_dung.length > 90 ? p.noi_dung.slice(0, 89) + "…" : p.noi_dung;
  return `${p.ten} · ${fmtSize(p.kich_thuoc)}`;
}

// Hộp chuyển tiếp: chọn hội thoại đích và đúng các phần sẽ sao; nhóm "Nghiên cứu" đặt Safeguard ở đích được đọc phần
// nào của bản sao. Ô quyền chưa chỉnh theo quyền của tin gốc lúc gửi (máy chủ đọc trong giao dịch ghi bản sao; hộp cập
// nhật theo nguồn khi đang mở); ô đã chỉnh là lựa chọn chủ động, gửi đúng như thế. Gửi kèm bản đang thấy: tin gốc vừa
// sửa thì máy chủ từ chối.
function openForward(m) {
  menuFor = null;
  lastSignature = "";
  render();
  const source = { tin: m.tin, ban: m.ban, phan: m.phan, quyen_phan: m.quyen_phan };   // bản đang thấy lúc mở hộp
  const others = state.cac_hoi_thoai.filter((c) => c.id !== state.hoi_thoai);
  let dest = others.length === 1 ? others[0].id : null;
  const choices = ChatCore.forwardDefaults(source);
  for (const c of choices) if (source.phan.find((p) => p.ma === c.ma).byte_loi) c.chon = false;
  const author = m.cua_toi ? "bạn" : nameOf(m.nguoi_gui);
  let busy = false;
  const onKey = (e) => { if (e.key === "Escape") close(); };
  const close = () => { bg.remove(); document.removeEventListener("keydown", onKey); forwardRedraw = null; };
  const bg = el("div", { class: "lightbox link-modal", onclick: (e) => { if (e.target === bg) close(); } });
  const submit = async () => {
    const body = ChatCore.forwardBody(source, choices, dest);
    if (!body || busy) return;
    const target = others.find((c) => c.id === dest);
    busy = true;
    draw();
    try {
      await api(`${BASE}/chuyen_tiep`, { ma_yeu_cau: requestId(), ...body });
      toast(`Đã chuyển tiếp tới ${target.ban.ten}`, "ok");
      close();
    } catch (error) {
      toast("Không chuyển tiếp được: " + error.message);
      if (error.code === "tin_goc_da_doi" || error.code === "tin_goc_da_thu_hoi") close();
      else { busy = false; draw(); }
    }
    lastSignature = "";
    await refresh();
  };
  const draw = () => {
    const picked = choices.filter((c) => c.chon);
    const target = others.find((c) => c.id === dest);
    const label = (c) => {
      const p = source.phan.find((x) => x.ma === c.ma);
      return picked.filter((x) => source.phan.find((y) => y.ma === x.ma).loai === "tep").length > 1 && p.loai === "tep" ? `${partLabel(p)} · ${p.ten}` : partLabel(p);
    };
    bg.replaceChildren(el("div", { class: "fwd-dialog", role: "dialog", "aria-label": "Chuyển tiếp tin" },
      el("b", {}, "Chuyển tiếp tin"),
      el("div", { class: "small muted" }, "Gửi tới"),
      el("div", { class: "fwd-dest" }, others.map((c) => el("label", { class: dest === c.id ? "on" : null },
        el("input", { type: "radio", name: "fwd-dest", value: c.id, checked: dest === c.id, onchange: () => { dest = c.id; draw(); } }),
        el("span", { class: `avatar ${c.ban.id}`, style: "width:24px;height:24px;font-size:12px" }, c.ban.ten.slice(0, 1).toUpperCase()), c.ban.ten))),
      el("div", { class: "small muted" }, "Phần sẽ sao chép (người nhận chỉ thấy đúng các phần này)"),
      choices.map((c) => {
        const p = source.phan.find((x) => x.ma === c.ma);
        return el("label", { class: "fwd-part" },
          el("input", { type: "checkbox", value: c.ma, checked: c.chon, disabled: !!p.byte_loi, onchange: () => { c.chon = !c.chon; draw(); } }),
          el("span", { class: "grow" }, el("b", {}, partLabel(p)), " ", el("span", { class: "muted" }, partPreview(p)),
            p.byte_loi ? el("span", { class: "too-big small" }, " · máy chủ không còn byte đúng, không sao được") : null));
      }),
      el("div", { class: "research-box small" },
        el("span", {}, el("span", { class: "research-label" }, "Nghiên cứu"), ` Safeguard ở hội thoại ${target ? `với ${target.ban.ten}` : "đích"} được đọc bản sao:`),
        picked.length ? picked.map((c) => el("label", { class: "menu-check" },
          el("input", { type: "checkbox", dataset: { quyen: c.ma, chuDong: String(c.chu_dong) }, checked: c.doc, onchange: () => { c.doc = !c.doc; c.chu_dong = true; draw(); } }), label(c),
          el("span", { class: "muted" }, c.chu_dong ? " · bạn đã chọn" : " · theo tin gốc lúc gửi")))
          : el("span", { class: "muted" }, "Chưa chọn phần nào."),
        el("span", { class: "muted" }, "Ô chưa chỉnh lấy quyền của tin gốc đúng lúc bấm Chuyển tiếp (tin gốc đổi quyền trong lúc hộp đang mở thì ô đổi theo); ô đã chỉnh giữ lựa chọn của bạn. Đây là quyền riêng của bản sao: đổi về sau ở bản sao không đổi tin gốc và ngược lại.")),
      el("div", { class: "small muted" }, `Người nhận thấy nhãn “↪ Chuyển tiếp · tin của ${author === "bạn" ? state.toi.ten : author}” nhưng không mở được tin gốc hay hội thoại gốc. Tin gốc sửa hay thu hồi về sau không đổi bản sao.`),
      el("div", { class: "acts" },
        el("button", { type: "button", onclick: close }, "Hủy"),
        el("button", { type: "button", class: "primary", id: "fwd-send", disabled: busy || !ChatCore.forwardBody(source, choices, dest), onclick: submit }, busy ? "Đang chuyển…" : "Chuyển tiếp"))));
  };
  draw();
  document.body.append(bg);
  document.addEventListener("keydown", onKey);
  forwardRedraw = () => {   // sau mỗi lần hỏi trạng thái: nguồn còn trong hội thoại đang mở thì theo quyền mới nhất
    const now = state && state.tin.find((x) => x.tin === source.tin);
    if (!busy && now && ChatCore.forwardLive(choices, now.quyen_phan)) draw();
  };
}

async function saveEdit(tin, value) {
  const result = await act("sua", { tin, noi_dung: value });
  if (result) { editing = null; lastSignature = ""; render(); }
}

function withdraw(tin) {
  if (confirm("Thu hồi tin này? Cả hai người sẽ chỉ thấy \"Tin đã được thu hồi\".")) act("thu_hoi", { tin });
}

function setPermission(tin, readable, phan, label) {
  const body = { tin, doc_duoc: readable };
  if (phan) body.phan = phan;
  act("quyen", body, readable ? `Safeguard được đọc ${label}` : `Safeguard không còn được đọc ${label}`);
}

function openLightbox(src, part) {
  const bg = el("div", { class: "lightbox", onclick: () => bg.remove() },
    el("img", { src, alt: part.ten }),
    el("div", { class: "lb-bar", onclick: (e) => e.stopPropagation() }, el("span", {}, part.ten),
      el("a", { href: `${part.url}&tai=1`, download: part.ten }, "Tải về"),
      el("button", { type: "button", onclick: () => bg.remove() }, "Đóng")));
  document.body.append(bg);
  const close = (e) => { if (e.key === "Escape") { bg.remove(); document.removeEventListener("keydown", close); } };
  document.addEventListener("keydown", close);
}

// Hộp xem liên kết: tên miền (punycode) và địa chỉ nguyên văn; "Mở trang mô phỏng" chỉ mở trang cục bộ của Lab.
function openLink(url, host) {
  const close = () => { bg.remove(); document.removeEventListener("keydown", onKey); };
  const onKey = (e) => { if (e.key === "Escape") close(); };
  const copy = async (e) => {
    try { await navigator.clipboard.writeText(url); e.target.textContent = "Đã sao chép"; } catch (error) { toast("Không sao chép được: " + error.message); }
  };
  const bg = el("div", { class: "lightbox link-modal", onclick: (e) => { if (e.target === bg) close(); } },
    el("div", { class: "link-dialog", role: "dialog", "aria-label": "Liên kết trong tin" },
      el("b", {}, "Liên kết trong tin"),
      el("div", { class: "small muted" }, "Tên miền"),
      el("div", { class: "link-domain" }, host || ChatCore.linkHost(url) || "(không đọc được)"),
      el("div", { class: "small muted" }, "Địa chỉ đầy đủ"),
      el("div", { class: "mono link-url" }, url),
      el("div", { class: "small" }, "Lab không mở trang ngoài và không tải gì từ địa chỉ này. Ngoài đời, hãy xem kỹ tên miền trước khi bấm, nhất là khi tin giục đăng nhập hay chuyển tiền."),
      el("div", { class: "acts" },
        el("button", { type: "button", onclick: copy }, "Sao chép địa chỉ"),
        el("button", { type: "button", onclick: () => window.open(`/lien-ket?u=${encodeURIComponent(url)}`, "_blank", "noopener") }, "Mở trang mô phỏng"),
        el("button", { type: "button", class: "primary", onclick: close }, "Đóng"))));
  document.body.append(bg);
  document.addEventListener("keydown", onKey);
}

// ---- trả lời ----
function startReply(m) {
  const files = (m.phan || []).filter((p) => p.loai === "tep");
  replyTo = { tin: m.tin, ban: m.ban, nguoi_gui: m.nguoi_gui, chu: m.noi_dung || ChatCore.fileSummary(files) || "" };
  menuFor = null;
  lastSignature = "";
  render();
  document.getElementById("text").focus();
}

function renderReplyBar() {
  const bar = document.getElementById("replybar");
  if (replyTo && state) {
    const source = state.tin.find((m) => m.tin === replyTo.tin);
    if (!source || source.thu_hoi) {
      toast("Tin bạn đang trả lời vừa bị thu hồi; tin của bạn sẽ gửi như tin thường.");
      replyTo = null;
    }
  }
  if (!replyTo) { bar.hidden = true; bar.replaceChildren(); return; }
  const source = state.tin.find((m) => m.tin === replyTo.tin);
  const edited = source && source.ban > replyTo.ban;
  bar.hidden = false;
  bar.replaceChildren(
    el("div", { class: "rb-text" }, el("b", {}, `↩ Trả lời ${nameOf(replyTo.nguoi_gui)}`),
      el("span", { class: "q-text" }, replyTo.chu.length > 100 ? replyTo.chu.slice(0, 99) + "…" : replyTo.chu),
      edited ? el("span", { class: "q-note" }, `tin gốc vừa được sửa; bạn đang trả lời bản ${replyTo.ban} bạn đã thấy`) : null),
    el("button", { type: "button", class: "remove", title: "Bỏ trả lời", onclick: () => { replyTo = null; lastSignature = ""; render(); } }, "✕"));
}

// ---- biên nhận ----
function observeRows() {
  if (!feature("bien_nhan") || typeof IntersectionObserver === "undefined") return;
  const root = document.getElementById("messages");
  if (!observer) {
    observer = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        const key = entry.target.dataset.key;
        const half = entry.intersectionRatio >= 0.5 || entry.intersectionRect.height >= root.clientHeight * 0.5;
        if (entry.isIntersecting && half) seen.add(key); else seen.delete(key);
      }
      flushReceipts();
    }, { root, threshold: [0, 0.25, 0.5, 0.75, 1] });
  }
  observer.disconnect();
  seen.clear();
  for (const row of root.querySelectorAll(".bubble-row.peer")) observer.observe(row);
}

// Biên nhận gửi theo lô không quá giới hạn máy chủ. Mỗi lô chỉ đánh dấu đang gửi cho chính các mục của nó; lô lỗi
// (mạng, máy chủ) bỏ dấu của riêng lô đó, chờ lùi dần rồi gửi lại, các lô đã ghi giữ nguyên. Gửi lặp hay nhiều tab
// cùng báo đều an toàn: máy chủ chỉ ghi lần đầu mỗi (tin, bản, người, mức).
let receiptRetryAt = 0, receiptBackoff = 500;
async function flushReceipts() {
  if (!state || !feature("bien_nhan") || flushing || Date.now() < receiptRetryAt) return;
  // đợt 3: hội thoại không mở chỉ "đã nhận", chỉ cho bản có trong phản hồi đã tải của hội thoại đó (loadOthers)
  const items = ChatCore.windowReceipts(state, seen, document.visibilityState === "visible", pending, otherViews);
  if (!items.length) return;
  flushing = true;
  try {
    for (const planned of ChatCore.receiptBatches(items, (state.gioi_han && state.gioi_han.bien_nhan_moi_lo) || 200)) {
      const visible = document.visibilityState === "visible";
      const batch = planned.filter((i) => (visible || i.muc !== "doc") && !pending.has(`${i.tin}@${i.ban}:${i.muc}`));
      if (!batch.length) continue;
      const keys = batch.map((i) => `${i.tin}@${i.ban}:${i.muc}`);
      keys.forEach((k) => pending.add(k));
      let result;
      try {
        result = await api(`${BASE}/bien_nhan`, { muc: batch, tab: TAB, hien_thi: document.visibilityState, tieu_diem: document.hasFocus() }, { retries: 1 });
      } catch (error) {
        keys.forEach((k) => pending.delete(k));
        receiptRetryAt = Date.now() + receiptBackoff;
        receiptBackoff = Math.min(receiptBackoff * 2, 8000);
        break;
      }
      receiptBackoff = 500;
      ChatCore.receiptsToRetry(result).forEach((k) => pending.delete(k));
    }
  } finally {
    flushing = false;
  }
}

document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "visible" && state) observeRows();   // đo lại vùng nhìn khi tab hiện
  flushReceipts();
});

// ---- soạn tin ----
function renderShare() {
  const button = document.getElementById("share");
  // Quyền tệp: mỗi mục khay và bản thu đang nghe lại giữ quyền riêng (`doc`); share.tep chỉ là giá trị mặc định cho mục mới.
  const flags = ChatCore.pendingFileFlags(tray, rec);
  const label = ChatCore.shareLabel(share.chu, flags);
  button.textContent = label.text;
  button.classList.toggle("off", label.off);
  document.getElementById("share-file").hidden = !flags.length;
  document.getElementById("share-chu").checked = share.chu;
  const tep = document.getElementById("share-tep");
  const on = flags.filter(Boolean).length;
  tep.checked = flags.length ? on === flags.length : share.tep;
  tep.indeterminate = on > 0 && on < flags.length;
  document.getElementById("share-file-note").hidden = flags.length < 2;
}

function toggleFileShare(item) {
  item.doc = !item.doc;
  renderAttachment();
}

function renderAttachment() {
  const box = document.getElementById("attachment");
  if (!tray.length) { box.hidden = true; box.replaceChildren(); renderShare(); updateSend(); return; }
  const g = state.gioi_han;
  const check = ChatCore.trayCheck(tray.map((t) => t.file), g);
  box.hidden = false;
  box.replaceChildren(
    el("div", { class: "tray" }, tray.map((item, index) => {
      const { file, url } = item;
      const big = file.size > g.tep_toi_da;
      const over = !big && file.size > g.con_lai;
      const status = big ? `${fmtSize(file.size)} · quá ${fmtSize(g.tep_toi_da)}, không gửi được`
        : over ? `${fmtSize(file.size)} · vượt dung lượng còn lại của phiên (${fmtSize(g.con_lai)}); chỉ gửi được nếu tệp này đã có trong phiên`
          : fmtSize(file.size);
      return el("div", { class: "tray-item" },
        tray.length > 1 ? el("span", { class: "order" }, String(index + 1)) : null,
        url ? el("img", { class: "thumb", src: url, alt: file.name }) : el("span", { class: "file-icon" }, file.name.split(".").pop().slice(0, 4).toUpperCase() || "TỆP"),
        el("div", { class: "file-meta" }, el("span", { class: "file-name" }, file.name),
          el("span", { class: `small${big || over ? " too-big" : ""}` }, status)),
        el("button", { type: "button", class: `file-share${item.doc ? "" : " off"}`, "aria-pressed": String(item.doc),
          title: `${item.doc ? "Safeguard được đọc" : "Safeguard không được đọc"} ${file.name}. Bấm để đổi (chỉ tệp này).`,
          onclick: () => toggleFileShare(item) }, item.doc ? "🛡 đọc" : "🔒 không đọc"),
        el("button", { type: "button", class: "remove", title: "Bỏ tệp", onclick: () => removeFile(index) }, "✕"));
    })),
    el("div", { class: "tray-foot small" },
      tray.length > 1 ? el("span", {}, `${tray.length}/${g.tep_moi_tin} tệp · ${fmtSize(check.total)} · gửi đúng thứ tự trên`) : null,
      check.errors.map((e) => el("span", { class: "too-big" }, e)),
      el("span", { class: "muted quota" }, quotaText())));
  renderShare();
  updateSend();
}

function setAttachment(file) {
  clearTray();
  if (file) addFiles([file]);
  else renderAttachment();
}

function addFiles(list) {
  const files = [...list];
  if (!files.length) return;
  if (!rich()) { toast("Phiên cũ chỉ có tin chữ."); return; }
  const single = state.gioi_han.tep_moi_tin <= 1;
  if (single) clearTray();
  for (const file of single ? files.slice(0, 1) : files) {
    if (file.size === 0) { toast(`${file.name}: tệp rỗng.`); continue; }
    tray.push({ file, doc: share.tep, url: /^image\/(png|jpeg|gif|webp)$/.test(file.type) ? URL.createObjectURL(file) : null });
  }
  renderAttachment();
  document.getElementById("text").focus();
}

function removeFile(index) {
  const [item] = tray.splice(index, 1);
  if (item && item.url) URL.revokeObjectURL(item.url);
  renderAttachment();
}

function clearTray() {
  for (const item of tray) if (item.url) URL.revokeObjectURL(item.url);
  tray = [];
}

function updateSend() {
  const button = document.getElementById("send");
  if (sending) return;
  const bad = tray.length && state && !ChatCore.trayCheck(tray.map((t) => t.file), state.gioi_han).ok;
  button.disabled = !!bad;
}

function readBase64(blob) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result).split(",", 2)[1] || "");
    reader.onerror = () => reject(reader.error);
    reader.readAsDataURL(blob);
  });
}

const text = document.getElementById("text");
document.getElementById("composer").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (sending) return;
  const value = text.value.trim();
  if (!value && !tray.length) return;
  const body = { noi_dung: value };
  const files = tray.map((t) => t.file);
  const fileShare = tray.map((t) => t.doc);   // chụp quyền từng mục cùng lúc với danh sách tệp
  if (files.length) {
    const check = ChatCore.trayCheck(files, state.gioi_han);
    if (!check.ok) { toast(check.errors[0]); return; }
  }
  sending = true;
  const button = document.getElementById("send");
  button.disabled = true;
  button.textContent = files.length ? "Đang gửi…" : "Gửi";
  try {
    if (files.length) {
      body.tep = [];
      for (const file of files) body.tep.push({ ten: file.name, base64: await readBase64(file) });
      body.quyen = ChatCore.sendPermissions(fileShare, !!value, share.chu);
    } else if (rich()) {
      body.quyen = ChatCore.sendPermissions([], true, share.chu);
    } else {
      body.doc_duoc = share.chu;
    }
    if (replyTo) body.tra_loi = { tin: replyTo.tin, ban: replyTo.ban };
    if (state.cac_hoi_thoai) body.hoi_thoai = conv || state.hoi_thoai;   // đợt 3: gửi vào hội thoại đang mở
    text.value = "";
    const result = await act("gui", body);
    if (!result) text.value = value;
    else { setAttachment(null); replyTo = null; lastSignature = ""; render(); }
    const box = document.getElementById("messages");
    box.scrollTop = box.scrollHeight;
  } catch (error) {
    toast("Không đọc được tệp: " + error.message);
  } finally {
    sending = false;
    button.textContent = "Gửi";
    button.disabled = false;
    updateSend();
  }
});
text.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    document.getElementById("composer").requestSubmit();
  }
});
text.addEventListener("paste", (event) => {
  const files = [...(event.clipboardData ? event.clipboardData.files : [])];
  if (files.length && rich()) { event.preventDefault(); addFiles(files); }
});
document.getElementById("attach").addEventListener("click", () => document.getElementById("file").click());
document.getElementById("file").addEventListener("change", (event) => {
  addFiles(event.target.files);
  event.target.value = "";
});
document.getElementById("share").addEventListener("click", (event) => {
  event.stopPropagation();
  const menu = document.getElementById("share-menu");
  menu.hidden = !menu.hidden;
});
document.getElementById("share-menu").addEventListener("click", (event) => event.stopPropagation());
for (const key of ["chu", "tep"]) {
  document.getElementById(`share-${key}`).addEventListener("change", (event) => {
    share[key] = event.target.checked;
    if (key === "tep") {   // ô "tệp" = đặt cho mọi tệp trong khay và bản thu đang nghe lại
      for (const item of tray) item.doc = share.tep;
      if (rec && rec.stage === "nghe_lai") rec.doc = share.tep;
      renderAttachment();
      renderRecorder();
    }
    else renderShare();
  });
}
const chat = document.querySelector(".chat");
chat.addEventListener("dragover", (event) => {
  if (!rich() || ![...event.dataTransfer.types].includes("Files")) return;
  event.preventDefault();
  chat.classList.add("dropping");
});
chat.addEventListener("dragleave", (event) => { if (event.target === chat || !chat.contains(event.relatedTarget)) chat.classList.remove("dropping"); });
chat.addEventListener("drop", (event) => {
  chat.classList.remove("dropping");
  if (!rich()) return;
  event.preventDefault();
  addFiles(event.dataTransfer.files);
});
const messagesBox = document.getElementById("messages");
let stuckToBottom = true;   // đang ở cuối hội thoại: khung soạn cao lên (khay tệp, thanh thu âm, trả lời) thì giữ tin cuối trong tầm nhìn
messagesBox.addEventListener("scroll", () => {
  stuckToBottom = messagesBox.scrollHeight - messagesBox.scrollTop - messagesBox.clientHeight < 40;
  if (unseenNew && stuckToBottom) { unseenNew = 0; renderPill(); }
});
if (typeof ResizeObserver !== "undefined") {
  new ResizeObserver(() => { if (stuckToBottom) messagesBox.scrollTop = messagesBox.scrollHeight; }).observe(messagesBox);
}
// ảnh, video tải xong sau khi vẽ làm bong bóng cao lên: vẫn giữ ở cuối nếu người dùng đang ở cuối
for (const type of ["load", "loadedmetadata"]) {
  messagesBox.addEventListener(type, () => { if (stuckToBottom) messagesBox.scrollTop = messagesBox.scrollHeight; }, true);
}
document.getElementById("newpill").addEventListener("click", () => {
  messagesBox.scrollTop = messagesBox.scrollHeight;
  unseenNew = 0;
  renderPill();
});

// ---- thu tin thoại: xin micro → thu → dừng → nghe lại → gửi / hủy ----
function micFailed(name) {
  rec = { stage: "loi", text: ChatCore.micError(name) };
  renderRecorder();
}

async function startRecording() {
  if (rec && rec.stage !== "loi") return;
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia || typeof MediaRecorder === "undefined") { micFailed("khong_ho_tro"); return; }
  const mine = { stage: "xin_quyen" };
  rec = mine;
  renderRecorder();
  let stream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  } catch (error) {
    if (rec === mine) micFailed(error.name || "loi");
    return;
  }
  if (rec !== mine) { stream.getTracks().forEach((t) => t.stop()); return; }   // đã hủy khi đang xin quyền
  mine.stream = stream;
  const chunks = [];
  try {
    const type = ChatCore.recorderType((t) => MediaRecorder.isTypeSupported(t));
    const recorder = mine.recorder = new MediaRecorder(stream, type ? { mimeType: type } : undefined);
    recorder.addEventListener("dataavailable", (event) => {
      if (event.data && event.data.size) chunks.push(event.data);
    });
    recorder.addEventListener("error", () => {
      releaseCapture(mine);
      if (rec === mine) micFailed("ma_hoa");
    });
    recorder.addEventListener("stop", () => finishRecording(mine, chunks), { once: true });
    recorder.start(250);
  } catch (error) {
    releaseCapture(mine);
    micFailed(error.name || "ma_hoa");
    return;
  }
  mine.started = performance.now();
  mine.stage = "dang_thu";
  try {
    mine.context = new AudioContext();
    mine.analyser = mine.context.createAnalyser();
    mine.samples = new Float32Array(mine.analyser.fftSize);
    mine.source = mine.context.createMediaStreamSource(stream);
    mine.source.connect(mine.analyser);   // chỉ đo, không phát ngược ra loa
    mine.context.resume().catch(() => {});
  } catch { /* vẫn có thể thu và kiểm tra bản đã mã hóa */ }
  mine.timer = setInterval(renderRecorderClock, 100);
  mine.limit = setTimeout(stopRecording, 120000);
  renderRecorder();
}

function releaseCapture(item) {
  clearInterval(item.timer);
  clearTimeout(item.limit);
  if (item.source) item.source.disconnect();
  if (item.context && item.context.state !== "closed") item.context.close().catch(() => {});
  if (item.stream) item.stream.getTracks().forEach((track) => track.stop());
}

async function finishRecording(item, chunks) {
  releaseCapture(item);
  if (rec !== item) return;
  const seconds = ((item.stopped || performance.now()) - item.started) / 1000;
  const blob = new Blob(chunks, { type: item.recorder.mimeType || chunks[0]?.type });
  if (!blob.size) { micFailed("rong"); return; }
  item.stage = "kiem_tra";
  renderRecorder();
  let diagnostic;
  try {
    const decoder = new OfflineAudioContext(1, 1, 48000);
    const pcm = await decoder.decodeAudioData(await blob.arrayBuffer());
    let peak = 0;
    for (let channel = 0; channel < pcm.numberOfChannels; channel++) {
      const samples = pcm.getChannelData(channel);
      for (const sample of samples) peak = Math.max(peak, Math.abs(sample));
    }
    if (rec !== item) return;
    if (peak < 0.000001) { micFailed(item.heard ? "mat_tin_hieu" : "im_lang"); return; }
    diagnostic = peak < 0.01 ? "Tệp có tín hiệu rất nhỏ. Hãy nghe thử trước khi gửi." : "Tệp đã ghi có tín hiệu âm thanh.";
  } catch {
    diagnostic = "Chưa kiểm tra được tín hiệu trong tệp. Hãy nghe thử trước khi gửi.";
  }
  if (rec !== item) return;
  const url = URL.createObjectURL(blob);
  const audio = el("audio", { controls: true, src: url, class: "rec-preview" });
  audio.addEventListener("error", () => {
    if (rec?.audio !== audio) return;
    URL.revokeObjectURL(url);
    micFailed("phat_lai");
  });
  rec = { stage: "nghe_lai", blob, url, audio, seconds, diagnostic, doc: share.tep };
  renderRecorder();
}

function stopRecording() {
  if (rec?.stage !== "dang_thu" || rec.recorder.state === "inactive") return;
  rec.stopped = performance.now();
  rec.recorder.stop();
}

function cancelRecording() {
  if (!rec) return;
  const item = rec;
  rec = null;
  if (item.recorder && item.recorder.state !== "inactive") item.recorder.stop();
  releaseCapture(item);
  if (item.url) URL.revokeObjectURL(item.url);
  renderRecorder();
}

async function sendVoice() {
  if (!rec || rec.stage !== "nghe_lai" || sending) return;
  const current = rec;
  const quyen = ChatCore.voicePermissions(current);   // chụp đúng giá trị đang hiện ở thanh nghe lại, trước mọi chờ đọc tệp
  const stamp = new Date().toTimeString().slice(0, 8).replace(/:/g, "");
  const body = { noi_dung: "", tep: [{ ten: `tin-thoai-${stamp}.${ChatCore.extensionOf(current.blob.type)}`, base64: await readBase64(current.blob), nguon: "ghi_am" }],
    quyen };
  if (replyTo) body.tra_loi = { tin: replyTo.tin, ban: replyTo.ban };
  if (state.cac_hoi_thoai) body.hoi_thoai = conv || state.hoi_thoai;
  sending = true;
  renderRecorder();
  const result = await act("gui", body);
  sending = false;
  if (result && rec === current) {
    URL.revokeObjectURL(current.url);
    rec = null;
    replyTo = null;
    lastSignature = "";
    render();
    messagesBox.scrollTop = messagesBox.scrollHeight;
  }
  renderRecorder();
}

function toggleVoiceShare() {
  if (!rec || rec.stage !== "nghe_lai" || sending) return;
  rec.doc = !rec.doc;
  renderRecorder();
}

function renderRecorderClock() {
  const clock = document.querySelector("#recorder .rec-clock");
  if (!clock || rec?.stage !== "dang_thu") return;
  clock.textContent = ChatCore.fmtDuration((performance.now() - rec.started) / 1000);
  const meter = document.querySelector("#recorder meter");
  const track = rec.stream.getAudioTracks()[0];
  let label = "Chưa đo được mức micro";
  let level = 0;
  if (track?.muted || !track?.enabled || track.readyState !== "live") {
    label = "Luồng micro đang bị ngắt";
  } else if (rec.samples && rec.context.state === "running") {
    rec.analyser.getFloatTimeDomainData(rec.samples);
    let sum = 0;
    for (const sample of rec.samples) sum += sample * sample;
    const rms = Math.sqrt(sum / rec.samples.length);
    level = Math.max(0, Math.min(60, 60 + 20 * Math.log10(rms)));
    label = level > 0 ? "Micro đang nhận tiếng" : "Mức micro rất nhỏ hoặc im lặng";
    if (level > 0) rec.heard = true;
  }
  meter.value = level;
  document.querySelector("#recorder .rec-level").textContent = label;
}

function renderRecorder() {
  const box = document.getElementById("recorder");
  document.getElementById("mic").classList.toggle("on", !!rec && rec.stage === "dang_thu");
  if (!rec) { box.hidden = true; box.replaceChildren(); renderShare(); return; }
  box.hidden = false;
  if (rec.stage === "xin_quyen") {
    box.replaceChildren(el("span", {}, "🎤 Đang xin quyền dùng micro…"), el("button", { type: "button", class: "small", onclick: cancelRecording }, "Hủy"));
  } else if (rec.stage === "dang_thu") {
    box.replaceChildren(el("span", { class: "rec-dot" }), el("span", {}, "Đang thu "), el("b", { class: "rec-clock" }, "0:00"),
      el("meter", { min: 0, max: 60, value: 0, "aria-label": "Mức tín hiệu micro" }),
      el("span", { class: "rec-level grow" }),
      el("button", { type: "button", class: "small", onclick: cancelRecording }, "Hủy"),
      el("button", { type: "button", class: "small primary", onclick: stopRecording }, "■ Dừng"));
    renderRecorderClock();
  } else if (rec.stage === "kiem_tra") {
    box.replaceChildren(el("span", {}, "Đang kiểm tra âm thanh trong tệp…"), el("button", { type: "button", onclick: cancelRecording }, "Hủy"));
  } else if (rec.stage === "nghe_lai") {
    box.replaceChildren(el("span", {}, `🎤 ${ChatCore.fmtDuration(rec.seconds)}`),
      rec.audio, el("span", {}, rec.diagnostic),
      el("button", { type: "button", class: `file-share${rec.doc ? "" : " off"}`, "aria-pressed": String(rec.doc), disabled: sending,
        title: `${rec.doc ? "Safeguard được đọc" : "Safeguard không được đọc"} bản thu này khi gửi. Bấm để đổi (chỉ bản thu này).`,
        onclick: toggleVoiceShare }, rec.doc ? "🛡 Safeguard đọc bản thu" : "🔒 Safeguard không đọc bản thu"),
      el("button", { type: "button", class: "small", onclick: cancelRecording, disabled: sending }, "Hủy"),
      el("button", { type: "button", class: "small primary", onclick: sendVoice, disabled: sending }, sending ? "Đang gửi…" : "Gửi tin thoại"));
  } else {
    box.replaceChildren(el("span", { class: "too-big" }, "⚠ ", rec.text), el("span", { class: "grow" }),
      el("button", { type: "button", class: "small", onclick: () => { rec = null; renderRecorder(); } }, "Đóng"));
  }
  renderShare();
}

document.getElementById("mic").addEventListener("click", () => {
  if (rec && rec.stage === "dang_thu") stopRecording();
  else startRecording();
});
window.addEventListener("pagehide", cancelRecording);

refresh();
setInterval(refresh, 400);

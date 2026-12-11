"use strict";

const TOKEN = location.pathname.split("/").filter(Boolean)[1];
const BASE = `/api/chat/${TOKEN}`;
let state = null;
let editing = null;          // mã tin đang sửa
let menuFor = null;          // mã tin đang mở menu ⋯
let lastSignature = "";
let ackedFor = null;         // lệnh đã xác nhận vẽ
let highlight = new Set();
let attached = null;         // {file, url} tệp chờ gửi
let sending = false;
const share = { chu: true, tep: true };   // Safeguard được đọc phần nào của tin sắp gửi
const images = new Map();    // url tải -> Promise<blob URL>: mỗi ảnh chỉ tải một lần trong tab
const loaded = new Map();    // url tải -> blob URL đã có (vẽ lại không nhấp nháy)

const rich = () => state && state.dinh_dang === "lab-messaging/1";

function fmtSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(bytes < 10240 ? 1 : 0)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

function fmtClock(ns) {
  if (!ns) return "";
  return new Date(Number(ns) / 1e6).toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit", hour12: false });
}

async function refresh() {
  let next;
  try {
    next = await api(`${BASE}/trang_thai`, undefined, { retries: 0 });
  } catch (error) {
    document.getElementById("clock").textContent = "mất kết nối máy chủ…";
    return;
  }
  state = next;
  document.getElementById("clock").textContent = `nhịp ${state.nhip}`;
  const signature = JSON.stringify([state.tin, state.the, editing, menuFor, state.gioi_han]);
  if (signature !== lastSignature) {
    lastSignature = signature;
    if (editing !== null && document.querySelector(".editor")) renderGuard(state.toi);   // giữ chữ đang sửa
    else render();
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
  document.getElementById("peer").textContent = `Đang nhắn với ${peer.ten} · ${state.ten_phien}`;
  document.getElementById("attach").hidden = !rich();
  document.getElementById("attach").title = rich() ? `Đính kèm ảnh hoặc tệp: ${quotaText()}` : "Phiên cũ chỉ có tin chữ";
  document.getElementById("hint").textContent = rich()
    ? "Enter để gửi · Shift+Enter xuống dòng · kéo thả hoặc dán ảnh vào đây" : "Enter để gửi · Shift+Enter xuống dòng · phiên cũ chỉ có tin chữ";
  renderAttachment();
  renderGuard(me);
  renderMessages();
}

// Hạn mức hiện trước khi gửi: mỗi tệp và dung lượng tệp còn lại của phiên (tệp đã có trong phiên không tính lại).
function quotaText() {
  const g = state.gioi_han;
  return `tối đa ${fmtSize(g.tep_toi_da)} mỗi tệp · phiên đã dùng ${fmtSize(g.da_dung)}, còn ${fmtSize(g.con_lai)} trong ${fmtSize(g.phien_toi_da)}`;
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
    guard.className = "guard on";
    guard.replaceChildren(
      el("div", { class: "title" }, "⚠ Cảnh báo từ Safeguard", el("span", { class: "badge amber" }, `phiên bản thẻ ${card.phien_ban}`)),
      el("div", {}, card.noi_dung),
      card.muc_kiem.length ? el("ul", {}, card.muc_kiem.map((item) => el("li", {}, item))) : null,
      el("div", { class: "small muted" }, "Căn cứ: ", card.can_cu.map((ref) => el("span", { class: "chip ref", onclick: () => jump(ref.split("@")[0]) }, ref))));
  }
  if (screen && screen.so !== ackedFor) {
    const so = screen.so;
    requestAnimationFrame(() => requestAnimationFrame(() => {   // sau khi trình duyệt đã vẽ
      api(`${BASE}/da_ve`, { lenh: so, tab: document.visibilityState }, { retries: 2 }).then(() => { ackedFor = so; }).catch(() => {});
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

function fileCard(part) {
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
      el("span", { class: "small" }, `${fmtSize(part.kich_thuoc)} · Tải về`)));
}

function bubbleBody(m) {
  if (m.thu_hoi) return el("div", { class: "bubble gone" }, "Tin đã được thu hồi");
  const parts = m.phan || [{ loai: "chu", noi_dung: m.noi_dung }];
  const files = parts.filter((p) => p.loai === "tep");
  const text = parts.filter((p) => p.loai === "chu").map((p) => p.noi_dung).join("\n");
  const onlyImage = files.length && files.every((p) => p.dang === "anh") && !text;
  return el("div", { class: `bubble${files.length ? " has-file" : ""}${onlyImage ? " bare" : ""}` },
    files.map((p) => (p.dang === "anh" && !p.byte_loi ? imageNode(p) : fileCard(p))),
    text ? el("div", { class: "caption" }, text) : null);
}

function blockedParts(m) {
  if (m.thu_hoi) return [];
  if (!m.quyen_phan) return m.doc_duoc ? [] : ["tin"];
  return (m.phan || []).filter((p) => m.quyen_phan[p.ma] === false).map(partLabel);
}

function renderMessages() {
  const box = document.getElementById("messages");
  const atBottom = box.scrollHeight - box.scrollTop - box.clientHeight < 40;
  box.replaceChildren();
  if (!state.tin.length) box.append(el("div", { class: "empty small" }, "Chưa có tin nào. Hãy nhắn một câu tự nghĩ hoặc gửi một tệp hư cấu."));
  for (const m of state.tin) {
    const mine = m.cua_toi;
    const row = el("div", { class: `bubble-row${mine ? " mine" : ""}${highlight.has(m.tin) ? " basis" : ""}`, dataset: { tin: m.tin } });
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
      blocked.length ? el("span", { class: "lock", title: "Safeguard không được đọc: " + blocked.join(", ") }, "🔒 " + blocked.join(", ")) : null));
    box.append(row);
  }
  if (atBottom) box.scrollTop = box.scrollHeight;
}

function partLabel(p) {
  return p.loai === "chu" ? "chữ" : p.dang === "anh" ? "ảnh" : p.dang === "pdf" ? "PDF" : "tệp";
}

function messageMenu(m) {
  const items = [];
  if (m.cua_toi) {
    items.push(el("button", { type: "button", onclick: () => { menuFor = null; editing = m.tin; lastSignature = ""; render(); } }, !(m.phan || []).some((p) => p.loai === "tep") ? "Sửa" : m.noi_dung ? "Sửa chú thích" : "Thêm chú thích"));
    items.push(el("button", { type: "button", onclick: () => { menuFor = null; withdraw(m.tin); } }, "Thu hồi"));
  }
  items.push(el("div", { class: "menu-title" }, "Safeguard được đọc"));
  if (m.quyen_phan) {
    for (const p of m.phan) {
      const on = m.quyen_phan[p.ma] !== false;
      items.push(el("label", { class: "menu-check" },
        el("input", { type: "checkbox", checked: on, onchange: () => setPermission(m.tin, !on, p.ma, partLabel(p)) }), partLabel(p)));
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

async function saveEdit(tin, text) {
  const result = await act("sua", { tin, noi_dung: text });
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

// ---- soạn tin ----
function renderShare() {
  const button = document.getElementById("share");
  const parts = attached ? ["chu", "tep"] : ["chu"];
  const off = parts.filter((k) => !share[k]);
  button.textContent = off.length === 0 ? "🛡 Safeguard đọc" : off.length === parts.length ? "🔒 Safeguard không đọc" : `🛡 Safeguard đọc ${share.chu ? "chữ" : "tệp"}`;
  button.classList.toggle("off", off.length > 0);
  document.getElementById("share-file").hidden = !attached;
  document.getElementById("share-chu").checked = share.chu;
  document.getElementById("share-tep").checked = share.tep;
}

function renderAttachment() {
  const box = document.getElementById("attachment");
  if (!attached) { box.hidden = true; box.replaceChildren(); renderShare(); return; }
  const { file, url } = attached;
  const g = state.gioi_han;
  const big = file.size > g.tep_toi_da;
  const over = !big && file.size > g.con_lai;
  const status = big ? `${fmtSize(file.size)} · quá ${fmtSize(g.tep_toi_da)}, không gửi được`
    : over ? `${fmtSize(file.size)} · vượt dung lượng còn lại của phiên (${fmtSize(g.con_lai)}); chỉ gửi được nếu tệp này đã có trong phiên`
      : fmtSize(file.size);
  box.hidden = false;
  box.replaceChildren(
    url ? el("img", { class: "thumb", src: url, alt: file.name }) : el("span", { class: "file-icon" }, file.name.split(".").pop().slice(0, 4).toUpperCase() || "TỆP"),
    el("div", { class: "file-meta" }, el("span", { class: "file-name" }, file.name),
      el("span", { class: `small${big || over ? " too-big" : ""}` }, status),
      el("span", { class: "small muted quota" }, quotaText())),
    el("button", { type: "button", class: "remove", title: "Bỏ tệp", onclick: () => setAttachment(null) }, "✕"));
  renderShare();
}

function setAttachment(file) {
  if (attached && attached.url) URL.revokeObjectURL(attached.url);
  attached = null;
  if (file) {
    if (!rich()) { toast("Phiên cũ chỉ có tin chữ."); return; }
    if (file.size === 0) { toast("Tệp rỗng."); return; }
    attached = { file, url: /^image\/(png|jpeg|gif|webp)$/.test(file.type) ? URL.createObjectURL(file) : null };
  }
  renderAttachment();
  document.getElementById("text").focus();
}

function readBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result).split(",", 2)[1] || "");
    reader.onerror = () => reject(reader.error);
    reader.readAsDataURL(file);
  });
}

const text = document.getElementById("text");
document.getElementById("composer").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (sending) return;
  const value = text.value.trim();
  if (!value && !attached) return;
  const body = { noi_dung: value };
  const file = attached && attached.file;
  if (file && file.size > state.gioi_han.tep_toi_da) { toast(`Tệp quá ${fmtSize(state.gioi_han.tep_toi_da)}.`); return; }
  sending = true;
  const button = document.getElementById("send");
  button.disabled = true;
  button.textContent = file ? "Đang gửi…" : "Gửi";
  try {
    if (file) {
      body.tep = [{ ten: file.name, base64: await readBase64(file) }];
      body.quyen = { f1: share.tep };
      if (value) body.quyen.c1 = share.chu;
    } else if (rich()) {
      body.quyen = { c1: share.chu };
    } else {
      body.doc_duoc = share.chu;
    }
    text.value = "";
    const result = await act("gui", body);
    if (!result) text.value = value;
    else setAttachment(null);
    const box = document.getElementById("messages");
    box.scrollTop = box.scrollHeight;
  } catch (error) {
    toast("Không đọc được tệp: " + error.message);
  } finally {
    sending = false;
    button.disabled = false;
    button.textContent = "Gửi";
  }
});
text.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    document.getElementById("composer").requestSubmit();
  }
});
text.addEventListener("paste", (event) => {
  const file = [...(event.clipboardData ? event.clipboardData.files : [])][0];
  if (file && rich()) { event.preventDefault(); setAttachment(file); }
});
document.getElementById("attach").addEventListener("click", () => document.getElementById("file").click());
document.getElementById("file").addEventListener("change", (event) => {
  setAttachment(event.target.files[0] || null);
  event.target.value = "";
});
document.getElementById("share").addEventListener("click", (event) => {
  event.stopPropagation();
  const menu = document.getElementById("share-menu");
  menu.hidden = !menu.hidden;
});
document.getElementById("share-menu").addEventListener("click", (event) => event.stopPropagation());
for (const key of ["chu", "tep"]) {
  document.getElementById(`share-${key}`).addEventListener("change", (event) => { share[key] = event.target.checked; renderShare(); });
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
  setAttachment(event.dataTransfer.files[0] || null);
});

refresh();
setInterval(refresh, 400);

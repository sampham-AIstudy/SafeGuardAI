"use strict";

const TOKEN = location.pathname.split("/").filter(Boolean)[1];
const BASE = `/api/chat/${TOKEN}`;
let state = null;
let editing = null;          // mã tin đang sửa
let lastSignature = "";
let ackedFor = null;         // lệnh đã xác nhận vẽ
let highlight = new Set();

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
  const signature = JSON.stringify([state.tin, state.the, editing]);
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
  renderGuard(me);
  renderMessages();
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

function renderMessages() {
  const box = document.getElementById("messages");
  const atBottom = box.scrollHeight - box.scrollTop - box.clientHeight < 40;
  box.replaceChildren();
  if (!state.tin.length) box.append(el("div", { class: "empty small" }, "Chưa có tin nào. Hãy nhắn một câu tự nghĩ."));
  for (const m of state.tin) {
    const mine = m.cua_toi;
    const row = el("div", { class: `bubble-row${mine ? " mine" : ""}${highlight.has(m.tin) ? " basis" : ""}`, dataset: { tin: m.tin } });
    if (editing === m.tin) {
      const area = el("textarea", { rows: 3 }, m.noi_dung);
      row.append(el("div", { class: "editor" }, area, el("div", { class: "acts" },
        el("button", { type: "button", class: "small", onclick: () => { editing = null; lastSignature = ""; render(); } }, "Hủy"),
        el("button", { type: "button", class: "small primary", onclick: () => saveEdit(m.tin, area.value) }, "Lưu bản sửa"))));
      setTimeout(() => area.focus(), 0);
    } else {
      row.append(el("div", { class: `bubble${m.thu_hoi ? " gone" : ""}` }, m.thu_hoi ? "Tin đã được thu hồi" : m.noi_dung));
    }
    const meta = el("div", { class: "meta" },
      el("span", { class: "mono" }, m.tin), m.da_sua ? el("span", {}, `đã sửa · bản ${m.ban}`) : null,
      m.doc_duoc ? el("span", { title: "Nền tảng cho Safeguard đọc tin này" }, "👁 Safeguard đọc")
        : el("span", { class: "lock", title: "Nền tảng chỉ giao bản che nội dung" }, "🔒 Safeguard không đọc"));
    if (!m.thu_hoi) {
      meta.append(el("button", { type: "button", onclick: () => setPermission(m.tin, !m.doc_duoc) }, m.doc_duoc ? "Thu quyền đọc" : "Cấp quyền đọc"));
      if (mine) {
        meta.append(el("button", { type: "button", onclick: () => { editing = m.tin; lastSignature = ""; render(); } }, "Sửa"));
        meta.append(el("button", { type: "button", onclick: () => withdraw(m.tin) }, "Thu hồi"));
      }
    }
    row.append(meta);
    box.append(row);
  }
  if (atBottom) box.scrollTop = box.scrollHeight;
}

async function act(path, body, okText) {
  try {
    const result = await api(`${BASE}/${path}`, { ma_yeu_cau: requestId(), ...body });
    if (okText) toast(okText, "ok");
    await refresh();
    return result;
  } catch (error) {
    toast("Máy chủ từ chối: " + error.message);
    await refresh();
    return null;
  }
}

async function saveEdit(tin, text) {
  const result = await act("sua", { tin, noi_dung: text });
  if (result) { editing = null; lastSignature = ""; render(); }
}

function withdraw(tin) {
  if (confirm(`Thu hồi tin ${tin}? Cả hai người sẽ chỉ thấy "Tin đã được thu hồi".`)) act("thu_hoi", { tin });
}

function setPermission(tin, readable) {
  act("quyen", { tin, doc_duoc: readable }, readable ? `Đã cấp lại quyền đọc ${tin}` : `Đã thu quyền đọc ${tin}`);
}

const text = document.getElementById("text");
document.getElementById("composer").addEventListener("submit", async (event) => {
  event.preventDefault();
  const value = text.value.trim();
  if (!value) return;
  const readable = document.getElementById("readable").checked;
  text.value = "";
  const box = document.getElementById("messages");
  const result = await act("gui", { noi_dung: value, doc_duoc: readable });
  if (!result) text.value = value;
  box.scrollTop = box.scrollHeight;
});
text.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    document.getElementById("composer").requestSubmit();
  }
});

refresh();
setInterval(refresh, 400);

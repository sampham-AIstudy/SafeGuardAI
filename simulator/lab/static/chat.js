"use strict";

const TOKEN = location.pathname.split("/").filter(Boolean)[1];
const BASE = `/api/chat/${TOKEN}`;
let state = null;
let editing = null;          // Message being edited.
let menuFor = null;          // Message with an open menu.
let lastSignature = "";
const acked = new Set();     // In-flight or settled reports, keyed by platform command.
let highlight = new Set();
let tray = [];               // Pending files and URLs in send order.
let sending = false;
let replyTo = null;          // Snapshot tin, ban, nguoi_gui and chu when the user chooses Reply.
let rec = null;              // Recording stages include xin_quyen, dang_thu, nghe_lai and loi.
const images = new Map();    // Cache one blob URL promise per download URL per tab.
const imageNodes = new Map(); // Keep loaded photos too: a new element is empty for a moment, so the list would jump.
const mediaNodes = new Map(); // Keep media elements across redraws to avoid interrupting playback.
// Use a per-tab receipt ID. Require at least half the bubble in view for doc.
const TAB = "tab-" + (crypto.randomUUID ? crypto.randomUUID().slice(0, 8) : Math.random().toString(16).slice(2, 10));
const seen = new Set();      // Visible incoming bubble keys (tin@ban).
const pending = new Set();   // Receipt keys already sent or pending in this tab (tin@ban:muc).
let observer = null;
let flushing = false;
let otherCount = null;       // Previous incoming count for the new-message indicator while scrolled up.
let unseenNew = 0;
// Keep the active phase 3 conversation in the URL fragment.
// Save text, replies and attachments per draft.
let conv = decodeURIComponent(location.hash.slice(1)) || null;
const drafts = new Map();
// Load inactive chats before acknowledging their pending versions.
const otherViews = new Map();   // Map conversations to messages in loaded responses.
const loadingOthers = new Set();
let pendingJump = null;      // Scroll target after loading the selected conversation.
let resetScroll = false;     // Scroll to the bottom after switching.
let backJump = null;         // Messages scroll and evidence button before opening evidence from the warning.
const chatUi = uiStore("chat:" + TOKEN);   // Open folds in this tab survive redraws.
// Inside the Lab session page each role has its own frame. Only the frame the operator is looking at
// reports receipts and rendered cards; a hidden role never reads or acknowledges anything.
const EMBED = window.parent !== window && new URLSearchParams(location.search).has("nhung");
let embedActive = !EMBED;
let embedConv = null;
let scenarioJump = null;
// A recall played from a file draws the message one more second, so the audience sees what goes. Only the
// drawing waits: the state, the warning and every request already use the recall.
const beforeRecall = new Map();   // tin -> the message as last received before its recall, in a session from a file.
let peek = null;                   // { tin, timer } while a recalled message is still drawn.
let embedJump = null;          // Jump asked by the Lab page before the first state arrived.
let embedReport = null;        // Jump asked by the Lab page that waits for its conversation to load.
// Mốc marks sent by the Lab page when a Core is selected (#9235): mốc numbers, platform events and the line where
// the selected version went live. They carry no message text and never add a warning card to an old message.
let labMoc = null, progress = null;
// The Lab page has a Core. Without one, Chat shows no Inspector entry, no processing step number and no line saying that
// there is no warning, since nothing is looking for one. A saved warning card still shows.
let labCore = !EMBED || new URLSearchParams(location.search).has("core");
let switchError = null;        // Why the chosen conversation has not loaded yet (shown instead of old messages).
let refreshSeq = 0;            // Order of state requests; an answer older than one already applied is dropped.
let appliedSeq = 0;
let pollingConv;               // Conversation whose timed poll is still in flight (slow network: no pile-up).
let lastUnread = null;
const acting = () => !EMBED || (embedActive && !window.frameElement?.hidden && document.visibilityState === "visible");
const onScreen = () => document.visibilityState === "visible" && acting();
if (EMBED) document.documentElement.classList.add("embedded");
function toLab(message) {
  if (EMBED) window.parent.postMessage(message, location.origin);
}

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

function messageClock(m) {
  return m.luc ? m.luc.slice(11, 16) : fmtClock(m.wall);
}

// Beside story time the list shows story time too, and the date once it is older than the story's day.
function listClock(last) {
  if (!last) return "";
  if (!last.luc) return fmtClock(last.wall);
  return last.luc.slice(0, 10) === state.ngay_truyen ? last.luc.slice(11, 16) : `${last.luc.slice(8, 10)}/${last.luc.slice(5, 7)}`;
}

// A voice file is named by the machine clock at recording. Beside story time only its kind is shown.
function shownName(part) {
  return part.nguon === "ghi_am" && state?.dang_phat !== undefined ? "Tin thoại" : part.ten;
}

function fmtClockSec(ns) {
  if (!ns) return "?";
  return new Date(Number(ns) / 1e6).toLocaleTimeString("vi-VN", { hour12: false });
}

async function refresh() {
  const asked = conv;
  const seq = ++refreshSeq;
  let next;
  try {
    next = await api(`${BASE}/trang_thai${asked ? `?hoi_thoai=${encodeURIComponent(asked)}` : ""}`, undefined, { retries: 0 });
  } catch (error) {
    if (!ChatCore.freshAnswer(asked, conv, seq, appliedSeq)) return;   // A failure for a conversation no longer selected, or already superseded, changes nothing.
    if (asked && error instanceof ApiError && (error.status === 403 || error.status === 404)) {
      toast("Không mở được hội thoại này: " + error.message);
      // Go back to the conversation whose state is loaded, with its own draft; otherwise the default chat.
      const back = state && state.hoi_thoai && state.hoi_thoai !== asked ? state.hoi_thoai : null;
      if (back) restoreDraft(back, asked);
      conv = back;
      switchError = null;
      history.replaceState(null, "", back ? `#${back}` : location.pathname);
      lastSignature = "";
      if (state) render();
      return;
    }
    document.getElementById("clock").textContent = error.message;
    if (!ChatCore.sendTarget(state, conv)) {
      const why = error.message.replace(/\.$/, "");   // The notice adds its own full stop.
      switchError = error instanceof ApiError ? `${why} (HTTP ${error.status})` : why;
      renderSwitching();
    }
    return;
  }
  // Discard responses for previously selected conversations, and answers to requests sent before one
  // already applied (e.g. a request from before the user left this conversation and came back).
  if (!ChatCore.freshAnswer(asked, conv, seq, appliedSeq)) return;
  appliedSeq = seq;
  if (next.dang_phat !== undefined) for (const m of next.tin) if (!m.thu_hoi) beforeRecall.set(m.tin, m);
  if (EMBED) {
    const count = ChatCore.unreadCount(next);
    if (lastUnread !== count) toLab({ type: "lab-unread", count });
    lastUnread = count;
    // Until first shown a role needs only its count, no media, focus or receipts.
    if (!state && !acting()) return;
  }
  switchError = null;
  const initial = !state;
  state = next;
  if (!state.cac_hoi_thoai) conv = null;
  if (state.hoi_thoai && conv !== state.hoi_thoai) {
    conv = state.hoi_thoai;
    history.replaceState(null, "", `#${conv}`);
  }
  document.getElementById("clock").textContent = labCore ? `nhịp ${state.nhip}` : "";
  if (initial) restoreDraft(conv);
  const left = closeRecalled();
  const signature = drawnSignature();
  if (signature !== lastSignature) {
    lastSignature = signature;
    render();
  }
  if (initial && showScenarioConversation()) return;   // The step arrived before the first state.
  reportCard();
  if (left !== null) focusRow(left);
  if (EMBED && state.hoi_thoai && state.hoi_thoai !== embedConv) {
    embedConv = state.hoi_thoai;
    toLab({ type: "lab-chat", hoi_thoai: embedConv });
  }
  // A poll sent before the click may still show the old message. Wait for the recall itself.
  if (scenarioJump && state.tin.some(m => m.tin === scenarioJump.tin && !!m.thu_hoi === scenarioJump.recalled)) {
    const scrolled = outOfSight(scenarioJump.tin);
    if (jump(scenarioJump.tin)) {
      const step = scenarioJump;
      scenarioJump = null;
      unseenNew = 0;
      renderPill();
      if (peek?.tin === step.tin) holdPeek(1000);
      reportStep({ ...step, scrolled });
    }
  }
  if (embedJump) { const wanted = embedJump; embedJump = null; labJump(wanted); }
  loadOthers();
  flushReceipts();
}

// Whatever shows a message's content over or inside the list goes when that message is recalled, here or in any other
// window: a large photo, the forward and link boxes, the edit box. Another message's recall leaves them open.
// Returns the message to focus when the keyboard was in what closed.
function closeRecalled() {
  const lost = (tin) => { const m = state.tin.find((x) => x.tin === tin); return !m || m.thu_hoi; };
  let left = null;
  if (overlay && lost(overlay.tin)) {
    const { tin, node, busy, close } = overlay;
    const inside = node.contains(document.activeElement) || document.activeElement === document.body;
    close();
    if (!busy) toast("Tin bạn đang xem vừa bị thu hồi.");   // A forward under way reports its own result.
    if (inside) left = tin;
  }
  if (editing !== null && lost(editing)) {
    if (messagesBox.querySelector(".editor")?.contains(document.activeElement)) left = editing;
    clearEdit();
    toast("Tin bạn đang sửa vừa bị thu hồi, nên không sửa được nữa.");
  }
  return left;
}

// The controls the keyboard was on are gone: stay at the same message, without scrolling and without taking the
// keyboard from the Lab page around this frame.
const keyboardHere = () => !EMBED || window.parent.document.activeElement === window.frameElement;
function focusRow(tin) {
  if (!keyboardHere()) return;
  const row = messagesBox.querySelector(`.bubble-row[data-tin="${CSS.escape(String(tin))}"]`);
  row?.setAttribute("tabindex", "-1");
  row?.focus({ preventScroll: true });
}

// The Lab page opens a message from the Inspector: switch to its conversation and mark it.
function labJump({ hoi_thoai: target, tin }) {
  if (!state) { embedJump = { hoi_thoai: target, tin }; return; }
  if (target && state.cac_hoi_thoai && !state.cac_hoi_thoai.some((c) => c.id === target)) {
    toLab({ type: "lab-den-xong", ok: false, tin });
    return;
  }
  if (target && state.cac_hoi_thoai && target !== state.hoi_thoai) { embedReport = tin; switchConversation(target, tin); return; }
  reportJump(tin, jump(tin));
}

// A step of a three-person scenario may be in the other conversation. Switch once, then refresh() waits for
// the message there.
function showScenarioConversation() {
  const target = scenarioJump?.hoi_thoai;
  if (!target || !state?.cac_hoi_thoai || target === conv) return false;
  switchConversation(target, null, true);
  return true;
}

// Everything a redraw depends on.
function drawnSignature() {
  return JSON.stringify([state.dang_phat, state.ngay_truyen, state.hoi_thoai, state.cac_hoi_thoai, state.tin, state.the,
    editing, menuFor, state.gioi_han, replyTo, peek?.tin ?? null]);
}

// Whether a step's message must be scrolled to. Autorun then stays longer on a recall.
function outOfSight(tin) {
  const row = document.querySelector(`#messages [data-tin="${tin}"]`);
  if (!row) return false;
  const r = row.getBoundingClientRect(), b = document.getElementById("messages").getBoundingClientRect();
  return r.top < b.top || r.bottom > b.bottom;
}

function holdPeek(ms) {
  clearTimeout(peek.timer);
  peek.timer = setTimeout(endPeek, ms);
}

function endPeek() {
  if (!peek) return;
  const { tin, timer } = peek;
  clearTimeout(timer);
  peek = null;
  beforeRecall.delete(tin);
  if (!state) return;
  lastSignature = drawnSignature();
  render();
  // Keep the eye on the row that just changed.
  const row = document.querySelector(`#messages [data-tin="${tin}"]`);
  row?.classList.add("flash");
  row?.setAttribute("aria-current", "true");
}

// What the Lab page needs to time a played step, then word that its pictures have loaded or failed.
function reportStep({ tin, buoc, scrolled }) {
  if (!EMBED || buoc === undefined) return;
  const at = state.tin.findIndex((m) => m.tin === tin);
  const m = state.tin[at];
  const files = (m.phan || []).filter((p) => p.loai === "tep");
  const loading = () => [...document.querySelectorAll(`#messages .bubble-row[data-tin="${tin}"] .photo-box img`)]
    .some((img) => !img.getAttribute("src") || !img.complete);
  const waiting = loading();
  toLab({ type: "lab-shown", buoc, scrolled, loading: waiting, chars: [...(m.noi_dung || "")].length,
    images: files.filter((p) => p.dang === "anh").length,
    files: files.filter((p) => p.dang !== "anh" && p.nguon !== "ghi_am").length,
    voice: files.some((p) => p.nguon === "ghi_am"),
    newDay: at > 0 && !!m.luc && m.luc.slice(0, 10) !== state.tin[at - 1].luc?.slice(0, 10) });
  if (!waiting) return;
  const timer = setInterval(() => {
    if (loading()) return;
    clearInterval(timer);
    toLab({ type: "lab-loaded", buoc });
  }, 100);
  setTimeout(() => clearInterval(timer), 30000);
}

let autoVoice = null;   // The voice message autorun is playing: { player, off }.
let voiceRetry;
function stopVoice() {
  clearTimeout(voiceRetry);
  voiceRetry = undefined;
  if (!autoVoice) return;
  autoVoice.off();   // Before pause(), so this stop is not reported as the user's.
  autoVoice.player.pause();
  autoVoice = null;
}

// The autorun voice, and any player the presenter started by hand.
function silence() {
  stopVoice();
  for (const player of document.querySelectorAll("#messages audio, #messages video")) {
    if (!player.paused) player.pause();
  }
}

// Play the voice message of a played step and tell the Lab page what happens to it.
function playVoice({ tin, buoc }, tries = 0) {
  const report = (status) => toLab({ type: "lab-voice", buoc, state: status });
  const row = document.querySelector(`#messages .bubble-row[data-tin="${tin}"]`);
  const player = row?.querySelector(".media.voice audio");
  if (!player) {
    // No player in a row that is there means Chat shows a file card: the browser cannot play this format.
    if (row || tries > 50) report("unplayable");
    else voiceRetry = setTimeout(() => playVoice({ tin, buoc }, tries + 1), 100);
    return;
  }
  stopVoice();
  const events = { ended: () => report("ended"), playing: () => report("playing"), error: () => report("unplayable"),
    pause: () => { if (!player.ended) report("paused"); } };
  const names = Object.keys(events);
  const voice = autoVoice = { player, off() {
    for (const name of names) player.removeEventListener(name, events[name]);
    for (const name of ["loadedmetadata", "durationchange", "seeked"]) player.removeEventListener(name, start);
  } };
  // Measuring a recording seeks to its end and back. Play only after that, or it would count as heard.
  function start() {
    if (autoVoice !== voice || player.readyState < 1 || !Number.isFinite(player.duration) || player.seeking) return;
    for (const name of ["loadedmetadata", "durationchange", "seeked"]) player.removeEventListener(name, start);
    if (player.ended) return report("ended");
    for (const name of names) player.addEventListener(name, events[name]);
    player.play().catch((e) => {
      if (autoVoice === voice) report(e.name === "NotAllowedError" ? "blocked" : "unplayable");
    });
  }
  for (const name of ["loadedmetadata", "durationchange", "seeked"]) player.addEventListener(name, start);
  player.addEventListener("error", events.error, { once: true });
  start();
}

// Tell the Lab page which version Chat shows: Chat only has the current version of a message.
function reportJump(tin, ok) {
  const m = ok && state ? state.tin.find((x) => x.tin === tin) : null;
  if (ok) document.querySelector(`.bubble-row[data-tin="${CSS.escape(tin)}"]`)?.setAttribute("tabindex", "-1");
  toLab({ type: "lab-den-xong", ok, tin, ban: m ? m.ban : null });
}

window.addEventListener("message", (event) => {
  if (!EMBED || event.source !== window.parent || event.origin !== location.origin) return;
  const data = event.data || {};
  if (data.type === "lab-hien") {
    const was = embedActive;
    embedActive = data.active === true;
    if (!embedActive && was) {
      if (rec?.stage === "xin_quyen") cancelRecording();
      if (rec?.stage === "dang_thu") stopRecording();
    }
    if (embedActive && !was) {
      if (state) { lastSignature = ""; render(); showEditor(); }
      refresh();
    }
  } else if (data.type === "lab-scenario") {
    stopVoice();
    endPeek();
    scenarioJump = data;
    if (data.recalled && beforeRecall.has(data.tin)) {
      peek = { tin: data.tin };
      holdPeek(5000);   // In case the message never comes into view.
    }
    if (!showScenarioConversation()) refresh();
  } else if (data.type === "lab-voice" && typeof data.tin === "string") {
    if (data.action === "play") playVoice(data);
    else stopVoice();
  } else if (data.type === "lab-close") {
    overlay?.close();
    endPeek();
    silence();
  } else if (data.type === "lab-quiet") {
    silence();
  } else if (data.type === "lab-den" && typeof data.tin === "string") {
    labJump({ hoi_thoai: typeof data.hoi_thoai === "string" ? data.hoi_thoai : null, tin: data.tin });
  } else if (data.type === "lab-moc" && Array.isArray(data.items)) {
    const was = labMoc ? labMoc.chon : null;
    labCore = data.core === true;
    progress = data.progress;
    labMoc = data.items.length ? data : null;
    // Not while another conversation loads: the box then shows the switching state, never the old messages.
    if (state && ChatCore.sendTarget(state, conv)) {
      renderProtection(state.toi, state.ban);
      renderGuard(state.toi);
      renderMessages();
      // A mốc picked in the Lab page: bring its message or platform line into view once.
      if (labMoc && labMoc.chon !== null && labMoc.chon !== was) document.querySelector("#messages .moc-on")?.scrollIntoView({ block: "nearest" });
    }
  }
});

// Marks for the conversation on screen, from the Lab page's content-free list (ordered by mốc).
function labMarks() {
  if (!EMBED || !labMoc || !state) return null;
  return { ...ChatCore.placeMoc(labMoc.items, labMoc.vach, state.hoi_thoai), chon: labMoc.chon, stale: !!labMoc.mo };
}

function pickMoc(moc) {
  return (e) => { e.stopPropagation(); toLab({ type: "lab-moc-chon", moc }); };
}

// Load inactive conversations with outstanding receipts without writing server state.
// Acknowledge only returned versions. Allow one in-flight fetch per conversation.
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
  if (!ChatCore.sendTarget(state, conv)) { renderSwitching(); return; }
  document.getElementById("composer").hidden = !!state.dang_phat;
  const me = state.toi, peer = state.ban;
  document.title = `${me.ten} · nhắn tin`;
  const avatar = document.getElementById("avatar");
  avatar.textContent = me.ten.slice(0, 1).toUpperCase();
  avatar.className = `avatar ${me.id}`;
  document.getElementById("me").textContent = `Bạn là ${me.ten}`;
  renderProtection(me, peer);
  document.getElementById("peer").textContent = peer.ten;
  document.getElementById("peer").title = state.ten_phien || "";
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
  const top = messagesBox.getBoundingClientRect().top;
  noteScroll();
  renderGuard(me);
  // The card got taller or shorter: whoever reads further up keeps the same lines in place.
  const moved = messagesBox.getBoundingClientRect().top - top;
  if (moved && !resetScroll && (!followEnd || holding())) { messagesBox.scrollTop += moved; lastTop = messagesBox.scrollTop; }
  renderConversations();
  renderMessages();
}

// Phase 3 conversation list
function renderConversations() {
  const aside = document.getElementById("convs");
  const list = state.cac_hoi_thoai || [];
  aside.hidden = list.length < 2;   // Keep the original layout for single-chat users.
  if (aside.hidden) return;
  const current = conv || state.hoi_thoai;   // The chosen conversation, also while its state is loading.
  document.getElementById("convlist").replaceChildren(...list.map((c) => {
    const active = c.id === current;
    const unread = !active && c.chua_xem > 0;
    return el("button", { type: "button", class: `conv${active ? " active" : ""}${unread ? " unread" : ""}`, dataset: { hoiThoai: c.id },
      "aria-current": active ? "true" : null, title: `Nhắn với ${c.ban.ten}`, onclick: () => switchConversation(c.id) },
    el("span", { class: `avatar ${c.ban.id}` }, c.ban.ten.slice(0, 1).toUpperCase()),
    el("span", { class: "conv-text" },
      el("span", { class: "conv-name" }, el("b", {}, c.ban.ten)),
      el("span", { class: "conv-preview" }, glyphText(ChatCore.conversationPreview(c, state.toi.id)))),
    el("span", { class: "conv-side" },
      el("span", { class: "time" }, listClock(c.tin_cuoi)),
      c.canh_bao ? el("span", { class: "warn", title: "Safeguard đang có cảnh báo cho bạn trong hội thoại này" }, icon("alert", "Có cảnh báo") || "!") : null,
      c.cau_hoi ? el("span", { class: "ask", title: "Safeguard cần làm rõ thông tin trong hội thoại này" }, icon("help", "Cần làm rõ") || "?") : null,
      unread ? el("span", { class: "dot-count", title: `${c.chua_xem} tin chưa xem` }, String(c.chua_xem)) : null));
  }));
}

// Swap drafts before loading the new conversation.
// Use jumpTo to locate a source message after loading.
function switchConversation(id, jumpTo, byScenario) {
  if (!state || !state.cac_hoi_thoai) return;
  if (id === state.hoi_thoai && id === conv) { if (jumpTo) jump(jumpTo); return; }
  if (!byScenario) toLab({ type: "lab-user" });   // The person looks elsewhere: autorun pauses.
  if (rec) { toast("Đang có tin thoại chưa gửi: gửi hoặc hủy trước khi đổi hội thoại."); return; }
  if (sending) return;
  overlay?.close();   // Its message is about to leave the screen.
  restoreDraft(id, conv);
  menuFor = null;
  pendingJump = jumpTo || null;
  backJump = null;
  resetScroll = true;
  otherCount = null;
  unseenNew = 0;
  seen.clear();
  if (observer) observer.disconnect();
  conv = id;
  switchError = null;
  history.replaceState(null, "", `#${id}`);
  lastSignature = "";
  render();   // Header, list, messages, draft and send button follow the new choice at once.
  refresh();
}

// chatUi is per tab and role token. Keep file bytes only in this document, never in storage.
const draftKey = (part, id = conv) => `draft:${id || ""}:${part}`;
let missingFiles = [], missingVoice = false;

function rememberDraft() {
  const files = [...missingFiles, ...tray.map(t => t.file.name)];
  const draft = text.value || replyTo || files.length ? { text: text.value, replyTo, files } : null;
  chatUi.set(draftKey("compose"), draft);
  if (!draft && !sending) chatUi.set(draftKey("gui"), null);
}

function restoreDraft(id, from) {
  const next = ChatCore.readDraft(chatUi.get(draftKey("compose", id)));
  const memory = from === undefined ? null : ChatCore.switchDraft(drafts, from, id, { text: text.value, replyTo, tray });
  tray = memory?.tray || [];
  text.value = next.text;
  replyTo = next.replyTo;
  missingFiles = next.files.slice(0, Math.max(0, next.files.length - tray.length));
  missingVoice = chatUi.get(draftKey("voice", id)) === true;
  const edit = chatUi.get(draftKey("edit", id));
  editing = typeof edit?.tin === "string" && typeof edit.text === "string" ? edit.tin : null;
  showLoss();
}

function showLoss() {
  const box = document.getElementById("lost");
  box.hidden = !missingFiles.length && !missingVoice;
  if (box.hidden) { box.replaceChildren(); return; }
  box.replaceChildren(el("span", {},
    missingFiles.length ? `Tệp chưa gửi đã mất khi tải lại trang: ${missingFiles.join(", ")}. Hãy chọn lại tệp. ` : "",
    missingVoice ? "Tin thoại chưa gửi đã mất khi tải lại trang. Hãy thu lại." : ""),
    el("button", { type: "button", onclick: () => {
      missingFiles = []; missingVoice = false;
      chatUi.set(draftKey("voice"), null);
      rememberDraft(); showLoss();
    } }, "Đóng"));
}

function clearEdit() {
  editing = null;
  chatUi.set(draftKey("edit"), null);
  chatUi.set(draftKey("sua"), null);
}

// Persist the request ID before the network call. A reload after the server writes but before
// the reply arrives can then retry exactly the same operation. Never persist attachment bytes.
async function sendDraft(path, body) {
  const key = draftKey(path);
  const bytes = new TextEncoder().encode(JSON.stringify(body));
  const signature = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", bytes))).join(".");
  const id = ChatCore.retryId(chatUi.get(key), signature, requestId);
  chatUi.set(key, { signature, id });
  const result = await act(path, { ...body, ma_yeu_cau: id });
  if (result) chatUi.set(key, null);
  return result;
}

// A duplicate confirms the previous send, even when the refresh after it failed.
function recalledRetry(result) {
  return result?.trung_yeu_cau && (result.da_thu_hoi || state.tin.some(m => m.tin === result.tin && m.thu_hoi));
}

// The chosen conversation is not loaded yet: show its name and draft, nothing from the previous one,
// and keep sending closed until its state arrives.
function renderSwitching() {
  if (!state) return;
  const target = (state.cac_hoi_thoai || []).find((c) => c.id === conv);
  const name = target ? target.ban.ten : "hội thoại khác";
  const peer = document.getElementById("peer");
  peer.textContent = name;
  peer.title = "Đang mở hội thoại";
  renderConversations();
  const guard = document.getElementById("guard");
  guard.className = "guard";
  guard.replaceChildren();
  if (observer) observer.disconnect();
  const box = document.getElementById("messages");
  box.setAttribute("aria-busy", "true");
  box.replaceChildren(el("div", { class: `empty small${switchError ? " bad" : ""}`, role: switchError ? "alert" : "status" },
    switchError ? `Không tải được hội thoại với ${name}: ${switchError}. Đang thử lại. Chưa gửi được tin.` : `Đang mở hội thoại với ${name}…`));
  document.getElementById("newpill").hidden = true;
  renderAttachment();
  renderReplyBar();
  updateSend();
}

window.addEventListener("hashchange", () => {
  const wanted = decodeURIComponent(location.hash.slice(1));
  if (wanted && wanted !== conv) switchConversation(wanted);
});

// Show per-file and remaining session quotas before sending.
function quotaText() {
  const g = state.gioi_han;
  const perMessage = g.tin_tep_toi_da ? ` · tổng ${fmtSize(g.tin_tep_toi_da)} mỗi tin` : "";
  return `tối đa ${fmtSize(g.tep_toi_da)} mỗi tệp${perMessage} · phiên đã dùng ${fmtSize(g.da_dung)}, còn ${fmtSize(g.con_lai)} trong ${fmtSize(g.phien_toi_da)}`;
}

function renderProtection(me, peer) {
  const active = me.bao_ve && progress?.live;
  const role = EMBED && progress?.noCore ? "Vai cần bảo vệ · chưa có Core" : "Vai cần bảo vệ";
  const label = me.bao_ve ? (active ? "Được bảo vệ" : role)
    : peer.bao_ve ? `Cần bảo vệ: ${peer.ten}` : "Không được bảo vệ";
  const box = document.getElementById("protect");
  if (box.textContent !== label) box.replaceChildren(el("span", { class: active ? "protected" : "unprotected muted" }, active ? icon("shield") : null, label));
}

let unindexed = new Map();
function renderGuard(me) {
  const items = labMoc?.items || [];
  const wasPending = unindexed.size > 0;
  unindexed = EMBED && labCore ? ChatCore.unindexed(state, items, unindexed) : new Map();
  const pending = unindexed.size > 0;
  if (pending !== wasPending) toLab({ type: "lab-pending", pending });
  const confirmed = !pending && Number.isInteger(progress?.through) && (items.at(-1)?.moc || 0) <= progress.through;
  const status = !me.bao_ve ? "Bạn không được Safeguard bảo vệ trong phiên này."
    : !EMBED ? "Cửa sổ riêng này không cho biết tin đã được kiểm tra hay chưa."
    : ChatCore.guardText(progress, confirmed);
  const guard = document.getElementById("guard");
  const screen = state.the;
  const card = screen && screen.the;
  const basis = card ? ChatCore.cardBasis(card) : [];
  highlight = new Set(basis.map((b) => b.tin));
  guard.hidden = !card && !labCore;
  if (!card) {
    guard.className = "guard";
    if (guard.textContent !== status) guard.textContent = status;
  } else {
    const question = card.loai_the === "hoi";
    // Evidence sits right under the warning with names that tell messages apart;
    // only the checklist folds.
    const labels = basisLabels(basis);
    const focusedRef = document.activeElement?.closest?.("#guard")?.dataset?.ref || document.activeElement?.dataset?.ref;
    const refs = el("div", { class: "refs" }, basis.length ? "Căn cứ: " : null,
      basis.map(({ ref, tin, gone }, i) => el("button", { type: "button", class: "chip ref", dataset: { ref }, title: gone ? "Tới chỗ tin đã thu hồi trong hội thoại" : "Tới tin này trong hội thoại",
        "aria-current": backJump && backJump.ref === ref ? "true" : null,
        onclick: () => jumpFromGuard(ref, tin) }, labels[i])),
      backJump ? el("button", { type: "button", class: "back-context small", dataset: { ref: "back" }, title: "Trở lại chỗ đang đọc trước khi mở căn cứ (Esc)",
        onclick: returnFromJump }, icon("back"), "Về chỗ đang đọc") : null);
    const more = card.muc_kiem.length ? el("details", { dataset: { command: screen.so } },
      el("summary", { dataset: { ref: "check" } }, "Cách kiểm tra"),
      el("ul", {}, card.muc_kiem.map(item => el("li", {}, item.charAt(0).toUpperCase() + item.slice(1)))),
      el("div", { class: "small muted" }, `Thẻ bản ${card.phien_ban}`)) : null;
    if (more) more.open = guard.querySelector("details[open]")?.dataset.command === String(screen.so);
    const note = ChatCore.recallNote(card);   // Same card, same level: only the words of a recalled message are gone.
    const next = nodes(
      el("div", { class: "title" }, icon(question ? "help" : "alert"), question ? "Safeguard cần làm rõ" : "Cảnh báo từ Safeguard"),
      el("div", {}, card.noi_dung, note ? ` ${note}` : null), refs, more,
      me.bao_ve && ["loi", "offline"].includes(progress?.status) ? el("div", {}, status) : null);
    const look = question ? "guard" : "guard on";
    // Nothing new in the card: leave it alone, so it neither blinks nor is read out again.
    const same = guard.className === look && guard.childNodes.length === next.length && next.every((n, i) => n.isEqualNode(guard.childNodes[i]));
    if (!same) { guard.className = look; guard.replaceChildren(...next); }
    // Keep keyboard focus on the same control across redraws.
    if (focusedRef && !same) guard.querySelector(`[data-ref="${CSS.escape(focusedRef)}"]`)?.focus({ preventScroll: true });
  }
}

// A poll with unchanged content must also retry a lost paint report. Reserve the
// command before scheduling paint so redraws cannot race it.
function reportCard() {
  const so = state.the?.so;
  if (so == null || acked.has(so) || !onScreen()) return;
  acked.add(so);
  requestAnimationFrame(() => requestAnimationFrame(async () => {
    if (!onScreen() || state.the?.so !== so || !ChatCore.sendTarget(state, conv)) {
      acked.delete(so);
      return;
    }
    try {
      await api(`${BASE}/da_ve`, { lenh: so, tab: document.visibilityState }, { retries: 0 });
    } catch (error) {
      if (!(error instanceof ApiError)) acked.delete(so);
    }
  }));
}

// Name the evidence message instead of showing its code. Two messages from one
// person must not share a name: add a short quote of the cited version when it is
// still the shown version, otherwise the time, the kind of file or the cited version.
function basisLabels(basis) {
  const short = (s, n = 26) => (s.length > n ? s.slice(0, n - 1) + "…" : s);
  const base = basis.map(({ tin, ban, gone }) => {
    const m = state && state.tin.find((x) => x.tin === tin);
    if (!m) return { name: "Tin trước đó", hint: null, m: null };
    const name = m.cua_toi ? "Tin của bạn" : `Tin của ${nameOf(m.nguoi_gui)}`;
    if (gone || m.thu_hoi) return { name, hint: "đã thu hồi", m };
    if (ban && String(m.ban) !== ban) return { name, hint: `bản ${ban}, nay đã sửa`, m };
    const files = (m.phan || []).filter((p) => p.loai === "tep");
    const text = (m.phan || [{ loai: "chu", noi_dung: m.noi_dung }]).filter((p) => p.loai === "chu").map((p) => p.noi_dung).join(" ");
    if (text) return { name, hint: `“${short(text)}”`, m };
    if (files.length) return { name, hint: partLabel(files[0]), m };
    return { name, hint: `lúc ${messageClock(m)}`, m };
  });
  // Still equal (same person, same kind): add the time, then the position.
  const count = (list, x) => list.filter((y) => y === x).length;
  const labels = base.map((b) => (b.hint ? `${b.name}: ${b.hint}` : b.name));
  const timed = labels.map((l, i) => (count(labels, l) > 1 && base[i].m ? `${l} · ${messageClock(base[i].m)}` : l));
  return timed.map((l, i) => (count(timed, l) > 1 ? `${l} (${i + 1})` : l));
}

function jump(tin) {
  const find = () => document.querySelector(`#messages [data-tin="${tin}"]`);
  const node = find();
  if (!node) return false;
  // Centre the message inside the message list itself. A smooth scrollIntoView was
  // cancelled by layout changes around the list and left the message off screen.
  const box = document.getElementById("messages");
  const center = () => {
    const shown = find();   // A redraw before the next frame replaces the row, and a removed row measures zero.
    if (!shown) return;
    const r = shown.getBoundingClientRect(), b = box.getBoundingClientRect();
    box.scrollTop += (r.top + r.height / 2) - (b.top + box.clientHeight / 2);
  };
  center();
  requestAnimationFrame(center);   // Again after the warning box changes height.
  // Only one message is marked as the one being looked at.
  document.querySelectorAll("#messages .flash").forEach((other) => { if (other !== node) other.classList.remove("flash"); });
  document.querySelectorAll("#messages [aria-current]").forEach((other) => other.removeAttribute("aria-current"));
  node.classList.remove("flash");
  void node.offsetWidth;
  node.classList.add("flash");
  node.setAttribute("aria-current", "true");
  return true;
}

// Opening evidence remembers where the reader was (scroll and focus) so the
// .back-context button or Esc returns there. Cleared when the conversation changes.
function jumpFromGuard(ref, tin) {
  const box = document.getElementById("messages");
  noteScroll();
  if (!backJump) backJump = { top: box.scrollTop, bottom: followEnd, ref };
  else backJump.ref = ref;
  backJump.tin = tin;   // Keeps the .flash mark through redraws until the reader goes back.
  if (!jump(tin)) { backJump = null; toast("Tin căn cứ không còn trong hội thoại này.", "info"); return; }
  const row = document.querySelector(`.bubble-row[data-tin="${tin}"]`);
  row?.setAttribute("tabindex", "-1");
  row?.focus({ preventScroll: true });
  renderGuard(state.toi);
}

function returnFromJump() {
  if (!backJump) return;
  const { top, bottom, ref } = backJump;
  backJump = null;
  document.querySelectorAll("#messages .flash").forEach((row) => row.classList.remove("flash"));
  document.querySelectorAll("#messages [aria-current]").forEach((row) => row.removeAttribute("aria-current"));
  if (bottom) toEnd(); else document.getElementById("messages").scrollTop = top;
  renderGuard(state.toi);
  const used = document.querySelector(`#guard [data-ref="${CSS.escape(ref)}"]`);
  if (used) {
    used.focus({ preventScroll: true, focusVisible: true });   // Visible ring even after a mouse click.
    used.classList.add("returned");
    setTimeout(() => used.classList.remove("returned"), 2400);
    revealInGuard(used);
    requestAnimationFrame(() => revealInGuard(used));   // Again after the back button left.
  }
}

// The warning box scrolls on its own on small screens. If the reader scrolled it away
// from the evidence buttons, scroll only that box, and only as far as needed, so the
// focused button's text shows. The message list keeps its reading position.
function revealInGuard(node) {
  const guard = document.getElementById("guard");
  if (!node.isConnected || !guard.contains(node)) return;
  for (let box = node.parentElement; box; box = box.parentElement) {
    const scrolls = /(auto|scroll)/.test(getComputedStyle(box).overflowY) && box.scrollHeight > box.clientHeight;
    if (scrolls) {
      const b = box.getBoundingClientRect(), n = node.getBoundingClientRect();
      if (n.top < b.top) box.scrollTop -= b.top - n.top + 4;
      else if (n.bottom > b.bottom) box.scrollTop += n.bottom - b.bottom + 4;
    }
    if (box === guard) break;
  }
}

// ---- tin ----
function imageNode(part, tin) {
  if (imageNodes.has(part.url)) return imageNodes.get(part.url);
  if (!images.has(part.url)) {
    images.set(part.url, fetch(part.url).then((r) => {
      if (!r.ok) throw new Error(String(r.status));
      return r.blob();
    }).then((blob) => URL.createObjectURL(blob)));
  }
  // No name on the picture before it is there, or the browser draws a broken picture with that name.
  const img = el("img", { class: "photo", alt: "", title: part.ten });
  const holder = el("button", { type: "button", class: "photo-box", title: "Xem ảnh lớn" }, img);
  imageNodes.set(part.url, holder);
  img.addEventListener("load", () => { img.alt = part.ten; });
  images.get(part.url).then((src) => {
    img.src = src;
    holder.addEventListener("click", () => openLightbox(src, part, tin));
  }).catch(() => { images.delete(part.url); imageNodes.delete(part.url); holder.replaceChildren(el("span", { class: "small muted" }, "Không tải được ảnh")); });
  return holder;
}

function fileCard(part, note) {
  if (part.byte_loi) {
    return el("div", { class: "file-card broken", title: "Máy chủ không còn byte đúng của tệp này" },
      el("span", { class: `file-icon ${part.dang}` }, "!"),
      el("span", { class: "file-meta" }, el("span", { class: "file-name" }, shownName(part)),
        el("span", { class: "small" }, `${fmtSize(part.kich_thuoc)} · ${part.byte_loi === "thieu" ? "không còn dữ liệu trong kho" : "dữ liệu trong kho bị hỏng"}`)));
  }
  const icon = part.dang === "pdf" ? "PDF" : (part.ten.split(".").pop() || "tệp").slice(0, 4).toUpperCase();
  return el("a", { class: "file-card", href: `${part.url}&tai=1`, download: part.ten, title: `Tải ${shownName(part)}` },
    el("span", { class: `file-icon ${part.dang}` }, icon),
    el("span", { class: "file-meta" }, el("span", { class: "file-name" }, shownName(part)),
      el("span", { class: "small" }, `${fmtSize(part.kich_thuoc)} · Tải về`),
      note ? el("span", { class: "small muted" }, note) : null));
}

// Play audio and video inline when supported, otherwise
// offer a downloadable file. Cache elements by URL to preserve playback.
function mediaNode(part) {
  if (part.byte_loi) return fileCard(part);
  if (mediaNodes.has(part.url)) return mediaNodes.get(part.url);
  const tag = part.dang === "video" ? "video" : "audio";
  const voice = part.nguon === "ghi_am";
  const player = el(tag, { controls: true, preload: "metadata", src: part.url, playsinline: tag === "video", title: shownName(part) });
  if (voice) ChatCore.measureVoice(player);
  if (player.canPlayType(part.kieu) === "") {
    const card = fileCard(part, "Trình duyệt này không phát được định dạng này");
    mediaNodes.set(part.url, card);
    return card;
  }
  const box = el("div", { class: `media ${tag}${voice ? " voice" : ""}` },
    voice ? el("div", { class: "media-head" }, icon("mic"), "Tin thoại") : null,
    player,
    el("div", { class: "media-meta small" }, voice ? null : el("span", { class: "file-name" }, part.ten),
      el("span", { class: "muted" }, `${fmtSize(part.kich_thuoc)} ·`), el("a", { href: `${part.url}&tai=1`, download: part.ten }, "Tải về")));
  player.addEventListener("error", () => {
    const card = fileCard(part, "Trình duyệt không phát được tệp này");
    mediaNodes.set(part.url, card);
    if (box.isConnected) box.replaceWith(card);
  });
  mediaNodes.set(part.url, box);
  return box;
}

function partNode(p, tin) {
  if (p.dang === "anh" && !p.byte_loi) return imageNode(p, tin);
  if ((p.dang === "am_thanh" || p.dang === "video") && feature("media")) return mediaNode(p);
  return fileCard(p);
}

// Render links as styled text without href and preview domain and address on click.
function captionNode(textValue, links, tin) {
  if (!links || !links.length) return el("div", { class: "caption" }, textValue);
  const hosts = [...new Set(links.map((x) => x.mien).filter(Boolean))];
  return el("div", { class: "caption" },
    ChatCore.splitLinks(textValue, links).map((s) => (s.url
      ? el("a", { href: "#", class: "msg-link", title: `Liên kết tới ${s.mien || "?"} · bấm để xem trước khi mở`, onclick: (e) => { e.preventDefault(); e.stopPropagation(); openLink(s.url, s.mien, tin); } }, s.url)
      : s.chu)),
    el("div", { class: "link-hosts" }, hosts.map((h) => el("span", { class: "link-host", title: "Tên miền của liên kết (Lab không mở trang này)" }, icon("link"), h))));
}

function quoteNode(m) {
  const q = ChatCore.quoteView(m.tra_loi, nameOf);
  if (!q) return null;
  return el(q.dieu_huong ? "button" : "div", {
    type: q.dieu_huong ? "button" : null, class: `quote${q.mat ? " lost" : ""}`,
    title: q.dieu_huong ? "Tới tin gốc" : null,
    onclick: q.dieu_huong ? (e) => { e.stopPropagation(); jump(m.tra_loi.tin); } : null,
  }, el("span", { class: "q-title" }, glyphText(q.tieu_de)),
  el("span", { class: "q-text" }, glyphText(q.chu)), q.ghi_chu ? el("span", { class: "q-note" }, q.ghi_chu) : null);
}

// Show only author and version to destination-only readers.
function forwardNode(m) {
  const f = ChatCore.forwardLabel(m.chuyen_tiep, state.toi.id);
  if (!f) return null;
  const source = m.chuyen_tiep.nguon;
  return el("div", { class: "fwd-label", title: f.ban }, el("span", {}, glyphText(f.tieu_de)),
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
    files.length ? el("div", { class: "files" }, files.map((p) => partNode(p, m.tin))) : null,
    text ? captionNode(text, m.lien_ket, m.tin) : null);
}

function receiptNode(m) {
  if (!m.bien_nhan) return null;
  // A session played from a file shows story time, so the machine times of receipts are left out.
  const r = ChatCore.receiptText(m.bien_nhan, state.ban.ten, state.dang_phat === undefined ? fmtClockSec : null);
  return el("button", { type: "button", class: `receipt ${r.muc}`, title: r.chi_tiet, onclick: () => toast(r.chi_tiet, "info") },
    icon(r.muc === "gui" ? "check" : "doubleCheck") || (r.muc === "gui" ? "✓ " : "✓✓ "), r.nhan, r.ban_cu ? el("span", { class: "muted" }, ` · ${r.ban_cu}`) : null);
}

// A reader away from the end keeps their place when a redraw adds or changes something above it.
// The message with the open menu or the edit box is the one to hold, or else the first one in sight.
function heldRow(box) {
  const b = box.getBoundingClientRect();
  if (!b.height) return null;
  const rows = [...box.querySelectorAll(".bubble-row")].filter((x) => { const r = x.getBoundingClientRect(); return r.bottom > b.top && r.top < b.bottom; });
  const row = rows.find((x) => x.dataset.tin === String(menuFor ?? editing)) || rows[0];
  if (!row) return null;
  return menuAt && menuAt.tin === row.dataset.tin ? menuAt : { tin: row.dataset.tin, top: row.getBoundingClientRect().top };
}

// Put a held message back where it was. Under an open menu it must not move at all, so when the list is too short to
// scroll that far it gets spare room until the menu closes.
function keepRow(box, held) {
  const row = [...box.children].find((x) => x.dataset.tin === held.tin);
  if (!row) return;
  const off = () => row.getBoundingClientRect().top - held.top;
  if (Math.abs(off()) >= 1) box.scrollTop += off();
  const rest = off();
  if (menuFor !== null && Math.abs(rest) >= 1) {
    const { paddingTop, paddingBottom } = getComputedStyle(box);
    if (rest < 0) box.style.paddingTop = `${parseFloat(paddingTop) - rest}px`;
    else {
      const gap = box.getBoundingClientRect().bottom - box.lastElementChild.getBoundingClientRect().bottom - parseFloat(paddingBottom);
      box.style.paddingBottom = `${parseFloat(paddingBottom) + Math.max(0, gap) + rest}px`;
    }
    box.scrollTop += off();
  }
  lastTop = box.scrollTop;   // Our own move, not the reader's.
}

// Show the whole edit box, buttons included, and move the list no further than that takes.
function showEditor() {
  const node = messagesBox.querySelector(".editor");
  if (!node || !messagesBox.clientHeight) return;
  const list = messagesBox.getBoundingClientRect(), room = 8;
  const above = list.top + room - node.getBoundingClientRect().top;
  if (above > 0) messagesBox.scrollTop -= above;
  const below = node.getBoundingClientRect().bottom + room - list.bottom;   // Last, so the buttons win in a very low window.
  if (below > 0) messagesBox.scrollTop += below;
  lastTop = messagesBox.scrollTop;
}

function emptyText() {
  // Only a scenario has dang_phat. There a conversation can stay empty while the other one already has messages.
  if (state.dang_phat !== undefined && state.cac_hoi_thoai?.some((c) => c.id !== state.hoi_thoai && c.tin_cuoi)) {
    return "Chưa có tin nào trong cuộc này.";
  }
  if (!state.dang_phat) return "Chưa có tin nào. Hãy nhắn một câu tự nghĩ hoặc gửi một tệp hư cấu.";
  return EMBED ? "Bấm “Tự chạy” hoặc “Tin tiếp” để bắt đầu." : "Đang chờ bước đầu tiên.";
}

function renderMessages() {
  const box = document.getElementById("messages");
  // A refresh replaces the menu, even while the keyboard is inside it.
  const active = document.activeElement;
  const focusedRow = active.closest(".bubble-row");
  const menuIndex = focusedRow ? [...focusedRow.querySelectorAll(".more, .menu button, .menu input")].indexOf(active) : -1;
  const rowFocused = active === focusedRow ? focusedRow.dataset.tin : null;   // Evidence message focused from the warning.
  noteScroll();
  if (menuFor !== null && !state.tin.some((m) => m.tin === menuFor && !m.thu_hoi)) menuFor = null;   // Recalled under its open menu.
  const atBottom = resetScroll || (followEnd && !holding());
  const held = atBottom ? null : heldRow(box);
  if (menuFor === null) menuAt = null;
  // A redraw that changes no height leaves a reader a few pixels from the end where they are.
  const rested = !resetScroll && farFromEnd() < 8 ? box.scrollHeight : null;
  resetScroll = false;
  box.removeAttribute("aria-busy");
  // An open edit box is never taken out of the page, so its words, caret and half-typed letters survive every redraw.
  const kept = editing === null ? null : box.querySelector(".editor")?.closest(`.bubble-row[data-tin="${CSS.escape(String(editing))}"]`);
  for (const node of [...box.childNodes]) if (node !== kept) node.remove();
  const place = (node) => { if (kept && !keptPlaced) kept.before(node); else box.append(node); };
  let keptPlaced = false;
  if (!state.tin.length) box.append(el("div", { class: "empty small" }, emptyText()));
  // Lab marks: platform lines, edits and the live/replay divider go in mốc order between messages. They carry no
  // message key, so focus and receipt code that scans rows by data-tin skips them.
  const marks = labMarks();
  // Each line comes from the Lab page and says how the selected version handled the mốc after it, or when it was chosen.
  const queue = marks ? [...marks.lines] : [];
  const flush = (upTo) => {
    while (queue.length && queue[0].at < upTo) {
      const { mark, item } = queue.shift();
      if (mark) place(el("div", { class: `moc-divider${mark.mode ? "" : " chon"}`, role: "separator" }, el("span", {}, mark.text)));
      else place(el("button", { type: "button", class: `sys-line${item.moc === marks.chon ? " moc-on" : ""}${marks.stale ? " stale" : ""}`, dataset: { moc: item.moc },
        title: `Mở mốc ${item.moc} trong Inspector${item.rv ? " · cần xét lại" : ""}`, onclick: pickMoc(item.moc) }, el("span", { class: "moc-no" }, item.rv ? icon("review") : null, `mốc ${item.moc}`), item.dong));
    }
  };
  let previousDay;
  for (const actual of state.tin) {
    const m = (actual.thu_hoi && peek?.tin === actual.tin && beforeRecall.get(actual.tin)) || actual;
    const day = m.luc?.slice(0, 10);
    if (day && day !== previousDay) {
      const date = new Date(day);
      const gap = previousDay ? (date - new Date(previousDay)) / 86400000 : 0;
      const label = date.toLocaleDateString("vi-VN", { timeZone: "UTC", weekday: "long", day: "2-digit", month: "2-digit", year: "numeric" });
      place(el("div", { class: "story-day" }, label, gap === 1 ? " · hôm sau" : gap > 1 ? ` · ${gap} ngày sau` : ""));
      previousDay = day;
    }
    const mark = marks?.sent.get(m.tin) || null;   // The mốc that sent it. Edits have their own lines below.
    if (mark) flush(mark.moc);
    const mine = m.cua_toi;
    const row = el("div", { class: `bubble-row${mine ? " mine" : " peer"}${highlight.has(m.tin) ? " basis" : ""}${backJump && backJump.tin === m.tin ? " flash" : ""}${mark && mark.moc === marks.chon ? " moc-on" : ""}`,
      "aria-current": backJump && backJump.tin === m.tin ? "true" : null, dataset: { tin: m.tin, key: `${m.tin}@${m.ban}` } });
    const open = kept && editing === m.tin;
    if (open) {
      kept.className = row.className;
      kept.dataset.key = row.dataset.key;
      kept.querySelector(".meta").remove();
    } else if (editing === m.tin) {
      const hasFile = (m.phan || []).some((p) => p.loai === "tep");
      const edit = chatUi.get(draftKey("edit"));
      const area = el("textarea", { rows: 3, "aria-label": hasFile ? "Sửa chú thích" : "Sửa tin nhắn",
        placeholder: hasFile ? "Chú thích (có thể để trống)" : "" },
        edit?.tin === m.tin ? edit.text : m.noi_dung);
      area.addEventListener("input", () => chatUi.set(draftKey("edit"), { tin: m.tin, text: area.value }));
      row.append(el("div", { class: "editor" }, area, el("div", { class: "acts" },
        el("button", { type: "button", class: "small", onclick: () => { clearEdit(); lastSignature = ""; render(); } }, "Hủy"),
        el("button", { type: "button", class: "small primary", onclick: () => saveEdit(m.tin, area.value) }, "Lưu"))));
      setTimeout(() => {   // The caret starts after the last word, and that end of a long text is in sight.
        if (onScreen()) area.focus({ preventScroll: true });
        area.setSelectionRange(area.value.length, area.value.length);
        area.scrollTop = area.scrollHeight;
      }, 0);
    } else {
      row.append(el("div", { class: "bubble-line" }, bubbleBody(m),
        actual.thu_hoi || state.dang_phat ? null : el("button", { type: "button", class: "more", "aria-expanded": String(menuFor === m.tin), title: "Tùy chọn", "aria-label": "Tùy chọn cho tin này", onclick: (e) => {
          e.stopPropagation();
          menuFor = menuFor === m.tin ? null : m.tin;
          lastSignature = "";
          render();
          if (e.detail === 0) {
            const current = [...box.children].find(item => item.dataset.tin === String(m.tin));
            current?.querySelector(".menu button, .menu input, .more[aria-expanded=false]")?.focus();
          }
        } }, icon("more") || "⋯")));
      if (menuFor === m.tin && !actual.thu_hoi) row.append(messageMenu(m));
    }
    (open ? kept : row).append(el("div", { class: "meta" },
      el("span", { title: `${m.tin} · bản ${m.ban}` }, messageClock(m)),
      m.luc_thu_hoi ? el("span", {}, "Thu hồi lúc " + m.luc_thu_hoi.slice(11, 16) + " ngày " +
        m.luc_thu_hoi.slice(0, 10).split("-").reverse().join("/")) : null,
      mark ? el("button", { type: "button", class: `moc-badge${mark.rv ? " rv" : ""}${marks.stale ? " stale" : ""}`, title: `Mở mốc ${mark.moc} trong Inspector${m.ban > 1 ? " · lúc gửi, trước khi sửa" : ""}${mark.rv ? " · cần xét lại" : ""}`,
        onclick: pickMoc(mark.moc) }, mark.rv ? icon("review") : null, `mốc ${mark.moc}`) : null,
      highlight.has(m.tin) ? el("span", { class: "basis-tag" }, "căn cứ") : null,   // In words: a ring alone would be lost under the focus ring.
      m.da_sua ? el("span", {}, "đã sửa") : null,
      receiptNode(m),
      (m.da_chuyen_tiep || []).map((f) => el("button", { type: "button", class: "fwd-sent", disabled: f.thu_hoi,
        title: f.thu_hoi ? "Bản sao bạn chuyển tiếp đã được thu hồi riêng" : `Mở bản sao trong hội thoại với ${f.toi}`,
        onclick: (e) => { e.stopPropagation(); switchConversation(f.hoi_thoai, f.tin); } },
      icon("forward"), f.toi, f.thu_hoi ? " · đã thu hồi" : null))));
    if (open) keptPlaced = true; else place(row);
  }
  flush(Infinity);
  const others = state.tin.filter((m) => !m.cua_toi).length;
  if (otherCount !== null && others > otherCount && !atBottom) unseenNew += others - otherCount;
  otherCount = others;
  box.style.padding = "";
  if (atBottom) { if (box.scrollHeight !== rested) toEnd(); unseenNew = 0; }
  else if (held) { keepRow(box, held); if (!holding()) noteScroll(); }
  if (editing !== null && !kept) showEditor();   // Once open, the reader may scroll away from it.
  placeMenu();
  if (menuIndex >= 0) {
    const row = [...box.children].find(item => item.dataset.key === focusedRow.dataset.key);
    const same = row?.querySelectorAll(".more, .menu button, .menu input")[menuIndex];
    if (same) same.focus({ preventScroll: true }); else focusRow(focusedRow.dataset.tin);   // Recalled: it has no button any more.
  }
  if (rowFocused) {
    const row = [...box.children].find(item => item.dataset.tin === rowFocused);
    row?.setAttribute("tabindex", "-1");
    row?.focus({ preventScroll: true });
  }
  renderPill();
  observeRows();
  if (pendingJump) {
    const target = pendingJump;
    pendingJump = null;
    requestAnimationFrame(() => { const ok = jump(target); if (embedReport === target) { embedReport = null; reportJump(target, ok); } });
  }
}

function renderPill() {
  const pill = document.getElementById("newpill");
  pill.hidden = !unseenNew;
  pill.replaceChildren(...nodes(icon("down"), unseenNew > 1 ? `${unseenNew} tin mới` : "Tin mới"));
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
    // Forwarded copies are immutable and independently withdrawable.
    if (!m.chuyen_tiep) items.push(el("button", { type: "button", onclick: () => {
      menuFor = null;
      editing = m.tin;
      chatUi.set(draftKey("edit"), { tin: m.tin, text: m.noi_dung || "" });
      lastSignature = "";
      render();
    } }, !files.length ? "Sửa" : m.noi_dung ? "Sửa chú thích" : "Thêm chú thích"));
    items.push(el("button", { type: "button", onclick: () => { menuFor = null; withdraw(m.tin); } }, "Thu hồi"));
  }
  if (EMBED && labCore) items.push(el("button", { type: "button", onclick: () => { menuFor = null; lastSignature = ""; render(); toLab({ type: "lab-inspector", tin: m.tin, ban: m.ban }); } }, "Xem trong Inspector"));
  if (!state.cac_hoi_thoai) items.push(el("span", { class: "small muted" }, "Chuyển tiếp cần phiên 3 người."));
  return el("div", { class: "menu", onclick: (e) => e.stopPropagation() }, items);
}

function closeMenu() {
  if (menuFor === null) return;
  menuFor = null;
  lastSignature = "";
  if (state) render();
}
document.addEventListener("click", closeMenu);
window.addEventListener("blur", closeMenu);   // A press in the Lab page around this frame.
window.addEventListener("resize", () => { menuAt = null; placeMenu(); });

// The menu floats over the list, so opening and closing it never moves a message. It goes under the message, or above
// it, or beside its button when the message is taller than the list, and always stays inside the window in full.
// Once open it keeps its place, whatever arrives, until the reader scrolls or the window changes size.
let menuGone = 0;
let menuAt = null;   // { tin, top, y }: where the message and its menu are on screen.
function placeMenu() {
  cancelAnimationFrame(menuGone);
  const menu = messagesBox.querySelector(".menu");
  const list = messagesBox.getBoundingClientRect();
  if (!menu || !list.height) return;
  const line = menu.parentElement.querySelector(".bubble-line");
  const more = line.querySelector(".more").getBoundingClientRect(), bubble = line.querySelector(".bubble").getBoundingClientRect();
  if (more.bottom <= list.top || more.top >= list.bottom) {   // Its message was scrolled away.
    menuGone = requestAnimationFrame(closeMenu);
    return;
  }
  const w = menu.offsetWidth, h = menu.offsetHeight, edge = 8;
  const spots = [bubble.bottom + 4, bubble.top - 4 - h, more.bottom + 4, more.top - 4 - h];
  const free = (from, to) => spots.find((y) => y >= from && y + h <= to);
  const row = menu.parentElement, rowTop = row.getBoundingClientRect().top;
  const kept = menuAt && menuAt.tin === row.dataset.tin && menuAt.y >= edge && menuAt.y + h <= innerHeight - edge ? menuAt.y : null;
  const top = kept ?? free(list.top + 4, list.bottom - 4) ?? free(edge, innerHeight - edge) ?? Math.max(edge, Math.min(spots[0], innerHeight - edge - h));
  if (kept === null) menuAt = { tin: row.dataset.tin, top: rowTop, y: top };
  const left = row.classList.contains("mine") ? bubble.right - w : bubble.left;
  menu.style.top = `${top}px`;
  menu.style.left = `${Math.max(edge, Math.min(left, innerWidth - edge - w))}px`;
}

async function act(path, body, okText) {
  // The Lab page hides Inspector data derived from sources while a message is being recalled.
  const access = path === "thu_hoi";
  if (access) toLab({ type: "lab-quyen", pha: "truoc" });
  try { return await actNow(path, body, okText); } finally { if (access) toLab({ type: "lab-quyen", pha: "sau" }); }
}

async function actNow(path, body, okText) {
  try {
    const result = await api(`${BASE}/${path}`, { ma_yeu_cau: requestId(), ...body });
    if (okText) toast(okText, "ok");
    await refresh();
    return result;
  } catch (error) {
    // The edit box explains a recall when it closes. A lost reply does not imply a rejected send.
    if (error.name === "NetworkError") toast(error.message + " Chưa nhận được xác nhận. Hãy thử lại khi có kết nối.");
    else if (path !== "sua" || error.code !== "tin_da_thu_hoi") toast("Không thực hiện được: " + error.message);
    await refresh();
    return null;
  }
}

// Phase 3 forwarding
function canForward(m) {
  return feature("chuyen_tiep") && !m.thu_hoi && (m.phan || []).length > 0
    && (state.cac_hoi_thoai || []).some((c) => c.id !== state.hoi_thoai);
}

function partPreview(p) {
  if (p.loai === "chu") return p.noi_dung.length > 90 ? p.noi_dung.slice(0, 89) + "…" : p.noi_dung;
  const name = shownName(p);
  return name === p.ten ? `${p.ten} · ${fmtSize(p.kich_thuoc)}` : fmtSize(p.kich_thuoc);   // The label already says voice.
}

// Choose the destination and exact parts to copy. If the source version changes,
// the server rejects the stale request.
function openForward(m) {
  menuFor = null;
  lastSignature = "";
  render();
  const source = { tin: m.tin, ban: m.ban, phan: m.phan };   // Snapshot the displayed version when opening the dialog.
  const others = state.cac_hoi_thoai.filter((c) => c.id !== state.hoi_thoai);
  let dest = others.length === 1 ? others[0].id : null;
  const choices = ChatCore.forwardDefaults(source);
  for (const c of choices) if (source.phan.find((p) => p.ma === c.ma).byte_loi) c.chon = false;
  const author = m.cua_toi ? "bạn" : nameOf(m.nguoi_gui);
  const forwardBody = retryBody();
  let busy = false;
  const onKey = (e) => { if (e.key === "Escape") { e.preventDefault(); close(); } };
  // The menu button that opened the dialog was redrawn: return focus to this message's
  // current options button instead of leaving it on the page body.
  const close = () => {
    bg.remove();
    document.removeEventListener("keydown", onKey);
    overlay = null;
    if (keyboardHere() && (document.activeElement === document.body || !document.activeElement)) {
      document.querySelector(`.bubble-row[data-tin="${CSS.escape(String(source.tin))}"] .more`)?.focus({ preventScroll: true });
    }
  };
  const bg = el("div", { class: "lightbox link-modal", onclick: (e) => { if (e.target === bg) close(); } });
  const submit = async () => {
    const body = ChatCore.forwardBody(source, choices, dest);
    if (!body || busy) return;
    const target = others.find((c) => c.id === dest);
    busy = true;
    if (overlay) overlay.busy = true;
    draw();
    try {
      await api(`${BASE}/chuyen_tiep`, forwardBody(body));
      toast(`Đã chuyển tiếp tới ${target.ban.ten}`, "ok");
      if (bg.isConnected) close();
    } catch (error) {
      if (error.name === "NetworkError") toast(error.message + " Chưa nhận được xác nhận. Hãy bấm lại trong hộp này.");
      else toast("Không chuyển tiếp được: " + (error.code === "tin_goc_da_thu_hoi" ? "tin gốc vừa bị thu hồi." : error.message));
      if (!bg.isConnected) { /* Closed meanwhile, by the reader or by the recall. */ }
      else if (error.code === "tin_goc_da_doi" || error.code === "tin_goc_da_thu_hoi") close();
      else { busy = false; if (overlay) overlay.busy = false; draw(); }
    }
    lastSignature = "";
    await refresh();
  };
  const draw = () => {
    const focused = document.activeElement;
    bg.replaceChildren(el("div", { class: "fwd-dialog", role: "dialog", "aria-label": "Chuyển tiếp tin" },
      el("b", {}, "Chuyển tiếp tin"),
      el("div", { class: "small muted" }, "Gửi tới"),
      el("div", { class: "fwd-dest" }, others.map((c) => el("label", { class: dest === c.id ? "on" : null },
        el("input", { type: "radio", name: "fwd-dest", value: c.id, checked: dest === c.id, onchange: () => { dest = c.id; draw(); } }),
        el("span", { class: `avatar sm ${c.ban.id}` }, c.ban.ten.slice(0, 1).toUpperCase()), c.ban.ten))),
      el("div", { class: "small muted" }, "Phần sẽ sao chép (người nhận chỉ thấy đúng các phần này)"),
      choices.map((c) => {
        const p = source.phan.find((x) => x.ma === c.ma);
        return el("label", { class: "fwd-part" },
          el("input", { type: "checkbox", value: c.ma, checked: c.chon, disabled: !!p.byte_loi, onchange: () => { c.chon = !c.chon; draw(); } }),
          el("span", { class: "grow" }, el("b", {}, partLabel(p)), " ", el("span", { class: "muted" }, partPreview(p)),
            p.byte_loi ? el("span", { class: "too-big small" }, " · máy chủ không còn byte đúng, không sao được") : null));
      }),
      el("div", { class: "small muted" }, `Người nhận thấy “Chuyển tiếp · tin của ${author === "bạn" ? state.toi.ten : author}”, không mở được tin gốc. Tin gốc sửa hay thu hồi về sau không đổi bản sao.`),
      el("div", { class: "acts" },
        el("button", { type: "button", onclick: close }, "Hủy"),
        el("button", { type: "button", class: "primary", id: "fwd-send", "aria-busy": busy ? "true" : null, disabled: busy || !ChatCore.forwardBody(source, choices, dest), onclick: submit }, steady(busy ? "Đang chuyển…" : "Chuyển tiếp", "Đang chuyển…")))));
    if (focused instanceof HTMLInputElement && !focused.isConnected) {
      const same = [...bg.querySelectorAll("input")].find(input =>
        input.type === focused.type && input.value === focused.value);
      same?.focus({ preventScroll: true });
    }
  };
  draw();
  document.body.append(bg);
  overlay = { tin: source.tin, node: bg, close };
  focusOverlay(bg, bg.querySelector("input"));
  document.addEventListener("keydown", onKey);
}

async function saveEdit(tin, value) {
  const key = draftKey("edit");
  const result = await sendDraft("sua", { tin, noi_dung: value });
  if (result && chatUi.get(key)?.tin === tin && chatUi.get(key).text === value) {
    chatUi.set(key, null);
    if (editing === tin && key === draftKey("edit")) { editing = null; lastSignature = ""; render(); }
  }
}

function withdraw(tin) {
  if (confirm("Thu hồi tin này? Hai người trong cuộc trò chuyện sẽ chỉ thấy \"Tin đã được thu hồi\". Safeguard vẫn giữ nội dung và ghi là đã thu hồi.")) act("thu_hoi", { tin });
}

let overlay = null;   // The box open over the page and the message it shows: { tin, node, close, busy }.
function openLightbox(src, part, tin) {
  toLab({ type: "lab-user" });
  const close = () => { bg.remove(); document.removeEventListener("keydown", onKey); overlay = null; };
  const onKey = (e) => { if (e.key === "Escape") close(); };
  const bg = el("div", { class: "lightbox", onclick: close },
    el("img", { src, alt: part.ten }),
    el("div", { class: "lb-bar", onclick: (e) => e.stopPropagation() }, el("span", {}, part.ten),
      el("a", { href: `${part.url}&tai=1`, download: part.ten }, "Tải về"),
      el("button", { type: "button", onclick: close }, "Đóng")));
  document.body.append(bg);
  overlay = { tin, node: bg, close };
  focusOverlay(bg, bg.querySelector("button"));
  document.addEventListener("keydown", onKey);
}

// Show the punycode domain and exact address. Open only the simulated page.
function openLink(url, host, tin) {
  toLab({ type: "lab-user" });
  const close = () => { bg.remove(); document.removeEventListener("keydown", onKey); overlay = null; };
  const onKey = (e) => { if (e.key === "Escape") close(); };
  const copy = async () => {
    try { await navigator.clipboard.writeText(url); copyButton.replaceChildren(steady("Đã sao chép", "Sao chép địa chỉ")); } catch (error) { toast("Không sao chép được: " + error.message); }
  };
  const copyButton = el("button", { type: "button", onclick: copy }, "Sao chép địa chỉ");
  const bg = el("div", { class: "lightbox link-modal", onclick: (e) => { if (e.target === bg) close(); } },
    el("div", { class: "link-dialog", role: "dialog", "aria-label": "Liên kết trong tin" },
      el("b", {}, "Liên kết trong tin"),
      el("div", { class: "small muted" }, "Tên miền"),
      el("div", { class: "link-domain" }, host || ChatCore.linkHost(url) || "(không đọc được)"),
      el("div", { class: "small muted" }, "Địa chỉ đầy đủ"),
      el("div", { class: "mono link-url" }, url),
      el("div", { class: "small" }, "Lab không mở trang ngoài và không tải gì từ địa chỉ này. Ngoài đời, hãy xem kỹ tên miền trước khi bấm, nhất là khi tin giục đăng nhập hay chuyển tiền."),
      el("div", { class: "acts" },
        copyButton,
        el("button", { type: "button", onclick: () => window.open(`/lien-ket?u=${encodeURIComponent(url)}`, "_blank", "noopener") }, "Mở trang mô phỏng"),
        el("button", { type: "button", class: "primary", onclick: close }, "Đóng"))));
  document.body.append(bg);
  overlay = { tin, node: bg, close };
  focusOverlay(bg, bg.querySelector("button.primary"));
  document.addEventListener("keydown", onKey);
}

// Replies
function startReply(m) {
  if (sending) return;
  const files = (m.phan || []).filter((p) => p.loai === "tep");
  replyTo = { tin: m.tin, ban: m.ban, nguoi_gui: m.nguoi_gui, chu: m.noi_dung || ChatCore.fileSummary(files) || "" };
  rememberDraft();
  menuFor = null;
  lastSignature = "";
  render();
  document.getElementById("text").focus();
}

function renderReplyBar() {
  const bar = document.getElementById("replybar");
  const focused = bar.contains(document.activeElement);
  // Judge the source only once this draft's own conversation is loaded; another conversation's messages
  // say nothing about it (#9074: Sỏi → Bút → Sỏi dropped the link while Bút's state was still shown).
  if (replyTo && state && ChatCore.replyStatus(state, conv, replyTo) === "mat") {
    toast("Tin bạn đang trả lời vừa bị thu hồi; tin của bạn sẽ gửi như tin thường.");
    replyTo = null;
    rememberDraft();
    if (focused) text.focus({ preventScroll: true });
  }
  if (!replyTo) { bar.hidden = true; bar.replaceChildren(); return; }
  const loaded = ChatCore.replyStatus(state, conv, replyTo) === "con";
  const source = loaded ? state.tin.find((m) => m.tin === replyTo.tin) : null;
  const edited = source && source.ban > replyTo.ban;
  bar.hidden = false;
  bar.replaceChildren(
    el("div", { class: "rb-text" }, el("b", {}, icon("reply"), `Trả lời ${nameOf(replyTo.nguoi_gui)}`),
      el("span", { class: "q-text" }, loaded ? glyphText(replyTo.chu.length > 100 ? replyTo.chu.slice(0, 99) + "…" : replyTo.chu) : "Đang mở lại tin gốc…"),   // It may have been recalled meanwhile.
      edited ? el("span", { class: "q-note" }, `tin gốc vừa được sửa; bạn đang trả lời bản ${replyTo.ban} bạn đã thấy`) : null),
    el("button", { type: "button", class: "remove", title: "Bỏ trả lời", "aria-label": "Bỏ trả lời", onclick: () => { replyTo = null; rememberDraft(); lastSignature = ""; render(); } }, icon("close") || "✕"));
  if (focused) bar.querySelector(".remove").focus({ preventScroll: true });
}

// Receipts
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

// Mark only the current server-sized batch in flight.
// On transient failure release that batch and back off. Retain successes.
// Multiple tabs are safe because the server deduplicates by message, version, person and level.
let receiptRetryAt = 0, receiptBackoff = 500;
async function flushReceipts() {
  if (!state || !feature("bien_nhan") || flushing || Date.now() < receiptRetryAt || !acting()) return;
  // Inactive phase 3 chats acknowledge only versions in their loaded responses.
  const items = ChatCore.windowReceipts(state, seen, document.visibilityState === "visible", pending, otherViews);
  if (!items.length) return;
  flushing = true;
  try {
    for (const planned of ChatCore.receiptBatches(items, (state.gioi_han && state.gioi_han.bien_nhan_moi_lo) || 200)) {
      if (!acting()) break;   // The operator switched role while this batch was planned.
      const visible = document.visibilityState === "visible";
      const batch = planned.filter((i) => (visible || i.muc !== "doc") && !pending.has(`${i.tin}@${i.ban}:${i.muc}`));
      if (!batch.length) continue;
      const keys = batch.map((i) => `${i.tin}@${i.ban}:${i.muc}`);
      keys.forEach((k) => pending.add(k));
      let result;
      try {
        result = await api(`${BASE}/bien_nhan`, { muc: batch, tab: TAB, hien_thi: document.visibilityState, tieu_diem: document.hasFocus() }, { retries: EMBED ? 0 : 1 });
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
  if (document.visibilityState === "visible" && state) observeRows();   // Recheck visibility when the tab becomes active.
  flushReceipts();
});

// Composer
function renderAttachment() {
  const box = document.getElementById("attachment");
  if (!tray.length) { box.hidden = true; box.replaceChildren(); updateSend(); return; }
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
        el("button", { type: "button", class: "remove", title: "Bỏ tệp", "aria-label": `Bỏ tệp ${file.name}`, onclick: () => removeFile(index) }, icon("close") || "✕"));
    })),
    el("div", { class: "tray-foot small" },
      tray.length > 1 ? el("span", {}, `${tray.length}/${g.tep_moi_tin} tệp · ${fmtSize(check.total)} · gửi đúng thứ tự trên`) : null,
      check.errors.map((e) => el("span", { class: "too-big" }, e)),
      el("span", { class: "muted quota" }, quotaText())));
  updateSend();
}

function setAttachment(file) {
  clearTray();
  if (file) addFiles([file]);
  else renderAttachment();
}

function addFiles(list) {
  if (sending) return;
  const files = [...list];
  if (!files.length) return;
  if (!rich()) { toast("Phiên cũ chỉ có tin chữ."); return; }
  const single = state.gioi_han.tep_moi_tin <= 1;
  if (single) clearTray();
  for (const file of single ? files.slice(0, 1) : files) {
    if (file.size === 0) { toast(`${file.name}: tệp rỗng.`); continue; }
    tray.push({ file, url: /^image\/(png|jpeg|gif|webp)$/.test(file.type) ? URL.createObjectURL(file) : null });
  }
  missingFiles = missingFiles.filter(name => !files.some(f => f.name === name));
  rememberDraft(); showLoss();
  renderAttachment();
  document.getElementById("text").focus();
}

function removeFile(index) {
  if (sending) return;
  const [item] = tray.splice(index, 1);
  if (item && item.url) URL.revokeObjectURL(item.url);
  rememberDraft();
  renderAttachment();
}

function clearTray() {
  for (const item of tray) if (item.url) URL.revokeObjectURL(item.url);
  tray = [];
}

// The send button always keeps its arrow and its size; "sending" is a state (a ring drawn in CSS), not another label.
function sendBusy(label) {
  const button = document.getElementById("send");
  button.disabled = true;
  button.setAttribute("aria-busy", "true");
  button.setAttribute("aria-label", label);
  button.title = label;
}

function updateSend() {
  const button = document.getElementById("send");
  if (sending) return;
  button.removeAttribute("aria-busy");
  button.setAttribute("aria-label", "Gửi");
  const bad = tray.length && state && !ChatCore.trayCheck(tray.map((t) => t.file), state.gioi_han).ok;
  const waiting = !ChatCore.sendTarget(state, conv);
  button.disabled = !!bad || waiting;
  button.title = !waiting ? "Gửi" : switchError ? "Chưa tải được hội thoại, chưa gửi được" : "Đang mở hội thoại, chưa gửi được";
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
text.addEventListener("input", rememberDraft);
document.getElementById("composer").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (sending) return;
  // Enter and the button both land here: send only to the conversation the screen shows.
  const target = ChatCore.sendTarget(state, conv);
  if (!target) {
    toast(switchError ? "Chưa gửi: chưa tải được hội thoại vừa chọn. Tin vẫn nằm trong nháp." : "Chưa gửi: hội thoại vừa chọn đang tải. Tin vẫn nằm trong nháp.", "info");
    updateSend();
    return;
  }
  const value = text.value.trim();
  if (!value && !tray.length) return;
  const body = { noi_dung: value };
  const files = tray.map((t) => t.file);
  if (files.length) {
    const check = ChatCore.trayCheck(files, state.gioi_han);
    if (!check.ok) { toast(check.errors[0]); return; }
  }
  sending = true;
  text.readOnly = true;
  sendBusy(files.length ? "Đang gửi tệp…" : "Đang gửi…");
  try {
    if (files.length) {
      body.tep = [];
      for (const file of files) body.tep.push({ ten: file.name, base64: await readBase64(file) });
    }
    if (replyTo) body.tra_loi = { tin: replyTo.tin, ban: replyTo.ban };
    if (target.hoi_thoai) body.hoi_thoai = target.hoi_thoai;   // The conversation on screen, never one still loading.
    rememberDraft();
    const result = await sendDraft("gui", body);
    if (recalledRetry(result)) {
      toast("Tin trước đã gửi rồi thu hồi. Nháp vẫn còn. Bấm Gửi lần nữa để gửi thành tin mới.", "info");
      return;
    }
    if (result) {
      text.value = ""; setAttachment(null); replyTo = null; missingFiles = [];
      rememberDraft(); showLoss(); lastSignature = ""; render(); toEnd();
    }   // Your own message always comes into view.
  } catch (error) {
    toast("Không đọc được tệp: " + error.message);
  } finally {
    sending = false;
    text.readOnly = false;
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
// Esc outside dialogs and menus: close an open message menu (focus back on its button),
// otherwise return from evidence opened in the warning.
document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape" || event.defaultPrevented || document.querySelector(".lightbox")) return;
  if (menuFor !== null) {
    const tin = menuFor;
    event.preventDefault();
    if (unseenNew) followEnd = false;
    menuFor = null;
    lastSignature = "";
    render();
    document.querySelector(`.bubble-row[data-tin="${CSS.escape(String(tin))}"] .more`)?.focus({ preventScroll: true });
    return;
  }
  if (backJump && !event.target.closest?.("textarea, input, .editor")) { event.preventDefault(); returnFromJump(); return; }
  if (EMBED && !event.target.closest?.("textarea, input, .editor")) { event.preventDefault(); toLab({ type: "lab-esc" }); }
});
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
// Follow the end of the list until the reader scrolls up. Being far from the end is not proof of that: a photo that has
// just loaded also leaves the list far from its end, often before the browser reports our own last scroll. Only a place
// higher than the one we left counts as the reader moving.
// An open menu or edit box holds the list still meanwhile; following goes on when it closes.
let followEnd = true, lastTop = 0;
const holding = () => menuFor !== null || (editing !== null && editing !== state.tin.at(-1)?.tin);
const farFromEnd = () => messagesBox.scrollHeight - messagesBox.scrollTop - messagesBox.clientHeight;
function noteScroll() {
  if (!messagesBox.clientHeight) return;   // A role that is not on screen has no layout.
  const top = messagesBox.scrollTop;
  const left = farFromEnd();
  if (top !== lastTop && !(top < lastTop && left < 1)) menuAt = null;   // Moved by the reader, not cut short by a list that shrank.
  if (left < 8) followEnd = true;
  else if (top < lastTop) followEnd = false;
  lastTop = top;
}
function toEnd() {
  messagesBox.scrollTop = messagesBox.scrollHeight;
  if (editing !== null && editing === state.tin.at(-1)?.tin) showEditor();
  followEnd = true;
  menuAt = null;
  lastTop = messagesBox.scrollTop;
}
function keepEnd() {
  noteScroll();
  if (!messagesBox.clientHeight) return;
  if (menuFor !== null && menuAt) keepRow(messagesBox, menuAt);
  else if (followEnd && !holding()) toEnd();
  placeMenu();
}
messagesBox.addEventListener("scroll", () => {
  noteScroll();
  if (unseenNew && farFromEnd() < 8) { unseenNew = 0; renderPill(); }
  placeMenu();
});
if (typeof ResizeObserver !== "undefined") new ResizeObserver(() => {   // The composer or a warning grew, or a phone keyboard opened.
  keepEnd();
  if (messagesBox.querySelector(".editor")?.contains(document.activeElement)) showEditor();
}).observe(messagesBox);
for (const type of ["load", "loadedmetadata"]) messagesBox.addEventListener(type, keepEnd, true);   // Photos and video get their size late.
messagesBox.addEventListener("error", () => requestAnimationFrame(keepEnd), true);   // A player that fails becomes a file card.
document.getElementById("newpill").addEventListener("click", () => {
  toEnd();
  unseenNew = 0;
  renderPill();
});

// Voice capture: request access, record, stop, preview, send or discard.
function micFailed(name) {
  rec = { stage: "loi", text: ChatCore.micError(name) };
  renderRecorder();
}

async function startRecording() {
  if (!onScreen() || (rec && rec.stage !== "loi")) return;
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia || typeof MediaRecorder === "undefined") { micFailed("khong_ho_tro"); return; }
  const mine = { stage: "xin_quyen" };
  rec = mine;
  missingVoice = false;
  showLoss();
  renderRecorder();
  let stream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  } catch (error) {
    if (rec === mine) micFailed(error.name || "loi");
    return;
  }
  if (rec !== mine || !onScreen()) {
    stream.getTracks().forEach((t) => t.stop());
    if (rec === mine) cancelRecording();
    return;
  }   // Canceled while requesting permission.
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
    mine.source.connect(mine.analyser);   // Measure only, without speaker feedback.
    mine.context.resume().catch(() => {});
  } catch { /* Recording and encoded playback checks remain available. */ }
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
  ChatCore.measureVoice(audio);
  audio.addEventListener("error", () => {
    if (rec?.audio !== audio) return;
    URL.revokeObjectURL(url);
    micFailed("phat_lai");
  });
  rec = { stage: "nghe_lai", blob, url, audio, seconds, diagnostic };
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
  const target = ChatCore.sendTarget(state, conv);
  if (!target) { toast(switchError ? "Chưa gửi: chưa tải được hội thoại vừa chọn." : "Chưa gửi: hội thoại vừa chọn đang tải.", "info"); return; }
  sending = true;
  renderRecorder();
  const current = rec;
  const stamp = new Date().toTimeString().slice(0, 8).replace(/:/g, "");
  let base64;
  try { base64 = await readBase64(current.blob); }
  catch (error) {
    sending = false;
    renderRecorder();
    toast("Không đọc được tin thoại: " + error.message);
    return;
  }
  const body = { noi_dung: "", tep: [{ ten: `tin-thoai-${stamp}.${ChatCore.extensionOf(current.blob.type)}`, base64, nguon: "ghi_am" }] };
  if (replyTo) body.tra_loi = { tin: replyTo.tin, ban: replyTo.ban };
  if (target.hoi_thoai) body.hoi_thoai = target.hoi_thoai;
  current.request ||= requestId();
  const result = await act("gui", { ...body, ma_yeu_cau: current.request });
  sending = false;
  if (result && rec === current) {
    if (recalledRetry(result)) {
      current.request = null;
      renderRecorder();
      toast("Tin thoại trước đã gửi rồi thu hồi. Bản ghi vẫn còn. Bấm Gửi tin thoại lần nữa để gửi thành tin mới.", "info");
      return;
    }
    URL.revokeObjectURL(current.url);
    rec = null;
    replyTo = null;
    rememberDraft();
    lastSignature = "";
    render();
    toEnd();
  }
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
  chatUi.set(draftKey("voice"), missingVoice || (!!rec && !["loi", "xin_quyen"].includes(rec.stage)));
  const box = document.getElementById("recorder");
  document.getElementById("mic").classList.toggle("on", !!rec && rec.stage === "dang_thu");
  if (!rec) { box.hidden = true; box.replaceChildren(); return; }
  box.hidden = false;
  if (rec.stage === "xin_quyen") {
    box.replaceChildren(el("span", {}, icon("mic"), "Đang xin quyền dùng micro…"), el("button", { type: "button", class: "small", onclick: cancelRecording }, "Hủy"));
  } else if (rec.stage === "dang_thu") {
    box.replaceChildren(el("span", { class: "rec-dot" }), el("span", {}, "Đang thu "), el("b", { class: "rec-clock" }, "0:00"),
      el("meter", { min: 0, max: 60, value: 0, "aria-label": "Mức tín hiệu micro" }),
      el("span", { class: "rec-level grow" }),
      el("button", { type: "button", class: "small", onclick: cancelRecording }, "Hủy"),
      el("button", { type: "button", class: "small primary", onclick: stopRecording }, icon("stop"), "Dừng"));
    renderRecorderClock();
  } else if (rec.stage === "kiem_tra") {
    box.replaceChildren(el("span", {}, "Đang kiểm tra âm thanh trong tệp…"), el("button", { type: "button", onclick: cancelRecording }, "Hủy"));
  } else if (rec.stage === "nghe_lai") {
    box.replaceChildren(el("span", {}, icon("mic"), ChatCore.fmtDuration(rec.seconds)),
      rec.audio, el("span", {}, rec.diagnostic),
      el("button", { type: "button", class: "small", onclick: cancelRecording, disabled: sending }, "Hủy"),
      el("button", { type: "button", class: "small primary", onclick: sendVoice, disabled: sending, "aria-busy": sending ? "true" : null }, steady(sending ? "Đang gửi…" : "Gửi tin thoại", "Gửi tin thoại")));
  } else {
    box.replaceChildren(el("span", { class: "too-big" }, icon("alert"), rec.text), el("span", { class: "grow" }),
      el("button", { type: "button", class: "small", onclick: () => { rec = null; renderRecorder(); } }, "Đóng"));
  }
}

document.getElementById("mic").addEventListener("click", () => {
  if (rec && rec.stage === "dang_thu") stopRecording();
  else startRecording();
});
window.addEventListener("pagehide", () => {
  if (rec) { missingVoice = chatUi.get(draftKey("voice")); cancelRecording(); showLoss(); }
});

refresh();
// A hidden role in the Lab page polls slowly; it still keeps its drafts and conversation.
let lastPoll = 0;
setInterval(() => {
  if (!embedActive && Date.now() - lastPoll < 2000) return;
  const key = conv || "";
  if (pollingConv === key) return;   // The previous poll for this conversation has not answered yet.
  lastPoll = Date.now();
  pollingConv = key;
  refresh().finally(() => { if (pollingConv === key) pollingConv = undefined; });
}, 400);

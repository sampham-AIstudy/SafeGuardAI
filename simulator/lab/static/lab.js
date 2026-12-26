// Lab session page: one session, one role at a time, one selected Core, one Inspector.
// Each role keeps its own chat frame (token, drafts, files, replies, receipts). The Inspector always shows the
// version the server reports as selected and drops any response that does not name the version and mốc asked for.
// Read access can change at any platform event. Every Lab response carries the permission revision N the server
// checked against (#9076). Records, list snippets, quotes, file-read marks and images are drawn only when their N
// is the newest the page knows and a /quyen check sent after they arrived confirmed it (LabCore.revisions).
// The strip of mốc above Chat, the Dòng mốc view and the mốc marks inside Chat (#9235) carry no source content:
// only event kinds, people, statuses and flags. They are hidden when the Lab page is refused and dimmed while a
// newer permission number is being read.
"use strict";

const SID = decodeURIComponent(location.pathname.split("/").filter(Boolean)[1] || "");
const LAB = `/api/lab/${encodeURIComponent(SID)}`;
const C = LabCore;
const G = C.gate();
const R = C.revisions();
const stepReq = C.single(3000);    // A slow answer (1.8 s) is never cancelled by polling; a stuck one is aborted at 3 s.
const indexReq = C.single(3000);
const ui = uiStore("lab:" + SID);
const WIDE = matchMedia("(min-width: 1100px)");
const query = new URLSearchParams(location.search);

const S = {
  lab: null, core: null, index: null, indexMeta: null, indexError: null, steps: null, stepsMeta: null, step: null, stepKey: null, stepMeta: null, stepError: null,
  revError: null,
  // Content-free overview (strip, Dòng mốc, Chat marks): the newest /moc answer, whatever its confirmation.
  ix: null, ixMeta: null,
  // Answers waiting for their confirmation; promoted to index/step once a check sent after them confirms N.
  indexNext: null, stepNext: null,
  // The Lab page itself was refused (403 without a permission number, e.g. operator access lost).
  denied: null,
  vai: query.get("vai") || ui.get("vai", null),
  open: query.get("i") === "1",
  view: query.get("xem") === "dong" ? "dong" : "chat",
  moc: query.has("moc") && /^\d+$/.test(query.get("moc")) ? Number(query.get("moc")) : null,
  selecting: null, ret: null, all: ui.get("all", false), loc: ui.get("loc", "all"), popOpen: false,
};
let scenario = null;        // Playback of a session opened from a file.
const frames = new Map();   // role id -> iframe
// Inspector image previews: tin.vN.part -> {state, view: "core@moc", tin, ban, phan, start, rev?, at?, url?, text?}.
// Cleared on any change of version, mốc or open state; an image is drawn only under the same rule as records.
const previews = new Map();
const $ = (id) => document.getElementById(id);

function announce(text) {
  const box = $("announce") || document.body.appendChild(el("div", { id: "announce", class: "sr-only", "aria-live": "polite" }));
  box.textContent = text;
}

function writeUrl() {
  const q = new URLSearchParams();
  if (S.vai) q.set("vai", S.vai);
  if (S.open) q.set("i", "1");
  if (S.moc) q.set("moc", String(S.moc));
  if (S.view === "dong") q.set("xem", "dong");
  history.replaceState(null, "", `${location.pathname}?${q}`);
}

const people = () => (S.lab ? S.lab.nguoi : []);
const convs = () => (S.lab ? S.lab.hoi_thoai : []);
const nameOf = (id) => C.personName(people(), id);
const legacy = () => !!(S.lab && S.lab.phien.phien_cu) || !!(S.core && S.core.core_cu);
const selected = () => (S.core ? S.core.dang_chon : null);
// Outside the technical test mode a Lab with no Core shows Chat only (#9200): no control, strip or Inspector.
// The same holds for a session whose processors are gone from this Lab; the bar then says so in one line.
const coreShown = () => C.hasCore(S.core) && !C.chatOnly(S.core);
// The strip, Dòng mốc and Chat marks need a selected version and an open Lab page.
const overview = () => coreShown() && !legacy() && !!selected() && !S.denied && !!S.lab && !!S.lab.phien.lab_moi;
const chatVisible = () => S.view !== "dong" && (!S.open || WIDE.matches);
// The permission gate runs on the page's monotonic clock: a wall-clock change can neither extend nor cut validity.
// One render reads the clock once (renderAt), so list, detail and images never disagree about expiry when a
// render straddles the deadline, and the timer is re-armed from that same instant.
const clock = () => performance.now();
let renderAt = null;
const gateNow = () => renderAt ?? clock();
const shown = (meta) => R.ok(meta, gateNow());

// ---------------- Roles and chat frames ----------------
function post(frame, message) {
  if (frame && frame.contentWindow && frame.dataset.ready === "1") frame.contentWindow.postMessage(message, location.origin);
}

function frameFor(pid) {
  let frame = frames.get(pid);
  if (frame) return frame;
  const role = S.lab.vai[pid];
  const conv = ui.get("conv:" + pid, null);
  frame = el("iframe", { class: "chat-frame", hidden: pid !== S.vai, title: `Chat của ${role.ten}`, dataset: { vai: pid },
    src: `${role.chat}?nhung=1${coreShown() ? "&core=1" : ""}${conv ? "#" + encodeURIComponent(conv) : ""}` });
  frame.addEventListener("load", () => {
    frame.dataset.ready = "1";
    frame._mocSig = null;
    if (pendingChats.delete(pid)) refreshProgress();
    syncActive();
    postMoc();
    const queued = frame._queued;
    frame._queued = null;
    if (queued) post(frame, queued);
  });
  frames.set(pid, frame);
  $("frames").append(frame);
  return frame;
}

// Only the role on screen may report receipts or rendered cards. Other frames stay loaded so their
// drafts survive, but they report nothing on behalf of a person the operator is not acting as.
function syncActive() {
  for (const [pid, frame] of frames) {
    frame.hidden = pid !== S.vai;
    post(frame, { type: "lab-hien", active: pid === S.vai && chatVisible() && document.visibilityState === "visible" });
  }
}

function showRole(pid, { quiet = false } = {}) {
  if (!S.lab.vai[pid]) return;
  const changed = pid !== S.vai;
  if (changed && frames.has(S.vai)) post(frames.get(S.vai), { type: "lab-quiet" });   // Its sound stops with it.
  S.vai = pid;
  ui.set("vai", pid);
  for (const id of Object.keys(S.lab.vai)) frameFor(id);
  syncActive();
  renderRoles();
  writeUrl();
  if (changed) renderOverview();
  if (changed && !quiet) announce(`Đang đóng vai ${nameOf(pid)}`);
}

const unread = new Map();
const pendingChats = new Set();
let coreFailures = 0, coreError = "";
const progressOffline = () => coreFailures >= 2;
const progressPending = entry => entry?.trang_thai === "theo_kip" &&
  (pendingChats.size > 0 || !Number.isInteger(entry.da_xu_ly_den) || (coreMocs()?.at(-1) || 0) > entry.da_xu_ly_den);
const chatProgress = () => ({ ...C.chatProgress(S.core, !!S.denied || progressOffline()),
  failure: progressOffline() ? coreError : "",
  pending: progressPending(C.selectedEntry(S.core)) });
function renderRoles() {
  const { live, noCore } = chatProgress();
  const box = $("roles");
  const order = people().map((p) => p.id).filter((id) => S.lab.vai[id]);
  const next = el("div", { class: "role-list", id: "roles" }, order.map((pid) => {
    const p = people().find((x) => x.id === pid);
    const on = pid === S.vai;
    const count = on ? 0 : unread.get(pid) || 0;
    const role = noCore ? " · vai cần bảo vệ, chưa có Core" : " · vai cần bảo vệ";
    const protection = p.bao_ve ? (live ? " · được Safeguard bảo vệ" : role) : " · không được bảo vệ";
    const title = `Đóng vai ${p.ten}${protection}${count ? ` · ${count} tin chưa xem` : ""}`;
    return el("button", { type: "button", class: `role${on ? " on" : ""}`, "aria-pressed": String(on), dataset: { vai: pid },
      title, "aria-label": title, onclick: () => { if (pid !== S.vai) scenario?.pause(); showRole(pid); } },
    el("span", { class: `avatar ${pid}`, "aria-hidden": "true" }, p.ten.slice(0, 1).toUpperCase()),
    el("span", { class: "role-name" }, p.ten), live && p.bao_ve ? icon("shield", "được bảo vệ") : null,
    count ? el("span", { class: "unread-count", "aria-hidden": "true" }, count > 9 ? "9+" : String(count)) : null);
  }));
  replaceKeepingPlace(box, next);
}

// Shown over the Chat header for four seconds, where it covers no message.
let viewingTimer;
function sayViewing(text) {
  $("viewing").textContent = text;
  clearTimeout(viewingTimer);
  viewingTimer = setTimeout(() => { $("viewing").textContent = ""; }, 4000);
}

// Show a played step. The role on screen stays when it takes part in the step's conversation. Otherwise the
// page goes to A, the first member of both conversations, and stays there. Tells whether the screen changed.
function showStep({ buoc, tin, thu_hoi: recalled, hoi_thoai: conv }) {
  const shown = currentConv(), before = `${S.vai} ${shown}`;
  const role = C.roleForConv(convs(), conv, S.vai);
  const members = convs().find((c) => c.id === conv)?.thanh_vien;   // Only three people have conversations.
  if (role !== S.vai) {
    showRole(role, { quiet: true });
    sayViewing(`Đang xem vai ${nameOf(role)}` + (members ? ` · cuộc với ${nameOf(members.find((id) => id !== role))}` : ""));
  } else if (members && shown !== conv) {
    sayViewing(`Cuộc giữa ${members.map(nameOf).join(" và ")}`);
  }
  const frame = frameFor(S.vai);
  const message = { type: "lab-scenario", tin, recalled, hoi_thoai: conv, buoc };
  if (frame.dataset.ready === "1") post(frame, message);
  else frame._queued = message;
  return before !== `${S.vai} ${conv || currentConv()}`;
}

// What autorun asks of the Chat frames. A voice message plays in the role on screen; stopping reaches every
// frame, because the role may have changed meanwhile.
const chatLink = {
  show: showStep,
  voice(action, { tin, buoc }) {
    const message = { type: "lab-voice", action, tin, buoc };
    if (action === "play") post(frameFor(S.vai), message);
    else for (const frame of frames.values()) post(frame, message);
  },
  close() {
    if (S.view !== "chat") setView("chat");
    if (!chatVisible()) setOpen(false);
    for (const frame of frames.values()) post(frame, { type: "lab-close" });
  },
};

function sendJump(pid, conv, tin) {
  const frame = frameFor(pid);
  const message = { type: "lab-den", hoi_thoai: conv, tin };
  if (frame.dataset.ready === "1") requestAnimationFrame(() => post(frame, message));
  else frame._queued = message;
}

window.addEventListener("message", (event) => {
  if (event.origin !== location.origin) return;
  const pid = [...frames].find(([, f]) => f.contentWindow === event.source)?.[0];
  if (!pid) return;
  const data = event.data || {};
  if (data.type === "lab-unread" && Number.isSafeInteger(data.count) && data.count >= 0) {
    unread.set(pid, data.count);
    if (pid !== S.vai) renderRoles();
  }
  else if (data.type === "lab-pending" && typeof data.pending === "boolean") {
    if (data.pending) pendingChats.add(pid); else pendingChats.delete(pid);
    refreshProgress();
    postMoc();
  }
  else if (data.type === "lab-chat" && typeof data.hoi_thoai === "string") { ui.set("conv:" + pid, data.hoi_thoai); if (pid === S.vai) renderOverview(); }
  else if (data.type === "lab-inspector" && pid === S.vai && typeof data.tin === "string") openAtTin(data.tin, Number.isFinite(data.ban) ? data.ban : null);
  else if (data.type === "lab-moc-chon" && pid === S.vai && Number.isInteger(data.moc) && overview()) showMoc(data.moc);
  else if (data.type === "lab-esc" && pid === S.vai) { if (S.ret) goBack(); }
  else if (data.type === "lab-quyen") accessNotice(data.pha);   // From any role: access is about to change, or did.
  else if (data.type === "lab-den-xong") jumpDone(pid, data);
  else if (pid === S.vai && ["lab-shown", "lab-loaded", "lab-voice", "lab-user"].includes(data.type)) scenario?.fromChat(data);
});

// A role changes read access (permission or withdrawal). Hide everything derived from sources at once and keep it
// hidden until an index read after the change says which access was lost.
function accessNotice(phase) {
  if (phase === "truoc") R.before();
  else if (phase === "sau") R.after();
  else return;
  dropStale();
  renderInspector();
  renderOverview();
  if (phase === "sau") { if (S.open) syncInspector(); else if (overview()) once("meta", loadMeta); pollCore(); }
}

// ---------------- Permission revision ----------------
// Every Lab read goes through here. The revision is recorded before the caller sees the answer, also for
// errors (403/404), so a newer number hides older data at once even when the status poll is failing.
// Any 403 hides every source-derived item synchronously, before the next frame: with a number it is a source
// refused (read the record again later); without one the whole Lab page is refused (deny()).
// Status and X-Lab-Revision are acted on as soon as the HTTP head arrives, before the body is read (#9155): the
// body may come much later, and nothing already known to be stale may stay on screen meanwhile. A 403 head with
// no number blocks the page at once and stops every poll; its reason is filled in when the body arrives.
// A 403 never starts a read again by itself (#9190): the refused image is not asked for again while its body is
// still on the way, and the regular poll reads the rest.
// Every request is bounded (#9190): a stuck answer must not hold one of the browser's few connections per host,
// which Chat needs too. Inspector requests also end when the Inspector closes (signal).
const FETCH_MS = 3000, BLOB_MS = 8000;
function bounded(ms, signal) {
  const timer = AbortSignal.timeout ? AbortSignal.timeout(ms) : null;
  const list = [timer, signal].filter(Boolean);
  return list.length > 1 && AbortSignal.any ? AbortSignal.any(list) : list[0];
}
const aborted = (error) => !!error && error.name === "AbortError";

async function labFetch(path, { body, start, blob = false, signal = null, ms = null } = {}) {
  const t = start || R.tick();
  const sent = clock();
  const init = { cache: "no-store", signal: bounded(ms || (blob ? BLOB_MS : FETCH_MS), signal) };
  if (body !== undefined) Object.assign(init, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const response = await fetch(path, init).catch(requestFailure);
  const header = response.headers.get("X-Lab-Revision");
  const early = C.revisionOf(header, null);
  const refused = response.status === 403;
  if (early !== null) noteRevision(early, t, sent, { reload: !refused });
  if (refused) {
    if (early === null) deny(null);
    else { R.invalidate(); invalidateSources({ reload: false }); }
  }
  const data = blob && response.ok ? await response.blob().catch(requestFailure) : await response.json().catch(error => {
    if (response.ok) {
      if (early === null) noteRevision(null, t, sent);
      requestFailure(error);
    }
    return null;
  });
  const rev = C.revisionOf(header, blob && response.ok ? null : data);
  if (early === null) noteRevision(rev, t, sent, { reload: !refused });   // Number only in the body (or a mismatch: rev is null).
  const at = R.tick();
  if (refused && early === null) deny((data && data.loi) || "loi");
  if (!response.ok) throw Object.assign(new ApiError((data && data.loi) || "loi", response.status), { rev, at });
  if (rev === null) throw Object.assign(new ApiError("khong_co_phien_ban_quyen", response.status), { rev, at });
  return { data, rev, at };
}

let resyncQueued = false, resyncAt = 0;
function noteRevision(rev, t, sent, { reload = true } = {}) {
  if (R.see(rev, t, sent) !== "grew") return;
  // A newer event: everything read under an older number is hidden now and read again.
  R.invalidate();
  invalidateSources({ reload });
}

// Hide every record, snippet, quote, file-read mark and image read before now (synchronously), and read them
// again. Reads are repeated at most every RESYNC_MS; after a 403 (reload: false) only the regular poll reads
// again, so a refusal can never start a loop of requests.
const RESYNC_MS = 300;
function invalidateSources({ reload = true } = {}) {
  const again = dropStale();
  renderInspector();
  renderOverview();
  if (!reload || resyncQueued || S.denied) return;
  if (!S.open) { if (overview()) { resyncQueued = true; setTimeout(() => { resyncQueued = false; if (!S.denied && !S.open) once("meta", loadMeta); }, RESYNC_MS); } return; }
  resyncQueued = true;
  setTimeout(() => {
    resyncQueued = false;
    resyncAt = Date.now();
    if (!S.open || S.denied) return;
    syncInspector();
    for (const p of again) if (p.view === `${selected()}@${S.moc}`) loadPreview(p.tin, p.ban, p.phan, p.id, p.place);
  }, Math.max(0, resyncAt + RESYNC_MS - Date.now()));
}

// ---------------- Lab page refused ----------------
// A 403 without a permission number (operator access lost): drop everything read, stop every poll and probe
// /quyen again after 2, 4, 8, 16, then every 30 s, or when the person presses "Kiểm lại ngay".
// code is null when only the HTTP head has arrived: the page is blocked and every poll stops at once, and the
// reason (and the one toast) follow when the body does.
function deny(code) {
  if (!S.denied) S.denied = { code: null, tries: 0, timer: null, next: 0, checking: false, told: false };
  const d = S.denied;
  if (code) d.code = code;
  R.block(true);
  S.step = null; S.stepKey = null; S.stepMeta = null; S.stepNext = null;
  S.index = null; S.indexMeta = null; S.indexNext = null; S.steps = null; S.stepsMeta = null;
  S.ix = null; S.ixMeta = null;
  clearPreviews();
  renderCore();
  renderInspector();
  renderOverview();
  if (code && !d.told) {
    d.told = true;
    if (coreShown()) toast(code === "can_quyen_dieu_khien" ? "Mất quyền điều khiển Lab. Inspector đã che toàn bộ nội dung nguồn và tạm dừng hỏi máy chủ." : `Máy chủ từ chối trang Lab (403 · ${code}). Inspector đã che toàn bộ nội dung nguồn.`);
  }
  if (!d.timer && !d.checking) planProbe();
}

function planProbe() {
  const d = S.denied;
  if (!d) return;
  const wait = C.denyWait(d.tries);
  d.next = Date.now() + wait;   // Wall time: shown to the person.
  d.timer = setTimeout(() => probeAccess(false), wait);
  renderInspector();
}

async function probeAccess(manual) {
  const d = S.denied;
  if (!d || d.checking) return;
  clearTimeout(d.timer);
  d.timer = null;
  d.checking = true;
  if (!manual) d.tries += 1;
  renderInspector();
  let okay = false;
  try { await labFetch(`${LAB}/quyen`); okay = true; } catch { okay = false; }
  d.checking = false;
  if (S.denied !== d) return;
  if (!okay) { planProbe(); renderCore(); return; }
  // Access is back: read everything again from nothing.
  S.denied = null;
  R.block(false);
  renderCore();
  renderInspector();
  pollCore();
  if (S.open) syncInspector(); else if (overview()) once("meta", loadMeta);
}

// Drop what may no longer be drawn. Returns the previews to ask for again.
function dropStale() {
  if (S.step && R.stale(S.stepMeta)) { S.step = null; S.stepKey = null; S.stepMeta = null; }
  const again = [];
  for (const [id, p] of [...previews]) {
    const old = p.state === "dang" ? p.start <= R.v.floor : p.state === "ok" ? R.stale(p) : p.state === "che" && p.rev < R.v.max;
    if (old) { again.push({ ...p, id }); dropPreview(id); }
  }
  return again;
}

// /quyen checks. What is drawn stays valid for 450 ms (R.validMs minus the safety margin R.marginMs) from the
// moment the confirming check was SENT, so while the Inspector is open a check is sent every CHECK_EVERY ms,
// without waiting for the previous one: answers up to 350 ms late still keep content on screen without gaps.
// A check cannot confirm anything once 450 ms have passed since it was sent, so it is aborted then (#9190): at
// most CHECK_MAX checks really wait on the network, and Chat keeps its connections when /quyen hangs. Closing
// the Inspector aborts every check. A caller that received data at clock "at" gets a check sent after "at".
const CHECK_EVERY = 100, CHECK_MAX = 4, CHECK_TTL = R.validMs - R.marginMs;
let checks = [], lastCheck = -Infinity;
// An expired check is aborted here too (its timer may fire late) but still counts until its request has ended.
function liveChecks() { const now = clock(); for (const c of checks) if (now - c.born >= CHECK_TTL) c.ctl.abort(); return checks; }
function checkRevision(at = R.v.clock, { force = false } = {}) {
  // Closed Inspector: no checks, except one for the list read right before opening it ("Xem trong Inspector").
  if (S.denied || (!S.open && !force)) return Promise.resolve();
  const live = liveChecks();
  const after = live.find((c) => c.start > at);
  if (after) return after.promise;
  if (live.length >= CHECK_MAX) return live.at(-1).promise;   // Saturated: the next tick sends one when a slot frees.
  return sendCheck();
}
function sendCheck() {
  const c = { start: R.tick(), born: clock(), ctl: new AbortController() };
  lastCheck = c.born;
  const timer = setTimeout(() => c.ctl.abort(), CHECK_TTL);
  c.promise = labFetch(`${LAB}/quyen`, { start: c.start, signal: c.ctl.signal })
    // An aborted check (expired or Inspector closed) is not an error: what it would have confirmed simply expires.
    .then(() => { S.revError = null; }, (error) => { if (!aborted(error)) S.revError = C.failText(error); })
    .finally(() => { clearTimeout(timer); checks = checks.filter((x) => x !== c); renderInspector(); });
  checks.push(c);
  return c.promise;
}
function abortChecks() { for (const c of checks) c.ctl.abort(); checks = []; }

// Inspector requests (record, list with its check, images) end when the Inspector closes.
let inspCtl = new AbortController();
const inspSignal = () => inspCtl.signal;

// Periodic work runs once at a time per kind. Each request is aborted after FETCH_MS, so a stuck run (held or
// very slow answer) never stops the polling and never piles up connections.
const STUCK_MS = 3000;
const running = new Map();
function once(name, fn) {
  const cur = running.get(name);
  if (cur && Date.now() - cur.born <= STUCK_MS) return cur.promise;
  const entry = { born: Date.now() };
  entry.promise = Promise.resolve().then(fn).catch(() => {}).finally(() => { if (running.get(name) === entry) running.delete(name); });
  running.set(name, entry);
  return entry.promise;
}

// ---------------- Core selection ----------------
function applyCore(block) {
  const before = selected();
  coreFailures = 0;
  coreError = "";
  S.core = block;
  if (before !== block.dang_chon) {
    // Never keep or show the previous version's records under the new selection.
    S.steps = null; S.stepsMeta = null; S.step = null; S.stepKey = null; S.stepError = null;
    clearPreviews();
    G.bump("buoc");
    if (before !== undefined && before !== null && block.dang_chon) {
      announce(`Core xử lý: ${C.coreName(C.selectedEntry(block))}. Bản này tự xử lý các mốc còn thiếu rồi nhận tin mới.`);
    }
  }
}

function testTag(full, name = "", cls = "label-test") {
  // Required label (#9235): a test kit is not a Core. Never hidden: on a narrow chip whose name already says
  // "Bộ thử", only the repeated word is dropped and "không phải Core" stays on screen.
  const named = /bộ thử/i.test(name || "");
  return el("span", { class: `${cls}${named ? " named" : ""}`, title: full || "Bộ thử có nhãn, không phải Core" },
    el("span", { class: "tag-word" }, "bộ thử"), el("span", { class: "tag-more" }, el("span", { class: "tag-sep" }, " · "), "không phải Core"));
}

function renderCore() {
  const block = S.core;
  const show = coreShown();
  $("corectl").hidden = !show;
  $("toggle").hidden = !show;
  if (!show) {
    if (S.open) setOpen(false);
    if (S.popOpen) setPop(false);
  }
  const state = C.selectionState(block);
  const entry = C.selectedEntry(block);
  const chip = $("corechip");
  const test = block && block.che_do_lab === "kiem_thu";
  chip.className = `core-chip ${state.code}${test ? " test" : ""}`;
  chip.title = entry && state.code === "ok" ? `Core xử lý phiên · ${progress(entry)}` : "Core xử lý phiên";
  chip.replaceChildren(...nodes(
    el("span", { class: "core-name" }, S.selecting ? `Đang đổi sang ${S.selecting.ten}…` : state.text),
    entry && entry.loai === "thu" && !S.selecting ? testTag(entry.nhan, state.text) : null,
    entry && state.code === "ok" && !S.selecting ? el("span", { class: "core-progress" }, progress(entry)) : null,
    icon("down")));
  const strip = $("mode");
  const lines = [];
  if (S.denied && !show) lines.push(["none", "Mất quyền điều khiển Lab. Bạn vẫn nhắn tin được. Muốn điều khiển lại, mở đường dẫn điều khiển in trong cửa sổ máy chủ Lab."]);
  else if (S.denied) lines.push(["none", S.denied.code === "can_quyen_dieu_khien"
    ? "Mất quyền điều khiển Lab (HTTP 403). Đã che nội dung nguồn và ngừng hỏi máy chủ. Mở đường dẫn điều khiển in trong cửa sổ máy chủ Lab."
    : `Máy chủ từ chối trang Lab (HTTP 403${S.denied.code ? ` · ${S.denied.code}` : ", đang đọc lý do"}). Đã che nội dung nguồn và ngừng hỏi máy chủ.`]);
  for (const text of C.faultLines(block)) lines.push(["bad", text]);
  const gone = C.chatOnly(block);
  if (gone === "cu") lines.push(["old", "Phiên này từng dùng một hệ cũ, nay đã tắt. Tin và cảnh báo cũ vẫn còn, bạn vẫn nhắn tin được."]);
  else if (gone === "thu") lines.push(["old", "Phiên này từng chạy bộ thử, nay đã gỡ khỏi Lab. Tin cũ vẫn còn, bạn vẫn nhắn tin được."]);
  if (show) {
    if (state.code === "chua_co_core") lines.push(["none", "Chưa có Core xử lý. Chat vẫn dùng được, không có cảnh báo mới."]);
    else if (state.code === "khong_kha_dung") lines.push(["none", `${block.dang_chon} không có trong Lab này. Lab không tự đổi bản; bản ghi đã lưu vẫn đọc được.`]);
    else if (state.code === "chua_chon") lines.push(["none", "Chưa chọn Core. Chọn một bản ở nút Core để xử lý phiên."]);
  }
  strip.hidden = !lines.length;
  strip.replaceChildren(...lines.map(([kind, text]) => el("div", { class: `strip ${kind}` }, icon("info"), text)));
  if (S.popOpen) renderPop();
  renderRoles();
  renderOverview();
}

function renderPop() {
  const pop = $("corepop");
  const block = S.core;
  if (!block) return;
  const newest = C.newestAvailable(block);
  const list = (block.ds || []).map((d) => {
    const on = d.ma === block.dang_chon;
    const retry = on && d.trang_thai === "loi";
    return el("li", { class: `core-item${on ? " on" : ""}` },
      el("div", { class: "ci-head" }, el("b", {}, C.coreName(d)),
        d.loai === "thu" ? testTag(d.nhan) : null,
        newest && newest.ma === d.ma ? el("span", { class: "tag" }, "mới nhất") : null,
        on ? el("span", { class: "tag on" }, "đang xử lý") : null),
      el("div", { class: "small muted" }, progress(d)),
      d.lich_su_chung_cu ? el("div", { class: "small muted" }, "Kết quả cũ dùng chung lịch sử. Chọn bản này để xử lý lại riêng từng cuộc.") : null,
      on && C.codeChanged(block) ? el("div", { class: "small muted" }, "Mã của bản này đã đổi nên Lab phân tích lại phiên từ đầu.") : null,
      d.loi ? el("div", { class: "small bad" }, `Lỗi ở mốc ${d.loi.moc}: ${d.loi.chi_tiet}`) : null,
      (!on || retry) && d.kha_dung ? el("button", { type: "button", class: "small", disabled: !!S.selecting,
        onclick: () => choose(d) }, retry ? "Thử lại từ mốc lỗi" : "Chọn xử lý") : null);
  });
  const rules = el("details", { class: "pop-more" }, el("summary", {}, "Cách chọn hoạt động"),
    el("ul", { class: "small" },
      el("li", {}, "Mỗi lúc chỉ một bản xử lý phiên. Lần đầu chọn, bản đó tự xử lý từ đầu phiên rồi nhận tin mới; bản bỏ chọn dừng."),
      el("li", {}, "Lab giữ kết quả của bản đang chọn và bản ngay trước đó. Chọn lại bản còn lưu và chưa đổi mã thì chỉ xử lý các mốc còn thiếu. Nếu mã đã đổi hoặc kết quả đã dọn, Lab xử lý lại từ đầu."),
      el("li", {}, "Nền tảng ghi quyết định riêng cho từng bản. Chat không hiện cảnh báo mới cho tin cũ."),
      el("li", {}, "Lab chưa có cách bỏ chọn mọi bản.")));
  const body = el("div", { class: "core-pop", id: "corepop", role: "dialog", "aria-label": "Chọn Core xử lý" },
    el("div", { class: "pop-title" }, "Core xử lý phiên"),
    list.length ? el("ul", { class: "core-list" }, list)
      : el("p", { class: "small" }, "Lab này chưa có bản Core nào khả dụng."),
    block.nhan_che_do ? el("div", { class: "small muted pop-mode" }, block.nhan_che_do) : null,
    keepOpen(ui, "pop-rules", rules));
  body.hidden = false;
  const top = pop.scrollTop;
  const now = replaceKeepingPlace(pop, body);
  if (now !== pop && top) now.scrollTop = top;
}

function setPop(open, refocus = false) {
  S.popOpen = open;
  $("corechip").setAttribute("aria-expanded", String(open));
  $("corepop").hidden = !open;
  if (open) { renderPop(); $("corepop").querySelector("button:enabled")?.focus(); }
  else if (refocus) $("corechip").focus();
}

async function choose(entry) {
  if (S.selecting) return;
  S.selecting = { ma: entry.ma, ten: C.coreName(entry), id: requestId() };
  G.bump("core");   // A status poll that started before the choice must not overwrite it.
  renderCore(); renderInspector();
  try {
    let out;
    for (let attempt = 0; ; attempt++) {   // Network failures retry with the same request ID; the server deduplicates.
      try { out = (await labFetch(`${LAB}/core`, { body: { ma: entry.ma, ma_yeu_cau: S.selecting.id } })).data; break; }
      catch (error) { if (error instanceof ApiError || attempt >= 2) throw error; await new Promise((r) => setTimeout(r, 300 * (attempt + 1))); }
    }
    G.bump("core");
    applyCore(out.core);
  } catch (error) {
    toast(`Không đổi được Core: ${error.message}`);
  } finally {
    S.selecting = null;
    renderCore();
    if (S.open) syncInspector(); else if (overview()) once("meta", loadMeta);
    renderInspector();
  }
}

async function pollCore() {
  if (S.selecting || S.denied) return;
  const seq = G.begin("core");
  let block;
  try { block = (await labFetch(`${LAB}/core`)).data; } catch (error) {
    if (!G.current("core", seq)) return;
    const message = error.name === "NetworkError" ? "Mất kết nối." : error.message;
    coreFailures++;
    if (progressOffline()) scenario?.offline();
    if (progressOffline() && coreError !== message) {
      coreError = message;
      renderCore();
    }
    return;
  }
  if (!G.current("core", seq) || S.selecting) return;
  applyCore(block);
  renderCore();
}

// ---------------- Inspector data ----------------
async function syncInspector() {
  if (S.denied || !coreShown() || legacy() || !S.lab.phien.lab_moi && !S.core.dang_chon) { renderInspector(); return; }
  const jobs = [];
  const core = selected();
  // The record is read in parallel with the list (when a mốc is known), so the time data stays hidden after a
  // new event is one round trip plus one /quyen check.
  const record = core && S.moc ? loadStep(core, S.moc).then(renderInspector) : null;
  if (!S.index || R.stale(S.indexMeta) || S.indexError) jobs.push(loadIndex().then(renderInspector));
  if (core) jobs.push(loadSteps(core));
  await Promise.all(jobs);
  renderInspector();
  renderOverview();
  if (record) await record;
  else if (core && S.moc && selected() === core) await loadStep(core, S.moc);
  renderInspector();
}

// Inspector closed: read the content-free overview only. No /quyen checks: nothing gated is drawn.
async function loadMeta() {
  if (S.denied || !overview()) return;
  const core = selected();
  await Promise.all([loadIx(), loadSteps(core)]);
  renderOverview();
}

async function loadIx() {
  try {
    const got = await labFetch(`${LAB}/moc`);
    if (got.data && got.data.phien === SID && !S.denied) setIx(got.data, got);
  } catch { /* The overview keeps its last answer, dimmed if a newer number is known. */ }
}

function setIx(index, got) {
  if (!S.ixMeta || got.at > S.ixMeta.at) { S.ix = index; S.ixMeta = { rev: got.rev, at: got.at }; }
}

const dropPreview = (id) => { const p = previews.get(id); if (p && p.url) URL.revokeObjectURL(p.url); previews.delete(id); };
function clearPreviews() { for (const id of [...previews.keys()]) dropPreview(id); }

// Resolves to the index read, or null when it failed. It waits in S.indexNext and replaces the one on screen
// only once a /quyen check sent after it arrived confirms its revision (promote()); navigation (openAtTin) may
// use it before that.
function loadIndex({ fresh = false } = {}) {
  return indexReq.run("moc", fresh ? Infinity : R.v.floor + 1, () => R.tick(), async (start) => {
    let got;
    try { got = await labFetch(`${LAB}/moc`, { start, signal: inspSignal() }); }
    catch (error) { if (!aborted(error)) S.indexError = C.failText(error); return null; }
    const index = got.data;
    if (!index || index.phien !== SID || S.denied) return null;
    S.indexError = null;
    setIx(index, got);
    const meta = { rev: got.rev, at: got.at };
    if (!S.indexNext || meta.at > S.indexNext.meta.at) S.indexNext = { index, meta };
    await checkRevision(got.at, { force: fresh });
    promote();
    return index;
  }).promise;
}

// Answers whose revision a later-sent check confirmed replace what is on screen; answers made stale by an
// invalidation are dropped. Runs before every render.
function promote() {
  const now = gateNow();
  const ix = S.indexNext;
  if (ix && R.stale(ix.meta)) S.indexNext = null;
  else if (ix && R.ok(ix.meta, now)) {
    S.indexNext = null;
    if (!S.index || !S.indexMeta || ix.meta.at > S.indexMeta.at || R.stale(S.indexMeta)) {
      S.index = ix.index; S.indexMeta = ix.meta; S.indexError = null;
      if (!S.moc) {
        const core = ix.index.moc.filter((e) => e.giao_core);
        S.moc = (core.at(-1) || ix.index.moc.at(-1) || {}).moc || null;
        writeUrl();
      }
    }
  }
  const st = S.stepNext;
  if (st && (R.stale(st.meta) || st.key !== `${selected()}@${S.moc}`)) S.stepNext = null;
  else if (st && R.ok(st.meta, now)) {
    S.stepNext = null;
    if (!(S.stepKey === st.key && S.stepMeta && S.stepMeta.at > st.meta.at && !R.stale(S.stepMeta))) {
      S.step = st.step; S.stepKey = st.key; S.stepMeta = st.meta; S.stepError = null;
    }
  }
}

async function loadSteps(core) {
  if (!core) return;
  const seq = G.begin("buoc");
  let got;
  try { got = await labFetch(`${LAB}/core/${encodeURIComponent(core)}/buoc`); } catch { return; }
  const steps = got.data;
  if (!G.current("buoc", seq) || !steps.core || steps.core.ma !== core || selected() !== core) return;
  S.steps = steps;
  S.stepsMeta = { rev: got.rev, at: got.at };
}

// One record request in flight. Each poll reuses it unless it started before the last invalidation.
// The answer waits in S.stepNext and replaces the record on screen only once a /quyen check sent after it
// arrived confirms its revision (promote()), so a late answer from before a withdrawal elsewhere is never drawn
// on an expired confirmation, and a confirmed record stays (while its confirmation is valid) until then.
function loadStep(core, moc) {
  const want = { phien: SID, core, moc };
  const key = `${core}@${moc}`;
  return stepReq.run(key, R.v.floor + 1, () => R.tick(), async (start) => {
    try {
      const got = await labFetch(`${LAB}/core/${encodeURIComponent(core)}/moc/${moc}/dau_vao`, { start, signal: inspSignal() });
      const step = got.data;
      if (!C.stepMatches(step, want) || selected() !== core || S.moc !== moc || S.denied) return;
      const meta = { rev: got.rev, at: got.at };
      if (!S.stepNext || S.stepNext.key !== key || meta.at > S.stepNext.meta.at) S.stepNext = { step, key, meta };
      await checkRevision(got.at);
      promote();
    } catch (error) {
      // A 403 already hid everything in labFetch; the regular poll reads again (no loop on refusals).
      if (aborted(error) || selected() !== core || S.moc !== moc) return;
      S.stepError = { key, text: C.failText(error), at: Date.now() };
    }
  }).promise;
}

// The record of the selected version at the viewed mốc, only when its access check is current.
function viewStep() {
  const core = selected();
  if (!core || !S.moc || !S.step || S.stepKey !== `${core}@${S.moc}`) return null;
  // The record and the list are drawn together, both at the newest confirmed revision, so they cannot disagree
  // (#9074 c). If the list cannot be read, the record waits with it and the list error is shown.
  return shown(S.stepMeta) && indexShown() ? S.step : null;
}

function setMoc(moc, { focusStep = false } = {}) {
  if (!moc || moc === S.moc) { if (focusStep) $("step").focus({ preventScroll: true }); return; }
  S.moc = moc;
  writeUrl();
  clearPreviews();
  if (S.stepKey !== `${selected()}@${moc}`) { S.step = null; S.stepKey = null; S.stepError = null; }
  renderInspector();
  renderOverview();
  if (focusStep) $("step").focus({ preventScroll: true });
  const core = selected();
  if (core && !legacy()) loadStep(core, moc).then(renderInspector);
}

const indexShown = () => !!S.index && shown(S.indexMeta);

// ---------------- Overview: strip, Dòng mốc, mốc marks in Chat (content-free) ----------------
// Metadata read under an older number than the newest known is dimmed until read again; nothing is drawn while
// the Lab page is refused.
const overviewStale = () => !S.ixMeta || S.ixMeta.rev !== R.v.max || R.v.hold > 0;

function stepItem(moc) {
  return ((S.steps && S.steps.buoc) || []).find((b) => b.moc === moc) || null;
}

function conversationLabel(ev) {
  return ev && ev.loai !== "mo_hoi_thoai" && convs().length > 1 ? C.convName(convs(), people(), convOfEvent(ev)) + " · " : "";
}

// Processor sources use conversation-local ids. Chat links and the timeline use platform ids.
function platformTin(tin) {
  return viewStep()?.tin_nen_tang?.[tin] || tin;
}
function platformSource(id) {
  return id.replace(/^m[0-9]+/, platformTin);
}
function inputRecall(message) {
  return message && C.recallInStep({ ...message, tin: platformTin(message.tin) }, S.index, S.moc);
}

function convOfEvent(ev) {
  return ev.hoi_thoai || C.convOfTin(S.ix, ev.tin);
}

const currentConv = () => ui.get("conv:" + S.vai, null) || (convs().find((c) => c.thanh_vien.includes(S.vai)) || {}).id || null;

function coreEvents() {
  return ((S.ix && S.ix.moc) || []).filter((e) => e.giao_core);
}

// Progress counted in mốc given to Core, so the chip matches the strip (not every platform event, receipts too).
function coreMocs() {
  return S.ix ? coreEvents().map((e) => e.moc) : null;
}
function progress(entry) {
  if (progressOffline()) return coreError;
  if (progressPending(entry)) return "Chưa rõ đã kiểm tra đến đâu.";
  return C.progressText(entry, coreMocs());
}

// Lines between mốc from how the selected version actually handled each one, plus when it was chosen (#9293).
function modeMarks(list = coreEvents()) {
  const entry = C.selectedEntry(S.core);
  const marks = list.map((ev) => {
    const item = stepItem(ev.moc);
    return { moc: ev.moc, che: item && item.trang_thai !== "chua_xu_ly" ? item.che_do_xu_ly : null };
  });
  return C.modeMarks(marks, C.cutAt(S.core), entry ? entry.ten || entry.ma : "", C.codeChanged(S.core));
}

// Put each mark before the first row past its position; marks past the last row go at the end.
function withMarks(events, marks, draw, row) {
  const out = [];
  let i = 0;
  for (const ev of events) {
    while (i < marks.length && marks[i].at < ev.moc) out.push(draw(marks[i++]));
    out.push(row(ev));
  }
  if (events.length) while (i < marks.length) out.push(draw(marks[i++]));
  return out;
}

// What a recall means for one mốc of the overview, content-free: at the recall itself what happened to the content;
// at the sending and the edits, that a recall came later ("sau đó": the mốc itself knew nothing of it).
function recallMark(ev) {
  if (ev.loai === "thu_hoi_tin") return C.recallState({ kept: ev.giu_noi_dung === true }, C.lastParts(S.ix, ev.tin));
  if (ev.loai !== "tin" && ev.loai !== "sua") return null;
  const later = C.recallAfter(S.ix, ev.tin, ev.moc);
  return later ? `sau đó thu hồi ở mốc ${later.moc}` : null;
}

function cellTitle(ev, c) {
  const label = C.eventLabel(ev, people(), convs());
  const recall = recallMark(ev);
  return `Mốc ${ev.moc} · ${label.title}${recall ? ` · ${recall}` : ""}${c.re ? " · dựng lại" : c.st === "xong" ? " · trực tiếp" : ""} · đầu vào: ${C.cellWord("inp", c.inp)} · nhận định: ${C.cellWord("as", c.as)} · nền tảng: ${C.cellWord("pf", c.pf)}`;
}

// The chip's progress counts Core mốc from the index, so refresh it whenever the overview redraws.
function refreshProgress() {
  const entry = C.selectedEntry(S.core);
  const chip = $("corechip"), span = chip.querySelector(".core-progress");
  if (!entry || !span) return;
  const text = progress(entry);
  if (span.textContent !== text) span.textContent = text;
  chip.title = `Core xử lý phiên · ${text}`;
}

function renderOverview() {
  refreshProgress();
  const on = overview();
  document.body.classList.toggle("has-core", coreShown());
  if (!on && S.view === "dong" && S.core) setView("chat", { quiet: true });   // Wait for /core before leaving xem=dong.
  $("seg").hidden = !on;
  $("dai").hidden = !on || S.view === "dong";
  if (on) { renderStrip(); renderDong(); }
  else replaceKeepingPlace($("moclist"), el("ol", { class: "moc-list", id: "moclist" }));
  postMoc();
}

function renderStrip() {
  if (!strip.away && $("daiscroll").scrollLeft !== strip.left) noteStrip();   // Dragged since the last frame.
  const events = coreEvents();
  const conv = currentConv();
  const cutMark = (m) => el("span", { class: `dai-cut${m.mode ? "" : " chon"}`, title: m.text, "aria-label": m.text, role: "separator" });
  const cols = withMarks(events, modeMarks(), cutMark, (ev) => {
    const c = C.cells(ev, stepItem(ev.moc));
    const other = conv && convOfEvent(ev) && convOfEvent(ev) !== conv;
    const current = S.open && ev.moc === S.moc;
    const title = cellTitle(ev, c);
    return el("button", { type: "button", class: `col${c.re ? " re" : ""}${c.rv ? " rv" : ""}${other ? " other" : ""}${current ? " on" : ""}`,
      dataset: { moc: String(ev.moc) }, title, "aria-label": title, "aria-current": current ? "true" : null, onclick: () => showMoc(ev.moc) },
    el("span", { class: "no" }, String(ev.moc)),   // The triangle is in the row of assessments below it.
    el("i", { class: `c inp ${c.inp}` }), el("i", { class: `c as ${c.as}` }), el("i", { class: `c pf ${c.pf}` }));
  });
  const grid = el("div", { class: "dai-grid", id: "daigrid" },
    events.length ? cols : el("span", { class: "small muted dai-empty" }, S.ix ? "Chưa có mốc giao Core." : "Đang tải mốc…"));
  replaceKeepingPlace($("daigrid"), grid);
  const review = events.filter((e) => C.cells(e, stepItem(e.moc)).rv).length;
  const side = el("div", { class: "dai-side", id: "daiside" },
    el("span", { class: "small muted dai-sum" }, `${events.length} mốc`, review ? [" · ", icon("review", "cần xét lại"), String(review)] : null),
    keepOpen(ui, "dai-help", el("details", { class: "dai-help" },
      el("summary", { title: "Chú giải dải mốc", "aria-label": "Chú giải dải mốc" }, icon("question") || "?"),
      el("div", { class: "dai-legend small" },
        el("p", {}, "Mỗi cột là một mốc giao Core. Ba hàng: Đầu vào · Nhận định · Nền tảng."),
        el("ul", {},
          el("li", {}, el("i", { class: "c inp ok" }), "đủ phần"),
          el("li", {}, el("i", { class: "c inp part" }), "có phần thiếu lúc xử lý hoặc đã gỡ"),
          el("li", {}, el("i", { class: "c inp none" }), "chưa xử lý"),
          el("li", {}, el("i", { class: "c as khong" }), "không có nhận định"),
          el("li", {}, el("i", { class: "c pf khong" }), "không cảnh báo"),
          el("li", {}, el("i", { class: "c pf canh_bao" }), "cảnh báo"),
          el("li", {}, el("span", { class: "lg-re" }), "nền xám: dựng lại"),
          el("li", {}, el("span", { class: "lg-cut" }), "vạch liền: đổi dựng lại/trực tiếp"),
          el("li", {}, el("span", { class: "lg-cut chon" }), "vạch đứt: lúc chọn bản này"),
          el("li", {}, el("span", { class: "lg-rv" }, icon("review")), "cần xét lại: nguồn đã gỡ sau khi xử lý"),
          el("li", {}, el("span", { class: "lg-oth" }), "mờ: hội thoại khác")),
        el("p", { class: "muted" }, "Ô chỉ ghi trạng thái từng phần, không phải kết luận.")))));
  replaceKeepingPlace($("daiside"), side);
  $("dai").classList.toggle("stale", overviewStale());
  $("dai").setAttribute("aria-busy", String(overviewStale()));
  placeStrip();   // Last: the text beside the strip changes its width.
}

// The strip opens at the newest mốc and stays there as mốc arrive. Once the reader drags it elsewhere it holds that
// place until they come back to the end. Picking a mốc for the Inspector brings its column into sight, once.
const strip = { left: 0, end: true, shown: null, away: true };
const stripEnd = (box) => box.scrollWidth - box.clientWidth;
function placeStrip() {
  const box = $("daiscroll");
  strip.away = !box.clientWidth || !coreEvents().length;   // Not on screen (Dòng mốc) or nothing drawn yet.
  if (strip.away) return;
  box.scrollLeft = strip.end ? stripEnd(box) : strip.left;
  const want = S.open ? S.moc : null;
  if (want !== strip.shown) {
    strip.shown = want;
    $("daigrid").querySelector(".col.on")?.scrollIntoView({ block: "nearest", inline: "nearest" });
  }
  noteStrip();
}
function noteStrip() {
  const box = $("daiscroll");
  if (!box.clientWidth || strip.away) return;
  strip.left = box.scrollLeft;
  strip.end = stripEnd(box) - box.scrollLeft < 2;
}
$("daiscroll").addEventListener("scroll", noteStrip, { passive: true });
new ResizeObserver(placeStrip).observe($("daiscroll"));

// Dòng mốc: the whole session as rows (H2 lanes turned into rows, so long sessions scroll down, not sideways).
// Snippets come from the gated index and show only while the Inspector's permission check is current.
function eventsShown() {
  const list = (S.index && S.index.moc) || [];
  return S.all ? list : list.filter((e) => e.giao_core || e.moc === S.moc);
}

function dongEvents() {
  const list = ((S.ix && S.ix.moc) || []).filter((e) => S.all || e.giao_core || e.moc === S.moc);
  const conv = currentConv();
  if (S.loc === "conv" && conv) return list.filter((e) => !convOfEvent(e) || convOfEvent(e) === conv);
  if (S.loc === "xet") return list.filter((e) => C.cells(e, stepItem(e.moc)).rv);
  return list;
}

function renderDong() {
  if (!overview()) return;
  const events = dongEvents();
  const quotes = S.open && indexShown();
  const snippets = new Map(quotes ? S.index.moc.map((e) => [e.moc, C.eventLabel(e, people(), convs()).sub]) : []);
  const conv = currentConv();
  const line = (m) => el("li", { class: `dong-cut${m.mode ? "" : " chon"}`, role: "separator" }, el("span", {}, m.text));
  const rows = withMarks(events, modeMarks(S.all ? S.ix?.moc : undefined), line, (ev) => {
    const label = C.eventLabel(ev, people(), convs());
    const c = C.cells(ev, stepItem(ev.moc));
    const st = ev.giao_core ? C.listState(stepItem(ev.moc) || { trang_thai: "chua_xu_ly" }) : { code: "khong_giao_core", text: "không giao Core" };
    const on = S.open && ev.moc === S.moc;
    const other = conv && convOfEvent(ev) && convOfEvent(ev) !== conv;
    const sub = snippets.get(ev.moc);
    const recall = recallMark(ev);
    return el("li", { class: `${c.re ? "re" : ""}${other ? " other" : ""}` }, el("button", { type: "button", class: `moc-item${on ? " on" : ""}`, "aria-current": on ? "true" : null,
      dataset: { moc: String(ev.moc), key: `moc-${ev.moc}` }, onclick: () => showMoc(ev.moc) },
    el("span", { class: "moc-n" }, el("span", {}, String(ev.moc)), c.rv ? icon("review") : null),
    el("span", { class: "moc-text" }, el("span", { class: "moc-title" }, conversationLabel(ev) + label.title),
      sub ? el("span", { class: "moc-sub" }, sub) : null,
      el("span", { class: "sts" },
        el("span", { class: `st ${st.code}` }, c.rv ? st.text.split(" · ").filter((t) => t !== "cần xét lại").join(" · ") : st.text),   // The mark and the lane already say it.
        recall ? el("span", { class: "st recall" }, recall) : null)),
    ev.giao_core ? [
      el("span", { class: "lane", title: "Đầu vào" }, el("i", { class: `c inp ${c.inp}` }), el("span", { class: "lw" }, C.cellWord("inp", c.inp))),
      el("span", { class: "lane", title: "Nhận định" }, el("i", { class: `c as ${c.as}` }), el("span", { class: "lw" }, C.cellWord("as", c.as))),
      el("span", { class: "lane", title: "Nền tảng" }, el("i", { class: `c pf ${c.pf}` }), el("span", { class: "lw" }, C.cellWord("pf", c.pf)))]
      : el("span", { class: "lane none muted small" }, "không giao Core")));
  });
  replaceKeepingPlace($("moclist"), el("ol", { class: `moc-list${overviewStale() ? " stale" : ""}`, id: "moclist", "aria-busy": String(overviewStale()) },
    rows.length ? rows : el("li", { class: "empty small" }, S.ix ? "Không có mốc nào theo bộ lọc này." : "Đang tải mốc…")));
  const all = coreEvents();
  $("dongsum").replaceChildren(`${all.length} mốc giao Core · `, icon("review", "cần xét lại"), `${all.filter((e) => C.cells(e, stepItem(e.moc)).rv).length}${quotes ? "" : " · trích đoạn hiện khi mở Inspector"}`);
  for (const b of $("filt").querySelectorAll("button")) b.setAttribute("aria-pressed", String(b.dataset.loc === S.loc));
}

// Chat marks: each frame gets the mốc of its own conversations, without any text. Chat draws a small mốc number
// on each message, a line for each platform event, and the line where the selected version went live.
function mocMessage(pid) {
  if (!overview()) return { type: "lab-moc", items: [], core: coreShown() };
  const mine = new Set(convs().filter((c) => c.thanh_vien.includes(pid)).map((c) => c.id));
  const entry = C.selectedEntry(S.core);
  const items = coreEvents().filter((ev) => mine.has(convOfEvent(ev))).map((ev) => {
    const c = C.cells(ev, stepItem(ev.moc));
    return { moc: ev.moc, loai: ev.loai, tin: ev.tin || null, ban: ev.ban || null, hoi_thoai: convOfEvent(ev),
      dong: ev.loai === "tin" ? null : C.systemLine(ev, people()), re: c.re, rv: c.rv };
  });
  return { type: "lab-moc", items, vach: modeMarks(), chon: S.open ? S.moc : null, ten: entry ? entry.ten || entry.ma : "", mo: overviewStale(), core: true };
}

function postMoc() {
  for (const [pid, frame] of frames) {
    if (frame.dataset.ready !== "1") continue;
    const message = { ...mocMessage(pid), progress: chatProgress() };
    const sig = JSON.stringify(message);
    if (frame._mocSig === sig) continue;
    frame._mocSig = sig;
    post(frame, message);
  }
}

function setView(view, { quiet = false } = {}) {
  const next = view === "dong" && overview() ? "dong" : "chat";
  if (next === "dong") scenario?.pause();
  S.view = next;
  document.body.classList.toggle("view-dong", next === "dong");
  $("chatarea").hidden = next === "dong";
  $("dong").hidden = next !== "dong";
  $("v-chat").setAttribute("aria-pressed", String(next === "chat"));
  $("v-dong").setAttribute("aria-pressed", String(next === "dong"));
  writeUrl();
  syncActive();
  if (!quiet) { renderOverview(); announce(next === "dong" ? "Dòng mốc" : "Chat"); }
}

// ---------------- Inspector rendering ----------------
function renderTimeline() {
  const events = eventsShown();
  const select = el("select", { id: "mocsel" }, events.map((ev) => {
    const label = C.eventLabel(ev, people(), convs());
    return el("option", { value: String(ev.moc), selected: ev.moc === S.moc }, `Mốc ${ev.moc} · ${conversationLabel(ev)}${label.title}`);
  }));
  select.addEventListener("change", () => setMoc(Number(select.value)));
  replaceKeepingPlace($("mocsel"), select);
  const list = events.map((e) => e.moc);
  const i = list.indexOf(S.moc);
  $("prev").disabled = i <= 0;
  $("next").disabled = i < 0 || i >= list.length - 1;
  const latest = list.at(-1);
  $("latest").disabled = !latest || latest === S.moc;
}

function renderHead() {
  const block = S.core;
  const entry = C.selectedEntry(block);
  const step = viewStep();
  const head = el("div", { class: "insp-core", id: "icore" },
    el("span", { class: "kicker" }, "Inspector"),
    entry ? el("b", { title: `${progress(entry)} · sự kiện mới nhất: mốc ${block.moc_moi_nhat}` }, C.coreName(entry)) : el("b", {}, C.selectionState(block).text),
    entry && entry.loai === "thu" ? testTag(entry.nhan) : null,
    entry && entry.loai === "that" ? el("span", { class: "label-real" }, "Core") : null,
    entry && entry.kha_dung === false ? el("span", { class: "label-off" }, "không khả dụng · chỉ đọc bản ghi đã lưu") : null,
    step && step.luot ? el("span", { class: "mono small muted luot", title: "Lượt chạy của bản này trong phiên" }, step.luot) : null);
  replaceKeepingPlace($("icore"), head);
  const ev = (S.index && S.index.moc.find((e) => e.moc === S.moc)) || (S.ix && S.ix.moc.find((e) => e.moc === S.moc));
  const label = ev ? C.eventLabel(ev, people(), convs()) : null;
  const item = stepItem(S.moc);
  const c = ev ? C.cells(ev, item) : null;
  const cut = C.cutShown(coreEvents(), C.cutAt(block));
  const status = el("div", { class: "insp-status", id: "istatus" },
    el("div", { class: "insp-moc" }, el("b", {}, S.moc ? `Mốc ${S.moc}` : "—"), label ? ` · ${conversationLabel(ev)}${label.title}` : null),
    el("div", { class: "chips" },
      c && c.st === "xong" ? el("span", { class: `chip ${c.re ? "re" : "live"}` }, !c.re ? "Trực tiếp"
        : C.codeChanged(block) ? "Dựng lại · mã Core đã đổi" : `Dựng lại${cut !== null ? ` · chọn bản sau mốc ${cut}` : ""}`) : null,
      c && c.rv ? el("span", { class: "chip warn" }, icon("review"), "cần xét lại") : null,
      ev && !ev.giao_core ? el("span", { class: "chip" }, "không giao Core") : null,
      entry && entry.trang_thai !== "theo_kip" && entry.kha_dung !== false ? el("span", { class: "chip" }, progress(entry)) : null));
  replaceKeepingPlace($("istatus"), status);
}

function section(key, title, ...body) {
  return el("section", { class: `blk ${key}`, dataset: { key } }, el("h3", {}, title), body);
}

function numbered(key, n, title, aside, ...body) {
  return el("section", { class: `blk ${key}`, dataset: { key } },
    el("h3", {}, el("span", { class: "n" }, String(n)), el("span", { class: "t" }, title), aside ? el("span", { class: "aside" }, aside) : null), body);
}

function fold(key, summary, ...body) {
  return makeFold(ui, key, summary, body);
}

function goButton(tin, key, text = "Tới tin", ban = null) {
  return el("button", { type: "button", class: "small go", dataset: { key }, title: `Mở tin ${tin} trong Chat, giữ đường về mốc này`,
    onclick: () => goToSource(tin, key, ban) }, icon("chat"), text);
}

// place: "" for the message list, "-sk" for the recalled content shown again with its event. A photo opens only where it was asked for.
function partRow(message, part, owner, place = "") {
  const id = `${message.tin}.v${message.ban}.${part.ma}`;
  if (part.an) {
    // The processor only got a hidden mark; the step's own thieu_nguon says why (§5.3), matched on tin, ban, phan.
    const why = (part.an === "thieu_nguon" || part.an === "khong_co_quyen") && owner === "input" ? C.missingFor(viewStep(), message.tin, message.ban, part.ma) : null;
    const pv = previews.get(id);
    const denied = pv && pv.state === "che" && pv.view === `${selected()}@${S.moc}` ? ` · Ảnh đã bị che: ${pv.text}.` : "";
    return el("li", { class: "part hidden" }, el("span", { class: "pk" }, C.partWord(part)),
      el("span", { class: "muted" }, (C.hiddenText(part.an) + (why ? ` · ${C.missingText(why)}` : "")) + denied));
  }
  if (part.loai === "chu") return el("li", { class: "part" }, el("span", { class: "pk" }, "chữ"), el("span", { class: "quote-text" }, part.noi_dung));
  const canPreview = part.dang === "anh" && owner === "input";
  const pv = canPreview ? previews.get(id) : null;
  const live = pv && pv.view === `${selected()}@${S.moc}` && pv.place === place ? pv : null;
  const pvKey = { dataset: { key: `pv-${id}${place}` } };
  let preview = null;
  if (live && live.state === "ok" && !shown(live)) {
    // Bytes arrived but their revision is not confirmed by a check sent afterwards (or is already older).
    preview = el("span", { class: "small muted", ...pvKey }, "Đang kiểm lại nguồn ảnh…");
  } else if (canPreview && (!live || live.state === "loi")) {
    preview = [live ? el("span", { class: "small bad" }, `Không tải được ảnh: ${live.text}.`) : null,
      el("button", { type: "button", class: "small", ...pvKey, onclick: () => loadPreview(message.tin, message.ban, part.ma, id, place) },
        icon("image"), live ? "Thử lại" : "Xem ảnh")];
  } else if (live && live.state === "dang") preview = el("span", { class: "small muted", ...pvKey }, "Đang tải ảnh…");
  else if (live && live.state === "ok") preview = el("img", { class: "pv", src: live.url, alt: `Ảnh ${message.tin} bản ${message.ban}` });
  else if (owner === "input" && part.loai !== "chu" && part.dang !== "anh") preview = fileButton(message, part, place);
  else if (live) preview = el("span", { class: "small muted", ...pvKey }, live.state === "che" ? `Ảnh đã bị che: ${live.text}.` : `Không có ảnh: ${live.text}.`);
  return el("li", { class: "part" }, el("span", { class: "pk" }, C.partWord(part)),
    el("span", {}, `${part.ten || part.ma}${part.kich_thuoc ? ` · ${Math.max(1, Math.round(part.kich_thuoc / 1024))} KB` : ""}`),
    preview);
}

// The original file of this step: sound and video open in their own tab, everything else is saved. The server checks the
// request again. A recalled file can be read nowhere else: Chat no longer has it.
function fileButton(message, part, place) {
  const plays = part.dang === "am_thanh" || part.dang === "video";
  const q = new URLSearchParams({ tin: message.tin, ban: String(message.ban), phan: part.ma });
  if (!plays) q.set("tai", "1");
  const href = `${LAB}/core/${encodeURIComponent(selected())}/moc/${S.moc}/tep?${q}`;
  return el("button", { type: "button", class: "small", dataset: { key: `tep-${message.tin}.v${message.ban}.${part.ma}${place}`, href },
    onclick: () => el("a", plays ? { href, target: "_blank", rel: "noopener" } : { href, download: "" }).click() },
  icon(plays ? "play" : "download"), part.dang === "am_thanh" ? "Nghe" : plays ? "Xem video" : "Tải tệp");
}

// Image of exactly the version this step received, checked by the server against current access.
// Bytes come through fetch so their revision header can be read; they are drawn only after a /quyen check
// sent after they arrived confirms that revision. A 403 hides every source-derived item on the page at once.
async function loadPreview(tin, ban, phan, id, place = "") {
  const core = selected(), moc = S.moc;
  if (!core || !moc) return;
  const start = R.tick();
  const entry = { state: "dang", view: `${core}@${moc}`, tin, ban, phan, place, start };
  dropPreview(id);
  previews.set(id, entry);
  renderInspector();
  const still = () => previews.get(id) === entry && selected() === core && S.moc === moc;
  const put = (next) => { if (still()) { previews.set(id, { ...entry, ...next }); renderInspector(); return true; } return false; };
  const q = new URLSearchParams({ tin, ban: String(ban), phan });
  try {
    const got = await labFetch(`${LAB}/core/${encodeURIComponent(core)}/moc/${moc}/tep?${q}`, { start, blob: true, signal: inspSignal() });
    if (!still()) return;
    if (R.stale(got)) { dropPreview(id); renderInspector(); return; }   // Older than what the page knows: never drawn.
    // Kept, but drawn only while a check sent after it confirms its revision (partRow uses shown()).
    const url = URL.createObjectURL(got.data);
    if (!put({ state: "ok", url, rev: got.rev, at: got.at })) { URL.revokeObjectURL(url); return; }
    await checkRevision(got.at);
    renderInspector();
  } catch (error) {
    if (aborted(error)) { if (previews.get(id) === entry) dropPreview(id); return; }
    const code = error instanceof ApiError ? error.code : null;
    if (error.status === 403) {
      // labFetch has already hidden every source-derived item on the page (record, quotes, file-read marks,
      // other images) before this line. Say which image was refused, unless the whole Lab was refused.
      if (!S.denied && selected() === core && S.moc === moc && (!previews.has(id) || previews.get(id) === entry)) {
        previews.set(id, { ...entry, state: "che", text: C.previewBlocked(code), rev: error.rev, at: error.at });
        renderInspector();
      }
    } else if (error.status === 404) put({ state: "thieu", text: code === "phan_khong_co_trong_dau_vao" ? "phần này không có trong đầu vào đã giao" : C.failText({ status: 404, code }) });
    else put({ state: "loi", text: C.failText(error) });
  }
}

// Said in words, in the box every other status uses.
const recallTag = (recall, parts) => el("div", { class: "sts" }, el("span", { class: "st recall" }, C.recallText(recall, parts)));

function messageBlock(message, owner, i) {
  const key = `${owner}-${message.tin}-${i}`;
  const recall = inputRecall(message);
  if (recall && !recall.kept) return el("li", { class: "msg" }, el("div", { class: "msg-head" }, el("b", {}, message.tin), goButton(platformTin(message.tin), key)), recallTag(recall));
  return el("li", { class: "msg" },
    el("div", { class: "msg-head" }, el("b", {}, message.tin),
      el("span", { class: "muted" }, ` · ${message.nguoi_gui ? nameOf(message.nguoi_gui) : "người gửi ẩn"} · bản ${message.ban}`),
      message.su_kien ? el("span", { class: "mono small muted" }, ` · ${message.su_kien}${message.luc ? " · " + message.luc : ""}`) : null,
      goButton(platformTin(message.tin), key, undefined, message.ban)),
    recall ? recallTag(recall, message.phan) : null,
    el("ul", { class: "parts" }, (message.phan || []).map((p) => partRow(message, p, owner))));
}

// First card of the Inspector. The tone shows in the title, the icon and the line style, so it never rests on hue.
const HEAD_ICON = { wait: "clock", bad: "alert", none: "info", neutral: "info" };
function headCard(tone, attrs, title, ...body) {
  return el("div", { class: `head ${tone}`, ...attrs }, el("div", { class: "head-line" }, HEAD_ICON[tone] ? icon(HEAD_ICON[tone]) : null, el("span", {}, title)), body);
}

function renderStep() {
  const box = $("step");
  const out = el("article", { class: "step", id: "step", tabindex: "-1" });
  const block = S.core;
  const core = selected();
  const entry = C.selectedEntry(block);
  const name = entry ? entry.ten || entry.ma : "";
  if (!block) { out.append(el("p", { class: "muted" }, "Đang tải…")); return replaceKeepingPlace(box, out); }
  if (S.denied) { out.append(deniedNote()); return replaceKeepingPlace(box, out); }
  if (S.selecting) {
    out.append(headCard("wait", null, el("b", {}, "Đang đổi Core xử lý"), el("p", {}, `Đang chuyển sang ${S.selecting.ten}. Chỉ hiện bản ghi sau khi máy chủ xác nhận bản được chọn.`)));
    return replaceKeepingPlace(box, out);
  }
  const ev = S.index && S.index.moc.find((e) => e.moc === S.moc);
  if (!core) {
    out.append(headCard("none", null, el("b", {}, "Không có Core xử lý"),
      el("p", {}, block.tinh_trang === "chua_co_core" ? "Lab này chưa có bản Core khả dụng. Sự kiện nền tảng vẫn được ghi." : "Phiên chưa chọn Core.")));
    // No Core: the event content follows the same rule; say why it is hidden (HTTP code, lost connection).
    const fail = S.indexError || S.revError;
    if (ev && indexShown()) out.append(eventSection(ev));
    else if (fail || S.index) out.append(headCard(fail ? "bad" : "wait", { role: fail ? "alert" : null },
      el("b", {}, fail ? "Không tải được sự kiện" : "Đang kiểm lại nguồn"),
      el("p", {}, fail ? `${S.indexError ? `Danh sách mốc: ${S.indexError}` : `Kiểm nguồn: ${S.revError}`}. Nội dung sự kiện tạm ẩn. Đang thử lại mỗi giây.`
        : "Nội dung sự kiện chỉ hiện khi máy chủ xác nhận danh sách mốc còn đúng.")));
    return replaceKeepingPlace(box, out);
  }
  if (!S.moc) { out.append(el("p", { class: "muted" }, "Chọn một mốc để xem.")); return replaceKeepingPlace(box, out); }
  const key = `${core}@${S.moc}`;
  const step = viewStep();
  const err = S.stepError && S.stepError.key === key ? S.stepError : null;
  if (!step) {
    // Nothing kept from an earlier answer is drawn until access is checked again: no record, quote,
    // file-read mark, derived key or image.
    const fail = err ? err.text : S.revError;
    const expired = !err && !S.revError && S.stepKey === key && R.why(S.stepMeta, gateNow()) === "mat";
    const title = err ? "Không tải được bản ghi" : S.revError ? "Không kiểm được nguồn" : R.v.hold ? "Đang thu hồi tin"
      : expired ? "Quá hạn xác nhận nguồn" : "Đang kiểm lại nguồn";
    const text = err
      ? `${name} tại mốc ${S.moc}: ${err.text}. Lab không hiện bản ghi cũ khi chưa kiểm lại nguồn. Đang thử lại mỗi giây.`
      : S.revError
        ? `Kiểm nguồn: ${S.revError}. Lab che bản ghi, trích đoạn, dấu đọc tệp và ảnh cho tới khi kiểm lại được.`
        : expired
          ? `Chưa có xác nhận mới trong ${R.validMs / 1000} giây. Lab che bản ghi, trích đoạn, dấu đọc tệp và ảnh cho tới khi có.`
          : `Bản ghi của ${name} tại mốc ${S.moc} chỉ hiện khi máy chủ vừa xác nhận nguồn còn đúng, trong vòng ${R.validMs / 1000} giây.`;
    const denied = [...previews.values()].find((p) => p.state === "che" && p.view === key);
    out.append(headCard(fail ? "bad" : "wait", { role: fail ? "alert" : null, "aria-busy": fail ? null : "true" },
      el("b", {}, title), el("p", {}, text),
      denied ? el("p", { class: "small" }, `Ảnh ${denied.tin} bản ${denied.ban} đã bị che: ${denied.text}. Lab che toàn bộ bản ghi đã đọc trước đó và tải lại.`) : null,
      S.indexError ? el("p", { class: "small bad" }, `Danh sách mốc: ${S.indexError}. Đang thử lại.`) : null));
    if (ev) out.append(...[affectedSection(ev), eventSection(ev)].filter(Boolean));
    return replaceKeepingPlace(box, out);
  }
  const head = C.stepHeadline(step, name, entry, coreMocs());
  out.append(headCard(head.tone, null,
    [el("b", {}, head.title), el("span", { class: "muted" }, ` · ${name} · mốc ${step.moc}`), step.lan > 1 ? el("span", { class: "muted" }, ` · lần ${step.lan}`) : null],
    err ? el("p", { class: "small bad" }, `Lần tải lại gần nhất lỗi: ${err.text}. Bản đang hiện đã kiểm nguồn với ${S.stepMeta.rev} sự kiện và chưa có sự kiện nào sau đó.`) : null,
    head.text ? el("p", {}, head.text) : null,
    step.loi ? el("p", { class: "mono small bad" }, step.loi) : null,
    step.xong_sau_bo_chon ? el("p", { class: "flag" }, `Kết quả về sau khi ${name} bị bỏ chọn. Chỉ thuộc ${name}, không đi tới nền tảng.`) : null,
    step.can_xet_lai ? el("p", { class: "flag warn" }, icon("alert"), `Cần xét lại: kết quả dựa trên nguồn nay đã gỡ (${(step.an_sau_xu_ly || []).map((s) => C.sourceLabel(platformSource(s), S.index, people())).join(", ")}). Phần đó đã gỡ khỏi bản ghi.`) : null,
    laterRecall(step)));
  if (ev) out.append(...[affectedSection(ev)].filter(Boolean));
  if (step.trang_thai === "xong") {
    out.append(...[factsRow(step), inputSection(step), assessmentSection(step), platformSection(step, name), usedSection(step), gapSection(step)].filter(Boolean));
    out.append(fold(`tech-${core}`, "Chi tiết kỹ thuật: bộ nhớ, tệp đã đọc, lượt", memoryBody(step), el("h4", {}, "Lượt"), techBody(step)));
  } else if (step.trang_thai === "loi" && step.dau_vao) {
    out.append(inputSection(step));
  } else if (ev) out.append(eventSection(ev));
  out.append(helpFold());
  replaceKeepingPlace(box, out);
}

// The message this step is about was recalled later. Said in the card of the record, never inside the input: when the
// step ran, the Core did not know.
function laterRecall(step) {
  const ev = step.su_kien;
  if (!ev || (ev.loai !== "tin" && ev.loai !== "sua")) return null;
  const later = C.recallAfter(S.index, ev.tin, step.moc);
  return later && later.kept ? el("p", { class: "flag note" }, icon("info"), el("span", {}, `${ev.tin} bị thu hồi sau đó, ở mốc ${later.moc}. Khi xử lý mốc này Core chưa biết.`)) : null;
}

// Rules that hold for every record. Shown on demand (progressive disclosure, #9235).
function helpFold() {
  return fold("help", "Cách đọc Inspector",
    el("ul", { class: "small help" },
      el("li", {}, "Ba ô đầu chỉ ghép trạng thái từng phần từ dữ liệu. Không phải kết luận về tin."),
      el("li", {}, "Nhận định là của Core. Cảnh báo là quyết định của nền tảng, không phải Core."),
      el("li", {}, "Dựng lại: bản được chọn xử lý lịch sử sau khi chọn. Quyết định lúc đó chỉ được ghi lại, không gửi vào Chat."),
      el("li", {}, "Phần bị ẩn chỉ còn mã và loại. Core không thấy mục Thiếu; chỉ Inspector thấy lý do."),
      el("li", {}, "Tin bị thu hồi: người trong Chat không còn thấy, Safeguard vẫn giữ nội dung. Nhãn “Đã thu hồi” chỉ có từ mốc thu hồi, vì trước đó Core chưa biết."),
      el("li", {}, "Nhãn “đã gỡ khỏi bản ghi”: tin bị thu hồi theo cách cũ, nội dung không còn và không khôi phục."),
      el("li", {}, `Nội dung nguồn chỉ hiện khi máy chủ vừa xác nhận còn đúng (trong ${R.validMs / 1000} giây).`),
      el("li", {}, "Mở Inspector không tạo biên nhận đọc cho ai.")));
}

// The Lab page was refused (403 without a permission number). Nothing derived from sources is kept; polling has
// stopped. Say why, when the page checks again on its own, and let the person check now.
function deniedNote() {
  const d = S.denied;
  const operator = d.code === "can_quyen_dieu_khien";
  const when = d.checking ? "Đang kiểm lại…" : d.timer ? `Tự kiểm lại lúc ${new Date(d.next).toLocaleTimeString("vi-VN")} (giãn dần tới 30 giây một lần).` : "";
  return headCard("bad", { role: "alert" },
    el("b", {}, operator ? "Mất quyền điều khiển Lab" : "Máy chủ từ chối trang Lab"),
    el("p", {}, `Máy chủ trả HTTP 403 (${d.code || "đang đọc lý do"}). Inspector đã che toàn bộ bản ghi, danh sách mốc, trích đoạn, dấu đọc tệp và ảnh, và ngừng tự hỏi máy chủ.`),
    operator ? el("p", {}, "Mở đường dẫn điều khiển in trong cửa sổ máy chủ Lab, rồi bấm Kiểm lại ngay.") : null,
    el("p", { class: "small muted" }, when),
    el("button", { type: "button", class: "small", disabled: d.checking, onclick: () => probeAccess(true) }, "Kiểm lại ngay"));
}

function eventSection(ev) {
  const label = C.eventLabel(ev, people(), convs());
  return section("event", "Sự kiện nền tảng tại mốc",
    el("p", {}, el("b", {}, label.title), el("span", { class: "mono small muted" }, ` · ${ev.id}${ev.nhip !== undefined ? ` · nhịp ${ev.nhip}` : ""}`)),
    Array.isArray(ev.phan) && !indexShown() ? el("p", { class: "small muted" }, "Nội dung tạm ẩn trong lúc kiểm lại nguồn.")
      : Array.isArray(ev.phan) ? el("ul", { class: "parts" }, ev.phan.map((p) => partRow({ tin: ev.tin, ban: ev.ban }, p, "event"))) : null,
    ev.loai === "thu_hoi_tin" ? recallTag({ moc: ev.moc, kept: ev.giu_noi_dung === true }, C.lastParts(S.index, ev.tin)) : null,
    ev.tin ? goButton(ev.tin, `ev-${ev.moc}`, undefined, ev.ban) : null);
}

// A withdrawal or recall: which records lost a source because of it (content-free, from /buoc).
function affectedSection(ev) {
  if (ev.loai !== "quyen" && ev.loai !== "thu_hoi_tin") return null;
  if (ev.giu_noi_dung === true) return null;   // The content is kept: no record lost anything.
  const hit = C.affectedBy(ev, S.steps);
  return section("affect", "Sự kiện nền tảng · mốc bị ảnh hưởng",
    el("p", { class: "small" }, C.systemLine(ev, people())),
    hit.length ? el("div", { class: "affected" }, hit.map((m) => el("button", { type: "button", class: "small", dataset: { key: `af-${m}` }, onclick: () => setMoc(m, { focusStep: true }) }, icon("review", "cần xét lại"), `Mốc ${m}`)))
      : el("p", { class: "small muted" }, ev.loai === "quyen" && ev.doc_duoc ? "Cấp lại quyền không khôi phục phần đã gỡ." : "Chưa bản ghi nào của bản này phải gỡ nguồn vì sự kiện này."));
}

function factsRow(step) {
  return el("div", { class: "facts", dataset: { key: "facts" } },
    el("div", { class: "fc" }, "Trạng thái từng phần · không phải kết luận"),
    el("div", { class: "row" }, C.facts(step).map((f, i) => el("div", { class: "fact" },
      el("span", { class: "h" }, el("span", { class: "n" }, String(i + 1)), f.k),
      el("span", { class: "v" }, f.v), f.s ? el("span", { class: "s" }, f.s) : null))));
}

function assessmentSection(step) {
  const r = step.ket_qua;
  let body, aside = null;
  if (r && r.loai === "bo_thu") { body = [el("p", {}, r.ghi_chu), el("p", { class: "small label-test" }, r.nhan)]; aside = "không có"; }
  else if (r && r.danh_gia !== undefined && r.danh_gia !== null) body = [el("p", { class: "small muted" }, "Hiển thị thô: định dạng nhận định của Core chưa được thống nhất với Lab."), el("pre", {}, JSON.stringify(r.danh_gia, null, 2))];
  else body = el("p", { class: "muted" }, "Bản ghi không có nhận định.");
  return numbered("assess", 2, "Nhận định của Core", aside, body);
}

function platformSection(step, name) {
  const p = C.platformRows(step);
  return numbered("platform", 3, `Nền tảng · cho ${name}`, null,
    p.pending ? el("p", { class: "muted" }, p.pending) : el("dl", { class: "pf-rows" }, p.rows.map((r) => [
      el("dt", {}, r.k), el("dd", { class: r.empty ? "muted" : "" }, el("b", {}, r.v), r.note ? el("span", { class: "small muted" }, r.note) : null)])),
    el("p", { class: "small muted" }, "Nền tảng quyết định, không phải Core."));
}

function inputSection(step) {
  const input = step.dau_vao;
  if (!input) return numbered("input", 1, "Đầu vào Core thực nhận", null, el("p", { class: "muted" }, step.trang_thai === "chua_xu_ly" ? "Chưa có: bước chưa chạy." : "Bản ghi không có đầu vào."));
  const horizon = C.inputHorizon(step);
  const history = input.lich_su || [];
  const delivered = input.su_kien;
  const removed = (step.an_sau_xu_ly || []).length;
  const recalled = history.filter((m) => m.thu_hoi).length;
  const counts = C.inputCounts(input);   // History already holds the event's own message: count it once.
  return numbered("input", 1, "Đầu vào Core thực nhận", `${counts.before} tin trước${removed ? ` · ${removed} phần đã gỡ` : ""}`,
    horizon && !horizon.ok ? el("p", { class: "small bad" }, `Sai mốc: đầu vào có sự kiện p${horizon.moc} sau mốc ${step.moc}.`) : null,
    delivered ? el("div", { class: "sub" }, el("h4", {}, "Sự kiện được giao"), deliveredBody(delivered, history)) : null,
    makeFold(ui, `hist-${selected()}`, `Lịch sử được giao · ${history.length} tin${recalled ? ` · ${recalled} đã thu hồi` : ""}`, el("ol", { class: "msgs" }, history.map((m, i) => messageBlock(m, "input", i)))),
    fold(`why-${selected()}`, "Chi tiết thêm",
      horizon ? el("p", { class: "small" }, `Sự kiện mới nhất được giao là p${horizon.moc} tại mốc ${step.moc} của nền tảng. Mỗi cuộc đánh số tin và bước riêng, bỏ qua biên nhận.`) : null,
      el("p", { class: "small muted" }, `Đây là bước ${input.moc} trong cuộc này. Phần thiếu chỉ còn mã và loại.${step.can_xet_lai ? " Có nguồn bị gỡ sau đó, xem dòng Cần xét lại ở trên." : ""}`),
      step.che_do_xu_ly === "dung_lai" ? el("p", { class: "small muted" }, "Đầu vào dựng lại có thể khác điều có lúc sự kiện diễn ra. Hai bản khác nhau tại cùng mốc có thể do đầu vào khác, không chỉ do năng lực.") : null));
}

function deliveredBody(ev, history) {
  const label = C.eventLabel({ ...ev, nguoi: ev.nguoi_gui || ev.nguoi }, people(), convs());
  return [el("p", {}, el("b", {}, label.title), el("span", { class: "mono small muted" }, ` · ${ev.id}${ev.luc ? " · " + ev.luc : ""}`)),
    Array.isArray(ev.phan) ? el("ul", { class: "parts" }, ev.phan.map((p) => partRow({ tin: ev.tin, ban: ev.ban }, p, "input"))) : null,
    ev.loai === "thu_hoi_tin" ? recalledBody(ev, history) : null];
}

// At the recall itself the event holds no content. The message as the Core still holds it comes from the history of
// this same step, with its state first.
function recalledBody(ev, history) {
  const message = history.find((m) => m.tin === ev.tin);
  const recall = inputRecall(message);
  if (!recall) return null;
  return [recallTag(recall, message.phan), recall.kept
    ? [el("p", { class: "small muted" }, `Nội dung ${ev.tin} · bản ${message.ban}, lấy từ lịch sử được giao:`),
      el("ul", { class: "parts" }, message.phan.map((p) => partRow(message, p, "input", "-sk")))] : null];
}

function usedSection(step) {
  const r = step.ket_qua;
  if (!r) return section("used", "Nguồn Core đã dùng", el("p", { class: "muted" }, "Chưa có."));
  const excerpts = Array.isArray(r.trich) ? r.trich : [];
  const seen = new Set(excerpts.map((t) => t.nguon));
  const extra = (Array.isArray(r.nguon_thay) ? r.nguon_thay : []).filter((s) => typeof s === "string" && !seen.has(s));
  const history = (step.dau_vao && step.dau_vao.lich_su) || [];
  const row = (source, text, hidden) => {
    const s = C.parseSource(source);
    const recall = s ? inputRecall(history.find((m) => m.tin === s.tin)) : null;
    return el("li", { class: `src${hidden ? " hidden" : ""}` },
      el("span", { class: "src-name", title: source }, C.sourceLabel(platformSource(source), S.index, people())),
      el("span", { class: hidden ? "muted" : "quote-text" }, text),
      recall ? el("span", { class: "sts" }, el("span", { class: "st recall" }, `Đã thu hồi ở mốc ${recall.moc}`)) : null,
      s ? goButton(platformTin(s.tin), `src-${source}`, "Tới nguồn", s.ban) : null);
  };
  const items = [...excerpts.map((t) => (t.an ? row(t.nguon, C.hiddenText(t.an), true) : row(t.nguon, t.doan || "", false))),
    ...extra.map((s) => row(s, "được thấy, không trích", false))];
  return section("used", `Nguồn Core đã dùng · ${items.length}`,
    items.length ? el("ul", { class: "srcs" }, items) : el("p", { class: "muted" }, "Không dùng nguồn nào."));
}

// Only when something is missing or changed (its own message recalled later is said in the card above); otherwise the Đầu vào cell already says "không thiếu nguồn".
function gapSection(step) {
  const missing = step.thieu_nguon || [];
  const changed = (step.khac_luc_dau || []).filter((c) => c.ly_do === "da_sua_sau_moc" || c.ly_do === "thu_hoi_sau_moc" && !missing.some((m) => m.tin === c.tin));
  const own = step.dau_vao?.su_kien?.tin;
  const later = ((step.dau_vao && step.dau_vao.lich_su) || []).filter((m) => !m.thu_hoi && m.tin !== own)
    .map((m) => ({ tin: m.tin, recall: C.recallAfter(S.index, platformTin(m.tin), step.moc) })).filter((m) => m.recall && m.recall.kept);
  const items = [
    ...missing.map((m) => el("li", {}, el("b", {}, `${m.tin} · ${m.loai === "chu" ? "chữ" : "tệp"} ${m.phan}`), ` — ${C.missingText(m.ly_do)}`)),
    ...changed.map((c) => el("li", {}, el("b", {}, c.tin), c.ly_do === "da_sua_sau_moc" ? ` — đã sửa sau mốc: bản tại mốc ${c.ban_tai_moc}, nay bản ${c.ban_hien_hanh}` : ` — ${C.missingText(c.ly_do)}`)),
    ...later.map((m) => el("li", {}, el("b", {}, m.tin), ` — bị thu hồi sau đó, ở mốc ${m.recall.moc}; khi xử lý mốc này Core chưa biết`)),
  ];
  if (!items.length) return null;
  return el("section", { class: "blk gap", dataset: { key: "gap" } },
    el("h3", { title: "Core không thấy danh sách này. Chỉ Inspector thấy lý do thiếu." }, "Thiếu và khác lúc đầu"),
    el("ul", { class: "gaps" }, items));
}

function memoryBody(step) {
  const reads = Object.entries(step.doc_nho || {});
  const files = step.doc_tep || [];
  const revoked = step.an_sau_xu_ly || [];
  const gone = (k) => revoked.some((src) => k.endsWith(`:${src}`) || k.includes(`${src}.`) || k.endsWith(src));
  const entry = C.selectedEntry(S.core);
  return [el("h4", {}, `Bộ nhớ của ${entry && entry.ten || selected()} đã đọc · ${reads.length}`),
    el("p", { class: "small muted" }, "Chỉ tên khóa và mốc ghi, không có giá trị dẫn xuất."),
    reads.length ? el("ul", { class: "mono small" }, reads.map(([k, m]) => el("li", { class: gone(k) ? "muted" : "" },
      `${k} · ghi ở mốc ${m}${gone(k) ? " · nguồn đã gỡ" : ""}`))) : el("p", { class: "muted small" }, "Không đọc bộ nhớ."),
    el("h4", {}, `Tệp đã đọc byte · ${files.length}`),
    files.length ? el("ul", { class: "mono small" }, files.map((f) => {
      const src = `${f.tin}.v${f.ban}.${f.phan}`;
      const lost = revoked.includes(src);
      return el("li", { class: lost ? "muted" : "" }, `${src} · ${f.ket_qua}${lost ? " · nguồn đã gỡ, chỉ còn nhật ký đọc" : ""}`);
    })) : el("p", { class: "muted small" }, "Không đọc tệp.")];
}

function techBody(step) {
  const row = (k, v) => [el("dt", {}, k), el("dd", { class: "mono small" }, v === null || v === undefined ? "—" : String(v))];
  return el("dl", { class: "kv" }, row("Lượt", step.luot), row("Bản", step.core && step.core.ma), row("Chế độ", step.che_do_xu_ly),
    row("Lần", step.lan), row("Bắt đầu", fmtWall(step.bat_dau)), row("Xong", fmtWall(step.xong)),
    row("Dấu kết quả", step.ket_qua && step.ket_qua.dau), row("Xong sau bỏ chọn", step.xong_sau_bo_chon ? "có" : "không"));
}

// Every render first promotes confirmed answers, then arms a timer for the moment the current confirmation
// expires (send + 450 ms), so content leaves the page on time even when no response ever comes back (network
// stalled). The timer may fire late, so until then every frame also checks the deadline before it is painted;
// the 50 ms margin covers the frame that follows, and content is gone from every frame before send + 500 ms.
let expiryTimer = null, expiryFrame = 0;
function renderInspector() {
  document.body.classList.toggle("insp-open", S.open);
  $("insp").hidden = !S.open;
  $("toggle").setAttribute("aria-pressed", String(S.open));
  clearTimeout(expiryTimer);
  if (!S.lab) return;
  if (!S.open) { renderDong(); return; }   // Drops the gated snippets of Dòng mốc at once.
  const now = renderAt = clock();
  try {
    promote();
    renderHead();
    renderTimeline();
    renderStep();
    renderDong();
    renderReturn();
    if (returnFocus) landReturn();
  } finally { renderAt = null; }
  // Content was drawn only if now < until, so it is always followed by a timer (rounded up: never early).
  const left = R.until() - now;
  if (left > 0 && !S.denied) {
    expiryTimer = setTimeout(renderInspector, Math.ceil(left));
    if (!expiryFrame) expiryFrame = requestAnimationFrame(expiryCheck);
  }
}
function expiryCheck() {
  expiryFrame = 0;
  if (!S.open || S.denied) return;
  if (clock() >= R.until()) renderInspector();
  else expiryFrame = requestAnimationFrame(expiryCheck);
}

function setOpen(open) {
  if (open === S.open) return;
  if (open && !coreShown()) return;
  if (open && !WIDE.matches) scenario?.pause();   // The Inspector covers Chat on a narrow screen.
  S.open = open;
  // Closing forgets every image and ends every Inspector request and check (#9190); opening again draws nothing
  // derived until an index read after this moment.
  if (open) R.invalidate();
  else { clearPreviews(); inspCtl.abort(); inspCtl = new AbortController(); abortChecks(); }
  writeUrl();
  syncActive();
  renderInspector();
  renderReturn();
  renderOverview();
  if (open) { syncInspector().then(() => renderOverview()); }
}

// ---------------- Source ↔ Chat with a way back ----------------
// "Xem trong Inspector" on a message: open the event of exactly the version shown in Chat. The index is read
// again first, so an edit that Chat already shows is found on the first click.
async function openAtTin(tin, ban) {
  if (!coreShown()) return;
  const fresh = await loadIndex({ fresh: true });
  const hit = C.mocForVersion(fresh || S.index, tin, ban);
  if (!hit) {
    toast(fresh || S.index ? `Chưa có mốc nền tảng cho tin ${tin}.` : `Không tải được danh sách mốc: ${S.indexError || "lỗi không rõ"}.`, "info");
    return;
  }
  if (!hit.exact) {
    toast(`${fresh ? "Danh sách mốc chưa có" : `Không tải lại được danh sách mốc (${S.indexError}), danh sách đang có thiếu`} ${tin} bản ${ban}. Inspector mở bản ${hit.ban} tại mốc ${hit.moc}, khác bản đang thấy trong Chat.`, "info");
  }
  showMoc(hit.moc);
}

function showMoc(moc) {
  if (S.open) { setMoc(moc, { focusStep: true }); return; }
  if (moc !== S.moc) { S.moc = moc; S.step = null; S.stepKey = null; S.stepError = null; clearPreviews(); }
  setOpen(true);
  requestAnimationFrame(() => $("step").focus({ preventScroll: true }));
}

function goToSource(tin, key, ban = null) {
  scenario?.pause();
  const conv = C.convOfTin(S.index, tin);
  const role = C.roleForConv(convs(), conv, S.vai);
  S.ret = { moc: S.moc, vai: S.vai, key, tin, ban, other: null };
  if (role !== S.vai) {
    toast(`Đổi vai sang ${nameOf(role)}: ${nameOf(S.vai)} không ở hội thoại có tin ${tin}.`, "info");
    showRole(role, { quiet: true });
  }
  if (S.view === "dong") setView("chat");
  if (!WIDE.matches) setOpen(false);
  sendJump(role, conv, tin);
  renderReturn();
}

// Chat answers a jump with the version it shows. Chat only has the current version of a message, so when the
// Inspector source was another version, say so and keep the way back to the exact mốc.
function jumpDone(pid, data) {
  if (data.ok === false) { toast(`Không mở được tin ${data.tin} trong Chat của ${nameOf(pid)}.`, "info"); return; }
  const r = S.ret;
  if (!r || r.tin !== data.tin || !r.ban || !Number.isFinite(data.ban) || Number(data.ban) === Number(r.ban)) return;
  r.other = data.ban;
  toast(`Chat chỉ hiện bản hiện tại của ${data.tin} (bản ${data.ban}). Nguồn trong Inspector là bản ${r.ban} tại mốc ${r.moc}. ${S.open && WIDE.matches ? "Inspector vẫn giữ mốc đó." : `Bấm “Về Inspector · mốc ${r.moc}” hoặc Esc để quay lại.`}`, "info");
  renderReturn();
}

function renderReturn() {
  const button = $("return");
  const show = !!S.ret && (!S.open || S.ret.vai !== S.vai);
  button.hidden = !show;
  if (show) button.replaceChildren(icon("back"), `Về Inspector · mốc ${S.ret.moc}${S.ret.other ? ` · bản ${S.ret.ban}` : ""}${S.ret.vai !== S.vai ? ` · vai ${nameOf(S.ret.vai)}` : ""}`);
}

function goBack() {
  const r = S.ret;
  if (!r) return;
  scenario?.pause();
  S.ret = null;
  if (r.vai !== S.vai) showRole(r.vai, { quiet: true });
  setOpen(true);
  setMoc(r.moc);
  renderInspector();
  // The record may still wait for a fresh access check: hold the step meanwhile and move to the
  // control as soon as it is drawn (each Inspector render retries), for up to RETURN_WAIT_MS.
  returnFocus = { key: r.key, until: clock() + RETURN_WAIT_MS };
  // Synchronous: the render above is done, and animation frames can be throttled for a long time.
  if (!landReturn() && returnFocus) $("step").focus({ preventScroll: true });
}
const RETURN_WAIT_MS = 2000;
let returnFocus = null;
function landReturn() {
  const f = returnFocus;
  if (!f) return false;
  if (clock() > f.until || !S.open) { returnFocus = null; return false; }
  const target = $("insp").querySelector(`[data-key="${CSS.escape(f.key)}"]`);
  if (!target) return false;
  returnFocus = null;
  // Never pull focus away from a control the user reached meanwhile.
  const a = document.activeElement;
  if (a && a !== document.body && a !== $("step") && a !== $("return") && a.isConnected) return false;
  for (let p = target.parentElement; p; p = p.parentElement) if (p.tagName === "DETAILS") p.open = true;
  target.focus({ preventScroll: true }); target.scrollIntoView({ block: "center" }); target.classList.add("returned");
  setTimeout(() => target.classList.remove("returned"), 2000);
  return true;
}

// ---------------- Wiring ----------------
$("toggle").addEventListener("click", () => setOpen(!S.open));
$("close").addEventListener("click", () => setOpen(false));
$("return").addEventListener("click", goBack);
$("v-chat").addEventListener("click", () => setView("chat"));
$("v-dong").addEventListener("click", () => setView("dong"));
$("filt").addEventListener("click", (e) => {
  const b = e.target.closest("button[data-loc]");
  if (!b) return;
  S.loc = b.dataset.loc; ui.set("loc", S.loc); renderDong();
});
$("corechip").addEventListener("click", () => setPop(!S.popOpen));
// The Core panel closes only on a press outside it, Escape or its chip. The panel is redrawn while open, so the test is
// on the page, never a listener on the panel itself. It looks at where the press began: selecting text that ends
// outside, dragging its scrollbar and a control replaced by its own click all belong to the panel.
const outsidePop = (e) => S.popOpen && !e.composedPath().some((n) => n.id === "corepop" || n.id === "corechip");
// The legend of the strip follows the same rule.
const legend = () => $("daiside").querySelector(".dai-help[open]");
const outsideLegend = (e) => legend() && !e.composedPath().some((n) => n.classList?.contains("dai-help"));
const closeOutside = (e) => { if (outsidePop(e)) setPop(false); if (outsideLegend(e)) legend().open = false; };
document.addEventListener("pointerdown", closeOutside);
document.addEventListener("click", (e) => { if (e.detail === 0) closeOutside(e); });   // Keyboard, screen reader.
// A press in Chat never reaches this page (it is a frame), but it takes the focus there.
window.addEventListener("blur", () => {
  if (!document.activeElement?.closest?.(".frames")) return;
  if (S.popOpen) setPop(false);
  if (legend()) legend().open = false;
});
// Both float under the bar, whose height varies, and scroll inside when the window is lower than they are.
new ResizeObserver(() => document.body.style.setProperty("--bar-h", `${$("bar").offsetHeight}px`)).observe($("bar"));
document.addEventListener("keydown", (e) => {
  if (e.key !== "Escape" || e.defaultPrevented) return;
  if (S.popOpen) { e.preventDefault(); setPop(false, true); return; }
  if (legend()) { e.preventDefault(); const help = legend(); help.open = false; help.querySelector("summary").focus(); return; }
  if (S.ret && !e.target.closest?.("input, textarea, select")) { e.preventDefault(); goBack(); return; }
  if (S.open && !WIDE.matches && !e.target.closest?.("input, textarea, select")) { e.preventDefault(); setOpen(false); }
});
$("prev").addEventListener("click", () => { const list = eventsShown().map((e) => e.moc); const i = list.indexOf(S.moc); if (i > 0) setMoc(list[i - 1]); });
$("next").addEventListener("click", () => { const list = eventsShown().map((e) => e.moc); const i = list.indexOf(S.moc); if (i >= 0 && i < list.length - 1) setMoc(list[i + 1]); });
$("latest").addEventListener("click", () => { const last = eventsShown().at(-1); if (last) setMoc(last.moc); });
$("allev").checked = S.all;
$("allev").addEventListener("change", (e) => { S.all = e.target.checked; ui.set("all", S.all); renderTimeline(); renderDong(); });
WIDE.addEventListener("change", () => { syncActive(); renderInspector(); renderReturn(); });
document.addEventListener("visibilitychange", () => {
  syncActive();
  if (document.visibilityState !== "visible") scenario?.pause();
});

async function start() {
  try {
    S.lab = (await labFetch(LAB)).data;
  } catch (error) {
    $("sname").textContent = error.status === 403 ? "Cần quyền điều khiển Lab" : "Không mở được phiên";
    $("smeta").textContent = error.status === 403 ? "Mở đường dẫn điều khiển in trong cửa sổ máy chủ một lần." : error.message;
    if (error.name === "NetworkError") {
      $("smeta").append(" ", el("button", { type: "button", onclick: () => location.reload() }, "Tải lại phiên"));
    }
    document.body.classList.add("lab-failed");
    return;
  }
  const p = S.lab.phien;
  document.title = `${p.ten || p.id} · Safeguard Lab`;
  $("sname").textContent = p.ten || p.id;
  $("sname").title = p.ten ? `${p.ten} · ${p.id}` : p.id;     // The header may cut the name short.
  const n = S.lab.nguoi.length, h = S.lab.hoi_thoai.length;
  $("smeta").textContent = `${n} người${h ? ` · ${h} hội thoại` : ""}${p.phien_cu ? " · phiên cũ" : ""}`;
  if (!S.vai || !S.lab.vai[S.vai]) S.vai = S.lab.nguoi.find((x) => S.lab.vai[x.id])?.id || Object.keys(S.lab.vai)[0];
  applyCore(S.lab.core);
  scenario = setupScenario(SID, S.lab, chatLink);
  if (!coreShown()) { S.open = false; S.view = "chat"; }
  setView(S.view, { quiet: true });
  renderCore();
  showRole(S.vai, { quiet: true });
  renderInspector();
  if (S.open) syncInspector().then(() => renderOverview());
  else if (overview()) once("meta", loadMeta);
  // Status every 1 s while the Inspector is open (2 s closed). The records do not wait for /core: a failing
  // status poll must not keep data on screen. With the Inspector closed only the content-free overview is read.
  // While the page is refused (S.denied) none of these run; only the bounded probe in deny() does.
  const tick = () => {
    if (!S.denied) {
      once("core", pollCore);
      if (S.open) once("sync", syncInspector);
      else if (overview()) once("meta", loadMeta);
    }
    setTimeout(tick, S.open ? 1000 : 2000);
  };
  // The cheap /quyen check is sent every CHECK_EVERY ms while the Inspector is open, without waiting for the
  // previous answer (at most CHECK_MAX in flight). What is drawn needs a check sent less than 0.5 s ago, so a
  // withdrawal made elsewhere leaves the page within 0.5 s of being recorded, whatever the network does.
  const quyenTick = () => {
    if (S.open && !S.denied && clock() - lastCheck >= CHECK_EVERY && liveChecks().length < CHECK_MAX) sendCheck();
    setTimeout(quyenTick, Math.min(50, Math.max(10, lastCheck + CHECK_EVERY - clock())));
  };
  setTimeout(quyenTick, 50);
  setTimeout(tick, 1000);
}
start();

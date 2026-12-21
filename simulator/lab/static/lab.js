// Lab session page: one session, one role at a time, one selected Core, one Inspector.
// Each role keeps its own chat frame (token, drafts, files, replies, receipts). The Inspector always shows the
// version the server reports as selected and drops any response that does not name the version and mốc asked for.
// Read access can change at any platform event. Every Lab response carries the permission revision N the server
// checked against (#9076). Records, list snippets, quotes, file-read marks and images are drawn only when their N
// is the newest the page knows and a /quyen check sent after they arrived confirmed it (LabCore.revisions).
"use strict";

const SID = decodeURIComponent(location.pathname.split("/").filter(Boolean)[1] || "");
const LAB = `/api/lab/${encodeURIComponent(SID)}`;
const C = LabCore;
const G = C.gate();
const R = C.revisions();
const stepReq = C.single(3000);    // A slow answer (1.8 s) is never cancelled by polling; a stuck one stops blocking after 3 s.
const indexReq = C.single(3000);
const ui = uiStore("lab:" + SID);
const WIDE = matchMedia("(min-width: 1100px)");
const query = new URLSearchParams(location.search);

const S = {
  lab: null, core: null, index: null, indexMeta: null, indexError: null, steps: null, step: null, stepKey: null, stepMeta: null, stepError: null,
  revError: null,
  // Answers waiting for their confirmation; promoted to index/step once a check sent after them confirms N.
  indexNext: null, stepNext: null,
  // The Lab page itself was refused (403 without a permission number, e.g. operator access lost).
  denied: null,
  vai: query.get("vai") || ui.get("vai", null),
  open: query.get("i") === "1",
  moc: query.has("moc") && /^\d+$/.test(query.get("moc")) ? Number(query.get("moc")) : null,
  selecting: null, ret: null, all: ui.get("all", false), popOpen: false,
};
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
  history.replaceState(null, "", `${location.pathname}?${q}`);
}

const people = () => (S.lab ? S.lab.nguoi : []);
const convs = () => (S.lab ? S.lab.hoi_thoai : []);
const nameOf = (id) => C.personName(people(), id);
const legacy = () => !!(S.lab && S.lab.phien.phien_cu) || !!(S.core && S.core.core_cu);
const selected = () => (S.core ? S.core.dang_chon : null);
const chatVisible = () => !S.open || WIDE.matches;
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
  frame = el("iframe", { class: "chat-frame", title: `Chat của ${role.ten}`, dataset: { vai: pid },
    src: `${role.chat}?nhung=1${conv ? "#" + encodeURIComponent(conv) : ""}` });
  frame.addEventListener("load", () => {
    frame.dataset.ready = "1";
    syncActive();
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
  S.vai = pid;
  ui.set("vai", pid);
  frameFor(pid);
  syncActive();
  renderRoles();
  writeUrl();
  if (changed && !quiet) announce(`Đang đóng vai ${nameOf(pid)}`);
}

function renderRoles() {
  const box = $("roles");
  const order = people().map((p) => p.id).filter((id) => S.lab.vai[id]);
  const next = el("div", { class: "role-list", id: "roles" }, order.map((pid) => {
    const p = people().find((x) => x.id === pid);
    const on = pid === S.vai;
    return el("button", { type: "button", class: `role${on ? " on" : ""}`, "aria-pressed": String(on), dataset: { vai: pid },
      title: `${p.ten}${p.bao_ve ? " · được Safeguard bảo vệ" : " · không được bảo vệ"}`, onclick: () => showRole(pid) },
    el("span", { class: `avatar ${pid}`, "aria-hidden": "true" }, p.ten.slice(0, 1).toUpperCase()),
    el("span", { class: "role-name" }, p.ten), p.bao_ve ? icon("shield", "được bảo vệ") : null);
  }));
  replaceKeepingPlace(box, next);
}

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
  if (data.type === "lab-chat" && typeof data.hoi_thoai === "string") ui.set("conv:" + pid, data.hoi_thoai);
  else if (data.type === "lab-inspector" && pid === S.vai && typeof data.tin === "string") openAtTin(data.tin, Number.isFinite(data.ban) ? data.ban : null);
  else if (data.type === "lab-esc" && pid === S.vai) { if (S.ret) goBack(); }
  else if (data.type === "lab-quyen") accessNotice(data.pha);   // From any role: access is about to change, or did.
  else if (data.type === "lab-den-xong") jumpDone(pid, data);
});

// A role changes read access (permission or withdrawal). Hide everything derived from sources at once and keep it
// hidden until an index read after the change says which access was lost.
function accessNotice(phase) {
  if (phase === "truoc") R.before();
  else if (phase === "sau") R.after();
  else return;
  dropStale();
  renderInspector();
  if (phase === "sau") { if (S.open) syncInspector(); pollCore(); }
}

// ---------------- Permission revision ----------------
// Every Lab read goes through here. The revision is recorded before the caller sees the answer, also for
// errors (403/404), so a newer number hides older data at once even when the status poll is failing.
// Any 403 hides every source-derived item synchronously, before the next frame: with a number it is a source
// refused (read the record again later); without one the whole Lab page is refused (deny()).
// Status and X-Lab-Revision are acted on as soon as the HTTP head arrives, before the body is read (#9155): the
// body may come much later, and nothing already known to be stale may stay on screen meanwhile. A 403 head with
// no number blocks the page at once and stops every poll; its reason is filled in when the body arrives.
async function labFetch(path, { body, start, blob = false } = {}) {
  const t = start || R.tick();
  const sent = clock();
  const init = { cache: "no-store" };
  if (body !== undefined) Object.assign(init, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const response = await fetch(path, init);
  const header = response.headers.get("X-Lab-Revision");
  const early = C.revisionOf(header, null);
  if (early !== null) noteRevision(early, t, sent);
  if (response.status === 403) {
    if (early === null) deny(null);
    else { R.invalidate(); invalidateSources({ reload: false }); }
  }
  const data = blob && response.ok ? await response.blob() : await response.json().catch(() => null);
  const rev = C.revisionOf(header, blob && response.ok ? null : data);
  if (early === null) noteRevision(rev, t, sent);   // Number only in the body (or a mismatch: rev is null).
  const at = R.tick();
  if (response.status === 403 && early === null) deny((data && data.loi) || "loi");
  if (!response.ok) throw Object.assign(new ApiError((data && data.loi) || "loi", response.status), { rev, at });
  if (rev === null) throw Object.assign(new ApiError("khong_co_phien_ban_quyen", response.status), { rev, at });
  return { data, rev, at };
}

let resyncQueued = false, resyncAt = 0;
function noteRevision(rev, t, sent) {
  if (R.see(rev, t, sent) !== "grew") return;
  // A newer event: everything read under an older number is hidden now and read again.
  R.invalidate();
  invalidateSources();
}

// Hide every record, snippet, quote, file-read mark and image read before now (synchronously), and read them
// again. Reads are repeated at most every RESYNC_MS; after a 403 (reload: false) only the regular poll reads
// again, so a refusal can never start a loop of requests.
const RESYNC_MS = 300;
function invalidateSources({ reload = true } = {}) {
  const again = dropStale();
  renderInspector();
  if (!reload || !S.open || resyncQueued || S.denied) return;
  resyncQueued = true;
  setTimeout(() => {
    resyncQueued = false;
    resyncAt = Date.now();
    if (!S.open || S.denied) return;
    syncInspector();
    for (const p of again) if (p.view === `${selected()}@${S.moc}`) loadPreview(p.tin, p.ban, p.phan, p.id);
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
  S.index = null; S.indexMeta = null; S.indexNext = null; S.steps = null;
  clearPreviews();
  renderCore();
  renderInspector();
  if (code && !d.told) {
    d.told = true;
    toast(code === "can_quyen_dieu_khien" ? "Mất quyền điều khiển Lab. Inspector đã che toàn bộ nội dung nguồn và tạm dừng hỏi máy chủ." : `Máy chủ từ chối trang Lab (403 · ${code}). Inspector đã che toàn bộ nội dung nguồn.`);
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
  if (S.open) syncInspector();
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
// without waiting for the previous one, with at most CHECK_MAX checks in flight: answers up to 350 ms late still
// keep content on screen without gaps. A check stuck for more than STUCK_MS no longer counts. A caller that
// received data at clock "at" gets a check sent after "at".
const STUCK_MS = 3000, CHECK_EVERY = 100, CHECK_MAX = 5;
let checks = [], lastCheck = -Infinity;
function liveChecks() { const now = clock(); checks = checks.filter((c) => now - c.born <= STUCK_MS); return checks; }
function checkRevision(at = R.v.clock) {
  if (S.denied) return Promise.resolve();
  const live = liveChecks();
  const after = live.find((c) => c.start > at);
  if (after) return after.promise;
  if (live.length >= CHECK_MAX) return live.at(-1).promise;   // Saturated: the next tick sends one when a slot frees.
  return sendCheck();
}
function sendCheck() {
  const c = { start: R.tick(), born: clock() };
  lastCheck = c.born;
  c.promise = labFetch(`${LAB}/quyen`, { start: c.start })
    .then(() => { S.revError = null; }, (error) => { S.revError = C.failText(error); })
    .finally(() => { checks = checks.filter((x) => x !== c); renderInspector(); });
  checks.push(c);
  return c.promise;
}

// Periodic work runs once at a time per kind, but a stuck run (held or very slow answer) never stops the
// polling: after STUCK_MS the next tick starts another.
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
  S.core = block;
  if (before !== block.dang_chon) {
    // Never keep or show the previous version's records under the new selection.
    S.steps = null; S.step = null; S.stepKey = null; S.stepError = null;
    clearPreviews();
    G.bump("buoc");
    if (before !== undefined && before !== null && block.dang_chon) {
      announce(`Core xử lý: ${C.coreName(C.selectedEntry(block))}. Bản này tự xử lý lịch sử được phép rồi nhận tin mới.`);
    }
  }
}

function renderCore() {
  const block = S.core;
  const state = C.selectionState(block);
  const entry = C.selectedEntry(block);
  const chip = $("corechip");
  const test = block && block.che_do_lab === "kiem_thu";
  chip.className = `core-chip ${state.code}${test ? " test" : ""}`;
  chip.disabled = legacy();
  chip.replaceChildren(...nodes(
    el("span", { class: "core-name" }, S.selecting ? `Đang đổi sang ${S.selecting.ten}…` : state.text),
    entry && state.code === "ok" && !S.selecting ? el("span", { class: "core-progress" }, C.progressText(entry)) : null,
    legacy() ? null : icon("down")));
  const strip = $("mode");
  const lines = [];
  if (S.denied) lines.push(["none", S.denied.code === "can_quyen_dieu_khien"
    ? "Mất quyền điều khiển Lab (HTTP 403). Inspector đã che nội dung nguồn và ngừng tự hỏi máy chủ. Mở đường dẫn điều khiển in trong cửa sổ máy chủ Lab."
    : `Máy chủ từ chối trang Lab (HTTP 403${S.denied.code ? ` · ${S.denied.code}` : ", đang đọc lý do"}). Inspector đã che nội dung nguồn và ngừng tự hỏi máy chủ.`]);
  if (legacy()) lines.push(["old", `Phiên cũ: ${block && block.core_cu ? `hệ ${block.core_cu.ma}` : "hệ cũ"} đã tắt và không chạy lại. Chat, quyền, biên nhận và thẻ đã lưu vẫn mở.`]);
  else if (state.code === "chua_co_core") lines.push(["none", "Chưa có Core xử lý. Chat vẫn dùng được, nhưng không có phân tích Core và không có cảnh báo mới."]);
  else if (state.code === "khong_kha_dung") lines.push(["none", `Bản đã chọn lần cuối (${block.dang_chon}) không có trong Lab này. Lab không tự đổi sang bản khác. Bản ghi đã lưu vẫn đọc được.`]);
  if (test) lines.push(["test", block.nhan_che_do]);
  strip.hidden = !lines.length;
  strip.replaceChildren(...lines.map(([kind, text]) => el("div", { class: `strip ${kind}` }, icon(kind === "test" ? "settings" : "info"), text)));
  if (S.popOpen) renderPop();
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
        newest && newest.ma === d.ma ? el("span", { class: "tag" }, "mới nhất") : null,
        on ? el("span", { class: "tag on" }, "đang xử lý phiên") : null),
      d.loai === "thu" ? el("div", { class: "small label-test" }, d.nhan) : null,
      el("div", { class: "small muted" }, C.progressText(d)),
      d.loi ? el("div", { class: "small bad" }, `Lỗi ở mốc ${d.loi.moc}: ${d.loi.chi_tiet}`) : null,
      (!on || retry) && d.kha_dung ? el("button", { type: "button", class: "small", disabled: !!S.selecting,
        onclick: () => choose(d) }, retry ? "Thử lại từ mốc lỗi" : "Chọn xử lý") : null);
  });
  const body = el("div", { class: "core-pop", id: "corepop", role: "dialog", "aria-label": "Chọn Core xử lý" },
    el("div", { class: "pop-title" }, "Core xử lý phiên này"),
    el("p", { class: "small muted" }, "Chỉ một bản xử lý phiên tại một thời điểm. Chọn bản khác thì bản đó tự xử lý toàn bộ lịch sử được phép từ đầu, kể cả khi Inspector đóng, rồi nhận tin mới. Bản bỏ chọn dừng nhận tin mới. Kết quả mỗi bản lưu riêng."),
    list.length ? el("ul", { class: "core-list" }, list)
      : el("p", { class: "small" }, "Lab này chưa có bản Core nào khả dụng."),
    el("div", { class: "small muted" }, block.nhan_che_do));
  body.hidden = false;
  replaceKeepingPlace(pop, body);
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
    if (S.open) syncInspector();
    renderInspector();
  }
}

async function pollCore() {
  if (S.selecting || S.denied) return;
  const seq = G.begin("core");
  let block;
  try { block = (await labFetch(`${LAB}/core`)).data; } catch { return; }
  if (!G.current("core", seq) || S.selecting) return;
  applyCore(block);
  renderCore();
}

// ---------------- Inspector data ----------------
async function syncInspector() {
  if (S.denied || !S.core || legacy() || !S.lab.phien.lab_moi && !S.core.dang_chon) { renderInspector(); return; }
  const jobs = [];
  const core = selected();
  // The record is read in parallel with the list (when a mốc is known), so the time data stays hidden after a
  // new event is one round trip plus one /quyen check.
  const record = core && S.moc ? loadStep(core, S.moc).then(renderInspector) : null;
  if (!S.index || R.stale(S.indexMeta) || S.indexError) jobs.push(loadIndex().then(renderInspector));
  if (core) jobs.push(loadSteps(core));
  await Promise.all(jobs);
  renderInspector();
  if (record) await record;
  else if (core && S.moc && selected() === core) await loadStep(core, S.moc);
  renderInspector();
}

const dropPreview = (id) => { const p = previews.get(id); if (p && p.url) URL.revokeObjectURL(p.url); previews.delete(id); };
function clearPreviews() { for (const id of [...previews.keys()]) dropPreview(id); }

// Resolves to the index read, or null when it failed. It waits in S.indexNext and replaces the one on screen
// only once a /quyen check sent after it arrived confirms its revision (promote()); navigation (openAtTin) may
// use it before that.
function loadIndex({ fresh = false } = {}) {
  return indexReq.run("moc", fresh ? Infinity : R.v.floor + 1, () => R.tick(), async (start) => {
    let got;
    try { got = await labFetch(`${LAB}/moc`, { start }); }
    catch (error) { S.indexError = C.failText(error); return null; }
    const index = got.data;
    if (!index || index.phien !== SID || S.denied) return null;
    S.indexError = null;
    const meta = { rev: got.rev, at: got.at };
    if (!S.indexNext || meta.at > S.indexNext.meta.at) S.indexNext = { index, meta };
    await checkRevision(got.at);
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
  const seq = G.begin("buoc");
  let steps;
  try { steps = (await labFetch(`${LAB}/core/${encodeURIComponent(core)}/buoc`)).data; } catch { return; }
  if (!G.current("buoc", seq) || !steps.core || steps.core.ma !== core || selected() !== core) return;
  S.steps = steps;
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
      const got = await labFetch(`${LAB}/core/${encodeURIComponent(core)}/moc/${moc}/dau_vao`, { start });
      const step = got.data;
      if (!C.stepMatches(step, want) || selected() !== core || S.moc !== moc || S.denied) return;
      const meta = { rev: got.rev, at: got.at };
      if (!S.stepNext || S.stepNext.key !== key || meta.at > S.stepNext.meta.at) S.stepNext = { step, key, meta };
      await checkRevision(got.at);
      promote();
    } catch (error) {
      // A 403 already hid everything in labFetch; the regular poll reads again (no loop on refusals).
      if (selected() !== core || S.moc !== moc) return;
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
  scrollMocIntoView();
  if (focusStep) $("step").focus({ preventScroll: true });
  const core = selected();
  if (core && !legacy()) loadStep(core, moc).then(renderInspector);
}

const indexShown = () => !!S.index && shown(S.indexMeta);

// ---------------- Inspector rendering ----------------
function eventsShown() {
  const list = (S.index && S.index.moc) || [];
  return S.all ? list : list.filter((e) => e.giao_core || e.moc === S.moc);
}

function stepItem(moc) {
  return ((S.steps && S.steps.buoc) || []).find((b) => b.moc === moc) || null;
}

function renderTimeline() {
  const events = eventsShown();
  const core = selected();
  const hideQuotes = !indexShown();   // Snippets come from the index: only from the confirmed newest revision.
  const items = events.map((ev) => {
    const label = C.eventLabel(ev, people(), convs());
    const st = ev.giao_core ? (core ? C.listState(stepItem(ev.moc)) : { code: "none", text: "không có Core" }) : { code: "khong_giao_core", text: "không giao Core" };
    const on = ev.moc === S.moc;
    return el("li", {}, el("button", { type: "button", class: `moc-item${on ? " on" : ""}`, "aria-current": on ? "true" : null,
      dataset: { moc: String(ev.moc), key: `moc-${ev.moc}` }, onclick: () => setMoc(ev.moc, { focusStep: !WIDE.matches }) },
    el("span", { class: "moc-n" }, ev.moc),
    el("span", { class: "moc-text" }, el("span", { class: "moc-title" }, label.title), label.sub && !hideQuotes ? el("span", { class: "moc-sub" }, label.sub) : null),
    el("span", { class: `st ${st.code}` }, st.text)));
  });
  replaceKeepingPlace($("moclist"), el("ol", { class: "moc-list", id: "moclist" },
    items.length ? items : el("li", { class: `empty small${S.indexError || S.denied ? " bad" : ""}` },
      S.denied ? "Danh sách mốc bị che: máy chủ từ chối trang Lab (403)." : S.index ? "Chưa có sự kiện." : S.indexError ? `Không tải được danh sách mốc: ${S.indexError}. Đang thử lại.` : "Đang tải mốc…")));
  const select = el("select", { id: "mocsel" }, events.map((ev) => {
    const label = C.eventLabel(ev, people(), convs());
    return el("option", { value: String(ev.moc), selected: ev.moc === S.moc }, `Mốc ${ev.moc} · ${label.title}`);
  }));
  select.addEventListener("change", () => setMoc(Number(select.value)));
  replaceKeepingPlace($("mocsel"), select);
  const shown = events.map((e) => e.moc);
  const i = shown.indexOf(S.moc);
  $("prev").disabled = i <= 0;
  $("next").disabled = i < 0 || i >= shown.length - 1;
  const latest = shown.at(-1);
  $("latest").disabled = !latest || latest === S.moc;
}

function scrollMocIntoView() {
  requestAnimationFrame(() => $("moclist").querySelector(".moc-item.on")?.scrollIntoView({ block: "nearest" }));
}

function renderHead() {
  const block = S.core;
  const entry = C.selectedEntry(block);
  const head = el("div", { class: "insp-core", id: "icore" },
    entry ? el("b", {}, C.coreName(entry)) : el("b", {}, C.selectionState(block).text),
    entry && entry.loai === "thu" ? el("span", { class: "label-test" }, entry.nhan) : null,
    entry && entry.loai === "that" ? el("span", { class: "label-real" }, "Core") : null,
    entry && entry.kha_dung === false ? el("span", { class: "label-off" }, "không khả dụng · chỉ đọc bản ghi đã lưu") : null,
    viewStep() && viewStep().luot ? el("span", { class: "mono small muted", title: "Lượt chạy của bản này trong phiên" }, viewStep().luot) : null);
  replaceKeepingPlace($("icore"), head);
  const ev = S.index && S.index.moc.find((e) => e.moc === S.moc);
  const label = ev ? C.eventLabel(ev, people(), convs()) : null;
  const status = el("div", { class: "insp-status", id: "istatus" },
    el("div", { class: "stat" }, el("span", { class: "ctl-label" }, "Đang xem"),
      el("b", {}, S.moc ? `Mốc ${S.moc}` : "—"), label ? el("span", { class: "muted" }, ` · ${label.title}`) : null),
    el("div", { class: "stat" }, el("span", { class: "ctl-label" }, "Tiến độ"),
      entry ? el("span", {}, `${entry.ten || entry.ma}: ${C.progressText(entry)}`) : el("span", { class: "muted" }, "Không có Core xử lý"),
      block ? el("span", { class: "muted small" }, ` · sự kiện mới nhất: mốc ${block.moc_moi_nhat}`) : null));
  replaceKeepingPlace($("istatus"), status);
}

function section(key, title, ...body) {
  return el("section", { class: `blk ${key}`, dataset: { key } }, el("h3", {}, title), body);
}

function fold(key, summary, ...body) {
  return makeFold(ui, key, summary, body);
}

function goButton(tin, key, text = "Tới tin trong Chat", ban = null) {
  return el("button", { type: "button", class: "small go", dataset: { key }, title: `Mở tin ${tin} trong Chat, giữ đường về mốc này`,
    onclick: () => goToSource(tin, key, ban) }, icon("chat"), text);
}

function partRow(message, part, owner) {
  const id = `${message.tin}.v${message.ban}.${part.ma}`;
  if (part.an) {
    // What the processor got was "no access"; the step's own thieu_nguon says why (§5.3), matched on tin, ban, phan.
    const why = part.an === "khong_co_quyen" && owner === "input" ? C.missingFor(viewStep(), message.tin, message.ban, part.ma) : null;
    const pv = previews.get(id);
    const denied = pv && pv.state === "che" && pv.view === `${selected()}@${S.moc}` ? ` · Ảnh đã bị che: ${pv.text}.` : "";
    return el("li", { class: "part hidden" }, el("span", { class: "pk" }, C.partWord(part)),
      el("span", { class: "muted" }, (why ? `Core nhận: không có quyền · ${C.missingText(why)}` : C.hiddenText(part.an)) + denied));
  }
  if (part.loai === "chu") return el("li", { class: "part" }, el("span", { class: "pk" }, "chữ"), el("span", { class: "quote-text" }, part.noi_dung));
  const canPreview = part.dang === "anh" && owner === "input";
  const pv = canPreview ? previews.get(id) : null;
  const live = pv && pv.view === `${selected()}@${S.moc}` ? pv : null;
  const pvKey = { dataset: { key: `pv-${id}` } };
  let preview = null;
  if (live && live.state === "ok" && !shown(live)) {
    // Bytes arrived but their revision is not confirmed by a check sent afterwards (or is already older).
    preview = el("span", { class: "small muted", ...pvKey }, "Đang kiểm lại quyền đọc ảnh…");
  } else if (canPreview && (!live || live.state === "loi")) {
    preview = [live ? el("span", { class: "small bad" }, `Không tải được ảnh: ${live.text}.`) : null,
      el("button", { type: "button", class: "small", ...pvKey, onclick: () => loadPreview(message.tin, message.ban, part.ma, id) },
        icon("image"), live ? "Thử lại" : "Xem ảnh")];
  } else if (live && live.state === "dang") preview = el("span", { class: "small muted", ...pvKey }, "Đang tải ảnh theo quyền hiện tại…");
  else if (live && live.state === "ok") preview = el("img", { class: "pv", src: live.url, alt: `Ảnh ${message.tin} bản ${message.ban} được phép đọc` });
  else if (live) preview = el("span", { class: "small muted", ...pvKey }, live.state === "che" ? `Ảnh đã bị che: ${live.text}.` : `Không có ảnh: ${live.text}.`);
  return el("li", { class: "part" }, el("span", { class: "pk" }, C.partWord(part)),
    el("span", {}, `${part.ten || part.ma}${part.kich_thuoc ? ` · ${Math.max(1, Math.round(part.kich_thuoc / 1024))} KB` : ""}`),
    preview);
}

// Image of exactly the version this step received, checked by the server against current access.
// Bytes come through fetch so their revision header can be read; they are drawn only after a /quyen check
// sent after they arrived confirms that revision. A 403 hides every source-derived item on the page at once.
async function loadPreview(tin, ban, phan, id) {
  const core = selected(), moc = S.moc;
  if (!core || !moc) return;
  const start = R.tick();
  const entry = { state: "dang", view: `${core}@${moc}`, tin, ban, phan, start };
  dropPreview(id);
  previews.set(id, entry);
  renderInspector();
  const still = () => previews.get(id) === entry && selected() === core && S.moc === moc;
  const put = (next) => { if (still()) { previews.set(id, { ...entry, ...next }); renderInspector(); return true; } return false; };
  const q = new URLSearchParams({ tin, ban: String(ban), phan });
  try {
    const got = await labFetch(`${LAB}/core/${encodeURIComponent(core)}/moc/${moc}/tep?${q}`, { start, blob: true });
    if (!still()) return;
    if (R.stale(got)) { dropPreview(id); renderInspector(); return; }   // Older than what the page knows: never drawn.
    // Kept, but drawn only while a check sent after it confirms its revision (partRow uses shown()).
    const url = URL.createObjectURL(got.data);
    if (!put({ state: "ok", url, rev: got.rev, at: got.at })) { URL.revokeObjectURL(url); return; }
    await checkRevision(got.at);
    renderInspector();
  } catch (error) {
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

function messageBlock(message, owner, i) {
  const key = `${owner}-${message.tin}-${i}`;
  if (message.thu_hoi) return el("li", { class: "msg" }, el("div", { class: "msg-head" }, el("b", {}, message.tin), el("span", { class: "muted" }, "đã thu hồi")), goButton(message.tin, key));
  return el("li", { class: "msg" },
    el("div", { class: "msg-head" }, el("b", {}, message.tin),
      el("span", { class: "muted" }, ` · ${message.nguoi_gui ? nameOf(message.nguoi_gui) : "người gửi ẩn"} · bản ${message.ban}`),
      message.su_kien ? el("span", { class: "mono small muted" }, ` · ${message.su_kien}`) : null),
    el("ul", { class: "parts" }, (message.phan || []).map((p) => partRow(message, p, owner))),
    goButton(message.tin, key, undefined, message.ban));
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
  if (legacy()) {
    out.append(section("note", "Phiên cũ", el("p", {}, `Hệ ${block.core_cu ? block.core_cu.ma : "cũ"} của phiên này đã tắt. Lab mới không chạy lại hệ cũ, kể cả khi mở lại hay xem bản ghi.`),
      el("p", { class: "muted" }, "Chat, quyền, biên nhận, tệp và thẻ đã lưu vẫn mở trong Chat. Bản ghi phân tích của hệ cũ chưa có cách đọc an toàn trong Lab mới.")));
    return replaceKeepingPlace(box, out);
  }
  if (S.selecting) {
    out.append(el("div", { class: "head wait" }, el("b", {}, "Đang đổi Core xử lý"), el("p", {}, `Đang chuyển sang ${S.selecting.ten}. Inspector chỉ hiện bản ghi sau khi máy chủ xác nhận bản được chọn.`)));
    return replaceKeepingPlace(box, out);
  }
  const ev = S.index && S.index.moc.find((e) => e.moc === S.moc);
  if (!core) {
    out.append(el("div", { class: "head none" }, el("b", {}, "Không có Core xử lý"),
      el("p", {}, block.tinh_trang === "chua_co_core" ? "Lab này chưa có bản Core khả dụng nên không có bản ghi phân tích. Sự kiện nền tảng vẫn được ghi." : "Phiên chưa chọn Core.")));
    // No Core: the event content follows the same rule; say why it is hidden (HTTP code, lost connection).
    const fail = S.indexError || S.revError;
    if (ev && indexShown()) out.append(eventSection(ev));
    else if (fail || S.index) out.append(el("div", { class: `head ${fail ? "bad" : "wait"}`, role: fail ? "alert" : null },
      el("b", {}, fail ? "Không tải được sự kiện" : "Đang kiểm lại quyền đọc"),
      el("p", {}, fail ? `${S.indexError ? `Danh sách mốc: ${S.indexError}` : `Phiên bản quyền đọc: ${S.revError}`}. Nội dung sự kiện tạm ẩn. Đang thử lại mỗi giây.`
        : "Nội dung sự kiện chỉ hiện khi danh sách mốc theo quyền hiện tại được xác nhận.")));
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
    const title = err ? "Không tải được bản ghi" : S.revError ? "Không kiểm được quyền đọc" : R.v.hold ? "Đang đổi quyền đọc"
      : expired ? "Quá hạn xác nhận quyền đọc" : "Đang kiểm lại quyền đọc";
    const text = err
      ? `${name} tại mốc ${S.moc}: ${err.text}. Lab không hiện bản ghi cũ khi chưa kiểm lại quyền đọc. Đang thử lại mỗi giây.`
      : S.revError
        ? `Hỏi phiên bản quyền đọc của phiên: ${S.revError}. Lab che bản ghi, trích đoạn, dấu đọc tệp và ảnh cho tới khi kiểm lại được. Đang thử lại.`
        : expired
          ? `Lần xác nhận quyền gần nhất được gửi hơn ${R.validMs / 1000} giây trước và máy chủ chưa xác nhận lần nào mới hơn. Lab che bản ghi, trích đoạn, dấu đọc tệp và ảnh cho tới khi có xác nhận mới.`
          : `Bản ghi của ${name} tại mốc ${S.moc} chỉ hiện khi máy chủ trả bản theo quyền hiện tại và một lần kiểm gửi sau đó xác nhận, trong vòng ${R.validMs / 1000} giây.`;
    const denied = [...previews.values()].find((p) => p.state === "che" && p.view === key);
    out.append(el("div", { class: `head ${fail ? "bad" : "wait"}`, role: fail ? "alert" : null, "aria-busy": fail ? null : "true" },
      el("b", {}, title), el("p", {}, text),
      denied ? el("p", { class: "small" }, `Ảnh ${denied.tin} bản ${denied.ban} đã bị che: ${denied.text}. Lab che toàn bộ bản ghi đã đọc trước đó và tải lại theo quyền hiện tại.`) : null,
      S.indexError ? el("p", { class: "small bad" }, `Danh sách mốc: ${S.indexError}. Đang thử lại.`) : null));
    if (ev) out.append(eventSection(ev));
    return replaceKeepingPlace(box, out);
  }
  const head = C.stepHeadline(step, name, entry);
  out.append(el("div", { class: `head ${head.tone}` },
    err ? el("p", { class: "small bad" }, `Lần tải lại gần nhất lỗi: ${err.text}. Bản đang hiện đã kiểm quyền với ${S.stepMeta.rev} sự kiện và chưa có sự kiện nào sau đó.`) : null,
    el("div", { class: "head-line" }, el("b", {}, head.title), el("span", { class: "muted" }, ` · ${name} · mốc ${step.moc}`), step.lan > 1 ? el("span", { class: "muted" }, ` · lần ${step.lan}`) : null),
    el("p", {}, head.text),
    step.loi ? el("p", { class: "mono small bad" }, step.loi) : null,
    step.xong_sau_bo_chon ? el("p", { class: "flag" }, `Kết quả về sau khi ${name} bị bỏ chọn. Chỉ thuộc ${name}, không đi tới nền tảng.`) : null,
    step.can_xet_lai ? el("p", { class: "flag warn" }, icon("alert"), `Cần xét lại: kết quả dựa trên nguồn nay không còn được đọc (${(step.an_sau_xu_ly || []).map((s) => C.sourceLabel(s, S.index, people())).join(", ")}). Phần đó đã gỡ khỏi bản ghi.`) : null));
  if (step.trang_thai !== "khong_giao_core") {
    out.append(assessmentSection(step), platformSection(step), inputSection(step), usedSection(step), gapSection(step));
    out.append(fold(`mem-${core}`, "Bộ nhớ và tệp đã đọc", memoryBody(step)));
    out.append(fold(`tech-${core}`, "Bản ghi kỹ thuật", techBody(step)));
  } else if (ev) out.append(eventSection(ev));
  replaceKeepingPlace(box, out);
}

// The Lab page was refused (403 without a permission number). Nothing derived from sources is kept; polling has
// stopped. Say why, when the page checks again on its own, and let the person check now.
function deniedNote() {
  const d = S.denied;
  const operator = d.code === "can_quyen_dieu_khien";
  const when = d.checking ? "Đang kiểm lại…" : d.timer ? `Tự kiểm lại lúc ${new Date(d.next).toLocaleTimeString("vi-VN")} (giãn dần tới 30 giây một lần).` : "";
  return el("div", { class: "head bad", role: "alert" },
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
    Array.isArray(ev.phan) && !indexShown() ? el("p", { class: "small muted" }, "Nội dung tạm ẩn trong lúc kiểm lại quyền đọc.")
      : Array.isArray(ev.phan) ? el("ul", { class: "parts" }, ev.phan.map((p) => partRow({ tin: ev.tin, ban: ev.ban }, p, "event"))) : null,
    ev.tin ? goButton(ev.tin, `ev-${ev.moc}`, undefined, ev.ban) : null);
}

function assessmentSection(step) {
  const r = step.ket_qua;
  let body;
  if (step.trang_thai !== "xong") body = el("p", { class: "muted" }, "Chưa có: bước chưa xong.");
  else if (r && r.loai === "bo_thu") body = [el("p", {}, el("b", {}, "Không có nhận định. "), r.ghi_chu), el("p", { class: "small label-test" }, r.nhan)];
  else if (r && r.danh_gia !== undefined && r.danh_gia !== null) body = [el("p", { class: "small muted" }, "Hiển thị thô: định dạng nhận định của Core chưa được thống nhất với Lab."), el("pre", {}, JSON.stringify(r.danh_gia, null, 2))];
  else body = el("p", { class: "muted" }, "Bản ghi không có nhận định.");
  return section("assess", "Nhận định của Core", body);
}

function platformSection(step) {
  return section("platform", "Nền tảng", el("dl", { class: "kv" }, C.platformLines(step).map((l) => [el("dt", {}, l.k), el("dd", {}, l.v)])),
    el("p", { class: "small muted" }, "Nền tảng quyết định cảnh báo, không phải Core. Mở Inspector không tạo biên nhận đọc cho ai."));
}

function inputSection(step) {
  const input = step.dau_vao;
  if (!input) return section("input", "Đầu vào Core thực nhận", el("p", { class: "muted" }, step.trang_thai === "chua_xu_ly" ? "Chưa có: bước chưa chạy." : "Bản ghi không có đầu vào."));
  const horizon = C.inputHorizon(step);
  const history = input.lich_su || [];
  const delivered = input.su_kien;
  return section("input", "Đầu vào Core thực nhận",
    horizon ? el("p", { class: horizon.ok ? "small" : "small bad" }, horizon.ok
      ? `Sự kiện mới nhất trong đầu vào: p${horizon.moc}, không sau mốc ${step.moc}.`
      : `Sai mốc: đầu vào có sự kiện p${horizon.moc} sau mốc ${step.moc}.`) : null,
    el("p", { class: "small muted" }, `Quyền áp dụng: phần được đọc tại mốc ${step.moc} giao với quyền lúc Core xử lý (khi phiên có ${input.quyen_hien_hanh_den_moc} sự kiện). Phần bị ẩn chỉ còn mã và loại.${step.can_xet_lai ? " Quyền đã bị thu thêm sau đó, xem dòng Cần xét lại ở trên." : ""}`),
    step.che_do_xu_ly === "dung_lai" ? el("p", { class: "small muted" }, "Đầu vào dựng lại có thể khác điều có lúc sự kiện diễn ra. Hai bản khác nhau tại cùng mốc có thể do đầu vào khác, không chỉ do năng lực.") : null,
    delivered ? el("div", { class: "sub" }, el("h4", {}, "Sự kiện được giao"), deliveredBody(delivered)) : null,
    makeFold(ui, `hist-${selected()}`, `Lịch sử được giao · ${history.length} tin`, el("ol", { class: "msgs" }, history.map((m, i) => messageBlock(m, "input", i)))));
}

function deliveredBody(ev) {
  const label = C.eventLabel({ ...ev, nguoi: ev.nguoi_gui || ev.nguoi }, people(), convs());
  return [el("p", {}, el("b", {}, label.title), el("span", { class: "mono small muted" }, ` · ${ev.id}`)),
    Array.isArray(ev.phan) ? el("ul", { class: "parts" }, ev.phan.map((p) => partRow({ tin: ev.tin, ban: ev.ban }, p, "input"))) : null];
}

function usedSection(step) {
  const r = step.ket_qua;
  if (!r) return section("used", "Nguồn Core đã dùng", el("p", { class: "muted" }, "Chưa có."));
  const excerpts = Array.isArray(r.trich) ? r.trich : [];
  const seen = new Set(excerpts.map((t) => t.nguon));
  const extra = (Array.isArray(r.nguon_thay) ? r.nguon_thay : []).filter((s) => typeof s === "string" && !seen.has(s));
  const row = (source, text, hidden) => {
    const s = C.parseSource(source);
    return el("li", { class: `src${hidden ? " hidden" : ""}` },
      el("span", { class: "src-name", title: source }, C.sourceLabel(source, S.index, people())),
      el("span", { class: hidden ? "muted" : "quote-text" }, text),
      s ? goButton(s.tin, `src-${source}`, "Tới nguồn", s.ban) : null);
  };
  return section("used", "Nguồn Core đã dùng",
    excerpts.length || extra.length ? el("ul", { class: "srcs" },
      excerpts.map((t) => (t.an ? row(t.nguon, C.hiddenText(t.an), true) : row(t.nguon, t.doan || "", false))),
      extra.map((s) => row(s, "được thấy, không trích", false))) : el("p", { class: "muted" }, "Không dùng nguồn nào."));
}

function gapSection(step) {
  const missing = step.thieu_nguon || [];
  const changed = (step.khac_luc_dau || []).filter((c) => c.ly_do === "da_sua_sau_moc" || c.ly_do === "thu_hoi_sau_moc" && !missing.some((m) => m.tin === c.tin));
  const items = [
    ...missing.map((m) => el("li", {}, el("b", {}, `${m.tin} · ${m.loai === "chu" ? "chữ" : "tệp"} ${m.phan}`), ` — ${C.missingText(m.ly_do)}`)),
    ...changed.map((c) => el("li", {}, el("b", {}, c.tin), c.ly_do === "da_sua_sau_moc" ? ` — đã sửa sau mốc: bản tại mốc ${c.ban_tai_moc}, nay bản ${c.ban_hien_hanh}` : ` — ${C.missingText(c.ly_do)}`)),
  ];
  return section("gap", "Thiếu và khác lúc đầu", items.length ? el("ul", { class: "gaps" }, items)
    : el("p", { class: "muted" }, "Không thiếu nguồn và đầu vào không khác lúc đầu."),
  el("p", { class: "small muted" }, "Core không thấy danh sách này. Chỉ Inspector thấy lý do thiếu."));
}

function memoryBody(step) {
  const reads = Object.entries(step.doc_nho || {});
  const files = step.doc_tep || [];
  const revoked = step.an_sau_xu_ly || [];
  const gone = (k) => revoked.some((src) => k.endsWith(`:${src}`) || k.includes(`${src}.`) || k.endsWith(src));
  return [el("h4", {}, `Bộ nhớ của ${selected()} đã đọc · ${reads.length}`),
    el("p", { class: "small muted" }, "Chỉ hiện tên khóa và mốc ghi, không hiện giá trị dẫn xuất."),
    reads.length ? el("ul", { class: "mono small" }, reads.map(([k, m]) => el("li", { class: gone(k) ? "muted" : "" },
      `${k} · ghi ở mốc ${m}${gone(k) ? " · nguồn đã thu quyền" : ""}`))) : el("p", { class: "muted small" }, "Không đọc bộ nhớ."),
    el("h4", {}, `Tệp đã đọc byte · ${files.length}`),
    files.length ? el("ul", { class: "mono small" }, files.map((f) => {
      const src = `${f.tin}.v${f.ban}.${f.phan}`;
      const lost = revoked.includes(src);
      return el("li", { class: lost ? "muted" : "" }, `${src} · ${f.ket_qua}${lost ? " · nguồn đã thu quyền, chỉ còn nhật ký đọc" : ""}`);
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
  if (!S.open || !S.lab) return;
  const now = renderAt = clock();
  try {
    promote();
    renderHead();
    renderTimeline();
    renderStep();
    renderReturn();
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
  S.open = open;
  // Closing forgets every image; opening again draws nothing derived until an index read after this moment.
  if (open) R.invalidate(); else clearPreviews();
  writeUrl();
  syncActive();
  renderInspector();
  renderReturn();
  if (open) { syncInspector().then(scrollMocIntoView); }
}

// ---------------- Source ↔ Chat with a way back ----------------
// "Xem trong Inspector" on a message: open the event of exactly the version shown in Chat. The index is read
// again first, so an edit that Chat already shows is found on the first click.
async function openAtTin(tin, ban) {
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
  const conv = C.convOfTin(S.index, tin);
  const role = C.roleForConv(convs(), conv, S.vai);
  S.ret = { moc: S.moc, vai: S.vai, key, tin, ban, other: null };
  if (role !== S.vai) {
    toast(`Đổi vai sang ${nameOf(role)}: ${nameOf(S.vai)} không ở hội thoại có tin ${tin}.`, "info");
    showRole(role, { quiet: true });
  }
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
  S.ret = null;
  if (r.vai !== S.vai) showRole(r.vai, { quiet: true });
  setOpen(true);
  setMoc(r.moc);
  renderInspector();
  requestAnimationFrame(() => {
    const target = $("insp").querySelector(`[data-key="${CSS.escape(r.key)}"]`);
    if (target) { for (let p = target.parentElement; p; p = p.parentElement) if (p.tagName === "DETAILS") p.open = true;
      target.focus({ preventScroll: true }); target.scrollIntoView({ block: "center" }); target.classList.add("returned");
      setTimeout(() => target.classList.remove("returned"), 2000); }
    else $("step").focus({ preventScroll: true });
  });
}

// ---------------- Wiring ----------------
$("toggle").addEventListener("click", () => setOpen(!S.open));
$("close").addEventListener("click", () => setOpen(false));
$("return").addEventListener("click", goBack);
$("corechip").addEventListener("click", (e) => { e.stopPropagation(); setPop(!S.popOpen); });
$("corepop").addEventListener("click", (e) => e.stopPropagation());
document.addEventListener("click", () => { if (S.popOpen) setPop(false); });
document.addEventListener("keydown", (e) => {
  if (e.key !== "Escape" || e.defaultPrevented) return;
  if (S.popOpen) { e.preventDefault(); setPop(false, true); return; }
  if (S.ret && !e.target.closest?.("input, textarea, select")) { e.preventDefault(); goBack(); }
});
$("prev").addEventListener("click", () => { const list = eventsShown().map((e) => e.moc); const i = list.indexOf(S.moc); if (i > 0) setMoc(list[i - 1]); });
$("next").addEventListener("click", () => { const list = eventsShown().map((e) => e.moc); const i = list.indexOf(S.moc); if (i >= 0 && i < list.length - 1) setMoc(list[i + 1]); });
$("latest").addEventListener("click", () => { const last = eventsShown().at(-1); if (last) setMoc(last.moc); });
$("allev").checked = S.all;
$("allev").addEventListener("change", (e) => { S.all = e.target.checked; ui.set("all", S.all); renderTimeline(); });
WIDE.addEventListener("change", () => { syncActive(); renderInspector(); renderReturn(); });
document.addEventListener("visibilitychange", syncActive);

async function start() {
  try {
    S.lab = (await labFetch(LAB)).data;
  } catch (error) {
    $("sname").textContent = error.status === 403 ? "Cần quyền điều khiển Lab" : "Không mở được phiên";
    $("smeta").textContent = error.status === 403 ? "Mở đường dẫn điều khiển in trong cửa sổ máy chủ một lần." : error.message;
    document.body.classList.add("lab-failed");
    return;
  }
  const p = S.lab.phien;
  document.title = `${p.ten || p.id} · Safeguard Lab`;
  $("sname").textContent = p.ten || p.id;
  $("sname").title = p.id;
  const n = S.lab.nguoi.length, h = S.lab.hoi_thoai.length;
  $("smeta").textContent = `${n} người${h ? ` · ${h} hội thoại` : ""}${p.phien_cu ? " · phiên cũ" : ""}`;
  if (!S.vai || !S.lab.vai[S.vai]) S.vai = S.lab.nguoi.find((x) => S.lab.vai[x.id])?.id || Object.keys(S.lab.vai)[0];
  applyCore(S.lab.core);
  renderCore();
  showRole(S.vai, { quiet: true });
  renderInspector();
  if (S.open) syncInspector().then(scrollMocIntoView);
  // Status every 1 s while the Inspector is open (2 s closed). The records do not wait for /core: a failing
  // status poll must not keep data on screen.
  // While the page is refused (S.denied) none of these run; only the bounded probe in deny() does.
  const tick = () => {
    if (!S.denied) {
      once("core", pollCore);
      if (S.open) once("sync", syncInspector);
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

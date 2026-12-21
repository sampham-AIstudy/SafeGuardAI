// Lab session page: one session, one role at a time, one selected Core, one Inspector.
// Each role keeps its own chat frame (token, drafts, files, replies, receipts). The Inspector always shows the
// version the server reports as selected and drops any response that does not name the version and mốc asked for.
// Read access can change at any platform event. Records, quotes, previews and derived data are drawn only when
// they were requested after the last known loss of access and no newer event is still unclassified (lab-core freshness).
"use strict";

const SID = decodeURIComponent(location.pathname.split("/").filter(Boolean)[1] || "");
const LAB = `/api/lab/${encodeURIComponent(SID)}`;
const C = LabCore;
const G = C.gate();
const F = C.freshness();
const stepReq = C.single();
const indexReq = C.single();
const ui = uiStore("lab:" + SID);
const WIDE = matchMedia("(min-width: 1100px)");
const query = new URLSearchParams(location.search);

const S = {
  lab: null, core: null, index: null, indexError: null, steps: null, step: null, stepKey: null, stepKnown: -1, stepError: null,
  vai: query.get("vai") || ui.get("vai", null),
  open: query.get("i") === "1",
  moc: query.has("moc") && /^\d+$/.test(query.get("moc")) ? Number(query.get("moc")) : null,
  selecting: null, ret: null, all: ui.get("all", false), popOpen: false,
};
const frames = new Map();   // role id -> iframe
// Inspector image previews: tin.vN.part -> {state, view: "core@moc", stamp, url?, text?}. Cleared on any change of
// version, mốc or open state, and dropped when a later loss of access is known.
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
  if (phase === "truoc") F.before();
  else if (phase === "sau") F.after();
  else return;
  dropUntrusted();
  renderInspector();
  if (phase === "sau") { if (S.open) syncInspector(); pollCore(); }
}

// ---------------- Core selection ----------------
function applyCore(block) {
  const before = selected();
  S.core = block;
  F.seeEvents(block.moc_moi_nhat);   // Newer events stay unclassified (nothing derived is drawn) until the index has them.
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
    const out = await api(`${LAB}/core`, { ma: entry.ma, ma_yeu_cau: S.selecting.id }, { retries: 2 });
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
  if (S.selecting) return;
  const seq = G.begin("core");
  let block;
  try { block = await api(`${LAB}/core`, undefined, { retries: 0 }); } catch { return; }
  if (!G.current("core", seq) || S.selecting) return;
  const wasPending = F.pending();
  applyCore(block);
  renderCore();
  if (!S.open) return;
  if (F.pending() && !wasPending) renderInspector();   // New events: hide derived data now, not after the index.
  syncInspector();
}

// ---------------- Inspector data ----------------
async function syncInspector() {
  if (!S.core || legacy() || !S.lab.phien.lab_moi && !S.core.dang_chon) { renderInspector(); return; }
  const jobs = [];
  if (!S.index || F.pending()) jobs.push(loadIndex());
  const core = selected();
  if (core) jobs.push(loadSteps(core));
  await Promise.all(jobs);
  renderInspector();   // The index decides at once whether a kept record may be drawn again.
  if (core && S.moc && selected() === core) await loadStep(core, S.moc);
  renderInspector();
}

const dropPreview = (id) => { const p = previews.get(id); if (p && p.url) URL.revokeObjectURL(p.url); previews.delete(id); };
function clearPreviews() { for (const id of [...previews.keys()]) dropPreview(id); }

// Forget whatever was requested before the last known loss of access.
function dropUntrusted() {
  const limit = F.v.lastReduce;
  if (S.step && S.stepKnown < limit) { S.step = null; S.stepKey = null; S.stepKnown = -1; }
  for (const [id, p] of previews) if (p.stamp < limit) dropPreview(id);
}

// Resolves to the index read (applied when it is the newest), or null when it failed.
function loadIndex({ fresh = false } = {}) {
  const need = fresh ? Infinity : F.v.holdNeed;
  return indexReq.run("moc", need, () => F.startIndex(), async (gen) => {
    let index;
    try { index = await api(`${LAB}/moc`, undefined, { retries: 0 }); }
    catch (error) { S.indexError = C.failText(error); return null; }
    if (!index || index.phien !== SID) return null;
    if (F.applyIndex(index, gen)) {
      S.index = index;
      S.indexError = null;
      dropUntrusted();
      if (!S.moc) {
        const core = index.moc.filter((e) => e.giao_core);
        S.moc = (core.at(-1) || index.moc.at(-1) || {}).moc || null;
        writeUrl();
      }
    }
    return index;
  }).promise;
}

async function loadSteps(core) {
  const seq = G.begin("buoc");
  let steps;
  try { steps = await api(`${LAB}/core/${encodeURIComponent(core)}/buoc`, undefined, { retries: 0 }); } catch { return; }
  if (!G.current("buoc", seq) || !steps.core || steps.core.ma !== core || selected() !== core) return;
  S.steps = steps;
}

// One record request in flight. Each poll reuses it unless it started before a known loss of access.
function loadStep(core, moc) {
  const want = { phien: SID, core, moc };
  const key = `${core}@${moc}`;
  return stepReq.run(key, F.v.lastReduce, () => F.stamp(), async (stamp) => {
    try {
      const step = await api(`${LAB}/core/${encodeURIComponent(core)}/moc/${moc}/dau_vao`, undefined, { retries: 0 });
      if (!C.stepMatches(step, want) || selected() !== core || S.moc !== moc) return;
      if (stamp < F.v.lastReduce) return;                      // Asked before access was taken away.
      if (S.stepKey === key && S.stepKnown > stamp) return;    // A newer answer is already in place.
      S.step = step; S.stepKey = key; S.stepKnown = stamp; S.stepError = null;
    } catch (error) {
      if (selected() !== core || S.moc !== moc) return;
      S.stepError = { key, text: C.failText(error), at: Date.now() };
    }
  }).promise;
}

// The record of the selected version at the viewed mốc, only when its access check is current.
function viewStep() {
  const core = selected();
  if (!core || !S.moc || !S.step || S.stepKey !== `${core}@${S.moc}`) return null;
  return F.trusted(S.stepKnown) ? S.step : null;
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
  const hideQuotes = F.pending();   // Snippets come from the index; newer events may have taken access away.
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
    items.length ? items : el("li", { class: "empty small" }, S.index ? "Chưa có sự kiện." : "Đang tải mốc…")));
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
  if (part.an) return el("li", { class: "part hidden" }, el("span", { class: "pk" }, C.partWord(part)), el("span", { class: "muted" }, C.hiddenText(part.an)));
  if (part.loai === "chu") return el("li", { class: "part" }, el("span", { class: "pk" }, "chữ"), el("span", { class: "quote-text" }, part.noi_dung));
  const canPreview = part.dang === "anh" && owner === "input";
  const pv = canPreview ? previews.get(id) : null;
  const live = pv && pv.view === `${selected()}@${S.moc}` && F.trusted(pv.stamp) ? pv : null;
  const pvKey = { dataset: { key: `pv-${id}` } };
  let preview = null;
  if (canPreview && (!live || live.state === "loi")) {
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
// The answer is kept only for the same version, mốc and access horizon it was asked under.
async function loadPreview(tin, ban, phan, id) {
  const core = selected(), moc = S.moc;
  if (!core || !moc) return;
  const entry = { state: "dang", view: `${core}@${moc}`, stamp: F.stamp() };
  dropPreview(id);
  previews.set(id, entry);
  renderInspector();
  const still = () => previews.get(id) === entry && selected() === core && S.moc === moc && F.v.lastReduce <= entry.stamp;
  const put = (next) => { if (still()) { previews.set(id, { ...entry, ...next }); renderInspector(); return true; } return false; };
  const q = new URLSearchParams({ tin, ban: String(ban), phan });
  try {
    const response = await fetch(`${LAB}/core/${encodeURIComponent(core)}/moc/${moc}/tep?${q}`, { cache: "no-store" });
    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      if (response.status === 403) put({ state: "che", text: C.previewBlocked(body.loi) });
      else if (response.status === 404) put({ state: "thieu", text: body.loi === "phan_khong_co_trong_dau_vao" ? "phần này không có trong đầu vào đã giao" : C.failText({ status: 404, code: body.loi }) });
      else put({ state: "loi", text: C.failText({ status: response.status, code: body.loi }) });
      return;
    }
    const blob = await response.blob();
    if (!still()) return;
    const url = URL.createObjectURL(blob);
    if (!put({ state: "ok", url })) URL.revokeObjectURL(url);
  } catch (error) { put({ state: "loi", text: C.failText(error) }); }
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
    if (ev) out.append(eventSection(ev));
    return replaceKeepingPlace(box, out);
  }
  if (!S.moc) { out.append(el("p", { class: "muted" }, "Chọn một mốc để xem.")); return replaceKeepingPlace(box, out); }
  const key = `${core}@${S.moc}`;
  const step = viewStep();
  const err = S.stepError && S.stepError.key === key ? S.stepError : null;
  if (!step) {
    // Nothing kept from an earlier answer is drawn until access is checked again: no record, quote,
    // file-read mark, derived key or image.
    const checking = F.pending();
    const title = err ? "Không tải được bản ghi" : checking ? "Đang kiểm lại quyền đọc" : "Đang tải bản ghi";
    const text = err
      ? `${name} tại mốc ${S.moc}: ${err.text}. Lab không hiện bản ghi cũ khi chưa kiểm lại quyền đọc. Đang thử lại mỗi giây.`
      : checking
        ? `Có sự kiện mới hoặc thay đổi quyền chưa kiểm. Bản ghi của ${name} tại mốc ${S.moc} chỉ hiện lại khi máy chủ trả bản theo quyền hiện tại.${S.indexError ? ` Danh sách mốc: ${S.indexError}, đang thử lại.` : ""}`
        : `${name} tại mốc ${S.moc}…`;
    out.append(el("div", { class: `head ${err ? "bad" : "wait"}`, role: err ? "alert" : null, "aria-busy": err ? null : "true" },
      el("b", {}, title), el("p", {}, text)));
    if (ev) out.append(eventSection(ev));
    return replaceKeepingPlace(box, out);
  }
  const head = C.stepHeadline(step, name, entry);
  out.append(el("div", { class: `head ${head.tone}` },
    err ? el("p", { class: "small bad" }, `Lần tải lại gần nhất lỗi: ${err.text}. Bản đang hiện đã kiểm quyền với ${S.stepKnown} sự kiện và chưa có sự kiện nào sau đó.`) : null,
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

function eventSection(ev) {
  const label = C.eventLabel(ev, people(), convs());
  return section("event", "Sự kiện nền tảng tại mốc",
    el("p", {}, el("b", {}, label.title), el("span", { class: "mono small muted" }, ` · ${ev.id}${ev.nhip !== undefined ? ` · nhịp ${ev.nhip}` : ""}`)),
    Array.isArray(ev.phan) && F.pending() ? el("p", { class: "small muted" }, "Nội dung tạm ẩn trong lúc kiểm lại quyền đọc.")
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

function renderInspector() {
  document.body.classList.toggle("insp-open", S.open);
  $("insp").hidden = !S.open;
  $("toggle").setAttribute("aria-pressed", String(S.open));
  if (!S.open || !S.lab) return;
  renderHead();
  renderTimeline();
  renderStep();
  renderReturn();
}

function setOpen(open) {
  if (open === S.open) return;
  S.open = open;
  // Closing forgets every image; opening again draws nothing derived until an index read after this moment.
  if (open) F.recheck(); else clearPreviews();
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
    S.lab = await api(LAB, undefined, { retries: 2 });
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
  const tick = async () => { await pollCore(); setTimeout(tick, S.open ? 1000 : 2000); };
  setTimeout(tick, 1000);
}
start();

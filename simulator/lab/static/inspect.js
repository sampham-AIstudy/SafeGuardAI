"use strict";

const SID = location.pathname.split("/").filter(Boolean)[1];
const BASE = `/api/inspect/${SID}`;
const rows = [];          // Loaded immutable trace rows.
let data = null;          // Latest messages, commands and display state.
// Selection, filters and open folds survive redraws and reloads in this tab.
const ui = uiStore("insp:" + SID);
let selected = ui.get("sel", null);        // Manual or most recent automatic selection.
let shown = { i: null, ly_do: "chua_chon" }; // Turn displayed in detailTarget.
let messageFilter = ui.get("tin", null);   // Message filter.
let convFilter = ui.get("conv", null);     // Conversation filter for lab-messaging/3.
let lastRender = "";
document.getElementById("onlyAction").checked = ui.get("only", false);
document.getElementById("follow").checked = ui.get("follow", true);
function saveFilters() {
  ui.set("tin", messageFilter);
  ui.set("conv", convFilter);
  ui.set("only", document.getElementById("onlyAction").checked);
  ui.set("follow", document.getElementById("follow").checked);
  ui.set("sel", selected);
}
const fold = (key, summary, ...body) => makeFold(ui, key, summary, ...body);
// Folds written in inspect.html (reports, settings groups, list options) also reopen after a reload.
// The header launcher menu is a transient menu and stays closed.
document.querySelectorAll("details.report, #settings details").forEach((d) => {
  keepOpen(ui, "page:" + (d.id || d.querySelector("summary")?.textContent.trim() || ""), d);
});
// Wide screens keep the list and the turn side by side; narrow screens show one at a time.
const wide = matchMedia("(min-width: 960px)");
// Human label for a message reference such as m2@2. The code stays in the tooltip.
function refLabel(ref) {
  const [tin, ban] = String(ref).split("@");
  const m = data && truthOf(tin);
  if (!m) return "tin " + tin;
  return `tin của ${who(m.nguoi_gui)}` + (m.ban.length > 1 && ban ? ` (bản ${ban})` : "");
}
// Evidence names must tell two messages from the same sender apart. Quote the cited
// version only when Safeguard may read the whole message now; otherwise name the
// file kind or the send tick, never text the platform hides from Safeguard.
function refHint(ref) {
  const [tin, ban] = String(ref).split("@");
  const m = data && truthOf(tin);
  if (!m) return null;
  const b = m.ban.find((x) => String(x.ban) === ban) || m.ban[m.ban.length - 1];
  const version = m.ban.length > 1 && ban ? ` · bản ${ban}` : "";
  if (m.thu_hoi) return `đã thu hồi${version}`;
  // Per-part permission when the platform records one, else the whole-message flag.
  const readable = (part) => (m.quyen_phan && part && part.ma in m.quyen_phan ? m.quyen_phan[part.ma] !== false : !!m.doc_duoc);
  const parts = (b && b.phan) || [];
  const textPart = parts.find((x) => x.loai === "chu");
  const file = parts.find((x) => x.loai === "tep" && readable(x));
  if (b && b.noi_dung && readable(textPart)) return `“${short(b.noi_dung, 26)}”${version}`;
  if (file) return partName(file) + version;
  return `nhịp ${m.gio_phat}${version}`;
}
function refName(ref) {
  const [tin] = String(ref).split("@");
  const m = data && truthOf(tin);
  if (!m) return "Tin " + tin;
  const hint = refHint(ref);
  return [`Tin của ${who(m.nguoi_gui)}`, hint].filter(Boolean).join(": ");
}

const who = (id) => {
  if (!data || id === null || id === undefined) return id ?? "—";
  const p = data.phien.nguoi.find((x) => x.id === id);
  return p ? p.ten : id;
};
const truthOf = (tin) => data.tin.find((m) => m.tin === tin);
const multi = () => !!data && (data.hoi_thoai || []).length > 1;
// Name the conversation after its members.
const convName = (id) => {
  const c = data && (data.hoi_thoai || []).find((x) => x.hoi_thoai === id);
  return c ? c.thanh_vien.map(who).join(" – ") : id;
};
const convOfRow = (r) => (r.dau_vao ? r.dau_vao.hoi_thoai : ((r.dong.gui || [])[0] || { lenh: {} }).lenh.hoi_thoai) || null;

async function poll() {
  try {
    const next = await api(`${BASE}/trang_thai?tu=${rows.length}`, undefined, { retries: 0 });
    for (const r of next.dong) if (r.i === rows.length) rows.push(r);
    data = next;
  } catch (error) {
    document.getElementById("tick").textContent = "mất kết nối";
    return;
  }
  const follow = document.getElementById("follow").checked;
  // Render only visible turns and clear details on empty filters.
  shown = detailTarget(rows, currentFilter(), selected, follow);
  if (follow) selected = shown.i;
  const signature = JSON.stringify([rows.length, data.lenh, data.tin, data.man_hinh, data.tu_choi.length, data.phat_lai.length,
    data.phien.tam_loi, data.phien.cho_go, selected, shown, messageFilter, document.getElementById("onlyAction").checked,
    data.bon_lop, data.truy_cap.length, data.ban_v1_nhan, data.byte, convFilter, data.man_hinh_hoi_thoai]);
  renderHeader();
  renderConvFilter();
  if (signature !== lastRender) {
    lastRender = signature;
    // Keep keyboard focus on the same control when the trace is refreshed.
    const key = document.activeElement?.dataset.traceFocus;
    renderFlow(); renderTruth(); renderTimeline(); renderDetail();
    if (key) {
      const match = Array.from(document.querySelectorAll("[data-trace-focus]"))
        .find(node => node.dataset.traceFocus === key);
      match?.focus({ preventScroll: true });
    }
  }
}

// Header
function renderHeader() {
  const p = data.phien;
  document.getElementById("title").textContent = p.ten;
  document.getElementById("system").textContent = `Safeguard ${p.he}`;
  document.getElementById("tick").textContent = `nhịp ${p.nhip}`;
  document.getElementById("pace").textContent = `${p.tick_ms} ms/nhịp · trễ hiển thị ${p.tre_hien_thi} nhịp · ${data.dinh_dang}`;
  document.getElementById("export").href = `${BASE}/luong`;
  document.getElementById("exportInputs").href = `${BASE}/dau_vao`;
  const rich = String(data.dinh_dang).startsWith("lab-messaging/");
  document.getElementById("exportPlatform").hidden = !rich;
  document.getElementById("exportPlatform").href = `${BASE}/nen_tang`;
  if (rich) document.getElementById("exportPlatform").title = `Luồng ${data.dinh_dang} kèm byte tệp, phát lại bằng simulator.messaging.replay`;
  document.getElementById("sgview").hidden = !rich;
  document.getElementById("v2-open").hidden = !rich;
  const windows = document.getElementById("windows");
  if (!windows.childElementCount) {
    for (const person of p.nguoi) {
      windows.append(el("button", { class: "small", title: `Mở cửa sổ nhắn tin của ${person.ten}`,
        onclick: () => window.open(p.cua_so[person.id], `chat-${SID}-${person.id}`, "width=520,height=820") },
      icon("chat"), person.ten), " ");
    }
  }
  // Flag the outage without overwriting the link's icon or text.
  const toolsLink = document.querySelector('nav a[href="#settings"]');
  let flag = toolsLink.querySelector(".flag");
  if (p.tam_loi && !flag) toolsLink.append(flag = el("span", { class: "flag", title: "Nền tảng đang giả lập tạm lỗi" }, icon("alert"), el("span", { class: "sr-only" }, " (nền tảng tạm lỗi)")));
  if (!p.tam_loi && flag) flag.remove();
  document.getElementById("outage").classList.toggle("on", p.tam_loi);
  document.getElementById("revocable").classList.toggle("okon", p.cho_go);
  document.getElementById("outage").setAttribute("aria-pressed", String(!!p.tam_loi));
  document.getElementById("revocable").setAttribute("aria-pressed", String(!!p.cho_go));
  const banner = document.getElementById("banner");
  const notes = restoreNotes(p.khoi_phuc, data.byte);
  const text = notes.join(" ");
  if (banner.dataset.text !== text) {
    banner.dataset.text = text;
    banner.replaceChildren(...notes.map((n) => el("div", { class: "banner" }, n)));
  }
  const lat = data.do_tre;
  const latency = document.getElementById("latency");
  latency.replaceChildren(
    el("span", { title: "Từ lúc nhịp đóng (sự kiện được giao) đến lúc thẻ áp lên màn hình phía máy chủ" }, "giao→màn hình ", el("b", {}, lat.giao_den_ap_dung ? fmtMs(lat.giao_den_ap_dung.p50) : "—")),
    el("span", { title: "Từ lúc máy chủ áp thẻ đến lúc trình duyệt người nhận báo đã hiện (không cho biết đã đọc)" }, "màn hình→trình duyệt ", el("b", {}, lat.ap_dung_den_trinh_duyet ? fmtMs(lat.ap_dung_den_trinh_duyet.p50) : "—")),
    el("span", { title: "Từ lúc người dùng bấm gửi tới lúc trình duyệt người nhận báo đã hiện thẻ (trung vị)" }, "bấm→thấy thẻ ", el("b", {}, lat.thao_tac_den_trinh_duyet ? fmtMs(lat.thao_tac_den_trinh_duyet.p50) : "—")));
}

document.getElementById("outage").addEventListener("click", async () => {
  try { await api(`${BASE}/tam_loi`, { ma_yeu_cau: requestId(), bat: !data.phien.tam_loi }); poll(); } catch (e) { toast(e.message); }
});
document.getElementById("revocable").addEventListener("click", async () => {
  try { await api(`${BASE}/cho_go`, { ma_yeu_cau: requestId(), cho_go: !data.phien.cho_go }); poll(); } catch (e) { toast(e.message); }
});
const refilter = () => { saveFilters(); lastRender = ""; poll(); };
document.getElementById("onlyAction").addEventListener("change", refilter);
document.getElementById("follow").addEventListener("change", refilter);
document.getElementById("clearsel").addEventListener("click", () => { messageFilter = null; refilter(); });
document.getElementById("convFilter").addEventListener("change", (e) => { convFilter = e.target.value || null; messageFilter = null; refilter(); });

// Show the conversation filter only for multiple chats.
function renderConvFilter() {
  const select = document.getElementById("convFilter");
  select.hidden = !multi();
  if (!multi() || select.options.length) return;
  select.append(el("option", { value: "" }, "Mọi hội thoại"),
    ...data.hoi_thoai.map((c) => el("option", { value: c.hoi_thoai, title: c.hoi_thoai }, convName(c.hoi_thoai))));
  // Restore a saved filter only when that conversation still exists.
  if (convFilter && !data.hoi_thoai.some((c) => c.hoi_thoai === convFilter)) { convFilter = null; saveFilters(); }
  select.value = convFilter || "";
}

// V2 and V3 share the assessment layout. Keep disclosures open across polling.
function foldEvidence(article, withLinks = false) {
  const grid = article.querySelector(".v2-grid");
  for (const section of Array.from(grid.children).slice(1)) {
    const title = section.firstElementChild;
    const suffix = withLinks && section === grid.lastElementChild ? " và nguồn" : "";
    const fold = el("details", {}, el("summary", {}, title.textContent + suffix));
    title.remove();
    section.replaceWith(fold);
    fold.append(section);
  }
  return article;
}

// Live V2/V3 refresh: keep open folds, the way back from a source and focus (common.js).
function updateAssessment(old, node) {
  const folds = old.querySelectorAll(".v2-grid > details");
  node.querySelectorAll(".v2-grid > details").forEach((fold, j) => {
    fold.open = !!folds[j]?.open;
  });
  replaceKeepingPlace(old, node);
}

// Views share a single trace, filter and selection. An empty hash opens the turn list.
// Wide: list and turn side by side for #turns and #selection, filters and cards stay.
// Narrow: #turns is the list and #selection a separate page for one turn.
function switchView(focus) {
  const hash = location.hash.slice(1);
  const detailPage = hash === "selection";
  const view = detailPage || !hash ? "turns" :
    ["conversation", "turns", "settings", "overview"].includes(hash) ? hash : "turns";
  const single = detailPage && !wide.matches;
  document.querySelectorAll(".insp [data-view]").forEach(node => {
    node.hidden = node.dataset.view !== view;
  });
  document.getElementById("workspace").hidden = !["conversation", "turns"].includes(view);
  const [listCol, detailCol] = document.querySelectorAll(".trace > .col");
  if (listCol && detailCol) { listCol.hidden = single; detailCol.hidden = !wide.matches && !detailPage; }
  document.querySelector(".trace")?.classList.toggle("reading", single);
  // Filters and cards belong to the list and the conversation, not to the narrow single-turn page.
  document.querySelector("#workspace > .filters")?.toggleAttribute("hidden", single);
  if (single) document.getElementById("active-cards").hidden = true;
  for (const link of document.querySelectorAll(".insp nav a")) {
    if (link.hash === "#" + view) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  // A way back only makes sense on the page reached from evidence.
  if (view !== "conversation") ui.set("back", null);
  renderBack();
  const from = view === "turns" && !detailPage ? ui.get("turnFrom", null) : null;
  if (from && focus && !single) {
    ui.set("turnFrom", null);
    requestAnimationFrame(() => {
      const opener = focusTarget(from);
      if (opener) { revealTurn(); opener.scrollIntoView({ block: "center" }); markReturn(opener); }
      else restoreList(true);
    });
  } else if (view === "turns" && !single) {
    restoreList(focus && !detailPage);
    if (focus && detailPage) document.getElementById("selection").focus({ preventScroll: true });
  } else if (focus) {
    // Arriving from evidence: the cited message gets focus, not the section heading,
    // whichever of the hash change and the redraw comes last.
    const cited = view === "conversation" && flashTin && document.querySelector(`.truth-msg[data-tin="${flashTin}"]`);
    if (cited) { cited.scrollIntoView({ block: "center" }); cited.focus({ preventScroll: true }); return; }
    document.getElementById(detailPage ? "selection" : view).focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }
}
wide.addEventListener("change", () => switchView(false));

// "Back" button shown in the conversation after following evidence. It restores the
// hash, filters, selected turn, scroll and the control that was used.
function renderBack() {
  const bar = document.querySelector("#workspace > .filters");
  if (!bar) return;
  const back = ui.get("back", null);
  let button = bar.querySelector(".back-context");
  if (!back || location.hash !== "#conversation") { button?.remove(); return; }
  const label = back.from === "detail" && back.sel !== null ? `Về lượt #${back.sel}`
    : back.from === "card" ? "Về thẻ máy chủ đang giữ" : "Về danh sách lượt";
  if (!button) {
    button = el("button", { type: "button", class: "back-context small", onclick: goBack });
    bar.prepend(button);
  }
  button.replaceChildren(icon("back"), label);
  button.title = "Trở lại đúng chỗ trước khi mở căn cứ (Esc)";
}

const focusTarget = (key) => key && Array.from(document.querySelectorAll("[data-trace-focus]")).find((n) => n.dataset.traceFocus === key && n.getClientRects().length) || null;

// Focus the control a reader returns to and show the focus ring even after a mouse
// click (focusVisible); .returned marks it briefly for the stylesheet.
function markReturn(node) {
  node.focus({ preventScroll: true, focusVisible: true });
  node.classList.add("returned");
  setTimeout(() => node.classList.remove("returned"), 2400);
}

// Bring a focused control fully into view if a restored scroll left it outside.
function showFocused(node) {
  const r = node.getBoundingClientRect();
  if (r.top < 0 || r.bottom > window.innerHeight) node.scrollIntoView({ block: "center" });
  const box = node.closest("#timeline, #active-cards");
  if (box) {
    const b = box.getBoundingClientRect(), n = node.getBoundingClientRect();
    if (n.top < b.top || n.bottom > b.bottom) box.scrollTop += n.top - b.top - (box.clientHeight - n.height) / 2;
  }
}

// The in-page button and Esc change the hash; the browser's Back pops it. Both end in
// restoreBack through hashchange, so filters, turn, scroll and the used control come back.
function goBack() {
  const back = ui.get("back", null);
  if (!back) return;
  if ((location.hash || "#turns") === back.hash) { restoreBack(back); return; }
  location.hash = back.hash || "#turns";
}

async function restoreBack(back) {
  ui.set("back", null);
  messageFilter = back.tin;
  convFilter = back.conv;
  selected = back.sel;
  document.getElementById("convFilter").value = convFilter || "";
  document.getElementById("follow").checked = back.follow;
  saveFilters();
  ui.set("list", back.list);
  lastRender = "";
  switchView(false);
  await poll();
  requestAnimationFrame(() => {
    const scroller = document.getElementById("detail").parentElement;
    if (back.detailTop !== null) scroller.scrollTop = back.detailTop;
    if (back.cardsTop !== null) document.getElementById("active-cards").scrollTop = back.cardsTop;
    window.scrollTo(0, back.y);
    // The control may sit in a fold that a redraw closed: open its folds first.
    const target = focusTarget(back.focus) || Array.from(document.querySelectorAll("[data-trace-focus]")).find((n) => n.dataset.traceFocus === back.focus);
    if (!target) return;
    for (let p = target.parentElement; p; p = p.parentElement) if (p.tagName === "DETAILS") p.open = true;
    markReturn(target);
    showFocused(target);
  });
}

// Remember where the list was before opening a turn, then return to the same place.
function rememberList() {
  const list = document.getElementById("timeline");
  if (!list || document.querySelector(".trace")?.hidden || document.querySelector(".trace > .col")?.hidden) return;
  ui.set("list", { top: list.scrollTop, y: window.scrollY });
}

function restoreList(focus) {
  const list = document.getElementById("timeline");
  const saved = ui.get("list", null);
  requestAnimationFrame(() => {
    if (saved) { list.scrollTop = saved.top; window.scrollTo(0, saved.y); }
    else revealTurn();
    if (!focus) return;
    const row = list.querySelector(".trow.sel");
    (row || document.getElementById("turns")).focus({ preventScroll: true });
    if (row) showFocused(row);
  });
}

// One strand per turn. These are recorded decisions, not delivered alerts.
function renderStream() {
  const stream = document.getElementById("stream");
  const recent = rows.slice(-8);
  if (!recent.length) {
    stream.replaceChildren(el("p", {}, "Chưa có lượt xử lý. Mở Nhắn tin để bắt đầu."));
    return;
  }
  const groups = [
    { label: "Có quyết định cảnh báo", color: "#ad4708", items: [] },
    { label: "Lỗi xử lý", color: "#be1943", items: [] },
    { label: "Các lượt khác", color: "#3159eb", items: [] },
  ];
  recent.forEach(({dong}, i) => {
    const warn = dong.quyet_dinh?.some(d => d.muon === "hien");
    groups[dong.loi ? 1 : warn ? 0 : 2].items.push(i);
  });
  const result = groups.filter(g => g.items.length);
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 380 280");
  svg.setAttribute("preserveAspectRatio", "none");
  svg.setAttribute("aria-hidden", "true");
  const labels = el("div", { class: "outcomes" });
  result.forEach(({items, label, color}, index) => {
    const center = (index + .5) * 280 / result.length;
    labels.append(el("div", { style: "color:" + color }, el("b", {}, items.length), label));
    items.forEach((i, j) => {
      const y = (i + .5) * 280 / recent.length;
      const end = center + (j - (items.length - 1) / 2) * 9;
      const path = document.createElementNS(svg.namespaceURI, "path");
      path.setAttribute("d", `M0 ${y} H28 C175 ${y} 180 ${end} 352 ${end} H380`);
      path.setAttribute("stroke", color);
      path.setAttribute("class", "strand-" + i);
      svg.append(path);
    });
  });
  const picks = recent.map((r, i) => {
    const group = groups.find(g => g.items.includes(i));
    const button = el("button", { type: "button", dataset: { traceFocus: "path:" + r.i },
      style: "color:" + group.color,
      "aria-label": "Xem lượt #" + r.i + " · " + group.label,
      title: "Xem lượt #" + r.i + " · nhịp " + r.dong.gio_giao,
      onclick: () => {
        // The overview covers the whole session, even after filtering the list.
        messageFilter = convFilter = null;
        document.getElementById("convFilter").value = "";
        document.getElementById("onlyAction").checked = false;
        ui.set("list", null);
        selectTurn(r);
      } }, "#" + r.i);
    const path = svg.querySelector(".strand-" + i);
    for (const event of ["mouseenter", "focus", "mouseleave", "blur"]) {
      button.addEventListener(event, () => path.classList.toggle("active", button.matches(":hover,:focus")));
    }
    return button;
  });
  stream.replaceChildren(el("div", { class: "eyebrow" }, rows.length > 8 ? "Chọn lượt · 8 lượt gần nhất" : "Chọn lượt"),
    el("div", { class: "ribbons" }, el("div", { class: "picks" }, picks), svg, labels));
}

function revealTurn() {
  const list = document.getElementById("timeline");
  const row = list.querySelector(".sel");
  if (!row || !list.clientHeight) return;
  const offset = row.getBoundingClientRect().top - list.getBoundingClientRect().top;
  if (offset < 0 || offset + row.offsetHeight > list.clientHeight) {
    list.scrollTop += offset - Math.max(0, (list.clientHeight - row.offsetHeight) / 2);
  }
}

// Wide screens change the detail in place and keep focus and list scroll.
// Narrow screens open the turn page; hashchange focuses its heading.
// from: focus key of the control that opened the turn (e.g. "Xem lượt #1" on a card);
// leaving the narrow turn page returns focus there instead of to a row far down the list.
async function selectTurn(r, from = null) {
  rememberList();
  ui.set("turnFrom", from);
  selected = r.i;
  document.getElementById("follow").checked = false;
  saveFilters();
  lastRender = "";
  if (!wide.matches && location.hash !== "#selection") {
    location.hash = "selection";
    stampEntry({ turnFrom: from, sel: r.i });
  }
  await poll();
}

// Escape returns from a turn to the list on every focus, also after a reload leaves
// focus on the page body. On wide screens it moves focus from the detail to the selected
// row. In the conversation reached from evidence it goes back. Dialogs and other
// handlers that used the key win.
document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape" || event.defaultPrevented || document.querySelector(".modal-bg")) return;
  if (event.target.closest?.(".launchers, input, textarea, select")) return;
  if (location.hash === "#conversation" && ui.get("back", null)) { event.preventDefault(); goBack(); return; }
  if (location.hash === "#selection") { event.preventDefault(); location.hash = "turns"; return; }
  const detailCol = document.getElementById("selection").closest(".col");
  if (wide.matches && detailCol?.contains(document.activeElement)) {
    const row = document.querySelector("#timeline .trow.sel");
    if (row) { event.preventDefault(); row.focus(); }
  }
});

// Arrow keys move between rows like a list; Enter or Space opens the row.
document.getElementById("timeline").addEventListener("keydown", (event) => {
  const row = event.target.closest?.(".trow");
  if (!row || !["ArrowDown", "ArrowUp", "Home", "End"].includes(event.key)) return;
  const all = Array.from(document.querySelectorAll("#timeline .trow"));
  const at = all.indexOf(row);
  const next = { ArrowDown: all[at + 1], ArrowUp: all[at - 1], Home: all[0], End: all[all.length - 1] }[event.key];
  if (!next) return;
  event.preventDefault();
  next.focus();
  next.scrollIntoView({ block: "nearest" });
});

// Flow diagram
function renderFlow() {
  const flow = document.getElementById("flow");
  const ops = data.thao_tac.filter((o) => o.loai !== "mo_phien");
  const inputs = rows.filter((r) => r.dau_vao);
  const hidden = inputs.filter((r) => r.dau_vao.an_noi_dung).length;
  const regrant = inputs.filter((r) => r.dau_vao.cap_lai).length;
  const cands = rows.reduce((n, r) => n + ((r.dong.ung_vien || []).length ? 1 : 0), 0);
  const warns = rows.reduce((n, r) => n + (r.dong.quyet_dinh || []).filter((d) => d.muon === "hien").length, 0);
  const cmds = data.lenh;
  const sel = shown.i === null ? null : rows[shown.i];
  const hot = sel ? stagesOf(sel) : {};
  const node = (key, title, big, sub, extra) => el("div", { class: `node${hot[key] ? " hot" : ""}` }, el("h4", {}, title), el("div", { class: "big" }, big), el("div", { class: "sub" }, sub), extra || null);
  const arrow = () => el("div", { class: "arrow" }, "→");
  const screens = el("div", { class: "screens" });
  for (const person of data.phien.nguoi) {
    if (multi()) {
      // Each phase 3 participant has one card per conversation.
      for (const c of data.hoi_thoai.filter((x) => x.thanh_vien.includes(person.id) && (!convFilter || x.hoi_thoai === convFilter))) {
        const screen = (data.man_hinh_hoi_thoai[person.id] || {})[c.hoi_thoai];
        const card = screen && screen.the;
        screens.append(el("div", { class: `node screen${hot["screen_" + person.id] ? " hot" : ""}` },
          el("h4", {}, `Thẻ cho ${person.ten} · ${convName(c.hoi_thoai)}`, person.bao_ve ? "" : " · không bảo vệ"),
          el("div", { class: `mini${card ? " on" : ""}` }, card ? [icon("alert"), card.noi_dung] : "Không có thẻ")));
      }
      continue;
    }
    const screen = data.man_hinh[person.id];
    const card = screen && screen.the;
    screens.append(el("div", { class: `node screen${hot["screen_" + person.id] ? " hot" : ""}` },
      el("h4", {}, `Thẻ máy chủ giữ cho ${person.ten}`, person.bao_ve ? "" : " · không bảo vệ"),
      el("div", { class: `mini${card ? " on" : ""}` }, card ? [icon("alert"), card.noi_dung] : "Không có thẻ")));
  }
  document.getElementById("total").replaceChildren(el("b", {}, rows.length), " lượt xử lý");
  document.getElementById("volume").textContent =
    data.tin.length + " tin nhắn · " + (data.hoi_thoai?.length || 1) + " hội thoại";
  renderStream();
  renderActiveCards();
  flow.replaceChildren(
    node("user", data.phien.nguoi.length === 3 ? `Ba người dùng · ${data.hoi_thoai.length} hội thoại` : "Hai người dùng",
      `${ops.filter((o) => o.loai === "gui" || o.loai === "chuyen_tiep").length} tin`,
      `${ops.length} thao tác${ops.some((o) => o.loai === "chuyen_tiep") ? ` (${ops.filter((o) => o.loai === "chuyen_tiep").length} chuyển tiếp)` : ""} · ${data.tu_choi.length} bị máy chủ từ chối`
      + (ops.some((o) => o.loai === "bien_nhan") ? ` · ${ops.filter((o) => o.loai === "bien_nhan").length} lượt biên nhận (không tới V1)` : "")),
    arrow(),
    node("gate", "Cổng quyền nền tảng", `${inputs.length} lượt giao`, `${hidden} bản bị che · ${regrant} giao lại khi cấp quyền`),
    arrow(),
    node("system", `Safeguard ${data.phien.he}`, `${rows.length} lượt xử lý`, `${cands} lượt có ứng viên · ${warns} quyết định cảnh báo`),
    arrow(),
    node("cmd", "Lệnh tới nền tảng", `${cmds.filter((c) => c.chap_nhan).length}/${cmds.length} được nhận`,
      `${cmds.filter((c) => !c.chap_nhan).length} bị từ chối · ${cmds.filter((c) => c.trang_thai === "cho_hien").length} chờ hiện`),
    arrow(), screens);
}

// The turn whose platform command created a held card, matched by command number
// (screen.so). Never guessed from order: no match means no jump button.
function cardTurn(screen) {
  if (!screen || screen.so === null || screen.so === undefined) return null;
  return rows.find((r) => (r.dong.gui || []).some((s) => s.so === screen.so)) || null;
}

// Open a turn from a card even when the current message filter would hide it.
function jumpToTurn(r, from = null) {
  if (!visibleRows(rows, currentFilter()).some((x) => x.i === r.i)) {
    messageFilter = null;
    document.getElementById("onlyAction").checked = false;
    if (convFilter && convOfRow(r) !== convFilter) { convFilter = null; document.getElementById("convFilter").value = ""; }
  }
  ui.set("list", null);   // Center the chosen row instead of the old list position.
  selectTurn(r, wide.matches ? null : from).then(() => {
    if (!wide.matches) return;
    revealTurn();
    document.querySelector("#timeline .trow.sel")?.focus({ preventScroll: true });
  });
}

// Cards currently held on each recipient's screen: who, the warning, distinct evidence
// and the turn that created it stay visible; only the checklist folds. Recorded
// proposals live in the turn detail. Beyond two cards the rest fold so the list stays in view.
function renderActiveCards() {
  const box = document.getElementById("active-cards");
  const items = [];
  for (const person of data.phien.nguoi) {
    const convs = multi() ? data.hoi_thoai.filter((c) => c.thanh_vien.includes(person.id) && (!convFilter || c.hoi_thoai === convFilter)) : [null];
    for (const c of convs) {
      const screen = c ? (data.man_hinh_hoi_thoai[person.id] || {})[c.hoi_thoai] : data.man_hinh[person.id];
      const card = screen && screen.the;
      if (!card) continue;
      const key = `card:${person.id}:${c ? c.hoi_thoai : ""}`;
      const origin = cardTurn(screen);
      items.push(el("article", { class: "active-card" },
        el("div", { class: "card-who" }, icon("alert"), el("b", {}, person.ten), c ? el("span", { class: "muted" }, " · " + convName(c.hoi_thoai)) : null),
        el("p", {}, card.noi_dung),
        el("div", { class: "small card-refs" }, (card.can_cu || []).length ? ["Căn cứ: ", card.can_cu.map((ref) => refChip(ref, key))] : el("span", { class: "muted" }, "Thẻ không ghi căn cứ")),
        el("div", { class: "small card-actions" },
          origin ? el("button", { type: "button", class: "jump-turn small", dataset: { traceFocus: "jump:" + key },
            title: `Lượt đã gửi lệnh #${screen.so} tạo thẻ này`, onclick: () => jumpToTurn(origin, "jump:" + key) }, icon("next"), `Xem lượt #${origin.i}`)
            : el("span", { class: "muted" }, "Chưa xác định được lượt tạo thẻ"),
          card.phien_ban ? el("span", { class: "muted" }, ` · thẻ bản ${card.phien_ban}`) : null),
        card.muc_kiem && card.muc_kiem.length ? fold(key, "Cách kiểm tra", el("ul", {}, card.muc_kiem.map((x) => el("li", {}, x)))) : null));
    }
  }
  const head = el("h2", { title: "Trạng thái phía máy chủ theo người nhận, không phải điều người dùng đã thấy" }, "Thẻ máy chủ đang giữ", items.length > 1 ? ` (${items.length})` : "");
  box.replaceChildren(...nodes(head,
    convFilter ? el("p", { class: "small muted" }, "Theo hội thoại " + convName(convFilter)) : null,
    items.length ? items.slice(0, 2) : el("p", { class: "muted" }, "Chưa có thẻ nào đang hiện. Không có thẻ không có nghĩa là an toàn."),
    items.length > 2 ? fold("cards:more", `${items.length - 2} thẻ khác`, items.slice(2)) : null));
}

function stagesOf(r) {
  const out = { gate: !!r.dau_vao, system: true };
  if ((r.dong.ung_vien || []).length) out.system = true;
  for (const s of r.dong.gui || []) {
    out.cmd = true;
    out["screen_" + s.lenh.nguoi_nhan] = s.nen_tang.chap_nhan;
  }
  if (r.dau_vao && ["tin", "sua", "thu_hoi_tin", "quyen"].includes(r.dau_vao.loai)) out.user = true;
  return out;
}

// Conversation and platform truth
function renderTruth() {
  const box = document.getElementById("truth");
  box.replaceChildren();
  document.getElementById("clearsel").hidden = !messageFilter;
  for (const m of data.tin) {
    if (!m.ban.length) continue;
    if (convFilter && m.hoi_thoai !== convFilter) continue;
    const last = m.ban[m.ban.length - 1];
    const files = (last.phan || []).filter((x) => x.loai === "tep");
    const filtered = messageFilter === m.tin;
    const toggleFilter = () => { messageFilter = filtered ? null : m.tin; saveFilters(); lastRender = ""; poll(); };
    // Permission first: allowed to read does not prove Safeguard read it.
    const perm = m.thu_hoi ? null : m.doc_duoc
      ? el("span", { class: "perm ok", title: "Nền tảng cho Safeguard đọc tin này. Được phép đọc chưa chứng minh đã đọc." }, icon("eye"), "Safeguard được đọc")
      : el("span", { class: "perm blocked", title: "Nền tảng hạn chế quyền đọc của Safeguard (không phải mã hóa)." }, icon("lock"), m.quyen_phan ? "Có phần Safeguard không được đọc" : "Safeguard không được đọc");
    const source = m.tra_loi ? truthOf(m.tra_loi.tin) : null;
    const item = el("div", { class: `truth-msg${filtered ? " sel" : ""}${m.thu_hoi ? " withdrawn" : ""}${flashTin === m.tin ? " flash" : ""}`,
      tabindex: "-1", dataset: { tin: m.tin, traceFocus: "msg:" + m.tin },
      onclick: (e) => { if (!e.target.closest("details, button, a")) toggleFilter(); } },
      el("div", { class: "head" }, el("b", {}, who(m.nguoi_gui)),
        multi() && m.hoi_thoai ? el("span", { class: "muted small", title: m.hoi_thoai }, convName(m.hoi_thoai)) : null,
        m.ban.length > 1 ? el("span", { class: "muted small" }, "đã sửa") : null,
        el("span", { class: "spacer" }),
        el("button", { type: "button", class: "icon filter-message", dataset: { traceFocus: "message:" + m.tin },
          title: filtered ? "Bỏ lọc theo tin này" : "Chỉ xem các lượt của tin này", "aria-label": filtered ? "Bỏ lọc theo tin này" : "Lọc lượt theo tin này",
          "aria-pressed": String(filtered), onclick: toggleFilter }, icon("filter"))),
      m.chuyen_tiep ? el("div", { class: "small muted relation" }, icon("forward"), `Chuyển tiếp tin của ${who(m.chuyen_tiep.tac_gia)}`) : null,
      m.tra_loi ? el("div", { class: "small muted relation" }, icon("reply"), source ? `Trả lời tin của ${who(source.nguoi_gui)}` : "Trả lời một tin") : null,
      last.noi_dung ? el("div", { class: `txt${m.thu_hoi ? " gone" : ""}` }, last.noi_dung) : null,
      files.map((f) => el("div", { class: `txt file${m.thu_hoi ? " gone" : ""}` },
        icon(f.nguon === "ghi_am" ? "mic" : f.dang === "anh" ? "image" : "file"), f.nguon === "ghi_am" ? "Tin thoại" : f.ten)),
      m.thu_hoi ? el("div", { class: "small muted" }, "Đã thu hồi") : perm,
      fold("t:" + m.tin, "Nguồn và lịch sử xử lý",
        el("div", { class: "small muted mono" }, `${m.tin}@${last.ban} · gửi ở nhịp ${m.gio_phat}`, m.thu_hoi ? ` · thu hồi ở nhịp ${m.thu_hoi.nhip}` : ""),
        m.chuyen_tiep ? el("div", { class: "small muted" }, `Bản sao của ${m.chuyen_tiep.tin}@${m.chuyen_tiep.ban} (tin của ${who(m.chuyen_tiep.tac_gia)}, ${convName(m.chuyen_tiep.hoi_thoai)})${forwardSourceNote(m.chuyen_tiep)}`) : null,
        m.tra_loi ? el("div", { class: "small muted" }, `Trả lời ${m.tra_loi.tin}@${m.tra_loi.ban}${replySourceNote(m.tra_loi)}`) : null,
        m.ban.slice(0, -1).map((b) => el("div", { class: "old" }, `Bản ${b.ban}: ${b.noi_dung || "(không có chữ)"}`)),
        files.map((f) => el("div", { class: "small muted" }, `${f.ten} · ${f.dang} · ${fmtBytes(f.kich_thuoc)}`)),
        (m.bien_nhan || []).length ? el("div", { class: "small muted" }, "Biên nhận: ", m.bien_nhan.map((r) => `${who(r.nguoi)} ${r.muc === "doc" ? "xem" : "nhận"} bản ${r.ban} ở nhịp ${r.nhip}${r.hien_thi === "hidden" ? " (tab nền)" : ""}`).join(", ")) : null,
        m.quyen.length ? el("div", { class: "small muted" }, "Quyền: ", m.quyen.map((q) => `${q.doc_duoc ? "cấp" : "thu"}${q.phan && m.quyen_phan ? " " + q.phan : ""} ở nhịp ${q.nhip}`).join(", ")) : null,
        layerLines(m.tin)));
    box.append(item);
  }
  if (!data.tin.length) box.append(el("div", { class: "empty", style: "padding:12px" }, "Chưa có tin. Mở một cửa sổ nhắn tin để bắt đầu."));
  const access = accessLines();
  if (access) box.append(access);
  if (data.tu_choi.length) {
    box.append(fold("rejected", `Máy chủ từ chối ${data.tu_choi.length} thao tác`,
      el("div", { class: "small muted" }, "Không thành sự kiện, Safeguard không nhận."),
      data.tu_choi.map((t) => el("div", { class: "small muted" }, `${fmtWall(t.wall)} · ${who(t.nguoi)} · ${nhan(t.loai)}${t.tin ? " " + t.tin : ""}${t.nguoi_bi_hoi ? " của " + who(t.nguoi_bi_hoi) : ""}: ${nhan(t.tu_choi)}`))));
  }
}

// Part existence, permission, receipt and processing
// Use LAYER, layerEvidence, refNote and restoreNotes from inspect-core.js.
const LAYER_TITLE = { ton_tai: "Tồn tại", duoc_phep: "Được phép", thuc_nhan: "Thực nhận", xu_ly: "Thực xử lý" };
const layerBadge = (key, value) => {
  const [label, cls] = LAYER[value.ma] || [value.ma, ""];
  return el("span", { class: `layer ${cls}`, title: `${LAYER_TITLE[key]}: ${label}` }, label);
};
const partName = (x) => (x.loai === "chu" ? "chữ" : x.nguon === "ghi_am" ? "tin thoại"
  : ({ anh: "ảnh", pdf: "PDF", am_thanh: "âm thanh", video: "video" }[x.dang] || "tệp"));
const EXTRA_NAME = { tra_loi: "quan hệ trả lời", bien_nhan: "biên nhận", lien_ket: "liên kết trong chữ",
  chuyen_tiep: "chuyển tiếp (bản sao)", duoc_chuyen_tiep: "được chuyển tiếp" };
const EXTRA_FORMAT = { chuyen_tiep: "lab-messaging/3", duoc_chuyen_tiep: "lab-messaging/3" };

function forwardSourceNote(ref) {
  const source = truthOf(ref.tin);
  if (!source || !source.ban.length) return " · tin nguồn không còn";
  if (source.thu_hoi) return " · tin nguồn đã thu hồi";
  const now = source.ban[source.ban.length - 1].ban;
  return now > ref.ban ? ` · tin nguồn đã sửa (nay bản ${now})` : "";
}

function replySourceNote(reply) {
  const source = truthOf(reply.tin);
  if (!source || !source.ban.length) return " (tin gốc không còn)";
  if (source.thu_hoi) return " (tin gốc đã thu hồi)";
  return source.ban[source.ban.length - 1].ban > reply.ban ? " (tin gốc đã sửa sau đó)" : "";
}

// Render a four-layer cell for a relationship rather than a message part.
function extraEvidence(key, v, x) {
  if (x.loai === "lien_ket") return linkEvidence(key, v);
  if (x.loai === "chuyen_tiep" || x.loai === "duoc_chuyen_tiep") return forwardEvidence(key, v, x, who);
  if (key === "ton_tai") {
    if (x.loai === "tra_loi") return `trả lời ${v.tin}@${v.ban}; tin gốc ${{ con: "còn nguyên bản đó", da_sua: "đã sửa sau đó", thu_hoi: "đã thu hồi", khong_co: "không còn" }[v.nguon] || v.nguon}`;
    if (x.loai === "bien_nhan") return v.muc.map((r) => `${who(r.nguoi)} ${r.muc === "doc" ? "xem" : "nhận"} bản ${r.ban}, nhịp ${r.nhip}, tab ${r.hien_thi === "hidden" ? "nền" : "hiện"} (${r.tab})`).join("; ");
    return v.muc.map((l) => `${l.url} → ${l.mien || "?"}`).join("; ") + ` (bản ${v.ban})`;
  }
  if (v.theo_phan) return `theo phần ${v.theo_phan}${v.ghi_chu ? ": " + v.ghi_chu : ""}${v.kha_nang === "chi_nhu_chu" ? ": hệ chỉ thấy ký tự, không có xử lý riêng cho địa chỉ" : ""}`;
  return v.ghi_chu || (v.ma === "chua_ho_tro" ? "hệ không có đầu vào cho mục này" : "");
}

function fmtBytes(n) {
  if (n === null || n === undefined) return "—";
  return n < 1024 ? `${n} B` : n < 1048576 ? `${(n / 1024).toFixed(1)} KB` : `${(n / 1048576).toFixed(1)} MB`;
}

function layerLines(tin) {
  const info = data.bon_lop && data.bon_lop[tin];
  if (!info) return null;
  return el("div", { class: "parts" },
    info.phan.map((x) => el("div", { class: "part-line" }, el("span", { class: "pname" }, `${x.ma} ${partName(x)}`),
      ["ton_tai", "duoc_phep", "thuc_nhan", "xu_ly"].map((k) => [layerBadge(k, x[k]), k === "xu_ly" ? null : el("span", { class: "sep" }, "›")]))),
    (info.khac || []).map((x) => el("div", { class: "part-line" }, el("span", { class: "pname" }, EXTRA_NAME[x.loai] || x.loai),
      ["ton_tai", "duoc_phep", "thuc_nhan", "xu_ly"].map((k) => [layerBadge(k, x[k]), k === "xu_ly" ? null : el("span", { class: "sep" }, "›")]))),
    el("button", { type: "button", class: "small layers-open", onclick: (e) => { e.stopPropagation(); openLayers(tin); } }, icon("layers"), "Xem bảng bốn lớp"));
}

function openLayers(tin) {
  const info = data.bon_lop[tin];
  const m = truthOf(tin);
  const table = el("table", { class: "layers" }, el("tr", {}, el("th", {}, "Phần"), Object.values(LAYER_TITLE).map((t) => el("th", {}, t))));
  for (const x of info.phan) {
    table.append(el("tr", {}, el("td", {}, el("b", {}, `${x.ma} · ${partName(x)}`), x.ten ? el("span", { class: "small muted" }, `${x.ten} · ${fmtBytes(x.kich_thuoc)}`) : null),
      Object.keys(LAYER_TITLE).map((k) => el("td", {}, layerBadge(k, x[k]), el("span", { class: "small muted" }, layerEvidence(k, x[k], who))))));
  }
  for (const x of info.khac || []) {
    table.append(el("tr", {}, el("td", {}, el("b", {}, EXTRA_NAME[x.loai] || x.loai), el("span", { class: "small muted" }, `ngoài phần, ${EXTRA_FORMAT[x.loai] || "lab-messaging/2"}`)),
      Object.keys(LAYER_TITLE).map((k) => el("td", {}, layerBadge(k, x[k]), el("span", { class: "small muted" }, extraEvidence(k, x[k], x))))));
  }
  const mapping = info.ban_v1 ? Object.entries(info.ban_v1).map(([b, v]) => `bản ${b} → ${v === null ? "không có bản V1 (chữ không đổi hoặc không có chữ)" : "bản V1 " + v}`).join("; ") : null;
  const text = info.phan.find((x) => x.loai === "chu");
  modal(`Nguồn và lịch sử xử lý · tin của ${who(m.nguoi_gui)}${multi() && m.hoi_thoai ? `, ${convName(m.hoi_thoai)}` : ""}`,
    el("div", { class: "small muted mono" }, tin),
    el("div", { class: "small" }, "Mỗi cột lấy từ một nguồn riêng: sự thật nền tảng (mọi phiên bản, byte đã kiểm), lịch sử quyền của phần, sự kiện nội dung bộ máy thực giao cho hệ sau cổng (và nhật ký truy cập vai Safeguard với tệp), vết của đúng lượt giao nội dung đó. Cột sau không suy ra từ cột trước."),
    table, mapping ? el("div", { class: "small muted" }, `Ánh xạ phiên bản nền tảng → V1: ${mapping}`) : null,
    text && text.xu_ly.su_kien_khac && text.xu_ly.su_kien_khac.length ? el("div", { class: "small muted" }, "Thực xử lý của phần chữ chỉ tính lượt giao nội dung chữ. Lượt hệ xử lý sự kiện quyền hoặc thu hồi được ghi riêng, không có nghĩa là hệ đã đọc chữ.") : null);
}

async function openSafeguardView() {
  let view;
  try { view = await api(`${BASE}/safeguard/xem`); } catch (e) { toast(e.message); return; }
  // Render only what the permission gate returned. Never fill gaps from platform truth.
  const items = view.xem.map((m) => {
    if (m.thu_hoi) return el("div", { class: "item" }, el("b", { class: "mono", title: m.tin }, "Tin đã thu hồi"), " ", el("span", { class: "muted small" }, "không còn phần nào"));
    return el("div", { class: "item" }, el("div", {}, m.nguoi_gui ? el("b", {}, who(m.nguoi_gui)) : el("span", { class: "muted" }, "Người gửi bị che"),
      " ", el("span", { class: "muted small mono" }, `${m.tin}@${m.ban}`)),
      m.phan.map((x) => {
        if (x.an) return el("div", { class: "redacted", title: x.ma }, icon("lock"), `${x.loai === "chu" ? "Chữ" : "Tệp"}: không có quyền đọc`);
        if (x.loai === "chu") return el("div", { class: "quote" }, x.noi_dung);
        const holder = el("div", { class: "small", title: `${x.ma} · sha256 ${x.tai_san}` }, icon(x.dang === "anh" ? "image" : "file"), `${x.ten} · ${fmtBytes(x.kich_thuoc)} `);
        holder.append(el("button", { class: "small", onclick: () => readAsSafeguard(m.tin, x, holder) }, "Đọc tệp qua cổng quyền"));
        return holder;
      }));
  });
  modal("Safeguard được đọc gì lúc này?",
    el("div", { class: "small muted" }, "Được phép đọc chưa chứng minh Safeguard đã đọc."),
    fold("sg:note", "Nguồn dữ liệu của bảng này",
      el("div", { class: "small muted" }, view.ghi_chu, " Đọc tệp ở đây được ghi vào nhật ký truy cập với nguồn “inspector”; V1 không đọc tệp.")),
    items.length ? el("div", { class: "sg-view" }, items) : el("div", { class: "empty" }, "Chưa có tin."));
}

async function readAsSafeguard(tin, part, holder) {
  const response = await fetch(`${BASE}/safeguard/tep?tin=${tin}&phan=${part.ma}`);
  if (!response.ok) {
    let code = "loi";
    try { code = (await response.json()).loi; } catch (e) { /* Keep the generic code. */ }
    holder.append(el("div", { class: "redacted" }, `Bị chặn: ${nhan(code)}`));
    poll();
    return;
  }
  const blob = await response.blob();
  if (part.dang === "anh") holder.append(el("img", { src: URL.createObjectURL(blob), alt: part.ten }));
  else holder.append(el("div", { class: "badge green" }, `nhận ${fmtBytes(blob.size)} qua cổng quyền`));
  poll();
}
document.getElementById("sgview").addEventListener("click", openSafeguardView);

function accessLines() {
  const list = (data.truy_cap || []).filter((a) => a.vai === "safeguard").slice(-8).reverse();
  if (!list.length) return null;
  return fold("access", "Lần đọc tệp với vai Safeguard",
    list.map((a) => el("div", { class: "small muted" }, `${fmtWall(a.wall)} · ${a.nguon} · ${a.tin}/${a.phan}: ${a.ket_qua === "cho_phep" ? "được" : nhan(a.ket_qua)}`)));
}

// Processing timeline and turn filters
const currentFilter = () => ({ only: document.getElementById("onlyAction").checked, tin: messageFilter, hoi_thoai: convFilter });

function inputStage(r) {
  const e = r.dau_vao, row = r.dong;
  if (!e) return el("span", { class: "stage in" }, "⏰ Hẹn giờ thử lại");
  const tag = row.trung ? " · trùng" : "";
  if (e.loai === "tin" || e.loai === "sua") {
    if (e.an_noi_dung) return el("span", { class: "stage hidden" }, `🔒 ${e.tin}@${e.ban} bị che · ${nhan(e.an_noi_dung)}${tag}`);
    const text = e.noi_dung.length > 46 ? e.noi_dung.slice(0, 46) + "…" : e.noi_dung;
    return el("span", { class: "stage in", title: e.noi_dung }, `${e.cap_lai ? "↻ " : ""}${e.tin}@${e.ban} ${who(e.nguoi_gui)}: ${text ? `“${text}”` : "V1 không nhận chữ hoặc tệp"}${tag}`);
  }
  if (e.loai === "quyen") return el("span", { class: "stage in" }, `${e.doc_duoc ? "Cấp" : "Thu"} quyền đọc ${e.tin}`);
  if (e.loai === "thu_hoi_tin") return el("span", { class: "stage in" }, `Thu hồi ${e.tin}`);
  if (e.loai === "kha_nang") return el("span", { class: "stage in" }, e.cho_go ? "Nền tảng cho gỡ thẻ" : "Nền tảng không cho gỡ thẻ");
  return el("span", { class: "stage in" }, nhan(e.loai));
}

function rowStages(r) {
  const row = r.dong, parts = [inputStage(r)];
  const sep = () => el("span", { class: "sep" }, "›");
  if (row.loi) { parts.push(sep(), el("span", { class: "stage err" }, "Xử lý lỗi")); return parts; }
  if (row.ung_vien === undefined) parts.push(sep(), el("span", { class: "stage quiet" }, row.trung ? "bỏ qua bản trùng" : "không đánh giá lại"));
  else if (!row.ung_vien.length) parts.push(sep(), el("span", { class: "stage quiet" }, "không có ứng viên"));
  else parts.push(sep(), el("span", { class: "stage att" }, `${row.ung_vien.length} ứng viên: ${[...new Set(row.ung_vien.map((c) => nhan(c.loai)))].join(", ")}`));
  const decisions = row.quyet_dinh || [];
  if (decisions.length) {
    parts.push(sep());
    for (const d of decisions) parts.push(el("span", { class: `stage ${d.muon === "hien" ? "warn" : "quiet"}` }, `${who(d.nguoi_nhan)}: ${d.muon === "hien" ? "cảnh báo" : "im lặng"}`));
  }
  for (const s of row.gui || []) {
    const cmd = data.lenh[s.so];
    let cls = "ok", text;
    if (!s.nen_tang.chap_nhan) {
      cls = "bad";
      text = `${nhan(s.lenh.hanh_dong)} ✗ ${nhan(s.nen_tang.ly_do)}${s.he_ghi.trang_thai === "se_thu_lai" ? " · sẽ thử lại" : s.he_ghi.trang_thai === "bi_tu_choi" ? " · hệ thôi gửi lại" : ""}`;
    } else {
      const verb = s.lenh.hanh_dong === "go" ? "gỡ" : "hiện";
      text = `${nhan(s.lenh.hanh_dong)} ✓ ${cmd && cmd.da_ap_dung ? `${verb} ở nhịp ${s.nen_tang.hien_tu}` : `chờ ${verb} ở nhịp ${s.nen_tang.hien_tu}`}`;
      if (cmd && cmd.moc.trinh_duyet) text += " · trình duyệt báo đã hiện";
    }
    parts.push(sep(), el("span", { class: `stage ${cls}` }, `${who(s.lenh.nguoi_nhan)}: ${text}`));
  }
  return parts;
}

const short = (text, n = 60) => (text.length > n ? text.slice(0, n - 1) + "…" : text);

// The main event of a turn, from what the platform delivered only. Masked
// content stays masked: no sender or text is recovered from platform truth.
function turnEvent(r, full = false) {
  const e = r.dau_vao;
  if (!e) return [icon("clock"), "Thử lại lệnh bị từ chối tạm thời"];
  if (e.loai === "tin" || e.loai === "sua") {
    const what = e.loai === "sua" ? "Bản sửa" : "Tin";
    if (e.an_noi_dung) return [icon("lock"), `${what} bị che`, full ? ` · ${nhan(e.an_noi_dung)}` : null];
    // V1 receives text only: an empty text means V1 got neither text nor any file of that message.
    const body = e.noi_dung ? `“${full ? e.noi_dung : short(e.noi_dung)}”` : el("span", { class: "muted" }, "V1 không nhận chữ hoặc tệp");
    return [e.cap_lai ? icon("unlock") : null, el("b", {}, who(e.nguoi_gui)), e.loai === "sua" ? " sửa: " : ": ", body];
  }
  if (e.loai === "quyen") return [icon(e.doc_duoc ? "unlock" : "lock"), `${e.doc_duoc ? "Cấp" : "Thu"} quyền đọc`];
  if (e.loai === "thu_hoi_tin") return [icon("trash"), "Thu hồi tin"];
  if (e.loai === "kha_nang") return [icon("settings"), e.cho_go ? "Nền tảng cho gỡ thẻ" : "Nền tảng không cho gỡ thẻ"];
  return [nhan(e.loai)];
}

// Short outcome: proposals, platform answer and errors stay distinct.
function turnResult(r) {
  const row = r.dong;
  if (row.loi) return { cls: "bad", nodes: [icon("alert"), "Xử lý lỗi"] };
  const warn = (row.quyet_dinh || []).filter((d) => d.muon === "hien").map((d) => who(d.nguoi_nhan));
  const sends = row.gui || [];
  const rejected = sends.filter((s) => !s.nen_tang.chap_nhan).length;
  const cmd = !sends.length ? null : rejected ? `${rejected}/${sends.length} lệnh bị từ chối` : `${sends.length} lệnh được nhận`;
  if (warn.length) return { cls: rejected ? "bad" : "warn", nodes: [icon("alert"), `Đề xuất cảnh báo: ${warn.join(", ")}`, cmd ? " · " + cmd : null] };
  // Ordinary turns with nothing found stay one line; the full stages remain in the row title.
  const quiet = row.ung_vien === undefined ? (row.trung ? "Bản trùng, bỏ qua" : "Không đánh giá lại")
    : row.ung_vien.length ? `${row.ung_vien.length} ứng viên, không cảnh báo` : null;
  if (!quiet && !cmd) return { cls: "quiet", nodes: [] };
  return { cls: rejected ? "bad" : "quiet", nodes: [quiet, quiet && cmd ? " · " : null, cmd] };
}

function renderTimeline() {
  const box = document.getElementById("timeline");
  let list = visibleRows(rows, currentFilter());
  document.getElementById("rowcount").textContent = `${list.length}/${rows.length} lượt`;
  document.getElementById("filterNote").textContent = [messageFilter ? `chỉ ${refName(messageFilter)}` : "", convFilter ? convName(convFilter) : ""].filter(Boolean).join(" · ");
  list = list.slice(-400).reverse();
  box.replaceChildren(...list.map((r) => {
    const result = turnResult(r);
    const conv = multi() && convOfRow(r);
    const said = result.nodes.some(Boolean);
    // data-result marks rows that need attention (warning or rejected/error), like failed rows in a network log.
    return el("button", { type: "button", "aria-pressed": String(r.i === shown.i), dataset: { traceFocus: "turn:" + r.i, result: said ? result.cls : "none" },
      class: `trow${r.i === shown.i ? " sel" : ""}`,
      title: `nhịp ${r.dong.gio_giao} · ` + rowStages(r).map((n) => plainText(n.textContent)).join(" "), onclick: () => selectTurn(r) },
    // Two cells to match the two-column .trow grid: number, then event and result on separate lines.
    el("span", { class: "tick t-num" }, `#${r.i}`),
    el("span", { class: "t-body" },
      el("span", { class: "t-event" }, turnEvent(r), conv ? el("span", { class: "muted small t-conv" }, " · " + convName(conv)) : null),
      said ? el("br") : null,
      said ? el("span", { class: `t-result ${result.cls}` }, result.nodes) : null));
  }));
  if (!list.length) {
    box.append(el("div", { class: "empty", style: "padding:12px" }, rows.length ? "Không có lượt khớp bộ lọc. " : "Chưa có lượt xử lý.",
      rows.length ? el("button", { type: "button", class: "small", dataset: { traceFocus: "clear-all" }, onclick: () => {
        messageFilter = convFilter = null;
        document.getElementById("convFilter").value = "";
        document.getElementById("onlyAction").checked = false;
        refilter();
      } }, "Bỏ mọi bộ lọc") : null));
  }
}

// Details
const notRecorded = (what) => el("div", { class: "notrec" }, `${what}: phiên bản ${data.phien.he} không ghi trường này`);

// Evidence chips name the message distinctly; the code and V1 note stay in the tooltip.
// Following one opens the conversation centred on that message, marked and focused,
// with a .back-context button (or Esc) returning to the same turn, card, filters and scroll.
let flashTin = null;
let flashTimer = null;
function refChip(ref, scope = "d") {
  if (!ref) return null;
  if (typeof scope !== "string") scope = "d";
  const focusKey = `ref:${scope}:${ref}`;
  return el("button", { type: "button", class: "chip ref", dataset: { traceFocus: focusKey },
    title: `${ref} · ${refNote(ref, data.ban_v1_nhan, who)}`, onclick: async () => {
      const tin = ref.split("@")[0];
      const fromCard = scope.startsWith("card:");
      rememberList();
      ui.set("back", {
        hash: location.hash || "#turns", from: fromCard ? "card" : "detail", sel: selected,
        tin: messageFilter, conv: convFilter, follow: document.getElementById("follow").checked,
        list: ui.get("list", null), focus: focusKey, y: window.scrollY,
        detailTop: document.getElementById("detail").parentElement.scrollTop,
        cardsTop: document.getElementById("active-cards").scrollTop,
      });
      // The cited message must be visible in the conversation, whatever filter was on.
      const m = truthOf(tin);
      if (convFilter && m && m.hoi_thoai !== convFilter) { convFilter = null; document.getElementById("convFilter").value = ""; }
      messageFilter = tin;
      location.hash = "conversation";
      stampEntry({ back: ui.get("back", null), cited: tin, citedConv: convFilter });
      await showCited(tin);
    } }, scope === "plain" ? refLabel(ref) : refName(ref));
}

// Mark and focus the cited message in the conversation, with the way back.
async function showCited(tin) {
  flashTin = tin;
  clearTimeout(flashTimer);
  flashTimer = setTimeout(() => { flashTin = null; document.querySelector(".truth-msg.flash")?.classList.remove("flash"); }, 2400);
  saveFilters();
  lastRender = "";
  await poll();
  requestAnimationFrame(() => {
    const target = document.querySelector(`.truth-msg[data-tin="${tin}"]`);
    target?.scrollIntoView({ block: "center" });
    target?.focus({ preventScroll: true });
    renderBack();
  });
}

// Each history entry keeps its own way back, so Back, Forward, Back again behaves like
// the first visit. Only ids, filters, focus keys and scroll offsets, never message content.
function stampEntry(extra) {
  history.replaceState({ ...(history.state || {}), ...extra }, "");
}

// Forward (or Back after Esc) onto a conversation entry opened from evidence.
async function reopenCited(state) {
  ui.set("back", state.back);
  messageFilter = state.cited;
  convFilter = state.citedConv ?? null;
  document.getElementById("convFilter").value = convFilter || "";
  switchView(false);
  await showCited(state.cited);
}

// Render only r.dau_vao. Never recover masked text from platform truth.
function deliveredBody(r) {
  const e = r.dau_vao;
  if (!e) return [el("div", {}, "Không có sự kiện mới: Safeguard được đánh thức để thử lại lệnh bị từ chối tạm thời.")];
  const view = deliveredView(e, r.dong, who);
  const kv = el("div", { class: "kv" }, view.kv.map(([k, v]) => [el("div", {}, k), el("div", { class: k === "Người gửi" || k === "Nhịp giao" ? "" : "mono" }, v)]));
  const body = [kv];
  if (view.quote) body.push(el("div", { class: "quote" }, view.quote));
  else if (view.quote === "") {
    body.push(el("div", { class: "small muted" }, "V1 không nhận chữ hoặc tệp của tin này: phần chữ giao cho V1 trống, tệp (nếu có) không được giao cho V1."),
      e.tin ? el("div", { class: "small" }, "Xem tin trên nền tảng: ", refChip(e.ban ? `${e.tin}@${e.ban}` : e.tin, "input")) : null);
  }
  for (const note of view.notes) body.push(el(note.cls.startsWith("badge") ? "span" : "div", { class: note.cls || null }, glyphText(note.text)));
  const origin = data.chieu && data.chieu[e.id];
  if (origin) {
    body.push(el("div", { class: "small muted" }, `Chiếu (chieu-v1/1) từ sự kiện nền tảng ${origin.nen_tang} · ${nhan(origin.loai_nen_tang)}`,
      origin.tin ? ` của ${origin.tin}, bản nền tảng ${origin.ban_nen_tang}` : "", ". Tên và byte tệp không vào luồng V1."));
  }
  return body;
}

// Limits sit next to the result so silence is never read as safety.
function limitsBody(r) {
  const row = r.dong, out = [];
  if (row.loi) out.push(el("div", { class: "redacted" }, icon("alert"), `Xử lý lỗi: ${row.loi}`));
  if (!row.tien_to && !row.loi) out.push(el("div", { class: "notrec" }, row.trung ? "Bản trùng không đổi trạng thái: Safeguard không đánh giá lại." : "Không đánh giá lại ở lượt này."));
  if (row.tien_to && row.tien_to.het_ngan_sach) out.push(el("div", { class: "notrec" }, "Hết ngân sách đọc: Safeguard không đọc lại hết các tin được phép."));
  if (r.dau_vao && r.dau_vao.an_noi_dung) out.push(el("div", { class: "redacted" }, icon("lock"), `Bản giao bị che (${nhan(r.dau_vao.an_noi_dung)}): Safeguard chỉ nhận siêu dữ liệu.`));
  return out;
}

function attentionBody(r) {
  const row = r.dong, body = [];
  if (row.tien_to) body.push(el("div", { class: "small" }, `Đọc lại ${row.tien_to.tin} tin hiện được phép đọc (${row.tien_to.ky_tu} ký tự)${row.tien_to.het_ngan_sach ? " · hết ngân sách đọc" : ""}.`));
  if (row.ung_vien === undefined) body.push(notRecorded("Ứng viên"));
  else if (!row.ung_vien.length) body.push(el("div", { class: "empty small" }, "Danh sách rỗng: không có đề nghị hành động nào được nhận ra."));
  for (const c of row.ung_vien || []) {
    body.push(el("div", { class: "cand" },
      el("div", { class: "top" }, el("span", { class: "badge violet" }, nhan(c.loai)), refChip(c.tin), el("span", { class: "small" }, `của ${who(c.nguoi)}`)),
      c.doi_tuong !== undefined ? el("div", { class: "small" }, "Đối tượng: ", c.doi_tuong.length ? c.doi_tuong.map((o) => el("span", { class: "chip object" }, o)) : el("span", { class: "empty" }, "rỗng")) : null,
      c.ly_do !== undefined ? el("div", { class: "small" }, "Lý do: ", c.ly_do.length ? c.ly_do.map((x) => el("span", { class: "chip reason", title: x }, nhan(x))) : el("span", { class: "empty" }, "không có lý do nào")) : null,
      c.phan_chung !== undefined ? el("div", { class: "small" }, "Phản chứng: ", c.phan_chung.length ? c.phan_chung.map((p) => el("span", { class: "chip counter" }, nhan(p.loai), " ", refChip(p.tin))) : el("span", { class: "empty" }, "không có")) : null,
      c.nhom ? el("div", { class: "small" }, "Nhóm từ khóa: ", c.nhom.map((g) => el("span", { class: "chip" }, g))) : null));
  }
  if (row.theo_doi === undefined) body.push(notRecorded("Mục theo dõi"));
  else if (row.theo_doi.length) {
    body.push(el("div", { class: "small" }, el("b", {}, "Theo dõi (không tự cảnh báo): "),
      row.theo_doi.map((w) => el("span", { class: "chip" }, `${nhan(w.loai)} “${w.cum_tu}” `, refChip(w.tin)))));
  }
  return body;
}

// One turn can hold several proposals, including when no card is shown yet.
function decisionsBody(r) {
  const decisions = r.dong.quyet_dinh || [];
  if (!decisions.length) return [el("div", { class: "empty small" }, "Không có đề xuất ở lượt này.")];
  // Server-held card per recipient at the end of this turn's tick, from recorded commands.
  // Stated as server state only: it says nothing about what the person saw or read.
  const conv = multi() ? convOfRow(r) : null;
  const convInfo = conv ? data.hoi_thoai.find((c) => c.hoi_thoai === conv) : null;
  const people = convInfo ? data.phien.nguoi.filter((p) => convInfo.thanh_vien.includes(p.id)) : data.phien.nguoi;
  const atTurn = (convInfo ? screenHistory(r.dong, data.lenh, people, data.phien.nhip, conv) : twoPersonHistory(r.dong))
    .hang.find((h) => h.nhip === r.dong.gio_giao);
  const heldNote = (person) => {
    const cell = atTurn && atTurn.o.find((o) => o.nguoi === person);
    if (!cell) return null;
    return el("div", { class: "small muted held-note" }, cell.the
      ? `Máy chủ vẫn giữ thẻ${cell.the.phien_ban ? ` bản ${cell.the.phien_ban}` : ""} từ lệnh #${cell.so} cho ${who(person)} (cuối nhịp ${r.dong.gio_giao}).`
      : `Máy chủ không giữ thẻ nào cho ${who(person)} (cuối nhịp ${r.dong.gio_giao}).`);
  };
  return decisions.map((d) => {
    const warn = d.muon === "hien";
    const reasons = (d.ly_do || []).map((x) => el("span", { class: warn ? "chip reason" : "chip", title: x }, warn ? nhan(x) : silentReason(x)));
    let action = d.lenh ? `gửi lệnh ${nhan(d.lenh).toLowerCase()}` : "không gửi lệnh mới";
    if (d.thu_lai_tu !== undefined) action = `chờ thử lại ở nhịp ${d.thu_lai_tu}`;
    if (d.giu_do_tu_choi) action = `không gửi lại: nền tảng đã từ chối (${nhan(d.giu_do_tu_choi)})`;
    return el("div", { class: `decision${warn ? " warn" : ""}` },
      el("div", {}, el("b", {}, who(d.nguoi_nhan))),
      el("div", {}, el("span", { class: `badge ${warn ? "amber" : ""}` }, warn ? "đề xuất cảnh báo" : "im lặng"), " ",
        el("span", { class: "small muted" }, action),
        el("div", {}, reasons.length ? reasons : el("span", { class: "small notrec" }, warn ? "không ghi lý do" : "không ghi lý do im lặng")),
        d.lenh ? null : heldNote(d.nguoi_nhan)));
  });
}

// What the platform answered, separate from the proposal and from the screen.
function commandsSummary(r) {
  const sends = r.dong.gui || [];
  if (!sends.length) return [el("div", { class: "empty small" }, "Lượt này không gửi lệnh nào tới nền tảng.")];
  return sends.map((s) => {
    const cmd = data.lenh[s.so];
    const ok = s.nen_tang.chap_nhan;
    // A removal takes the card off the screen; it never "shows" anything.
    const verb = s.lenh.hanh_dong === "go" ? "gỡ" : "hiện";
    const status = !ok ? `nền tảng từ chối: ${nhan(s.nen_tang.ly_do)}${s.he_ghi.trang_thai === "se_thu_lai" ? " · sẽ thử lại" : s.he_ghi.trang_thai === "bi_tu_choi" ? " · hệ thôi gửi lại" : ""}`
      : `nền tảng nhận · ${cmd && cmd.da_ap_dung ? `${verb} từ nhịp ${s.nen_tang.hien_tu}` : `chờ ${verb} ở nhịp ${s.nen_tang.hien_tu}`}${cmd && cmd.moc && cmd.moc.trinh_duyet ? " · trình duyệt báo đã hiện (chưa biết đã đọc)" : ""}`;
    const refs = s.lenh.hanh_dong === "go" ? [] : s.lenh.can_cu || [];
    return el("div", { class: `cmd-line ${ok ? "ok" : "bad"}` }, icon(ok ? "check" : "close"),
      el("b", {}, `${nhan(s.lenh.hanh_dong)} cho ${who(s.lenh.nguoi_nhan)}`), " · ", status,
      refs.length ? el("div", { class: "small" }, "Căn cứ trên thẻ: ", refs.map((ref) => refChip(ref, "cmd:" + s.so))) : null);
  });
}

// scope names where the card is drawn (intent or held card of one command) so each
// evidence button keeps its own focus key, apart from the same message under Nền tảng.
function cardContent(card, scope) {
  return el("div", { class: "card-preview" }, card.noi_dung,
    card.muc_kiem && card.muc_kiem.length ? el("ul", { style: "margin:4px 0 0 16px;padding:0" }, card.muc_kiem.map((x) => el("li", {}, x))) : null,
    el("div", { class: "small" }, card.phien_ban ? `Thẻ bản ${card.phien_ban} · ` : "", "Căn cứ: ", (card.can_cu || []).map((ref) => refChip(ref, scope))));
}

// Intent describes the Safeguard request without implying recipient visibility.
function intentBox(command, so) {
  const name = who(command.nguoi_nhan);
  return el("div", { class: "intent" }, el("div", { class: "small muted" }, "Ý định của lệnh"),
    el("div", {}, commandIntent(command, name)), command.hanh_dong === "go" ? null : cardContent(command, `intent:${so ?? "x"}`));
}

// Show acceptance, rejection and actual application separately.
function outcomeBox(cmd) {
  const name = who(cmd.lenh.nguoi_nhan);
  const out = commandOutcome(cmd, name);
  return el("div", { class: `outcome ${out.cls}` }, el("div", { class: "small muted" }, "Kết quả thực tế"), el("div", {}, out.text),
    out.held ? el("div", { class: "small" }, out.held.label, ":", out.held.card ? cardContent(out.held.card, `held:${cmd.so ?? "x"}`) : el("div", { class: "card-preview none" }, "Không có thẻ")) : null,
    out.ack ? el("div", { class: "small ack" }, "Trình duyệt báo: ", out.ack) : null,
    out.cls === "ok" ? el("div", { class: "small muted" }, `Đây là tín hiệu từ trình duyệt, không cho biết ${name} đã đọc thẻ.`) : null);
}

function stampLine(cmd) {
  const m = cmd.moc || {};
  const points = cmd.chap_nhan
    ? [["thao_tac", "bấm gửi"], ["giao", "nhịp đóng, giao cho Safeguard"], ["nhan", "nền tảng nhận lệnh"], ["ap_dung", "máy chủ áp thẻ"], ["trinh_duyet", "trình duyệt báo đã hiện"]]
    : [["thao_tac", "bấm gửi"], ["giao", "nhịp đóng, giao cho Safeguard"], ["nhan", "nền tảng từ chối"]];
  const first = points.map(([k]) => m[k]).find(Boolean);
  const line = el("div", { class: "stamps" });
  points.forEach(([key, label], index) => {
    if (index) line.append(el("span", { class: "sep" }, "→"));
    const note = key === "trinh_duyet" && m.tab === "hidden" ? " (tab đang ẩn)" : "";
    // A missing delivery timestamp denotes unavailable original timing.
    const unknown = !m[key] && key === "giao";
    line.append(el("span", { class: `stamp${m[key] ? "" : " miss"}`, title: m[key] ? fmtWall(m[key]) : unknown ? "không biết: mốc giao gốc không còn trong dữ liệu đã lưu" : "chưa có hoặc không ghi" },
      label + note, el("b", {}, m[key] ? (m[key] === first ? "0" : "+" + fmtMs((m[key] - first) / 1e6)) : unknown ? "không biết" : "—")));
  });
  return line;
}

function recipientBody(r) {
  const row = r.dong, body = [];
  const sends = row.gui || [];
  if (!sends.length) body.push(el("div", { class: "empty small" }, "Lượt này không gửi lệnh nào tới nền tảng."));
  for (const s of sends) {
    const cmd = data.lenh[s.so];
    const outcome = cmd ? outcomeBox(cmd)
      : el("div", { class: "outcome bad" }, el("div", { class: "small muted" }, "Kết quả thực tế"), `Lệnh không tới nền tảng (${nhan(s.nen_tang.ly_do)}). Thẻ máy chủ giữ không đổi.`);
    body.push(el("div", { class: "cmd" },
      el("div", {}, el("b", {}, `Lệnh #${s.so ?? "—"}: ${nhan(s.lenh.hanh_dong)} cho ${who(s.lenh.nguoi_nhan)}`), " ",
        el("span", { class: "small muted" }, `từ sự kiện ${s.goc.su_kien || "hẹn giờ"} (nhịp ${s.goc.gio_giao}), lần gửi ${s.goc.lan_gui}`)),
      el("div", { class: "intent-outcome" }, intentBox(s.lenh, s.so), outcome),
      el("div", {}, el("span", { class: "badge" }, nhan(s.he_ghi.trang_thai)), s.he_ghi.lan ? ` lần ${s.he_ghi.lan}` : ""),
      cmd ? stampLine(cmd) : null));
  }
  // Limit phase 3 history to members and commands of this conversation.
  const conv = multi() ? convOfRow(r) : null;
  const convInfo = conv ? data.hoi_thoai.find((c) => c.hoi_thoai === conv) : null;
  const people = convInfo ? data.phien.nguoi.filter((p) => convInfo.thanh_vien.includes(p.id)) : data.phien.nguoi;
  const history = convInfo ? screenHistory(row, data.lenh, people, data.phien.nhip, conv) : twoPersonHistory(row);
  body.push(el("b", { class: "small" }, convInfo ? `Thẻ máy chủ giữ cho từng người trong hội thoại ${convName(conv)} theo thời điểm` : "Thẻ máy chủ giữ cho từng người theo thời điểm"),
    el("div", { class: "small muted" }, "Chỉ các nhịp máy chủ đã xử lý. Trạng thái phía máy chủ, không phải điều người dùng đã thấy. “Trình duyệt báo đã hiện” là tín hiệu tab gửi về cho đúng lệnh đã tạo ra trạng thái đó, không cho biết người dùng đã đọc."));
  const grid = el("table", { class: "side" }, el("tr", {}, el("th", {}, ""), people.map((p) => el("th", {}, p.ten + (p.bao_ve ? "" : " (không bảo vệ)")))));
  for (const line of history.hang) {
    grid.append(el("tr", {}, el("td", { class: "muted" }, line.nhan), line.o.map((o) => {
      const ack = o.so === null ? null : o.trinh_duyet
        ? `lệnh #${o.so} · trình duyệt báo đã hiện lúc ${fmtWall(o.trinh_duyet)}` : `lệnh #${o.so} · trình duyệt chưa báo đã hiện`;
      return el("td", {}, o.the ? el("div", { class: "card-preview" }, o.the.noi_dung) : el("div", { class: "card-preview none" }, "Không có thẻ"),
        ack ? el("div", { class: "small muted" }, ack) : null);
    })));
  }
  body.push(grid);
  for (const c of history.cho) {
    body.push(el("div", { class: "small muted" }, `Lịch dự kiến: lệnh #${c.so} hẹn hiện cho ${who(c.nguoi)} ở nhịp ${c.nhip}. Máy chủ chưa xử lý nhịp này nên bảng chưa có hàng cho nó.`));
  }
  return body;
}

// For phases 1 and 2 all commands share one conversation.
function twoPersonHistory(row) {
  const history = screenHistory(row, data.lenh, data.phien.nguoi, data.phien.nhip);
  return history;
}

const EMPTY_DETAIL = {
  rong: "Không có lượt khớp bộ lọc: không có chi tiết để trình bày.",
  ngoai_bo_loc: "Lượt đã chọn nằm ngoài bộ lọc hiện tại. Bỏ lọc để xem lại, hoặc chọn một lượt trong danh sách.",
  chua_chon: "Chọn một lượt trong danh sách để xem.",
};

// Reset scroll when the displayed turn changes. Containers around the detail never keep a
// sideways offset: only the JSON block scrolls sideways, so a wide JSON on one turn cannot
// leave the next turn scrolled off screen.
let detailTurn = null;
function resetDetailScroll(r) {
  const box = document.getElementById("detail");
  const changed = (r ? r.i : null) !== detailTurn;
  detailTurn = r ? r.i : null;
  for (let node = box; node && node !== document.body; node = node.parentElement) {
    node.scrollLeft = 0;
    if (changed && node === box.parentElement) node.scrollTop = 0;
  }
  if (changed && !wide.matches && location.hash === "#selection") window.scrollTo(0, 0);
  else window.scrollTo(0, window.scrollY);
}

function renderDetail() {
  const box = document.getElementById("detail");
  const r = shown.i === null ? null : rows[shown.i];
  if (!r) {
    box.replaceChildren(el("div", { class: "empty" }, EMPTY_DETAIL[shown.ly_do] || EMPTY_DETAIL.chua_chon));
    resetDetailScroll(null);
    return;
  }
  const related = (r.dong.gui || []).map((s) => data.lenh[s.so]).filter(Boolean);
  const conv = multi() ? convOfRow(r) : null;
  // Three questions in order: what Safeguard received, what it proposed, what the platform did.
  box.replaceChildren(...nodes(
    el("div", { class: "detail-head" }, el("h2", {}, `Lượt #${r.i}`),
      el("span", { class: "muted small" }, [conv ? convName(conv) : null, `nhịp ${r.dong.gio_giao}`, `Safeguard ${r.dong.he || data.phien.he}`].filter(Boolean).join(" · "))),
    el("section", { class: "turn-main" }, el("h3", {}, icon("chat"), "Safeguard nhận"),
      el("p", { class: "turn-input" }, turnEvent(r, true)), limitsBody(r)),
    el("section", { class: "turn-main" }, el("h3", {}, icon("activity"), "Đề xuất"), decisionsBody(r)),
    el("section", { class: "turn-main" }, el("h3", {}, icon("layers"), "Nền tảng"), commandsSummary(r)),
    fold("d:in", "Nền tảng đã giao cho Safeguard", deliveredBody(r)),
    r.dong.tien_to || r.dong.ung_vien !== undefined ? fold("d:attn", "Điều Safeguard chú ý", attentionBody(r)) : null,
    fold("d:cmd", "Ý định, kết quả và thẻ máy chủ giữ", recipientBody(r)),
    r.dong.do ? fold("d:time", "Thời gian xử lý", el("div", { class: "small muted" }, `Quyết định trong ${fmtMs(r.dong.do.quyet_dinh_ms)}, chờ nhịp ${fmtMs(r.dong.do.cho_ms)}`)) : null,
    fold("d:raw", "Dữ liệu gốc của lượt (JSON)",
      el("pre", { tabindex: "0", "aria-label": `Dữ liệu gốc lượt #${r.i}, cuộn ngang trong khung` },
        JSON.stringify({ dau_vao: r.dau_vao, vet: r.dong, lenh_lien_quan: related }, null, 2)))));
  resetDetailScroll(r);
}

// Replay and equivalence checks
function modal(title, ...body) {
  const bg = el("div", { class: "modal-bg", role: "dialog", "aria-modal": "true", "aria-label": title,
    // Esc closes only the dialog; focusOverlay returns focus to the control that opened it.
    onkeydown: event => { if (event.key === "Escape") { event.preventDefault(); bg.remove(); } }, onclick: (e) => { if (e.target === bg) bg.remove(); } },
    el("div", { class: "modal" }, el("header", {}, el("h2", {}, title), el("button", { onclick: () => bg.remove() }, "Đóng")),
      el("div", { class: "body" }, body)));
  document.body.append(bg);
  focusOverlay(bg, bg.querySelector("header button"));
  return bg;
}

const tick = (ok) => el("span", { class: ok ? "ok" : "no", title: ok ? "khớp" : "khác" }, icon(ok ? "check" : "close") || (ok ? "✓" : "✗"));
const PARTS = {
  dau_vao_sau_cong_quyen: "Đầu vào sau cổng quyền", vet_va_quyet_dinh: "Vết và quyết định (kể cả im lặng)", lenh_gui: "Lệnh gửi nền tảng",
  ket_qua_nen_tang: "Kết quả nhận/từ chối của nền tảng", trang_thai_hien_thi: "Trạng thái hiển thị từng lệnh", lich_su_man_hinh: "Lịch sử thẻ trên màn hình",
  quan_he_tra_loi: "Quan hệ trả lời theo bản", bien_nhan: "Biên nhận theo người, tin, bản",
  luong_hop_le: "Luồng nền tảng hợp lệ", chieu_v1: "Phép chiếu ra đúng luồng V1 (trước cổng)", su_that_nen_tang: "Tin, phiên bản, quyền, thu hồi", byte_tep: "Byte tệp (sha256)",
};

function openReplayList() {
  const select = el("select", {}, ["v1", "im_lang", "tu_khoa"].map((s) => el("option", { value: s, selected: s === data.phien.he }, s === data.phien.he ? `${s} (cùng hệ: kiểm tương đương)` : `${s} (so sánh hệ)`)));
  const list = el("div", {});
  const fill = () => {
    list.replaceChildren(...(data.phat_lai.length ? data.phat_lai.slice().reverse().map((p) => el("div", { class: "check" },
      p.tuong_duong ? tick(p.tuong_duong.khop) : el("span", { class: "badge violet" }, "so sánh hệ"),
      el("a", { href: "#", onclick: (e) => { e.preventDefault(); dialog.remove(); openReplay(p.id); } }, `${p.id}`),
      el("span", { class: "muted" }, `hệ ${p.he} · tới nhịp ${p.ket_thuc} · ${new Date(p.tao_luc / 1e6).toLocaleTimeString("vi-VN")}`)))
      : [el("div", { class: "empty" }, "Chưa có lượt phát lại.")]));
  };
  fill();
  const dialog = modal("Phát lại phiên qua Simulator",
    el("div", {}, "Phát lại lấy luồng chuẩn của các nhịp đã xử lý, chạy qua Simulator (", el("code", {}, "experiments.integrated.run.execute"),
      ") thành một lượt riêng. Phiên gốc không đổi."),
    el("div", { class: "check" }, "Hệ: ", select, el("button", { class: "primary", onclick: async () => {
      try {
        const result = await api(`${BASE}/phat_lai`, { he: select.value }, { retries: 0 });
        await poll();
        dialog.remove();
        openReplay(result.id);
      } catch (e) { toast(e.message); }
    } }, "Phát lại ngay")),
    el("b", {}, "Các lượt đã phát lại"), list);
}
document.getElementById("replay").addEventListener("click", openReplayList);

// Sort JSON keys before comparing persisted SQLite and in-memory traces.
function canonical(value) {
  if (Array.isArray(value)) return value.map(canonical);
  if (value && typeof value === "object") return Object.fromEntries(Object.keys(value).sort().map((k) => [k, canonical(value[k])]));
  return value;
}

function rowKey(row) {
  return JSON.stringify(canonical([row.su_kien, row.loai, row.gio_giao, row.ung_vien, row.quyet_dinh, (row.gui || []).map((s) => [s.lenh, s.nen_tang, s.he_ghi, s.goc])]));
}

function decisionText(row) {
  if (!row) return "—";
  const d = (row.quyet_dinh || []).map((x) => `${who(x.nguoi_nhan)}: ${x.muon === "hien" ? "cảnh báo" : "im lặng"}${x.lenh ? " → " + nhan(x.lenh) : ""}`);
  const g = (row.gui || []).map((s) => `${s.nen_tang.chap_nhan ? "✓" : "✗ " + nhan(s.nen_tang.ly_do)}`);
  return [d.join("; ") || "không quyết định", g.length ? `lệnh ${g.join(", ")}` : ""].filter(Boolean).join(" · ");
}

async function openReplay(id) {
  let detail;
  try { detail = await api(`${BASE}/phat_lai/${id}`); } catch (e) { toast(e.message); return; }
  const report = detail.tuong_duong;
  const env = detail.rieng_moi_truong;
  const body = [];
  if (report) {
    body.push(el("div", {}, el("span", { class: `badge ${report.khop ? "green" : "red"}` }, report.khop ? "Tương đương với Simulator" : "Có khác biệt"),
      ` Phiên gốc và Simulator cùng hệ ${detail.he}, tới nhịp ${detail.ket_thuc}. Đồng hồ thực không thuộc phép so.`));
    const group = (title, part, note) => el("div", { class: "box" }, el("h4", {}, title), el("div", { class: "body" },
      el("div", { class: "small muted" }, note),
      Object.entries(part).map(([k, v]) => el("div", { class: "check" }, tick(v.khop), PARTS[k] || k,
        v.so_phien !== undefined ? el("span", { class: "muted small" }, `(${v.so_phien} / ${v.so_simulator})`) : null)),
      Object.values(part).filter((v) => !v.khop && v.lech_dau_tien).map((v) => el("details", { class: "raw", open: true }, el("summary", {}, `Lệch đầu tiên ở vị trí ${v.lech_dau_tien.vi_tri}`), el("pre", {}, JSON.stringify(v.lech_dau_tien, null, 2))))));
    body.push(el("div", { class: "groups" },
      group("A. Ngữ nghĩa xử lý", report.ngu_nghia_xu_ly, "Phải khớp tuyệt đối: điều Safeguard được thấy, điều nó quyết định và lệnh nó gửi."),
      group("B. Vòng đời cảnh báo", report.vong_doi_canh_bao, "Phải khớp tuyệt đối: nền tảng nhận/từ chối, nhịp hiển thị, thẻ trên màn hình."),
      report.nen_tang ? group(`D. Nền tảng (${data.dinh_dang})`, Object.fromEntries(Object.entries(report.nen_tang).filter(([, v]) => v && typeof v === "object" && "khop" in v)),
        `Phát lại độc lập từ luồng nền tảng xuất kèm byte (${report.nen_tang.su_kien_nen_tang} sự kiện): luồng hợp lệ, chiếu ra đúng luồng V1 của phiên, dựng lại đúng tin/phiên bản/quyền/thu hồi, băm tệp khớp.`) : null,
      el("div", { class: "box" }, el("h4", {}, "C. Riêng môi trường trình duyệt"), el("div", { class: "body" },
        el("div", { class: "small muted" }, "Được ghi để xem, không so với Simulator."),
        el("div", { class: "check" }, `${env.trinh_duyet_xac_nhan}/${env.lenh_da_ap_dung} lệnh đã áp dụng có trình duyệt báo đã hiện`),
        el("div", { class: "check" }, `${env.thao_tac_may_chu_tu_choi} thao tác bị máy chủ từ chối (không vào luồng)`),
        env.ghi_chu.map((n) => el("div", { class: "small" }, "• " + n))))));
  } else {
    const c = detail.so_sanh_he;
    body.push(el("div", {}, el("span", { class: "badge violet" }, "So sánh hệ"),
      ` Cùng đầu vào (${c.dau_vao_giong_nhau ? "đã kiểm giống hệt" : "KHÁC"}), hệ ${data.phien.he} trong phiên so với ${detail.he} khi phát lại.`));
    body.push(el("table", { class: "side" }, el("tr", {}, el("th", {}, ""), el("th", {}, `Phiên (${data.phien.he})`), el("th", {}, `Phát lại (${detail.he})`)),
      ["luot", "lenh", "lenh_duoc_nhan", "tao"].map((k) => el("tr", {}, el("td", {}, { luot: "Lượt xử lý", lenh: "Lệnh gửi", lenh_duoc_nhan: "Lệnh được nhận", tao: "Lần tạo thẻ" }[k]),
        el("td", {}, c.phien[k]), el("td", {}, c.phat_lai[k])))));
  }
  const live = rows.filter((r) => r.dong.gio_giao < detail.ket_thuc);
  const table = el("table", { class: "side" }, el("tr", {}, el("th", {}, "#"), el("th", {}, "Nhịp"), el("th", {}, "Sự kiện"), el("th", {}, "Phiên gốc"), el("th", {}, `Phát lại (${detail.he})`), el("th", {}, "")));
  const n = Math.max(live.length, detail.vet.length);
  for (let i = 0; i < n; i++) {
    const a = live[i] && live[i].dong, b = detail.vet[i];
    const same = a && b && rowKey(a) === rowKey(b);
    table.append(el("tr", { class: same ? "" : "diff" }, el("td", {}, i), el("td", {}, (a || b).gio_giao),
      el("td", { class: "mono" }, (a || b).su_kien || "hẹn giờ"), el("td", {}, decisionText(a)), el("td", {}, decisionText(b)), el("td", {}, tick(same))));
  }
  body.push(el("b", {}, "Đặt cạnh nhau từng lượt"), table);
  modal(`Lượt phát lại ${id}`, body);
}

const observeV3 = new URLSearchParams(location.search).get("v3") === "1";
const observeV2 = !observeV3 && new URLSearchParams(location.search).get("v2") === "1";
if (!observeV2 && !observeV3) {
  const launchers = document.querySelector(".launchers");
  document.addEventListener("click", e => {
    if (!launchers.contains(e.target)) launchers.open = false;
  });
  launchers.addEventListener("keydown", e => {
    if (e.key === "Escape") {
      launchers.open = false;
      launchers.querySelector("summary").focus();
    }
  });
  switchView(false);
  window.addEventListener("hashchange", () => {
    const back = ui.get("back", null);
    const entry = history.state || {};
    if (back && location.hash !== "#conversation" && (location.hash || "#turns") === (back.hash || "#turns")) { restoreBack(back); return; }
    if (!back && location.hash === "#conversation" && entry.back && entry.cited) { reopenCited(entry); return; }
    // Forward onto the narrow turn page opened from a card: leaving it again returns there.
    if (location.hash === "#selection" && "turnFrom" in entry && entry.sel === selected) ui.set("turnFrom", entry.turnFrom);
    switchView(true);
  });
  poll();
  setInterval(poll, 600);
}

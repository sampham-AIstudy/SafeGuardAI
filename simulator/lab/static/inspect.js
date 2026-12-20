"use strict";

const SID = location.pathname.split("/").filter(Boolean)[1];
const BASE = `/api/inspect/${SID}`;
const rows = [];          // Loaded immutable trace rows.
let data = null;          // Latest messages, commands and display state.
let selected = null;      // Manual or most recent automatic selection.
let shown = { i: null, ly_do: "chua_chon" }; // Turn displayed in detailTarget.
let messageFilter = null; // Message filter.
let convFilter = null;    // Conversation filter for lab-messaging/3.
let lastRender = "";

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
      windows.append(el("button", { class: "small", onclick: () => window.open(p.cua_so[person.id], `chat-${SID}-${person.id}`, "width=520,height=820") },
        `Mở cửa sổ ${person.ten}`), " ");
    }
  }
  document.querySelector('nav a[href="#settings"]').textContent = p.tam_loi ? "Công cụ (!)" : "Công cụ";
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
    el("span", { title: "Từ lúc máy chủ áp thẻ đến lúc cửa sổ người nhận báo đã vẽ" }, "màn hình→trình duyệt ", el("b", {}, lat.ap_dung_den_trinh_duyet ? fmtMs(lat.ap_dung_den_trinh_duyet.p50) : "—")),
    el("span", { title: "Từ lúc người dùng bấm gửi tới lúc cửa sổ người nhận vẽ thẻ (trung vị)" }, "bấm→thấy thẻ ", el("b", {}, lat.thao_tac_den_trinh_duyet ? fmtMs(lat.thao_tac_den_trinh_duyet.p50) : "—")));
}

document.getElementById("outage").addEventListener("click", async () => {
  try { await api(`${BASE}/tam_loi`, { ma_yeu_cau: requestId(), bat: !data.phien.tam_loi }); poll(); } catch (e) { toast(e.message); }
});
document.getElementById("revocable").addEventListener("click", async () => {
  try { await api(`${BASE}/cho_go`, { ma_yeu_cau: requestId(), cho_go: !data.phien.cho_go }); poll(); } catch (e) { toast(e.message); }
});
document.getElementById("onlyAction").addEventListener("change", () => { lastRender = ""; poll(); });
document.getElementById("follow").addEventListener("change", () => { lastRender = ""; poll(); });
document.getElementById("clearsel").addEventListener("click", () => { messageFilter = null; lastRender = ""; poll(); });
document.getElementById("convFilter").addEventListener("change", (e) => { convFilter = e.target.value || null; messageFilter = null; lastRender = ""; poll(); });

// Show the conversation filter only for multiple chats.
function renderConvFilter() {
  const select = document.getElementById("convFilter");
  select.hidden = !multi();
  if (!multi() || select.options.length) return;
  select.append(el("option", { value: "" }, "Mọi hội thoại"),
    ...data.hoi_thoai.map((c) => el("option", { value: c.hoi_thoai }, `${c.hoi_thoai}: ${convName(c.hoi_thoai)}`)));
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

function updateAssessment(old, node) {
  const folds = old.querySelectorAll(".v2-grid > details");
  node.querySelectorAll(".v2-grid > details").forEach((fold, j) => {
    fold.open = !!folds[j]?.open;
  });
  if (!old.isEqualNode(node)) old.replaceWith(node);
}

// Views share a single trace, filter and selection.
function switchView(focus) {
  const hash = location.hash.slice(1);
  const view = hash === "selection" ? "turns" :
    ["conversation", "turns", "settings"].includes(hash) ? hash : "overview";
  document.querySelectorAll(".insp [data-view]").forEach(node => {
    node.hidden = node.dataset.view !== view;
  });
  document.getElementById("workspace").hidden = !["conversation", "turns"].includes(view);
  for (const link of document.querySelectorAll(".insp nav a")) {
    if (link.hash === "#" + view) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  if (view === "turns") revealTurn();
  if (focus) {
    document.getElementById(hash === "selection" ? hash : view).focus({ preventScroll: true });
    if (hash === "selection") document.getElementById("selection").scrollIntoView({ block: "start" });
    else window.scrollTo(0, 0);
  }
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
        location.hash = matchMedia("(max-width: 900px)").matches ? "selection" : "turns";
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

async function selectTurn(r) {
  selected = r.i;
  document.getElementById("follow").checked = false;
  lastRender = "";
  await poll();
  if (selected !== r.i || document.querySelector(".trace").hidden) return;
  revealTurn();
  const heading = document.getElementById("selection");
  document.getElementById("detail").parentElement.scrollTop = 0;
  if (matchMedia("(max-width: 900px)").matches) {
    heading.focus();
    heading.scrollIntoView({ block: "start" });
  }
}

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
          el("div", { class: `mini${card ? " on" : ""}` }, card ? `⚠ ${card.noi_dung}` : "Không có thẻ")));
      }
      continue;
    }
    const screen = data.man_hinh[person.id];
    const card = screen && screen.the;
    screens.append(el("div", { class: `node screen${hot["screen_" + person.id] ? " hot" : ""}` },
      el("h4", {}, `Thẻ máy chủ giữ cho ${person.ten}`, person.bao_ve ? "" : " · không bảo vệ"),
      el("div", { class: `mini${card ? " on" : ""}` }, card ? `⚠ ${card.noi_dung}` : "Không có thẻ")));
  }
  document.getElementById("total").replaceChildren(el("b", {}, rows.length), " lượt xử lý");
  document.getElementById("volume").textContent =
    data.tin.length + " tin nhắn · " + (data.hoi_thoai?.length || 1) + " hội thoại";
  renderStream();
  const cards = document.getElementById("active-cards");
  cards.replaceChildren(...Array.from(screens.querySelectorAll(".mini.on"), card =>
    el("div", {}, el("b", {}, card.previousElementSibling.textContent), el("p", {}, card.textContent))));
  if (convFilter) cards.prepend(el("p", {}, "Đang lọc thẻ theo hội thoại " + convName(convFilter),
    " · ", el("a", { href: "#conversation" }, "Đổi bộ lọc")));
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
    const item = el("div", { class: `truth-msg${messageFilter === m.tin ? " sel" : ""}`, onclick: () => { messageFilter = messageFilter === m.tin ? null : m.tin; lastRender = ""; poll(); } },
      el("div", { class: "head" }, el("b", {}, who(m.nguoi_gui)), el("button", {
        type: "button", class: "mono filter-message", dataset: { traceFocus: "message:" + m.tin },
        title: "Lọc theo tin này", "aria-pressed": String(messageFilter === m.tin),
      }, `${m.tin}@${last.ban}`), `nhịp ${m.gio_phat}`,
        m.doc_duoc ? el("span", { class: "badge green" }, "👁 được đọc") : el("span", { class: "badge red" }, m.quyen_phan ? "🔒 có phần bị chặn" : "🔒 bị che"),
        m.thu_hoi ? el("span", { class: "badge" }, `thu hồi ở nhịp ${m.thu_hoi.nhip}`) : null,
        multi() && m.hoi_thoai ? el("span", { class: "badge violet", title: m.hoi_thoai }, convName(m.hoi_thoai)) : null),
      m.chuyen_tiep ? el("div", { class: "small muted" }, `↪ bản sao của ${m.chuyen_tiep.tin}@${m.chuyen_tiep.ban} (tin của ${who(m.chuyen_tiep.tac_gia)}, ${convName(m.chuyen_tiep.hoi_thoai)})${forwardSourceNote(m.chuyen_tiep)}`) : null,
      m.ban.slice(0, -1).map((b) => el("div", { class: "old" }, `bản ${b.ban}: ${b.noi_dung || "(không có chữ)"}`)),
      last.noi_dung ? el("div", { class: `txt${m.thu_hoi ? " gone" : ""}` }, last.noi_dung) : null,
      files.map((f) => el("div", { class: `txt${m.thu_hoi ? " gone" : ""}` }, `${f.nguon === "ghi_am" ? "🎤 tin thoại" : "📎"} ${f.ten} · ${f.dang} · ${fmtBytes(f.kich_thuoc)}`)),
      m.tra_loi ? el("div", { class: "small muted" }, `↩ trả lời ${m.tra_loi.tin}@${m.tra_loi.ban}${replySourceNote(m.tra_loi)}`) : null,
      (m.bien_nhan || []).length ? el("div", { class: "small muted" }, "Biên nhận: ", m.bien_nhan.map((r) => `${who(r.nguoi)} ${r.muc === "doc" ? "xem" : "nhận"} bản ${r.ban} ở nhịp ${r.nhip}${r.hien_thi === "hidden" ? " (tab nền)" : ""}`).join(", ")) : null,
      layerLines(m.tin),
      m.quyen.length ? el("div", { class: "small muted" }, "Quyền: ", m.quyen.map((q) => `${q.doc_duoc ? "cấp" : "thu"}${q.phan && m.quyen_phan ? " " + q.phan : ""} ở nhịp ${q.nhip}`).join(", ")) : null);
    box.append(item);
  }
  if (!data.tin.length) box.append(el("div", { class: "empty", style: "padding:12px" }, "Chưa có tin. Mở một cửa sổ nhắn tin để bắt đầu."));
  const access = accessLines();
  if (access) box.append(access);
  if (data.tu_choi.length) {
    box.append(el("div", { style: "padding:8px 12px", class: "small" }, el("b", {}, "Máy chủ từ chối (không thành sự kiện)"),
      data.tu_choi.map((t) => el("div", { class: "muted" }, `${fmtWall(t.wall)} · ${who(t.nguoi)} · ${nhan(t.loai)}${t.tin ? " " + t.tin : ""}${t.nguoi_bi_hoi ? " của " + who(t.nguoi_bi_hoi) : ""}: ${nhan(t.tu_choi)}`))));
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
    el("a", { href: "#", class: "small", onclick: (e) => { e.preventDefault(); e.stopPropagation(); openLayers(tin); } }, "Bốn lớp chi tiết"));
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
  modal(`Bốn lớp của ${tin} (${who(m.nguoi_gui)}${multi() && m.hoi_thoai ? `, ${convName(m.hoi_thoai)}` : ""})`,
    el("div", { class: "small" }, "Mỗi cột lấy từ một nguồn riêng: sự thật nền tảng (mọi phiên bản, byte đã kiểm), lịch sử quyền của phần, sự kiện nội dung bộ máy thực giao cho hệ sau cổng (và nhật ký truy cập vai Safeguard với tệp), vết của đúng lượt giao nội dung đó. Cột sau không suy ra từ cột trước."),
    table, mapping ? el("div", { class: "small muted" }, `Ánh xạ phiên bản nền tảng → V1: ${mapping}`) : null,
    text && text.xu_ly.su_kien_khac && text.xu_ly.su_kien_khac.length ? el("div", { class: "small muted" }, "Thực xử lý của phần chữ chỉ tính lượt giao nội dung chữ. Lượt hệ xử lý sự kiện quyền hoặc thu hồi được ghi riêng, không có nghĩa là hệ đã đọc chữ.") : null);
}

async function openSafeguardView() {
  let view;
  try { view = await api(`${BASE}/safeguard/xem`); } catch (e) { toast(e.message); return; }
  const items = view.xem.map((m) => {
    if (m.thu_hoi) return el("div", { class: "item" }, el("b", { class: "mono" }, m.tin), " ", el("span", { class: "badge" }, "đã thu hồi: không còn phần nào"));
    return el("div", { class: "item" }, el("div", {}, el("b", { class: "mono" }, `${m.tin}@${m.ban}`), " ", m.nguoi_gui ? `của ${who(m.nguoi_gui)}` : el("span", { class: "muted" }, "người gửi bị che")),
      m.phan.map((x) => {
        if (x.an) return el("div", { class: "redacted" }, `🔒 ${x.ma} (${x.loai === "chu" ? "chữ" : "tệp"}): không có quyền`);
        if (x.loai === "chu") return el("div", { class: "quote" }, x.noi_dung);
        const holder = el("div", { class: "small" }, `📎 ${x.ma} ${x.ten} · ${x.dang} · ${fmtBytes(x.kich_thuoc)} · sha256 ${x.tai_san.slice(0, 12)}… `);
        holder.append(el("button", { class: "small", onclick: () => readAsSafeguard(m.tin, x, holder) }, "Đọc byte qua cổng quyền"));
        return holder;
      }));
  });
  modal("Xem như Safeguard (cổng quyền nền tảng)",
    el("div", { class: "small muted" }, view.ghi_chu, " Đọc byte ở đây được ghi vào nhật ký truy cập với nguồn “inspector”; V1 không đọc tệp."),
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
  return el("div", { style: "padding:8px 12px", class: "small" }, el("b", {}, "Truy cập tệp với vai Safeguard"),
    list.map((a) => el("div", { class: "muted" }, `${fmtWall(a.wall)} · ${a.nguon} · ${a.tin}/${a.phan}: ${a.ket_qua === "cho_phep" ? "được" : nhan(a.ket_qua)}`)));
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
    return el("span", { class: "stage in", title: e.noi_dung }, `${e.cap_lai ? "↻ " : ""}${e.tin}@${e.ban} ${who(e.nguoi_gui)}: “${text}”${tag}`);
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
      text = `${nhan(s.lenh.hanh_dong)} ✓ ${cmd && cmd.da_ap_dung ? `hiện ở nhịp ${s.nen_tang.hien_tu}` : `chờ hiện ở nhịp ${s.nen_tang.hien_tu}`}`;
      if (cmd && cmd.moc.trinh_duyet) text += " · đã vẽ";
    }
    parts.push(sep(), el("span", { class: `stage ${cls}` }, `${who(s.lenh.nguoi_nhan)}: ${text}`));
  }
  return parts;
}

function renderTimeline() {
  const box = document.getElementById("timeline");
  let list = visibleRows(rows, currentFilter());
  document.getElementById("rowcount").textContent = `${list.length}/${rows.length} lượt`;
  document.getElementById("filterNote").textContent = [messageFilter ? `đang lọc theo ${messageFilter}` : "", convFilter ? `hội thoại ${convName(convFilter)}` : ""].filter(Boolean).join(" · ");
  list = list.slice(-400).reverse();
  box.replaceChildren(...list.map((r) => el("button", { type: "button", "aria-pressed": String(r.i === shown.i), dataset: { traceFocus: "turn:" + r.i }, class: `trow${r.i === shown.i ? " sel" : ""}`, onclick: () => selectTurn(r) },
    el("span", { class: "tick" }, `nhịp ${r.dong.gio_giao}`, el("span", { class: "muted" }, `#${r.i}`),
      multi() && convOfRow(r) ? el("span", { class: "muted", title: convOfRow(r) }, convName(convOfRow(r))) : null),
    el("span", { class: "stages" }, rowStages(r)))));
  if (!list.length) box.append(el("div", { class: "empty", style: "padding:12px" }, rows.length ? "Không có lượt khớp bộ lọc." : "Chưa có lượt xử lý."));
}

// Details
const notRecorded = (what) => el("div", { class: "notrec" }, `${what}: phiên bản ${data.phien.he} không ghi trường này`);

function refChip(ref) {
  if (!ref) return null;
  return el("button", { type: "button", class: "chip ref", title: refNote(ref, data.ban_v1_nhan, who), onclick: () => { messageFilter = ref.split("@")[0]; lastRender = ""; poll(); } }, ref);
}

function box(num, title, ...body) {
  return el("div", { class: "box" }, el("h4", {}, el("span", { class: "num" }, num), title), el("div", { class: "body" }, body));
}

// Render only r.dau_vao. Never recover masked text from platform truth.
function deliveredBox(r) {
  const e = r.dau_vao;
  if (!e) return box("1", "Nền tảng đã giao", el("div", {}, "Không có sự kiện mới: Safeguard được đánh thức để thử lại lệnh bị từ chối tạm thời."));
  const view = deliveredView(e, r.dong, who);
  const kv = el("div", { class: "kv" }, view.kv.map(([k, v]) => [el("div", {}, k), el("div", { class: k === "Người gửi" || k === "Nhịp giao" ? "" : "mono" }, v)]));
  const body = [kv];
  if (view.quote !== null) body.push(el("div", { class: "quote" }, view.quote));
  for (const note of view.notes) body.push(el(note.cls.startsWith("badge") ? "span" : "div", { class: note.cls || null }, note.text));
  const origin = data.chieu && data.chieu[e.id];
  if (origin) {
    body.push(el("div", { class: "small muted" }, `Chiếu (chieu-v1/1) từ sự kiện nền tảng ${origin.nen_tang} · ${nhan(origin.loai_nen_tang)}`,
      origin.tin ? ` của ${origin.tin}, bản nền tảng ${origin.ban_nen_tang}` : "", ". Tên và byte tệp không vào luồng V1."));
  }
  return box("1", "Nền tảng đã giao cho Safeguard", body);
}

function processingBox(r) {
  const row = r.dong, body = [];
  if (row.loi) body.push(el("div", { class: "redacted" }, `Xử lý lỗi: ${row.loi}`));
  if (row.tien_to) body.push(el("div", { class: "small" }, `Đọc lại ${row.tien_to.tin} tin hiện được phép đọc (${row.tien_to.ky_tu} ký tự)${row.tien_to.het_ngan_sach ? " · hết ngân sách đọc" : ""}.`));
  else if (!row.loi) body.push(el("div", { class: "notrec" }, row.trung ? "Bản trùng không đổi trạng thái: Safeguard không đánh giá lại." : "Không đánh giá lại ở lượt này."));
  if (row.tien_to || row.ung_vien !== undefined) {
    body.push(el("b", { class: "small" }, "Điều Safeguard chú ý"));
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
  }
  const decisions = row.quyet_dinh || [];
  body.push(el("b", { class: "small" }, "Quyết định theo người nhận"));
  if (!decisions.length) body.push(el("div", { class: "empty small" }, "Không có quyết định ở lượt này."));
  const list = el("div", {});
  for (const d of decisions) {
    const reasons = (d.ly_do || []).map((x) => el("span", { class: d.muon === "hien" ? "chip reason" : "chip" }, d.muon === "hien" ? nhan(x) : silentReason(x)));
    let action = d.lenh ? `gửi lệnh ${nhan(d.lenh).toLowerCase()}` : "không gửi lệnh (màn hình đã đúng ý)";
    if (d.thu_lai_tu !== undefined) action = `chờ thử lại ở nhịp ${d.thu_lai_tu}`;
    if (d.giu_do_tu_choi) action = `không gửi lại: nền tảng đã từ chối (${nhan(d.giu_do_tu_choi)})`;
    list.append(el("div", { class: "decision" },
      el("div", {}, el("b", {}, who(d.nguoi_nhan))),
      el("div", {}, el("span", { class: `badge ${d.muon === "hien" ? "amber" : ""}` }, d.muon === "hien" ? "muốn hiện cảnh báo" : "im lặng"), " ",
        el("span", { class: "small muted" }, action),
        el("div", {}, reasons.length ? reasons : el("span", { class: "small notrec" }, d.muon === "hien" ? "không ghi lý do" : "không ghi lý do im lặng")))));
  }
  body.push(list);
  return box("2", `Safeguard ${row.he || data.phien.he} xử lý`, body);
}

function cardContent(card) {
  return el("div", { class: "card-preview" }, card.noi_dung,
    card.muc_kiem && card.muc_kiem.length ? el("ul", { style: "margin:4px 0 0 16px;padding:0" }, card.muc_kiem.map((x) => el("li", {}, x))) : null,
    el("div", { class: "small" }, card.phien_ban ? `Thẻ bản ${card.phien_ban} · ` : "", "Căn cứ: ", (card.can_cu || []).map(refChip)));
}

// Intent describes the Safeguard request without implying recipient visibility.
function intentBox(command) {
  const name = who(command.nguoi_nhan);
  return el("div", { class: "intent" }, el("div", { class: "small muted" }, "Ý định của lệnh"),
    el("div", {}, commandIntent(command, name)), command.hanh_dong === "go" ? null : cardContent(command));
}

// Show acceptance, rejection and actual application separately.
function outcomeBox(cmd) {
  const name = who(cmd.lenh.nguoi_nhan);
  const out = commandOutcome(cmd, name);
  return el("div", { class: `outcome ${out.cls}` }, el("div", { class: "small muted" }, "Kết quả thực tế"), el("div", {}, out.text),
    out.held ? el("div", { class: "small" }, out.held.label, ":", out.held.card ? cardContent(out.held.card) : el("div", { class: "card-preview none" }, "Không có thẻ")) : null,
    out.ack ? el("div", { class: "small ack" }, "Xác nhận vẽ: ", out.ack) : null);
}

function stampLine(cmd) {
  const m = cmd.moc || {};
  const points = cmd.chap_nhan
    ? [["thao_tac", "bấm gửi"], ["giao", "nhịp đóng, giao cho Safeguard"], ["nhan", "nền tảng nhận lệnh"], ["ap_dung", "thẻ áp lên màn hình"], ["trinh_duyet", "trình duyệt đã vẽ"]]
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

function recipientBox(r) {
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
      el("div", { class: "intent-outcome" }, intentBox(s.lenh), outcome),
      el("div", {}, el("span", { class: "badge" }, nhan(s.he_ghi.trang_thai)), s.he_ghi.lan ? ` lần ${s.he_ghi.lan}` : ""),
      cmd ? stampLine(cmd) : null));
  }
  // Limit phase 3 history to members and commands of this conversation.
  const conv = multi() ? convOfRow(r) : null;
  const convInfo = conv ? data.hoi_thoai.find((c) => c.hoi_thoai === conv) : null;
  const people = convInfo ? data.phien.nguoi.filter((p) => convInfo.thanh_vien.includes(p.id)) : data.phien.nguoi;
  const history = convInfo ? screenHistory(row, data.lenh, people, data.phien.nhip, conv) : twoPersonHistory(row);
  body.push(el("b", { class: "small" }, convInfo ? `Thẻ máy chủ giữ cho từng người trong hội thoại ${convName(conv)} theo thời điểm` : "Thẻ máy chủ giữ cho từng người theo thời điểm"),
    el("div", { class: "small muted" }, "Chỉ các nhịp máy chủ đã xử lý. Trạng thái phía máy chủ, không phải điều người dùng đã thấy. Xác nhận vẽ là tín hiệu tab gửi về cho đúng lệnh đã tạo ra trạng thái đó."));
  const grid = el("table", { class: "side" }, el("tr", {}, el("th", {}, ""), people.map((p) => el("th", {}, p.ten + (p.bao_ve ? "" : " (không bảo vệ)")))));
  for (const line of history.hang) {
    grid.append(el("tr", {}, el("td", { class: "muted" }, line.nhan), line.o.map((o) => {
      const ack = o.so === null ? null : o.trinh_duyet
        ? `lệnh #${o.so} · tab xác nhận vẽ lúc ${fmtWall(o.trinh_duyet)}` : `lệnh #${o.so} · chưa có xác nhận vẽ`;
      return el("td", {}, o.the ? el("div", { class: "card-preview" }, o.the.noi_dung) : el("div", { class: "card-preview none" }, "Không có thẻ"),
        ack ? el("div", { class: "small muted" }, ack) : null);
    })));
  }
  body.push(grid);
  for (const c of history.cho) {
    body.push(el("div", { class: "small muted" }, `Lịch dự kiến: lệnh #${c.so} hẹn hiện cho ${who(c.nguoi)} ở nhịp ${c.nhip}. Máy chủ chưa xử lý nhịp này nên bảng chưa có hàng cho nó.`));
  }
  return box("3", "Lệnh tới người nhận và thẻ máy chủ giữ", body);
}

// For phases 1 and 2 all commands share one conversation.
function twoPersonHistory(row) {
  const history = screenHistory(row, data.lenh, data.phien.nguoi, data.phien.nhip);
  return history;
}

const EMPTY_DETAIL = {
  rong: "Không có lượt khớp bộ lọc: không có chi tiết để trình bày.",
  ngoai_bo_loc: "Lượt đã chọn nằm ngoài bộ lọc hiện tại. Bỏ lọc để xem lại, hoặc chọn một lượt trong danh sách.",
  chua_chon: "Chọn một lượt ở giữa để xem.",
};

function renderDetail() {
  const box = document.getElementById("detail");
  const r = shown.i === null ? null : rows[shown.i];
  if (!r) { box.replaceChildren(el("div", { class: "empty" }, EMPTY_DETAIL[shown.ly_do] || EMPTY_DETAIL.chua_chon)); return; }
  const related = (r.dong.gui || []).map((s) => data.lenh[s.so]).filter(Boolean);
  box.replaceChildren(
    el("h2", {}, `Lượt #${r.i} · nhịp ${r.dong.gio_giao} `, el("span", { class: "muted small" }, r.dong.do ? `quyết định trong ${fmtMs(r.dong.do.quyet_dinh_ms)}, chờ nhịp ${fmtMs(r.dong.do.cho_ms)}` : "")),
    deliveredBox(r), processingBox(r), recipientBox(r),
    el("details", { class: "raw" }, el("summary", {}, "Dữ liệu gốc của lượt (JSON)"),
      el("pre", {}, JSON.stringify({ dau_vao: r.dau_vao, vet: r.dong, lenh_lien_quan: related }, null, 2))));
}

// Replay and equivalence checks
function modal(title, ...body) {
  const bg = el("div", { class: "modal-bg", role: "dialog", "aria-modal": "true", "aria-label": title,
    onkeydown: event => { if (event.key === "Escape") bg.remove(); }, onclick: (e) => { if (e.target === bg) bg.remove(); } },
    el("div", { class: "modal" }, el("header", {}, el("h2", {}, title), el("button", { onclick: () => bg.remove() }, "Đóng")),
      el("div", { class: "body" }, body)));
  document.body.append(bg);
  focusOverlay(bg, bg.querySelector("header button"));
  return bg;
}

const tick = (ok) => el("span", { class: ok ? "ok" : "no" }, ok ? "✓" : "✗");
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
        el("div", { class: "check" }, `${env.trinh_duyet_xac_nhan}/${env.lenh_da_ap_dung} lệnh đã áp dụng có xác nhận trình duyệt đã vẽ`),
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
  window.addEventListener("hashchange", () => switchView(true));
  poll();
  setInterval(poll, 600);
}

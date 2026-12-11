"use strict";

const SID = location.pathname.split("/").filter(Boolean)[1];
const BASE = `/api/inspect/${SID}`;
const rows = [];          // mọi dòng vết đã tải (bất biến)
let data = null;          // trạng thái mới nhất (tin, lệnh, màn hình…)
let selected = null;      // chỉ số dòng đang chọn
let messageFilter = null; // mã tin đang lọc
let lastRender = "";

const who = (id) => {
  if (!data || id === null || id === undefined) return id ?? "—";
  const p = data.phien.nguoi.find((x) => x.id === id);
  return p ? p.ten : id;
};
const truthOf = (tin) => data.tin.find((m) => m.tin === tin);

async function poll() {
  try {
    const next = await api(`${BASE}/trang_thai?tu=${rows.length}`, undefined, { retries: 0 });
    for (const r of next.dong) if (r.i === rows.length) rows.push(r);
    data = next;
  } catch (error) {
    document.getElementById("tick").textContent = "mất kết nối";
    return;
  }
  if (document.getElementById("follow").checked) {
    const latest = [...rows].reverse().find((r) => interesting(r)) || rows[rows.length - 1];
    if (latest && !messageFilter) selected = latest.i;
  }
  const signature = JSON.stringify([rows.length, data.lenh, data.tin, data.man_hinh, data.tu_choi.length, data.phat_lai.length,
    data.phien.tam_loi, data.phien.cho_go, selected, messageFilter, document.getElementById("onlyAction").checked]);
  renderHeader();
  if (signature !== lastRender) {
    lastRender = signature;
    renderFlow(); renderTruth(); renderTimeline(); renderDetail();
  }
}

// ---- đầu trang ----
function renderHeader() {
  const p = data.phien;
  document.getElementById("title").textContent = p.ten;
  document.getElementById("system").textContent = `Safeguard ${p.he}`;
  document.getElementById("tick").textContent = `nhịp ${p.nhip}`;
  document.getElementById("pace").textContent = `${p.tick_ms} ms/nhịp · trễ hiển thị ${p.tre_hien_thi} nhịp`;
  document.getElementById("export").href = `${BASE}/luong`;
  const windows = document.getElementById("windows");
  if (!windows.childElementCount) {
    for (const person of p.nguoi) {
      windows.append(el("button", { class: "small", onclick: () => window.open(p.cua_so[person.id], `chat-${SID}-${person.id}`, "width=520,height=820") },
        `Mở cửa sổ ${person.ten}`), " ");
    }
  }
  document.getElementById("outage").classList.toggle("on", p.tam_loi);
  document.getElementById("revocable").classList.toggle("okon", p.cho_go);
  const banner = document.getElementById("banner");
  const restore = p.khoi_phuc;
  banner.replaceChildren(restore && !restore.khop
    ? el("div", { class: "banner" }, `Khôi phục phiên lệch với vết đã lưu từ dòng ${restore.lech_tu_dong}. Kết quả sau mốc này cần kiểm lại.`) : "");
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
document.getElementById("clearsel").addEventListener("click", () => { messageFilter = null; lastRender = ""; poll(); });

// ---- sơ đồ đường đi ----
function renderFlow() {
  const flow = document.getElementById("flow");
  const ops = data.thao_tac.filter((o) => o.loai !== "mo_phien");
  const inputs = rows.filter((r) => r.dau_vao);
  const hidden = inputs.filter((r) => r.dau_vao.an_noi_dung).length;
  const regrant = inputs.filter((r) => r.dau_vao.cap_lai).length;
  const cands = rows.reduce((n, r) => n + ((r.dong.ung_vien || []).length ? 1 : 0), 0);
  const warns = rows.reduce((n, r) => n + (r.dong.quyet_dinh || []).filter((d) => d.muon === "hien").length, 0);
  const cmds = data.lenh;
  const sel = rows[selected];
  const hot = sel ? stagesOf(sel) : {};
  const node = (key, title, big, sub, extra) => el("div", { class: `node${hot[key] ? " hot" : ""}` }, el("h4", {}, title), el("div", { class: "big" }, big), el("div", { class: "sub" }, sub), extra || null);
  const arrow = () => el("div", { class: "arrow" }, "→");
  const screens = el("div", { class: "screens" });
  for (const person of data.phien.nguoi) {
    const screen = data.man_hinh[person.id];
    const card = screen && screen.the;
    screens.append(el("div", { class: `node screen${hot["screen_" + person.id] ? " hot" : ""}` },
      el("h4", {}, `Màn hình ${person.ten}`, person.bao_ve ? "" : " · không bảo vệ"),
      el("div", { class: `mini${card ? " on" : ""}` }, card ? `⚠ ${card.noi_dung}` : "Không có thẻ")));
  }
  flow.replaceChildren(
    node("user", "Hai người dùng", `${ops.filter((o) => o.loai === "gui").length} tin`, `${ops.length} thao tác · ${data.tu_choi.length} bị máy chủ từ chối`),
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

// ---- hội thoại (sự thật nền tảng) ----
function renderTruth() {
  const box = document.getElementById("truth");
  box.replaceChildren();
  document.getElementById("clearsel").hidden = !messageFilter;
  for (const m of data.tin) {
    if (!m.ban.length) continue;
    const last = m.ban[m.ban.length - 1];
    const item = el("div", { class: `truth-msg${messageFilter === m.tin ? " sel" : ""}`, onclick: () => { messageFilter = messageFilter === m.tin ? null : m.tin; lastRender = ""; poll(); } },
      el("div", { class: "head" }, el("b", {}, who(m.nguoi_gui)), el("span", { class: "mono" }, `${m.tin}@${last.ban}`), `nhịp ${m.gio_phat}`,
        m.doc_duoc ? el("span", { class: "badge green" }, "👁 được đọc") : el("span", { class: "badge red" }, "🔒 bị che"),
        m.thu_hoi ? el("span", { class: "badge" }, `thu hồi ở nhịp ${m.thu_hoi.nhip}`) : null),
      m.ban.slice(0, -1).map((b) => el("div", { class: "old" }, `bản ${b.ban}: ${b.noi_dung}`)),
      el("div", { class: `txt${m.thu_hoi ? " gone" : ""}` }, last.noi_dung),
      m.quyen.length ? el("div", { class: "small muted" }, "Quyền: ", m.quyen.map((q) => `${q.doc_duoc ? "cấp" : "thu"} ở nhịp ${q.nhip}`).join(", ")) : null);
    box.append(item);
  }
  if (!data.tin.length) box.append(el("div", { class: "empty", style: "padding:12px" }, "Chưa có tin. Mở một cửa sổ nhắn tin để bắt đầu."));
  if (data.tu_choi.length) {
    box.append(el("div", { style: "padding:8px 12px", class: "small" }, el("b", {}, "Máy chủ từ chối (không thành sự kiện)"),
      data.tu_choi.map((t) => el("div", { class: "muted" }, `${fmtWall(t.wall)} · ${who(t.nguoi)} · ${nhan(t.loai)}${t.tin ? " " + t.tin : ""}${t.nguoi_bi_hoi ? " của " + who(t.nguoi_bi_hoi) : ""}: ${nhan(t.tu_choi)}`))));
  }
}

// ---- dòng xử lý ----
function interesting(r) {
  return (r.dong.ung_vien || []).length || (r.dong.gui || []).length || (r.dong.quyet_dinh || []).some((d) => d.muon === "hien") || r.dong.loi;
}

function touches(r, tin) {
  if (r.dau_vao && r.dau_vao.tin === tin) return true;
  const refs = [...(r.dong.ung_vien || []).map((c) => c.tin), ...(r.dong.theo_doi || []).map((c) => c.tin),
    ...(r.dong.gui || []).flatMap((s) => s.lenh.can_cu || [])];
  return refs.some((ref) => ref && ref.split("@")[0] === tin);
}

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
  const only = document.getElementById("onlyAction").checked;
  let list = rows.filter((r) => (!only || interesting(r)) && (!messageFilter || touches(r, messageFilter)));
  document.getElementById("rowcount").textContent = `${list.length}/${rows.length} lượt`;
  document.getElementById("filterNote").textContent = messageFilter ? `đang lọc theo ${messageFilter}` : "";
  list = list.slice(-400).reverse();
  box.replaceChildren(...list.map((r) => el("div", { class: `trow${r.i === selected ? " sel" : ""}`, onclick: () => { selected = r.i; document.getElementById("follow").checked = false; lastRender = ""; poll(); } },
    el("div", { class: "tick" }, `nhịp ${r.dong.gio_giao}`, el("div", { class: "muted" }, `#${r.i}`)),
    el("div", { class: "stages" }, rowStages(r)))));
  if (!list.length) box.append(el("div", { class: "empty", style: "padding:12px" }, rows.length ? "Không có lượt khớp bộ lọc." : "Chưa có lượt xử lý."));
}

// ---- chi tiết ----
const notRecorded = (what) => el("div", { class: "notrec" }, `${what}: phiên bản ${data.phien.he} không ghi trường này`);

function refChip(ref) {
  if (!ref) return null;
  const m = truthOf(ref.split("@")[0]);
  const version = m && m.ban.find((b) => `${m.tin}@${b.ban}` === ref);
  return el("span", { class: "chip ref", title: version ? `${who(m.nguoi_gui)}: ${version.noi_dung}` : ref, onclick: () => { messageFilter = ref.split("@")[0]; lastRender = ""; poll(); } }, ref);
}

function box(num, title, ...body) {
  return el("div", { class: "box" }, el("h4", {}, el("span", { class: "num" }, num), title), el("div", { class: "body" }, body));
}

function deliveredBox(r) {
  const e = r.dau_vao, row = r.dong;
  if (!e) return box("1", "Nền tảng đã giao", el("div", {}, "Không có sự kiện mới: Safeguard được đánh thức để thử lại lệnh bị từ chối tạm thời."));
  const kv = el("div", { class: "kv" },
    el("div", {}, "Sự kiện"), el("div", { class: "mono" }, `${e.id} · ${nhan(e.loai)}`),
    el("div", {}, "Nhịp giao"), el("div", {}, String(e.gio_giao)));
  const body = [kv];
  if (e.tin) kv.append(el("div", {}, "Tin"), el("div", { class: "mono" }, e.ban ? `${e.tin}@${e.ban}` : e.tin));
  if (e.loai === "tin" || e.loai === "sua") {
    if (e.an_noi_dung) {
      body.push(el("div", { class: "redacted" }, `🔒 Bản che: ${nhan(e.an_noi_dung)}. Safeguard không nhận nội dung và người gửi.`));
      const truth = truthOf(e.tin);
      const version = truth && truth.ban.find((b) => b.ban === e.ban);
      if (version) body.push(el("div", { class: "small muted" }, "Sự thật nền tảng (chỉ Inspector thấy): ", el("span", { class: "quote" }, `${who(truth.nguoi_gui)}: ${version.noi_dung}`)));
    } else {
      kv.append(el("div", {}, "Người gửi"), el("div", {}, who(e.nguoi_gui)));
      body.push(el("div", { class: "quote" }, e.noi_dung));
      if (e.cap_lai) body.push(el("span", { class: "badge violet" }, "↻ Nền tảng giao lại bản mới nhất sau khi cấp quyền"));
    }
  }
  if (e.loai === "quyen") body.push(el("div", {}, e.doc_duoc ? "Nền tảng cấp lại quyền đọc tin này cho Safeguard." : "Nền tảng thu quyền đọc: Safeguard phải bỏ nội dung đã giữ."));
  if (e.loai === "thu_hoi_tin") body.push(el("div", {}, `${who(e.nguoi_gui)} thu hồi tin; nội dung không còn được dùng làm căn cứ.`));
  if (e.loai === "mo_hoi_thoai") body.push(el("div", {}, `Thành viên: ${e.thanh_vien.map(who).join(", ")} · được bảo vệ: ${e.bao_ve.map(who).join(", ")}`));
  if (row.trung) body.push(el("span", { class: "badge amber" }, nhan(row.trung)));
  if (row.ghi_chu) body.push(el("div", { class: "small muted" }, "Safeguard ghi chú khi nhận: ", nhan(row.ghi_chu.replace(/^an_noi_dung:/, ""))));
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

function cardPreview(command) {
  if (command.hanh_dong === "go") return el("div", { class: "card-preview none" }, "Gỡ thẻ: người nhận không còn thấy cảnh báo.");
  return el("div", { class: "card-preview" }, command.noi_dung,
    command.muc_kiem && command.muc_kiem.length ? el("ul", { style: "margin:4px 0 0 16px;padding:0" }, command.muc_kiem.map((x) => el("li", {}, x))) : null,
    el("div", { class: "small" }, "Căn cứ: ", (command.can_cu || []).map(refChip)));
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
    line.append(el("span", { class: `stamp${m[key] ? "" : " miss"}`, title: m[key] ? fmtWall(m[key]) : "chưa có hoặc không ghi" },
      label + note, el("b", {}, m[key] ? (m[key] === first ? "0" : "+" + fmtMs((m[key] - first) / 1e6)) : "—")));
  });
  return line;
}

function screenAt(person, tick) {
  let card = null, so = null;
  for (const c of data.lenh) {
    if (c.chap_nhan && c.lenh.nguoi_nhan === person && c.hien_tu <= tick && c.hien_tu < data.phien.nhip) {
      card = c.lenh.hanh_dong === "go" ? null : c.lenh; so = c.so;
    }
  }
  return { card, so };
}

function recipientBox(r) {
  const row = r.dong, body = [];
  const sends = row.gui || [];
  if (!sends.length) body.push(el("div", { class: "empty small" }, "Lượt này không gửi lệnh nào tới nền tảng."));
  for (const s of sends) {
    const cmd = data.lenh[s.so] || { moc: {}, ms: {} };
    const result = s.nen_tang.chap_nhan
      ? el("span", { class: "badge green" }, `nền tảng nhận · hiện từ nhịp ${s.nen_tang.hien_tu}${s.nen_tang.phien_ban ? ` · thẻ bản ${s.nen_tang.phien_ban}` : ""}`)
      : el("span", { class: "badge red" }, `bị từ chối: ${nhan(s.nen_tang.ly_do)}`);
    const status = !s.nen_tang.chap_nhan ? null : cmd.da_ap_dung ? el("span", { class: "badge green" }, "đã áp lên màn hình") : el("span", { class: "badge amber" }, "đang chờ tới nhịp hiển thị");
    body.push(el("div", { class: "cmd" },
      el("div", {}, el("b", {}, `Lệnh #${s.so ?? "—"}: ${nhan(s.lenh.hanh_dong)} cho ${who(s.lenh.nguoi_nhan)}`), " ",
        el("span", { class: "small muted" }, `từ sự kiện ${s.goc.su_kien || "hẹn giờ"} (nhịp ${s.goc.gio_giao}), lần gửi ${s.goc.lan_gui}`)),
      cardPreview(s.lenh),
      el("div", {}, result, " ", status, " ", el("span", { class: "badge" }, nhan(s.he_ghi.trang_thai)), s.he_ghi.lan ? ` lần ${s.he_ghi.lan}` : ""),
      s.so !== null && s.so !== undefined ? stampLine(cmd) : null));
  }
  const shown = Math.max(row.gio_giao, ...sends.filter((s) => s.nen_tang.chap_nhan).map((s) => s.nen_tang.hien_tu));
  const moments = [[row.gio_giao, `Cuối nhịp ${row.gio_giao} (lúc xử lý)`]];
  if (shown > row.gio_giao) moments.push([shown, `Nhịp ${shown} (khi lệnh hiện)`]);
  moments.push([data.phien.nhip - 1, `Bây giờ (nhịp ${data.phien.nhip - 1})`]);
  body.push(el("b", { class: "small" }, "Màn hình từng người theo thời điểm"));
  const grid = el("table", { class: "side" }, el("tr", {}, el("th", {}, ""), data.phien.nguoi.map((p) => el("th", {}, p.ten + (p.bao_ve ? "" : " (không bảo vệ)")))));
  for (const [moment, label] of moments) {
    grid.append(el("tr", {}, el("td", { class: "muted" }, label), data.phien.nguoi.map((p) => {
      const { card } = screenAt(p.id, moment);
      return el("td", {}, card ? el("div", { class: "card-preview" }, card.noi_dung) : el("div", { class: "card-preview none" }, "Không có thẻ"));
    })));
  }
  body.push(grid);
  return box("3", "Người nhận thấy", body);
}

function renderDetail() {
  const box = document.getElementById("detail");
  const r = rows[selected];
  if (!r) { box.replaceChildren(el("div", { class: "empty" }, "Chọn một lượt ở giữa để xem.")); return; }
  const related = (r.dong.gui || []).map((s) => data.lenh[s.so]).filter(Boolean);
  box.replaceChildren(
    el("h2", {}, `Lượt #${r.i} · nhịp ${r.dong.gio_giao} `, el("span", { class: "muted small" }, r.dong.do ? `quyết định trong ${fmtMs(r.dong.do.quyet_dinh_ms)}, chờ nhịp ${fmtMs(r.dong.do.cho_ms)}` : "")),
    deliveredBox(r), processingBox(r), recipientBox(r),
    el("details", { class: "raw" }, el("summary", {}, "Dữ liệu gốc của lượt (JSON)"),
      el("pre", {}, JSON.stringify({ dau_vao: r.dau_vao, vet: r.dong, lenh_lien_quan: related }, null, 2))));
}

// ---- phát lại và kiểm tương đương ----
function modal(title, ...body) {
  const bg = el("div", { class: "modal-bg", onclick: (e) => { if (e.target === bg) bg.remove(); } },
    el("div", { class: "modal" }, el("header", {}, el("h2", {}, title), el("button", { onclick: () => bg.remove() }, "Đóng")),
      el("div", { class: "body" }, body)));
  document.body.append(bg);
  return bg;
}

const tick = (ok) => el("span", { class: ok ? "ok" : "no" }, ok ? "✓" : "✗");
const PARTS = {
  dau_vao_sau_cong_quyen: "Đầu vào sau cổng quyền", vet_va_quyet_dinh: "Vết và quyết định (kể cả im lặng)", lenh_gui: "Lệnh gửi nền tảng",
  ket_qua_nen_tang: "Kết quả nhận/từ chối của nền tảng", trang_thai_hien_thi: "Trạng thái hiển thị từng lệnh", lich_su_man_hinh: "Lịch sử thẻ trên màn hình",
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

// JSON chuẩn: sắp khóa, để vết lưu trong SQLite (đã sắp) và vết trong bộ nhớ so được với nhau.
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

poll();
setInterval(poll, 600);

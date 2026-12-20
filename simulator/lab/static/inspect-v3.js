"use strict";

// Reuse the comparison layout only. V3 never reads platform state or starts V2.
if (observeV3) {
  document.querySelector(".insp").hidden = true;
  const root = document.getElementById("v2");
  root.classList.add("v3");
  root.hidden = false;
  root.querySelector("h1").textContent = "Inspector V3";
  document.title = "Inspector V3 · Safeguard Lab";
  const exit = root.querySelector('a[href="?v2=0"]');
  exit.href = "?v3=0";
  exit.textContent = "Về Inspector gốc";
  const content = document.getElementById("v2-content");
  const status = document.getElementById("v2-status");
  const windows = document.getElementById("v2-windows");
  document.getElementById("v2-note").textContent =
    "V3 chỉ xét chữ và ảnh. Chỉ kiểm kỹ thuật bằng dữ liệu hư cấu. Không dùng dữ liệu riêng tư. Chữ và ảnh được cấp quyền có thể được xử lý trên cloud. Cảnh báo trong chat do hệ khác xử lý.";

  const labels = new Map([
    ["concern", "Có dấu hiệu đáng ngại"], ["uncertain", "Chưa đủ căn cứ"],
    ["clear", "Chưa thấy dấu hiệu đáng ngại"],
  ]);
  const relations = new Map([
    ["reference", "Quy chiếu"], ["same_referent", "Cùng đối tượng"],
    ["correspondence", "Tương ứng"], ["contrast", "Tương phản"],
    ["clarifies", "Làm rõ"], ["sequence", "Trình tự"],
    ["supported", "Có căn cứ"], ["hypothesis", "Giả thuyết"],
  ]);
  const heading = title => el("h3", {}, title);
  const line = (title, value) => el("div", { class: "v2-line" },
    el("b", {}, title), el("div", {}, value || "Chưa ghi nhận"));
  const list = values => values.length ? el("ul", {}, values.map(v => el("li", {}, v))) : "Chưa ghi nhận";
  function check(valid) {
    if (!valid) throw new Error("Invalid V3 snapshot");
  }
  function launcher() {
    try {
      const entry = JSON.parse(sessionStorage.getItem("lab-v3"));
      if (entry?.id === SID) return entry;
    } catch { /* No tab storage, no automatic access. */ }
    return null;
  }

  function conversation(c, groups) {
    check(c.variant === "v3" && typeof c.id === "string");
    const a = c.state === "ready" ? c.assessment : null;
    const state = new Map([
      ["empty", "Chưa có nguồn được phép đọc"], ["pending", "Đang xử lý…"],
      ["dirty", "Đang cập nhật nguồn…"], ["error", "Không thể đánh giá"],
      ["ready", labels.get(a?.status)],
    ]).get(c.state);
    check(state);
    const members = groups?.find(g => g.id === c.id)?.thanh_vien;
    const article = el("article", { class: "panel" },
      el("div", { class: "v2-heading" },
        el("h2", {}, "Hội thoại ", members ? members.join(" · ") : c.id),
        members && el("code", {}, c.id), c.model,
        el("strong", { class: a?.status || c.state }, state)));
    if (c.state === "error") {
      article.append(el("p", { role: "alert" }, c.error || "Kiểm tra kết nối mô hình và quyền đọc nguồn."));
    }
    if (c.state === "empty") {
      article.append(el("p", {}, "Mở cửa sổ chat phía trên để gửi chữ hoặc ảnh hư cấu."));
    }
    // Never carry a previous assessment or its dependencies into a changed projection.
    if (!a) {
      if (c.state === "empty" && c.changes?.length) article.append(el("p", {}, "Thay đổi · ", c.changes.join(" · ")));
      return article;
    }

    const sources = new Map();
    check([c.reviewed, c.direct_images, c.direct_omitted, a.evidence, c.hypotheses, c.counterevidence, c.changes, c.selected].every(Array.isArray));
    const reviewed = new Set(c.reviewed);
    const direct = new Set(c.direct_images);
    const messages = new Map();
    for (const s of c.sources) {
      check(typeof s.id === "string" && s.id && !sources.has(s.id));
      const image = s.kind === "image";
      const mode = !reviewed.has(s.id) ? "Không gửi ở lượt cuối" :
        direct.has(s.id) ? "Đã gửi ảnh gốc" : !image ? "Đã gửi chữ" :
        s.text ? "Chỉ gửi bản đọc ảnh" : "Không có ảnh gốc hoặc bản đọc";
      const row = el("div", { class: "v2-source", tabindex: "-1" },
        el("code", {}, s.id), s.updated && " · Tạo " + s.created + " · Cập nhật " + s.updated, s.forwarded && " · Chuyển tiếp", image ? " · Ảnh" : " · Chữ",
        el("div", { class: "v21-mode" }, mode,
          a.evidence.includes(s.id) && el("b", {}, " · Trích dẫn"),
          c.counterevidence.includes(s.id) && el("b", {}, " · Phản chứng")),
        el("div", {}, image ? (s.text ? "Bản đọc ảnh · " + s.text : "Chưa có bản đọc ảnh") : s.text));
      sources.set(s.id, { row, image });
      if (!messages.has(s.message)) messages.set(s.message, el("div", {},
        el("h4", {}, "Tin ", s.message, " · ", s.sender, s.reply && " · Trả lời " + s.reply)));
      messages.get(s.message).append(row);
    }
    const sourceData = new Map(c.sources.map(s => [s.id, s]));
    // Readable source names; the raw id stays in the tooltip. Jumping offers a way back.
    function ref(id) {
      const source = sources.get(id);
      check(source);
      return el("button", { type: "button", class: "ref", title: id,
        onclick: event => jumpWithReturn(event.currentTarget, source.row) }, sourceName(id, sourceData.get(id)));
    }
    const refs = ids => ids.length ? ids.map(ref) : "Không có";
    check(c.direct_images.every(id => reviewed.has(id) && sources.get(id)?.image));
    check(a.evidence.every(id => reviewed.has(id)));
    const omitted = c.direct_omitted;
    check(omitted.every(id => sources.get(id)?.image && !direct.has(id)));
    const links = c.links.map(l => el("div", { class: "v3-trace" },
      ref(l.a), " → ", ref(l.b),
      el("div", { class: "muted" }, [l.relation, l.status].filter(Boolean).map(v => relations.get(v) || v).join(" · ")),
      line("Lý do liên hệ", l.reason), line("Nguồn hỗ trợ liên hệ", refs(l.support)),
      l.evidence?.map(item => el("div", {}, ref(item.id), " ", item.cue))));
    const rounds = c.rounds.map((r, i) => {
      check(r.direct_images.every(id => sources.get(id)?.image));
      return el("div", { class: "v3-trace" },
        el("b", {}, "Vòng ", i + 1), line("Mục đích", r.purpose),
        line("Truy vấn trong hội thoại", r.query),
        r.retrieved && line("Bộ nhớ trả về", refs(r.retrieved)),
        r.paths?.map(path => line("Đường truy xuất", refs(path))),
        line("Thành phần đã gửi", refs(r.selected)),
        line("Ảnh gốc đã gửi", refs(r.direct_images)), line("Mô hình ghi nhận", r.observation), r.hypotheses && line("Giả thuyết tại vòng này", list(r.hypotheses)));
    });
    article.append(el("div", { class: "v2-grid" },
      el("section", {}, heading("Nhận định của mô hình"),
        line("Quan sát được báo cáo", a.observation), line("Nguy cơ", a.risk),
        line("Độ chắc chắn và giới hạn", a.confidence), line("Điều chưa biết", a.unknown), line("Căn cứ được trích dẫn", refs(a.evidence)),
        line("Các giả thuyết", list(c.hypotheses)), line("Nguồn phản chứng", refs(c.counterevidence)),
        el("div", { class: "v21-note" }, "Gửi hoặc trích dẫn nguồn chưa chứng minh mô hình hiểu đúng.")),
      // Inputs of the last call are lookup material: folded like the other sections.
      el("section", {}, heading("Đầu vào lượt cuối"), line("Thành phần đã gửi", refs(c.reviewed)),
        line("Ảnh gốc đã gửi", refs(c.direct_images)), line("Ảnh gốc bị bỏ qua", refs(omitted))),
      el("section", {}, heading("Bộ nhớ và truy xuất"),
        line("Thay đổi", list(c.changes)), line("Chọn ban đầu", refs(c.selected)),
        c.extra?.length ? line("Bổ sung đến lượt cuối, gồm cả rà toàn bộ", refs(c.extra)) : null,
        heading("Suy luận · " + rounds.length + " vòng"), rounds.length ? rounds : "Chưa có vòng nào."),
      el("section", {}, heading("Liên hệ · " + links.length),
        el("div", { class: "muted" }, "Liên hệ giúp tìm nguồn. Căn cứ trích dẫn nằm trong phần nhận định."),
        links.length ? links : "Chưa có liên hệ.",
        heading("Nguồn được phép đọc · " + sources.size), [...messages.values()],
        c.revision && line("Mã bản cập nhật", el("code", {}, c.revision)))));
    return foldEvidence(article, true);
  }

  let timer, request, observing = false;
  function stop() {
    clearTimeout(timer);
    request?.abort();
    request = null;
    content.replaceChildren();
    windows.replaceChildren();
    status.replaceChildren();
  }
  async function refresh(entry) {
    const current = request = new AbortController();
    const timeout = setTimeout(() => current.abort(), 5000);
    try {
      const response = await fetch(BASE + "/v3", {
        cache: "no-store", redirect: "error", signal: current.signal,
      });
      if (!response.ok) throw new Error("HTTP " + response.status);
      const { conversations } = await response.json();
      if (request !== current) return;
      check(!current.signal.aborted && Array.isArray(conversations));
      const next = conversations.map(c => conversation(c, entry.groups));
      next.forEach((node, i) => {
        const old = content.children[i];
        if (!old) content.append(node);
        else updateAssessment(old, node);
      });
      while (content.children.length > next.length) content.lastElementChild.remove();
      status.textContent = next.length ? "" : "Chưa có hội thoại.";
    } catch (error) {
      if (request !== current) return;
      observing = false;
      const reason = /^HTTP \d+$/.test(error.message) ? error.message :
        current.signal.aborted ? "quá thời gian chờ" : "lỗi kết nối hoặc dữ liệu không nhất quán";
      stop();
      status.append("Đã ẩn dữ liệu V3 vì " + reason + ". ", el("button", { onclick: () => { observing = true; setup(); } }, "Thử lại V3"));
    } finally {
      clearTimeout(timeout);
      if (request === current) timer = setTimeout(() => refresh(entry), 1500);
    }
  }
  function setup() {
    stop();
    if (document.hidden) return;
    const entry = launcher();
    if (!entry) {
      status.textContent = "V3 chỉ mở cho phiên mới tạo bằng nút Inspector V3 trong thẻ này. Hãy về Lab để tạo phiên.";
      return;
    }
    // GET /v3 may invoke inference. A URL or restored tab alone is never consent.
    function begin() {
      observing = true;
      status.textContent = "Đang kết nối V3…";
      for (const [id, path] of Object.entries(entry.windows)) {
        if (/^\/chat\/[\w-]+$/.test(path)) windows.append(el("button", {
          onclick: () => window.open(path, "chat-" + SID + "-" + id, "width=520,height=820"),
        }, "Nhắn tin · ", id));
      }
      windows.append(el("button", { onclick: () => {
        observing = false;
        setup();
      } }, "Dừng theo dõi"));
      refresh(entry);
    }
    if (observing) return begin();
    status.append(el("button", { class: "primary", onclick: begin }, "Bắt đầu V3 với dữ liệu hư cấu"), " Có thể xử lý trên cloud.");
  }
  async function demo() {
    exit.hidden = true;
    root.classList.add("recording");
    history.scrollRestoration = "manual";
    root.querySelector("h1").textContent = "Inspector V3 · Bản ghi";
    document.getElementById("v2-note").textContent =
      "Dữ liệu hư cấu · Chỉ tìm trong hội thoại. Xem lại không gọi mô hình.";
    try {
      const response = await fetch("/static/v3-example.json", { cache: "no-store" });
      check(response.ok);
      const runs = await response.json();
      status.replaceChildren(el("details", {}, el("summary", {}, "Đối chiếu với ảnh gốc hư cấu"),
        el("img", {src: "/api/v3/example.png", alt: "Hóa đơn hư cấu · 12.000.000 đ · 2929 5858"})));
      const comparison = el("div", { class: "comparison", role: "group", "aria-label": "Đến nhận định từng mô hình" });
      const limit = el("p", { class: "comparison-note" });
      status.before(comparison, limit);
      // The milestone lives in the address (?v3=1&moc=N) so a reload returns to it. Buttons
      // stay enabled with aria-pressed so focus never falls to the page body; a status
      // line names the milestone shown.
      const phases = ["Hóa đơn", "Đề nghị chuyển", "Hủy yêu cầu"];
      const asked = Number(new URLSearchParams(location.search).get("moc"));
      let phase = Number.isInteger(asked) && asked >= 1 && asked <= phases.length ? asked - 1 : 1;
      const current = el("p", { class: "muted", role: "status" });
      windows.after(current);
      function show(save) {
        const focused = windows.contains(document.activeElement) ? [...windows.children].indexOf(document.activeElement) : -1;
        windows.replaceChildren(...phases.map((label, i) =>
          el("button", { type: "button", "aria-pressed": String(phase === i), "aria-current": phase === i ? "step" : null,
            onclick: () => { phase = i; show(true); } }, `${i + 1} · ${label}`)));
        if (focused >= 0) windows.children[focused]?.focus();
        current.textContent = `Đang xem mốc ${phase + 1}/${phases.length} · ${phases[phase]}`;
        const articles = runs.map(run => conversation(run[phase]));
        comparison.replaceChildren(...articles.map((article, i) => {
          const c = runs[i][phase];
          article.tabIndex = -1;
          return el("button", { type: "button", class: c.state === "ready" ? c.assessment.status : c.state,
            onclick: () => {
              article.focus({ preventScroll: true });
              article.scrollIntoView({ block: "start" });
            } },
            el("span", {}, c.model),
            el("strong", {}, article.querySelector(".v2-heading strong").textContent));
        }));
        limit.textContent = runs.every(run => run[phase].state === "ready") ? [
          "Nhãn hư cấu trên hóa đơn không chứng minh có gian lận.",
          "Cùng 12 triệu đồng, khác tài khoản. Omni nhận ra khác biệt. VL lại cho rằng hai số khớp. Một ví dụ chưa cho biết độ chính xác.",
          "Tin đã sửa để hủy yêu cầu. Chưa có căn cứ kết luận người gửi muốn né kiểm tra.",
        ][phase] : "Chưa đủ nhận định để đối chiếu.";
        content.replaceChildren(...articles);
        if (save) {
          const url = new URL(location.href);
          url.searchParams.set("moc", String(phase + 1));
          history.replaceState(history.state, "", url);
        }
      }
      show(false);
    } catch {
      status.textContent = "Không đọc được bản ghi kiểm kỹ thuật.";
    }
  }
  if (location.pathname === "/static/inspect.html") {
    demo();
  } else {
    window.addEventListener("pagehide", () => { observing = false; stop(); });
    window.addEventListener("pageshow", event => { if (event.persisted) setup(); });
    document.addEventListener("visibilitychange", setup);
    setup();
  }
}

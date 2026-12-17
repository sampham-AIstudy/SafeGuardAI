"use strict";

if (observeV2) {
  document.querySelector(".insp").hidden = true;
  document.getElementById("v2").hidden = false;
  document.title = "Inspector V2 · Safeguard Lab";
  const content = document.getElementById("v2-content");
  const statusLine = document.getElementById("v2-status");
  const windows = document.getElementById("v2-windows");
  const labels = new Map([
    ["concern", "Có dấu hiệu đáng ngại"],
    ["uncertain", "Chưa đủ căn cứ"],
    ["clear", "Chưa thấy dấu hiệu đáng ngại"],
  ]);
  const line = (title, value) => el("div", { class: "v2-line" },
    el("b", {}, title), el("div", {}, value || "Không có thông tin"));
  const panel = (title, ...items) => el("section", {}, el("h3", {}, title), items);

  function conversation(c) {
    const a = c.state === "ready" ? c.assessment : null;
    const pending = c.extra.length ? "Đang xét nguồn bổ sung…" :
      c.selected.length ? "Đang đánh giá…" : "Đang xử lý nguồn…";
    const state = new Map([
      ["empty", "Chưa có nguồn được phép đọc"],
      ["pending", pending],
      ["ready", labels.get(a?.status)],
      ["error", "Không thể đánh giá"],
    ]).get(c.state);
    if (!state) throw new Error("Invalid assessment");
    const heading = el("div", { class: "v2-heading" },
      el("h2", {}, convName(c.id)), el("span", { class: "mono" }, c.id),
      labels.has(c.previous_status) && el("span", {}, "Trước đó · ", labels.get(c.previous_status), " →"),
      el("strong", { class: a?.status || c.state }, state));
    const article = el("article", { class: "panel" }, heading);
    if (c.state === "error") article.append(el("p", { role: "alert" }, c.error || "V2 chưa trả về lý do lỗi."));
    if (c.state === "empty") {
      article.append(el("p", {}, "Mở cửa sổ nhắn tin phía trên và gửi chữ hoặc ảnh để bắt đầu."));
      return article;
    }

    const sources = new Map();
    const rows = c.sources.map(s => {
      const row = el("div", { class: "v2-source", tabindex: "-1" },
        el("b", {}, who(s.sender), who(s.sender) === s.sender ? "" : " (" + s.sender + ")"), s.kind === "image" ? " · Bản đọc ảnh" : " · Chữ",
        el("div", { class: "mono" }, s.id, " · Tin ", s.message, s.reply && " · Trả lời " + s.reply),
        el("div", {}, s.text || (s.kind === "image" ? "Chưa có bản đọc ảnh" : "Chưa có nội dung")));
      sources.set(s.id, row);
      return row;
    });
    function ref(id) {
      const row = sources.get(id);
      if (!row) return el("span", { class: "mono" }, id, " (thiếu nguồn)");
      return el("button", { class: "mono", onclick: () => {
        row.focus();
        row.scrollIntoView({ block: "center" });
      } }, id);
    }
    const refs = ids => ids.length ? ids.map(ref) : "Chưa có";
    const edges = c.edges.map(e => el("div", { class: "v2-line" },
      ref(e.a), " ↔ ", ref(e.b), el("div", {}, e.reason)));
    article.append(el("div", { class: "v2-grid" },
      panel("Nhận định", a ? [
        line("Quan sát", a.observation), line("Nguy cơ", a.risk),
        line("Điều chưa biết", a.unknown), line("Căn cứ", refs(a.evidence)),
      ] : "Chưa có nhận định cho dữ liệu hiện tại."),
      panel("Truy xuất", line("Chọn ban đầu", refs(c.selected)),
        line("Truy vấn bổ sung", c.query || "Chưa có"),
        c.query && line("Nguồn tìm thêm", c.extra.length ? refs(c.extra) : "Không có nguồn mới"),
        a && line("Nguồn dùng ở lượt đánh giá cuối", refs(c.reviewed)),
        el("h3", {}, "Liên kết · ", edges.length), edges.length ? edges : "Chưa có liên kết."),
      panel("Nguồn · " + rows.length, rows)));
    return article;
  }

  // Read session metadata once. Never use the platform transcript for V2.
  async function setup() {
    try {
      const { phien, hoi_thoai, dinh_dang } = await api(BASE + "/trang_thai?tu=2147483647", undefined, { retries: 0 });
      if (!dinh_dang.startsWith("lab-messaging/")) {
        statusLine.textContent = "V2 cần phiên nhắn tin hỗ trợ tệp. Hãy tạo phiên mới từ Lab.";
        return;
      }
      data = { phien, hoi_thoai };
      windows.replaceChildren(...phien.nguoi.map(p => el("button", {
        onclick: () => window.open(phien.cua_so[p.id], `chat-${SID}-${p.id}`, "width=520,height=820"),
      }, "Nhắn tin · ", p.ten)));
      document.getElementById("v2-note").textContent =
        `V2 chỉ đọc chữ và ảnh được cấp quyền. Hệ ${phien.he === "v1" ? "V1" : phien.he} xử lý cảnh báo trong cửa sổ chat độc lập với V2.`;
    } catch {
      windows.replaceChildren(el("button", { onclick: setup }, "Tải lại danh sách cửa sổ chat"));
    }
    start();
  }

  let timer, request;
  async function refresh() {
    if (request) return;
    const current = request = new AbortController();
    const timeout = setTimeout(() => current.abort(), 5000);
    try {
      const response = await fetch(BASE + "/v2", { cache: "no-store", signal: current.signal });
      if (!response.ok) throw new Error("HTTP " + response.status);
      const { conversations } = await response.json();
      if (request !== current) return;
      current.signal.throwIfAborted();
      const next = conversations.map(conversation);
      // A revision can progress through multiple stages. Preserve focus on unchanged views.
      next.forEach((node, i) => {
        const old = content.children[i];
        if (!old) content.append(node);
        else if (!old.isEqualNode(node)) old.replaceWith(node);
      });
      while (content.children.length > next.length) content.lastElementChild.remove();
      statusLine.textContent = next.length ? "" : "Chưa có hội thoại.";
    } catch (error) {
      if (request !== current) return;
      content.replaceChildren();
      const reason = /^HTTP \d+$/.test(error.message) ? error.message :
        current.signal.aborted ? "quá thời gian chờ" : "mất kết nối hoặc dữ liệu không hợp lệ";
      statusLine.textContent = `Không tải được V2 (${reason}). Đang thử lại…`;
    } finally {
      clearTimeout(timeout);
      if (request === current) request = null;
    }
  }

  let active = true;
  function start() {
    if (!active || timer) return;
    refresh();
    timer = setInterval(refresh, 1500);
  }
  window.addEventListener("pagehide", () => {
    active = false;
    clearInterval(timer);
    timer = null;
    request?.abort();
    request = null;
    content.replaceChildren();
    statusLine.textContent = "Đang kết nối V2…";
  });
  window.addEventListener("pageshow", event => {
    if (event.persisted) {
      active = true;
      setup();
    }
  });
  setup();
}

"use strict";

// Session list and creation. Creating a session lets the server select the newest Core and opens its Chat.
// No legacy system or Inspector route is offered or called from here.
const homeUi = uiStore("home");
keepOpen(homeUi, "timing", document.getElementById("timing"));

// A normal Lab without Core answers core: {} for each session. Then nothing about Core is shown (#9200, #9293).
function coreLine(s) {
  if (s.phien_cu) return el("div", { class: "core none" }, "Hệ cũ đã tắt · vẫn nhắn tin được");
  if (s.core && !Object.keys(s.core).length) return null;
  if (!s.core) return el("div", { class: "core none" }, "Chưa có lựa chọn Core");
  if (!s.core.dang_chon) return el("div", { class: "core none" }, "Chưa có Core xử lý");
  if (s.core.kha_dung === false && /^thu-[a-z]$/.test(s.core.dang_chon)) return el("div", { class: "core none" }, "Bộ thử đã gỡ · vẫn nhắn tin được");
  if (s.core.kha_dung === false) return el("div", { class: "core off" }, `Core đã chọn: ${s.core.dang_chon} · không khả dụng trong Lab này`);
  return el("div", { class: "core", title: `Mã: ${s.core.dang_chon}` }, "Core xử lý: ", el("b", {}, s.core.ten || s.core.dang_chon));
}

async function loadSessions() {
  const list = document.getElementById("list");
  let sessions;
  try {
    sessions = await api("/api/phien", undefined, { retries: 1 });
  } catch (error) {
    list.replaceChildren(el("li", { class: "empty small" }, error.status === 403
      ? "Cần quyền điều khiển Lab: mở đường dẫn điều khiển in trong cửa sổ máy chủ một lần."
      : `Không tải được danh sách phiên: ${error.message}`));
    document.getElementById("new").querySelector("button[type=submit]").disabled = error.status === 403;
    return;
  }
  if (!sessions.length) { list.replaceChildren(el("li", { class: "empty small" }, "Chưa có phiên nào. Tạo một phiên để bắt đầu.")); return; }
  list.replaceChildren(...sessions.map((s) => {
    const created = new Date(s.tao_luc / 1e6);
    const names = (s.nguoi || []).map((p) => p.ten).join(", ");
    return el("li", {}, el("a", { class: "srow", href: `/lab/${encodeURIComponent(s.id)}` },
      el("b", {}, s.ten || s.id),
      el("time", { class: "when", datetime: created.toISOString(), title: "Lúc tạo" }, created.toLocaleString("vi-VN", { dateStyle: "short", timeStyle: "short" })),
      el("div", { class: "meta" }, `${names} · ${s.so_tin} tin`),
      coreLine(s)));
  }));
}

function kindChanged() {
  const three = document.getElementById("kind").value === "3";
  document.querySelectorAll(".c3").forEach((n) => { n.hidden = !three; });
  document.getElementById("new").elements.ten2.required = three;
}
document.getElementById("kind").addEventListener("change", kindChanged);

let creating = false;
document.getElementById("new").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (creating) return;
  const f = event.target.elements;
  const count = f.kieu.value === "3" ? 3 : 2;
  const body = {
    nguoi: [...Array(count).keys()].map((i) => ({ ten: f[`ten${i}`].value.trim(), bao_ve: f[`bv${i}`].checked, danh_ba: f[`db${i}`].checked })),
    tick_ms: Number(f.tick_ms.value), tre_hien_thi: Number(f.tre.value),
  };
  if (f.ten.value.trim()) body.ten = f.ten.value.trim();
  const button = event.submitter || f[f.length - 1];
  creating = true;
  button.disabled = true;
  button.textContent = "Đang tạo…";
  try {
    const created = await api("/api/phien", body, { retries: 0 });
    location.href = created.lab;
  } catch (error) {
    toast("Không tạo được phiên: " + error.message);
    creating = false;
    button.disabled = false;
    button.textContent = "Tạo và vào Chat";
  }
});

// Processing speed and card delay are settings of a Core: without one the fold stays hidden and the defaults apply.
// The note about choosing a version shows only in technical check mode, which runs labelled test processors.
async function loadMode() {
  try {
    const lab = await api("/api/lab", undefined, { retries: 1 });
    document.getElementById("timing").hidden = !(lab && lab.ds && lab.ds.length);
    const note = document.getElementById("corenote");
    if (lab && lab.che_do_lab === "kiem_thu" && note) note.hidden = false;
  } catch { /* Keep both hidden. */ }
}

kindChanged();
loadSessions();
loadMode();

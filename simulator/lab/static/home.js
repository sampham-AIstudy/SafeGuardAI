"use strict";

// Session list and creation. Creating a session lets the server select the newest Core and opens its Chat.
// No legacy system or Inspector route is offered or called from here.
const homeUi = uiStore("home");
keepOpen(homeUi, "timing", document.getElementById("timing"));

// A normal Lab without Core answers core: {} for each session. Then nothing about Core is shown (#9200, #9293).
function faultLine(s) {
  if (!s.su_co) return null;
  return el("div", { class: "core off" }, s.su_co.doc ? "Không đọc được phiên này vì dữ liệu lưu đã hỏng"
    : s.su_co.lech ? "Dữ liệu phiên đã lệch, đã dừng phân tích · mở phiên để xem"
    : s.su_co.luu === "o_day" ? "Ổ đĩa đầy, chưa lưu thêm được · mở phiên để xem"
    : s.su_co.luu ? "Đang không lưu được phiên này · mở phiên để xem"
    : s.su_co.core ? "Phân tích đang dừng · mở phiên để xem" : "Đồng hồ phiên đã dừng vì lỗi · mở phiên để xem");
}

function coreLine(s) {
  if (s.su_co?.doc) return null;     // Nothing but its name and time could be read.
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
      : [`Không tải được danh sách phiên: ${error.message} `,
        el("button", { type: "button", onclick: loadSessions }, "Tải lại danh sách")]));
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
      s.su_co?.doc ? null : el("div", { class: "meta" }, `${names} · ${s.so_tin} tin` +
        (s.kich_ban ? ` · Diễn từ tệp · bước ${s.kich_ban.buoc}/${s.kich_ban.tong}` : "")),
      coreLine(s), faultLine(s)));
  }));
}

function kindChanged() {
  const three = document.getElementById("kind").value === "3";
  document.querySelectorAll(".c3").forEach((n) => { n.hidden = !three; });
  document.getElementById("new").elements.ten2.required = three;
}
document.getElementById("kind").addEventListener("change", kindChanged);

const createBody = retryBody();
let creating = false;
document.getElementById("new").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (creating) return;
  const f = event.target.elements;
  const count = f.kieu.value === "3" ? 3 : 2;
  const body = {
    nguoi: [...Array(count).keys()].map((i) => ({ ten: f[`ten${i}`].value.trim(), bao_ve: f[`bv${i}`].checked })),
    tick_ms: Number(f.tick_ms.value), tre_hien_thi: Number(f.tre.value),
  };
  if (f.ten.value.trim()) body.ten = f.ten.value.trim();
  const button = event.submitter || f[f.length - 1];
  creating = true;
  button.disabled = true;
  button.textContent = "Đang tạo…";
  try {
    const created = await api("/api/phien", createBody(body), { retries: 0 });
    location.href = created.lab;
  } catch (error) {
    toast(error.name === "NetworkError"
      ? "Mất kết nối với Lab. Chưa rõ phiên đã tạo chưa. Khi có kết nối, giữ nguyên thông tin và bấm Tạo và vào Chat lần nữa."
      : "Không tạo được phiên: " + error.message);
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

// The operator chooses a local file. Only the server validates it, twice, before creating a session.
// The file is sent as it is, so a 200 MiB scenario is never read into the page.
function setupImport() {
  const byId = id => document.getElementById(id);
  const dialog = byId("preview"), picker = byId("scenariofile"), confirm = byId("confirmopen");
  const error = byId("openerror"), summary = byId("summary"), again = byId("chooseagain");
  const date = stamp => stamp.slice(0, 10).split("-").reverse().join("/") + " " + stamp.slice(11, 16);
  // The largest file the server accepts: header, 24 MiB of text and 200 MiB of files.
  const largest = 16 + (24 + 200) * 1024 * 1024;
  let chosen, retryFile, version = 0;
  byId("openfile").onclick = again.onclick = () => picker.click();
  const cancel = byId("cancelopen");
  cancel.onclick = () => { if (!cancel.disabled) dialog.close(); };
  guardScenarioDialog(dialog, cancel.onclick);
  dialog.onclose = () => {
    if (dialog.open) return; // A new file was selected before the old close event arrived.
    version++;
    chosen = retryFile = null;
  };
  picker.onchange = async () => {
    const file = picker.files[0];
    if (!file) return;
    picker.value = "";
    return checkFile(file);
  };
  // A file changed or removed on disk would otherwise look like a lost connection.
  async function readable(file) {
    try {
      await file.slice(0, 1).arrayBuffer();
    } catch {
      throw new Error("Không đọc được tệp. Hãy chọn lại tệp.");
    }
  }
  function describe(data, filename) {
    const people = data.nguoi.map(p => p.ten + (p.bao_ve ? " (cần bảo vệ)" : "")).join(", ");
    const talks = data.so_cuoc > 1 ? " trong " + data.so_cuoc + " cuộc riêng" : "";
    const files = [["anh", "ảnh"], ["tep", "tệp"], ["thoai", "tin thoại"]]
      .filter(([key]) => data.tep?.[key]).map(([key, name]) => data.tep[key] + " " + name).join(" · ");
    const lines = [el("bdi", {}, filename), people, data.so_tin + " tin" + talks + " · " + data.tong + " bước",
      files, date(data.tu) + " đến " + date(data.den) + " (UTC" + data.mui_gio + ")"].filter(Boolean);
    summary.replaceChildren(...lines.flatMap((line, i) => i ? [el("br", {}), line] : [line]));
  }
  // Long enough for a file of nearly 200 MiB to be sent and checked.
  const patience = file => ({ timeout: 20000 + Math.ceil(file.size / 1048576) * 1000 });
  async function checkFile(file) {
    retryFile = null;
    confirm.textContent = "Mở phiên";
    const check = ++version;
    confirm.disabled = true;
    chosen = null;
    error.textContent = "";
    summary.textContent = "Đang kiểm tra tệp…";
    if (!dialog.open) dialog.showModal();
    try {
      if (file.size > largest) throw new Error("Tệp quá lớn. Hãy chọn tệp đã lưu bằng nút Lưu thành tệp.");
      await readable(file);
      const data = await api("/api/kich_ban/kiem", file, patience(file));
      if (check !== version) return;
      const filename = file.name.replace(/[/\\\p{Cc}\p{Bidi_Control}]/gu, "_");
      describe(data, filename);
      chosen = { file, query: new URLSearchParams({ ten_tep: filename, ma_yeu_cau: requestId() }) };
      confirm.disabled = false;
    } catch (e) {
      if (check !== version) return;
      summary.textContent = "Chưa tạo phiên.";
      error.textContent = e.message;
      if (e.name === "NetworkError" || e.name === "TimeoutError" || e.status >= 500) {
        retryFile = file;
        confirm.textContent = "Kiểm tra lại";
        confirm.disabled = false;
      }
    }
  }
  confirm.onclick = async () => {
    if (confirm.disabled) return;
    if (retryFile) return checkFile(retryFile);
    if (!chosen) return;
    const { file, query } = chosen;
    error.textContent = "";
    confirm.disabled = again.disabled = cancel.disabled = true;
    confirm.textContent = "Đang mở…";
    try {
      await readable(file);
      location.href = (await api("/api/kich_ban/mo?" + query, file, patience(file))).lab;
    } catch (e) {
      // The server may have opened it without the answer arriving. The same request never makes a second session.
      error.textContent = e.message + (e.name === "NetworkError" || e.name === "TimeoutError"
        ? " Chưa rõ phiên đã mở chưa. Bấm Mở phiên lần nữa, Lab không tạo phiên trùng." : "");
      confirm.textContent = "Mở phiên";
      confirm.disabled = again.disabled = cancel.disabled = false;
    }
  };
}
setupImport();

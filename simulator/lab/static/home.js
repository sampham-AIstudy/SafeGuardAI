"use strict";

async function loadSystems() {
  const systems = await api("/api/he");
  const select = document.getElementById("systems");
  const names = { v1: "V1 (mặc định)", im_lang: "im_lang (đối chứng luôn im lặng)", tu_khoa: "tu_khoa (đối chứng từ khóa)" };
  for (const name of systems) select.append(el("option", { value: name, selected: name === "v1" }, names[name] || name));
}

// Each past session is one quiet row: name and date. Entries and settings open on demand.
const KIND = {
  "lab-messaging/3": ["3 người · 2 hội thoại", "Ba danh tính, hai hội thoại, chuyển tiếp tin"],
  "lab-messaging/2": ["2 người · 1 hội thoại", "Nhiều tệp, âm thanh/video, tin thoại, trả lời, biên nhận"],
  "lab-messaging/1": ["2 người · một tệp mỗi tin", "Chưa có trả lời và biên nhận"],
};
const homeUi = uiStore("home");
// The new-session form and its folds reopen after a reload in this tab.
document.querySelectorAll("#create, #create details, details.hint").forEach((d, i) => {
  keepOpen(homeUi, "page:" + (d.id || i + ":" + (d.querySelector("summary")?.textContent.trim() || "")), d);
});

async function loadSessions() {
  const list = document.getElementById("list");
  const sessions = await api("/api/phien");
  list.replaceChildren();
  if (!sessions.length) {
    list.append(el("div", { class: "session-item empty" }, "Chưa có phiên nào."));
    return;
  }
  const open = new Set(homeUi.get("open", []));
  for (const s of sessions) {
    const created = new Date(s.tao_luc / 1e6);
    const [kind, kindNote] = KIND[s.dinh_dang] || ["Phiên cũ · chỉ chữ", "Phiên tạo trước D38: mở và phát lại được, chỉ có tin chữ"];
    const item = el("details", { class: "session-item", dataset: { id: s.id } },
      el("summary", {}, el("b", {}, s.ten),
        el("time", { class: "muted small", datetime: created.toISOString() }, created.toLocaleString("vi-VN", { dateStyle: "short", timeStyle: "short" }))),
      el("div", { class: "links" },
        s.dinh_dang?.startsWith("lab-messaging/") ? el("a", { href: `/inspect/${s.id}?v2=1` }, "Inspector V2") : null,
        el("a", { href: `/inspect/${s.id}` }, "Inspector gốc")),
      el("div", { class: "small muted" }, el("span", { title: kindNote }, kind),
        ` · ${s.so_tin} tin · hệ ${s.he}`, s.so_phat_lai ? ` · ${s.so_phat_lai} lượt phát lại` : ""),
      el("div", { class: "small muted" }, `Nhịp ${s.nhip} · ${s.tick_ms} ms/nhịp`));
    item.open = open.has(s.id);
    item.addEventListener("toggle", () => {
      const now = new Set(homeUi.get("open", []));
      if (item.open) now.add(s.id); else now.delete(s.id);
      homeUi.set("open", [...now]);
    });
    list.append(item);
  }
}

function kindChanged() {
  const three = document.getElementById("kind").value === "lab-messaging/3";
  const f = document.getElementById("new").elements;
  document.getElementById("person2").hidden = !three;
  f.ten2.required = three;
  document.getElementById("kind-note").hidden = !three;
  document.getElementById("label0").textContent = three ? "Danh tính A · có trong cả hai hội thoại" : "Danh tính thứ nhất";
  document.getElementById("label1").textContent = three ? "Danh tính B · nhắn với A" : "Danh tính thứ hai";
  for (const span of document.querySelectorAll(".contacts")) span.textContent = three ? "Đã lưu những người cùng hội thoại trong danh bạ" : "Đã lưu người kia trong danh bạ";
}
document.getElementById("kind").addEventListener("change", kindChanged);

// V3 is opt-in for a new session only. Keep the existing default submit button first.
async function offerV3() {
  try {
    const response = await fetch("/api/v3/status", { cache: "no-store", redirect: "error" });
    if (!response.ok) return;
    const { enabled, model } = await response.json();
    if (enabled !== true || typeof model !== "string" || !model.trim()) return;
    const entry = el("div", { class: "v3-entry" },
      el("b", {}, "V3 · ", model),
      el("a", { href: "/static/inspect.html?v3=1" }, "Xem ba mốc kiểm V3"),
      el("div", { class: "small muted" }, "Chỉ dùng dữ liệu hư cấu. Nội dung có thể được xử lý trên cloud."),
      el("button", { type: "submit", value: "v3" }, "Tạo phiên mới và mở Inspector V3"));
    document.querySelector('#new button:last-of-type').after(entry);
  } catch {
    // A Lab without V3 still offers the original modes.
  }
}
offerV3();

document.getElementById("new").addEventListener("submit", async (event) => {
  event.preventDefault();
  const f = event.target.elements;
  const kind = f.kieu.value;
  const count = kind === "lab-messaging/3" ? 3 : 2;
  const v2 = event.submitter?.value === "v2";
  const body = {
    nguoi: [...Array(count).keys()].map((i) => ({ ten: f[`ten${i}`].value, bao_ve: f[`bv${i}`].checked, danh_ba: f[`db${i}`].checked })),
    he: f.he.value || "v1", tick_ms: Number(f.tick_ms.value), tre_hien_thi: Number(f.tre.value),
    dinh_dang: kind,   // The normal launcher requests phase 3 or 2 while the API preserves compatibility.
  };
  try {
    if (event.submitter?.value === "v3") body.inspector_v3 = true;
    const created = await api("/api/phien", body, { retries: 0 });
    if (event.submitter?.value === "v3") {
      try {
        // Keep only launcher metadata in this tab. Never fetch the pre-gate transcript.
        sessionStorage.setItem("lab-v3", JSON.stringify({
          id: created.id, windows: created.cua_so, groups: created.hoi_thoai,
        }));
      } catch {
        toast("Đã tạo phiên nhưng không mở được V3. Hãy bật lưu trữ trong thẻ này.");
        return;
      }
      location.href = created.inspector + "?v3=1";
    } else {
      location.href = created.inspector + (v2 ? "?v2=1" : "");
    }
  } catch (error) {
    toast("Không tạo được phiên: " + error.message);
  }
});

kindChanged();
loadSystems();
loadSessions();

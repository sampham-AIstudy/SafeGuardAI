"use strict";

async function loadSystems() {
  const systems = await api("/api/he");
  const select = document.getElementById("systems");
  const names = { v1: "v1 (Safeguard hiện tại)", im_lang: "im_lang (đối chứng luôn im lặng)", tu_khoa: "tu_khoa (đối chứng từ khóa)" };
  for (const name of systems) select.append(el("option", { value: name, selected: name === "v1" }, names[name] || name));
}

async function loadSessions() {
  const list = document.getElementById("list");
  const sessions = await api("/api/phien");
  list.replaceChildren();
  if (!sessions.length) {
    list.append(el("div", { class: "session-item empty" }, "Chưa có phiên nào."));
    return;
  }
  for (const s of sessions) {
    const created = new Date(s.tao_luc / 1e6).toLocaleString("vi-VN");
    list.append(el("div", { class: "session-item" },
      el("div", {},
        el("b", {}, s.ten), " ", el("span", { class: "badge blue" }, s.he),
        s.dinh_dang === "lab-messaging/1" ? null : [" ", el("span", { class: "badge", title: "Phiên tạo trước D38: mở và phát lại được, chỉ có tin chữ" }, "phiên cũ · chỉ chữ")],
        el("div", { class: "small muted" },
          `${created} · ${s.so_tin} tin · nhịp ${s.nhip} · ${s.tick_ms} ms/nhịp` + (s.so_phat_lai ? ` · ${s.so_phat_lai} lượt phát lại` : ""))),
      el("div", { class: "links" }, el("a", { href: `/inspect/${s.id}` }, "Mở Inspector →"))));
  }
}

document.getElementById("new").addEventListener("submit", async (event) => {
  event.preventDefault();
  const f = event.target.elements;
  const body = {
    nguoi: [0, 1].map((i) => ({ ten: f[`ten${i}`].value, bao_ve: f[`bv${i}`].checked, danh_ba: f[`db${i}`].checked })),
    he: f.he.value, tick_ms: Number(f.tick_ms.value), tre_hien_thi: Number(f.tre.value),
  };
  try {
    const created = await api("/api/phien", body, { retries: 0 });
    location.href = created.inspector;
  } catch (error) {
    toast("Không tạo được phiên: " + error.message);
  }
});

loadSystems();
loadSessions();

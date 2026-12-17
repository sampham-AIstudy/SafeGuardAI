"use strict";

async function loadSystems() {
  const systems = await api("/api/he");
  const select = document.getElementById("systems");
  const names = { v1: "V1 (mặc định)", im_lang: "im_lang (đối chứng luôn im lặng)", tu_khoa: "tu_khoa (đối chứng từ khóa)" };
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
        s.dinh_dang === "lab-messaging/3" ? [" ", el("span", { class: "badge green", title: "lab-messaging/3: ba danh tính, hai hội thoại, chuyển tiếp tin" }, "đợt 3 · 3 người")]
          : s.dinh_dang === "lab-messaging/2" ? [" ", el("span", { class: "badge green", title: "lab-messaging/2: nhiều tệp, âm thanh/video, tin thoại, trả lời, biên nhận" }, "đợt 2")]
          : s.dinh_dang === "lab-messaging/1" ? [" ", el("span", { class: "badge", title: "lab-messaging/1: một tệp mỗi tin, chưa có trả lời và biên nhận" }, "đợt 1")]
            : [" ", el("span", { class: "badge", title: "Phiên tạo trước D38: mở và phát lại được, chỉ có tin chữ" }, "phiên cũ · chỉ chữ")],
        el("div", { class: "small muted" },
          `${created} · ${s.so_tin} tin · nhịp ${s.nhip} · ${s.tick_ms} ms/nhịp` + (s.so_phat_lai ? ` · ${s.so_phat_lai} lượt phát lại` : ""))),
      el("div", { class: "links" }, s.dinh_dang?.startsWith("lab-messaging/") ? el("a", { href: `/inspect/${s.id}?v2=1` }, "Inspector V2") : null,
        el("a", { href: `/inspect/${s.id}` }, "Inspector gốc"))));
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
    const created = await api("/api/phien", body, { retries: 0 });
    location.href = created.inspector + (v2 ? "?v2=1" : "");
  } catch (error) {
    toast("Không tạo được phiên: " + error.message);
  }
});

kindChanged();
loadSystems();
loadSessions();

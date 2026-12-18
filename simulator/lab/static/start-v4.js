"use strict";

(async () => {
  const button = document.querySelector("#start4");
  const note = document.querySelector("#mode4");
  try {
    const status = await api("/api/v4/status");
    if (!status.enabled || !["live", "replay"].includes(status.inference)) {
      note.textContent = "Chưa bật V4 cho phiên mới. Có thể xem bản ghi.";
      return;
    }
    note.textContent = (status.inference === "live" ? "Suy luận cục bộ" : "Phát lại phản hồi") +
      " · " + status.model + " · Chỉ dùng chữ và ảnh hư cấu.";
    button.hidden = false;
    button.onclick = async () => {
      const form = document.querySelector("#new");
      if (!form.reportValidity()) return;
      const f = form.elements;
      const count = f.kieu.value === "lab-messaging/3" ? 3 : 2;
      button.disabled = true;
      try {
        const created = await api("/api/phien", {
          inspector_v4: true, dinh_dang: f.kieu.value, he: f.he.value || "v1",
          tick_ms: Number(f.tick_ms.value), tre_hien_thi: Number(f.tre.value),
          nguoi: Array.from({length: count}, (_, i) => ({
            ten: f["ten"+i].value, bao_ve: f["bv"+i].checked, danh_ba: f["db"+i].checked,
          })),
        }, {retries: 0});
        try {
          sessionStorage.setItem("v4-" + created.id, JSON.stringify(created.cua_so));
        } catch {
          note.textContent = "Đã tạo phiên. Không lưu được lối vào chat trong thẻ này. Bật lưu trữ rồi tạo phiên mới.";
          return;
        }
        location.assign("/static/v4.html?session=" + encodeURIComponent(created.id));
      } catch (e) {
        note.textContent = "Không mở được phiên. Kiểm tra danh sách phiên trước khi thử lại. " + e.message;
        button.disabled = false;
      }
    };
  } catch {
    note.textContent = "Không đọc được cấu hình V4. Tải lại để kiểm tra.";
  }
})();

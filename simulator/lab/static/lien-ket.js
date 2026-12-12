// Trang đích mô phỏng: chỉ hiện địa chỉ dưới dạng chữ; không tạo liên kết, không tải gì từ địa chỉ đó.
"use strict";
(function () {
  const url = new URLSearchParams(location.search).get("u") || "";
  document.getElementById("url").textContent = url || "(trống)";
  document.getElementById("host").textContent = (url && ChatCore.linkHost(url)) || "(không đọc được)";
})();

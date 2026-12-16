// Show the simulated destination address as plain text without a live link.
"use strict";
(function () {
  const url = new URLSearchParams(location.search).get("u") || "";
  document.getElementById("url").textContent = url || "(trống)";
  document.getElementById("host").textContent = (url && ChatCore.linkHost(url)) || "(không đọc được)";
})();

"use strict";
// Old /inspect/<id> links open the session page with its Inspector. Nothing here calls a legacy route.
(() => {
  const parts = location.pathname.split("/").filter(Boolean);
  const target = parts[0] === "inspect" && parts[1] ? `/lab/${encodeURIComponent(decodeURIComponent(parts[1]))}?i=1` : "/";
  document.getElementById("go").href = target;
  location.replace(target);
})();

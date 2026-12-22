"use strict";

// Decorative paths. Accessible names belong to the surrounding controls.
(() => {
  const paths = {
    shield: "M12 3 4 6v5q0 6 8 10 8-4 8-10V6Z M9 12l2 2 4-5",
    lock: "M5 10h14v11H5z M8 10V7a4 4 0 0 1 8 0v3 M12 14v3",
    unlock: "M5 10h14v11H5z M8 10V7a4 4 0 0 1 8 0 M12 14v3",
    file: "M6 3h8l5 5v13H6z M14 3v6h5 M9 13h6m-6 4h4",
    image: "M3 4h18v16H3z M3 17l5-5 4 4 4-5 5 6 M9 8h.1",
    mic: "M9 6a3 3 0 1 1 6 0v6a3 3 0 1 1-6 0z M5 11a7 7 0 0 0 14 0 M12 18v3",
    send: "M5 11l7-7 7 7M12 4v16",
    attach: "M21.5 11 12.5 20a6 6 0 0 1-8-9l8-8a4 4 0 0 1 6 6l-8 8a2 2 0 0 1-3-3l8-8",
    reply: "M10 5 3 11l7 6v-4q8 0 11 6-1-10-11-10z",
    forward: "m14 5 7 6-7 6v-4q-8 0-11 6 1-10 11-10z",
    edit: "m4 15 12-12 5 5-12 12-6 1z M13 6l5 5",
    trash: "M4 6h16M9 6V3h6v3M6 6l1 15h10l1-15M10 10v7m4-7v7",
    more: "M4 12h.1m7.9 0h.1m7.9 0h.1",
    check: "m5 12 5 5L20 6",
    doubleCheck: "m2 12 5 5L17 6m-6 9 2 2L23 6",
    eye: "M2 12q10-15 20 0-10 15-20 0z M9 12a3 3 0 1 0 6 0 3 3 0 1 0-6 0",
    close: "m6 6 12 12m0-12L6 18",
    alert: "M12 3 2 20h20z M12 9v4m0 3v.2",
    help: "M3 12a9 9 0 1 1 18 0 9 9 0 1 1-18 0 M9 9a3 3 0 1 1 5 2l-2 2v.5m0 3v.2",
    question: "M8.5 9a3.5 3.5 0 1 1 5.6 2.8L12 13.5v1m0 3.4v.2",
    info: "M3 12a9 9 0 1 1 18 0 9 9 0 1 1-18 0 M12 11v5m0-9v.3",
    clock: "M3 12a9 9 0 1 1 18 0 9 9 0 1 1-18 0 M12 7v5l4 2",
    chat: "M4 4h16v13H9l-5 4z M8 9h8m-8 4h5",
    back: "M20 12H4m7-7-7 7 7 7",
    next: "M4 12h16m-7-7 7 7-7 7",
    down: "m6 9 6 6 6-6",
    up: "m6 15 6-6 6 6",
    settings: "M3 8h4m4 0h10M3 16h10m4 0h4M7 8a2 2 0 1 0 4 0 2 2 0 1 0-4 0m6 8a2 2 0 1 0 4 0 2 2 0 1 0-4 0",
    filter: "M3 6h18M6 12h12m-9 6h6",
    play: "M6 4v16l14-8z",
    download: "M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4",
    copy: "M9 8h11v13H9z M5 16H4V3h11v1",
    plus: "M5 12h14M12 5v14",
    user: "M8 7a4 4 0 1 1 8 0 4 4 0 1 1-8 0M4 21q0-7 8-7t8 7",
    link: "m9 15 6-6m-4-2 2-2a4.25 4.25 0 1 1 6 6l-2 2M7 11l-2 2a4.25 4.25 0 0 0 6 6l2-2",
    pause: "M8 5v14m8-14v14",
    stop: "M5 5h14v14H5z",
    search: "M3 10a7 7 0 1 1 14 0 7 7 0 1 1-14 0M15 15l6 6",
    layers: "m12 3 10 5-10 5L2 8zM2 12l10 5 10-5M2 16l10 5 10-5",
    review: "M12 3 22 21H2z",   // Filled, see .glyph.rv: the page font holds no triangle, so a typed one came from another font.
    activity: "M2 12h5l3-8 4 16 3-8h5",
  };
  window.sgIcon = name => {
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    const path = document.createElementNS(ns, "path");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("aria-hidden", "true");
    svg.setAttribute("class", name === "review" ? "glyph rv" : "glyph");
    path.setAttribute("d", paths[name] || paths.info);
    if (name === "more") path.setAttribute("stroke-width", "3");
    svg.append(path);
    return svg;
  };
  document.querySelectorAll("[data-icon]").forEach(slot => slot.replaceWith(window.sgIcon(slot.dataset.icon)));
})();

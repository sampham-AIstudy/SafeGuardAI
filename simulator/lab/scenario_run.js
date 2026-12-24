// Execute the page handlers with small stand-ins for the DOM, API and timers.
"use strict";
const assert = require("node:assert/strict");
const vm = require("node:vm");
const source = name => require("node:fs").readFileSync(require.resolve("./static/" + name), "utf8");

module.exports = async function scenarioChecks() {
  const html = source("lab.html");
  assert.match(html, /id="demo-note">Chưa có Core phân tích\./);
  assert.ok(html.indexOf('id="reveal"') < html.indexOf('id="position"'));
  assert.match(html, /Tin đã sửa được lưu theo lời sau cùng\. Lần sửa không được diễn lại\./);
  const ids = new Map(), labels = new Map(), timers = [], calls = [], jumps = [];
  function el(tag, attrs = {}, ...children) {
    const node = {
      tag, ...attrs, children, style: {}, value: attrs.value || "", childNodes: [],
      setAttribute(k, v) { this[k] = v; },
      addEventListener() {}, removeAttribute() {}, getBoundingClientRect: () => ({ top: 0 }),
      append(child) { children.push(child); }, replaceChildren(...items) { this.children = items; },
      click() {}, showModal() { this.open = true; }, close() { this.open = false; },
    };
    if (attrs["aria-label"]) labels.set(attrs["aria-label"], node);
    return node;
  }
  function get(id) {
    if (!ids.has(id)) ids.set(id, el("div"));
    return ids.get(id);
  }
  const doc = require("./fixtures/hoi-thoai-mau.json");
  const env = vm.createContext({
    document: { getElementById: get, querySelector: get, activeElement: { closest: () => null }, addEventListener() {} },
    el, TextEncoder, LabCore: require("./static/lab-core.js"), setTimeout: fn => timers.push(fn),
    window: { confirm: () => false, addEventListener() {} },
    api: async (path, body) => {
      if (path.endsWith("/luu")) return doc;
      calls.push(body.buoc);
      return { buoc: body.buoc + 1, tong: 6, tin: "m1", thu_hoi: false };
    },
  });
  let escape;
  const shared = vm.createContext({ document: { addEventListener(type, fn) {
    if (type === "keydown") escape = fn;
  } } });
  vm.runInContext(source("common.js"), shared);
  // Exercise the real transport, including failures before and after the response headers.
  shared.setTimeout = fn => fn();
  shared.fetch = async () => { throw new TypeError("Failed to fetch"); };
  await assert.rejects(shared.api("/api/phien"), /Mất kết nối/);
  shared.fetch = async () => ({ ok: true, json: async () => { throw new TypeError("network"); } });
  await assert.rejects(shared.api("/api/phien"), /Mất kết nối/);
  shared.fetch = async () => ({ ok: true, json: async () => { throw new SyntaxError("bad JSON"); } });
  await assert.rejects(shared.api("/api/phien"), /phản hồi/);
  env.guardScenarioDialog = shared.guardScenarioDialog;
  vm.runInContext(source("scenario.js"), env);
  env.setupScenario("demo", { phien: { ten: "Demo" }, core: {}, kich_ban: { buoc: 0, tong: 6 } }, (...args) => jumps.push(args));
  assert.equal(get("demo-note").hidden, false);
  const next = get("nextstep");
  const click = detail => next.onclick({ detail, currentTarget: next });
  await Promise.all([click(1), click(1)]);
  await click(0);
  timers.shift()();
  await click(2);
  assert.deepEqual(calls, [0]);
  assert.deepEqual(jumps, [["m1", false]]);
  assert.equal(env.scenarioFilename("Mây / Bút"), "Mây _ Bút.json");
  assert.equal(env.scenarioFilename("CON"), "_CON.json");
  assert.equal(env.scenarioFilename(".."), "hoi-thoai.json");
  assert.equal(env.scenarioFilename("Chào\u202e?.JSON"), "Chào__.json");
  assert.ok(Buffer.byteLength(env.scenarioFilename("🌙".repeat(80))) <= 255);
  const fakeApi = env.api;
  env.api = shared.api;
  shared.fetch = async () => { throw new TypeError("Failed to fetch"); };
  await get("savefile").onclick();
  assert.match(get("saveerror").textContent, /Mất kết nối/);
  assert.equal(get("download").textContent, "Thử lại");
  env.api = fakeApi;
  await get("download").onclick();
  assert.equal(get("download").textContent, "Lưu");
  const rows = get("times").children;
  assert.equal(rows[1].children[0].children[0], "2. Mây trả lời tin 1");
  assert.equal(rows[4].children[0].children[0], "5. Bút thu hồi tin 4");
  const change = (index, label, value) => {
    const target = labels.get(label + " bước " + index);
    target.value = value;
    get("times").children[index - 1].children.find(n => n?.class === "controls").oninput({ target });
  };
  const result = index => rows[index - 1].children.at(-1).textContent;
  change(2, "Giờ", "09:12");
  let pinnedPrompt = false;
  env.window.confirm = () => { pinnedPrompt = true; return false; };
  get("cancelsave").onclick();
  assert.ok(pinnedPrompt && get("schedule").open);
  change(2, "Giờ", "");
  change(2, "Khoảng cách", "5");
  assert.match(result(2), /09:15/);
  assert.match(result(3), /08\/01\/2026 · 20:05/);
  change(3, "Đơn vị", "1440");
  change(3, "Giờ", "20:05");
  assert.match(result(3), /Thứ Năm, 08\/01\/2026 · 20:05 · 3 ngày sau bước trước$/);
  assert.equal(env.gapText("2026-01-05T23:50", "2026-01-06T00:10"), "Hôm sau");
  assert.equal(env.gapText("2026-01-05T22:12", "2026-01-08T20:05"), "3 ngày sau bước trước");
  assert.match(result(5), /20:07/);
  change(1, "Ngày", "5/1/2026");
  change(1, "Giờ", "9:10");
  assert.match(result(1), /05\/01\/2026 · 09:10/);
  change(3, "Giờ", "19:30");
  change(2, "Khoảng cách", "7");
  assert.match(result(2), /09:17/);
  assert.equal(labels.get("Giờ bước 3").value, "19:30");
  assert.match(result(3), /08\/01\/2026 · 19:30/);
  assert.match(result(4), /19:31/);
  change(1, "Ngày", "6/1/2026");
  assert.match(result(3), /09\/01\/2026 · 19:30/);
  change(4, "Giờ", "6:20");
  assert.match(result(4), /Sớm hơn bước trước 13 giờ 10 phút/);
  assert.match(result(5), /06:21/);
  change(3, "Giờ", "20:05");
  assert.match(result(4), /06:20/);
  change(4, "Giờ", "");
  assert.match(result(4), /20:06/);
  change(4, "Đơn vị", "60");
  assert.match(result(4), /21:05/);
  get("schedule").oncancel({ preventDefault() {} });
  assert.ok(get("schedule").open);
  change(1, "Ngày", "31/02/2026");
  assert.match(result(1), /Ví dụ 05\/01\/2026 và 09:10\./);
  change(1, "Ngày", "5/1/2026");
  change(1, "Giờ", "24:00");
  assert.match(result(1), /Ví dụ/);
  change(1, "Giờ", "9:10");
  let prompts = 0;
  env.window.confirm = () => { prompts++; return false; };
  for (let i = 0; i < 5; i++) {
    let prevented = false;
    escape({ key: "Escape", preventDefault() { prevented = true; } });
    assert.ok(prevented && get("schedule").open);
    assert.equal(prompts, i + 1);
  }
  get("schedule").oncancel({ preventDefault() {} });
  assert.ok(get("schedule").open);
  env.window.confirm = () => true;
  escape({ key: "Escape", preventDefault() {} });
  assert.ok(!get("schedule").open);

  // Exercise the save path, including the actual lifetime passed to the toast timer.
  let duration;
  Object.assign(shared, { el, setTimeout: (fn, ms) => { if (ms < 2000) fn(); else duration = ms; } });
  shared.document.getElementById = get;
  Object.assign(env, { toast: shared.toast, Blob, URL: { createObjectURL: () => "blob:test" } });
  await get("savefile").onclick();
  const posts = [];
  env.api = shared.api;
  let failure = "offline";
  shared.fetch = async (_, init) => {
    posts.push(JSON.parse(init.body).gio);
    if (failure === "offline") throw new TypeError("Failed to fetch");
    if (failure) return { ok: false, status: 400, json: async () => ({ loi: failure }) };
    return { ok: true, json: async () => doc };
  };
  change(1, "Ngày", "31/2/2026");
  await get("download").onclick();
  assert.match(get("saveerror").textContent, /bước 1/);
  assert.ok(get("schedule").open && !posts.length);
  change(1, "Ngày", "6/1/2026");
  await get("download").onclick();
  assert.match(get("saveerror").textContent, /kết nối/);
  assert.ok(get("schedule").open && !get("download").disabled);
  assert.equal(posts[0][0], "2026-01-06T09:10");
  failure = "Bước 2 sớm hơn bước 1.";
  const before = posts.length;
  await get("download").onclick();
  assert.equal(posts.length, before + 1);
  assert.equal(get("saveerror").textContent, failure);
  assert.ok(get("schedule").open);
  failure = null;
  const saving = get("download").onclick();
  assert.ok(posts.every(p => JSON.stringify(p) === JSON.stringify(posts[0])));
  escape({ key: "Escape", preventDefault() {} });
  assert.ok(get("schedule").open);
  await saving;
  assert.ok(!get("schedule").open);
  assert.equal(duration, 10000);

  // Press Escape while the file import is in flight and again after a failed request.
  let serial = 0;
  shared.crypto = { randomUUID: () => String(++serial) };
  let failOpen, create;
  get("new").addEventListener = (type, fn) => { if (type === "submit") create = fn; };
  const home = vm.createContext({
    el, TextDecoder, location: {}, guardScenarioDialog: shared.guardScenarioDialog,
    document: { getElementById: get, querySelectorAll: () => [] },
    keepOpen() {}, uiStore() {}, requestId: () => "demo", toast() {}, retryBody: shared.retryBody,
    api: async path => {
      if (path.endsWith("/mo")) return new Promise((_, reject) => { failOpen = reject; });
      if (path.endsWith("/kiem")) return { nguoi: doc.nguoi, tu: doc.su_kien[0].luc, den: doc.su_kien.at(-1).luc };
      return [];
    },
  });
  get("new").elements = { ten2: {} };
  vm.runInContext(source("home.js"), home);
  const requests = [];
  const originalApi = home.api;
  home.api = async (_, body) => { requests.push(body.ma_yeu_cau); throw new TypeError("offline"); };
  const field = value => ({ value });
  const elements = { kieu: field("2"), ten: field(""), ten0: field("A"), ten1: field("B"),
    bv0: { checked: true }, bv1: { checked: false }, tick_ms: field("500"), tre: field("1") };
  const submit = () => create({ preventDefault() {}, target: { elements }, submitter: {} });
  await submit();
  await submit();
  elements.ten.value = "Khác";
  await submit();
  assert.ok(requests[0] && requests[0] === requests[1] && requests[1] !== requests[2]);
  home.api = originalApi;
  get("scenariofile").files = [{ name: "bad.json", arrayBuffer: () => Buffer.from([255]) }];
  await get("scenariofile").onchange();
  assert.match(get("openerror").textContent, /Hãy chọn tệp đã lưu bằng nút Lưu thành tệp\./);
  escape({ key: "Escape", preventDefault() {} });
  assert.ok(!get("preview").open);
  get("scenariofile").files = [{ name: "demo.json", arrayBuffer: () => Buffer.from(JSON.stringify(doc)) }];
  home.api = shared.api;
  shared.fetch = async () => { throw new TypeError("Failed to fetch"); };
  await get("scenariofile").onchange();
  assert.equal(get("confirmopen").textContent, "Kiểm tra lại");
  home.api = originalApi;
  await get("confirmopen").onclick();
  assert.equal(get("confirmopen").textContent, "Mở phiên");
  get("preview").onclose(); // The previous dialog's close arrives after the new file is ready.
  const opening = get("confirmopen").onclick();
  assert.equal(typeof failOpen, "function");
  for (let i = 0; i < 5; i++) {
    escape({ key: "Escape", preventDefault() {} });
    assert.ok(get("preview").open);
  }
  failOpen(new Error("offline"));
  await opening;
  escape({ key: "Escape", preventDefault() {} });
  assert.ok(!get("preview").open);

  // Midnight must not turn a short interval into a fixed clock. Include 24 h and 26 h.
  const story = times => env.scheduleRows({ nguoi: doc.nguoi, su_kien: times.map((luc, i) =>
    ({ tin: "m" + (i + 1), tu: "A", luc })) });
  const nearDay = story(["2026-01-05T23:00", "2026-01-06T01:00", "2026-01-07T00:59"]);
  assert.equal(labels.get("Đơn vị bước 2").value, "60");
  assert.equal(labels.get("Khoảng cách bước 3").value, "1439");
  change(1, "Giờ", "9:00");
  assert.equal(nearDay.read()[2], "2026-01-06T10:59");
  const stamps = ["05T21:03", "05T21:06", "05T23:50", "06T00:10", "07T00:10", "08T02:10"]
    .map(t => "2026-01-" + t);
  const night = story(stamps);
  assert.deepEqual([...night.read()], stamps);
  assert.equal(labels.get("Giờ bước 4").value, "");
  assert.equal(labels.get("Khoảng cách bước 4").value, "20");
  assert.equal(labels.get("Đơn vị bước 5").value, "1440");
  assert.equal(labels.get("Giờ bước 5").value, "");
  assert.equal(labels.get("Giờ bước 6").value, "02:10");
  change(1, "Giờ", "9:00");
  assert.deepEqual([...night.read()].slice(2), ["2026-01-05T11:47", "2026-01-05T12:07",
    "2026-01-06T12:07", "2026-01-07T02:10"]);
  change(1, "Giờ", "21:30");
  assert.equal(night.read()[3], "2026-01-06T00:37");
  change(1, "Giờ", "21:03");
  change(2, "Khoảng cách", "30");
  assert.equal(night.read()[3], "2026-01-06T00:37");
  const reopened = story(night.read());
  change(2, "Khoảng cách", "3");
  assert.equal(reopened.read()[3], "2026-01-06T00:10");
  change(4, "Giờ", "00:15");
  change(1, "Giờ", "21:05");
  assert.equal(reopened.read()[3], "2026-01-06T00:15");

  const example = { nguoi: doc.nguoi, su_kien: ["18:10:50.123456", "18:11:05"].map((time, i) =>
    ({ tin: "m" + (i + 1), tu: "A", luc: "2026-01-05T" + time })) };
  const editor = env.scheduleRows(example);
  assert.equal(editor.read()[1], example.su_kien[1].luc);
  const minutes = labels.get("Khoảng cách bước 2");
  minutes.value = "0";
  get("times").children[1].children.find(n => n?.class === "controls").oninput({ target: minutes });
  assert.equal(editor.read()[1], example.su_kien[0].luc);
  assert.ok(editor.dirty());

  // Load the actual Chat renderer. Leave polling idle and skip media, cards and layout.
  const noop = () => {};
  let receive;
  env.window.parent = { postMessage: noop };
  env.window.addEventListener = (type, fn) => { if (type === "message") receive = fn; };
  env.document.documentElement = { classList: { add: noop } };
  Object.assign(env, {
    crypto, URLSearchParams, location: { pathname: "/chat/test", hash: "", search: "?nhung=1", origin: "test" }, uiStore: noop,
    ChatCore: { sendTarget: () => true, freshAnswer: () => true, unreadCount: () => 0 }, setInterval: noop, api: () => new Promise(noop), icon: noop,
  });
  vm.runInContext(source("chat.js"), env);
  for (const name of ["renderProtection", "renderAttachment", "renderReplyBar", "renderGuard", "renderConversations",
    "noteScroll", "labMarks", "bubbleBody", "receiptNode", "placeMenu", "renderPill", "observeRows", "toEnd"]) env[name] = noop;
  env.messages = ["2026-01-05T23:50", "2026-01-06T00:10", "2026-01-09T09:00"].map((luc, i) => ({ tin: "m" + i, luc }));
  vm.runInContext('state = { toi: {ten:"A"}, ban: {ten:"B"}, tin: messages, dang_phat: true }; render()', env);
  assert.equal(get("composer").hidden, true);
  const days = get("messages").children.filter(n => n.class === "story-day").map(n => n.children.join(""));
  assert.equal(days.length, 3);
  assert.match(days[1], /hôm sau/);
  assert.match(days[2], /3 ngày sau/);
  vm.runInContext("state.dang_phat = false; render()", env);
  assert.equal(get("composer").hidden, false);

  // A redraw between the two centring passes replaces the row. The second pass must measure the new one.
  const row = top => Object.assign(el("div"), { classList: { add: noop, remove: noop },
    getBoundingClientRect: () => ({ top, height: 0 }) });
  const list = get("messages"), find = env.document.querySelector;
  let shown = row(500), frame;
  Object.assign(list, { clientHeight: 0, scrollTop: 0 });
  Object.assign(env.document, { querySelectorAll: () => [],
    querySelector: selector => selector.startsWith("#messages [data-tin") ? shown : find(selector) });
  env.requestAnimationFrame = fn => { frame = fn; };
  assert.ok(env.jump("m1"));
  assert.equal(list.scrollTop, 500);
  shown.getBoundingClientRect = () => ({ top: -334, height: 0 });
  shown = row(0);
  frame();
  assert.equal(list.scrollTop, 500);

  // Deliver the real parent message, then apply a stale poll before the recall arrives.
  Object.assign(env, { reportCard: noop, flushReceipts: noop, loadOthers: noop, render: noop });
  const reveal = recalled => receive({ source: env.window.parent, origin: env.location.origin,
    data: { type: "lab-scenario", tin: "m1", recalled } });
  async function poll(recalled) {
    env.api = async () => ({ tin: [{ tin: "m1", thu_hoi: recalled }] });
    await env.refresh();
    env.api = () => new Promise(noop);
  }
  shown = row(100);
  list.scrollTop = 0;
  reveal(false);
  await poll(false);
  assert.equal(list.scrollTop, 100, "Chat must scroll on the revealed send");
  list.scrollTop = 0;
  reveal(true);
  await poll(false);
  assert.equal(list.scrollTop, 0, "a stale poll must not consume the recall");
  await poll(true);
  assert.equal(list.scrollTop, 100, "scroll when the recall arrives");
  await poll(true);
  assert.equal(list.scrollTop, 100, "do not scroll again on the next poll");
};

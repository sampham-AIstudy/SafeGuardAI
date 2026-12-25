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
  function el(tag, attrs = {}, ...kids) {
    // Like the page helper, lists are flattened and empty children are dropped.
    const children = kids.flat(Infinity).filter(child => child !== null && child !== undefined && child !== false);
    const node = {
      tag, ...attrs, children, style: {}, value: attrs.value || "", childNodes: [],
      setAttribute(k, v) { this[k] = v; },
      addEventListener() {}, removeAttribute() {}, getBoundingClientRect: () => ({ top: 0 }),
      append(child) { this.children.push(child); }, replaceChildren(...items) { this.children = items; },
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
    el, TextEncoder, URL, LabCore: require("./static/lab-core.js"), setTimeout: fn => timers.push(fn),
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
  // A silent server: the wait ends with a clear error. The answer's body gets its own time, longer for a large file.
  const waits = [];
  Object.assign(shared, { AbortController, setTimeout: (fn, ms) => waits.push({ fn, ms }), clearTimeout() {} });
  const silentUntilAbort = signal => new Promise((_, reject) => signal.addEventListener("abort", () => reject(signal.reason)));
  shared.fetch = (_, init) => silentUntilAbort(init.signal);
  const unanswered = shared.api("/api/phien", undefined, { timeout: 5000 });
  assert.equal(waits.at(-1).ms, 5000);
  waits.at(-1).fn();
  await assert.rejects(unanswered, { name: "TimeoutError", message: "Máy chủ không trả lời kịp." });
  shared.fetch = async (_, init) => ({ ok: true, blob: () => silentUntilAbort(init.signal),
    headers: { get: name => (name === "Content-Length" ? String(200 * 1048576) : "application/octet-stream") } });
  const stalled = shared.api("/api/kich_ban/demo/luu", { gio: [] }, { blob: true, timeout: 60000 });
  await new Promise(setImmediate);
  assert.equal(waits.at(-1).ms, 260000, "200 MiB still to come: 200 more seconds");
  waits.at(-1).fn();
  await assert.rejects(stalled, { name: "TimeoutError" });
  delete shared.AbortController;
  shared.setTimeout = fn => fn();
  env.guardScenarioDialog = shared.guardScenarioDialog;
  env.glyphText = shared.glyphText;
  vm.runInContext(source("chat-core.js"), env);
  vm.runInContext(source("scenario.js"), env);
  const silent = { show() {}, voice() {}, close() {} };
  env.performance = performance;
  env.clearTimeout = () => {};
  env.setupScenario("demo", { phien: { ten: "Demo" }, core: {}, kich_ban: { buoc: 0, tong: 6 } },
    { ...silent, show: step => jumps.push([step]) });
  assert.equal(get("demo-note").hidden, false);
  const next = get("nextstep");
  const click = detail => next.onclick({ detail, currentTarget: next });
  await Promise.all([click(1), click(1)]);
  await click(0);
  timers.shift()();
  await click(2);
  assert.deepEqual(calls, [0]);
  assert.deepEqual(jumps.map(([step]) => [step.tin, step.thu_hoi]), [["m1", false]]);
  assert.equal(env.scenarioFilename("Mây / Bút"), "Mây _ Bút.json");
  assert.equal(env.scenarioFilename("Demo.json", ".kichban"), "Demo.kichban");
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
  // A server error or a silent server while the table loads can be tried again too.
  for (const failure of [{ status: 500 }, { name: "TimeoutError" }]) {
    let asked;
    get("download").textContent = "Lưu";
    env.api = async (path, body, options) => { asked = options; throw Object.assign(new Error("Không xong."), failure); };
    await get("savefile").onclick();
    assert.equal(get("download").textContent, "Thử lại");
    assert.ok(!get("download").disabled);
    assert.equal(asked.timeout, 30000);
  }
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
    if (failure === "silent") throw Object.assign(new Error(), { name: "TimeoutError" });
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
  failure = "silent";
  await get("download").onclick();
  assert.equal(get("saveerror").textContent, "Máy chủ không trả lời kịp. Các giờ vừa chỉnh vẫn còn. Bấm Lưu để thử lại.");
  assert.ok(get("schedule").open && !get("download").disabled);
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
      if (path.includes("/mo?")) return new Promise((_, reject) => { failOpen = reject; });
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
  // The session list says which sessions play from a file and how far they are.
  const shownText = node => (typeof node === "string" ? node : (node.children || []).map(shownText).join(" "));
  home.api = async () => [{ id: "s1", tao_luc: 0, nguoi: [{ ten: "A" }], so_tin: 6, core: {}, kich_ban: { buoc: 9, tong: 14 } },
    { id: "s2", tao_luc: 0, nguoi: [{ ten: "A" }], so_tin: 1, core: {} }];
  await home.loadSessions();
  const [played, typed] = get("list").children.map(shownText);
  assert.match(played, /6 tin · Diễn từ tệp · bước 9\/14/);
  assert.doesNotMatch(typed, /Diễn từ tệp/);
  home.api = originalApi;
  // The chosen file goes to the server as it is. The page never reads a large file.
  const chosen = (name, size = 100) => ({ name, size, slice: () => ({ arrayBuffer: async () => new ArrayBuffer(1) }) });
  get("scenariofile").files = [{ ...chosen("mat.kichban"), slice: () => ({ arrayBuffer: async () => { throw new Error("gone"); } }) }];
  await get("scenariofile").onchange();
  assert.equal(get("openerror").textContent, "Không đọc được tệp. Hãy chọn lại tệp.");
  escape({ key: "Escape", preventDefault() {} });
  assert.ok(!get("preview").open);
  let sent = 0;
  home.api = async () => { sent++; };
  get("scenariofile").files = [chosen("to.kichban", 225 * 1024 * 1024)];
  await get("scenariofile").onchange();
  assert.equal(get("openerror").textContent, "Tệp quá lớn. Hãy chọn tệp đã lưu bằng nút Lưu thành tệp.");
  assert.equal(sent, 0);
  home.URLSearchParams = URLSearchParams;
  const three = { nguoi: [{ ten: "Mây", bao_ve: true }, { ten: "Sỏi" }, { ten: "Bút", bao_ve: true }], so_tin: 12, so_cuoc: 2,
    tong: 14, tu: "2026-01-05T09:12", den: "2026-01-08T20:05", mui_gio: "+07:00", tep: { anh: 3, tep: 1, thoai: 2 } };
  const uploads = [];
  let requestNumber = 0;
  home.requestId = () => "u" + ++requestNumber;
  home.api = async (path, body) => { uploads.push([path, body]); return three; };
  const big = chosen("hen-gap.kichban");
  get("scenariofile").files = [big];
  await get("scenariofile").onchange();
  const lines = get("summary").children.filter(n => n.tag !== "br").map(n => typeof n === "string" ? n : n.children.join(""));
  assert.deepEqual(lines, ["hen-gap.kichban", "Mây (cần bảo vệ), Sỏi, Bút (cần bảo vệ)",
    "12 tin trong 2 cuộc riêng · 14 bước", "3 ảnh · 1 tệp · 2 tin thoại", "05/01/2026 09:12 đến 08/01/2026 20:05 (UTC+07:00)"]);
  assert.equal(uploads[0][1], big);
  home.api = async (path, body) => {
    uploads.push([path, body]);
    assert.equal(get("confirmopen").textContent, "Đang mở…");
    if (uploads.length === 2) throw new Error("offline");
    return { lab: "/lab/moi?vai=A" };
  };
  await get("confirmopen").onclick();
  await get("confirmopen").onclick();
  assert.equal(uploads[2][0], uploads[1][0]);
  assert.equal(uploads[2][1], big);
  assert.match(uploads[1][0], /^\/api\/kich_ban\/mo\?ten_tep=hen-gap\.kichban&ma_yeu_cau=u1$/);
  assert.equal(uploads[1][1], big);
  // A server error or a silent server while checking: say so and let the same button try again.
  let asked;
  for (const failure of [{ status: 500, message: "Không xử lý được tệp. Hãy thử lại." },
    { name: "TimeoutError", message: "Máy chủ không trả lời kịp." }]) {
    home.api = async (path, body, options) => { asked = options; throw Object.assign(new Error(failure.message), failure); };
    get("scenariofile").files = [chosen("lon.kichban", 200 * 1048576)];
    await get("scenariofile").onchange();
    assert.equal(get("confirmopen").textContent, "Kiểm tra lại");
    assert.ok(!get("confirmopen").disabled);
    assert.equal(get("openerror").textContent, failure.message);
  }
  assert.equal(asked.timeout, 220000, "20 seconds and one more per MiB");
  // A silent server while opening: the box is not stuck, and the same request goes again.
  home.api = async () => three;
  get("scenariofile").files = [big];
  await get("scenariofile").onchange();
  const tries = [];
  home.api = async (path, body, options) => {
    tries.push([path, options.timeout]);
    throw Object.assign(new Error("Máy chủ không trả lời kịp."), { name: "TimeoutError" });
  };
  await get("confirmopen").onclick();
  assert.equal(get("confirmopen").textContent, "Mở phiên");
  assert.ok(!get("confirmopen").disabled && !get("cancelopen").disabled && !get("chooseagain").disabled);
  assert.equal(get("openerror").textContent,
    "Máy chủ không trả lời kịp. Chưa rõ phiên đã mở chưa. Bấm Mở phiên lần nữa, Lab không tạo phiên trùng.");
  await get("confirmopen").onclick();
  assert.equal(tries[1][0], tries[0][0]);
  assert.equal(tries[0][1], 21000);
  assert.equal(home.location.href, "/lab/moi?vai=A");
  escape({ key: "Escape", preventDefault() {} });
  get("cancelopen").disabled = false;
  get("preview").close();
  get("preview").onclose();

  get("scenariofile").files = [chosen("demo.json")];
  home.api = shared.api;
  shared.Blob = Object;
  shared.fetch = async () => { throw new TypeError("Failed to fetch"); };
  await get("scenariofile").onchange();
  assert.equal(get("confirmopen").textContent, "Kiểm tra lại");
  delete shared.Blob;
  home.api = originalApi;
  await get("confirmopen").onclick();
  assert.equal(get("confirmopen").textContent, "Mở phiên");
  get("preview").onclose(); // The previous dialog's close arrives after the new file is ready.
  const opening = get("confirmopen").onclick();
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(typeof failOpen, "function");
  for (let i = 0; i < 5; i++) {
    escape({ key: "Escape", preventDefault() {} });
    assert.ok(get("preview").open);
  }
  failOpen(new Error("offline"));
  await opening;
  assert.equal(get("confirmopen").textContent, "Mở phiên");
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

  const group = { nguoi: [{ id: "A", ten: "Mây" }, { id: "B", ten: "Sỏi" }, { id: "C", ten: "Bút" }], su_kien: [
    { tin: "t1", tu: "A", den: "B", xem_truoc: "Chị xem giúp", tep: [{ dang: "anh", ten: "hoa-don.png" }] },
    { tin: "t2", tu: "C", den: "A", tep: [{ dang: "tep", ten: "a.pdf" }, { dang: "anh", ten: "b.png" }] },
    { tin: "t3", tu: "C", den: "A", tra_loi: "t2", xem_truoc: "Đợi chút" },
    { tin: "t4", tu: "A", den: "C", chuyen_tiep: "t1", tep: [{ dang: "am_thanh", ten: "n.wav", nguon: "ghi_am" }] },
    { thu_hoi: "t1", tu: "B", den: "A" },
    { tin: "t5", tu: "A", den: "B", xem_truoc: "Tin đã thu hồi" },
  ].map((step, i) => ({ ...step, luc: "2026-01-05T09:1" + i })) };
  env.scheduleRows(group);
  const headings = get("times").children.map(row => row.children[0].children);
  assert.deepEqual(headings.map(([dot, text]) => dot.class + " " + dot.children[0] + " | " + text), [
    "avatar B S | 1. Mây gửi tin 1 cho Sỏi", "avatar C B | 2. Bút gửi tin 2 cho Mây",
    "avatar C B | 3. Bút trả lời tin 2 cho Mây", "avatar C B | 4. Mây chuyển tiếp tin 1 cho Bút, thành tin 4",
    "avatar B S | 5. Sỏi thu hồi tin 1 ở cuộc với Mây", "avatar B S | 6. Mây gửi tin 5 cho Sỏi"]);
  const after = get("times").children.map(row => row.children.slice(1).filter(n => typeof n === "string").join(""));
  assert.deepEqual(after, [" · Chị xem giúp · Ảnh", " · a.pdf và 1 tệp khác", " · Đợi chút", " · Tin thoại", "",
    " · Tin đã thu hồi"]);

  // Three people: the bar names the conversation, saving downloads the binary file under its own extension.
  const members = { nguoi: group.nguoi, hoi_thoai: [{ id: "h1", thanh_vien: ["A", "B"] }, { id: "h2", thanh_vien: ["A", "C"] }],
    phien: { ten: "Demo" }, core: {}, kich_ban: { buoc: 2, tong: 2, luc: "2026-01-05T09:11", hoi_thoai: "h2" } };
  const downloads = [];
  const plainEl = env.el;
  env.el = (tag, attrs, ...children) => {
    const node = plainEl(tag, attrs, ...children);
    if (tag === "a") downloads.push(node.download);
    return node;
  };
  env.api = async path => (path.endsWith("/luu") ? { ...group, mui_gio: "+07:00" } : {});
  env.setupScenario("demo", members, silent);
  const [where, when] = get("position").children;
  const words = node => (typeof node === "string" ? node : (node.children || []).map(words).join(""));
  assert.equal(words(where), "Bước 2/2 · Mây và Bút");
  assert.equal(words(when), "Thứ Hai, 05/01/2026 · 09:11 · Đã hiện hết. Bạn có thể nhắn tiếp.");
  assert.equal(get("edit-note").textContent,
    "Tin đã sửa, và bản chuyển tiếp của nó, được lưu theo lời sau cùng. Lần sửa không được diễn lại.");
  await get("savefile").onclick();
  assert.match(get("schedule-help").textContent, /Bước trước có thể ở cuộc kia\.$/);
  env.api = async (path, body, options) => {
    assert.ok(body.gio.length === 6 && options.blob);
    assert.equal(get("download").textContent, "Đang lưu…");
    return new Blob(["x"]);
  };
  await get("download").onclick();
  assert.equal(get("download").textContent, "Lưu");
  env.el = plainEl;
  assert.deepEqual(downloads, ["Demo.kichban"]);

  // Loading a long schedule keeps one list and computes times even below the visible rows.
  const long = story(Array(2001).fill("2026-01-05T09:10"));
  const table = get("times");
  assert.ok(table.children.length < 2001);
  change(1, "Giờ", "10:30");
  assert.equal(long.read().at(-1), "2026-01-05T10:30");
  Object.assign(table, { scrollHeight: 1000, scrollTop: 900, clientHeight: 100 });
  const beforeScroll = table.children.length;
  table.onscroll();
  assert.ok(table.children.length > beforeScroll);
  assert.match(table.children.at(-1).children.at(-1).textContent, /10:30/);

  await autorunChecks(get, el);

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
  // The conversation list of a session played from a file shows story time, not the machine clock.
  const listTimes = state => {
    env.listState = state;
    vm.runInContext("state = listState; conv = null; renderConversations()", env);
    const cell = node => (node.class === "time" ? node : (node.children || []).map(child => child.tag && cell(child)).find(Boolean));
    return get("convlist").children.map(row => cell(row).children.join(""));
  };
  const wall = String(Date.UTC(2026, 0, 1, 3, 4) * 1e6), realCore = env.ChatCore;
  env.ChatCore = { ...realCore, conversationPreview: () => "" };
  const last = luc => ({ tin_cuoi: { wall, ...(luc ? { luc } : {}) } });
  const convsOf = (first, second) => [{ id: "h1", ban: { id: "B", ten: "Bút" }, chua_xem: 0, ...first },
    { id: "h2", ban: { id: "C", ten: "Cò" }, chua_xem: 0, ...second }];
  assert.deepEqual(listTimes({ toi: { id: "A" }, ngay_truyen: "2026-03-02", dang_phat: false,
    cac_hoi_thoai: convsOf(last("2026-03-02T09:06:00+07:00"), last("2026-03-01T21:45:00+07:00")) }), ["09:06", "01/03"]);
  // Typed sessions keep the machine clock.
  assert.deepEqual(listTimes({ toi: { id: "A" }, cac_hoi_thoai: convsOf(last(), { tin_cuoi: null }) }), [env.fmtClock(wall), ""]);
  env.ChatCore = realCore;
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
  // A voice file is named by the machine clock at recording. Beside story time only its kind shows.
  const voicePart = { loai: "tep", nguon: "ghi_am", dang: "am_thanh", ten: "tin-thoai-143022.webm", kich_thuoc: 2048 };
  assert.equal(env.shownName(voicePart), "Tin thoại");
  assert.doesNotMatch(env.partPreview(voicePart), /143022/);
  vm.runInContext("delete state.dang_phat", env);
  assert.equal(env.shownName(voicePart), "tin-thoai-143022.webm");
  assert.match(env.partPreview(voicePart), /143022/);
  vm.runInContext("state.dang_phat = false", env);
  // An empty conversation says whether playback has not started or only this conversation is empty.
  const empty = fields => vm.runInContext("state = " + JSON.stringify({ tin: [], ...fields }) + "; emptyText()", env);
  assert.equal(empty({ dang_phat: true }), "Bấm “Tự chạy” hoặc “Tin tiếp” để bắt đầu.");
  const talks = { hoi_thoai: "h1", cac_hoi_thoai: [{ id: "h1" }, { id: "h2", tin_cuoi: {} }] };
  assert.equal(empty({ dang_phat: true, ...talks }), "Chưa có tin nào trong cuộc này.");
  assert.equal(empty({ dang_phat: false, ...talks }), "Chưa có tin nào trong cuộc này.");
  assert.match(empty(talks), /Hãy nhắn/);

  // A recall played from a file is drawn one more second after Chat scrolled to it. Only the drawing waits.
  {
    const waits = [], posted = [], saved = {};
    for (const name of ["bubbleBody", "setTimeout", "clearTimeout", "requestAnimationFrame"]) saved[name] = env[name];
    const find = env.document.querySelector;
    let rect = { top: 100, bottom: 140, height: 40 };
    const shown = Object.assign(el("div"), { classList: { add: noop, remove: noop }, getBoundingClientRect: () => rect });
    env.setTimeout = (fn, ms) => waits.push({ fn, ms });
    env.clearTimeout = id => { if (waits[id - 1]) waits[id - 1].fn = null; };
    env.requestAnimationFrame = noop;
    env.window.parent.postMessage = message => posted.push(message);
    env.bubbleBody = m => el("div", {}, m.thu_hoi ? "đã thu hồi" : m.noi_dung);
    env.reportCard = env.flushReceipts = env.loadOthers = noop;
    env.document.querySelectorAll = () => [];
    env.document.querySelector = selector => selector.startsWith("#messages [data-tin") ? shown : find(selector);
    const listRect = get("messages").getBoundingClientRect;
    get("messages").getBoundingClientRect = () => ({ top: 0, bottom: 400, height: 400 });
    const text = node => (typeof node === "string" ? node : (node.children || []).map(text).join(" "));
    const drawn = () => text(get("messages"));
    const clean = () => { get("messages").children = []; };
    const sent = { tin: "m1", ban: 1, noi_dung: "bí mật", thu_hoi: false, cua_toi: false };
    const gone = { ...sent, noi_dung: null, thu_hoi: true };
    async function poll(message, playing = true) {
      clean();
      env.api = async () => ({ toi: { ten: "A" }, ban: { ten: "B" }, tin: [message], dang_phat: playing });
      await env.refresh();
      env.api = () => new Promise(noop);
    }
    const step = recalled => receive({ source: env.window.parent, origin: env.location.origin,
      data: { type: "lab-scenario", tin: "m1", recalled, buoc: recalled ? 2 : 1 } });
    await poll(sent);
    step(false);
    await poll(sent);
    assert.equal(posted.findLast(m => m.type === "lab-shown").scrolled, false);
    rect = { top: 500, bottom: 540, height: 40 };
    step(true);
    await poll(gone, false);   // The recall may also be the last step.
    assert.match(drawn(), /bí mật/);
    assert.doesNotMatch(drawn(), /đã thu hồi/);
    assert.equal(posted.findLast(m => m.type === "lab-shown").scrolled, true);
    const hold = waits.findLast(wait => wait.fn && wait.ms === 1000);
    clean();
    hold.fn();
    assert.match(drawn(), /đã thu hồi/);
    assert.doesNotMatch(drawn(), /bí mật/);
    // Without a played step, as for a recall made by hand, the message goes at once.
    env.messagesBefore = [{ ...sent, tin: "m2", noi_dung: "tay gõ" }];
    await poll(env.messagesBefore[0], false);
    await poll({ ...env.messagesBefore[0], noi_dung: null, thu_hoi: true }, false);
    assert.doesNotMatch(drawn(), /tay gõ/);
    Object.assign(env, saved);
    env.document.querySelector = find;
    env.window.parent.postMessage = noop;
    get("messages").getBoundingClientRect = listRect;
    vm.runInContext("state = null; lastSignature = ''; scenarioJump = null", env);
    vm.runInContext('state = { toi: {ten:"A"}, ban: {ten:"B"}, tin: [], dang_phat: false }', env);
  }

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

  const switchChat = env.switchConversation;
  // A step in the other conversation switches Chat there once, then waits for the message.
  const switched = [];
  env.switchConversation = id => { switched.push(id); vm.runInContext("conv = " + JSON.stringify(id), env); };
  env.api = () => new Promise(noop);
  vm.runInContext('state = { cac_hoi_thoai: [], hoi_thoai: "h1", tin: [] }; conv = "h1"', env);
  receive({ source: env.window.parent, origin: env.location.origin,
    data: { type: "lab-scenario", tin: "m9", recalled: false, hoi_thoai: "h2" } });
  receive({ source: env.window.parent, origin: env.location.origin,
    data: { type: "lab-scenario", tin: "m9", recalled: false, hoi_thoai: "h2" } });
  assert.deepEqual(switched, ["h2"]);

  // The notice of a conversation that does not load ends one sentence once.
  vm.runInContext('state = { hoi_thoai: "h1", tin: [], cac_hoi_thoai: [{ id: "h2", ban: { ten: "Bút" } }] }; conv = "h2"', env);
  env.api = async () => { throw new TypeError("Mất kết nối với Lab."); };
  env.updateSend = env.reportCard = noop;
  env.ApiError = class ApiError extends Error {};
  const loaded = env.ChatCore;
  env.ChatCore = { ...loaded, sendTarget: () => null };
  await env.refresh();
  env.ChatCore = loaded;
  env.api = () => new Promise(noop);
  const notice = get("messages").children.at(-1).children.join("");
  assert.equal(notice, "Không tải được hội thoại với Bút: Mất kết nối với Lab. Đang thử lại. Chưa gửi được tin.");

  // Switching conversation by hand tells the Lab page, which stops autorun. A played step's own switch does not.
  {
    const posted = [], real = env.ChatCore, kept = env.switchConversation;
    env.switchConversation = switchChat;
    env.window.parent.postMessage = message => posted.push(message.type);
    env.rec = null;
    vm.runInContext('state = { cac_hoi_thoai: [], hoi_thoai: "h1", tin: [] }; conv = "h1"', env);
    try { env.switchConversation("h2", null, true); } catch { /* the rest of the switch needs the real page */ }
    assert.ok(!posted.includes("lab-user"));
    vm.runInContext('state = { cac_hoi_thoai: [], hoi_thoai: "h1", tin: [] }; conv = "h1"', env);
    try { env.switchConversation("h2"); } catch { /* as above */ }
    assert.ok(posted.includes("lab-user"));
    Object.assign(env, { ChatCore: real, switchConversation: kept });
    env.window.parent.postMessage = noop;
  }

  // A manual play after Tin tiếp is not the autorun player. Hiện hết must silence it too.
  let paused = 0;
  env.document.querySelectorAll = selector => selector.includes("audio") ? [{ pause: () => paused++ }] : [];
  receive({ source: env.window.parent, origin: env.location.origin, data: { type: "lab-close" } });
  assert.equal(paused, 1);

  // Leaving a role stops what it was playing, also a player started by hand.
  receive({ source: env.window.parent, origin: env.location.origin, data: { type: "lab-quiet" } });
  assert.equal(paused, 2);

  // A delayed row from another conversation must not start playing after a pause.
  let pending;
  env.setTimeout = fn => { pending = fn; return 37; };
  env.clearTimeout = id => { if (id === 37) pending = null; };
  env.document.querySelector = () => null;
  env.playVoice({ tin: "m2", buoc: 2 });
  assert.ok(pending);
  env.stopVoice();
  assert.equal(pending, null);
};

// Autorun on a fake clock. Chat only reports what it shows; the page decides when to ask for the next step.
async function autorunChecks(get, el) {
  let time = 0, serial = 0, total = 6, failure = null, switched = false;
  const jobs = new Map(), requests = [], sent = [];
  const env = vm.createContext({
    document: { getElementById: get }, el, LabCore: require("./static/lab-core.js"), guardScenarioDialog() {},
    toast: text => sent.push(["toast", text]), performance: { now: () => time },
    setTimeout: (fn, ms = 0) => { jobs.set(++serial, { at: time + ms, fn }); return serial; },
    clearTimeout: id => jobs.delete(id),
    api: async (path, body, options) => {
      requests.push({ ...body, options, at: time });
      if (failure) throw Object.assign(new Error(failure), { name: failure });
      const buoc = body.het ? total : body.buoc + 1;
      return { buoc, tong: total, tin: "m" + buoc, thu_hoi: false };
    },
  });
  vm.runInContext(source("scenario.js"), env);
  const delay = env.stepDelay;
  assert.equal(delay({ chars: 8 }), 3000);
  assert.equal(delay({ chars: 30 }), 4000);
  assert.equal(delay({ chars: 2000 }), 20000);
  assert.equal(delay({ chars: 15, images: 1, files: 1, newDay: true, switched: true }), 11000);
  assert.equal(delay({ recall: true }), 4000);
  assert.equal(delay({ recall: true, scrolled: true }), 5500, "a recall that has to be scrolled to stays longer");
  assert.equal(delay({ chars: 8, scrolled: true }), 3000, "only a recall waits for the scroll");
  assert.equal(delay({ recall: true, newDay: true, switched: true, chars: 500 }), 7000);
  // The six text steps of the sample file take about 18 seconds from the first to the last.
  const sample = require("./fixtures/hoi-thoai-mau.json").su_kien;
  let day = sample[0].luc.slice(0, 10);
  const whole = sample.slice(0, -1).reduce((sum, step) => {
    const newDay = !!step.tin && step.luc.slice(0, 10) !== day;
    if (step.tin) day = step.luc.slice(0, 10);
    return sum + delay({ chars: [...(step.chu || "")].length, newDay, recall: !!step.thu_hoi });
  }, 0);
  assert.ok(Math.abs(whole - 18300) < 1, String(whole));

  const link = {
    show: step => { sent.push(["show", step.buoc]); return switched; },
    voice: (action, step) => sent.push(["voice", action, step.buoc]),
    close: () => sent.push(["close"]),
  };
  let page;
  const open = (buoc = 0) => {
    jobs.clear(); requests.length = sent.length = 0; failure = null; switched = false;
    page = env.setupScenario("demo", { phien: { ten: "Demo" }, core: {}, kich_ban: { buoc, tong: total } }, link);
  };
  const settle = () => new Promise(resolve => setImmediate(resolve));
  const run = async ms => {
    const end = time + ms;
    for (;;) {
      await settle();
      const due = [...jobs].filter(([, job]) => job.at <= end).sort((a, b) => a[1].at - b[1].at || a[0] - b[0])[0];
      if (!due) break;
      jobs.delete(due[0]);
      time = Math.max(time, due[1].at);
      due[1].fn();
    }
    time = end;
  };
  const auto = get("autorun"), next = get("nextstep"), all = get("reveal");
  const press = async (button, detail = 1) => { button.onclick({ detail, currentTarget: button }); await run(0); };
  const shown = (buoc, info = {}) => page.fromChat({ type: "lab-shown", buoc, chars: 8, images: 0, files: 0, ...info });
  const voice = (buoc, state) => page.fromChat({ type: "lab-voice", buoc, state });
  const note = () => (get("autonote").hidden ? "" : get("autonote").textContent);
  const steps = () => requests.map(r => r.buoc);
  const played = action => sent.filter(x => x[0] === "voice" && x[1] === action).map(x => x[2]);

  // Start, count from what Chat shows, pause and continue.
  open();
  assert.equal(auto.textContent, "Tự chạy");
  await run(60000);
  assert.deepEqual(steps(), []);   // Opening or reloading never starts by itself.
  await press(auto);
  assert.equal(auto.textContent, "Tạm dừng");
  assert.deepEqual(steps(), [0]);
  assert.equal(JSON.stringify(requests[0].options), '{"retries":0,"timeout":15000}');
  await run(700);
  shown(1, { chars: 45 });
  await run(4999);
  assert.deepEqual(steps(), [0]);
  await run(1);
  assert.deepEqual(steps(), [0, 1]);
  shown(2);
  await press(auto, 2);   // The second half of a double click changes nothing.
  assert.equal(auto.textContent, "Tạm dừng");
  await press(auto);
  assert.equal(auto.textContent, "Tự chạy");
  await run(60000);
  assert.deepEqual(steps(), [0, 1]);
  await press(auto);
  assert.deepEqual(steps(), [0, 1, 2]);   // The next step appears at once.

  // A change of role or conversation adds 1.5 s; pictures are waited for, but never beyond five seconds.
  open();
  switched = true;
  await press(auto);
  shown(1, { images: 1, loading: true });
  await run(2000);
  page.fromChat({ type: "lab-loaded", buoc: 1 });
  await run(delay({ chars: 8, images: 1, switched: true }) - 1);
  assert.deepEqual(steps(), [0]);
  switched = false;
  await run(1);
  assert.deepEqual(steps(), [0, 1]);
  shown(2, { images: 1, loading: true });
  await run(5000 + delay({ chars: 8, images: 1 }) - 1);
  assert.deepEqual(steps(), [0, 1]);
  await run(1);
  assert.deepEqual(steps(), [0, 1, 2]);

  // Chat never shows the step.
  open();
  await press(auto);
  await run(5000);
  assert.equal(note(), "Chat chưa hiện bước 1. Hãy tải lại trang.");
  assert.equal(auto.textContent, "Tự chạy");
  await run(60000);
  assert.deepEqual(steps(), [0]);

  // A voice message is played to its end, then one more second.
  open();
  await press(auto);
  shown(1, { voice: true });
  assert.deepEqual(played("play"), [1]);
  await run(30000);
  assert.deepEqual(steps(), [0]);
  voice(1, "paused");
  assert.equal(note(), "Tin thoại đang dừng. Bấm ▶ để nghe tiếp, hoặc Tin tiếp để bỏ qua.");
  assert.equal(get("demo-note").hidden, true);
  voice(1, "playing");
  assert.equal(note(), "");
  voice(1, "ended");
  await run(999);
  assert.deepEqual(steps(), [0]);
  await run(1);
  assert.deepEqual(steps(), [0, 1]);
  // A short recording still keeps the reading time.
  shown(2, { voice: true, chars: 120 });
  await run(2000);
  voice(2, "ended");
  await run(delay({ chars: 120 }) - 2001);
  assert.deepEqual(steps(), [0, 1]);
  await run(1);
  assert.deepEqual(steps(), [0, 1, 2]);
  // Pause cuts the sound; continuing plays the rest before the next step.
  shown(3, { voice: true });
  await press(auto);
  assert.deepEqual(played("pause"), [3]);
  voice(3, "paused");
  assert.equal(note(), "");
  await run(30000);
  await press(auto);
  assert.deepEqual(played("play"), [1, 2, 3, 3]);
  assert.deepEqual(steps(), [0, 1, 2]);
  voice(3, "ended");
  await run(1000);
  assert.deepEqual(steps(), [0, 1, 2, 3]);
  // The browser refuses sound: wait for the person, or let them skip with Tin tiếp.
  shown(4, { voice: true });
  voice(4, "blocked");
  assert.equal(note(), "Trình duyệt chặn tiếng. Bấm ▶ để nghe, hoặc Tin tiếp để bỏ qua.");
  await run(60000);
  assert.deepEqual(steps(), [0, 1, 2, 3]);
  await press(next);
  assert.deepEqual(played("pause").slice(-1), [4]);
  assert.equal(note(), "");
  assert.equal(auto.textContent, "Tạm dừng");   // Tin tiếp while running keeps running.
  assert.deepEqual(steps(), [0, 1, 2, 3, 4]);
  // A format this browser cannot play: the file card stays for five seconds.
  shown(5, { voice: true });
  voice(5, "unplayable");
  await run(4999);
  assert.deepEqual(steps(), [0, 1, 2, 3, 4]);
  await run(1);
  assert.deepEqual(steps(), [0, 1, 2, 3, 4, 5]);
  // The last step hides the three buttons and its voice is still played.
  assert.ok(auto.hidden && next.hidden && all.hidden);
  shown(6, { voice: true });
  assert.deepEqual(played("play").slice(-1), [6]);
  voice(6, "blocked");
  assert.equal(note(), "Trình duyệt chặn tiếng. Bấm ▶ để nghe.");
  voice(6, "paused");
  assert.equal(note(), "Tin thoại đang dừng. Bấm ▶ để nghe tiếp.");
  voice(6, "ended");
  await run(60000);
  assert.equal(requests.length, 6);
  assert.equal(note(), "");

  // Stopped: Tin tiếp shows one step and stays stopped, without sound.
  open();
  await press(next);
  shown(1, { voice: true });
  await run(60000);
  assert.deepEqual(steps(), [0]);
  assert.deepEqual(played("play"), []);
  assert.equal(JSON.stringify(requests[0].options), '{"timeout":15000}');
  assert.equal(auto.textContent, "Tự chạy");
  // Autorun sends exactly what Tin tiếp sends, so the server cannot tell them apart.
  const sentByHand = JSON.stringify({ buoc: requests[0].buoc, het: requests[0].het });
  open();
  await press(auto);
  assert.equal(JSON.stringify({ buoc: requests[0].buoc, het: requests[0].het }), sentByHand);
  assert.deepEqual(Object.keys(requests[0]).sort(), ["at", "buoc", "het", "options"]);

  // Looking elsewhere pauses; Hiện hết stops and shows everything.
  open();
  await press(auto);
  shown(1);
  page.fromChat({ type: "lab-user" });
  assert.equal(auto.textContent, "Tự chạy");
  await run(60000);
  assert.deepEqual(steps(), [0]);
  await press(auto);
  shown(2, { voice: true });
  await run(500);
  await press(all);
  assert.deepEqual(played("pause"), [2]);
  assert.equal(requests.at(-1).het, true);
  assert.equal(requests.at(-1).options.timeout, 30400, "Hiện hết waits longer for the four steps left");
  await run(60000);
  assert.equal(requests.length, 3);
  assert.ok(auto.hidden);

  // Pause while the request is on its way: that step shows and nothing follows.
  open();
  auto.onclick({ detail: 1, currentTarget: auto });
  auto.onclick({ detail: 1, currentTarget: auto });
  await run(0);
  shown(1);
  await run(60000);
  assert.deepEqual(steps(), [0]);
  assert.ok(sent.some(x => x[0] === "show"));

  // A voice message is not skipped when autorun is paused before it could play: while the step is on its
  // way, before Chat showed it, or while its pictures load.
  for (const pauseAt of ["request", "chat", "pictures"]) {
    open();
    const before = () => played("play").length;
    if (pauseAt === "request") {
      auto.onclick({ detail: 1, currentTarget: auto });
      auto.onclick({ detail: 1, currentTarget: auto });
      await run(0);
      shown(1, { voice: true });
    } else {
      await press(auto);
      if (pauseAt === "pictures") shown(1, { voice: true, loading: true });
      await press(auto);
      page.fromChat({ type: "lab-loaded", buoc: 1 });
    }
    await run(60000);
    assert.equal(before(), 0, `${pauseAt}: nothing plays while paused`);
    await press(auto);
    if (pauseAt === "chat") shown(1, { voice: true });
    assert.deepEqual(played("play"), [1], `${pauseAt}: continuing plays the voice message`);
    await run(30000);
    assert.deepEqual(steps(), [0], pauseAt);
    voice(1, "ended");
    await run(1000);
    assert.deepEqual(steps(), [0, 1], pauseAt);
  }
  // Paused before Chat showed a step without voice: after reading time the next one follows.
  open();
  await press(auto);
  await press(auto);
  await press(auto);
  shown(1);
  await run(delay({ chars: 8 }));
  assert.deepEqual(steps(), [0, 1]);
  // Looking elsewhere stops the voice of the last step, when autorun has already stopped by itself.
  open(total - 1);
  await press(auto);
  shown(total, { voice: true });
  assert.deepEqual(played("play"), [total]);
  page.pause();
  assert.deepEqual(played("pause"), [total]);

  // A silent server on Tin tiếp: say so, unlock the buttons and send the same step again.
  open();
  failure = "TimeoutError";
  await press(next);
  assert.deepEqual(sent.filter(x => x[0] === "toast").map(x => x[1]), ["TimeoutError Hãy thử lại hoặc tải lại phiên."]);
  failure = null;
  await run(450);
  await press(next);
  assert.deepEqual(steps(), [0, 0]);

  // A held Enter key cannot press the buttons again and again.
  open();
  let prevented = 0;
  for (const button of [auto, next]) {
    button.onkeydown({ key: "Enter", repeat: true, preventDefault: () => prevented++ });
    button.onkeydown({ key: "Enter", repeat: false, preventDefault: () => prevented++ });
  }
  assert.equal(prevented, 2);

  // A lost or silent server stops autorun and nothing is retried.
  for (const name of ["NetworkError", "TimeoutError"]) {
    open();
    failure = name;
    await press(auto);
    assert.equal(note(), "Mất kết nối với Lab. Đã dừng tự chạy. Khi có kết nối, hãy bấm Tự chạy.");
    assert.equal(auto.textContent, "Tự chạy");
    await run(60000);
    assert.equal(requests.length, 1);
  }
  open();
  await press(auto);
  shown(1);
  page.offline();
  assert.match(note(), /Đã dừng tự chạy/);
  await run(60000);
  assert.deepEqual(steps(), [0]);
}

"use strict";

function scenarioFilename(name, extension = ".json") {
  let stem = name.normalize("NFC").replace(/[<>:"/\\|?*\p{Cc}\p{Cf}]/gu, "_")
    .replace(/\.(json|kichban)$/i, "").replace(/^[. ]+|[. ]+$/g, "");
  if (/^(con|prn|aux|nul|com[1-9¹²³]|lpt[1-9¹²³]) *(?:\.|$)/i.test(stem)) stem = "_" + stem;
  const bytes = new TextEncoder();
  while (bytes.encode(stem).length > 240) stem = [...stem].slice(0, -1).join("");
  return (stem || "hoi-thoai") + extension;
}

// Use UTC arithmetic on the file's local calendar, independent of the browser zone and DST.
function storyMinute(stamp) {
  return Date.parse(stamp.slice(0, 16) + "Z") / 60000;
}

function storyStamp(minutes) {
  const date = new Date(minutes * 60000);
  if (!(date.getUTCFullYear() >= 1 && date.getUTCFullYear() <= 9999)) return null;
  return date.toISOString().slice(0, 16);
}

function storyDate(stamp) {
  const weekday = ["Chủ nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"];
  return weekday[new Date(stamp.slice(0, 10)).getUTCDay()] + ", " +
    stamp.slice(0, 10).split("-").reverse().join("/") + " · " + stamp.slice(11, 16);
}

// Count calendar days like the day line in Chat, so "3 days, 20:05" never reads as 2 days 21 hours.
function gapText(before, after) {
  const minutes = storyMinute(after) - storyMinute(before);
  const days = Math.floor(storyMinute(after) / 1440) - Math.floor(storyMinute(before) / 1440);
  const span = Math.abs(minutes);
  const duration = [Math.floor(span / 60) + " giờ", span % 60 + " phút"]
    .filter(x => !x.startsWith("0 ")).join(" ");
  if (minutes < 0) return "Sớm hơn bước trước " + duration + ". Hãy chỉnh lại giờ.";
  if (!minutes) return "Cùng phút với bước trước";
  if (days) return days === 1 ? "Hôm sau" : days + " ngày sau bước trước";
  return "Sau bước trước " + duration;
}

// What one step does. Two people keep the short form. Three people also name the receiver, because
// two private conversations share one list.
function stepText(step, names, three) {
  const number = id => id.slice(1);
  const who = names[step.tu], to = three ? names[step.den] : "";
  if (step.thu_hoi) return who + " thu hồi tin " + number(step.thu_hoi) + (three ? " ở cuộc với " + to : "");
  if (step.chuyen_tiep) return who + " chuyển tiếp tin " + number(step.chuyen_tiep) + " cho " + to + ", thành tin " + number(step.tin);
  if (step.tra_loi) return who + " trả lời tin " + number(step.tra_loi) + (three ? " cho " + to : "");
  return who + " gửi tin " + number(step.tin) + (three ? " cho " + to : "");
}

function scheduleRows(doc) {
  const names = Object.fromEntries(doc.nguoi.map(p => [p.id, p.ten]));
  const three = doc.nguoi.length === 3;
  const original = doc.su_kien.map(step => step.luc);
  const times = original.slice();
  const fields = [];
  function buildRow(step, i) {
    const label = name => name + " bước " + (i + 1);
    const input = (name, size, placeholder) => el("input", { type: "text", "aria-label": label(name), size, placeholder });
    const date = input("Ngày", 11, "ngày/tháng/năm");
    const amount = input("Khoảng cách", 6, "Số");
    amount.inputMode = "numeric";
    const unit = el("select", { "aria-label": label("Đơn vị") },
      ...["phút", "giờ", "ngày"].map((name, j) => el("option", { value: [1, 60, 1440][j] }, name)));
    const at = input("Giờ", 6, "HH:mm");
    const controls = el("div", { class: "controls" },
      ...(i ? ["Sau bước trước", amount, unit] : ["Ngày", date]), "lúc", at);
    const output = el("output", {});
    // The dot of B or C tells the two conversations apart. A takes part in both.
    const other = three ? (step.tu === doc.nguoi[0].id ? step.den : step.tu) : null;
    const dot = other && el("span", { class: "avatar " + other, "aria-hidden": "true" }, names[other].slice(0, 1).toUpperCase());
    const files = step.tep ? glyphText(ChatCore.fileSummary(step.tep)) : [];
    const row = el("section", {}, el("b", {}, dot, (i + 1) + ". " + stepText(step, names, three)),
      step.xem_truoc ? " · " + step.xem_truoc : null, ...(files.length ? [" · ", ...files] : []), controls, output);
    controls.oninput = e => {
      if (i && e.target === unit && unit.value !== "1440") at.value = "";
      update(i);
    };
    return { date, amount, unit, at, output, row };
  }

  function fill(i, { date, amount, unit, at }) {
    const stamp = original[i];
    if (!i) {
      date.value = stamp.slice(0, 10).split("-").reverse().join("/");
      at.value = stamp.slice(11, 16);
      return;
    }
    const before = storyMinute(original[i - 1]);
    const after = storyMinute(stamp);
    const gap = after - before;
    // A short gap stays relative even if it crosses midnight.
    const days = gap >= 1440 ? Math.floor(after / 1440) - Math.floor(before / 1440) : 0;
    unit.value = days > 0 ? "1440" : gap && gap % 60 === 0 ? "60" : "1";
    amount.value = String(days > 0 ? days : gap / Number(unit.value));
    at.value = days > 0 && gap !== days * 1440 ? stamp.slice(11, 16) : "";
  }

  function preview(i) {
    const { output } = fields[i];
    const gap = i ? storyMinute(times[i]) - storyMinute(times[i - 1]) : 0;
    output.className = gap < 0 ? "invalid" : "";
    output.textContent = storyDate(times[i]) + " · " + (i ? gapText(times[i - 1], times[i]) : "Bắt đầu");
  }

  const invalid = new Set();
  const edited = new Set();
  function minuteAt(i, { date, amount, unit, at }) {
    const clock = at.value.trim();
    if (clock && !/^\d{1,2}:\d{2}$/.test(clock)) return null;
    let value;
    if (!i) {
      const parts = date.value.trim().match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
      if (!parts || !clock) return null;
      value = parts[3] + "-" + parts[2].padStart(2, "0") + "-" + parts[1].padStart(2, "0") + "T";
    } else {
      if (!/^-?\d+$/.test(amount.value)) return null;
      value = storyStamp(storyMinute(times[i - 1]) + Number(amount.value) * Number(unit.value));
      if (!value || !clock) return value;
    }
    value = value.slice(0, 11) + clock.padStart(5, "0");
    // Reject dates and times that Date would silently roll into the next day.
    return storyStamp(storyMinute(value)) === value ? value : null;
  }

  function update(i, userEdit = true) {
    // Re-evaluate each gap against its new predecessor. Never rewrite a later clock.
    for (let j = i; j < fields.length; j++) {
      const value = minuteAt(j, fields[j]);
      if (!value) {
        invalid.add(j);
        fields[j].output.className = "invalid";
        fields[j].output.textContent = "Nhập khoảng cách bằng số nguyên, ngày theo ngày/tháng/năm và giờ theo dạng 24 giờ. Ví dụ 05/01/2026 và 09:10.";
        return;
      }
      invalid.delete(j);
      if (userEdit && j === i && value !== times[j].slice(0, 16)) edited.add(j);
      times[j] = value + times[j].slice(16);
      preview(j);
    }
  }
  // One list. Build controls only as the reader reaches them, even for very long scripts.
  const list = document.getElementById("times");
  const inputs = [], initial = [];
  function more() {
    const start = fields.length;
    const end = Math.min(start + 100, times.length);
    for (let i = start; i < end; i++) {
      const row = buildRow(doc.su_kien[i], i);
      fields.push(row);
      fill(i, row);
      const controls = i ? [row.amount, row.unit, row.at] : [row.date, row.at];
      inputs.push(...controls);
      initial.push(...controls.map(input => input.value));
      preview(i);
      list.append(row.row);
    }
    if (start && edited.size && !invalid.size) update(start, false);
    if (end === times.length) list.onscroll = null;
  }
  list.replaceChildren();
  list.scrollTop = 0;
  list.onscroll = () => {
    if (list.scrollHeight - list.scrollTop < list.clientHeight * 3) more();
  };
  more();
  return {
    dirty: () => inputs.some((input, i) => input.value !== initial[i]),
    read() {
      if (invalid.size) throw new Error("Hãy kiểm tra ngày giờ bước " + (Math.min(...invalid) + 1) + ".");
      // Keep untouched precision. Explicit clocks start on the minute, relative gaps
      // inherit the previous seconds. The server orders any remaining sub-minute ties.
      // Apply the original gaps beyond the rendered controls without allocating DOM nodes.
      if (edited.size) {
        const gap = { amount: {}, unit: {}, at: {} };
        for (let i = fields.length; i < times.length; i++) {
          fill(i, gap);
          const stamp = minuteAt(i, gap);
          if (!stamp) throw new Error("Hãy kiểm tra ngày giờ bước " + (i + 1) + ".");
          times[i] = stamp + original[i].slice(16);
        }
      }
      const result = times.slice();
      for (let i = 0; i < fields.length; i++) {
        if (!edited.has(i) || times[i] === original[i]) continue;
        const suffix = i && !fields[i].at.value.trim() ? result[i - 1].slice(16) : "";
        result[i] = times[i].slice(0, 16) + suffix;
      }
      return result;
    },
  };
}

// How long autorun keeps a step on screen, counted from when Chat shows it with its pictures.
function stepDelay({ chars = 0, images = 0, files = 0, newDay = false, switched = false, recall = false, scrolled = false }) {
  const extra = (newDay ? 1500 : 0) + (switched ? 1500 : 0);
  const ms = recall ? (scrolled ? 5500 : 4000) + extra : 2000 + chars * 1000 / 15 + images * 3000 + files * 2000 + extra;
  return Math.min(20000, Math.max(3000, Math.round(ms)));
}

// chat is the Lab page's link to the Chat frames: show(step) returns whether the role or conversation changed.
function setupScenario(sid, lab, chat) {
  const byId = id => document.getElementById(id);
  const base = "/api/kich_ban/" + encodeURIComponent(sid);
  const save = byId("savefile"), dialog = byId("schedule"), download = byId("download");
  const help = byId("schedule-help"), error = byId("saveerror");
  let editor, saving = false;
  save.hidden = false;
  const three = lab.nguoi?.length === 3;
  if (three) byId("edit-note").textContent = "Tin đã sửa, và bản chuyển tiếp của nó, được lưu theo lời sau cùng. Lần sửa không được diễn lại.";
  function discard() {
    if (!saving && (!editor?.dirty() || window.confirm("Bỏ các giờ vừa chỉnh?"))) dialog.close();
  }
  byId("times").oninput = () => { error.textContent = ""; };
  byId("cancelsave").onclick = discard;
  guardScenarioDialog(dialog, discard);
  save.onclick = async () => {
    editor = null;
    download.textContent = "Lưu";
    save.disabled = true;
    download.disabled = true;
    error.textContent = "";
    help.textContent = "Đang lấy các bước…";
    byId("times").onscroll = null;
    byId("times").replaceChildren();
    if (!dialog.open) dialog.showModal();
    try {
      const doc = await api(base + "/luu", undefined, { timeout: 30000 });
      editor = scheduleRows(doc);
      help.textContent = "Giờ UTC" + doc.mui_gio + ". Dùng ngày/tháng/năm và giờ 24 giờ. Từ bước 2, để trống ô “lúc” để cộng khoảng cách. Nếu có giờ, Lab giữ giờ đó trên ngày vừa tính khi bạn sửa bước trước." +
        (doc.nguoi.length === 3 ? " Bước trước có thể ở cuộc kia." : "");
      download.disabled = false;
    } catch (e) {
      help.textContent = "";
      error.textContent = e.message;
      if (e.name === "NetworkError" || e.name === "TimeoutError" || e.status >= 500) {
        download.textContent = "Thử lại";
        download.disabled = false;
      }
    } finally {
      save.disabled = false;
    }
  };
  download.onclick = async () => {
    if (!editor) return save.onclick();
    error.textContent = "";
    saving = true;
    byId("times").inert = true;
    download.disabled = save.disabled = true;
    try {
      const body = { gio: editor.read() };
      download.textContent = "Đang lưu…";
      // Text of two people comes back as readable JSON. Anything with files or three people is one binary file.
      const result = await api(base + "/luu", body, { blob: true, timeout: 60000 });
      const binary = result instanceof Blob;
      const file = binary ? result : new Blob([JSON.stringify(result, null, 2) + "\n"], { type: "application/json" });
      const url = URL.createObjectURL(file);
      el("a", { href: url, download: scenarioFilename(lab.phien.ten, binary ? ".kichban" : ".json") }).click();
      setTimeout(() => URL.revokeObjectURL(url), 30000);
      dialog.close();
      toast("Đã lưu tệp. Muốn chỉnh tiếp, hãy mở tệp này.", "ok", 10000);
    } catch (e) {
      error.textContent = e.name === "NetworkError"
        ? e.message + " Các giờ vừa chỉnh vẫn còn. Khi có kết nối, hãy bấm Lưu lại."
        : e.name === "TimeoutError" ? e.message + " Các giờ vừa chỉnh vẫn còn. Bấm Lưu để thử lại." : e.message;
    } finally {
      saving = false;
      download.textContent = "Lưu";
      byId("times").inert = false;
      download.disabled = save.disabled = false;
    }
  };
  let status = lab.kich_ban;
  if (!status) return null;
  const next = byId("nextstep"), all = byId("reveal"), auto = byId("autorun"), note = byId("autonote");
  const noCore = LabCore.chatProgress(lab.core).noCore;
  const lost = "Mất kết nối với Lab. Đã dừng tự chạy. Khi có kết nối, hãy bấm Tự chạy.";
  const now = () => performance.now();
  byId("demo").hidden = false;
  byId("demo-note").hidden = !noCore;
  let busy = false, inflight = false, running = false;
  // Autorun only times the page: it sends the same request as Tin tiếp and nothing marks the session.
  // turn is the step being timed. A voice message that autorun paused stays there to be finished.
  let turn = null;

  function say(message) {
    note.textContent = message;
    note.hidden = !message;
    byId("demo-note").hidden = !!message || !noCore;
  }
  function lock(value) {
    busy = value;
    for (const button of [next, all]) button.setAttribute("aria-disabled", String(value));
  }
  function setRunning(value) {
    running = value;
    auto.textContent = value ? "Tạm dừng" : "Tự chạy";
  }
  function clearTimers() {
    for (const timer of [turn?.timer, turn?.missing, turn?.slow]) clearTimeout(timer);
  }
  function forget() {
    clearTimers();
    if (turn?.voice && !turn.paused) chat.voice("pause", turn.status);
    turn = null;
  }
  // Whether the step still has a voice message to be heard. Chat may not yet have said what the step is.
  const owesVoice = step => !step.heard && !step.status.thu_hoi && (!step.info || !!step.info.voice);
  function stop(message = "") {
    setRunning(false);
    say(message);
    if (!turn || !owesVoice(turn)) return forget();
    clearTimers();
    if (turn.voice) chat.voice("pause", turn.status);
    turn.paused = true;
  }
  // On the last step autorun has stopped by itself, yet looking elsewhere still stops its voice.
  const pause = () => {
    if (running) stop();
    else if (turn && !turn.paused) forget();
  };

  // With three people the bar names the conversation of the latest step.
  function talk() {
    const members = lab.hoi_thoai?.find(c => c.id === status.hoi_thoai)?.thanh_vien;
    return members ? members.map(id => lab.nguoi.find(p => p.id === id).ten) : null;
  }
  function render() {
    const done = status.buoc === status.tong;
    const names = talk();
    const first = el("span", { class: "where" }, "Bước " + status.buoc + "/" + status.tong,
      ...(names ? [" · ", el("bdi", { class: "who-name" }, names[0]), " và ", el("bdi", { class: "who-name" }, names[1])] : []));
    const second = [status.luc && storyDate(status.luc), done && "Đã hiện hết. Bạn có thể nhắn tiếp."].filter(Boolean).join(" · ");
    byId("position").replaceChildren(first, el("span", { class: "when-line" }, second));
    if (done) setRunning(false);
    save.hidden = !done;
    next.hidden = all.hidden = auto.hidden = done;
  }

  async function play(every) {
    const request = { buoc: status.buoc, het: every }, auto = running;
    say("");
    lock(true);
    inflight = true;
    try {
      // By hand, a silent server unlocks the buttons again. The same step sent twice shows once.
      status = await api(base + "/phat", request, running ? { retries: 0, timeout: 15000 }
        : { timeout: every ? 30000 + (status.tong - status.buoc) * 100 : 15000 });
    } catch (e) {
      if (running && (e.name === "NetworkError" || e.name === "TimeoutError")) stop(lost);
      else {
        stop();
        toast(e.message + " Hãy thử lại hoặc tải lại phiên.");
      }
      return;
    } finally {
      inflight = false;
      setTimeout(() => lock(false), 450);
    }
    // Paused while the request was on its way: the step still shows and nothing follows it.
    const timed = running;
    render();
    const switched = chat.show(status);
    if (!auto && !timed) return;
    turn = { status, switched, began: now(), paused: !timed };
    if (timed) waitForChat();
  }

  function waitForChat() {
    const shown = turn;
    shown.missing = setTimeout(() => {
      if (turn === shown) stop("Chat chưa hiện bước " + shown.status.buoc + ". Hãy tải lại trang.");
    }, 5000);
  }

  function after(ms) {
    const shown = turn;
    clearTimeout(shown.timer);
    if (running) shown.timer = setTimeout(() => {
      if (turn !== shown || !running) return;
      turn = null;
      play(false);
    }, ms);
  }
  // Chat shows the step and its pictures: count from here. A voice message is heard to its end.
  function count() {
    if (!turn?.info || turn.counting || turn.paused) return;
    turn.counting = true;
    clearTimeout(turn.slow);
    const ms = stepDelay({ ...turn.info, switched: turn.switched, recall: turn.status.thu_hoi });
    turn.until = now() + ms;
    if (turn.info.voice && !turn.status.thu_hoi) {
      turn.voice = true;
      chat.voice("play", turn.status);
    } else after(ms);
  }
  const heard = {
    "lab-shown"(data) {
      if (!turn || data.buoc !== turn.status.buoc || turn.info) return;
      clearTimeout(turn.missing);
      turn.info = data;
      if (turn.paused) return;   // Only remember what the step is.
      // A picture still loading five seconds after the step does not hold the clock back.
      if (data.loading) turn.slow = setTimeout(count, Math.max(0, turn.began + 5000 - now()));
      else count();
    },
    "lab-loaded"(data) {
      if (data.buoc === turn?.status.buoc) count();
    },
    "lab-voice"(data) {
      if (!turn?.voice || turn.paused || data.buoc !== turn.status.buoc) return;
      if (data.state === "ended" || data.state === "unplayable") {
        turn.voice = false;
        turn.heard = true;
        say("");
        after(data.state === "ended" ? Math.max(1000, turn.until - now()) : 5000);
      } else if (data.state === "blocked") {
        say("Trình duyệt chặn tiếng. Bấm ▶ để nghe" + (running ? ", hoặc Tin tiếp để bỏ qua." : "."));
      } else if (data.state === "paused") {
        say("Tin thoại đang dừng. Bấm ▶ để nghe tiếp" + (next.hidden ? "." : ", hoặc Tin tiếp để bỏ qua."));
      }
      else if (data.state === "playing") say("");
    },
    "lab-user": pause,
  };

  auto.onkeydown = next.onkeydown = event => {
    if (event.repeat && event.key === "Enter") event.preventDefault();
  };
  auto.onclick = event => {
    if (event.detail > 1) return;
    if (running) return stop();
    setRunning(true);
    say("");
    chat.close();
    if (turn?.paused && owesVoice(turn)) {
      turn.paused = false;
      turn.began = now();
      chat.show(turn.status);
      if (turn.voice) chat.voice("play", turn.status);
      else if (turn.info) count();
      else waitForChat();
    } else if (!inflight) return play(false);
  };
  next.onclick = all.onclick = async event => {
    if (event.detail > 1 || busy) return;
    const every = event.currentTarget === all;
    if (every) stop();
    forget();
    chat.close();
    await play(every);
  };
  setRunning(false);
  render();
  return { pause, offline: () => { if (running) stop(lost); }, fromChat: data => heard[data.type]?.(data) };
}

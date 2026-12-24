"use strict";

function scenarioFilename(name) {
  let stem = name.normalize("NFC").replace(/[<>:"/\\|?*\p{Cc}\p{Cf}]/gu, "_")
    .replace(/\.json$/i, "").replace(/^[. ]+|[. ]+$/g, "");
  if (/^(con|prn|aux|nul|com[1-9¹²³]|lpt[1-9¹²³]) *(?:\.|$)/i.test(stem)) stem = "_" + stem;
  const bytes = new TextEncoder();
  while (bytes.encode(stem).length > 240) stem = [...stem].slice(0, -1).join("");
  return (stem || "hoi-thoai") + ".json";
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
  if (minutes < 0) return "Sớm hơn bước trước " + (-minutes) + " phút. Hãy chỉnh lại giờ.";
  if (!minutes) return "Cùng phút với bước trước";
  if (days) return days === 1 ? "Hôm sau" : days + " ngày sau bước trước";
  return "Sau bước trước " + [Math.floor(minutes / 60) + " giờ", minutes % 60 + " phút"]
    .filter(x => !x.startsWith("0 ")).join(" ");
}

function scheduleRows(doc) {
  const names = Object.fromEntries(doc.nguoi.map(p => [p.id, p.ten]));
  const original = doc.su_kien.map(step => step.luc);
  const times = original.slice();
  const fields = doc.su_kien.map((step, i) => {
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
    const action = step.thu_hoi ? " thu hồi tin " + step.thu_hoi.slice(1)
      : step.tra_loi ? " trả lời tin " + step.tra_loi.slice(1) : " gửi tin " + step.tin.slice(1);
    const output = el("output", {});
    const row = el("section", {}, el("b", {}, (i + 1) + ". " + names[step.tu] + action),
      step.xem_truoc ? " · " + step.xem_truoc : null, controls, output);
    controls.oninput = e => {
      if (i && e.target === unit && unit.value !== "1440") at.value = "";
      update(i);
    };
    return { date, amount, unit, at, output, row };
  });

  function fill(i) {
    const { date, amount, unit, at } = fields[i];
    const stamp = times[i];
    if (!i) {
      date.value = stamp.slice(0, 10).split("-").reverse().join("/");
      at.value = stamp.slice(11, 16);
      return;
    }
    const gap = storyMinute(stamp) - storyMinute(times[i - 1]);
    const days = Math.floor(storyMinute(stamp) / 1440) - Math.floor(storyMinute(times[i - 1]) / 1440);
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
  function update(i) {
    const { date, amount, unit, at, output } = fields[i];
    const day = date.value.split("/").reverse().join("-");
    const time = at.value.trim();
    let value;
    if (!i && /^\d{4}-\d\d-\d\d$/.test(day)) value = day + "T" + time;
    if (i && /^-?\d+$/.test(amount.value)) {
      value = storyStamp(storyMinute(times[i - 1]) + Number(amount.value) * Number(unit.value));
      if (value && time) value = value.slice(0, 11) + time;
    }
    const delta = value ? storyMinute(value) - storyMinute(times[i]) : NaN;
    if (!Number.isFinite(delta) || storyStamp(storyMinute(value)) !== value ||
        times.slice(i).some(t => !storyStamp(storyMinute(t) + delta))) {
      invalid.add(i);
      output.className = "invalid";
      output.textContent = "Kiểm tra ngày/tháng/năm, số nguyên và giờ 24 giờ (HH:mm).";
      return;
    }
    invalid.delete(i);
    if (delta) edited.add(i);
    for (let j = i; j < times.length; j++) {
      // Preserve the original seconds and fractions during whole-minute shifts.
      times[j] = storyStamp(storyMinute(times[j]) + delta) + times[j].slice(16);
      if (invalid.has(j)) continue;
      if (j > i && fields[j].at.value) fill(j);
      preview(j);
    }
  }
  fields.forEach((_, i) => { fill(i); preview(i); });
  document.getElementById("times").replaceChildren(...fields.map(f => f.row));
  return {
    dirty: () => invalid.size > 0 || times.some((t, i) => t !== original[i]),
    read() {
      if (invalid.size) throw new Error("Hãy kiểm tra ngày giờ bước " + (Math.min(...invalid) + 1) + ".");
      // Keep untouched precision. Explicit clocks start on the minute, relative gaps
      // inherit the previous seconds. The server orders any remaining sub-minute ties.
      const result = times.slice();
      for (let i = 0; i < times.length; i++) {
        if (!edited.has(i) || times[i] === original[i]) continue;
        const suffix = i && !fields[i].at.value ? result[i - 1].slice(16) : "";
        result[i] = times[i].slice(0, 16) + suffix;
      }
      return result;
    },
  };
}

function setupScenario(sid, lab, refreshChat) {
  const byId = id => document.getElementById(id);
  const base = "/api/kich_ban/" + encodeURIComponent(sid);
  const save = byId("savefile"), dialog = byId("schedule"), download = byId("download");
  const help = byId("schedule-help"), error = byId("saveerror");
  let editor, saving = false;
  save.hidden = false;
  function discard() {
    if (!saving && (!editor?.dirty() || window.confirm("Bỏ các giờ vừa chỉnh?"))) dialog.close();
  }
  byId("times").oninput = () => { error.textContent = ""; };
  byId("cancelsave").onclick = discard;
  dialog.oncancel = event => { event.preventDefault(); discard(); };
  save.onclick = async () => {
    editor = null;
    save.disabled = true;
    download.disabled = true;
    error.textContent = "";
    help.textContent = "Đang lấy các bước…";
    byId("times").replaceChildren();
    dialog.showModal();
    try {
      const doc = await api(base + "/luu");
      editor = scheduleRows(doc);
      help.textContent = "Giờ UTC" + doc.mui_gio + ". Dùng ngày/tháng/năm và giờ 24 giờ. Đổi một bước sẽ dịch các bước sau. Để trống giờ từ bước 2 nếu chỉ cần khoảng cách.";
      download.disabled = false;
    } catch (e) {
      help.textContent = "";
      error.textContent = e.message;
    } finally {
      save.disabled = false;
    }
  };
  download.onclick = async () => {
    saving = true;
    byId("times").inert = true;
    download.disabled = save.disabled = true;
    try {
      const doc = await api(base + "/luu", { gio: editor.read() });
      const file = new Blob([JSON.stringify(doc, null, 2) + "\n"], { type: "application/json" });
      const url = URL.createObjectURL(file);
      el("a", { href: url, download: scenarioFilename(lab.phien.ten) }).click();
      setTimeout(() => URL.revokeObjectURL(url), 30000);
      dialog.close();
      toast("Đã lưu tệp. Muốn chỉnh tiếp, hãy mở tệp này.", "ok");
    } catch (e) {
      error.textContent = e.message;
    } finally {
      saving = false;
      byId("times").inert = false;
      download.disabled = save.disabled = false;
    }
  };
  let status = lab.kich_ban;
  if (!status) return;
  const next = byId("nextstep"), all = byId("reveal");
  byId("demo").hidden = false;
  byId("demo-note").hidden = !LabCore.chatProgress(lab.core).noCore;
  let busy = false;
  function lock(value) {
    busy = value;
    for (const button of [next, all]) button.setAttribute("aria-disabled", String(value));
  }
  function render() {
    const done = status.buoc === status.tong;
    const time = status.luc ? " · " + storyDate(status.luc) : "";
    byId("position").textContent = "Bước " + status.buoc + "/" + status.tong + time +
      (done ? " · Đã hiện hết. Bạn có thể nhắn tiếp." : "");
    save.hidden = !done;
    next.hidden = all.hidden = done;
  }
  next.onkeydown = event => {
    if (event.repeat && event.key === "Enter") event.preventDefault();
  };
  next.onclick = all.onclick = async event => {
    if (event.detail > 1 || busy) return;
    const request = { buoc: status.buoc, het: event.currentTarget === all };
    lock(true);
    try {
      status = await api(base + "/phat", request);
      render();
      refreshChat(status.tin, status.thu_hoi);
    } catch (e) {
      toast(e.message + " Hãy thử lại hoặc tải lại phiên.");
    } finally {
      setTimeout(() => lock(false), 450);
    }
  };
  render();
}

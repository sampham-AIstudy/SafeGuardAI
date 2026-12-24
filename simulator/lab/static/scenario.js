"use strict";

// Edit local calendar values in the file's fixed offset, independent of browser time zone and DST.
function scheduleRows(doc) {
  const names = Object.fromEntries(doc.nguoi.map(p => [p.id, p.ten]));
  const times = doc.su_kien.map(step => step.luc);
  const fields = times.map((time, index) => el("input", {
    type: "datetime-local", value: time.slice(0, 16), required: true,
    "aria-label": "Ngày giờ bước " + (index + 1),
  }));
  const rows = doc.su_kien.map((step, i) => {
    const action = step.thu_hoi ? "thu hồi " + step.thu_hoi : step.tin + (step.tra_loi ? " trả lời " + step.tra_loi : "");
    const input = fields[i];
    input.onchange = () => {
      if (!input.value || input.value.length !== 16) return;
      const delta = Date.parse(input.value + "Z") - Date.parse(times[i].slice(0, 16) + "Z");
      if (!delta) return;
      times[i] = input.value + times[i].slice(16);
      // Carry later intervals forward. Retain seconds and fractions from the original clock.
      for (let j = i + 1; j < times.length; ++j) {
        const shifted = new Date(Date.parse(times[j].slice(0, 16) + "Z") + delta);
        if (shifted.getUTCFullYear() < 1 || shifted.getUTCFullYear() > 9999) break;
        fields[j].value = shifted.toISOString().slice(0, 16);
        times[j] = fields[j].value + times[j].slice(16);
      }
    };
    return el("label", {}, el("span", {}, (i + 1) + ". " + names[step.tu] + " · " + action,
      step.xem_truoc ? el("small", { class: "muted" }, step.xem_truoc) : null), input);
  });
  document.getElementById("times").replaceChildren(...rows);
  return () => fields.map((input, i) => input.value === times[i].slice(0, 16) ? times[i] : input.value);
}

function setupScenario(sid, lab, refreshChat) {
  const byId = id => document.getElementById(id);
  const base = "/api/kich_ban/" + encodeURIComponent(sid);
  const save = byId("savefile"), dialog = byId("schedule"), download = byId("download");
  const help = byId("schedule-help"), error = byId("saveerror");
  let readTimes;
  save.hidden = false;
  byId("cancelsave").onclick = () => dialog.close();
  save.onclick = async () => {
    save.disabled = true;
    download.disabled = true;
    error.textContent = "";
    help.textContent = "Đang lấy các bước…";
    byId("times").replaceChildren();
    dialog.showModal();
    try {
      const doc = await api(base + "/luu");
      readTimes = scheduleRows(doc);
      help.textContent = "Giờ UTC" + doc.mui_gio + ". Đổi giờ một bước sẽ dịch cả các bước sau. Nếu giữ nguyên, tệp giữ đúng khoảng cách ban đầu.";
      download.disabled = false;
    } catch (e) {
      help.textContent = "";
      error.textContent = e.message;
    } finally {
      save.disabled = false;
    }
  };
  download.onclick = async () => {
    download.disabled = save.disabled = true;
    try {
      const doc = await api(base + "/luu", { gio: readTimes() });
      const file = new Blob([JSON.stringify(doc, null, 2) + "\n"], { type: "application/json" });
      const url = URL.createObjectURL(file);
      el("a", { href: url, download: "hoi-thoai.json" }).click();
      setTimeout(() => URL.revokeObjectURL(url), 30000);
      dialog.close();
    } catch (e) {
      error.textContent = e.message;
    } finally {
      download.disabled = save.disabled = false;
    }
  };
  let status = lab.kich_ban;
  if (!status) return;
  const next = byId("nextstep"), all = byId("reveal");
  byId("demo").hidden = false;
  byId("demo-note").hidden = !LabCore.chatProgress(lab.core).noCore;
  function render() {
    const done = status.buoc === status.tong;
    const time = status.luc ? " · " + status.luc.slice(0, 10).split("-").reverse().join("/") + " " + status.luc.slice(11, 16) : "";
    byId("position").textContent = "Bước " + status.buoc + "/" + status.tong + time +
      (done ? " · Đã hiện hết. Bạn có thể nhắn tiếp." : "");
    save.hidden = !done;
    next.hidden = all.hidden = done;
  }
  next.onclick = all.onclick = async event => {
    if (event.detail > 1 || next.disabled) return;
    const request = { buoc: status.buoc, het: event.currentTarget === all };
    next.disabled = all.disabled = true;
    try {
      status = await api(base + "/phat", request);
      render();
      refreshChat();
    } catch (e) {
      toast(e.message + " Hãy thử lại hoặc tải lại phiên.");
    } finally {
      setTimeout(() => { next.disabled = all.disabled = false; }, 450);
    }
  };
  render();
}

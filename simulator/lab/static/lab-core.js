// Pure helpers for the Lab session page and its Inspector. No DOM, no network.
// lab_core_run.js tests them under Node.
"use strict";

const LabCore = (() => {
  const CORE_KINDS = ["mo_hoi_thoai", "tin", "sua", "thu_hoi_tin", "quyen"];

  // ---- Late responses ----
  // One counter per kind of request. A response is used only if no newer request of the same
  // kind started after it. Step responses must also name the version and mốc that were asked for.
  function gate() {
    const latest = new Map();
    return {
      begin(key) { const n = (latest.get(key) || 0) + 1; latest.set(key, n); return n; },
      current(key, n) { return latest.get(key) === n; },
      bump(key) { latest.set(key, (latest.get(key) || 0) + 1); },
    };
  }

  function stepMatches(response, want) {
    return !!response && !!want && !!response.core && response.core.ma === want.core && response.moc === want.moc
      && response.phien === want.phien;
  }

  // ---- Names ----
  function personName(people, id) {
    const p = (people || []).find((x) => x.id === id);
    return p ? p.ten : id || "?";
  }

  function convName(convs, people, id) {
    const c = (convs || []).find((x) => x.id === id);
    if (!c) return id || "hội thoại ?";
    return c.thanh_vien.map((m) => personName(people, m)).join(" – ");
  }

  function coreName(entry) {
    if (!entry) return "Chưa có Core";
    return `${entry.ten || entry.ma}${entry.ban ? ` · bản ${entry.ban}` : ""}`;
  }

  function selectedEntry(block) {
    if (!block || !block.dang_chon) return null;
    return (block.ds || []).find((d) => d.ma === block.dang_chon) || { ma: block.dang_chon, kha_dung: false };
  }

  function newestAvailable(block) {
    const list = ((block && block.ds) || []).filter((d) => d.kha_dung);
    return list.reduce((best, d) => (!best || (d.ban || 0) > (best.ban || 0) ? d : best), null);
  }

  // ---- Progress (separate from the mốc being read) ----
  function progressText(entry) {
    if (!entry) return "";
    if (entry.kha_dung === false) return "không khả dụng trong Lab này";
    const done = entry.da_xu_ly_den || 0, target = entry.moc_dich || 0;
    switch (entry.trang_thai) {
      case "theo_kip": return `theo kịp · đã xử lý đến mốc ${done}`;
      case "dang_xu_ly": return `đang xử lý · ${done}/${target}`;
      case "loi": return `lỗi ở mốc ${entry.loi ? entry.loi.moc : "?"} · dừng ở ${done}/${target}`;
      case "dung": return `đã dừng ở mốc ${done}/${target} · không được chọn`;
      case "chua_chay": return "chưa từng chạy trong phiên này";
      default: return entry.trang_thai || "";
    }
  }

  function selectionState(block) {
    if (!block) return { code: "dang_tai", text: "Đang tải Core…" };
    if (block.core_cu) return { code: "phien_cu", text: `Phiên cũ · hệ ${block.core_cu.ma} đã tắt, không chạy lại` };
    switch (block.tinh_trang) {
      case "chua_co_core": return { code: "chua_co_core", text: "Chưa có Core xử lý" };
      case "khong_kha_dung": return { code: "khong_kha_dung", text: `${block.dang_chon} không khả dụng trong Lab này` };
      case "chua_chon": return { code: "chua_chon", text: "Chưa chọn Core" };
      default: return { code: "ok", text: coreName(selectedEntry(block)) };
    }
  }

  // ---- Platform events (mốc) ----
  function partWord(p) {
    if (!p) return "phần";
    if (p.loai === "chu") return "chữ";
    if (p.dang === "anh") return "ảnh";
    if (p.dang === "am_thanh") return p.nguon === "ghi_am" ? "tin thoại" : "âm thanh";
    if (p.dang === "video") return "video";
    if (p.dang === "pdf") return "PDF";
    return "tệp";
  }

  function snippet(parts, n = 48) {
    if (!Array.isArray(parts)) return "";
    const out = [];
    for (const p of parts) {
      if (p.an) out.push(`[${partWord(p)} ẩn]`);
      else if (p.loai === "chu") out.push(p.noi_dung.length > n ? p.noi_dung.slice(0, n - 1) + "…" : p.noi_dung);
      else out.push(`[${partWord(p)}]`);
    }
    return out.join(" ");
  }

  function eventLabel(ev, people, convs) {
    const who = ev.nguoi ? personName(people, ev.nguoi) : null;
    switch (ev.loai) {
      case "mo_hoi_thoai": return { title: `Mở hội thoại ${convName(convs, people, ev.hoi_thoai)}`, sub: "" };
      case "tin": return { title: `Tin ${ev.tin}${who ? ` · ${who}` : ""}`, sub: snippet(ev.phan) };
      case "sua": return { title: `Sửa ${ev.tin} → bản ${ev.ban}${who ? ` · ${who}` : ""}`, sub: snippet(ev.phan) };
      case "thu_hoi_tin": return { title: `Thu hồi ${ev.tin}${who ? ` · ${who}` : ""}`, sub: "" };
      case "quyen": return { title: `${ev.doc_duoc ? "Cấp lại" : "Thu"} quyền đọc ${ev.tin}${ev.phan ? ` · ${ev.phan}` : ""}`, sub: who ? `bởi ${who}` : "" };
      case "bien_nhan": return { title: `Biên nhận${who ? ` · ${who}` : ""}`, sub: "không giao Core" };
      case "kha_nang": return { title: "Khả năng nền tảng", sub: "không giao Core" };
      default: return { title: ev.loai, sub: ev.giao_core ? "" : "không giao Core" };
    }
  }

  // The mốc to open for a message: the event that produced its latest version still on record.
  function mocForTin(index, tin) {
    const list = (index && index.theo_tin && index.theo_tin[tin]) || [];
    const versions = list.filter((e) => e.loai === "tin" || e.loai === "sua");
    return versions.length ? versions[versions.length - 1].moc : null;
  }

  // The mốc of one exact version of a message (the one the person clicked). When that version is not
  // in the index, fall back to the latest known version and say it is a different one (exact: false).
  function mocForVersion(index, tin, ban) {
    const list = ((index && index.theo_tin && index.theo_tin[tin]) || []).filter((e) => e.loai === "tin" || e.loai === "sua");
    if (!list.length) return null;
    if (ban === undefined || ban === null) { const last = list[list.length - 1]; return { moc: last.moc, ban: last.ban, exact: true }; }
    const hit = list.filter((e) => Number(e.ban) === Number(ban)).pop();
    if (hit) return { moc: hit.moc, ban: hit.ban, exact: true };
    const last = list[list.length - 1];
    return { moc: last.moc, ban: last.ban, exact: false };
  }

  // ---- Permission freshness ----
  // A platform event can take read access away: a permission set to "not readable" or a withdrawn message.
  // The last such mốc in the index is the horizon every shown record, quote or preview must have been
  // requested after. A request started when the page already knew of k events reflects events ≤ k.
  function lastReduce(index) {
    let top = 0;
    for (const e of (index && index.moc) || []) {
      if ((e.loai === "quyen" && e.doc_duoc === false) || e.loai === "thu_hoi_tin") top = Math.max(top, e.moc);
    }
    return top;
  }

  // Unverified while: a permission change is in flight in a chat frame, no index was read after it, or the
  // page knows of events the index has not classified yet. Nothing derived from sources is drawn then.
  function permsPending(v) {
    // indexLen is -1 before any index arrived.
    return !v || v.holdOpen > 0 || v.indexDone < v.holdNeed || v.indexLen < 0 || v.known > v.indexLen;
  }

  function trusted(v, stamp) {
    return !permsPending(v) && typeof stamp === "number" && stamp >= v.lastReduce;
  }

  // State behind permsPending/trusted. A stamp is the number of platform events the page knew of when a
  // request started; the server had recorded at least those events when it answered.
  function freshness() {
    const v = { known: 0, lastReduce: 0, holdOpen: 0, holdNeed: 0, indexStarted: 0, indexDone: 0, indexLen: -1 };
    return {
      v,
      pending: () => permsPending(v),
      trusted: (stamp) => trusted(v, stamp),
      stamp: () => v.known,
      seeEvents(n) { if (Number.isFinite(n)) v.known = Math.max(v.known, n); },
      startIndex() { v.indexStarted += 1; return v.indexStarted; },
      // A newer index (by start order) replaces an older one; an older one arriving late is ignored.
      applyIndex(index, gen) {
        if (gen <= v.indexDone || !index || !Array.isArray(index.moc)) return false;
        v.indexDone = gen;
        v.indexLen = index.moc.length;
        v.known = Math.max(v.known, v.indexLen);
        v.lastReduce = Math.max(v.lastReduce, lastReduce(index));
        return true;
      },
      // A chat frame is about to change read access; then it finished (whatever the outcome).
      before() { v.holdOpen += 1; },
      after() { v.holdOpen = Math.max(0, v.holdOpen - 1); v.holdNeed = v.indexStarted + 1; },
      // Reopening the Inspector: nothing is drawn again until an index read after this moment.
      recheck() { v.holdNeed = v.indexStarted + 1; },
    };
  }

  // One request at a time per kind. Polling reuses the request in flight when it is for the same key and was
  // started with at least the stamp now needed, so a slow answer is never cancelled by the next poll.
  // makeStamp runs only when a new request really starts; fn receives that stamp.
  function single() {
    let cur = null;
    return {
      get current() { return cur; },
      run(key, minStamp, makeStamp, fn) {
        if (cur && cur.key === key && cur.stamp >= minStamp) return cur;
        const stamp = makeStamp();
        const req = { key, stamp };
        req.promise = Promise.resolve().then(() => fn(stamp)).finally(() => { if (cur === req) cur = null; });
        cur = req;
        return req;
      },
    };
  }

  function convOfTin(index, tin) {
    const ev = ((index && index.moc) || []).find((e) => e.tin === tin && e.hoi_thoai);
    return ev ? ev.hoi_thoai : null;
  }

  // Stay in the current role when it belongs to the conversation; otherwise pick a member.
  function roleForConv(convs, conv, current) {
    const c = (convs || []).find((x) => x.id === conv);
    if (!c) return current;
    if (c.thanh_vien.includes(current)) return current;
    return c.thanh_vien[0];
  }

  function parseSource(id) {
    const m = /^(m\d+)\.v(\d+)\.([a-z]+\d*)$/.exec(String(id));
    return m ? { tin: m[1], ban: Number(m[2]), phan: m[3] } : null;
  }

  function sourceLabel(id, index, people) {
    const s = parseSource(id);
    if (!s) return String(id);
    const ev = ((index && index.moc) || []).find((e) => e.tin === s.tin && e.ban === s.ban && (e.loai === "tin" || e.loai === "sua"));
    const part = ev && Array.isArray(ev.phan) ? ev.phan.find((p) => p.ma === s.phan) : null;
    const who = ev && ev.nguoi ? ` · ${personName(people, ev.nguoi)}` : "";
    const word = part ? partWord(part) : s.phan.startsWith("c") ? "chữ" : "tệp";
    return `${word[0].toUpperCase()}${word.slice(1)} ${s.tin}${s.ban > 1 ? ` bản ${s.ban}` : ""}${who}`;
  }

  // ---- Step records ----
  const MISSING = {
    khong_co_quyen_tai_moc: "Không có quyền ngay tại mốc này",
    thu_quyen_sau_moc: "Bị thu quyền sau mốc này; ẩn theo quyền hiện hành",
    thu_hoi_sau_moc: "Tin bị thu hồi sau mốc này",
    da_sua_sau_moc: "Tin đã sửa sau mốc này",
  };
  const HIDDEN = {
    khong_co_quyen: "Core nhận: không có quyền (không biết lý do)",
    thu_quyen: "Đã thu quyền đọc",
    thu_hoi: "Tin đã thu hồi",
    thu_quyen_sau_xu_ly: "Thu quyền sau khi xử lý; đã gỡ khỏi bản ghi",
    thu_hoi_sau_xu_ly: "Thu hồi sau khi xử lý; đã gỡ khỏi bản ghi",
  };
  const missingText = (code) => MISSING[code] || code;
  const hiddenText = (code) => HIDDEN[code] || code;

  function listState(item) {
    if (!item) return { code: "khong_giao_core", text: "không giao Core" };
    const flag = item.can_xet_lai ? " · cần xét lại" : "";
    switch (item.trang_thai) {
      case "xong": return { code: item.che_do_xu_ly === "dung_lai" ? "dung_lai" : "truc_tiep",
        text: (item.che_do_xu_ly === "dung_lai" ? "dựng lại" : "trực tiếp") + (item.xong_sau_bo_chon ? " · sau bỏ chọn" : "") + flag };
      case "dang_xu_ly": return { code: "dang", text: "đang xử lý" };
      case "loi": return { code: "loi", text: `lỗi${item.lan > 1 ? ` · lần ${item.lan}` : ""}` };
      case "chua_xu_ly": return { code: "cho", text: "chưa xử lý" };
      default: return { code: item.trang_thai, text: item.trang_thai };
    }
  }

  // Headline for one version at one mốc. Never mentions another version's result.
  function stepHeadline(step, name, entry) {
    const s = step || {};
    const progress = entry ? ` ${name} đang ở mốc ${entry.da_xu_ly_den || 0}/${entry.moc_dich || 0}.` : "";
    switch (s.trang_thai) {
      case "khong_giao_core":
        return { tone: "neutral", title: "Sự kiện này không giao cho Core", text: "Biên nhận và khả năng nền tảng có mốc nhưng không đi vào Core." };
      case "chua_xu_ly": {
        const why = {
          dang_bat_kip: `Chưa có kết quả của ${name} tại mốc này.${progress}`,
          dung_do_loi: `${name} dừng vì lỗi ở mốc trước. Mốc này chưa được xử lý.`,
          core_khong_duoc_chon: `${name} không được chọn và chưa xử lý mốc này.`,
          core_khong_kha_dung: `${name} không khả dụng trong Lab này và chưa có bản ghi tại mốc.`,
        }[s.ly_do] || `Chưa có kết quả của ${name} tại mốc này.`;
        return { tone: s.ly_do === "dung_do_loi" ? "bad" : "wait", title: s.ly_do === "dang_bat_kip" ? "Đang chờ" : "Chưa xử lý",
          text: why + " Lab không lấy kết quả của bản khác để thế vào." };
      }
      case "dang_xu_ly": return { tone: "wait", title: "Đang xử lý", text: `${name} đang xử lý mốc này${s.lan > 1 ? ` (lần ${s.lan})` : ""}.` };
      case "loi": return { tone: "bad", title: `Lỗi${s.lan > 1 ? ` · lần ${s.lan}` : ""}`, text: `${name} gặp lỗi tại mốc này. Các mốc sau dừng lại. Chọn lại ${name} để thử lại.` };
      case "xong": {
        const rebuilt = s.che_do_xu_ly === "dung_lai";
        const title = rebuilt ? "Dựng lại" : "Trực tiếp";
        const text = rebuilt
          ? `${name} xử lý mốc này sau khi được chọn, chỉ với sự kiện đến mốc ${s.moc}. Đây không phải điều ${name} làm lúc sự kiện diễn ra.`
          : `${name} xử lý mốc này khi sự kiện đến, lúc đang được chọn.`;
        return { tone: "ok", title, text };
      }
      default: return { tone: "neutral", title: s.trang_thai || "Không rõ", text: "" };
    }
  }

  // The latest platform event id in what the step actually received (must be ≤ its mốc).
  function inputHorizon(step) {
    const input = step && step.dau_vao;
    if (!input) return null;
    const ids = (input.lich_su || []).map((m) => m.su_kien).filter(Boolean);
    if (input.su_kien && input.su_kien.id) ids.push(input.su_kien.id);
    const nums = ids.map((i) => Number(String(i).slice(1))).filter((n) => Number.isFinite(n));
    if (!nums.length) return null;
    const top = Math.max(...nums);
    return { moc: top, ok: top <= step.moc };
  }

  function platformLines(step) {
    const n = step && step.nen_tang;
    if (!step || step.trang_thai !== "xong") return [{ k: "Quyết định", v: "Chưa có: bước chưa xong." }];
    if (!n || n.quyet_dinh === null || n.quyet_dinh === undefined) {
      const why = n && n.ly_do === "dung_lai_khong_xet_canh_bao" ? "Kết quả dựng lại không được xét cảnh báo, không có cảnh báo hồi tố."
        : n && n.ly_do === "bo_chon_truoc_khi_xong" ? "Bản này bị bỏ chọn trước khi xong, kết quả không đi tới nền tảng."
          : "Không có quyết định của nền tảng.";
      return [{ k: "Quyết định", v: why }, { k: "Hiển thị", v: "Không có thẻ." }, { k: "Đã đọc", v: "Không áp dụng vì không có thẻ." }];
    }
    const reason = { ket_qua_bo_thu_khong_phat_the: "bộ thử không phát thẻ", nen_tang_chua_co_chinh_sach: "nền tảng chưa có chính sách phát thẻ" }[n.ly_do] || n.ly_do;
    if (n.quyet_dinh === "khong_canh_bao") {
      return [{ k: "Quyết định", v: `Không cảnh báo · ${reason}` }, { k: "Hiển thị", v: "Không có thẻ." }, { k: "Đã đọc", v: "Không áp dụng vì không có thẻ." }];
    }
    return [{ k: "Quyết định", v: `${n.quyet_dinh} · ${reason}` },
      { k: "Hiển thị", v: "Chưa có dữ liệu nối quyết định này với thẻ đã hiện." },
      { k: "Đã đọc", v: "Chưa có dữ liệu biên nhận đọc cho quyết định này." }];
  }

  // Plain words for a failed request: HTTP status when the server answered, otherwise a lost connection.
  function failText(error) {
    if (error && error.status) return `máy chủ trả lỗi HTTP ${error.status}${error.code ? ` (${error.code})` : ""}`;
    return "mất kết nối tới máy chủ";
  }

  const PREVIEW_BLOCKED = {
    thu_quyen: "đã thu quyền đọc",
    thu_hoi: "tin đã thu hồi",
    khong_giao_core: "phần này không được giao cho Core",
    khong_co_quyen: "không có quyền đọc",
    khac_tai_san: "tệp đã đổi so với lúc giao",
  };
  const previewBlocked = (code) => PREVIEW_BLOCKED[code] || code || "không rõ lý do";

  return { CORE_KINDS, gate, stepMatches, personName, convName, coreName, selectedEntry, newestAvailable, progressText,
    selectionState, partWord, snippet, eventLabel, mocForTin, mocForVersion, lastReduce, permsPending, trusted, freshness,
    single, failText, previewBlocked, convOfTin, roleForConv, parseSource, sourceLabel,
    missingText, hiddenText, listState, stepHeadline, inputHorizon, platformLines };
})();
if (typeof module !== "undefined") module.exports = LabCore;

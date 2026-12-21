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

  // ---- Permission revision (#9076 contract, docs/project/lab-phien-core.md §4) ----
  // Every response under /api/lab/{sid}/ carries N, the number of platform events the server had recorded when
  // it checked read access: header X-Lab-Revision and top-level phien_ban_quyen (also on 403/404). A missing or
  // contradictory number counts as no number.
  function revisionOf(header, body) {
    const h = header === null || header === undefined || String(header).trim() === "" ? null : Number(header);
    const b = body && typeof body === "object" && "phien_ban_quyen" in body ? Number(body.phien_ban_quyen) : null;
    const okH = Number.isInteger(h) && h >= 0, okB = Number.isInteger(b) && b >= 0;
    if (h !== null && !okH) return null;
    if (b !== null && !okB) return null;
    if (okH && okB) return h === b ? h : null;
    return okH ? h : okB ? b : null;
  }

  // Page-side gate (#9131). "clock" orders request starts and data arrivals in this page. A piece of data
  // {rev, at} (at = clock when it arrived) may be drawn only when:
  //  - rev is the largest N seen in any response (a newer event may have taken access away);
  //  - a response to a request started after the data arrived reported that same N (the confirmation);
  //  - the newest such confirmation was SENT less than validMs - marginMs ago (monotonic clock). Validity counts
  //    from the send, so a confirmation that comes back late does not extend it. The margin (#9155) leaves room for
  //    a late timer and the frame that follows it: the page hides content at send + 450 ms so that it is gone from
  //    every frame before send + 500 ms, even with no answer at all (the page runs a timer and checks each frame);
  //  - it arrived after the last forced invalidation (a 403, reopening the Inspector, a chat frame changing access);
  //  - no access change is in flight in a chat frame, and the Lab itself is not refused (blocked).
  function revisions(validMs = 500, marginMs = 50) {
    const v = { max: -1, confAt: 0, confSent: -Infinity, floor: 0, clock: 0, hold: 0, blocked: false };
    const limit = validMs - marginMs;
    const fresh = (now) => now < v.confSent + limit;
    return {
      v,
      validMs,
      marginMs,
      tick() { v.clock += 1; return v.clock; },
      // A response with a number to a request started at page clock startedAt, sent at wall time sentAt.
      // Returns "grew", "same", "old" or "none".
      see(rev, startedAt, sentAt) {
        if (!Number.isInteger(rev)) return "none";
        if (rev > v.max) { v.max = rev; v.confAt = startedAt; v.confSent = sentAt; return "grew"; }
        if (rev < v.max) return "old";
        if (startedAt > v.confAt) v.confAt = startedAt;
        if (sentAt > v.confSent) v.confSent = sentAt;
        return "same";
      },
      // Clock time at which what is drawn now leaves the page if no newer confirmation was sent (send + 450 ms).
      until() { return v.confSent + limit; },
      invalidate() { v.clock += 1; v.floor = v.clock; },
      before() { v.hold += 1; this.invalidate(); },
      after() { v.hold = Math.max(0, v.hold - 1); this.invalidate(); },
      block(on) { v.blocked = !!on; this.invalidate(); },
      stale: (m) => !m || m.rev !== v.max || m.at <= v.floor,
      ok(m, now) { return !!m && !v.blocked && v.hold === 0 && m.rev === v.max && v.confAt > m.at && m.at > v.floor && fresh(now); },
      // Why data is not drawn, for the message shown instead: "chan" (Lab access refused), "giu" (access change in
      // flight), "cu" (older N or invalidated: read again), "cho" (waiting for a check sent after arrival),
      // "mat" (the last check was sent more than validMs - marginMs ago).
      why(m, now) {
        if (v.blocked) return "chan";
        if (v.hold > 0) return "giu";
        if (!m || m.rev !== v.max || m.at <= v.floor) return "cu";
        if (!(v.confAt > m.at)) return "cho";
        if (!fresh(now)) return "mat";
        return null;
      },
    };
  }

  // A 403 without a permission number refuses the whole Lab page (operator access lost, wrong host): nothing can
  // be read, so the page stops asking and probes again with a growing, bounded wait (ms).
  const DENY_WAITS = [2000, 4000, 8000, 16000, 30000];
  function denyWait(tries) { return DENY_WAITS[Math.min(Math.max(0, tries), DENY_WAITS.length - 1)]; }

  // One request at a time per kind. Polling reuses the request in flight when it is for the same key and was
  // started with at least the stamp now needed, so a slow answer is never cancelled by the next poll.
  // makeStamp runs only when a new request really starts; fn receives that stamp. A request older than maxAge ms
  // is no longer reused (a stuck answer must not block fresh reads), but it may still complete.
  function single(maxAge = Infinity, clock = () => Date.now()) {
    let cur = null;
    return {
      get current() { return cur; },
      run(key, minStamp, makeStamp, fn) {
        if (cur && cur.key === key && cur.stamp >= minStamp && clock() - cur.born <= maxAge) return cur;
        const stamp = makeStamp();
        const req = { key, stamp, born: clock() };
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
    khong_co_quyen_tai_moc: "Chưa được cấp quyền đọc từ lúc gửi đến mốc này",
    thu_quyen_tai_moc: "Đã có quyền rồi bị rút, đến mốc này chưa được cấp lại",
    thu_quyen_sau_moc: "Bị thu quyền sau mốc này; ẩn theo quyền hiện hành",
    thu_hoi_sau_moc: "Tin bị thu hồi sau mốc này",
    da_sua_sau_moc: "Tin đã sửa sau mốc này",
  };
  const HIDDEN = {
    khong_co_quyen: "Core nhận: không có quyền",
    thu_quyen: "Đã thu quyền đọc",
    thu_hoi: "Tin đã thu hồi",
    thu_quyen_sau_xu_ly: "Thu quyền sau khi xử lý; đã gỡ khỏi bản ghi",
    thu_hoi_sau_xu_ly: "Thu hồi sau khi xử lý; đã gỡ khỏi bản ghi",
  };
  const missingText = (code) => MISSING[code] || code;
  const hiddenText = (code) => HIDDEN[code] || code;

  // Why a part the processor received as an:"khong_co_quyen" was unreadable: match tin, ban and phan exactly in
  // the step's own thieu_nguon (§5.3). Returns the reason code or null when the step does not say.
  function missingFor(step, tin, ban, phan) {
    const hit = ((step && step.thieu_nguon) || []).find((m) => m.tin === tin && Number(m.ban) === Number(ban) && m.phan === phan);
    return hit ? hit.ly_do : null;
  }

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
    if (error && error.code === "khong_co_phien_ban_quyen") return "phản hồi thiếu hoặc mâu thuẫn số phiên bản quyền";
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
    selectionState, partWord, snippet, eventLabel, mocForTin, mocForVersion, revisionOf, revisions, denyWait, missingFor,
    single, failText, previewBlocked, convOfTin, roleForConv, parseSource, sourceLabel,
    missingText, hiddenText, listState, stepHeadline, inputHorizon, platformLines };
})();
if (typeof module !== "undefined") module.exports = LabCore;

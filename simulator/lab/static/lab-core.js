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
  // da_xu_ly_den counts every platform event (receipts too), while the strip shows only mốc given to Core. With the
  // list of Core mốc (coreMocs) progress is counted in those mốc, so it matches the strip ("7/11 mốc"). Without the
  // list (index not loaded yet) no count is shown rather than the raw event number.
  function progressText(entry, coreMocs) {
    if (!entry) return "";
    if (entry.kha_dung === false) return "không khả dụng trong Lab này";
    const known = Array.isArray(coreMocs);
    const upTo = (n) => (coreMocs || []).filter((m) => m <= n).length;
    const count = known ? ` · ${upTo(entry.da_xu_ly_den || 0)}/${upTo(entry.moc_dich || 0)} mốc` : "";
    switch (entry.trang_thai) {
      case "theo_kip": return `theo kịp${count}`;
      case "dang_xu_ly": return `đang xử lý${count}`;
      case "loi": return `lỗi ở mốc ${entry.loi ? entry.loi.moc : "?"}${count ? ` · dừng ở${count.slice(2)}` : ""}`;
      case "dung": return `đã dừng${count}${entry.dang_chon ? "" : " · không được chọn"}`;
      case "loi_ghi": return `tạm dừng: chưa ghi được kho${count}`;
      case "loi_chay": return `dừng vì lỗi khi chạy${count}`;
      case "chua_chay": return "chưa từng chạy trong phiên này";
      case "lech": return "dừng: dữ liệu lệch";
      default: return entry.trang_thai || "";
    }
  }

  // A normal Lab with no Core answers core: {} (only phien_ban_quyen on /core). Then the page shows Chat only:
  // no Core control, strip, timeline view, Inspector or prompt (#9200).
  function hasCore(block) {
    return !!block && (!!block.che_do_lab || !!block.core_cu);
  }

  // Sessions with nothing left to run or to read here: a retired system ("cu"), or only the technical test processors
  // while this Lab runs without them ("thu"). The page then shows Chat and one line saying so. Opened again in the
  // test mode, a "thu" session shows its Core controls and saved records as before.
  const TEST_CORE = /^thu-[a-z]$/;
  function chatOnly(block) {
    if (!block) return null;
    if (block.core_cu) return "cu";
    const listed = block.ds || [];
    return TEST_CORE.test(block.dang_chon || "") && listed.every((d) => d.kha_dung === false && TEST_CORE.test(d.ma)) ? "thu" : null;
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

  // ---- Permission revision (#9076 contract, docs/lab/session-contract.md §4) ----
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
    thieu_nguon: "Core không nhận phần này",
    khong_co_quyen: "Core nhận: không có quyền",   // Steps stored before #9409.
    thu_quyen: "Đã thu quyền đọc",
    thu_hoi: "Tin đã thu hồi",
    thu_quyen_sau_xu_ly: "Thu quyền sau khi xử lý; đã gỡ khỏi bản ghi",
    thu_hoi_sau_xu_ly: "Thu hồi sau khi xử lý; đã gỡ khỏi bản ghi",
  };
  const missingText = (code) => MISSING[code] || code;
  const hiddenText = (code) => HIDDEN[code] || code;

  // Why a part the processor received as an:"thieu_nguon" (or "khong_co_quyen" in steps stored before #9409) was
  // missing: match tin, ban and phan exactly in the step's own thieu_nguon (§5.3). Returns the reason code or null when the step does not say.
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
  function stepHeadline(step, name, entry, coreMocs) {
    const s = step || {};
    const progress = entry ? ` ${name}: ${progressText(entry, coreMocs)}.` : "";
    switch (s.trang_thai) {
      case "khong_giao_core":
        return { tone: "neutral", title: "Sự kiện này không giao cho Core", text: "Biên nhận và khả năng nền tảng có mốc nhưng không đi vào Core." };
      case "chua_xu_ly": {
        const why = {
          dang_bat_kip: `Chưa có kết quả của ${name} tại mốc này.${progress}`,
          lich_su_chung_cu: "Bản cũ dùng chung lịch sử. Chọn bản này để xử lý lại riêng từng cuộc.",
          dung_do_loi: `${name} dừng vì lỗi ở mốc trước. Mốc này chưa được xử lý.`,
          core_khong_duoc_chon: `${name} không được chọn và chưa xử lý mốc này.`,
          core_khong_kha_dung: `${name} không khả dụng trong Lab này và chưa có bản ghi tại mốc.`,
        }[s.ly_do] || `Chưa có kết quả của ${name} tại mốc này.`;
        return { tone: s.ly_do === "dung_do_loi" ? "bad" : "wait", title: s.ly_do === "dang_bat_kip" ? "Đang chờ" : "Chưa xử lý",
          text: why + " Lab không lấy kết quả của bản khác để thế vào." };
      }
      case "dang_xu_ly": return { tone: "wait", title: "Đang xử lý", text: `${name} đang xử lý mốc này${s.lan > 1 ? ` (lần ${s.lan})` : ""}.` };
      case "loi": return { tone: "bad", title: `Lỗi${s.lan > 1 ? ` · lần ${s.lan}` : ""}`, text: `${name} gặp lỗi tại mốc này. Các mốc sau của cuộc này tạm dừng. Chọn lại ${name} để thử lại.` };
      case "xong": {
        const rebuilt = s.che_do_xu_ly === "dung_lai";
        const title = rebuilt ? "Dựng lại" : "Trực tiếp";
        const text = rebuilt
          ? `Xử lý sau khi chọn bản, chỉ với sự kiện đến mốc ${s.moc}. Không phải lúc sự kiện diễn ra.`
          : "Xử lý lúc sự kiện đến, khi bản này đang được chọn.";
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

  // ---- Platform decision for the selected version, as two separate rows (#9200, #9217) ----
  // The platform records at most one decision per (version, mốc), made either while the version rebuilt history
  // (dung_lai: recorded only, never sent into Chat) or when the event arrived (truc_tiep). Both rows are always
  // shown so the reader sees which one is empty and why.
  const DECISION_WHY = { ket_qua_bo_thu_khong_phat_the: "bộ thử không phát thẻ", nen_tang_chua_co_chinh_sach: "nền tảng chưa có chính sách phát thẻ" };
  function decisionText(n) {
    if (!n || n.quyet_dinh === null || n.quyet_dinh === undefined) return null;
    const what = n.quyet_dinh === "khong_canh_bao" ? "Không cảnh báo" : n.quyet_dinh === "canh_bao" ? "Cảnh báo" : String(n.quyet_dinh);
    return { v: what, why: DECISION_WHY[n.ly_do] || n.ly_do || "" };
  }
  function platformRows(step) {
    if (!step || step.trang_thai !== "xong") return { pending: "Chưa có: bước chưa xong.", rows: [] };
    const n = step.nen_tang;
    const d = decisionText(n);
    const mode = (n && n.che_do_xu_ly) || step.che_do_xu_ly;
    const sent = n && n.phat_vao_chat ? "Có gửi vào Chat." : "Chỉ ghi lại, không gửi vào Chat, không có cảnh báo hồi tố.";
    const none = step.ly_do_chua_xet === "bo_chon_truoc_khi_xong" ? "Không có · bản này bị bỏ chọn trước khi xong"
      : step.ly_do_chua_xet === "dung_lai_khong_xet_canh_bao" ? "Không có · kết quả dựng lại không được xét cảnh báo, không có cảnh báo hồi tố"
        : "Không có quyết định";
    const rebuilt = mode === "dung_lai";
    const row = (k, mine) => {
      if (mine && d) return { k, v: d.v, note: [d.why, k === "Dựng lại" ? sent : n && n.phat_vao_chat === false ? "Không gửi vào Chat." : ""].filter(Boolean).join(" · ") };
      if (mine) return { k, v: none, note: "" };
      return { k, v: k === "Trực tiếp" ? "Không có · lúc sự kiện đến chưa chọn bản này" : "Không có · mốc này xử lý trực tiếp", note: "", empty: true };
    };
    return { pending: null, rows: [row("Dựng lại", rebuilt), row("Trực tiếp", !rebuilt)] };
  }

  // ---- Strip and timeline cells (content-free) ----
  // From one platform event of the index and the selected version's /buoc row: no text, no snippet, only kinds,
  // flags and statuses. inp: "ok" | "part" (some part of the whole input, history included, was missing at processing
  // or removed after it) | "chua_ro" (finished, but the missing count is not known yet) | "none" (not processed) |
  // "dang" | "loi" | "na". The missing count comes from the server (/buoc so_thieu, the same refinement as the
  // detail's thieu_nguon), never from the event alone: "ok" is only claimed when that count is 0.
  // as: "co" | "khong" | "xet" (needs re-review: the value is not shown) | "none"; pf: "canh_bao" | "khong" | "none".
  function cells(ev, item) {
    const kinds = ev && ev.giao_core;
    if (!kinds) return { inp: "na", as: "none", pf: "none", re: false, rv: false, st: "khong_giao_core" };
    const st = item ? item.trang_thai : "chua_xu_ly";
    const hiddenPart = Array.isArray(ev.phan) && ev.phan.some((p) => p && p.an);
    const removed = !!(item && item.an_sau_xu_ly && item.an_sau_xu_ly.length);
    const missing = item && Number.isInteger(item.so_thieu) ? item.so_thieu : null;
    const inp = st === "xong" ? (hiddenPart || removed || missing > 0 ? "part" : missing === 0 ? "ok" : "chua_ro")
      : st === "dang_xu_ly" ? "dang" : st === "loi" ? "loi" : "none";
    const rv = !!(item && item.can_xet_lai);
    const as = st !== "xong" ? "none" : rv ? "xet" : item.nhan_dinh && item.nhan_dinh.co ? "co" : item.nhan_dinh ? "khong" : "none";
    const n = item && item.nen_tang;
    const pf = !n || n.quyet_dinh === null || n.quyet_dinh === undefined ? "none" : n.quyet_dinh === "khong_canh_bao" ? "khong" : "canh_bao";
    return { inp, as, pf, re: !!(item && item.che_do_xu_ly === "dung_lai"), rv, st };
  }

  // Words for the same cells (tooltips, timeline rows and screen readers).
  const CELL_WORDS = {
    inp: { ok: "đủ phần", part: "có phần thiếu/gỡ", chua_ro: "chưa rõ thiếu phần", none: "chưa xử lý", dang: "đang xử lý", loi: "lỗi", na: "không giao Core" },
    as: { co: "có nhận định", khong: "không có nhận định", xet: "cần xét lại", none: "—" },
    pf: { canh_bao: "cảnh báo", khong: "không cảnh báo", none: "không có quyết định" },
  };
  const cellWord = (lane, code) => (CELL_WORDS[lane] && CELL_WORDS[lane][code]) || code;

  // When the selected version was chosen: after mốc lan_chon.tai_moc. This is only the moment of choosing. It does
  // not say how any mốc was processed: a version chosen again keeps the mốc it already processed live (A→B→A).
  function cutAt(block) {
    const at = block && block.lan_chon && block.lan_chon.tai_moc;
    return Number.isInteger(at) && block.dang_chon ? at : null;
  }

  function codeChanged(block) {
    return !!block && block.lan_chon?.ly_do === "ma_core_doi";
  }

  // That number counts every platform event, receipts too. A sentence names the last mốc the reader can see before it:
  // the strip and the list show only mốc given to Core. list: [{moc}] as shown, in order. null: none comes before.
  function cutShown(list, at) {
    return (list || []).filter((e) => e.moc <= at).at(-1)?.moc ?? null;
  }

  // Lines between mốc, from how each processed mốc was actually handled (che_do_xu_ly), plus the choice point.
  // list: [{moc, che}] in mốc order, che "dung_lai" | "truc_tiep" | null (not processed, skipped). A line goes before
  // the first mốc of each run of one mode; an all-live start needs none. at is a half position: m - 0.5 sits before
  // mốc m, tai_moc + 0.5 after the mốc where the version was chosen. Lines at one place are joined.
  // renewed: the Lab chose the version again by itself because its code changed.
  function modeMarks(list, chosenAt, ten, renewed = false) {
    const name = ten || "Core";
    const at = new Map();
    const add = (pos, text) => at.set(pos, [...(at.get(pos) || []), text]);
    const chose = renewed ? `Chọn lại vì mã ${name} đổi,` : `Chọn ${name}`;
    if (Number.isInteger(chosenAt) && chosenAt > 0 && list?.length) add(chosenAt + 0.5, cutShown(list, chosenAt) === null ? `${chose} trước mốc đầu tiên` : `${chose} sau mốc ${cutShown(list, chosenAt)}`);
    let prev = null;
    for (const e of list || []) {
      if (e.che !== "dung_lai" && e.che !== "truc_tiep") continue;
      if (e.che !== prev && !(prev === null && e.che === "truc_tiep"))
        add(e.moc - 0.5, e.che === "dung_lai" ? `${name} dựng lại từ đây` : `${name} xử lý trực tiếp từ đây`);
      prev = e.che;
    }
    return [...at].sort((a, b) => a[0] - b[0]).map(([pos, texts]) => ({ at: pos, text: texts.join(" · "), mode: texts.some((t) => !t.startsWith("Chọn ")) }));
  }

  // Messages in a step's input. lich_su already holds the message of a tin/sua event, so count distinct tin across
  // the history and the event, and "before" excludes the event's own message.
  function inputCounts(input) {
    if (!input) return { msgs: 0, before: 0, current: false, other: false, history: 0 };
    const ev = input.su_kien;
    const own = ev && ev.tin && (ev.loai === "tin" || ev.loai === "sua") ? ev.tin : null;
    const history = input.lich_su || [];
    const tins = new Set(history.map((m) => m && m.tin).filter(Boolean));
    const current = !!own && tins.has(own);
    if (own) tins.add(own);
    return { msgs: tins.size, before: tins.size - (own ? 1 : 0), current, other: !!ev && !own, history: history.length };
  }

  // One line for a platform event shown in Chat or the strip. Content-free.
  function systemLine(ev, people) {
    const who = ev.nguoi ? personName(people, ev.nguoi) : "";
    const part = typeof ev.phan === "string" ? (ev.phan.startsWith("c") ? "chữ" : "tệp") : "";
    switch (ev.loai) {
      case "mo_hoi_thoai": return `${who || "Nền tảng"} mở hội thoại`;
      case "sua": return `${who ? who + " sửa" : "Sửa"} ${ev.tin} → bản ${ev.ban}`;
      case "quyen": return `${who ? who + " " : ""}${ev.doc_duoc ? "cấp lại" : "rút"} quyền đọc ${part} ${ev.tin}`.replace(/\s+/g, " ").trim();
      case "thu_hoi_tin": return `${who ? who + " " : ""}thu hồi ${ev.tin}`;
      default: return eventLabel(ev, people, []).title;
    }
  }

  // ---- Recalled messages (#9503) ----
  // From the recall on, Safeguard keeps the content of the message and is told it was recalled. A recall recorded
  // before that rule has no giu_noi_dung: the content really was removed. A step before the recall never knew of it, so
  // its input carries no mark (recallInStep); the page says what came later outside that input (recallAfter).

  // How a message stands in the input of one step: {moc, kept}, or null when that step did not know of a recall.
  function recallInStep(message, index, moc) {
    if (!message || !message.thu_hoi) return null;
    const list = (index && index.theo_tin && index.theo_tin[message.tin]) || [];
    const ev = list.filter((e) => e.loai === "thu_hoi_tin" && e.moc <= moc).pop();   // Navigate by platform offset, even when the processor skips receipts.
    return { moc: ev ? ev.moc : message.moc_thu_hoi || null, kept: message.giu_noi_dung === true };
  }

  // The recall of a message that came after the given mốc, or null.
  function recallAfter(index, tin, moc) {
    const list = (index && index.theo_tin && index.theo_tin[tin]) || [];
    const ev = list.find((e) => e.loai === "thu_hoi_tin" && e.moc > moc);
    return ev ? { moc: ev.moc, kept: ev.giu_noi_dung === true } : null;
  }

  // "giữ nội dung" is only claimed when Safeguard could read some part: a part blocked in an old session stays blocked.
  const anyRead = (parts) => !Array.isArray(parts) || parts.some((p) => !p.an);
  function recallState(recall, parts) {
    return !recall.kept ? "đã gỡ khỏi bản ghi" : anyRead(parts) ? "Safeguard giữ nội dung" : "Safeguard không đọc được";
  }
  function recallText(recall, parts) {
    return `Đã thu hồi${recall.moc ? ` ở mốc ${recall.moc}` : ""} · ${recallState(recall, parts)}`;
  }

  // Parts of the last version a message had when it was recalled, from the index.
  function lastParts(index, tin) {
    const list = ((index && index.theo_tin && index.theo_tin[tin]) || []).filter((e) => e.loai === "tin" || e.loai === "sua");
    return list.length ? list[list.length - 1].phan : null;
  }

  // Mốc whose record lost a source because of this withdrawal or recall (from /buoc an_sau_xu_ly).
  function affectedBy(ev, steps) {
    if (!ev || !ev.tin || (ev.loai !== "quyen" && ev.loai !== "thu_hoi_tin")) return [];
    const hit = (src) => {
      const s = parseSource(src);
      return !!s && s.tin === ev.tin && (ev.loai === "thu_hoi_tin" || typeof ev.phan !== "string" || s.phan === ev.phan);
    };
    return ((steps && steps.buoc) || []).filter((b) => (b.an_sau_xu_ly || []).some(hit)).map((b) => b.moc);
  }

  // The three fact cells at the top of a record. Each states one part; none of them is a verdict.
  function facts(step) {
    const input = step && step.dau_vao;
    const { msgs, other } = inputCounts(input);
    const removed = (step && step.an_sau_xu_ly) || [];
    const missing = (step && step.thieu_nguon) || [];
    const recalled = ((input && input.lich_su) || []).filter((m) => m && m.thu_hoi).length;
    const done = step && step.trang_thai === "xong";
    const r = step && step.ket_qua;
    const d = step ? decisionText(step.nen_tang) : null;
    return [
      { k: "Đầu vào", v: input ? `${msgs} tin${other ? " + 1 sự kiện" : ""}` : "Chưa có",
        s: [missing.length ? `${missing.length} phần thiếu` : "", removed.length ? `${removed.length} phần đã gỡ` : "",
          input && !missing.length && !removed.length ? "không thiếu nguồn" : "", recalled ? `${recalled} tin đã thu hồi` : ""].filter(Boolean).join(" · ") },
      { k: "Nhận định", v: !done ? "Chưa có" : r && r.loai === "bo_thu" ? "Không có" : r && r.danh_gia !== undefined && r.danh_gia !== null ? "Có (dạng thô)" : "Không có",
        s: !done ? "" : r && r.loai === "bo_thu" ? "bộ thử không đánh giá" : "" },
      { k: "Nền tảng", v: !done ? "Chưa có" : d ? d.v : "Không có",
        s: !done ? "" : step.che_do_xu_ly === "dung_lai" ? "dựng lại · chỉ ghi lại" : "trực tiếp" },
    ];
  }

  // Distinguish a server response from a timeout, a lost connection or invalid data.
  function failText(error) {
    if (error?.code === "buoc_hong") return "kết quả đã lưu của bước này bị hỏng. Hãy xem bước khác hoặc mở bản sao lưu";
    if (error?.code === "phien_hong") return "dữ liệu phiên này bị hỏng. Hãy mở bản sao lưu hoặc dùng phiên khác";
    if (error && error.code === "khong_co_phien_ban_quyen") return "phản hồi thiếu hoặc mâu thuẫn số kiểm nguồn";
    if (error && error.name === "TimeoutError") return "máy chủ không trả lời kịp";
    if (error && error.status) return `máy chủ trả lỗi HTTP ${error.status}${error.code ? ` (${error.code})` : ""}`;
    if (error?.name === "NetworkError" || error?.name === "TypeError") return "mất kết nối tới máy chủ";
    return "không đọc được phản hồi của Lab";
  }

  const PREVIEW_BLOCKED = {
    thu_quyen: "đã thu quyền đọc",
    thu_hoi: "tin đã thu hồi",
    khong_giao_core: "phần này không được giao cho Core",
    khong_co_quyen: "không có quyền đọc",
    khac_tai_san: "tệp đã đổi so với lúc giao",
  };
  const previewBlocked = (code) => PREVIEW_BLOCKED[code] || code || "không rõ lý do";

  // Trouble with the session that the operator must see (server field su_co), in plain words first.
  const DIVERGED = {
    chieu: "hai bản lưu của tin nhắn không khớp nhau",
    vet: "vết giao dữ liệu đã lưu không khớp với lịch sử",
    ban_ghi: "nội dung đang lưu khác nội dung Core đã nhận trước đó",
    thu_tu: "lịch sử bị thiếu hoặc lẫn sự kiện",
  };
  function faultLines(block) {
    const found = block?.su_co || {};
    const out = [];
    if (found.lech === "tep") out.push("Tệp đính kèm trong kho đã bị đổi. Lab tạm dừng phân tích cuộc có tệp đó. Hãy gửi lại tệp gốc để Lab tự chạy tiếp.");
    else if (found.lech) out.push(`Dữ liệu lưu của phiên này đã lệch: ${DIVERGED[found.lech] || "không khớp lúc ghi"}. Có thể tệp kho đã bị sửa từ bên ngoài. Lab dừng phân tích phiên này và không tự sửa hay xóa gì. Bạn vẫn xem được${found.lech === "thu_tu" ? ", nhưng không nhắn thêm được." : "; tin mới sẽ không được phân tích."} Để làm tiếp: tạo phiên mới, hoặc mở lại từ một tệp đã lưu từ trước khi dữ liệu lệch.`);
    if (found.luu) out.push(`${found.luu === "o_day"
      ? "Ổ đĩa đầy nên Lab chưa ghi thêm được. Hãy giải phóng chỗ trống và tạm ngừng nhắn."
      : "Lab chưa ghi được phiên này vào kho. Hãy tạm ngừng nhắn."} Tin nào báo lỗi là chưa được lưu; tin đã báo gửi thành công vẫn nằm trong kho. Đồng hồ phiên tạm dừng, Lab tự thử lại mỗi giây và chạy tiếp khi ghi được, không cần tắt mở lại.`);
    if (found.core === "loi") out.push("Phân tích của phiên này đã dừng vì lỗi. Tin đã báo gửi thành công vẫn nằm trong kho; chi tiết ở cửa sổ máy chủ Lab.");
    else if (found.core) out.push(`${found.core === "o_day"
      ? "Phân tích tạm dừng vì ổ đĩa đầy nên chưa ghi được kết quả. Hãy giải phóng chỗ trống."
      : "Phân tích tạm dừng vì chưa ghi được vào kho."} Lab tự thử lại và chạy bù các tin còn thiếu, không cần gửi tin mới.`);
    if (found.dong_ho) out.push("Đồng hồ của phiên này đã dừng vì lỗi. Tin đã báo gửi thành công vẫn nằm trong kho. Tắt rồi mở lại máy chủ Lab để chạy tiếp.");
    return out;
  }

  // Pass only progress, never Inspector content or error details, into role frames.
  function chatProgress(block, offline) {
    if (offline) return { status: "offline" };
    const entry = selectedEntry(block);
    const code = selectionState(block).code;
    const status = code === "ok" ? entry?.trang_thai : code;
    const live = entry?.loai === "that" && entry.kha_dung === true && ["theo_kip", "dang_xu_ly"].includes(status);
    // Normal Lab without a Core returns {} or just the permission revision.
    const noCore = entry?.loai === "thu" || status === "chua_co_core"
      || (!!block && Object.keys(block).every(k => k === "phien_ban_quyen" || k === "su_co"));
    return { status, live, noCore, kind: entry?.loai, errorAt: entry?.loi?.moc, through: entry?.da_xu_ly_den };
  }

  return { CORE_KINDS, faultLines, chatProgress, gate, stepMatches, personName, convName, coreName, selectedEntry, newestAvailable, progressText,
    selectionState, partWord, snippet, eventLabel, mocForTin, mocForVersion, revisionOf, revisions, denyWait, missingFor,
    single, failText, previewBlocked, convOfTin, roleForConv, parseSource, sourceLabel,
    missingText, hiddenText, listState, stepHeadline, inputHorizon, platformRows, hasCore, chatOnly, cells, cellWord, cutAt, cutShown,
    modeMarks, codeChanged, inputCounts, systemLine, affectedBy, facts, recallInStep, recallAfter, recallState, recallText, lastParts };
})();
if (typeof module !== "undefined") module.exports = LabCore;

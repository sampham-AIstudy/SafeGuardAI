// Pure phase 2–3 chat logic for links, receipts, files,
// conversation lists and forwarding.
// Avoid DOM and page globals so Node can test these functions.
"use strict";

var ChatCore = (function () {
  // Use lowercase browser hostnames and punycode.
  function linkHost(url) {
    try {
      const full = /^[a-z][a-z0-9+.-]*:\/\//i.test(url) ? url : `http://${url}`;
      return new URL(full).hostname.toLowerCase() || null;
    } catch (error) {
      return null;
    }
  }

  // Split authored text using the server-provided links.
  // Scan from the current position because Python offsets differ from UTF-16.
  function splitLinks(text, links) {
    const out = [];
    let cursor = 0;
    for (const link of links || []) {
      const at = text.indexOf(link.url, cursor);
      if (at < 0) continue;
      if (at > cursor) out.push({ chu: text.slice(cursor, at) });
      out.push({ url: link.url, mien: link.mien });
      cursor = at + link.url.length;
    }
    if (cursor < text.length || !out.length) out.push({ chu: text.slice(cursor) });
    return out;
  }

  function fileSummary(files) {
    if (!files || !files.length) return "";
    const one = (f) => (f.nguon === "ghi_am" ? "🎤 Tin thoại" : f.dang === "anh" ? "🖼 Ảnh" : f.dang === "video" ? `🎬 ${f.ten}`
      : f.dang === "am_thanh" ? `🎵 ${f.ten}` : `📄 ${f.ten}`);
    return files.length === 1 ? one(files[0]) : `${one(files[0])} và ${files.length - 1} tệp khác`;
  }

  // Render the reply quote using name(id) for display.
  function quoteView(reply, name) {
    if (!reply) return null;
    const title = reply.nguoi_gui ? `Trả lời ${name(reply.nguoi_gui)}` : "Trả lời";
    if (reply.trang_thai === "khong_co") return { tieu_de: "Trả lời", chu: "Tin gốc không còn", ghi_chu: null, dieu_huong: false, khoa: false, mat: true };
    if (reply.trang_thai === "thu_hoi") return { tieu_de: title, chu: "Tin gốc đã thu hồi", ghi_chu: null, dieu_huong: false, khoa: false, mat: true };
    const text = reply.noi_dung || fileSummary(reply.tep) || "(không có chữ)";
    return {
      tieu_de: title, chu: text.length > 140 ? `${text.slice(0, 139)}…` : text,
      ghi_chu: reply.trang_thai === "da_sua" ? `bản ${reply.ban} · tin gốc đã sửa sau đó` : null,
      dieu_huong: true, khoa: reply.safeguard_doc_duoc === false, mat: false,
    };
  }

  // Show outgoing status only to the extent supported by receipts.
  function receiptText(view, peer, clock) {
    if (!view) return null;
    const lines = [`Máy chủ đã lưu bản ${view.ban} lúc ${clock(view.luu)}.`];
    let label = "Đã gửi", level = "gui";
    if (view.nhan) {
      label = view.nhan.hien_thi === "hidden" ? "Đã nhận (tab nền)" : "Đã nhận";
      level = "nhan";
      lines.push(`Ứng dụng của ${peer} đã nhận bản này lúc ${clock(view.nhan.wall)}${view.nhan.hien_thi === "hidden" ? ", khi tab đang ở nền" : ""}.`);
    }
    if (view.doc) {
      label = "Đã xem";
      level = "doc";
      lines.push(`Bong bóng bản này đã vào vùng nhìn của tab đang hiện của ${peer} lúc ${clock(view.doc.wall)}. Điều này không chắc là ${peer} đã đọc.`);
    }
    if (!view.nhan && !view.doc) lines.push(`Chưa có ứng dụng nào của ${peer} báo đã nhận (cửa sổ đóng, mất mạng hoặc chưa tới lượt hỏi tin).`);
    if (view.ban_cu) lines.push(`Bản ${view.ban_cu.ban} trước khi sửa: ${view.ban_cu.muc === "doc" ? "đã xem" : "đã nhận"}.`);
    return { nhan: label, muc: level, chi_tiet: lines.join(" "), ban_cu: view.ban_cu ? `bản ${view.ban_cu.ban} ${view.ban_cu.muc === "doc" ? "đã xem" : "đã nhận"}` : null };
  }

  // Acknowledge each loaded peer version. Mark read only for visible bubbles
  // in a visible tab. Track pending or sent keys as tin@ban:muc.
  function receiptsToSend(messages, seen, tabVisible, pending) {
    const out = [];
    for (const m of messages || []) {
      if (m.cua_toi || m.thu_hoi || !m.da_bao) continue;
      const key = `${m.tin}@${m.ban}`;
      if (!m.da_bao.includes("nhan") && !pending.has(`${key}:nhan`)) out.push({ tin: m.tin, ban: m.ban, muc: "nhan" });
      if (tabVisible && seen.has(key) && !m.da_bao.includes("doc") && !pending.has(`${key}:doc`)) out.push({ tin: m.tin, ban: m.ban, muc: "doc" });
    }
    return out;
  }

  // Group receipts into batches bounded by size.
  // Each batch is independent so earlier successes remain committed.
  // When both are needed keep doc with its matching nhan.
  function receiptBatches(items, size) {
    const limit = Math.max(1, Math.floor(size) || 1);
    const out = [];
    let batch = [];
    for (let i = 0; i < items.length; i++) {
      const pair = items[i].muc === "nhan" && items[i + 1] && items[i + 1].muc === "doc"
        && items[i + 1].tin === items[i].tin && items[i + 1].ban === items[i].ban ? 2 : 1;
      if (batch.length && batch.length + Math.min(pair, limit) > limit) { out.push(batch); batch = []; }
      for (let k = 0; k < pair; k++) {
        if (batch.length === limit) { out.push(batch); batch = []; }
        batch.push(items[i + k]);
      }
      i += pair - 1;
    }
    if (batch.length) out.push(batch);
    return out;
  }

  // Release pending keys for retryable failures after a batch.
  // Keep permanent failures such as withdrawn or missing versions marked.
  // Retry visibility-dependent reads when the tab becomes visible.
  function receiptsToRetry(result) {
    const later = new Set(["doc_can_tab_dang_hien"]);
    return ((result && result.muc) || []).filter((r) => later.has(r.ket_qua)).map((r) => `${r.tin}@${r.ban}:${r.muc}`);
  }

  // Report blocking errors and warnings against server attachment limits.
  function trayCheck(files, limits) {
    const errors = [], warnings = [];
    const total = files.reduce((n, f) => n + f.size, 0);
    if (files.length > limits.tep_moi_tin) errors.push(`Tối đa ${limits.tep_moi_tin} tệp mỗi tin (đang chọn ${files.length}).`);
    const big = files.filter((f) => f.size > limits.tep_toi_da);
    if (big.length) errors.push(`${big.map((f) => f.name).join(", ")} quá ${fmtSize(limits.tep_toi_da)}.`);
    const empty = files.filter((f) => f.size === 0);
    if (empty.length) errors.push(`${empty.map((f) => f.name).join(", ")} rỗng.`);
    const cap = limits.tin_tep_toi_da || limits.tep_toi_da;
    if (files.length > 1 && total > cap) errors.push(`Tổng ${fmtSize(total)} vượt ${fmtSize(cap)} mỗi tin.`);
    if (!errors.length && total > limits.con_lai) warnings.push(`Vượt dung lượng còn lại của phiên (${fmtSize(limits.con_lai)}); chỉ gửi được nếu các tệp đã có trong phiên.`);
    return { ok: !errors.length, errors, warnings, total };
  }

  // Include permissions in the message transaction. flags[i] maps to
  // part f{i+1}. Include c1 only when text exists.
  // Preserve independent permissions when reordering.
  function sendPermissions(flags, hasText, chu) {
    const out = Object.fromEntries(flags.map((v, i) => [`f${i + 1}`, !!v]));
    if (hasText || !flags.length) out.c1 = !!chu;
    return out;
  }

  // List current per-item permissions in tray order followed by any pending recording.
  // Drive labels, file controls and item icons from these values.
  function pendingFileFlags(tray, rec) {
    const flags = tray.map((t) => !!t.doc);
    if (rec && rec.stage === "nghe_lai") flags.push(!!rec.doc);
    return flags;
  }

  // Send voice as f1 with the recording's own permission.
  function voicePermissions(rec) {
    return sendPermissions([!!rec.doc], false, false);
  }

  // Summarize text and pending attachment access on the composer button.
  function shareLabel(chu, flags) {
    const parts = [!!chu].concat(flags.map(Boolean));
    const on = parts.filter(Boolean).length;
    if (on === parts.length) return { text: "🛡 Safeguard đọc", off: false };
    if (on === 0) return { text: "🔒 Safeguard không đọc", off: true };
    const files = flags.filter(Boolean).length;
    const what = [];
    if (chu) what.push("chữ");
    if (files) what.push(files === flags.length ? "tệp" : `${files}/${flags.length} tệp`);
    return { text: `🛡 Safeguard đọc ${what.join(" + ")}`, off: true };
  }

  function fmtSize(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(bytes < 10240 ? 1 : 0)} KB`;
    return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
  }

  function fmtDuration(seconds) {
    const s = Math.max(0, Math.floor(seconds));
    return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
  }

  // Translate getUserMedia and MediaRecorder exception names into user messages.
  function micError(name) {
    const text = {
      NotAllowedError: "Micro đang bị chặn cho trang này. Bấm biểu tượng bên trái thanh địa chỉ, cho phép micro rồi thử lại.",
      SecurityError: "Trình duyệt không cho trang này dùng micro.",
      NotFoundError: "Không tìm thấy micro nào trên máy.",
      OverconstrainedError: "Không tìm thấy micro phù hợp.",
      NotReadableError: "Micro đang được ứng dụng khác dùng hoặc không đọc được.",
      AbortError: "Việc mở micro bị ngắt giữa chừng. Thử lại.",
      khong_ho_tro: "Trình duyệt này không hỗ trợ thu âm trong trang.",
      ma_hoa: "Trình ghi không tạo được bản âm thanh. Hãy thu lại.",
      mat_tin_hieu: "Đã đo được tiếng ở đầu vào nhưng tệp giải mã chỉ có im lặng. Hãy thu lại.",
      im_lang: "Tệp ghi chỉ có im lặng. Hãy thu lại và quan sát mức tín hiệu micro khi nói.",
      phat_lai: "Trình duyệt không phát được tệp nghe thử. Hãy thu lại.",
      rong: "Bản thu rỗng, không có âm thanh nào được ghi.",
    };
    return text[name] || `Không thu âm được (${name}).`;
  }

  // Select the first supported recorder type or leave selection to the browser.
  function recorderType(isSupported) {
    for (const type of ["audio/webm;codecs=opus", "audio/ogg;codecs=opus", "audio/webm", "audio/mp4"]) {
      if (isSupported(type)) return type;
    }
    return "";
  }

  function extensionOf(type) {
    return /ogg/.test(type) ? "ogg" : /mp4/.test(type) ? "m4a" : "webm";
  }

  // Phase 3 direct chats and forwarding

  // Preview a cac_hoi_thoai entry.
  function conversationPreview(item, myId) {
    const last = item && item.tin_cuoi;
    if (!last) return "Chưa có tin nào";
    const who = last.nguoi_gui === myId ? "Bạn: " : "";
    if (last.thu_hoi) return `${who}Tin đã được thu hồi`;
    const body = last.chu || fileSummary(last.tep) || "";
    return `${who}${last.chuyen_tiep ? "↪ " : ""}${body}`;
  }

  // Fetch inactive conversations before reporting receipt.
  // can_bao_nhan contains no content and only signals unacknowledged versions.
  // Call receiptsToSend on the actual response. Report reads only for visible bubbles
  // in the active chat. Skip versions already acknowledged or in flight.
  function conversationsToLoad(conversations, current, pending) {
    return (conversations || []).filter((c) => c.id !== current
      && (c.can_bao_nhan || []).some((item) => !pending.has(`${item.tin}@${item.ban}:nhan`))).map((c) => c.id);
  }

  // Keep text, reply target, tray and permissions in each conversation draft.
  // Keep text access and new attachment defaults independent across conversations.
  function draftOf(drafts, id) {
    const d = drafts.get(id);
    return d ? { text: d.text, replyTo: d.replyTo, tray: d.tray, share: { ...d.share } }
      : { text: "", replyTo: null, tray: [], share: { chu: true, tep: true } };
  }

  // Save the outgoing draft including permissions and restore the next one.
  function switchDraft(drafts, from, to, current) {
    drafts.set(from, { text: current.text, replyTo: current.replyTo, tray: current.tray, share: { ...current.share } });
    return draftOf(drafts, to);
  }

  // Compute active receipts from loaded messages and viewport state.
  // Use the loaded map for inactive chats and report delivery only.
  function windowReceipts(state, seen, tabVisible, pending, loaded) {
    let items = receiptsToSend(state.tin, seen, tabVisible, pending);
    for (const [id, tin] of loaded || []) {
      if (id !== state.hoi_thoai) items = items.concat(receiptsToSend(tin, new Set(), false, pending));
    }
    return items;
  }

  // Render the forwarded copy label using chuyen_tiep and myId.
  // Only source members receive nguon with status and navigation.
  function forwardLabel(view, myId) {
    if (!view) return null;
    const author = view.tac_gia === myId ? "bạn" : view.tac_gia_ten;
    const out = { tieu_de: `↪ Chuyển tiếp · tin của ${author}`, ban: `bản ${view.ban}`, nguon: null, dieu_huong: false };
    if (view.nguon) {
      const s = view.nguon.trang_thai;
      out.nguon = s === "thu_hoi" ? "tin gốc đã thu hồi" : s === "da_sua" ? `tin gốc đã sửa (nay là bản ${view.nguon.ban_hien_hanh})` : "Xem tin gốc";
      out.dieu_huong = !!view.nguon.dieu_huong;
    }
    return out;
  }

  // Select every part initially. Untouched controls follow the current
  // source permission and the server resolves it when writing the copy.
  function forwardDefaults(message) {
    const parts = (message && message.phan) || [];
    return parts.map((p) => ({ ma: p.ma, chon: true, doc: !(message.quyen_phan && message.quyen_phan[p.ma] === false), chu_dong: false }));
  }

  // Refresh untouched controls when source permissions change. Preserve overrides.
  // Return true when the dialog needs redrawing.
  function forwardLive(choices, quyenPhan) {
    let changed = false;
    for (const c of choices) {
      if (c.chu_dong || !quyenPhan) continue;
      const doc = quyenPhan[c.ma] !== false;
      if (doc !== c.doc) { c.doc = doc; changed = true; }
    }
    return changed;
  }

  // Build the request or return null for incomplete selection.
  // Send only explicit overrides in quyen. Resolve all other permissions at write time.
  function forwardBody(message, choices, dest) {
    const picked = choices.filter((c) => c.chon);
    if (!dest || !picked.length) return null;
    const quyen = {};
    for (const c of picked) if (c.chu_dong) quyen[c.ma] = !!c.doc;
    const body = { tin: message.tin, den: dest, phan: picked.map((c) => c.ma), ban: message.ban };
    if (Object.keys(quyen).length) body.quyen = quyen;
    return body;
  }

  // Where a message may go right now. With several conversations, only to the one whose state is on screen:
  // the header, the selected item, the messages and the draft all come from that state. While another
  // conversation is still loading (slow, failed or switched again), nothing may be sent.
  function sendTarget(state, conv) {
    if (!state) return null;
    if (!state.cac_hoi_thoai) return { hoi_thoai: null };
    if (!state.hoi_thoai || (conv && conv !== state.hoi_thoai)) return null;
    return { hoi_thoai: state.hoi_thoai };
  }

  // A state answer may be applied only for the conversation still chosen, and only if no answer to a
  // later request was applied already (slow polls, or leaving a conversation and coming back).
  function freshAnswer(asked, conv, seq, appliedSeq) {
    return asked === conv && seq >= appliedSeq;
  }

  // Whether the message a draft replies to still exists. It can only be judged against the state of the
  // conversation the draft belongs to: while another conversation's state is on screen (switching back and
  // forth, slow or failed load) the answer is "cho" and the reply link is kept as is.
  // Returns "cho" (not loaded yet), "con" (still there, possibly edited) or "mat" (withdrawn or gone).
  function replyStatus(state, conv, replyTo) {
    if (!replyTo) return null;
    if (!sendTarget(state, conv)) return "cho";
    const source = (state.tin || []).find((m) => m.tin === replyTo.tin);
    return !source || source.thu_hoi ? "mat" : "con";
  }

  // Where the Lab page's mốc go in one conversation. Every mốc has exactly one place, in mốc order: a message
  // carries the mốc that sent it, and everything later (an edit, a permission change, a recall) is a line of its own.
  // An edit must not move onto the bubble: the version chosen may have changed between sending and editing.
  // Returns sent: Map(tin -> its sending mốc) and lines: [{ at, item } | { at, mark }] sorted by position.
  function placeMoc(items, marks, conv) {
    const here = (items || []).filter((i) => !conv || i.hoi_thoai === conv);
    const sent = new Map(here.filter((i) => i.loai === "tin" && i.tin).map((i) => [i.tin, i]));
    const lines = here.filter((i) => i.loai !== "tin" && i.dong).map((item) => ({ at: item.moc, item }));
    for (const mark of Array.isArray(marks) ? marks : [])
      if (mark && Number.isFinite(mark.at) && typeof mark.text === "string") lines.push({ at: mark.at, mark });
    return { sent, lines: lines.sort((a, b) => a.at - b.at) };
  }

  return { placeMoc, sendTarget, freshAnswer, replyStatus, linkHost, splitLinks, fileSummary, quoteView, receiptText, receiptsToSend, receiptBatches, receiptsToRetry, trayCheck, sendPermissions, pendingFileFlags, voicePermissions, shareLabel, fmtSize, fmtDuration,
    micError, recorderType, extensionOf, conversationPreview, conversationsToLoad, draftOf, switchDraft, windowReceipts, forwardLabel, forwardDefaults, forwardLive, forwardBody };
})();

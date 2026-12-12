// Phần thuần của cửa sổ nhắn tin đợt 2–3 (lab-messaging/2, /3): liên kết, trích dẫn trả lời, biên nhận, khay tệp, lỗi micro,
// danh sách hội thoại và chuyển tiếp.
// Không đụng DOM và không đọc biến toàn cục của trang, để kiểm được bằng Node (simulator/lab/chat_core_run.js, chat_core_dot3_run.js).
"use strict";

var ChatCore = (function () {
  // Tên miền như trình duyệt hiểu (punycode, chữ thường). Địa chỉ không có giao thức được đọc như http://.
  function linkHost(url) {
    try {
      const full = /^[a-z][a-z0-9+.-]*:\/\//i.test(url) ? url : `http://${url}`;
      return new URL(full).hostname.toLowerCase() || null;
    } catch (error) {
      return null;
    }
  }

  // Cắt chữ thành đoạn chữ thường và đoạn liên kết theo danh sách máy chủ đã tách (`lien_ket`: [{url, mien}]).
  // Tìm theo chuỗi từ vị trí hiện tại, không dùng chỉ số của Python (khác đơn vị với chuỗi UTF-16 của JS).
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

  // Trích dẫn trong bong bóng trả lời. `name(id)` đổi mã người sang tên.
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

  // Trạng thái tin mình gửi: chỉ nói điều tín hiệu chứng minh được. `clock(ns)` định dạng đồng hồ.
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

  // Biên nhận cần gửi: `nhan` cho mọi bản hiện hành của người khác app này đã có; `doc` cho bản đang trong vùng nhìn
  // khi tab đang hiện. `pending`: khóa "tin@ban:muc" đang gửi hoặc đã gửi trong tab này.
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

  // Chia biên nhận cần gửi thành các lô không quá `size` mục (giới hạn máy chủ `gioi_han.bien_nhan_moi_lo`). Giữ thứ tự:
  // mỗi lô là một yêu cầu riêng, nên lô sau vẫn đi khi lô trước đã ghi; `doc` của một tin đi kèm `nhan` của nó nếu
  // cả hai cùng cần gửi, để một lô không bao giờ có `doc` mà thiếu `nhan` đi trước (máy chủ vẫn tự ghi `nhan` cùng `doc`).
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

  // Sau một lô: khóa "tin@ban:muc" cần bỏ dấu đang gửi để gửi lại sau. Mục máy chủ đã ghi hoặc đã có, hay bị từ chối
  // vĩnh viễn (tin thu hồi, bản không có…) thì giữ dấu: gửi lại cũng không đổi gì. `doc` bị từ chối vì tab đang ẩn thì
  // gửi lại khi tab hiện.
  function receiptsToRetry(result) {
    const later = new Set(["doc_can_tab_dang_hien"]);
    return ((result && result.muc) || []).filter((r) => later.has(r.ket_qua)).map((r) => `${r.tin}@${r.ban}:${r.muc}`);
  }

  // Khay tệp chờ gửi: lỗi chặn gửi và cảnh báo, theo giới hạn máy chủ trả trong `gioi_han`.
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

  // Quyền gửi cùng tin (cùng giao dịch với tin): `flags[i]` là quyền riêng của mục khay thứ i theo thứ tự đang hiện,
  // thành phần f{i+1}; `c1` chỉ có khi tin có chữ. Quyền gắn với mục khay, nên bỏ một tệp thì các tệp sau dồn số mà
  // vẫn giữ quyền của chính chúng.
  function sendPermissions(flags, hasText, chu) {
    const out = Object.fromEntries(flags.map((v, i) => [`f${i + 1}`, !!v]));
    if (hasText || !flags.length) out.c1 = !!chu;
    return out;
  }

  // Quyền của các tệp đang chờ gửi, đúng giá trị riêng từng mục: các mục khay theo thứ tự, rồi bản thu đang nghe lại
  // (nếu có). Nhãn nút, ô "tệp" và nút 🛡/🔒 của từng mục đều vẽ từ đây; tin thoại gửi đúng `rec.doc` qua voicePermissions.
  function pendingFileFlags(tray, rec) {
    const flags = tray.map((t) => !!t.doc);
    if (rec && rec.stage === "nghe_lai") flags.push(!!rec.doc);
    return flags;
  }

  // Quyền gửi kèm tin thoại: tin chỉ có một phần âm thanh f1, lấy đúng quyền riêng của bản thu đang hiện ở thanh nghe lại.
  function voicePermissions(rec) {
    return sendPermissions([!!rec.doc], false, false);
  }

  // Nút "Safeguard đọc" của khung soạn: tóm tắt quyền chữ và từng tệp đang chờ (khay và bản thu đang nghe lại).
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

  // Lỗi getUserMedia/MediaRecorder thành câu cho người dùng; `name` là DOMException.name (hoặc mã riêng).
  function micError(name) {
    const text = {
      NotAllowedError: "Micro đang bị chặn cho trang này. Bấm biểu tượng bên trái thanh địa chỉ, cho phép micro rồi thử lại.",
      SecurityError: "Trình duyệt không cho trang này dùng micro.",
      NotFoundError: "Không tìm thấy micro nào trên máy.",
      OverconstrainedError: "Không tìm thấy micro phù hợp.",
      NotReadableError: "Micro đang được ứng dụng khác dùng hoặc không đọc được.",
      AbortError: "Việc mở micro bị ngắt giữa chừng. Thử lại.",
      khong_ho_tro: "Trình duyệt này không hỗ trợ thu âm trong trang.",
      rong: "Bản thu rỗng, không có âm thanh nào được ghi.",
    };
    return text[name] || `Không thu âm được (${name}).`;
  }

  // Kiểu MediaRecorder đầu tiên trình duyệt hỗ trợ; "" để trình duyệt tự chọn.
  function recorderType(isSupported) {
    for (const type of ["audio/webm;codecs=opus", "audio/ogg;codecs=opus", "audio/webm", "audio/mp4"]) {
      if (isSupported(type)) return type;
    }
    return "";
  }

  function extensionOf(type) {
    return /ogg/.test(type) ? "ogg" : /mp4/.test(type) ? "m4a" : "webm";
  }

  // ---- đợt 3 (lab-messaging/3): hai hội thoại, chuyển tiếp ----

  // Dòng xem trước của một hội thoại trong danh sách (`item` = một phần tử `cac_hoi_thoai`).
  function conversationPreview(item, myId) {
    const last = item && item.tin_cuoi;
    if (!last) return "Chưa có tin nào";
    const who = last.nguoi_gui === myId ? "Bạn: " : "";
    if (last.thu_hoi) return `${who}Tin đã được thu hồi`;
    const body = last.chu || fileSummary(last.tep) || "";
    return `${who}${last.chuyen_tiep ? "↪ " : ""}${body}`;
  }

  // Biên nhận "đã nhận" cho tin của hội thoại đang không mở: ứng dụng đã tải tin về qua danh sách hội thoại thì báo
  // nhận như ứng dụng nhắn tin thật; "đã xem" chỉ gửi khi bong bóng thật sự hiện trong hội thoại đang mở.
  function otherReceipts(conversations, current, pending) {
    const out = [];
    for (const c of conversations || []) {
      if (c.id === current) continue;
      for (const item of c.can_bao_nhan || []) {
        if (!pending.has(`${item.tin}@${item.ban}:nhan`)) out.push({ tin: item.tin, ban: item.ban, muc: "nhan" });
      }
    }
    return out;
  }

  // Nhãn của bản sao chuyển tiếp. `view` = `chuyen_tiep` máy chủ trả; `myId` để gọi tác giả là "bạn".
  // Chỉ thành viên hội thoại nguồn mới có `nguon`, nên chỉ họ thấy trạng thái và đường về tin gốc.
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

  // Mặc định của hộp chuyển tiếp: mọi phần được chọn; Safeguard ở đích đọc phần nào thì lấy theo quyền hiện tại của
  // phần đó ở nguồn (đúng như máy chủ làm khi không gửi `quyen`).
  function forwardDefaults(message) {
    const parts = (message && message.phan) || [];
    return parts.map((p) => ({ ma: p.ma, chon: true, doc: !(message.quyen_phan && message.quyen_phan[p.ma] === false) }));
  }

  // Thân yêu cầu chuyển tiếp từ lựa chọn trong hộp; null khi chưa chọn phần nào hoặc chưa có đích.
  function forwardBody(message, choices, dest) {
    const picked = choices.filter((c) => c.chon);
    if (!dest || !picked.length) return null;
    const quyen = {};
    for (const c of picked) quyen[c.ma] = !!c.doc;
    return { tin: message.tin, den: dest, phan: picked.map((c) => c.ma), quyen, ban: message.ban };
  }

  return { linkHost, splitLinks, fileSummary, quoteView, receiptText, receiptsToSend, receiptBatches, receiptsToRetry, trayCheck, sendPermissions, pendingFileFlags, voicePermissions, shareLabel, fmtSize, fmtDuration,
    micError, recorderType, extensionOf, conversationPreview, otherReceipts, forwardLabel, forwardDefaults, forwardBody };
})();

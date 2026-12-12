// Phần thuần của cửa sổ nhắn tin đợt 2 (lab-messaging/2): liên kết, trích dẫn trả lời, biên nhận, khay tệp, lỗi micro.
// Không đụng DOM và không đọc biến toàn cục của trang, để kiểm được bằng Node (simulator/lab/chat_core_run.js).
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

  return { linkHost, splitLinks, fileSummary, quoteView, receiptText, receiptsToSend, trayCheck, fmtSize, fmtDuration,
    micError, recorderType, extensionOf };
})();

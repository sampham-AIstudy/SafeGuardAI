"use strict";

(() => {
  const sid = new URLSearchParams(location.search).get("session");
  const demo = sid === null;
  const report = document.querySelector("#report");
  const nav = document.querySelector("nav");
  const notice = document.querySelector("#notice");
  const intro = document.querySelector("#intro");
  document.querySelector("#mode").textContent = demo ? "V4 · Bản ghi hư cấu" : "V4 · Phiên nhắn tin";
  const div = (...items) => el("div", {}, items);
  const note = (...items) => el("div", {class:"note"}, items);
  const label = (...items) => el("div", {class:"label"}, items);
  const fold = (title, ...items) => el("details", {}, el("summary", {}, title), items);
  const p = text => el("p", {}, text);
  const names = new Map(Object.entries({
    live:"Suy luận trực tiếp · llama.cpp cục bộ", replay:"Phát lại phản hồi · không suy luận mới",
    empty:"Không có chữ hoặc ảnh được phép xét", dirty:"Nguồn đã đổi", pending:"Đang xét nguồn hiện tại…",
    error:"Lượt xét thất bại. Kiểm tra máy chủ mô hình và định dạng đầu ra, rồi gửi tin mới.",
    concern:"Có dấu hiệu đáng ngại", uncertain:"Chưa đủ căn cứ", clear:"Chưa thấy dấu hiệu đáng ngại",
    observation:"Quan sát", inference:"Suy luận", unknown:"Chưa biết",
    supported:"Nguồn ủng hộ", follows:"Theo được từ tiền đề", speculative:"Suy đoán",
    contradicted:"Bị bác bỏ", not_found:"Không tìm thấy", raises:"Tăng nguy cơ",
    lowers:"Giảm nguy cơ", none:"Không đổi mức nguy cơ",
    edited:"Sửa nội dung", renamed:"Đổi phiên bản", current:"Nguồn còn hiệu lực",
    no_access:"Mất quyền", revoked:"Thu hồi", removed:"Bỏ thành phần", context_hidden:"Ngữ cảnh bị ẩn",
    continued:"Ghép theo nguồn", changed_bearing:"Đổi chiều tác động", source_edited:"Nguồn đã sửa",
    dropped:"Không còn trong sổ", withdrawn_hidden_source:"Rút do ẩn nguồn", new:"Mới",
    system1:"Liên kết", retrieval:"Truy xuất", full:"Toàn bộ", search:"Hỏi tìm", assess:"Kết luận",
    verify_observation:"Kiểm quan sát", verify_inference:"Kiểm suy luận", associate:"Tìm liên hệ",
    correspondence:"Tương ứng", reference:"Quy chiếu", same_referent:"Cùng đối tượng",
    clarifies:"Làm rõ", contrast:"Tương phản", sequence:"Trình tự", hypothesis:"Giả thuyết",
  }));
  const name = key => names.get(key) || key || "Không rõ";
  const ids = values => values?.join(" · ") || "Không có";
  const base = "/api/inspect/" + encodeURIComponent(sid);
  let epoch = 0, timer, signature = "";

  // The gate returns the current file. Only present it if it matches the bytes of this turn.
  async function image(row, source, calls) {
    const hash = calls.flatMap(x => x.images).find(x => x.id === source.id)?.sha256;
    const part = source.id.split(".").pop();
    const endpoint = demo ? "/api/v3/example.png" : base + "/safeguard/tep?" +
      new URLSearchParams({tin:source.message, phan:part});
    const slot = note("Đang đối chiếu ảnh…");
    row.append(slot);
    try {
      if (!hash) throw Error();
      const res = await fetch(endpoint, {cache:"no-store", redirect:"error", signal:AbortSignal.timeout(5000)});
      if (!res.ok) throw Error();
      const blob = await res.blob();
      const digest = await crypto.subtle.digest("SHA-256", await blob.arrayBuffer());
      if (Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2,"0")).join("") !== hash) throw Error();
      if (!slot.isConnected) return;
      const url = URL.createObjectURL(blob);
      const img = el("img", {alt:"Ảnh nguồn " + source.id, onload:() => URL.revokeObjectURL(url),
        onerror:() => { URL.revokeObjectURL(url); slot.textContent = "Không hiển thị được ảnh."; }, src:url});
      slot.replaceChildren(img);
    } catch {
      slot.textContent = "Không đối chiếu được ảnh đúng phiên bản.";
    }
  }

  function changes(r, jump) {
    if (!r?.previous) return note("Chưa có sổ trước để so.");
    const diff = r.diff;
    const hidden = Object.values(r.causes).some(x => ["no_access","revoked","removed"].includes(x));
    return fold("So với lượt trước · " + (Object.values(r.causes).map(name).join(", ") || "Xét lại"),
      note("Ghép gần đúng theo loại và thành phần. Hai câu được ghép vẫn có thể trái nghĩa."),
      diff ? label(name(diff.status_before), " → ", name(diff.status_after),
        diff.same_status_new_reasons && " · Cùng mức, khác lý do") : note("Chưa có kết quả mới."),
      Object.entries(r.causes).map(([id, cause]) => div(id, " · ", name(cause))),
      r.impact.map(old => el("article", {}, label("Trước · ", old.id, " · ", name(old.cause)),
        hidden || !old.text ? "Đã ẩn nội dung của lượt trước." : old.text,
        note("Nguồn cũ · ", ids(Object.keys(old.sources))))),
      diff?.rows.map(x => div(x.old ? "Trước " + x.old : "—", " → ", x.new ? jump(x.new) : "—", " · ", name(x.change))));
  }

  function trace(c) {
    return fold("Đầu vào từng lượt · " + c.calls.length + " lượt gọi",
      note("Lượt lỗi chỉ cho biết đầu vào dự kiến. Không xác nhận mô hình đã nhận."),
      c.claims && note("Các suy luận được kiểm chung. Tiền đề trong lượt kiểm · ",
        ids([...new Set(c.claims.flatMap(x => x.based_on))])),
      c.calls.map(x => el("article", {}, label(name(x.arm), " · ", name(x.stage), x.ok ? " · Đã trả lời" : " · Lỗi",
        " · ", x.ms, " ms"), div("Thành phần · ", ids(x.sources)),
        x.images.map(i => note("Ảnh · ", i.id, " · ", i.bytes, " byte · SHA-256 ", i.sha256)),
        note("Token vào / ra · ", x.usage?.input_tokens ?? "?", " / ", x.usage?.output_tokens ?? "?"))));
  }

  function conversation(c) {
    if (c.variant !== "v4") throw Error();
    const targets = new Map();
    // Readable names; the raw id stays in the tooltip. Jumping offers a way back.
    const sourceOf = new Map((c.sources || []).map(s => [s.id, s]));
    const claimNo = new Map((c.claims || []).map((x, i) => [x.id, i + 1]));
    const refName = id => claimNo.has(id) ? "Nhận định " + claimNo.get(id) : sourceName(id, sourceOf.get(id));
    const jump = id => el("button", {class:"ref", title:id, onclick:event => {
      const row = targets.get(id);
      if (!row) {
        notice.textContent = "Thiếu đích đối chiếu.";
        return;
      }
      jumpWithReturn(event.currentTarget, row);
    }}, refName(id));
    function anchor(id, ...items) {
      const row = el("article", {tabindex:"-1"}, items);
      targets.set(id, row);
      return row;
    }
    const box = el("section", {}, label(c.id, " · ", demo ? "Bản ghi local-3" : name(c.inference), " · ", c.model),
      note("Thay đổi nguồn trong phạm vi xét · ", ids(c.changes)));
    if (c.state !== "ready") {
      box.append(el("h2", {}, name(c.state)), changes(c.revision_check, jump));
      if (c.calls) box.append(trace(c));
      return box;
    }
    const cue = s => div(jump(s.id), " Chi tiết mô hình nêu · ", s.cue);
    function claim(x) {
      const k = x.check;
      const weak = x.based_on.filter(id => !c.claims.find(y => y.id === id)?.grounded);
      return anchor(x.id, label(refName(x.id), " · ", name(x.type), x.type === "inference" && " · " + name(x.bearing)),
        p(x.text), x.sources.map(cue),
        x.based_on.length > 0 && div("Tiền đề ", x.based_on.map(jump)),
        x.type === "inference" && div("Phản chứng · ", x.against.length ? x.against.map(cue) : "Mô hình không nêu"),
        x.resolve && note("Cần làm rõ · ", x.resolve),
        k ? el("div", {class:"verdict"},
          el("b", {class:x.grounded ? "" : "missing"}, x.grounded ? "Đạt kiểm căn cứ" : "Không đạt kiểm căn cứ"),
          " · Bộ kiểm: ", name(k.verdict),
          k.quoted === false && div("Chi tiết trích không khớp nguyên văn."),
          k.numbers_unmatched?.length > 0 && div("Số cần đối chiếu · ", ids(k.numbers_unmatched)),
          weak.length > 0 && div("Tiền đề chưa đạt · ", ids(weak)),
          fold("Lý do và đầu vào kiểm", k.note, note("Gắn với ý này · ", ids(k.seen))))
          : note(x.type === "unknown" ? "Không chấm điều chưa biết." : "Thiếu kết quả kiểm."));
    }
    function citations(key, id) {
      const matches = c.claims.filter(x => x[key].some(t => t.id === id));
      return matches.length ? matches.map(x => jump(x.id)) : "—";
    }
    const audit = c.audit;
    box.append(el("h2", {}, "Sau kiểm · ", name(c.status.grounded_status)),
      note("Mô hình đề xuất · ", name(c.status.model_status), " · Bộ kiểm dùng cùng mô hình."),
      c.status.reason && p(c.status.reason) || "",
      changes(c.revision_check, jump),
      el("div", {class:"split"},
        fold("Nhận định · " + c.claims.length,
          c.claims.length ? c.claims.map(claim) : p("Sổ trống. Không có nhận định để kiểm."),
          fold("Tóm tắt trước kiểm và cách hiểu khác", p(c.summary),
            c.hypotheses.length ? c.hypotheses.map(p) : "Không nêu cách hiểu khác.")),
        fold("Nguồn được phép xét · " + c.sources.length,
          note("Mã gồm tin, phiên bản và thành phần. Chỉ xét chữ và ảnh."),
          c.sources.map(s => {
            const row = anchor(s.id, label(el("span", {title:s.id}, sourceName(s.id, {...s, text:""})), s.forwarded && " · Chuyển tiếp",
              s.reply && " · Trả lời " + s.reply),
              s.kind === "text" && p(s.text),
              note(c.reviewed.includes(s.id) ? "Có trong lượt kết luận" : "Vắng ở lượt kết luận"),
              div("Trích ", citations("sources", s.id)),
              div("Phản chứng ", citations("against", s.id)));
            if (s.kind === "image") image(row, s, c.calls);
            return row;
          }))),
      fold("Liên hệ chỉ để tìm kiếm · " + c.links.length,
        note("Liên hệ do mô hình đề xuất, có thể sai cả chiều. Không tính là căn cứ."),
        c.links.map(l => el("article", {}, jump(l.a), " → ", jump(l.b), " · ", name(l.relation),
          " · ", name(l.status), p(l.reason), l.evidence.map(cue)))),
      fold("Truy xuất trước khi xem toàn bộ", div("Ban đầu · ", ids(c.initial)),
        c.retrievals.map(r => div("Tìm · ", r.query || "Từ nguồn mới", " → ", ids(r.returned),
          r.paths.map(t => note(t.path.join(" → "))))),
        c.rounds.map((r,i) => div("Vòng ", i+1, " đã xem · ", ids(r.seen), note("Hỏi tiếp · ", r.query || "Không"))),
        label("Gửi để kết luận · ", ids(c.reviewed)), div("Bỏ ngoài lượt kết luận · ", ids(c.not_retrieved)),
        note("Bước liên kết có thể đã thấy cả nguồn bị bỏ. Xem đầu vào từng lượt.")),
      trace(c),
      fold("Đối chứng xem toàn bộ · không dùng để kết luận",
        !audit ? "Không có lượt đối chứng." : audit.error ? "Lượt đối chứng lỗi." :
          div(name(audit.ledger.status), " · Trước kiểm", p(audit.ledger.summary),
            note("Trích thêm ngoài phần truy xuất · ", ids(audit.retrieval_gap)))));
    return box;
  }

  async function read(path) {
    const response = await fetch(path, {cache:"no-store", redirect:"error", signal:AbortSignal.timeout(3500)});
    if (!response.ok) throw Error();
    return response.json();
  }
  async function recording() {
    intro.textContent = "Ca hư cấu · Không gọi mô hình. Chọn từng mốc để kiểm khoản tiền, số tài khoản và căn cứ còn lại sau khi hủy. V4 chỉ đánh giá, nền tảng quyết định can thiệp.";
    try {
      const runs = await read("/static/v4-example.json");
      const phases = ["Hóa đơn", "Yêu cầu chuyển", "Sửa thành hủy", "Tắt quyền ảnh", "Thu hồi tin", "Cấp lại ảnh"];
      // The milestone lives in the address (?moc=N) so a reload or a shared tab returns to it.
      // Focus stays on the milestone button; a status line names the milestone shown.
      const current = el("p", {class:"note", role:"status", id:"moc-hien"});
      function show(i, save) {
        report.replaceChildren(conversation(runs[i]));
        Array.from(nav.children).forEach((b,j) => {
          b.setAttribute("aria-pressed", String(j === i));
          if (j === i) b.setAttribute("aria-current", "step"); else b.removeAttribute("aria-current");
        });
        current.textContent = `Đang xem mốc ${i + 1}/${phases.length} · ${phases[i]}`;
        if (save) {
          const url = new URL(location.href);
          url.searchParams.set("moc", String(i + 1));
          history.replaceState(history.state, "", url);
        }
      }
      phases.forEach((title,i) => nav.append(el("button", {type:"button", onclick:() => show(i, true)}, i+1, " · ", title)));
      nav.after(current);
      const asked = Number(new URLSearchParams(location.search).get("moc"));
      show(Number.isInteger(asked) && asked >= 1 && asked <= Math.min(phases.length, runs.length) ? asked - 1 : 1, false);
    } catch {
      notice.textContent = "Không đọc được bản ghi. Thử tải lại.";
    }
  }
  function clear() {
    epoch++;
    clearTimeout(timer);
    signature = "";
    report.replaceChildren();
    notice.replaceChildren();
  }
  async function refresh(token) {
    try {
      const {conversations} = await read(base + "/v4");
      if (token !== epoch) return;
      const next = JSON.stringify(conversations.map(c => [c.id,c.revision,c.state]));
      if (!conversations.length) throw Error();
      if (next !== signature) {
        report.replaceChildren(...conversations.map(conversation));
        signature = next;
        notice.textContent = "Đang theo dõi · " + conversations.length + " hội thoại";
      }
      timer = setTimeout(() => refresh(token), 900);
    } catch {
      if (token !== epoch) return;
      clear();
      notice.append("Không xác nhận được quyền hoặc phiên V4. Đã ẩn kết quả. ",
        el("button", {onclick:resume}, "Kiểm tra lại"));
    }
  }
  function resume() {
    clear();
    if (!document.hidden) {
      notice.textContent = "Đang kiểm tra phiên…";
      refresh(epoch);
    }
  }
  if (demo) return recording();
  intro.textContent = "Chỉ gửi chữ và ảnh hư cấu. Mở chat rồi trở lại đây để xét tin mới, sửa hoặc thu quyền. Cảnh báo trong chat do hệ khác xử lý.";
  let windows;
  try { windows = JSON.parse(sessionStorage.getItem("v4-" + sid)); } catch {}
  if (!windows || !/^[\w-]+$/.test(sid)) {
    notice.textContent = "Thiếu thông tin mở chat. Hãy tạo phiên V4 mới từ trang Lab trong thẻ này.";
    return;
  }
  for (const [id,path] of Object.entries(windows).sort()) {
    if (/^\/chat\/[\w-]+$/.test(path)) nav.append(el("a", {
      href:path, target:"_blank", rel:"noopener noreferrer",
    }, "Mở chat · ", id));
  }
  window.addEventListener("pagehide", clear);
  window.addEventListener("pageshow", resume);
  document.addEventListener("visibilitychange", resume);
})();

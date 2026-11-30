"use strict";
// ------------------------------------------------------------------ tab Kho ảnh
// Nhân vật + bot có sẵn (SAMPLE/_chung/kho-nhan-vat) và ảnh người dùng tự thêm (userdata/studio/kho-them), gồm cả thể loại tự tạo: nền, đạo cụ...
// Bấm ảnh để xem lớn, bấm mã để chép (dán vào "refs" của biến thể, ô "mã kho ảnh" trong trình sửa, hoặc ô mô tả nhóm biến thể).
const KHO_SAN = [   // dùng khi máy chủ chưa có API thể loại (Studio chưa mở lại sau khi cập nhật)
  { id: "nguoi", ten: "Nhân vật", tien_to: "NAM/NU", co_san: true, thuoc_tinh: [{ k: "gioi", ten: "Giới", gia_tri: [] }, { k: "tuoi", ten: "Tuổi", gia_tri: [] }, { k: "thi_truong", ten: "Thị trường", gia_tri: [] }] },
  { id: "bot", ten: "Bot / robot", tien_to: "BOT", co_san: true, thuoc_tinh: [{ k: "bot", ten: "Bot", gia_tri: [] }, { k: "loai_bot", ten: "Loại bot", gia_tri: [] }, { k: "thi_truong", ten: "Thị trường", gia_tri: [] }] }];
const KHO_MAU = [   // mẫu điền nhanh khi tạo thể loại
  { ten: "Nền", tien_to: "NEN", ghi_chu: "Ảnh bối cảnh không có người, gắn vào token NEN_...", thuoc_tinh: [{ ten: "Không gian", gia_tri: ["Trong nhà", "Ngoài trời"] }, { ten: "Thị trường", gia_tri: ["Âu Mỹ", "Latinh", "India"] }] },
  { ten: "Đạo cụ", tien_to: "DAOCU", ghi_chu: "Ảnh một vật dụng, nhân vật cầm hoặc đặt trong cảnh", thuoc_tinh: [{ ten: "Loại", gia_tri: ["Đồ dùng", "Phương tiện", "Giấy tờ"] }] },
  { ten: "Trang phục", tien_to: "DO", ghi_chu: "Ảnh trang phục, chỉ lấy quần áo, không lấy mặt", thuoc_tinh: [{ ten: "Giới", gia_tri: ["Nam", "Nữ"] }, { ten: "Nghề", gia_tri: [] }] },
  { ten: "Logo", tien_to: "LOGO", ghi_chu: "Logo thương hiệu", thuoc_tinh: [{ ten: "Thương hiệu", gia_tri: [] }] }];
const KHO_CU = "Studio đang chạy bản cũ. Tắt hẳn Studio rồi mở lại để dùng tính năng thêm ảnh.";
const khoPl = x => x.pl ?? (x.loai === "bot" ? [x.bot, x.loai_bot, x.thi_truong] : [x.gioi, x.tuoi, x.thi_truong]).join(" · ");
const khoBoDau = s => String(s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/g, "d").replace(/Đ/g, "D").toUpperCase();

// Nạp danh mục kho (S.kho), thể loại (S.khoTL) và danh sách gợi ý của ô "mã kho ảnh" trong trình sửa biến thể.
async function khoNap(lai) {
  if (S.kho && S.khoTL && !lai) return;
  const [ds, tl] = await Promise.all([api("kho").catch(() => []), api("kho/loai").catch(() => null)]);
  S.khoCu = !Array.isArray(tl) || tl.some(t => t.ma);   // máy chủ bản cũ trả danh sách ảnh cho mọi /api/kho/...
  S.kho = ds; S.khoTL = S.khoCu ? KHO_SAN : tl;
  let dl = document.getElementById("kho-ds");
  if (!dl) { dl = document.createElement("datalist"); dl.id = "kho-ds"; document.body.appendChild(dl); }
  dl.innerHTML = ds.map(k => `<option value="${esc(k.ma)}">${esc(khoPl(k))}</option>`).join("");
}

async function pageKho() {
  const tok = S.rtok;
  setTop("Kho ảnh", `<button class="btn" id="kh-loai">${ico("layers")}Thêm thể loại</button><button class="btn primary" id="kh-them">${ico("plus")}Thêm ảnh</button>`);
  await khoNap(); if (tok !== S.rtok) return;
  const F = S.khoF || (S.khoF = { loai: "", q: "", them: false, a: {} });
  const seg = (key, cur, opts) => `<div class="seg" data-kf="${esc(key)}">${[["", "Tất cả"], ...opts].map(([v, n]) => `<button data-v="${esc(v)}" class="${cur === v ? "on" : ""}">${esc(n)}</button>`).join("")}</div>`;
  const anh = (p, x) => `/${p}/${encodeURIComponent(x.ma)}${x.v ? "?v=" + x.v : ""}`;
  const card = x => `<div class="kh-card" data-ma="${esc(x.ma)}">
      <div class="kh-img${x.them && !["nguoi", "bot"].includes(x.loai) ? " fit" : ""}"><img loading="lazy" data-zoom data-full="${anh("kho", x)}" src="${anh("kho-nho", x)}" title="${esc(x.ma)}" alt="${esc(x.ma)}">
        ${x.them ? `<div class="kh-act"><button class="ib" data-khsua title="Sửa">${ico("gear")}</button><button class="ib danger" data-khxoa title="Xoá khỏi kho">${ico("trash")}</button></div>` : ""}</div>
      <button class="kh-ma" data-copy="${esc(x.ma)}" title="Bấm để chép mã">${esc(x.ma)}</button>
      <div class="kh-meta" title="${esc([khoPl(x), x.mo_ta].filter(Boolean).join("\n"))}">${x.them ? "<b>Tự thêm</b>" : ""}${x.them && khoPl(x) ? " · " : ""}${esc(khoPl(x))}</div></div>`;
  const draw = () => {
    const all = S.kho, TL = S.khoTL, t = TL.find(x => x.id === F.loai);
    if (F.loai && !t) { F.loai = ""; F.a = {}; return draw(); }
    const words = khoBoDau(F.q).split(/[\s,;]+/).filter(Boolean);
    const hay = x => khoBoDau(x.ma + " " + (x.ten || "") + " " + khoPl(x)), moTa = x => khoBoDau(x.mo_ta);
    const list = all.filter(x => (!F.loai || x.loai === F.loai) && (!F.them || x.them) && Object.entries(F.a).every(([k, v]) => !v || x[k] === v)
      && words.every(w => hay(x).includes(w) || (w.length > 3 && moTa(x).includes(w))));
    // nhóm lọc: của thể loại đang chọn; chưa chọn thể loại thì chỉ lọc theo thị trường (chung cho người và bot)
    const attrs = (t ? t.thuoc_tinh : [{ k: "thi_truong", ten: "Thị trường", gia_tri: [] }]).map(a => {
      const co = [...new Set(all.filter(x => (!t || x.loai === t.id) && x[a.k]).map(x => x[a.k]))];
      return { ...a, vs: [...(a.gia_tri || []), ...co.filter(v => !(a.gia_tri || []).includes(v))] }; }).filter(a => a.vs.length);
    const nThem = all.filter(x => x.them).length;
    $("#view").innerHTML = `<div class="kh">
      <div class="kh-bar">
        <input class="input" id="kh-q" placeholder="Tìm theo mã, tên, mô tả. Vd: NU-30-45 hoặc AUMY 05" value="${esc(F.q)}" style="width:330px">
        ${seg("loai", F.loai, TL.map(x => [x.id, `${x.ten} (${all.filter(y => y.loai === x.id).length})`]))}
        ${nThem ? `<button class="btn sm ${F.them ? "primary" : ""}" id="kh-chithem">Tự thêm (${nThem})</button>` : ""}
        <span class="kh-n">${list.length} / ${all.length}</span>
        ${F.loai || F.q || F.them || Object.values(F.a).some(Boolean) ? `<button class="btn sm ghost" id="kh-clear">Bỏ lọc</button>` : ""}
      </div>
      <div class="kh-bar">${attrs.map(a => `<label>${esc(a.ten)}</label>${seg("a:" + a.k, F.a[a.k] || "", a.vs.map(v => [v, v]))}`).join("")}</div>
      ${t && !t.co_san ? `<div class="kh-bar kh-note"><span>Mã <code>${esc(t.tien_to)}-…</code>${t.ghi_chu ? " · " + esc(t.ghi_chu) : ""}</span><button class="btn sm" id="kh-suatl">${ico("gear")}Sửa thể loại</button><button class="btn sm danger" id="kh-xoatl">${ico("trash")}Xoá thể loại</button></div>` : ""}
      ${all.length ? "" : `<div class="empty">Kho chưa có ảnh nào.</div>`}
      ${all.length && !list.length ? `<div class="empty">${t && !all.some(x => x.loai === t.id) ? `<div>Thể loại “${esc(t.ten)}” chưa có ảnh.</div><button class="btn primary" id="kh-them2">${ico("plus")}Thêm ảnh</button>` : "Không có ảnh nào khớp bộ lọc."}</div>` : ""}
      <div class="kh-grid">${list.map(card).join("")}</div></div>`;
    const q = $("#kh-q");
    q.oninput = () => { F.q = q.value; const p = q.selectionStart; draw(); const n = $("#kh-q"); n.focus(); n.setSelectionRange(p, p); };
  };
  const veLai = async loai => { await khoNap(true); if (S.route.page !== "kho") return; if (loai !== undefined && F.loai !== loai) Object.assign(F, { loai, q: "", a: {}, them: false }); draw(); };
  const them = () => S.khoCu ? toast(KHO_CU, 1) : khoThemModal(F.loai, veLai);
  $("#kh-them").onclick = them;
  $("#kh-loai").onclick = () => S.khoCu ? toast(KHO_CU, 1) : khoLoaiModal(null, t => veLai(t.id));
  // kéo thả ảnh thẳng vào tab: mở hộp thêm ảnh với các ảnh đó
  $("#view").ondragover = e => { if (S.route.page === "kho" && [...e.dataTransfer.types].includes("Files")) e.preventDefault(); };
  $("#view").ondrop = e => { if (S.route.page !== "kho" || !e.dataTransfer.files.length) return; e.preventDefault(); S.khoCu ? toast(KHO_CU, 1) : khoThemModal(F.loai, veLai, e.dataTransfer.files); };
  $("#view").onclick = async e => {
    if (S.route.page !== "kho") return;
    const b = e.target.closest("[data-kf] button");
    if (b) {
      const k = b.parentElement.dataset.kf, v = b.dataset.v;
      if (k === "loai") { F.loai = v; F.a = {}; } else F.a[k.slice(2)] = v;
      return draw();
    }
    const t = S.khoTL.find(x => x.id === F.loai);
    if (e.target.closest("#kh-clear")) { Object.assign(F, { loai: "", q: "", them: false, a: {} }); return draw(); }
    if (e.target.closest("#kh-chithem")) { F.them = !F.them; return draw(); }
    if (e.target.closest("#kh-them2")) return them();
    if (e.target.closest("#kh-suatl")) return khoLoaiModal(t, () => veLai());
    if (e.target.closest("#kh-xoatl")) {
      if (!confirm(`Xoá thể loại “${t.ten}”?`)) return;
      try { await api("kho/loai/" + encodeURIComponent(t.id), { method: "DELETE" }); toast("Đã xoá thể loại " + t.ten); await veLai(""); } catch (er) { toast(er.message, 1); }
      return;
    }
    const cd = e.target.closest(".kh-card"), x = cd && S.kho.find(y => y.ma === cd.dataset.ma);
    if (x && e.target.closest("[data-khsua]")) return khoSuaModal(x, () => veLai());
    if (x && e.target.closest("[data-khxoa]")) {
      if (!confirm(`Xoá ${x.ma} khỏi kho? Dự án đã gắn ảnh này vẫn giữ ảnh; biến thể mới sẽ không dùng được mã này nữa.`)) return;
      try { await api("kho/muc/" + encodeURIComponent(x.ma), { method: "DELETE" }); toast("Đã xoá " + x.ma); await veLai(); } catch (er) { toast(er.message, 1); }
      return;
    }
    const c = e.target.closest("[data-copy]");
    if (c) {
      const ma = c.dataset.copy, done = () => toast("Đã chép mã " + ma);
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(ma).then(done, () => toast("Không chép được, mã: " + ma, 1));
      else { const ta = document.createElement("textarea"); ta.value = ma; document.body.appendChild(ta); ta.select(); document.execCommand("copy"); ta.remove(); done(); }
    }
  };
  draw();
}

// Ô nhập các thuộc tính của một thể loại. Người / bot và thể loại tự tạo: chọn giá trị đã có hoặc gõ giá trị mới (giá trị mới tự thành nút lọc).
function khoAttrHtml(t, val = {}) {
  return (t.thuoc_tinh || []).map(a => {
    const vs = [...new Set([...(a.gia_tri || []), ...S.kho.filter(x => x.loai === t.id && x[a.k]).map(x => x[a.k])])], v = val[a.k] || "";
    return `<div class="f"><label>${esc(a.ten)}${a.bat_buoc ? " *" : ""}</label>${a.chi_chon
      ? `<select data-at="${esc(a.k)}"><option value="">Chọn…</option>${vs.map(o => `<option ${o === v ? "selected" : ""}>${esc(o)}</option>`).join("")}</select>`
      : `<input data-at="${esc(a.k)}" list="kh-dl-${esc(a.k)}" value="${esc(v)}" placeholder="Chọn hoặc gõ mới"><datalist id="kh-dl-${esc(a.k)}">${vs.map(o => `<option value="${esc(o)}">`).join("")}</datalist>`}</div>`;
  }).join("");
}
const khoAttrVal = box => Object.fromEntries([...box.querySelectorAll("[data-at]")].map(el => [el.dataset.at, el.value.trim()]));
const khoB64 = f => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result.split(",")[1]); r.onerror = () => no(new Error("Không đọc được file")); r.readAsDataURL(f); });
const khoModalDong = e => { if (e.target.closest("#mx") || e.target.closest("#mx2")) { closeModal(); return true; } };

// Thêm một hoặc nhiều ảnh: chọn thể loại, phân loại chung, rồi tên + mô tả từng ảnh.
function khoThemModal(loai0, xong, files0) {
  let loai = loai0 || "nguoi", rows = [], n = 0, busy = false;
  openModal(`<div class="mbox wide"><h2>Thêm ảnh vào kho <button class="ib" id="mx">${ico("x")}</button></h2>
    <div class="kh-f2"><div class="f"><label>Thể loại</label><select id="kt-loai"></select></div><div id="kt-at" class="kh-at"></div></div>
    <div class="kh-hint" id="kt-hint"></div>
    <label class="kh-drop" id="kt-drop">${ico("img")}<span>Bấm để chọn ảnh, kéo thả vào đây, hoặc dán (Ctrl+V). Chọn được nhiều ảnh.</span><input type="file" id="kt-file" accept="image/*" multiple hidden></label>
    <div id="kt-rows"></div>
    <div class="mact"><button class="btn" id="mx2">Đóng</button><button class="btn primary" id="kt-ok" disabled>Thêm vào kho</button></div></div>`);
  const box = $("#modal .mbox"), tl = () => S.khoTL.find(t => t.id === loai) || S.khoTL[0];
  const drawLoai = () => {
    const keep = khoAttrVal(box);
    $("#kt-loai").innerHTML = S.khoTL.map(t => `<option value="${esc(t.id)}" ${t.id === loai ? "selected" : ""}>${esc(t.ten)}</option>`).join("") + `<option value="+">+ Tạo thể loại mới…</option>`;
    $("#kt-at").innerHTML = khoAttrHtml(tl(), keep);
    $("#kt-hint").textContent = tl().co_san ? (loai === "nguoi" ? "Nên dùng ảnh toàn thân, đứng, nền trơn. Mã tự sinh theo giới, tuổi, thị trường (số từ 101)." : "Nên dùng ảnh toàn thân, nền trơn. Mã tự sinh theo bot, loại bot, thị trường (số từ 101).")
      : `Mã tự sinh: ${tl().tien_to}-<tên ảnh>-01.${tl().ghi_chu ? " Cách dùng: " + tl().ghi_chu : ""}`;
  };
  const drawRows = () => {
    $("#kt-rows").innerHTML = rows.map(r => `<div class="kh-row" data-r="${r.id}"><img src="${r.url}" alt=""><div>
        <div class="kh-rf"><input class="input" data-rk="ten" placeholder="Tên ngắn (tuỳ chọn), vd. Quán cà phê" value="${esc(r.ten)}"><input class="input" data-rk="ma" placeholder="Mã tự đặt (tuỳ chọn)" value="${esc(r.ma)}"></div>
        <textarea class="input" data-rk="mo_ta" rows="2" placeholder="Mô tả ảnh bằng tiếng Anh để Claude và Muse dùng, vd. a cozy coffee shop with wooden tables and warm light">${esc(r.mo_ta)}</textarea>
        <div class="kh-rm"><span>${esc(r.f.name)} · ${(r.f.size / 1048576).toFixed(1)}MB</span>${r.err ? `<b>${esc(r.err)}</b>` : ""}</div></div>
      <button class="ib danger" data-rx title="Bỏ ảnh này">${ico("x")}</button></div>`).join("");
    const b = $("#kt-ok"); b.disabled = !rows.length || busy; b.textContent = busy ? "Đang thêm…" : rows.length > 1 ? `Thêm ${rows.length} ảnh vào kho` : "Thêm vào kho";
  };
  const nhan = fs => {
    const ok = [...fs].filter(f => f.type.startsWith("image/"));
    if (ok.length < fs.length) toast("Bỏ qua file không phải ảnh", 1);
    ok.forEach(f => rows.push({ id: ++n, f, url: URL.createObjectURL(f), ten: "", ma: "", mo_ta: "", err: "" }));
    drawRows();
  };
  const bo = r => { URL.revokeObjectURL(r.url); rows = rows.filter(x => x !== r); };
  box.onchange = e => {
    if (e.target.id === "kt-file") { const fs = [...e.target.files]; e.target.value = ""; return nhan(fs); }
    if (e.target.id !== "kt-loai") return;
    if (e.target.value !== "+") { loai = e.target.value; return drawLoai(); }
    e.target.value = loai;   // tạo thể loại rồi quay lại đây, giữ các ảnh đã chọn
    khoLoaiModal(null, async t => { await xong(t.id); khoThemModal(t.id, xong, rows.map(r => r.f)); }, () => khoThemModal(loai, xong, rows.map(r => r.f)));
  };
  box.oninput = e => { const el = e.target.closest("[data-rk]"); if (el) rows.find(r => r.id === +el.closest("[data-r]").dataset.r)[el.dataset.rk] = el.value; };
  box.ondragover = e => { e.preventDefault(); $("#kt-drop").classList.add("on"); };
  box.ondragleave = e => { if (!box.contains(e.relatedTarget)) $("#kt-drop").classList.remove("on"); };
  box.ondrop = e => { e.preventDefault(); $("#kt-drop").classList.remove("on"); if (!busy) nhan(e.dataTransfer.files); };
  const dan = e => { if (!box.isConnected) return document.removeEventListener("paste", dan); const fs = [...(e.clipboardData || {}).files || []]; if (fs.length && !busy) { e.preventDefault(); nhan(fs); } };
  document.addEventListener("paste", dan);
  $("#modal").onclick = async e => {
    if (busy) return;
    if (khoModalDong(e)) return;
    const rx = e.target.closest("[data-rx]");
    if (rx) { bo(rows.find(r => r.id === +rx.closest("[data-r]").dataset.r)); return drawRows(); }
    if (!e.target.closest("#kt-ok") || !rows.length) return;
    const t = tl(), tt = khoAttrVal(box), thieu = t.thuoc_tinh.find(a => a.bat_buoc && !tt[a.k]);
    if (thieu) return toast("Chưa chọn " + thieu.ten, 1);
    const done = []; busy = window._mlock = true; drawRows();
    for (const r of [...rows]) {   // lần lượt: ảnh lỗi ở lại danh sách kèm lý do, ảnh xong thì ra khỏi danh sách
      try { done.push(await api("kho/muc", { body: { loai: t.id, tt, ten: r.ten, ma: r.ma, mo_ta: r.mo_ta, data: await khoB64(r.f) } })); bo(r); }
      catch (er) { r.err = er.message; }
      drawRows();
    }
    busy = window._mlock = false; drawRows();
    if (done.length) { toast(done.length === 1 ? "Đã thêm " + done[0].ma : `Đã thêm ${done.length} ảnh`); await xong(t.id); }
    if (rows.length) toast(`${rows.length} ảnh chưa thêm được, xem lý do ở từng ảnh`, 1); else closeModal();
  };
  drawLoai(); drawRows();
  if (files0 && files0.length) nhan(files0);
}

// Sửa một ảnh tự thêm: tên, mô tả, phân loại, thay ảnh. Mã giữ nguyên.
function khoSuaModal(x, xong) {
  const t = S.khoTL.find(q => q.id === x.loai) || { thuoc_tinh: [] };
  let file = null;
  openModal(`<div class="mbox"><h2>Sửa ${esc(x.ma)} <button class="ib" id="mx">${ico("x")}</button></h2>
    <div class="kh-row" style="border:0;padding:0 0 12px"><img id="ks-img" src="/kho-nho/${encodeURIComponent(x.ma)}?v=${x.v || 0}" alt=""><div><label class="btn sm">${ico("img")}Thay ảnh<input type="file" id="ks-file" accept="image/*" hidden></label>
      <div class="kh-hint" style="margin-top:8px">Mã giữ nguyên để các biến thể đang ghi mã này vẫn dùng được. Dự án đã gắn ảnh cũ giữ ảnh cũ.</div></div></div>
    <div class="f"><label>Tên</label><input id="ks-ten" value="${esc(x.ten || "")}"></div>
    <div class="kh-at">${khoAttrHtml(t, x)}</div>
    <div class="f"><label>Mô tả (tiếng Anh)</label><textarea id="ks-mt" rows="3">${esc(x.mo_ta || "")}</textarea></div>
    <div class="mact"><button class="btn" id="mx2">Huỷ</button><button class="btn primary" id="ks-ok">Lưu</button></div></div>`);
  $("#ks-file").onchange = e => { file = e.target.files[0] || null; if (file) $("#ks-img").src = URL.createObjectURL(file); };
  $("#modal").onclick = async e => {
    if (khoModalDong(e) || !e.target.closest("#ks-ok")) return;
    const b = $("#ks-ok"); b.disabled = true;
    try {
      await api("kho/muc/" + encodeURIComponent(x.ma), { method: "PUT", body: { ten: $("#ks-ten").value, mo_ta: $("#ks-mt").value, tt: khoAttrVal($("#modal .mbox")), data: file ? await khoB64(file) : undefined } });
      closeModal(); toast("Đã lưu " + x.ma); await xong();
    } catch (er) { toast(er.message, 1); b.disabled = false; }
  };
}

// Tạo (t = null) hoặc sửa một thể loại tự tạo: tên, tiền tố mã, cách dùng, các nhóm phân loại. huy: gọi khi bấm Huỷ (quay lại hộp trước).
function khoLoaiModal(t, xong, huy) {
  let d = t ? JSON.parse(JSON.stringify(t)) : { ten: "", tien_to: "", ghi_chu: "", thuoc_tinh: [] };
  const coAnh = t && S.kho.some(x => x.loai === t.id);
  const draw = () => {
    openModal(`<div class="mbox" style="width:min(640px,100%)"><h2>${t ? "Sửa thể loại" : "Thêm thể loại"} <button class="ib" id="mx">${ico("x")}</button></h2>
      ${t ? "" : `<div class="kh-bar" style="margin-bottom:14px"><label>Mẫu nhanh</label>${KHO_MAU.map((m, i) => S.khoTL.some(x => x.ten === m.ten || x.tien_to === m.tien_to) ? "" : `<button class="btn sm" data-mau="${i}">${esc(m.ten)}</button>`).join("")}</div>`}
      <div class="kh-rf"><div class="f"><label>Tên thể loại *</label><input id="kl-ten" maxlength="40" value="${esc(d.ten)}" placeholder="vd. Nền"></div>
        <div class="f"><label>Tiền tố mã</label><input id="kl-tt" maxlength="12" value="${esc(d.tien_to)}" ${coAnh ? "disabled title='Đã có ảnh nên không đổi được'" : ""} placeholder="tự lấy theo tên"></div></div>
      <div class="f"><label>Cách dùng (Claude đọc để biết gắn ảnh vào đâu)</label><textarea id="kl-gc" rows="2" maxlength="400" placeholder="vd. Ảnh bối cảnh không có người, gắn vào token NEN_...">${esc(d.ghi_chu || "")}</textarea></div>
      <div class="f" style="margin-bottom:6px"><label>Nhóm phân loại (để lọc, tuỳ chọn). Các giá trị cách nhau bằng dấu phẩy</label></div>
      ${d.thuoc_tinh.map((a, i) => `<div class="kh-attr" data-i="${i}"><input class="input" data-an placeholder="Tên nhóm, vd. Không gian" value="${esc(a.ten)}"><input class="input" data-av placeholder="Giá trị, vd. Trong nhà, Ngoài trời" value="${esc((a.gia_tri || []).join(", "))}"><button class="ib danger" data-ax title="Bỏ nhóm">${ico("x")}</button></div>`).join("")}
      ${d.thuoc_tinh.length < 6 ? `<button class="btn sm" id="kl-add">${ico("plus")}Thêm nhóm</button>` : ""}
      <div class="mact"><button class="btn" id="mx2">Huỷ</button><button class="btn primary" id="kl-ok">${t ? "Lưu" : "Tạo thể loại"}</button></div></div>`);
  };
  const doc = () => {
    d.ten = $("#kl-ten").value; d.tien_to = $("#kl-tt").value; d.ghi_chu = $("#kl-gc").value;
    d.thuoc_tinh = [...$("#modal").querySelectorAll(".kh-attr")].map(el => ({ k: d.thuoc_tinh[+el.dataset.i].k, ten: el.querySelector("[data-an]").value, gia_tri: el.querySelector("[data-av]").value.split(/[,;\n]/).map(s => s.trim()).filter(Boolean) }));
  };
  draw();
  $("#modal").onclick = async e => {
    if (e.target.closest("#mx") || e.target.closest("#mx2")) { closeModal(); return huy && huy(); }
    const m = e.target.closest("[data-mau]"), ax = e.target.closest("[data-ax]");
    if (m) { d = JSON.parse(JSON.stringify(KHO_MAU[+m.dataset.mau])); return draw(); }
    if (ax) {
      doc(); const i = +ax.closest(".kh-attr").dataset.i, a = d.thuoc_tinh[i];
      const c = t && a.k ? S.kho.filter(x => x.loai === t.id && x[a.k]).length : 0;
      if (c && !confirm(`Bỏ nhóm “${a.ten}”? ${c} ảnh sẽ mất giá trị của nhóm này khi lưu.`)) return;
      d.thuoc_tinh.splice(i, 1); return draw();
    }
    if (e.target.closest("#kl-add")) { doc(); d.thuoc_tinh.push({ ten: "", gia_tri: [] }); draw(); return [...$("#modal").querySelectorAll("[data-an]")].pop().focus(); }
    if (!e.target.closest("#kl-ok")) return;
    doc(); const b = $("#kl-ok"); b.disabled = true;
    try {
      const r = await api("kho/loai" + (t ? "/" + encodeURIComponent(t.id) : ""), { method: t ? "PUT" : "POST", body: d });
      closeModal(); toast(t ? "Đã lưu thể loại " + r.ten : "Đã tạo thể loại " + r.ten); await xong(r);
    } catch (er) { toast(er.message, 1); b.disabled = false; }
  };
}

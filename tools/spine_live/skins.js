// Cửa sổ Skins (2026-11-20, nằm dưới bảng Properties, giống panel Skins của Spine). 2026-12-01 (người dùng: "thêm mục skin để làm nhiều
// skin trong 1 file như Spine, ngay dưới Properties"): hiện LUÔN khi mở file (trước chỉ hiện khi file đã có từ 2 skin, nên file 1 skin
// không có chỗ để tạo skin) và làm được skin ngay trên trang:
//   + Mới (skin trống) · ⧉ Chép (nhân đôi skin đang xem) · ✎ Tên · ✕ Xoá (bấm 2 lần) — server: spine_skin.py (POST /api/spine/skin),
//   mỗi lệnh một bước Hoàn tác / một dòng History.
//   Bấm một dòng = xem skin đó (dòng đang dùng tô sáng). Bên dưới: "Ảnh của skin" cho skin đang xem, mỗi slot một dòng:
//     slot có ảnh trong skin  -> ô chọn ảnh (đổi ảnh = đổi path trong thư mục images, mesh giữ lưới) + ✕ bỏ khỏi skin;
//     slot chưa có (skin khác có) -> nút ＋ chép ảnh từ skin khác vào skin này (rồi đổi ảnh).
//   Skin default trống thì không xem riêng được (trang tự chọn skin đầu, anims.js skinSync).
// Xương riêng của skin chỉ hiện / chọn được khi skin đó đang dùng (lọc ở index.html, outliner.js, anims.js...). Thu (⟩) về tab ở cột
// phải, thả nổi / gắn lại bằng nút ⧉ / ⇥ (layout.js), kéo tự do khi nổi (float.js). Dùng biến chung: player, cur, store, setStatus, $, edPost, build, snapshot.
(() => {
  const main = document.querySelector("main");
  const panel = document.createElement("aside");
  panel.id = "skinPanel"; panel.hidden = true;
  panel.innerHTML = `<div id="skinHead"><b>Skins</b><span id="skCount"></span>
      <button id="skFold" title="Thu cửa sổ Skins vào cạnh phải">⟩</button></div>
    <div id="skBody">
      <div id="skTools"><button id="skNew" title="Tạo skin mới (trống, dùng ảnh của skin default; nếu skin default trống thì chép từ skin đang xem)">＋ Mới</button>
        <button id="skCopy" title="Nhân đôi skin đang xem (chép mọi ảnh) rồi đổi ảnh từng slot">⧉ Chép</button>
        <button id="skRen" title="Đổi tên skin đang xem">✎ Tên</button>
        <button id="skDel" title="Xoá skin đang xem (bấm 2 lần; Hoàn tác được)">✕ Xoá</button></div>
      <div id="skForm" hidden><input id="skName" placeholder="tên skin, vd gold" autocomplete="off"><button id="skOk" class="primary">Tạo</button><button id="skNo">Huỷ</button></div>
      <div id="skinList"></div>
      <div id="skAtt"><div class="skT">Ảnh của skin <b id="skCur"></b></div><div id="skAttList"></div></div>
    </div>`;
  main.appendChild(panel);
  const tab = document.createElement("button");
  tab.id = "skinTab"; tab.textContent = "◀ Skins"; tab.title = "Mở lại cửa sổ Skins"; tab.hidden = true;
  main.appendChild(tab);
  const st = document.createElement("style");
  st.textContent = `#skinPanel{position:absolute;top:12px;left:200px;width:260px;max-height:min(70%,460px);z-index:6;display:flex;flex-direction:column;
      background:var(--raise);border:1px solid var(--line);border-radius:8px;box-shadow:0 2px 10px #0004;font-size:11px;overflow:hidden}
    #skinPanel[hidden],#skinPanel.folded{display:none}
    #skinHead{display:flex;gap:6px;align-items:center;padding:6px 8px;border-bottom:1px solid var(--line)} #skinHead b{flex:1}
    #skCount{color:var(--mute)} #skFold{padding:0 6px}
    #skBody{display:flex;flex-direction:column;min-height:0;overflow:auto}
    #skTools{display:flex;gap:4px;padding:5px 8px;flex-wrap:wrap} #skTools button{padding:1px 7px;font-size:11px}
    #skTools button:disabled{opacity:.4}
    #skForm{display:flex;gap:4px;padding:0 8px 5px} #skForm input{flex:1;min-width:0}
    #skinList{overflow:auto;padding:2px 0;max-height:150px;flex:0 0 auto;border-top:1px solid var(--line)}
    .skrow{display:flex;gap:6px;align-items:center;padding:3px 8px;cursor:pointer;white-space:nowrap}
    .skrow:hover{background:var(--panel)} .skrow .ic{width:14px;text-align:center;opacity:.85} .skrow .nm{flex:1;overflow:hidden;text-overflow:ellipsis}
    .skrow .tg{color:var(--mute);font-size:10px} .skrow.cur{background:color-mix(in srgb,var(--accent) 28%,transparent);font-weight:600}
    .skrow.empty{opacity:.55;cursor:default}
    #skAtt{border-top:1px solid var(--line);padding:4px 0 6px} .skT{padding:2px 8px;color:var(--mute)} .skT b{color:var(--fg)}
    #skAttList{max-height:230px;overflow:auto}
    .skat{display:flex;gap:4px;align-items:center;padding:2px 8px} .skat .sl{width:84px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:0 0 auto}
    .skat select{flex:1;min-width:0;font-size:10px;padding:0 2px} .skat .x,.skat .add{padding:0 6px;font-size:11px}
    .skat.miss .sl{opacity:.6} .skat.miss .mu{flex:1;color:var(--mute);font-size:10px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .skat .x.arm{background:var(--bad) !important;color:#fff !important}
    #skinTab{position:absolute;right:0;top:50%;z-index:6;writing-mode:vertical-rl;padding:10px 4px;border-radius:8px 0 0 8px;border-right:0}`;
  document.head.appendChild(st);

  const K = { sig: "", avail: false, mode: null, imgs: [], imgsFor: null, busy: false, arm: null };
  const fold = on => { panel.classList.toggle("folded", on); tab.hidden = !(on && K.avail); store.set("skinFold", on ? "1" : "0") };
  $("skFold").onclick = () => fold(true);
  tab.onclick = () => fold(false);
  panel.classList.toggle("folded", store.get("skinFold", "0") === "1");

  const esc = t => String(t || "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const natt = sk => (sk.attachments || []).reduce((n, m) => n + (m ? Object.keys(m).length : 0), 0);
  const allSkins = sk => sk.data.skins;            // gồm default (kể cả trống)
  const curName = () => player?.skeleton?.skin?.name;

  // ảnh trong thư mục images của file (cho ô chọn ảnh); nạp lại sau mỗi lần sửa
  async function loadImgs(force) {
    if (!cur || (!force && K.imgsFor === cur.json)) return;
    K.imgsFor = cur.json;
    try { K.imgs = await (await fetch("/api/spine/skin/images?json=" + encodeURIComponent(cur.json), { cache: "no-store" })).json() } catch { K.imgs = [] }
    K.sig = "";
  }

  function render() {
    const sk = player?.skeleton;
    K.avail = !!(sk && cur);
    panel.hidden = !K.avail; tab.hidden = !(K.avail && panel.classList.contains("folded"));
    if (!K.avail) return;
    loadImgs();
    const skins = allSkins(sk), now = curName();
    const atts = skinAtts(sk, now);
    const sig = cur.json + "|" + now + "|" + K.mode + "|" + K.imgs.length + "|" + skins.map(x => x.name + ":" + natt(x) + ":" + (x.bones?.length || 0)).join(",") +
      "|" + atts.map(a => a.slot + ":" + (a.att ? a.att.name + ":" + (a.att.path || "") : "-" + a.from)).join(",");
    if (sig === K.sig) return; K.sig = sig;
    $("skCount").textContent = skins.filter(x => x.name !== "default" || natt(x)).length + " skin";
    $("skinList").innerHTML = skins.map(x => {
      const na = natt(x), nb = x.bones?.length || 0, bn = (x.bones || []).map(b => b.name).join(", "), emp = x.name === "default" && !na;
      return `<div class="skrow${x.name === now ? " cur" : ""}${emp ? " empty" : ""}" data-n="${esc(x.name)}" title="${esc(x.name)}${bn ? "\nxương riêng: " + esc(bn) : ""}\n${emp ? "skin default trống: không xem riêng được" : x.name === now ? "đang xem" : "bấm: xem skin này"}">
        <span class="ic">${x.name === now ? "●" : "○"}</span><span class="nm">${esc(x.name)}</span><span class="tg">${na} ảnh${nb ? " · " + nb + " xương" : ""}</span></div>`;
    }).join("");
    $("skinList").querySelectorAll(".skrow:not(.empty)").forEach(el => el.onclick = () => pick(el.dataset.n));
    $("skinList").querySelector(".skrow.cur")?.scrollIntoView({ block: "nearest" });
    $("skCur").textContent = now || "";
    $("skRen").disabled = !now || now === "default"; $("skDel").disabled = !now || now === "default" || K.busy;
    $("skCopy").disabled = !now || K.busy; $("skNew").disabled = K.busy;
    renderAtt(atts, now);
  }

  // mỗi slot có ảnh ở skin nào đó: ảnh của skin đang xem, hoặc "chưa có" + skin có thể chép từ
  function skinAtts(sk, now) {
    const skins = allSkins(sk), cs = skins.find(x => x.name === now), out = [];
    sk.data.slots.forEach((sl, i) => {
      const mine = cs?.attachments?.[i] || {}, names = Object.keys(mine);
      if (names.length) { for (const n of names) out.push({ slot: sl.name, idx: i, att: mine[n], key: n }); return }
      const src = skins.find(x => x !== cs && x.attachments?.[i] && Object.keys(x.attachments[i]).length);
      if (src) out.push({ slot: sl.name, idx: i, att: null, from: src.name, key: Object.keys(src.attachments[i])[0] });
    });
    return out;
  }

  function renderAtt(atts, now) {
    const opts = sel => K.imgs.map(im => `<option value="${esc(im.path)}"${im.path === sel ? " selected" : ""}>${esc(im.path)}</option>`).join("");
    $("skAttList").innerHTML = atts.length ? atts.map((a, j) => {
      if (a.att) {
        const p = a.att.path || a.att.name, has = K.imgs.some(im => im.path === p);
        return `<div class="skat" data-j="${j}"><span class="sl" title="slot ${esc(a.slot)} · ảnh ${esc(a.key)}">${esc(a.slot)}</span>
          <select data-act="img" title="Đổi ảnh của slot này trong skin ${esc(now)}">${has ? "" : `<option value="${esc(p)}" selected>${esc(p)} (không thấy file)</option>`}${opts(p)}</select>
          <button class="x" data-act="rm" title="Bỏ ảnh này khỏi skin ${esc(now)} (slot dùng ảnh của skin default)">✕</button></div>`;
      }
      return `<div class="skat miss" data-j="${j}"><span class="sl" title="slot ${esc(a.slot)}">${esc(a.slot)}</span><span class="mu">chưa có ảnh riêng</span>
        <button class="add" data-act="add" title="Chép ảnh ${esc(a.key)} từ skin ${esc(a.from)} vào skin ${esc(now)}, rồi đổi ảnh">＋ ${esc(a.from)}</button></div>`;
    }).join("") : `<div class="skT">Chưa có slot nào có ảnh.</div>`;
    $("skAttList").querySelectorAll(".skat").forEach(row => {
      const a = atts[+row.dataset.j];
      const sel = row.querySelector("select"); if (sel) sel.onchange = () => run({ op: "att_image", skin: now, slot: a.slot, attachment: a.key, path: sel.value }, "đã đổi ảnh " + a.slot);
      const rm = row.querySelector("[data-act=rm]");
      if (rm) rm.onclick = () => armed("rm:" + a.slot, rm, () => run({ op: "att_remove", skin: now, slot: a.slot, attachment: a.key }, "đã bỏ ảnh " + a.slot));
      const add = row.querySelector("[data-act=add]"); if (add) add.onclick = () => run({ op: "att_copy", skin: now, slot: a.slot, attachment: a.key, from: a.from }, "đã chép ảnh " + a.slot + " từ " + a.from);
    });
  }

  // xoá 2 bước: bấm lần đầu đỏ, bấm lại trong 3 s mới xoá
  function armed(id, btn, fn) {
    if (K.arm?.id === id) { clearTimeout(K.arm.t); K.arm = null; btn.classList.remove("arm"); return fn() }
    if (K.arm) clearTimeout(K.arm.t);
    btn.classList.add("arm"); const old = btn.textContent; if (!btn.classList.contains("x")) btn.textContent = "Bấm lại để xoá";
    K.arm = { id, t: setTimeout(() => { K.arm = null; btn.classList.remove("arm"); if (!btn.classList.contains("x")) btn.textContent = old }, 3000) };
  }

  // gửi lệnh skin lên server rồi nạp lại file; select: skin cần xem sau khi nạp
  async function run(body, okMsg, select) {
    if (!cur || K.busy) return;
    K.busy = true;
    try {
      await edPost("/api/spine/skin", Object.assign({ json: cur.json }, body));
      const keep = snapshot(); if (select) { keep.skin = select; store.set("skin." + cur.json, select) }
      stamp = null; await build(keep); await loadImgs(true);
      setStatus(okMsg + " · " + hhmmss() + " (Ctrl+Z / Hoàn tác lùi)", "ok");
    } catch (e) { setStatus("skin: " + e.message, "bad") }
    K.busy = false; K.sig = ""; render();
  }

  // ô nhập tên (tạo / chép / đổi tên)
  function form(mode) {
    K.mode = mode; const now = curName();
    $("skForm").hidden = !mode; if (!mode) return;
    $("skOk").textContent = mode === "rename" ? "Đổi" : mode === "copy" ? "Chép" : "Tạo";
    const base = mode === "rename" ? now : mode === "copy" ? now + "_2" : "skin" + allSkins(player.skeleton).length;
    $("skName").value = base; $("skName").focus(); $("skName").select();
  }
  async function commit() {
    const mode = K.mode, name = $("skName").value.trim(), now = curName(); if (!mode || !name) return;
    form(null);
    if (mode === "rename") { if (name === now) return; return run({ op: "rename", name: now, to: name }, `đã đổi tên skin → ${name}`, name) }
    if (mode === "copy") return run({ op: "new", name, from: now }, `đã chép skin ${now} → ${name}`, name);
    return run({ op: "new", name, cur: now }, `đã tạo skin ${name}` + (allSkins(player.skeleton).find(x => x.name === "default" && natt(x)) ? "" : " (chép từ " + now + ": skin default trống)"), name);
  }
  $("skNew").onclick = () => form(K.mode === "new" ? null : "new");
  $("skCopy").onclick = () => form(K.mode === "copy" ? null : "copy");
  $("skRen").onclick = () => form(K.mode === "rename" ? null : "rename");
  $("skNo").onclick = () => form(null);
  $("skOk").onclick = commit;
  $("skName").onkeydown = ev => { if (ev.key === "Enter") commit(); else if (ev.key === "Escape") form(null); ev.stopPropagation() };
  $("skDel").onclick = () => { const n = curName(); if (n && n !== "default") armed("del", $("skDel"), () => run({ op: "delete", name: n }, "đã xoá skin " + n)) };

  function pick(name) {
    if (!player || !cur || player.skeleton.skin?.name === name) return;
    window.spineAnims.setSkin(name); render();
    setStatus("skin: " + name, "ok");
  }
  setInterval(() => { try { if (!document.hidden) render() } catch {} }, 300);
  window.spineSkins = { render: () => { K.sig = ""; render() }, pick, panel, tab };
})();

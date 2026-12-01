// Spine Live: công cụ Sửa xương (phím D), như Edit pivot của joint trong Maya (2026-11-30).
// Pivot (dời + xoay) ở đầu xương đang chọn: kéo mũi tên / ô giữa = dời đầu xương, kéo vòng xanh = xoay trục xương quanh đầu xương.
// Xương con, ảnh, lưới, weight, anim đứng nguyên. Kéo xong bấm Áp dụng mới ghi file.
// Phần tính nằm ở server: tools/home/spine_joint.py (POST /api/spine/joint {json, moves:{tên: {dx, dy, rot}}} thế giới, rot độ):
//  - setup: xương dời, xương con bù lại; ảnh / đỉnh lưới / weight của xương được đổi toạ độ local theo vị trí mới (giá trị weight giữ);
//  - anim: key của xương con không đổi; key translate của chính xương được dời tham số (lấy mẫu từng frame) để hình ở mọi frame giữ nguyên.
// Dùng biến chung của index.html: player, cur, ed, mode, edPost, build, snapshot, stamp, setStatus, hhmmss, toWorld, pxWorld, $.
(() => {
  const J = { pend: {}, drag: null, hover: null, prevTool: null };
  const box = document.createElement("section");
  box.id = "jointBox"; box.className = "sec tool";
  box.innerHTML = `<h3 class="secT">Sửa xương <kbd>D</kbd></h3>
    <div class="mute">Bấm một khớp để hiện pivot: <b>mũi tên / chấm vàng</b> = dời đầu xương, <b>vòng xanh</b> = xoay trục xương (Shift: khoá trục / bước 15°). Xương con, ảnh, lưới, weight, anim giữ nguyên như cũ. Chỉ ghi file khi bấm <b>Áp dụng</b>.</div>
    <div class="row"><span id="jbName" class="lpT">Bấm kéo một khớp xương</span></div>
    <div class="row" id="jbXY"><label>X <input id="jbX" type="number" step="1" style="width:76px"></label><label>Y <input id="jbY" type="number" step="1" style="width:76px"></label>
      <label>Xoay <input id="jbR" type="number" step="1" style="width:76px"></label><span class="mute">đầu xương X, Y và góc trục xương (độ) · hệ <b id="jbSp"></b> (đổi ở Local / World cạnh công cụ)</span></div>
    <div class="row"><label class="pill" title="Như Maya: ngọn xương luôn hướng về xương con nối tiếp (đầu xương con nằm ở ngọn xương). Tự xoay + chỉnh độ dài xương; xoay tay bằng vòng xanh thì theo tay"><input type="checkbox" id="jbAimC">Ngọn hướng về xương con</label>
      <label class="pill" title="Như Maya: xương cha (đang nối tiếp vào xương này) hướng ngọn về đầu xương mới"><input type="checkbox" id="jbAimP">Xương cha hướng theo</label></div>
    <div id="jbList" class="mute"></div>
    <div class="row"><button id="jbApply" class="primary" title="Ghi vào file: setup + ảnh / weight + key anim (Hoàn tác / Phiên bản lùi được)">Áp dụng</button>
      <button id="jbCancel" title="Bỏ các chỗ đã kéo (Esc)">Huỷ</button><span id="jbInfo" class="mute"></span></div>`;
  $("secBone").after(box);

  const on = () => box.classList.contains("active") && mode === "setup" && !!player;
  const onStage = ev => $("stage").contains(ev.target) && !ev.target.closest("#edPanel,#verPanel,#helpPop,#claude,button,select,input,textarea");
  const bone = n => player?.skeleton?.findBone(n);
  const say = (m, c) => { setStatus(m, c); setTimeout(() => setStatus(m, c), 1600) };
  const n1 = v => (+v).toFixed(1);
  const P0 = [0, 0, 0];
  const pv = n => J.pend[n] || P0;                        // [dx, dy, rot]
  const R = 72, L = 56, HIT = 8;                           // vòng xoay, mũi tên (px màn hình)
  const wrap = a => { while (a > 180) a -= 360; while (a <= -180) a += 360; return a };
  const ang0 = b => Math.atan2(b.c, b.a) * 180 / Math.PI;  // góc trục X của xương trong thế giới (setup, trước khi sửa)
  const head = b => { const p = pv(b.data.name); return [b.worldX + p[0], b.worldY + p[1]] };
  // Hệ toạ độ (Properties: Local / World, edSpace()): Local = hệ của ô X / Y (trục xương cha, số = x, y, rotation local); World = thế giới
  const world = () => edSpace() === "world";
  const nrm = (x, y) => { const l = Math.hypot(x, y) || 1; return [x / l, y / l] };
  function axesOf(b) { const P = b.parent; return !world() && P ? [nrm(P.a, P.c), nrm(P.b, P.d)] : [[1, 0], [0, 1]] }
  function plin(b) { const P = b.parent; return P ? [P.a, P.b, P.c, P.d] : [1, 0, 0, 1] }
  const mulv = (m, x, y) => [m[0] * x + m[1] * y, m[2] * x + m[3] * y];
  function invm(m) { const det = m[0] * m[3] - m[1] * m[2] || 1e-12; return [m[3] / det, -m[1] / det, -m[2] / det, m[0] / det] }
  const toLocalD = (b, dx, dy) => mulv(invm(plin(b)), dx, dy);           // độ dời thế giới -> độ dời trong hệ xương cha
  const fromLocalD = (b, qx, qy) => mulv(plin(b), qx, qy);
  const rotM = (b, deg) => { const M = [b.a, b.b, b.c, b.d], r = deg * Math.PI / 180, u = mulv(M, Math.cos(r), Math.sin(r)); return Math.atan2(u[1], u[0]) * 180 / Math.PI };   // góc thế giới của trục X khi xoay local thêm deg
  const drOf = (b, om) => { const M = [b.a, b.b, b.c, b.d], u = mulv(M, 1, 0), r = om * Math.PI / 180, t = [Math.cos(r) * u[0] - Math.sin(r) * u[1], Math.sin(r) * u[0] + Math.cos(r) * u[1]], v = mulv(invm(M), t[0], t[1]); return Math.atan2(v[1], v[0]) * 180 / Math.PI };
  // xương con "nối tiếp": đầu xương con gần ngọn xương nhất, trong ngưỡng 0,2 * length + 3 (cùng luật với server spine_joint.linked_child)
  function linkedChild(b) {
    const ln = b.data.length || 0, tx = b.worldX + ln * b.a, ty = b.worldY + ln * b.c; let best = null, bd = Infinity;
    for (const c of player.skeleton.bones) if (c.parent === b && c.active) { const d = Math.hypot(c.worldX - tx, c.worldY - ty); if (d < bd) { bd = d; best = c } }
    return best && bd <= 0.2 * ln + 3 ? best : null;
  }
  const aimC = () => $("jbAimC").checked, aimP = () => $("jbAimP").checked;
  // góc xoay trục xương hiệu lực (độ, so với trục cũ): tay (vòng xanh) nếu có, không thì hướng về xương con
  function effRot(b) {
    const o = pv(b.data.name), c = aimC() && Math.abs(o[2]) < 1e-4 ? linkedChild(b) : null;
    if (!c) return { rot: o[2], child: null };
    const h = head(b), vx = c.worldX - h[0], vy = c.worldY - h[1];
    return Math.hypot(vx, vy) < 1e-3 ? { rot: 0, child: null } : { rot: wrap(Math.atan2(vy, vx) * 180 / Math.PI - ang0(b)), child: c };
  }

  function headAt(ev) {   // khớp xương gần con trỏ nhất (trong 14 px)
    const v = toWorld(ev), lim = 14 * pxWorld(player); let best = null, bd = lim;
    for (const b of player.skeleton.bones) {
      if (!b.active) continue;
      const h = head(b), d = Math.hypot(v.x - h[0], v.y - h[1]);
      if (d < bd) { bd = d; best = b }
    }
    return best;
  }
  function setPend(b, dx, dy, rot) {
    const o = pv(b.data.name); dx ??= o[0]; dy ??= o[1]; rot ??= o[2];
    if (Math.abs(dx) < 1e-6 && Math.abs(dy) < 1e-6 && Math.abs(rot) < 1e-4) delete J.pend[b.data.name]; else J.pend[b.data.name] = [dx, dy, rot];
    refresh();
  }
  function gizmoHit(ev) {   // phần pivot của xương đang chọn: "xy" chấm giữa, "x" / "y" mũi tên (theo hệ Local / World), "rot" vòng; null nếu không trúng
    const b = ed.sel && bone(ed.sel.data.name); if (!b || !b.active) return null;
    const v = toWorld(ev), px = pxWorld(player), h = head(b), dx = (v.x - h[0]) / px, dy = (v.y - h[1]) / px, d = Math.hypot(dx, dy);
    if (d < 9) return "xy";
    if (Math.abs(d - R) < HIT) return "rot";
    const [ax, ay] = axesOf(b);
    for (const [k, [ux, uy]] of [["x", ax], ["y", ay]]) {
      const t = dx * ux + dy * uy, n = Math.abs(dx * uy - dy * ux);
      if (t > 9 && t < L + 14 && n < HIT) return k;
    }
    return null;
  }
  addEventListener("pointerdown", ev => {
    if (!on() || ev.button !== 0 || ev.altKey || !onStage(ev)) return;
    const g = gizmoHit(ev), v = toWorld(ev);
    let b = g ? bone(ed.sel.data.name) : headAt(ev);
    if (!b) return;
    ev.stopImmediatePropagation(); ev.preventDefault();
    const part = g || "xy", h = head(b);
    ed.sel = b; ed.slot = null;
    J.drag = { name: b.data.name, part, off: [h[0] - v.x, h[1] - v.y], p0: [...pv(b.data.name)], moved: false, a0: Math.atan2(v.y - h[1], v.x - h[0]), rot0: pv(b.data.name)[2], last: Math.atan2(v.y - h[1], v.x - h[0]), acc: 0 };
    try { $("stage").setPointerCapture(ev.pointerId) } catch {}
    refresh();
  }, true);
  addEventListener("pointermove", ev => {
    if (!on()) return;
    if (!J.drag) {
      const g = onStage(ev) ? gizmoHit(ev) : null, b = g || !onStage(ev) ? null : headAt(ev);
      J.hover = g ? "g:" + g : b ? b.data.name : null; $("stage").style.cursor = g === "rot" ? "alias" : g || b ? "crosshair" : ""; return;
    }
    ev.stopImmediatePropagation();
    const b = bone(J.drag.name); if (!b) return;
    const v = toWorld(ev), D = J.drag, h0 = [b.worldX, b.worldY], o = pv(D.name);
    if (D.part === "rot") {
      const h = head(b), a = Math.atan2(v.y - h[1], v.x - h[0]);
      D.acc += wrap((a - D.last) * 180 / Math.PI); D.last = a;      // cộng dồn: xoay quá 180° vẫn đúng
      let rot = D.rot0 + D.acc; if (ev.shiftKey) rot = Math.round((ang0(b) + rot) / 15) * 15 - ang0(b);
      D.moved = true; setPend(b, o[0], o[1], rot); return;
    }
    const [ax, ay] = axesOf(b), T = [v.x + D.off[0] - h0[0], v.y + D.off[1] - h0[1]], dl = [T[0] - D.p0[0], T[1] - D.p0[1]];   // dl = độ dời thêm từ lúc bấm (thế giới)
    const proj = u => { const k = dl[0] * u[0] + dl[1] * u[1]; return [D.p0[0] + k * u[0], D.p0[1] + k * u[1]] };
    let dx = T[0], dy = T[1];
    if (D.part === "x") [dx, dy] = proj(ax); else if (D.part === "y") [dx, dy] = proj(ay);
    else if (ev.shiftKey) { const kx = Math.abs(dl[0] * ax[0] + dl[1] * ax[1]), ky = Math.abs(dl[0] * ay[0] + dl[1] * ay[1]); [dx, dy] = proj(kx >= ky ? ax : ay) }   // Shift: khoá một trục
    D.moved = true; setPend(b, dx, dy, o[2]);
  }, true);
  for (const t of ["pointerup", "pointercancel"]) addEventListener(t, ev => {
    if (!J.drag) return;
    ev.stopImmediatePropagation(); J.drag = null; refresh();
  }, true);

  function nameList() { return Object.keys(J.pend) }
  const fmt = p => `dời ${n1(p[0])}, ${n1(p[1])}` + (Math.abs(p[2]) > 1e-4 ? `, xoay ${n1(p[2])}°` : "");
  function refresh() {
    const b = ed.sel && on() ? bone(ed.sel.data.name) : null, p = b && J.pend[b.data.name];
    $("jbName").textContent = b ? b.data.name + (p ? "  (" + fmt(p) + ")" : "") : "Bấm một khớp xương để hiện pivot";
    $("jbXY").style.display = b ? "" : "none";
    if (b) {
      const h = head(b), o = pv(b.data.name), w = world(), e = effRot(b);
      let X = h[0], Y = h[1], Rr = wrap(ang0(b) + e.rot);
      if (!w) { const q = toLocalD(b, o[0], o[1]); X = b.x + q[0]; Y = b.y + q[1]; Rr = wrap(b.rotation + drOf(b, e.rot)) }   // Local: x, y, rotation như ô Properties
      if (document.activeElement !== $("jbX")) $("jbX").value = n1(X);
      if (document.activeElement !== $("jbY")) $("jbY").value = n1(Y);
      if (document.activeElement !== $("jbR")) $("jbR").value = n1(Rr);
      $("jbSp").textContent = w ? "thế giới (World)" : "local (cùng hệ ô X / Y của Properties)";
    }
    const L = nameList();
    $("jbList").innerHTML = L.length ? L.map(n => `${n} (${fmt(J.pend[n])}) <b data-x="${n}" title="Bỏ xương này" style="cursor:pointer">✕</b>`).join("<br>") : "chưa sửa xương nào";
    $("jbApply").disabled = !L.length; $("jbCancel").disabled = !L.length;
    $("jbInfo").textContent = L.length ? L.length + " xương chờ áp dụng" : "";
  }
  $("jbList").onclick = ev => { const n = ev.target.dataset?.x; if (n) { delete J.pend[n]; refresh() } };
  for (const id of ["jbX", "jbY", "jbR"]) $(id).onchange = () => {
    const b = ed.sel && bone(ed.sel.data.name), v = parseFloat($(id).value); if (!b || !isFinite(v)) return;
    const o = pv(b.data.name), w = world();
    if (id === "jbR") {   // nhập góc: World = góc trục xương thế giới; Local = rotation local
      const dr = w ? drOf(b, wrap(v - ang0(b))) : v - b.rotation;
      return setPend(b, o[0], o[1], w ? wrap(v - ang0(b)) : wrap(rotM(b, dr) - ang0(b)));
    }
    if (w) return id === "jbX" ? setPend(b, v - b.worldX, o[1], o[2]) : setPend(b, o[0], v - b.worldY, o[2]);
    const q = toLocalD(b, o[0], o[1]);   // Local: nhập x / y local mới
    if (id === "jbX") q[0] = v - b.x; else q[1] = v - b.y;
    const dw = fromLocalD(b, q[0], q[1]); setPend(b, dw[0], dw[1], o[2]);
  };
  $("jbCancel").onclick = () => { J.pend = {}; refresh(); setStatus("bỏ các chỗ đã kéo", "") };
  let busy = false;
  $("jbApply").onclick = async () => {
    if (busy || !nameList().length || !cur) return;
    if (ed.dirty.size) return setStatus("đang có chỉnh sửa chưa ghi: Lưu setup hoặc Bỏ sửa trước khi áp dụng sửa xương", "bad");
    busy = true; $("jbApply").disabled = true;
    try {
      const moves = {}; for (const [n, p] of Object.entries(J.pend)) moves[n] = { dx: p[0], dy: p[1], rot: p[2] };
      const j = await edPost("/api/spine/joint", { json: cur.json, moves, aim_child: aimC(), aim_parent: aimP() });
      J.pend = {}; stamp = null; await build(snapshot());
      say(`đã sửa ${j.moved} xương · ${j.attachments} ảnh / lưới, ${j.weights} đỉnh weight dời theo, ${j.anims} anim dời key · ${hhmmss()} · Ctrl+Z / Hoàn tác lùi`
        + (j.warnings?.length ? " · LƯU Ý: " + j.warnings.join("; ") : ""), j.warnings?.length ? "bad" : "ok");
    } catch (e) { setStatus("sửa xương lỗi: " + e.message, "bad") }
    busy = false; refresh();
  };

  // vẽ: pivot (mũi tên đỏ X / xanh lá Y, ô vàng giữa, vòng xanh xoay) ở đầu xương đang chọn; vị trí cũ (xám), trục mới (vàng),
  // đường tới xương con (trắng: con đứng yên)
  const col = (r, g, b, a) => new spine.Color(r, g, b, a);
  const C = { old: col(0.7, 0.7, 0.7, 0.9), neu: col(1, 0.85, 0.12, 1), link: col(1, 1, 1, 0.55), hov: col(1, 0.85, 0.12, 0.5), dot: col(1, 0.85, 0.12, 0.35),
              x: col(1, 0.27, 0.27, 1), y: col(0.33, 0.9, 0.33, 1), rot: col(0.27, 0.68, 1, 1), white: col(1, 1, 1, 0.95) };
  function draw(p, sr, px) {
    if (!on()) return;
    for (const b of p.skeleton.bones) if (b.active) sr.circle(true, b.worldX, b.worldY, 3.5 * px, C.dot, 12);   // chỗ bắt được
    if (J.hover && !J.hover.startsWith("g:") && !J.pend[J.hover]) { const b = bone(J.hover); if (b) sr.circle(false, b.worldX, b.worldY, 8 * px, C.hov, 20) }
    for (const [n, d] of Object.entries(J.pend)) {
      const b = bone(n); if (!b) continue;
      const nx = b.worldX + d[0], ny = b.worldY + d[1], len = (b.data.length || 0) * Math.hypot(b.a, b.c);
      const a0 = Math.atan2(b.c, b.a), e = effRot(b), a1 = a0 + e.rot * Math.PI / 180;
      sr.circle(false, b.worldX, b.worldY, 6 * px, C.old, 20);
      sr.rectLine(true, b.worldX, b.worldY, nx, ny, 1.2 * px, C.old);
      if (len > 0) sr.rectLine(true, b.worldX, b.worldY, b.worldX + Math.cos(a0) * len, b.worldY + Math.sin(a0) * len, 1.2 * px, C.old);
      if (e.child) sr.rectLine(true, nx, ny, e.child.worldX, e.child.worldY, 2.5 * px, C.neu);          // ngọn hướng về xương con
      else if (len > 0) sr.rectLine(true, nx, ny, nx + Math.cos(a1) * len, ny + Math.sin(a1) * len, 2.5 * px, C.neu);
      const p = b.parent;
      if (p && aimP() && p.active && linkedChild(p) === b) { const ph = head(p); sr.rectLine(true, ph[0], ph[1], nx, ny, 2.5 * px, C.neu) }   // cha hướng theo
      for (const c of player.skeleton.bones) if (c.parent === b && c.active && c !== e.child) sr.rectLine(true, nx, ny, c.worldX, c.worldY, 1.2 * px, C.link);
      sr.circle(true, nx, ny, 5 * px, C.neu, 20);
    }
    const sb = ed.sel && bone(ed.sel.data.name);
    if (sb && sb.active) {   // pivot của xương đang chọn
      const [x, y] = head(sb), hv = J.hover, d = J.drag?.part;
      const on_ = k => d === k || hv === "g:" + k, w = k => (on_(k) ? 3.5 : 2.2) * px, c = (k, base) => on_(k) ? C.white : base;
      const N = 48;
      for (let i = 0; i < N; i++) { const a = i / N * Math.PI * 2, b2 = (i + 1) / N * Math.PI * 2;
        sr.rectLine(true, x + Math.cos(a) * R * px, y + Math.sin(a) * R * px, x + Math.cos(b2) * R * px, y + Math.sin(b2) * R * px, w("rot"), c("rot", C.rot)) }
      const [ax, ay] = axesOf(sb);
      const arrow = (ux, uy, k, base) => {   // thân + đầu mũi tên tam giác (như gizmo dời của Maya / Spine)
        const cc = c(k, base), nx = -uy, ny = ux, s0 = 8 * px, s1 = (L - 14) * px, tipL = (L + 8) * px, hw = 5.5 * px;
        sr.rectLine(true, x + ux * s0, y + uy * s0, x + ux * s1, y + uy * s1, w(k), cc);
        sr.triangle(true, x + ux * tipL, y + uy * tipL, x + ux * s1 + nx * hw, y + uy * s1 + ny * hw, x + ux * s1 - nx * hw, y + uy * s1 - ny * hw, cc);
      };
      arrow(ax[0], ax[1], "x", C.x); arrow(ay[0], ay[1], "y", C.y);
      sr.circle(true, x, y, 5.5 * px, c("xy", C.neu), 16);
    }
  }
  // D bật / tắt công cụ (như Maya); Esc bỏ các chỗ đã kéo
  addEventListener("keydown", ev => {
    if (ev.ctrlKey || ev.metaKey || ev.altKey || /^(INPUT|SELECT|TEXTAREA)$/.test(ev.target.tagName)) return;
    const k = ev.key.toLowerCase();
    if (k === "d" && ed.on && player && !window.spineMesh?.open) { ev.preventDefault(); const D = window.spineDock; if (D) D.showTool(box.classList.contains("active") ? "" : "joint") }
    else if (k === "escape" && on() && nameList().length) { ev.stopImmediatePropagation(); $("jbCancel").click() }
  }, true);
  // vào / ra công cụ: ẩn gizmo (chọn), hiện mọi xương; ra thì trả công cụ cũ và bỏ phần kéo dở
  let was = false;
  setInterval(() => {
    const now = on();
    if (now === was) { if (now) refresh(); return }
    was = now;
    if (now) { J.prevTool = ed.tool; ed.tool = "select"; setStatus("Sửa xương: kéo đầu xương (chấm vàng) tới vị trí mới rồi bấm Áp dụng", "ok") }
    else { if (J.prevTool) ed.tool = J.prevTool; J.prevTool = null; J.pend = {}; J.drag = null; $("stage").style.cursor = "" }
    refresh();
  }, 150);
  $("jbAimC").checked = store.get("jbAimC", "1") === "1"; $("jbAimP").checked = store.get("jbAimP", "1") === "1";
  $("jbAimC").onchange = () => { store.set("jbAimC", aimC() ? "1" : "0"); refresh() }; $("jbAimP").onchange = () => { store.set("jbAimP", aimP() ? "1" : "0"); refresh() };
  refresh();
  window.spineJoint = { draw, on, J, headAt };
})();

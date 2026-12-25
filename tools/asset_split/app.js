'use strict';
/* Asset Split: workspace kiểu Photoshop để tách asset.
 * Quy ước: canvas của layer / vùng chọn / vùng gen KHÔNG sửa tại chỗ sau khi đã vào lịch sử:
 * muốn sửa thì clone ra canvas mới rồi gán lại (Undo chỉ việc đổi con trỏ).  */
(() => {
const $ = (s, r = document) => r.querySelector(s);
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, w | 0); c.height = Math.max(1, h | 0); return c; };
const cx = c => c.getContext('2d', { willReadFrequently: true });
const clone = c => { const n = mk(c.width, c.height); cx(n).drawImage(c, 0, 0); return n; };
const loadImg = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });

const S = {
  doc: null, layers: [], active: null, next: 1,
  sel: null, selInfo: null, edge: null, bin: null, selOff: { x: 0, y: 0 },
  gen: null, genTint: null, regs: [], regActive: null, regNext: 1, tmpInk: false, dirty: false, rev: 0, savedAt: null, newDoc: false, docs: [],
  tool: 'move', mode: 'new', z: 1, px: 0, py: 0,
  hist: [], hi: -1, tmp: null, tmpColor: '', live: null, mouse: null, space: false, busy: false, phase: 0,
  o: { brush: 28, tol: 16, edge: true, contig: true, sample: 'layer', genbrush: 40, snap: false, ink: 24, inkErase: false, gap: 3, genMode: 'split', hid: 36, force: 30, qaShift: 8, autosave: localStorage.getItem('as_autosave') !== '0' },
  job: null,
};
const W = () => S.doc.w, H = () => S.doc.h;
const actL = () => S.layers.find(l => l.id === S.active) || null;

/* ---------------- tiện ích ---------------- */
let toastT = 0;
function toast(msg, ms = 3200) {
  const t = $('#toast'); t.textContent = msg; t.style.display = 'block';
  clearTimeout(toastT); if (ms) toastT = setTimeout(() => t.style.display = 'none', ms);
}
async function api(path, body) {
  const r = await fetch('/api/asset' + path, body ? { method: 'POST', body: JSON.stringify(body) } : {});
  const j = await r.json();
  if (!r.ok || j.error) throw new Error(j.error || r.statusText);
  return j;
}
function isEmpty(c) { const d = cx(c).getImageData(0, 0, c.width, c.height).data; for (let i = 3; i < d.length; i += 4) if (d[i] > 8) return false; return true; }
function checkerPattern() {
  const c = mk(16, 16), g = cx(c); g.fillStyle = '#6b6b6b'; g.fillRect(0, 0, 16, 16); g.fillStyle = '#8a8a8a'; g.fillRect(0, 0, 8, 8); g.fillRect(8, 8, 8, 8);
  return cx(V).createPattern(c, 'repeat');
}

/* ---------------- lịch sử ---------------- */
const snap = () => ({ layers: S.layers.map(l => ({ ...l })), active: S.active, sel: S.sel, gen: S.gen, regs: S.regs.map(r => ({ ...r })), regActive: S.regActive, regNext: S.regNext, next: S.next });
function push(label) {
  S.hist.length = S.hi + 1; S.hist.push({ label, t: Date.now(), s: snap() });
  if (S.hist.length > 100) S.hist.shift();
  S.hi = S.hist.length - 1; S.dirty = true; S.rev++; info();
}
function restore(i) {
  const h = S.hist[i]; if (!h) return; S.hi = i; const s = h.s;
  S.layers = s.layers.map(l => ({ ...l })); S.active = s.active; S.sel = s.sel; S.regs = s.regs.map(r => ({ ...r })); S.regActive = s.regActive; S.regNext = s.regNext; S.next = s.next; setGen(s.gen, true);
  S.dirty = true; S.rev++;
  computeSel(); panels(); redraw(); info();
}
const undo = () => restore(S.hi - 1), redo = () => restore(S.hi + 1);

/* ---------------- doc ---------------- */
function newLayer(name, c, x = 0, y = 0) { return { id: 'L' + (S.next++), name, c, x, y, vis: true, opacity: 1 }; }
async function openImage(src, name) {
  const im = await loadImg(src);
  const c = mk(im.naturalWidth, im.naturalHeight); cx(c).drawImage(im, 0, 0);
  if (!S.doc || S.newDoc) {
    S.newDoc = false;
    S.doc = { name: await uniqueName((name || 'asset').replace(/\.[^.]+$/, '')), w: c.width, h: c.height, saved: false };
    S.layers = []; S.next = 1; S.sel = null; S.regs = []; S.seg = null; S.regActive = null; S.regNext = 1; setGen(null, true); S.hist = []; S.hi = -1;
    const L = newLayer('Background', c); S.layers.push(L); S.active = L.id;
    computeSel(); fit(); push('Mở ảnh');
  } else {   // đã có doc: thêm ảnh thành layer mới
    const L = newLayer((name || 'Ảnh').replace(/\.[^.]+$/, ''), c, Math.max(0, (W() - c.width) >> 1), Math.max(0, (H() - c.height) >> 1));
    S.layers.push(L); S.active = L.id; push('Thêm ảnh');
  }
  panels(); redraw();
}
function fit() {
  const st = $('#stage'); const m = 30;
  S.z = Math.min((st.clientWidth - m) / W(), (st.clientHeight - m) / H(), 1) || 1;
  S.px = (st.clientWidth - W() * S.z) / 2; S.py = (st.clientHeight - H() * S.z) / 2;
}
function layerDoc(L) { const t = mk(W(), H()); cx(t).drawImage(L.c, L.x, L.y); return t; }
function compositeDoc() { const t = mk(W(), H()), c = cx(t); for (const l of S.layers) if (l.vis) { c.globalAlpha = l.opacity; c.drawImage(l.c, l.x, l.y); } return t; }
function layersPayload() { return S.layers.map(l => ({ id: l.id, name: l.name, x: l.x, y: l.y, vis: l.vis, opacity: l.opacity, png: l.c.toDataURL('image/png') })); }
let saveP = Promise.resolve();
const saveDoc = quiet => (saveP = saveP.then(() => doSave(quiet), () => doSave(quiet)));   // các lần lưu xếp hàng, không chồng nhau
async function doSave(quiet) {
  if (!S.doc) return;
  const rev = S.rev;
  const r = await api('/save', { name: S.doc.name, w: W(), h: H(), layers: layersPayload(), gen: S.gen ? S.gen.toDataURL() : null, regs: S.regs.map(r => ({ id: r.id, name: r.name, color: r.color, vis: r.vis, note: r.note || '', raw: r.raw.toDataURL(), mask: r.mask ? r.mask.toDataURL() : null, hid: r.hid ? r.hid.toDataURL() : null, force: r.force ? r.force.toDataURL() : null })), regNext: S.regNext, next: S.next, active: S.active, thumb: thumbOf() });
  if (S.rev === rev) S.dirty = false;
  S.doc.saved = true; S.savedAt = new Date(); localStorage.setItem('as_last', S.doc.name); stSave(); docTitle(); if ($('#docdrop').classList.contains('open')) docList();
  if (!quiet) toast('Đã lưu: ' + r.dir);
  return r;
}
const hhmmss = d => d.toTimeString().slice(0, 8);
function stSave() { $('#stsave').textContent = !S.doc ? '' : S.dirty ? '● chưa lưu' + (S.savedAt ? ' (lưu lần cuối ' + hhmmss(S.savedAt) + ')' : '') : '✓ đã lưu ' + (S.savedAt ? hhmmss(S.savedAt) : ''); $('#stsave').style.color = S.dirty ? '#ffb02e' : '#7be08f'; }
function docTitle() { $('#docname').textContent = S.doc ? `${S.doc.name}${S.dirty ? ' ●' : ''}  ·  ${S.doc.w}×${S.doc.h}` : 'Chưa có doc'; }
async function uniqueName(base) {
  try { const have = new Set((await api('/docs')).docs.map(d => d.name)); let n = base, i = 2; while (have.has(n)) n = base + '_' + i++; return n; } catch (e) { return base; }
}
async function saveAs() {
  if (!S.doc) return; const n = prompt('Lưu thành doc mới (tên):', S.doc.name + '_copy'); if (!n) return;
  const nm = n.replace(/[\\/:*?"<>|]+/g, '_').trim(); if (!nm) return;
  const have = new Set((await api('/docs')).docs.map(d => d.name)); if (have.has(nm) && !confirm('Doc "' + nm + '" đã có, ghi đè?')) return;
  S.doc.name = nm; S.doc.saved = false; S.dirty = true; S.rev++;
  await saveDoc(); toast('Đã lưu thành: ' + nm);
}
async function newDocFromImage() { if (S.doc && S.dirty) await saveDoc(true); S.newDoc = true; $('#file').click(); }
async function createBlank(w, h, bg, name) {   // doc trống: bg = null (trong suốt) hoặc màu '#rrggbb'
  if (S.doc && S.dirty) await saveDoc(true);
  w = Math.max(16, Math.min(8192, w | 0)); h = Math.max(16, Math.min(8192, h | 0));
  S.doc = { name: await uniqueName((name || 'Doc trống').replace(/[\\/:*?"<>|]+/g, '_').trim() || 'Doc trống'), w, h, saved: false };
  S.layers = []; S.next = 1; S.sel = null; S.regs = []; S.seg = null; S.regActive = null; S.regNext = 1; setGen(null, true); S.hist = []; S.hi = -1; S.job = null;
  const c = mk(w, h); if (bg) { const g = cx(c); g.fillStyle = bg; g.fillRect(0, 0, w, h); }
  const L = newLayer(bg ? 'Nền' : 'Layer 1', c); S.layers.push(L); S.active = L.id;
  computeSel(); fit(); push('Doc trống ' + w + '×' + h); panels(); redraw(); toast('Doc trống ' + w + '×' + h + '. Dán ảnh (Ctrl+V) hoặc kéo thả ảnh vào để thêm layer.', 5000);
}
function blankDialog() {
  const box = $('#modalbox'), pre = [[512, 512], [1024, 1024], [2048, 2048], [1920, 1080], [1080, 1920]];
  box.innerHTML = `<div style="font-weight:600;margin-bottom:10px">Doc trống</div>
    <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px">${pre.map(p => `<button class="b" data-p="${p[0]}x${p[1]}">${p[0]}×${p[1]}</button>`).join('')}</div>
    <div class="row" style="padding:4px 0"><label>Rộng <input type="number" id="bw" value="1024" min="16" max="8192" style="width:76px"></label><label>Cao <input type="number" id="bh" value="1024" min="16" max="8192" style="width:76px"></label></div>
    <div class="row" style="padding:4px 0"><span>Nền</span>
      <label><input type="radio" name="bbg" value="t" checked> Trong suốt</label><label><input type="radio" name="bbg" value="w"> Trắng</label><label><input type="radio" name="bbg" value="c"> Màu <input type="color" id="bcol" value="#808080"></label></div>
    <div class="row" style="padding:4px 0"><span>Tên</span><input id="bnm" value="Doc trống" style="flex:1;background:#222;color:var(--tx);border:1px solid #111;border-radius:3px;padding:3px 6px;user-select:text"></div>
    <div class="row" style="justify-content:flex-end;gap:8px"><button class="b" id="bcancel">Huỷ</button><button class="b" id="bok" style="background:var(--ac);color:#fff">Tạo</button></div>`;
  box.querySelectorAll('[data-p]').forEach(b => b.onclick = () => { const [w, h] = b.dataset.p.split('x'); $('#bw').value = w; $('#bh').value = h; });
  $('#bcancel').onclick = () => { $('#modal').style.display = 'none'; };
  $('#bok').onclick = () => {
    const k = box.querySelector('input[name=bbg]:checked').value, bg = k === 'w' ? '#ffffff' : k === 'c' ? $('#bcol').value : null;
    $('#modal').style.display = 'none'; createBlank(+$('#bw').value, +$('#bh').value, bg, $('#bnm').value).catch(er => toast('Lỗi: ' + er.message, 6000));
  };
  $('#modal').style.display = 'flex'; $('#bnm').select();
}
async function pasteNewDoc() {   // doc mới từ ảnh trong clipboard
  try {
    for (const it of await navigator.clipboard.read()) { const t = it.types.find(x => x.startsWith('image/')); if (t) { S.newDoc = true; await fileIn(new File([await it.getType(t)], 'Dán ' + new Date().toTimeString().slice(0, 8).replace(/:/g, '-') + '.png', { type: t })); return; } }
    toast('Clipboard không có ảnh (chụp / copy ảnh rồi bấm lại)', 4000);
  } catch (e) { S.pasteNew = true; toast('Trình duyệt chưa cho đọc clipboard: nhấn Ctrl+V để dán ảnh thành doc mới', 6000); }
}
async function exportPsd() {
  if (!S.doc) return;
  toast('Đang xuất PSD…', 0);
  try {
    await saveDoc(true);
    const r = await api('/export', { name: S.doc.name, w: W(), h: H(), layers: layersPayload() });
    toast('Đã xuất PSD + PNG từng layer:\n' + r.psd, 7000);
    const a = document.createElement('a'); a.href = r.url; a.download = ''; document.body.appendChild(a); a.click(); a.remove();
  } catch (e) { toast('Lỗi xuất PSD: ' + e.message, 6000); }
}
async function applyDoc(d) {   // nạp nội dung doc / phiên bản vào editor (không đụng lịch sử)
  S.layers = []; S.sel = null;
  for (const L of d.layers) {
    const im = await loadImg(L.png); const c = mk(im.naturalWidth, im.naturalHeight); cx(c).drawImage(im, 0, 0);
    S.layers.push({ id: L.id, name: L.name, c, x: L.x, y: L.y, vis: L.vis, opacity: L.opacity });
  }
  S.next = d.next || (S.layers.length + 1); S.active = d.active || (S.layers.length ? S.layers[S.layers.length - 1].id : null);
  S.regs = []; S.seg = null; S.regActive = null; S.regNext = d.regNext || 1;
  for (const R of d.regs || []) {
    const ld = async u => { if (!u) return null; const im = await loadImg(u), c = mk(d.w, d.h); cx(c).drawImage(im, 0, 0); return c; };
    const r = { id: R.id, name: R.name, color: R.color, vis: R.vis !== false, raw: await ld(R.raw), mask: null, busy: false, note: R.note || '', hid: await ld(R.hid), force: await ld(R.force) };
    regSetMask(r, (await ld(R.mask)) || r.raw); S.regs.push(r);
  }
  if (S.regs.length) S.regActive = S.regs[S.regs.length - 1].id;
  if (d.gen) { const im = await loadImg(d.gen); const c = mk(d.w, d.h); cx(c).drawImage(im, 0, 0); setGen(c, true); } else setGen(null, true);
  computeSel();
}
async function loadDoc(name) {
  toast('Đang mở ' + name + '…', 0);
  const d = await api('/load?doc=' + encodeURIComponent(name));
  S.doc = { name: d.name, w: d.w, h: d.h, saved: true }; S.hist = []; S.hi = -1;
  await applyDoc(d); fit(); push('Mở doc'); S.dirty = false; S.savedAt = new Date(d.saved ? d.saved.replace(' ', 'T') : Date.now()); panels(); redraw(); info(); localStorage.setItem('as_last', name); toast('Đã mở ' + name);
}

/* ---------------- phiên làm việc (danh sách doc xổ ra ở thanh menu, tự lưu) + History ---------------- */
const esc = t => String(t == null ? '' : t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
function thumbOf() {
  const k = Math.min(1, 160 / Math.max(W(), H())), t = mk(Math.max(1, Math.round(W() * k)), Math.max(1, Math.round(H() * k))), g = cx(t);
  g.fillStyle = '#5a5a5a'; g.fillRect(0, 0, t.width, t.height); g.imageSmoothingQuality = 'high'; g.drawImage(compositeDoc(), 0, 0, t.width, t.height);
  return t.toDataURL('image/jpeg', .82);
}
function closeDoc() {   // đóng doc đang mở (về trang trống), không đụng file đã lưu
  S.doc = null; S.layers = []; S.active = null; S.hist = []; S.hi = -1; S.sel = null; S.regs = []; S.seg = null; S.regActive = null; S.job = null; setGen(null, true);
  S.dirty = false; S.savedAt = null; computeSel(); panels(); redraw(); info();
}
const dayLabel = d => { const t = (d || '').slice(0, 10), now = new Date(), f = x => x.toISOString().slice(0, 10), loc = x => new Date(x.getTime() - x.getTimezoneOffset() * 60000);
  return t === f(loc(now)) ? 'Hôm nay' : t === f(loc(new Date(now - 864e5))) ? 'Hôm qua' : (t || 'Cũ hơn'); };
function docRows() {   // dựng danh sách theo ô lọc, nhóm theo ngày lưu
  const box = $('#docdrop'), q = ($('#dq') ? $('#dq').value : '').trim().toLowerCase(), cur = S.doc && S.doc.saved ? S.doc.name : null;
  const list = S.docs.filter(d => !q || d.name.toLowerCase().includes(q)); let last = '', h = '';
  if (q === '' || 'doc mới trống ảnh dán clipboard'.includes(q)) h += `<div class="drow act" id="dblank"><span class="nm">＋ Doc trống…</span></div><div class="drow act" id="dnew"><span class="nm">＋ Doc mới từ ảnh…</span></div><div class="drow act" id="dpaste"><span class="nm">＋ Doc mới từ clipboard (dán ảnh)</span><span class="tg">Ctrl+Shift+V</span></div>`;
  for (const d of list) {
    const g = dayLabel(d.saved); if (g !== last) { h += `<div class="dg">${esc(g)}</div>`; last = g; }
    h += `<div class="drow${d.name === cur ? ' cur' : ''}" data-n="${esc(d.name)}" title="${esc(d.name)} · ${d.w}×${d.h} · ${d.layers} layer · ${esc(d.saved || '')}">
      <span class="nm">${esc(d.name)}${d.name === cur && S.dirty ? ' ●' : ''}</span><span class="tg">${d.layers} layer · ${esc((d.saved || '').slice(11, 16))}</span>${d.export ? '<span class="tg">export</span>' : ''}<span class="x" data-del="${esc(d.name)}" title="Xoá phiên này">✕</span></div>`;
  }
  if (!list.length) h += '<div class="empty">' + (S.docs.length ? 'Không có phiên nào khớp.' : 'Chưa có phiên nào. Mở một ảnh, tool sẽ tự lưu.') + '</div>';
  $('#drows').innerHTML = h;
  const nw = $('#dnew'); if (nw) nw.onclick = () => { toggleDocs(false); newDocFromImage(); };
  const bl = $('#dblank'); if (bl) bl.onclick = () => { toggleDocs(false); blankDialog(); };
  const pn = $('#dpaste'); if (pn) pn.onclick = () => { toggleDocs(false); pasteNewDoc(); };
  box.querySelectorAll('.drow[data-n]').forEach(el => el.onclick = e => {
    const del = e.target.dataset.del; if (del) return deleteDoc(del).catch(er => toast('Lỗi xoá: ' + er.message, 6000));
    const n = el.dataset.n; if (S.doc && S.doc.saved && S.doc.name === n) return toggleDocs(false);
    openDocByName(n).catch(er => toast('Lỗi mở: ' + er.message, 6000));
  });
}
async function docList() {
  const box = $('#docdrop');
  try { S.docs = (await api('/docs')).docs; } catch (e) { box.innerHTML = '<div class="empty">Lỗi: ' + esc(e.message) + '</div>'; return; }
  const keep = $('#dq') ? $('#dq').value : '';
  box.innerHTML = '<div class="dq"><input id="dq" placeholder="Lọc tên phiên…" autocomplete="off"></div><div id="drows"></div>';
  const dq = $('#dq'); dq.value = keep; dq.oninput = docRows;
  dq.onkeydown = e => {   // ↑ ↓ chọn, Enter mở, Esc đóng
    const rows = [...box.querySelectorAll('.drow[data-n]')]; let i = rows.findIndex(r => r.classList.contains('sel'));
    if (e.key === 'Escape') { toggleDocs(false); return; }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); if (i >= 0) rows[i].classList.remove('sel'); i = e.key === 'ArrowDown' ? Math.min(rows.length - 1, i + 1) : Math.max(0, i - 1); if (rows[i]) { rows[i].classList.add('sel'); rows[i].scrollIntoView({ block: 'nearest' }); } }
    if (e.key === 'Enter') { const r = rows[i >= 0 ? i : 0]; if (r) r.click(); }
  };
  docRows();
}
async function openDocByName(n) { if (S.doc && S.dirty) await saveDoc(true); toggleDocs(false); await loadDoc(n); }
async function deleteDoc(n, noConfirm) {
  if (!noConfirm && !confirm('Xoá phiên "' + n + '"? (chuyển vào work/asset_split/_trash, file PSD đã xuất đi theo)')) return;
  await api('/doc/delete', { name: n });
  if (S.doc && S.doc.name === n) { closeDoc(); localStorage.removeItem('as_last'); toast('Đã xoá phiên "' + n + '" (đang mở: đã đóng)'); } else toast('Đã xoá phiên "' + n + '"');
  if ($('#docdrop').classList.contains('open')) docList();
}
function toggleDocs(on) {
  const box = $('#docdrop'), open = on === undefined ? !box.classList.contains('open') : on;
  if (open) { const r = $('#docbtn').getBoundingClientRect(); box.style.left = Math.max(6, Math.min(r.left, innerWidth - 440)) + 'px'; box.style.top = (r.bottom + 4) + 'px'; }
  box.classList.toggle('open', open); $('#docbtn').classList.toggle('open', open);
  if (open) docList().then(() => { const q = $('#dq'); if (q) q.focus(); });
}
const histIcon = l => /Mở|Thêm ảnh/.test(l) ? '▣' : /Tách|cắt|copy/i.test(l) ? '✂' : /Gen/.test(l) ? '✦' : /vùng tách|Vùng|Tẩy/i.test(l) ? '◈' : /Dời|Nhích|Move/.test(l) ? '✥' : /layer|Layer|Opacity/i.test(l) ? '▤' : /phiên bản/i.test(l) ? '↶' : /Chọn|Lasso|Brush|Wand|Khung|Region|Select|Bỏ chọn|Đảo/.test(l) ? '⬚' : '•';
let histSig = '';
function renderHist() {
  const box = $('#histList'); if (!box) return;
  const sig = S.hi + '|' + S.hist.map(h => h.label + h.t).join(',');
  $('#histCount').textContent = S.hist.length ? S.hist.length + ' bước' : '';
  if (sig === histSig) return; histSig = sig;
  box.innerHTML = S.hist.map((h, i) => `<div class="hrow${i === S.hi ? ' cur' : ''}${i > S.hi ? ' fut' : ''}" data-i="${i}" title="${esc(h.label)}\n${i === S.hi ? 'đang ở đây' : i > S.hi ? 'bấm: làm lại tới bước này' : 'bấm: lùi về trạng thái sau bước này'}">
    <span class="ic">${histIcon(h.label)}</span><span class="nm">${esc(h.label)}</span><span class="tm">${new Date(h.t).toTimeString().slice(0, 5)}</span></div>`).join('');
  const cur = box.querySelector('.hrow.cur'); if (cur) cur.scrollIntoView({ block: 'nearest' });
  box.querySelectorAll('.hrow').forEach(el => el.onclick = () => { const i = +el.dataset.i; if (i !== S.hi) restore(i); });
}
function foldPanel(id, tabId, on, key) { $(id).classList.toggle('folded', on); if (tabId) $(tabId).hidden = !on; localStorage.setItem(key, on ? '1' : '0'); }

/* ---------------- vùng gen ---------------- */
function setGen(c, noPush) {
  S.gen = c;
  if (c) { const t = clone(c), g = cx(t); g.globalCompositeOperation = 'source-in'; g.fillStyle = 'rgba(255,40,90,.55)'; g.fillRect(0, 0, t.width, t.height); S.genTint = t; }
  else S.genTint = null;
  if (!noPush) { redraw(); }
}
function genAdd(c, erase) {
  const n = S.gen ? clone(S.gen) : mk(W(), H()), g = cx(n);
  g.globalCompositeOperation = erase ? 'destination-out' : 'source-over'; g.drawImage(c, 0, 0);
  setGen(isEmpty(n) ? null : n);
}

/* ---------------- lớp nét vẽ khoanh (nằm trên cùng, KHÔNG vào gen / xuất / lấy mẫu) ---------------- */
function labelComps(bin, w, h) {   // 8 lân cận; trả {lab, n}
  const lab = new Int32Array(w * h), st = []; let n = 0;
  for (let i = 0; i < w * h; i++) {
    if (!bin[i] || lab[i]) continue;
    lab[i] = ++n; st.push(i);
    while (st.length) {
      const q = st.pop(), x = q % w, y = (q / w) | 0;
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
        const nx = x + dx, ny = y + dy; if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
        const k = ny * w + nx; if (bin[k] && !lab[k]) { lab[k] = n; st.push(k); }
      }
    }
  }
  return { lab, n };
}
function dilate(a, w, h, r) {   // hộp (2r+1)², tách hai lượt
  if (r <= 0) return a;
  const t = new Uint8Array(w * h), o = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { if (!a[y * w + x]) continue; for (let k = Math.max(0, x - r); k <= Math.min(w - 1, x + r); k++) t[y * w + k] = 1; }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { if (!t[y * w + x]) continue; for (let k = Math.max(0, y - r); k <= Math.min(h - 1, y + r); k++) o[k * w + x] = 1; }
  return o;
}
const hex2rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const binToCanvas = (bin, w, h) => { const px = new Uint8ClampedArray(w * h * 4); for (let i = 0; i < w * h; i++) if (bin[i]) { px[i * 4] = px[i * 4 + 1] = px[i * 4 + 2] = 255; px[i * 4 + 3] = 255; } const t = mk(w, h); cx(t).putImageData(new ImageData(px, w, h), 0, 0); return t; };

/* ---------------- xoá nền tự động (matte mềm: không lẹm vào asset, không viền nền) ---------------- */
async function removeBg(L, quiet) {
  L = L || actL(); if (!L) return false;
  busy('Xoá nền tự động…');
  try {
    const r = await api('/seg', { mode: 'matte', image: layerDoc(L).toDataURL() });
    if (r.removed < 0.01) { if (!quiet) toast('Không thấy nền để xoá (layer đã trong suốt, hoặc nền không đều / chạm kín viền)', 5000); return false; }
    if (r.removed > 0.97) { toast('Xoá nền sẽ mất gần hết ảnh, đã bỏ qua', 5000); return false; }
    const im = await loadImg(r.image), nc = mk(W(), H()); cx(nc).drawImage(im, 0, 0);
    L.c = nc; L.x = 0; L.y = 0; push('Xoá nền tự động'); panels(); redraw();
    if (!quiet) toast('Đã xoá nền (' + Math.round(r.removed * 100) + '% ảnh); mép giữ mềm, Ctrl+Z để huỷ');
    return true;
  } catch (e) { toast('Xoá nền lỗi: ' + e.message, 6000); return false; } finally { busy(null); }
}

/* ---------------- vùng tách (tool N): mỗi lần vẽ = một vùng mới, tự bám theo asset, không chồng nhau ---------------- */
const REG_COLORS = ['#ff5a5a', '#ffb02e', '#4cd964', '#2f9bff', '#c86cff', '#ff6ec7', '#00d4c8', '#b5e61d'];
const regOf = id => S.regs.find(r => r.id === id) || null;
const regsBefore = r => S.regs.slice(0, S.regs.indexOf(r)).map(k => k.mask || k.raw);
function regBox(m) {
  const w = m.width, h = m.height, d = cx(m).getImageData(0, 0, w, h).data; let x0 = w, y0 = h, x1 = -1, y1 = -1, n = 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (d[(y * w + x) * 4 + 3] > 127) { n++; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  return x1 < 0 ? null : { x0, y0, x1: x1 + 1, y1: y1 + 1, n };
}
function regSetMask(r, m) {   // mặt nạ + hộp + lớp màu hiển thị (canvas không sửa tại chỗ)
  r.mask = m; r.box = regBox(m); const t = clone(m), g = cx(t); g.globalCompositeOperation = 'source-in'; g.fillStyle = r.color; g.fillRect(0, 0, t.width, t.height); r.tint = t;
}
function regMinus(m, others) { const o = clone(m), g = cx(o); g.globalCompositeOperation = 'destination-out'; for (const k of others) g.drawImage(k, 0, 0); return o; }
const regReplace = (old, nu) => { S.regs[S.regs.indexOf(old)] = nu; };
function regDelete(id) { S.regs = S.regs.filter(r => r.id !== id); if (S.regActive === id) S.regActive = S.regs.length ? S.regs[S.regs.length - 1].id : null; push('Xoá vùng tách'); panels(); redraw(); }
function regFromStroke(stroke, erase, extend) {   // một lần vẽ xong = một vùng mới, giữ NGUYÊN nét như đã vẽ (dò asset chỉ chạy khi bấm Gen)
  if (erase) {
    const r = regOf(S.regActive); if (!r) { toast('Chưa chọn vùng để tẩy (bấm vào vùng ở danh sách bên phải)'); return; }
    const nr = { ...r }; nr.raw = regMinus(r.raw, [stroke]); regSetMask(nr, nr.raw);
    if (!nr.box) { regDelete(r.id); return; }
    regReplace(r, nr); push('Tẩy vùng'); panels(); redraw(); return;
  }
  let r = extend ? regOf(S.regActive) : null;
  if (r) { const nr = { ...r }; nr.raw = clone(r.raw); cx(nr.raw).drawImage(stroke, 0, 0); regReplace(r, nr); r = nr; }
  else { r = { id: 'R' + S.regNext, name: 'Vùng ' + S.regNext, color: REG_COLORS[(S.regNext - 1) % REG_COLORS.length], raw: stroke, mask: null, vis: true, hid: null, force: null, note: '' }; S.regNext++; S.regs.push(r); }
  S.regActive = r.id; regSetMask(r, r.raw); push(extend ? 'Thêm nét vào vùng' : 'Vùng tách'); panels(); redraw();
}
function moveReg(id, d) {   // d = +1: lên trước (z cao hơn), -1: ra sau
  const i = S.regs.findIndex(r => r.id === id), k = i + d; if (i < 0 || k < 0 || k >= S.regs.length) return;
  [S.regs[i], S.regs[k]] = [S.regs[k], S.regs[i]]; push('Đổi thứ tự trước/sau vùng'); panels(); redraw();
}
function regHidStroke(stroke, erase) {   // nét "Vùng bù": phần của vùng đang chọn mà bị che (vẽ đủ hình)
  const r = regOf(S.regActive); if (!r) return;
  const nr = { ...r }; const m = r.hid ? clone(r.hid) : mk(W(), H()), g = cx(m);
  g.globalCompositeOperation = erase ? 'destination-out' : 'source-over'; g.drawImage(stroke, 0, 0);
  nr.hid = isEmpty(m) ? null : m; regReplace(r, nr); push(erase ? 'Tẩy vùng bù' : 'Vùng bù'); panels(); redraw();
}
function regForceStroke(stroke, erase) {   // hạt giống ép tay: phần ảnh PHẢI thuộc vùng đang chọn
  const r = regOf(S.regActive); if (!r) return;
  const nr = { ...r }; const m = r.force ? clone(r.force) : mk(W(), H()), g = cx(m);
  g.globalCompositeOperation = erase ? 'destination-out' : 'source-over'; g.drawImage(stroke, 0, 0);
  nr.force = isEmpty(m) ? null : m; regReplace(r, nr); push(erase ? 'Tẩy hạt giống' : 'Tô chọn (ép vùng)'); panels(); redraw();
  if (S.seg) runSegment(true);   // đang xem trước thì chia lại ngay
}
function regPanel() {
  const box = $('#regs'); if (!box) return; box.innerHTML = '';
  if (!S.regs.length) box.innerHTML = '<div class="help" style="padding:4px 10px">Chưa có vùng. Chọn ✏ (N) rồi vẽ lên phần cần tách.</div>';
  const n = S.regs.length;
  [...S.regs].reverse().forEach((r, ri) => {   // trên cùng = phần ở TRƯỚC (z cao nhất)
    const i = n - 1 - ri, row = document.createElement('div'); row.className = 'lrow' + (r.id === S.regActive ? ' on' : '');
    row.innerHTML = `<span class="eye ${r.vis ? '' : 'off'}">👁</span><span class="chip" style="background:${r.color}">${ri + 1}</span><span class="nm"></span><span style="color:#999">${r.box ? r.box.n + ' px' : ''}${r.hid ? ' · bù' : ''}${r.force ? ' · ép' : ''}</span><span class="ic" data-a="up" title="Đưa lên trước">▲</span><span class="ic" data-a="dn" title="Đưa ra sau">▼</span><span class="ic" data-a="note" title="Ghi chú gen riêng cho phần này${r.note ? ': ' + r.note.replace(/"/g, "'") : ''}" style="${r.note ? 'color:#ffd400' : ''}">✎</span><span class="ic" data-a="del" title="Xoá vùng">✕</span>`;
    row.querySelector('.nm').textContent = r.name;
    row.onclick = e => {
      if (e.target.classList.contains('eye')) { regReplace(r, { ...r, vis: !r.vis }); push('Ẩn/hiện vùng'); panels(); redraw(); return; }
      const a = e.target.dataset.a;
      if (a === 'del') return regDelete(r.id); if (a === 'up') return moveReg(r.id, 1); if (a === 'dn') return moveReg(r.id, -1);
      if (a === 'note') { const t = prompt('Ghi chú gen riêng cho "' + r.name + '" (tuỳ chọn). Vd: "mắt nhắm, chỉ vẽ mí" · "vải trắng, kết thúc tròn dưới vai"', r.note || ''); if (t !== null) { regReplace(r, { ...r, note: t }); push('Ghi chú vùng'); panels(); } return; }
      S.regActive = r.id; panels(); redraw();
    };
    row.querySelector('.nm').ondblclick = () => { const t = prompt('Tên vùng (thành tên layer sau khi tách)', r.name); if (t) { regReplace(r, { ...r, name: t }); push('Đổi tên vùng'); panels(); } };
    box.appendChild(row);
  });
  $('#regcount').textContent = S.regs.length ? S.regs.length + ' vùng' : '';
  segPanel();
}

/* ---------------- tách asset kiểu PSD: phần nhìn thấy + thân còn lại + bù phần khuất từng phần + tự kiểm ---------------- */
const canvasBin = (c, thr = 127) => { const d = cx(c).getImageData(0, 0, c.width, c.height).data, o = new Uint8Array(c.width * c.height); for (let i = 0; i < o.length; i++) o[i] = d[i * 4 + 3] > thr ? 1 : 0; return o; };
function partLayer(L0, V, name) {   // layer = pixel gốc của L0 trong mặt nạ V (sao chép, KHÔNG cắt khỏi gốc)
  const b = regBox(V); if (!b) return null;
  const nc = mk(b.x1 - b.x0, b.y1 - b.y0), g = cx(nc); g.drawImage(L0.c, L0.x - b.x0, L0.y - b.y0); g.globalCompositeOperation = 'destination-in'; g.drawImage(V, -b.x0, -b.y0);
  if (isEmpty(nc)) return null;
  const nl = newLayer(name, nc, b.x0, b.y0); nl.vmask = V; return nl;
}
/* ① phân vùng đa nhãn + xem trước: nét khoanh thô → mỗi pixel asset thuộc đúng một phần (server: engine.segment_regions) */
const segRegs = () => S.regs.filter(r => r.vis && r.raw && r.box);   // thứ tự mảng = sau → trước
const segSig = L0 => [L0.id, L0.c, ...segRegs().flatMap(r => [r.id, r.raw, r.force, r.vis])];
const segFresh = L0 => !!(S.seg && L0 && S.seg.sig.length === segSig(L0).length && S.seg.sig.every((v, i) => v === segSig(L0)[i]));
async function runSegment(rerun) {   // rerun = chia lại sau khi sửa (không xoá nền lại)
  const L0 = S.seg && rerun ? S.layers.find(l => l.id === S.seg.layer) : actL(); if (!L0) return null;
  const regs = segRegs(); if (!regs.length) { toast('Chưa có vùng nào. Chọn ✏ (N) và vẽ lên từng phần cần tách; mỗi lần vẽ là một vùng mới.', 6000); return null; }
  if (!rerun && $('#gbg').checked) await removeBg(L0, true);   // nền ngoài asset trong suốt (mép mềm, không lẹm)
  const w = W(), h = H(); busy('Phân vùng…');
  try {
    const res = await api('/segment', { image: layerDoc(L0).toDataURL(), regs: regs.map(r => ({ raw: r.raw.toDataURL(), force: r.force ? r.force.toDataURL() : null })) });
    const im = await loadImg(res.label), t = mk(w, h), g = cx(t); g.drawImage(im, 0, 0);
    const d = g.getImageData(0, 0, w, h).data, lab = new Uint8Array(w * h); for (let i = 0; i < w * h; i++) lab[i] = d[i * 4];
    const n = regs.length, cols = [...regs.map(r => hex2rgb(r.color)), [170, 170, 170]];
    const px = new Uint8ClampedArray(w * h * 4);
    const put = (i, a) => { const c = cols[lab[i] - 1]; px[i * 4] = c[0]; px[i * 4 + 1] = c[1]; px[i * 4 + 2] = c[2]; px[i * 4 + 3] = a; };
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = y * w + x; if (!lab[i]) continue; put(i, 120);
      if ((x < w - 1 && lab[i + 1] && lab[i + 1] !== lab[i]) || (y < h - 1 && lab[i + w] && lab[i + w] !== lab[i])) { put(i, 255); if (x < w - 1 && lab[i + 1]) put(i + 1, 255); }
    }
    const view = mk(w, h); cx(view).putImageData(new ImageData(px, w, h), 0, 0);
    S.seg = { layer: L0.id, sig: segSig(L0), lab, n, regs: regs.map(r => r.id), names: regs.map(r => r.name), cols, info: res.info, rest_px: res.rest_px, view };
    $('#segshow').checked = true; segPanel(); redraw();
    const bad = res.info.filter(x => x.warn.length).length;
    if (!rerun) toast(`Đã chia ${n} vùng${res.rest_px >= 60 ? ' + Thân còn lại' : ''}` + (bad ? ` · ${bad} vùng cần xem (⚠)` : '') + '. Xem trước trên ảnh; sửa bằng Tô chọn (F) / vẽ lại, rồi bấm ② Tách.', 6000);
    return S.seg;
  } catch (e) { toast('Phân vùng lỗi: ' + e.message, 6000); return null; } finally { busy(null); }
}
function segPanel() {
  const box = $('#segbox'); if (!box) return; const sg = S.seg;
  if (!sg) { box.innerHTML = ''; return; }
  const cnt = new Int32Array(sg.n + 2); for (let i = 0; i < sg.lab.length; i++) cnt[sg.lab[i]]++;
  let h = '';
  sg.names.forEach((nm, k) => {
    const inf = sg.info[k], c = sg.cols[k];
    h += `<div class="segrow" data-id="${sg.regs[k]}" style="cursor:pointer"><span class="chip" style="background:rgb(${c})">${sg.n - k}</span> ${esc(nm)} <span style="color:#999">${cnt[k + 1]} px</span>` +
      (inf.warn.length ? `<div style="color:#ffb02e;font-size:11px;margin-left:24px">⚠ ${inf.warn.map(esc).join(' · ')}</div>` : '') + '</div>';
  });
  if (sg.rest_px >= 60) h += `<div class="segrow"><span class="chip" style="background:rgb(170,170,170)">·</span> Thân còn lại <span style="color:#999">${sg.rest_px} px</span></div>`;
  box.innerHTML = h;
  box.querySelectorAll('.segrow[data-id]').forEach(el => el.onclick = () => { S.regActive = el.dataset.id; panels(); redraw(); });
}
async function splitGen() {   // ② Tách + bù (dùng đúng kết quả phân vùng đã xem; chưa xem hoặc đã đổi thì chia lại)
  const L0 = actL(); if (!L0) return;
  const regs = segRegs();
  if (!regs.length) { toast('Chưa có vùng nào. Chọn ✏ (N) và vẽ lên từng phần cần tách; mỗi lần vẽ là một vùng mới.', 6000); return; }
  const seg = (segFresh(L0) ? S.seg : null) || await runSegment(false); if (!seg) return;
  const w = W(), h = H(), skipped = [], n = regs.length;
  const labMask = k => { const b = new Uint8Array(w * h); let c = 0; for (let i = 0; i < b.length; i++) if (seg.lab[i] === k) { b[i] = 1; c++; } return c ? binToCanvas(b, w, h) : null; };
  const parts = [];   // sau → trước
  if (seg.rest_px >= 60) { const m = labMask(n + 1); if (m) parts.push({ name: 'Thân còn lại', V: m, note: '', hid: null, rem: true }); }
  regs.forEach((r, i) => { const m = labMask(i + 1), b = m && regBox(m); if (!b || b.n < 30) skipped.push(r.name); else parts.push({ name: r.name, V: m, note: r.note || '', hid: r.hid, r }); });
  const mades = [];   // 5. mỗi phần một layer ngay trên layer gốc (sau → trước); layer gốc giữ nguyên, ẩn
  parts.forEach(pt => { const nl = partLayer(L0, pt.V, pt.name); if (nl) { pt.layer = nl; mades.push(nl); } });
  if (!mades.length) { toast('Không vùng nào trúng asset' + (skipped.length ? ' (' + skipped.join(', ') + ' chỉ trúng nền / bị vùng khác đè hết)' : '') + '. Vẽ lên đúng phần cần tách.', 7000); return; }
  if (!/^Ảnh gốc/.test(L0.name)) L0.name = 'Ảnh gốc (ẩn)'; L0.vis = false;
  S.layers.splice(S.layers.indexOf(L0) + 1, 0, ...mades); S.active = mades[mades.length - 1].id; S.qaRef = L0.id; setGen(null);
  const used = parts.filter(p => p.r && p.layer).map(p => p.r);
  S.seg = null; segPanel(); S.regs = S.regs.filter(r => !used.includes(r)); S.regActive = S.regs.length ? S.regs[S.regs.length - 1].id : null;
  push('Tách ' + mades.length + ' phần (ảnh gốc giữ nguyên, ẩn)'); panels(); redraw();
  const warn = skipped.length ? ' · bỏ qua (trúng nền / bị đè hết, vẫn còn ở danh sách vùng): ' + skipped.join(', ') : '';
  if (!$('#gdo').checked) { toast('Đã tách ' + mades.length + ' layer (chưa bù phần khuất: tick "Bù phần khuất")' + warn, 6000); runQA(true); return; }
  // 6. bù phần khuất THEO TỪNG PHẦN: vùng che = hợp các phần ở trước nó
  const jp = parts.filter(p => p.layer).map((p, i, arr) => {
    const front = arr.slice(i + 1); const occ = mk(w, h), g = cx(occ); front.forEach(f => g.drawImage(f.V, 0, 0));
    return { name: p.name, vis: p.V.toDataURL(), occ: front.length ? occ.toDataURL() : null, hid: p.hid ? p.hid.toDataURL() : null, note: p.note, occ_names: front.map(f => f.name).slice(-4), _layer: p.layer.id };
  });
  const todo = jp.filter(x => x.occ || x.hid).length;
  if (todo > 3 && !confirm(`Bù phần khuất cho ${todo} phần, mỗi phần ~60–90 giây (khoảng ${Math.round(todo * 1.25)} phút) và tốn ${todo} lượt ảnh của gói ChatGPT. Tiếp tục?`)) { toast('Đã tách, chưa bù phần khuất. Bấm Gen lại (chế độ Tách) sau khi vẽ lại vùng nếu cần.', 6000); runQA(true); return; }
  toast('Đã tách ' + mades.length + ' layer. Đang bù phần khuất từng phần…' + warn, 5000);
  $('#gbtn').disabled = true; $('#results').innerHTML = ''; $('#genmsg').textContent = 'Gửi lên GPT…';
  try {
    const r = await api('/complete', { mode: $('#gcm').value, name: S.doc.name, image: layerDoc(L0).toDataURL(), prompt: $('#prompt').value, parts: jp.map(({ _layer, ...x }) => x) });
    S.job = { id: r.job, complete: true, map: jp.map(x => x._layer), names: jp.map(x => x.name), shown: 0 }; pollJob();
  } catch (e) { $('#genmsg').textContent = 'Lỗi: ' + e.message; $('#gbtn').disabled = false; runQA(true); }
}
async function runQA(auto) {   // ghép lại == gốc? dời từng phần có lộ khuyết không?
  const ref = S.layers.find(l => l.id === S.qaRef); const parts = S.layers.filter(l => l.vis && l.id !== S.qaRef);
  const box = $('#qabox'); if (!ref || !parts.length) { if (!auto) toast('Chưa có phần nào để kiểm (tách asset trước)'); return; }
  box.innerHTML = '<div class="hint">Đang kiểm tra…</div>';
  try {
    const r = await api('/qa', { ref: layerDoc(ref).toDataURL(), shift: S.o.qaShift, parts: parts.map(l => ({ name: l.name, png: layerDoc(l).toDataURL(), vis: l.vmask ? l.vmask.toDataURL() : null })) });
    const ok = r.miss_pct < 0.5 && !r.bad.length;
    box.innerHTML = `<div style="color:${r.miss_pct < 0.5 ? '#7be08f' : '#ffb02e'}">${r.miss_pct < 0.5 ? '✓' : '⚠'} Ghép lại so với ảnh gốc: thiếu ${r.miss_pct}% bóng · sai màu TB ${r.diff}</div>` +
      [...r.parts].sort((a, b) => b.reveal_pct - a.reveal_pct).map(p => `<div style="color:${r.bad.includes(p.name) ? '#ff8a80' : '#9aa'}" title="vòng khớp ${p.ring_px} px">${r.bad.includes(p.name) ? '⚠' : '✓'} ${esc(p.name)}: dời ±${r.shift}px lộ khuyết ${p.reveal_pct}% khớp${p.worst !== '-' ? ' (hướng ' + p.worst + ')' : ''}</div>`).join('') +
      `<div class="hint" style="margin-top:4px">${ok ? 'Đạt: dời phần nào ±' + r.shift + ' px cũng không lộ khuyết ở khớp.' : r.bad.length ? 'Phần ⚠ cần bù phần khuất lớn hơn: chọn vùng đó, tô thêm bằng ▨ Vùng bù (U) rồi Gen lại, hoặc ghi chú ✎.' : 'Ghép lại còn thiếu bóng: có vùng nào chưa được tách?'}</div>`;
    if (!auto) toast(ok ? 'Kiểm tra đạt' : 'Có phần lộ khuyết, xem bảng "Kiểm tra anim"', 4000);
  } catch (e) { box.innerHTML = '<div style="color:#ff8a80">Kiểm tra lỗi: ' + esc(e.message) + '</div>'; }
}

/* ---------------- vùng chọn ---------------- */
function computeSel() {
  S.selOff = { x: 0, y: 0 };
  if (!S.sel) { S.selInfo = null; S.edge = null; S.bin = null; return; }
  const w = S.sel.width, h = S.sel.height, d = cx(S.sel).getImageData(0, 0, w, h).data;
  let x0 = w, y0 = h, x1 = -1, y1 = -1;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (d[(y * w + x) * 4 + 3] > 127) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  if (x1 < 0) { S.sel = null; S.selInfo = null; S.edge = null; S.bin = null; return; }
  S.selInfo = { x0, y0, x1: x1 + 1, y1: y1 + 1 };
  const bw = x1 - x0 + 1, bh = y1 - y0 + 1, bin = new Uint8Array(bw * bh);
  for (let y = 0; y < bh; y++) for (let x = 0; x < bw; x++) bin[y * bw + x] = d[((y + y0) * w + x + x0) * 4 + 3] > 127 ? 1 : 0;
  S.bin = { a: bin, w: bw, h: bh }; S.edge = null;
}
function buildEdge() {
  const t = Math.max(1, Math.round(1 / S.z)), { a, w, h } = S.bin, pad = t + 1, ew = w + 2 * pad, eh = h + 2 * pad;
  const A = mk(ew, eh), B = mk(ew, eh), ga = cx(A), gb = cx(B), ia = ga.createImageData(ew, eh), ib = gb.createImageData(ew, eh);
  const at = (x, y) => (x < 0 || y < 0 || x >= w || y >= h) ? 0 : a[y * w + x];
  const per = Math.max(4, t * 4);
  for (let y = -pad; y < h + pad; y++) for (let x = -pad; x < w + pad; x++) {
    const s = at(x, y); if (!s) continue;
    if (at(x - t, y) && at(x + t, y) && at(x, y - t) && at(x, y + t)) continue;
    const i = ((y + pad) * ew + x + pad) * 4, k = Math.floor((x + y) / per) & 1;
    const va = k ? 255 : 0, vb = k ? 0 : 255;
    ia.data[i] = ia.data[i + 1] = ia.data[i + 2] = va; ia.data[i + 3] = 255;
    ib.data[i] = ib.data[i + 1] = ib.data[i + 2] = vb; ib.data[i + 3] = 255;
  }
  ga.putImageData(ia, 0, 0); gb.putImageData(ib, 0, 0);
  S.edge = { A, B, t, pad };
}
function curMode(e) { if (e && e.shiftKey && e.altKey) return 'int'; if (e && e.shiftKey) return 'add'; if (e && e.altKey) return 'sub'; return S.mode; }
function mergeSel(t, mode, label) {
  const base = S.sel; let out;
  if (mode === 'new') out = t;
  else if (!base) out = mode === 'add' ? t : (mode === 'sub' ? null : mk(W(), H()));
  else { out = clone(base); const c = cx(out); c.globalCompositeOperation = mode === 'add' ? 'source-over' : mode === 'sub' ? 'destination-out' : 'destination-in'; c.drawImage(t, 0, 0); }
  S.sel = out; computeSel(); push(label); redraw();
}
async function finishShape(t, mode, label) {   // snap = tinh chỉnh mép bằng GrabCut trước khi nhập vào vùng chọn
  if (S.o.snap && !isEmpty(t)) { try { t = await grabcutOf(t); } catch (e) { toast('Bám cạnh lỗi: ' + e.message); } }
  mergeSel(t, mode, label);
}
async function grabcutOf(maskCanvas) {
  busy('Bám cạnh (GrabCut)…');
  try {
    const r = await api('/seg', { mode: 'grabcut', image: sampleImage().toDataURL(), mask: maskCanvas.toDataURL() });
    const im = await loadImg(r.mask), t = mk(W(), H()); cx(t).drawImage(im, 0, 0); return t;
  } finally { busy(null); }
}
function busy(m) { S.busy = !!m; if (m) toast(m, 0); else $('#toast').style.display = 'none'; }
function sampleImage() {
  if (S.o.sample === 'layer') { const L = actL(); if (L) return layerDoc(L); }
  return compositeDoc();
}
function wand(x, y) {
  const w = W(), h = H(), id = cx(sampleImage()).getImageData(0, 0, w, h), d = id.data, tol = S.o.tol;
  const i0 = (y * w + x) * 4, sr = d[i0], sg = d[i0 + 1], sb = d[i0 + 2], sa = d[i0 + 3];
  const match = i => (sa < 10 || d[i + 3] < 10) ? (sa < 10 && d[i + 3] < 10)
    : (Math.abs(d[i] - sr) <= tol && Math.abs(d[i + 1] - sg) <= tol && Math.abs(d[i + 2] - sb) <= tol && Math.abs(d[i + 3] - sa) <= tol);
  const out = new Uint8ClampedArray(w * h * 4);
  const mark = p => { out[p * 4] = out[p * 4 + 1] = out[p * 4 + 2] = 255; out[p * 4 + 3] = 255; };
  if (S.o.contig) {
    const stack = [x, y];
    while (stack.length) {
      let yy = stack.pop(), xx = stack.pop();
      while (xx > 0 && !out[(yy * w + xx - 1) * 4 + 3] && match((yy * w + xx - 1) * 4)) xx--;
      let up = false, dn = false;
      while (xx < w && !out[(yy * w + xx) * 4 + 3] && match((yy * w + xx) * 4)) {
        mark(yy * w + xx);
        if (yy > 0) { const m = !out[((yy - 1) * w + xx) * 4 + 3] && match(((yy - 1) * w + xx) * 4); if (m && !up) { stack.push(xx, yy - 1); up = true; } else if (!m) up = false; }
        if (yy < h - 1) { const m = !out[((yy + 1) * w + xx) * 4 + 3] && match(((yy + 1) * w + xx) * 4); if (m && !dn) { stack.push(xx, yy + 1); dn = true; } else if (!m) dn = false; }
        xx++;
      }
    }
  } else for (let p = 0; p < w * h; p++) if (match(p * 4)) mark(p);
  const t = mk(w, h); cx(t).putImageData(new ImageData(out, w, h), 0, 0); return t;
}
async function autoRegion(x, y, mode) {
  busy('Auto Region…');
  try {
    const r = await api('/seg', { mode: 'region', image: sampleImage().toDataURL(), x, y, tol: S.o.tol, edge: S.o.edge });
    const im = await loadImg(r.mask), t = mk(W(), H()); cx(t).drawImage(im, 0, 0);
    busy(null); mergeSel(t, mode, 'Auto Region');
  } catch (e) { busy(null); toast('Auto Region lỗi: ' + e.message, 5000); }
}
function selOp(kind, r) {
  if (!S.sel) { toast('Chưa có vùng chọn'); return; }
  if (kind === 'all') return;
  const out = mk(W(), H()), c = cx(out);
  if (kind === 'feather') { c.filter = `blur(${r / 2}px)`; c.drawImage(S.sel, 0, 0); c.filter = 'none'; }
  else {
    c.filter = `blur(${kind === 'smooth' ? r : r / 2}px)`; c.drawImage(S.sel, 0, 0); c.filter = 'none';
    const id = c.getImageData(0, 0, out.width, out.height), d = id.data, thr = kind === 'grow' ? 6 : kind === 'shrink' ? 249 : 128;
    for (let i = 3; i < d.length; i += 4) d[i] = d[i] >= thr ? 255 : 0;
    c.putImageData(id, 0, 0);
  }
  S.sel = out; computeSel(); push('Select ' + kind); redraw();
}
function selectAll() { const t = mk(W(), H()); const c = cx(t); c.fillStyle = '#fff'; c.fillRect(0, 0, t.width, t.height); S.sel = t; computeSel(); push('Chọn tất cả'); redraw(); }
function deselect() { if (!S.sel) return; S.sel = null; computeSel(); push('Bỏ chọn'); redraw(); }
function invertSel() {
  const t = mk(W(), H()), c = cx(t); c.fillStyle = '#fff'; c.fillRect(0, 0, t.width, t.height);
  if (S.sel) { c.globalCompositeOperation = 'destination-out'; c.drawImage(S.sel, 0, 0); }
  S.sel = t; computeSel(); push('Đảo vùng chọn'); redraw();
}
function selFromLayer() {
  const L = actL(); if (!L) return; const t = layerDoc(L);
  mergeSel(t, 'new', 'Chọn pixel layer');
}
const inSel = (x, y) => { if (!S.sel) return false; if (x < 0 || y < 0 || x >= W() || y >= H()) return false; return cx(S.sel).getImageData(x, y, 1, 1).data[3] > 127; };

/* ---------------- layer ---------------- */
function lift(copy) {   // vùng chọn -> layer mới; không copy thì cắt khỏi layer gốc và đánh dấu vùng khuyết để gen
  const L = actL(), si = S.selInfo; if (!L || !S.sel) return null;
  const bx0 = Math.max(si.x0, L.x), by0 = Math.max(si.y0, L.y), bx1 = Math.min(si.x1, L.x + L.c.width), by1 = Math.min(si.y1, L.y + L.c.height);
  if (bx1 <= bx0 || by1 <= by0) { toast('Layer đang chọn không có pixel trong vùng chọn'); return null; }
  const nc = mk(bx1 - bx0, by1 - by0), c = cx(nc);
  c.drawImage(L.c, L.x - bx0, L.y - by0); c.globalCompositeOperation = 'destination-in'; c.drawImage(S.sel, -bx0, -by0);
  if (isEmpty(nc)) { toast('Vùng chọn chưa có pixel nào của layer này'); return null; }
  if (!copy) {
    const lc = clone(L.c), c2 = cx(lc); c2.globalCompositeOperation = 'destination-out'; c2.drawImage(S.sel, -L.x, -L.y); L.c = lc;
    genAdd((() => {   // vùng khuyết = pixel của vùng chọn có asset (alpha > 8), nhị phân để mép mềm không thành viền ma
      const m = mk(W(), H()), g = cx(m); g.drawImage(nc, bx0, by0); const id = g.getImageData(0, 0, W(), H()), d = id.data;
      for (let i = 3; i < d.length; i += 4) { d[i - 3] = d[i - 2] = d[i - 1] = 255; d[i] = d[i] > 8 ? 255 : 0; } g.putImageData(id, 0, 0); return m;
    })(), false);
  }
  const nl = newLayer('Tách ' + S.next, nc, bx0, by0);
  S.layers.splice(S.layers.indexOf(L) + 1, 0, nl); S.active = nl.id; panels();
  return nl;
}
function cutToLayer(copy) {
  if (!S.sel) { toast('Chọn vùng trước (lasso / brush / wand / Auto Region)'); return; }
  const nl = lift(copy); if (nl) { push(copy ? 'Tách (copy)' : 'Tách (cắt)'); redraw(); toast(copy ? 'Đã copy vùng chọn ra layer mới' : 'Đã tách ra layer mới; chỗ khuyết là vùng đỏ, bấm Gen để lấp'); }
}
function layerAt(x, y) {
  for (let i = S.layers.length - 1; i >= 0; i--) {
    const l = S.layers[i]; if (!l.vis) continue; const lx = x - l.x, ly = y - l.y;
    if (lx < 0 || ly < 0 || lx >= l.c.width || ly >= l.c.height) continue;
    if (cx(l.c).getImageData(lx, ly, 1, 1).data[3] > 20) return l;
  }
  return null;
}
function moveLayer(L, d) { const i = S.layers.indexOf(L), j = i + d; if (j < 0 || j >= S.layers.length) return; S.layers.splice(i, 1); S.layers.splice(j, 0, L); push('Đổi thứ tự layer'); panels(); redraw(); }
function delLayer(L) { if (S.layers.length < 2) { toast('Phải còn ít nhất 1 layer'); return; } const i = S.layers.indexOf(L); S.layers.splice(i, 1); if (S.active === L.id) S.active = S.layers[Math.max(0, i - 1)].id; push('Xoá layer'); panels(); redraw(); }
function dupLayer() { const L = actL(); if (!L) return; const n = { ...newLayer(L.name + ' copy', clone(L.c), L.x, L.y), opacity: L.opacity }; S.layers.splice(S.layers.indexOf(L) + 1, 0, n); S.active = n.id; push('Nhân đôi layer'); panels(); redraw(); }
function addEmpty() { const n = newLayer('Layer ' + S.next, mk(W(), H())); S.layers.push(n); S.active = n.id; push('Layer mới'); panels(); redraw(); }

/* ---------------- gen ---------------- */
function genUI() {
  const split = S.o.genMode === 'split';
  $('#segrow').style.display = split ? 'block' : 'none'; $('#gbtn').textContent = split ? '② Tách + bù phần khuất (GPT)' : '✨ Gen lại vùng khuyết (layer đang chọn)';
  $('#gnrow').style.display = split ? 'none' : 'flex'; $('#gdorow').style.display = split ? 'flex' : 'none'; $('#gcmrow').style.display = split ? 'flex' : 'none'; $('#qapanel').style.display = split ? 'block' : 'none'; $('#gbgrow').style.display = split ? 'flex' : 'none'; $('#gfillbox').style.display = split ? 'none' : 'block'; $('#gfillbtns').style.display = split ? 'none' : 'flex';
  $('#prompt').placeholder = split ? 'Mô tả (tuỳ chọn). Vd: nhân vật mặc áo giáp, sau vai là phần thân; phần khuyết lấp tiếp theo phong cách ảnh' : 'Mô tả phần khuyết (có thể bỏ trống). Vd: tiếp tục hoa văn áo, nền cỏ phía sau';
  $('#gmsplit').checked = split; $('#gmfill').checked = !split;
}
async function startFill(L, note, auto) {   // gen lấp vùng đỏ trên layer L; auto = tự áp dụng bản đầu (chế độ Tách)
  $('#gbtn').disabled = true; $('#results').innerHTML = ''; $('#genmsg').textContent = 'Gửi lên GPT…';
  try {
    const r = await api('/gen', { name: S.doc.name, image: layerDoc(L).toDataURL(), mask: S.gen.toDataURL(), prompt: note, n: auto ? 1 : +$('#gn').value });
    S.job = { id: r.job, layer: L.id, shown: 0, auto }; pollJob();
  } catch (e) { $('#genmsg').textContent = 'Lỗi: ' + e.message; $('#gbtn').disabled = false; }
}
async function gen() {
  if (S.o.genMode === 'split') return splitGen();
  const L = actL(); if (!L) return;
  if (!S.gen) { toast('Chưa có vùng gen. Tách vật ra (Move trong vùng chọn), hoặc tô bằng brush Gen (G), hoặc "Vùng chọn → vùng gen".', 5000); return; }
  return startFill(L, $('#prompt').value, false);
}
async function pollJob() {   // (async: tách phần có await loadImg trong vòng lặp)
  const J = S.job; if (!J) return;
  try {
    const r = await api('/job?id=' + J.id);
    $('#genmsg').textContent = r.msg + (r.status === 'run' ? ` · ${Math.round(r.t)} s` : '');
    for (; J.shown < r.results.length; J.shown++) {
      const it = r.results[J.shown], d = document.createElement('div');
      if (J.complete) {   // bù phần khuất: thay layer của phần đó bằng bản đủ hình
        const L = S.layers.find(l => l.id === J.map[it.part]), nm = J.names[it.part];
        if (!it.png) { d.className = 'skip'; d.innerHTML = `<span>${esc(nm)}: bỏ qua · ${esc(it.skip)}</span>`; $('#results').appendChild(d); continue; }
        const im = await loadImg(it.png), nc = mk(it.w, it.h); cx(nc).drawImage(im, 0, 0);
        d.innerHTML = `<img src="${it.png}"><span>${esc(nm)} · đã bù ${it.added} px${it.warn ? ' ⚠' : ''}</span>`; if (it.warn) d.title = it.warn; $('#results').appendChild(d);
        if (L) { L.c = nc; L.x = it.x; L.y = it.y; push('Bù phần khuất: ' + nm); panels(); redraw(); }
        if (it.warn) toast(nm + ': ' + it.warn, 7000);
        continue;
      }
      if (J.auto) { d.innerHTML = `<img src="${it.png}"><span>Đã áp dụng vào layer gốc</span>`; $('#results').appendChild(d); await applyPatch(it, J.layer, true); continue; }
      d.innerHTML = `<img src="${it.png}"><span>Bản ${J.shown + 1} · bấm để áp dụng</span>`;
      d.onclick = () => applyPatch(it, J.layer); $('#results').appendChild(d);
    }
    if (r.status === 'run') setTimeout(pollJob, 1500); else { $('#gbtn').disabled = false; S.job = null; if (r.status === 'error') toast('Gen lỗi: ' + r.msg, 8000); else if (J.complete) { toast(r.msg + ' (Ctrl+Z để huỷ từng bước). Đang kiểm tra anim…', 5000); runQA(true); } else if (J.auto) toast('Xong: các phần đã tách + layer gốc đã được gen lấp phần khuyết (Ctrl+Z để huỷ từng bước)', 6000); }
  } catch (e) { $('#genmsg').textContent = 'Lỗi: ' + e.message; $('#gbtn').disabled = false; S.job = null; }
}
async function applyPatch(it, layerId, inPlace) {
  const L = S.layers.find(l => l.id === layerId) || actL(); if (!L) return;
  const img = await loadImg(it.png);
  if (!inPlace && $('#gnew').checked) {
    const nc = mk(it.w, it.h), c = cx(nc); c.drawImage(img, 0, 0);
    if (S.gen) { c.globalCompositeOperation = 'destination-in'; c.drawImage(S.gen, -it.x, -it.y); }
    const nl = newLayer('Gen ' + S.next, nc, it.x, it.y); S.layers.splice(S.layers.indexOf(L) + 1, 0, nl); S.active = nl.id;
  } else {
    const x0 = Math.min(L.x, it.x), y0 = Math.min(L.y, it.y), x1 = Math.max(L.x + L.c.width, it.x + it.w), y1 = Math.max(L.y + L.c.height, it.y + it.h);
    const nc = mk(x1 - x0, y1 - y0), c = cx(nc); c.drawImage(L.c, L.x - x0, L.y - y0);
    c.clearRect(it.x - x0, it.y - y0, it.w, it.h); c.drawImage(img, it.x - x0, it.y - y0);
    L.c = nc; L.x = x0; L.y = y0;
  }
  setGen(null); push('Gen vùng khuyết'); panels(); redraw(); toast('Đã áp dụng (Ctrl+Z để huỷ)');
}

/* ---------------- hiển thị ---------------- */
const V = $('#view');
let raf = 0, checker = null;
const redraw = () => { if (!raf) raf = requestAnimationFrame(render); };
function render() {
  raf = 0;
  const dpr = window.devicePixelRatio || 1, cw = V.clientWidth, ch = V.clientHeight;
  if (V.width !== Math.round(cw * dpr) || V.height !== Math.round(ch * dpr)) { V.width = Math.round(cw * dpr); V.height = Math.round(ch * dpr); }
  const c = V.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0);
  c.fillStyle = '#262626'; c.fillRect(0, 0, cw, ch);
  $('#empty').style.display = S.doc ? 'none' : 'flex';
  if (!S.doc) return;
  if (!checker) checker = checkerPattern();
  const z = S.z, ox = S.px, oy = S.py, w = W(), h = H();
  c.save(); c.beginPath(); c.rect(ox, oy, w * z, h * z); c.clip();
  c.fillStyle = checker; c.fillRect(ox, oy, w * z, h * z);
  c.imageSmoothingEnabled = z < 1; c.imageSmoothingQuality = 'high';
  for (const l of S.layers) if (l.vis) { c.globalAlpha = l.opacity; c.drawImage(l.c, ox + l.x * z, oy + l.y * z, l.c.width * z, l.c.height * z); }
  for (const r of S.regs) if (r.vis && r.hid) { if (!r.hidTint || r.hidTint.src !== r.hid) { const t = clone(r.hid), g = cx(t); g.globalCompositeOperation = 'source-in'; g.fillStyle = r.color; g.fillRect(0, 0, t.width, t.height); r.hidTint = t; t.src = r.hid; } c.globalAlpha = r.id === S.regActive ? .34 : .16; c.drawImage(r.hidTint, ox, oy, w * z, h * z); }
  c.globalAlpha = 1;
  if (S.genTint && $('#gshow').checked) c.drawImage(S.genTint, ox, oy, w * z, h * z);
  const segOn = S.seg && $('#segshow') && $('#segshow').checked;
  if (segOn) { const L0 = S.layers.find(l => l.id === S.seg.layer); c.globalAlpha = segFresh(L0) ? .9 : .35; c.drawImage(S.seg.view, ox, oy, w * z, h * z); }
  for (const r of S.regs) if (r.vis && r.tint) { c.globalAlpha = (r.id === S.regActive ? .62 : .4) * (segOn ? .35 : 1); c.drawImage(r.tint, ox, oy, w * z, h * z); }
  for (const r of S.regs) if (r.vis && r.force) { if (!r.forceTint || r.forceTint.src !== r.force) { const t = clone(r.force), g = cx(t); g.globalCompositeOperation = 'source-in'; g.fillStyle = r.color; g.fillRect(0, 0, t.width, t.height); r.forceTint = t; t.src = r.force; } c.globalAlpha = .75; c.drawImage(r.forceTint, ox, oy, w * z, h * z); }
  c.globalAlpha = 1;
  if (S.tmp) { c.globalAlpha = S.tmpInk ? .8 : .55; c.drawImage(S.tmp, ox, oy, w * z, h * z); c.globalAlpha = 1; }
  c.restore();
  c.strokeStyle = '#000'; c.lineWidth = 1; c.strokeRect(ox - .5, oy - .5, w * z + 1, h * z + 1);
  S.regs.forEach((r, i) => {   // số thứ tự vùng
    if (!r.vis || !r.box) return; const bx = ox + (r.box.x0 + r.box.x1) / 2 * z, by = oy + (r.box.y0 + r.box.y1) / 2 * z;
    c.beginPath(); c.arc(bx, by, 10, 0, 7); c.fillStyle = '#000c'; c.fill(); c.lineWidth = 2; c.strokeStyle = r.color; c.stroke();
    c.fillStyle = '#fff'; c.font = 'bold 12px system-ui'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(S.regs.length - i, bx, by + .5);
  });
  if (S.bin) {   // kiến lửa
    if (!S.edge || S.edge.t !== Math.max(1, Math.round(1 / z))) buildEdge();
    const e = S.edge, img = S.phase ? e.B : e.A;
    c.imageSmoothingEnabled = false;
    c.drawImage(img, ox + (S.selInfo.x0 + S.selOff.x - e.pad) * z, oy + (S.selInfo.y0 + S.selOff.y - e.pad) * z, img.width * z, img.height * z);
  }
  drawLive(c);
  const m = S.mouse;
  if (m && (S.tool === 'brush' || S.tool === 'genbrush' || S.tool === 'ink' || S.tool === 'hid' || S.tool === 'force') && !S.space) {
    const r = (S.tool === 'brush' ? S.o.brush : S.tool === 'ink' ? S.o.ink : S.tool === 'hid' ? S.o.hid : S.tool === 'force' ? S.o.force : S.o.genbrush) * z / 2;
    c.beginPath(); c.arc(ox + m.x * z, oy + m.y * z, Math.max(1, r), 0, 7); c.strokeStyle = '#fff'; c.lineWidth = 1; c.stroke();
    c.beginPath(); c.arc(ox + m.x * z, oy + m.y * z, Math.max(1, r) + 1, 0, 7); c.strokeStyle = '#000'; c.stroke();
  }
  $('#stz').textContent = Math.round(z * 100) + '%';
}
function drawLive(c) {
  const lv = S.live; if (!lv) return; const z = S.z, ox = S.px, oy = S.py;
  const path = () => {
    c.beginPath();
    if (lv.type === 'rect') c.rect(ox + lv.x0 * z, oy + lv.y0 * z, (lv.x1 - lv.x0) * z, (lv.y1 - lv.y0) * z);
    else { lv.pts.forEach((p, i) => i ? c.lineTo(ox + p.x * z, oy + p.y * z) : c.moveTo(ox + p.x * z, oy + p.y * z)); if (lv.type === 'poly' && S.mouse) c.lineTo(ox + S.mouse.x * z, oy + S.mouse.y * z); }
  };
  path(); c.lineWidth = 1; c.setLineDash([]); c.strokeStyle = '#000'; c.stroke();
  path(); c.setLineDash([5, 5]); c.lineDashOffset = S.phase * 5; c.strokeStyle = '#fff'; c.stroke(); c.setLineDash([]);
}
setInterval(() => { if (S.bin || S.live) { S.phase ^= 1; redraw(); } }, 300);

function panels() {
  const box = $('#layers'); box.innerHTML = '';
  [...S.layers].reverse().forEach(L => {
    const r = document.createElement('div'); r.className = 'lrow' + (L.id === S.active ? ' on' : '');
    const th = mk(34, 34), g = cx(th), k = Math.min(34 / L.c.width, 34 / L.c.height);
    g.drawImage(L.c, 0, 0, L.c.width * k, L.c.height * k);
    r.innerHTML = `<span class="eye ${L.vis ? '' : 'off'}">👁</span><span class="nm"></span><span class="ic" data-a="up" title="Lên">▲</span><span class="ic" data-a="dn" title="Xuống">▼</span><span class="ic" data-a="del" title="Xoá">✕</span>`;
    th.title = 'Ctrl+click: chọn pixel của layer'; r.insertBefore(th, r.querySelector('.nm'));
    r.querySelector('.nm').textContent = L.name;
    r.onclick = e => {
      const a = e.target.dataset && e.target.dataset.a;
      if (e.target.classList.contains('eye')) { L.vis = !L.vis; push('Ẩn/hiện layer'); panels(); redraw(); return; }
      if (a === 'up') return moveLayer(L, 1); if (a === 'dn') return moveLayer(L, -1); if (a === 'del') return delLayer(L);
      S.active = L.id; if (e.ctrlKey && e.target === th) selFromLayer(); panels(); redraw();
    };
    r.querySelector('.nm').ondblclick = () => { const n = prompt('Tên layer', L.name); if (n) { L.name = n; push('Đổi tên'); panels(); } };
    box.appendChild(r);
  });
  const L = actL(); if (L) { $('#lop').value = Math.round(L.opacity * 100); $('#lopv').textContent = Math.round(L.opacity * 100); }
  regPanel();
  docTitle();
}
function info() {
  docTitle(); stSave(); renderHist();
  $('#sthist').textContent = S.hist.length ? `Bước ${S.hi + 1}/${S.hist.length}: ${S.hist[S.hi].label}` : '';
  $('#stdoc').textContent = S.doc ? `${S.doc.w}×${S.doc.h}px · ${S.layers.length} layer` : '';
}

/* ---------------- công cụ ---------------- */
const TOOLS = [
  ['move', 'V', '✥', 'Move: kéo layer; kéo trong vùng chọn = tách ra layer (Alt = copy)'],
  ['rect', 'M', '▭', 'Khung chữ nhật'], ['lasso', 'L', '➰', 'Lasso tự do'], ['poly', 'P', '⬠', 'Lasso đa giác (click từng điểm, double-click hoặc Enter để đóng)'],
  ['brush', 'B', '🖌', 'Brush chọn vùng (tô lên phần cần tách)'], ['wand', 'W', '✨', 'Magic Wand (chọn theo màu)'],
  ['region', 'A', '◈', 'Auto Region: bấm vào một vùng, tự chọn theo cạnh'], null,
  ['ink', 'N', '✏', 'Vùng tách: vẽ như bút thường, mỗi lần vẽ = một vùng mới; tự dò asset khi bấm Gen'], ['hid', 'U', '▨', 'Vùng bù: tô hình đủ của phần bị che của vùng đang chọn (vd vai dưới tay); GPT vẽ đầy hình đó; Alt = tẩy'], ['force', 'F', '🖍', 'Tô chọn: ép vùng đang chọn ăn đúng phần này (ưu tiên cao nhất, dùng khi tool chia sai chỗ hai vùng chồng nhau); Alt = tẩy'], ['genbrush', 'G', '🎯', 'Brush vùng gen: tô vùng cần gen (Alt = xoá)'], null,
  ['hand', 'H', '✋', 'Kéo canvas (hoặc giữ Space)'], ['zoom', 'Z', '🔍', 'Zoom (Alt = thu nhỏ)'],
];
const HINT = {
  move: 'Kéo trong vùng chọn = tách ra layer mới (Alt = copy). Ngoài vùng chọn = dời layer. Ctrl+click = chọn layer dưới con trỏ. Phím mũi tên nhích 1px.',
  rect: 'Kéo khung. Shift = cộng, Alt = trừ.', lasso: 'Giữ chuột vẽ quanh vật. Shift = cộng, Alt = trừ.', poly: 'Click từng điểm; double-click / Enter đóng; Esc huỷ.',
  brush: 'Tô lên phần cần tách. Bật “Bám cạnh” để tự ôm sát mép vật.', wand: 'Bấm vào màu cần chọn.', region: 'Bấm vào một vùng: tự lan theo màu, dừng ở nét viền.',
  ink: 'Vẽ như bút thường: mỗi lần vẽ = MỘT vùng tách mới (màu + số riêng). Khoanh kín quanh phần cần tách hoặc tô lên nó; Shift+vẽ = thêm vào vùng đang chọn · Alt = tẩy. Tool tự dò asset (bỏ nền, ôm mép) khi bấm Gen.',
  hid: 'Chọn một vùng ở danh sách, tô HÌNH ĐỦ của phần nó bị che (vd vai kéo dài dưới thân, tay dưới áo). GPT sẽ vẽ đầy đúng hình tô đó cho phần này. Không tô thì tool tự đoán một dải sát mép che (đủ cho phần khuất nhỏ). Alt = tẩy.',
  force: 'Chọn một vùng ở danh sách, tô lên phần ảnh PHẢI thuộc vùng đó (vd ngón tay thuộc bàn tay chứ không thuộc ống nghiệm). Hạt giống này thắng mọi luật tự chia; tool tự chia lại ngay. Alt = tẩy.',
  genbrush: 'Tô vùng đỏ = chỗ GPT sẽ vẽ lại. Alt = xoá bớt.', hand: 'Kéo để dời canvas.', zoom: 'Click phóng to, Alt+click thu nhỏ.',
};
function buildTools() {
  const t = $('#tools');
  TOOLS.forEach(d => {
    if (!d) { t.appendChild(document.createElement('hr')); return; }
    const b = document.createElement('button'); b.dataset.t = d[0]; b.title = `${d[3]} (${d[1]})`; b.innerHTML = `${d[2]}<small>${d[1]}</small>`;
    b.onclick = () => setTool(d[0]); t.appendChild(b);
  });
}
function setTool(n) { S.tool = n; S.live = null; document.querySelectorAll('#tools button').forEach(b => b.classList.toggle('on', b.dataset.t === n)); optbar(); V.style.cursor = { move: 'default', hand: 'grab', zoom: 'zoom-in' }[n] || 'crosshair'; redraw(); }
function optbar() {
  const o = $('#optbar'), t = S.tool; let h = '';
  const selT = ['rect', 'lasso', 'poly', 'brush', 'wand', 'region'].includes(t);
  if (selT) h += `<span class="seg" id="modes">${[['new', '▢ Mới'], ['add', '＋ Cộng'], ['sub', '－ Trừ'], ['int', '∩ Giao']].map(([k, l]) => `<button data-m="${k}" class="${S.mode === k ? 'on' : ''}">${l}</button>`).join('')}</span>`;
  if (t === 'brush') h += `<label>Cỡ <input type="range" id="o_brush" min="2" max="300" value="${S.o.brush}"><b id="o_brushv">${S.o.brush}</b></label>`;
  if (t === 'ink') h += `<label>Cỡ <input type="range" id="o_ink" min="2" max="120" value="${S.o.ink}"><b id="o_inkv">${S.o.ink}</b></label><label><input type="checkbox" id="o_inke" ${S.o.inkErase ? 'checked' : ''}> Tẩy</label>`;
  if (t === 'force') h += `<label>Cỡ <input type="range" id="o_force" min="3" max="120" value="${S.o.force}"><b id="o_forcev">${S.o.force}</b></label>`;
  if (t === 'hid') h += `<label>Cỡ <input type="range" id="o_hid" min="4" max="200" value="${S.o.hid}"><b id="o_hidv">${S.o.hid}</b></label>`;
  if (t === 'genbrush') h += `<label>Cỡ <input type="range" id="o_gb" min="2" max="300" value="${S.o.genbrush}"><b id="o_gbv">${S.o.genbrush}</b></label>`;
  if (t === 'wand' || t === 'region') h += `<label>Dung sai <input type="range" id="o_tol" min="1" max="${t === 'wand' ? 100 : 60}" value="${S.o.tol}"><b id="o_tolv">${S.o.tol}</b></label>`;
  if (t === 'wand') h += `<label><input type="checkbox" id="o_contig" ${S.o.contig ? 'checked' : ''}> Liền kề</label>`;
  if (t === 'region') h += `<label><input type="checkbox" id="o_edge" ${S.o.edge ? 'checked' : ''}> Dừng ở nét viền</label>`;
  if (t === 'wand' || t === 'region') h += `<label>Lấy mẫu <select id="o_sample"><option value="layer" ${S.o.sample === 'layer' ? 'selected' : ''}>Layer đang chọn</option><option value="all" ${S.o.sample === 'all' ? 'selected' : ''}>Tất cả layer</option></select></label>`;
  if (['rect', 'lasso', 'poly', 'brush'].includes(t)) h += `<label title="Sau khi chọn thô, AI tự ôm sát mép vật (GrabCut)"><input type="checkbox" id="o_snap" ${S.o.snap ? 'checked' : ''}> Bám cạnh (AI)</label>`;
  h += `<span class="hint">${HINT[t] || ''}</span>`;
  o.innerHTML = h;
  o.querySelectorAll('#modes button').forEach(b => b.onclick = () => { S.mode = b.dataset.m; optbar(); });
  const bind = (id, k, num) => { const e = $('#' + id); if (!e) return; e.oninput = () => { S.o[k] = num ? +e.value : (e.type === 'checkbox' ? e.checked : e.value); const v = $('#' + id + 'v'); if (v) v.textContent = e.value; redraw(); }; };
  bind('o_brush', 'brush', 1); bind('o_gb', 'genbrush', 1); bind('o_tol', 'tol', 1); bind('o_contig', 'contig'); bind('o_edge', 'edge'); bind('o_sample', 'sample'); bind('o_snap', 'snap'); bind('o_ink', 'ink', 1); bind('o_hid', 'hid', 1); bind('o_force', 'force', 1); bind('o_inke', 'inkErase');
}

/* ---------------- chuột ---------------- */
const toDoc = e => { const r = V.getBoundingClientRect(); return { x: (e.clientX - r.left - S.px) / S.z, y: (e.clientY - r.top - S.py) / S.z }; };
let drag = null;
V.addEventListener('contextmenu', e => e.preventDefault());
V.addEventListener('pointerdown', e => {
  if (!S.doc || S.busy) return;
  try { V.setPointerCapture(e.pointerId); } catch (_) {}
  const p = toDoc(e), ix = Math.floor(p.x), iy = Math.floor(p.y);
  if (e.button === 1 || S.space || S.tool === 'hand') { drag = { type: 'pan', sx: e.clientX, sy: e.clientY, px: S.px, py: S.py }; V.style.cursor = 'grabbing'; return; }
  if (e.button === 2) { if (S.tool === 'poly') { S.live = null; redraw(); } return; }
  const mode = curMode(e);
  switch (S.tool) {
    case 'zoom': zoomAt(e, e.altKey ? 1 / 1.5 : 1.5); break;
    case 'move': {
      if (e.ctrlKey) { const l = layerAt(ix, iy); if (l) { S.active = l.id; panels(); redraw(); } break; }
      const L = actL(); if (!L) break;
      if (S.sel && inSel(ix, iy)) drag = { type: 'moveSel', pending: true, sx: p.x, sy: p.y, copy: e.altKey };   // tách ra khi bắt đầu kéo thật
      else drag = { type: 'moveLayer', sx: p.x, sy: p.y, L, x0: L.x, y0: L.y };
      break;
    }
    case 'rect': drag = { type: 'rect', x0: p.x, y0: p.y, mode }; S.live = { type: 'rect', x0: p.x, y0: p.y, x1: p.x, y1: p.y }; break;
    case 'lasso': drag = { type: 'lasso', mode }; S.live = { type: 'lasso', pts: [p] }; break;
    case 'poly': {
      if (!S.live) { S.live = { type: 'poly', pts: [p], mode }; }
      else { const f = S.live.pts[0]; if (S.live.pts.length > 2 && Math.hypot((f.x - p.x) * S.z, (f.y - p.y) * S.z) < 8) polyClose(); else S.live.pts.push(p); }
      redraw(); break;
    }
    case 'hid': {
      if (!regOf(S.regActive)) { toast('Chọn một vùng ở danh sách "Vùng tách" trước, rồi tô phần của nó bị che'); break; }
      S.tmp = mk(W(), H()); S.tmpInk = true; S.tmpColor = '#00e5ff';
      drag = { type: 'paint', hid: true, last: p, erase: e.altKey, size: S.o.hid, mode, gen: false, ink: false }; paint(p, p); break;
    }
    case 'force': {
      if (!regOf(S.regActive)) { toast('Chọn một vùng ở danh sách "Vùng tách" trước, rồi tô phần ảnh phải thuộc vùng đó'); break; }
      S.tmp = mk(W(), H()); S.tmpInk = true; S.tmpColor = '#ffffff';
      drag = { type: 'paint', force: true, last: p, erase: e.altKey, size: S.o.force, mode, gen: false, ink: false }; paint(p, p); break;
    }
    case 'brush': case 'genbrush': case 'ink': {
      const gen = S.tool === 'genbrush', ink = S.tool === 'ink', erase = (gen || ink) && (e.altKey || (ink && S.o.inkErase));
      const reg = ink && !erase && e.shiftKey && regOf(S.regActive), nextC = REG_COLORS[(S.regNext - 1) % REG_COLORS.length];
      S.tmp = mk(W(), H()); S.tmpInk = ink; S.tmpColor = ink ? (erase ? '#ffffff' : reg ? reg.color : nextC) : gen ? 'rgb(255,40,90)' : 'rgb(60,160,255)';
      drag = { type: 'paint', gen, ink, extend: !!reg, last: p, mode, erase, size: ink ? S.o.ink : gen ? S.o.genbrush : S.o.brush };
      paint(p, p); break;
    }
    case 'wand': { if (ix < 0 || iy < 0 || ix >= W() || iy >= H()) break; mergeSel(wand(ix, iy), mode, 'Magic Wand'); break; }
    case 'region': { if (ix < 0 || iy < 0 || ix >= W() || iy >= H()) break; autoRegion(ix, iy, mode); break; }
  }
});
function paint(a, b) {
  const g = cx(S.tmp), d = drag; g.strokeStyle = g.fillStyle = S.tmpColor; g.lineCap = g.lineJoin = 'round'; g.lineWidth = d.size;
  g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke(); g.beginPath(); g.arc(b.x, b.y, d.size / 2, 0, 7); g.fill(); redraw();
}
function polyClose() {
  const lv = S.live; if (!lv || lv.pts.length < 3) { S.live = null; redraw(); return; }
  const t = mk(W(), H()), g = cx(t); g.fillStyle = '#fff'; g.beginPath(); lv.pts.forEach((p, i) => i ? g.lineTo(p.x, p.y) : g.moveTo(p.x, p.y)); g.closePath(); g.fill();
  S.live = null; finishShape(t, lv.mode, 'Lasso đa giác');
}
V.addEventListener('pointermove', e => {
  if (!S.doc) return;
  const p = toDoc(e); S.mouse = p;
  $('#stpos').textContent = `x ${Math.floor(p.x)}  y ${Math.floor(p.y)}`;
  if (S.selInfo) $('#stsel').textContent = `Vùng chọn ${S.selInfo.x1 - S.selInfo.x0}×${S.selInfo.y1 - S.selInfo.y0}`; else $('#stsel').textContent = '';
  if (!drag) { if (S.tool === 'brush' || S.tool === 'genbrush' || S.tool === 'ink' || S.tool === 'hid' || S.tool === 'force' || (S.tool === 'poly' && S.live)) redraw(); return; }
  const d = drag;
  if (d.type === 'pan') { S.px = d.px + e.clientX - d.sx; S.py = d.py + e.clientY - d.sy; }
  else if (d.type === 'moveLayer' || d.type === 'moveSel') {
    if (d.pending) {
      if (Math.hypot(p.x - d.sx, p.y - d.sy) * S.z < 3) return;
      const nl = lift(d.copy); if (!nl) { drag = null; return; }
      d.pending = false; d.L = nl; d.x0 = nl.x; d.y0 = nl.y;
    }
    const dx = Math.round(p.x - d.sx), dy = Math.round(p.y - d.sy); d.L.x = d.x0 + dx; d.L.y = d.y0 + dy;
    if (d.type === 'moveSel') { S.selOff = { x: dx, y: dy }; d.dx = dx; d.dy = dy; }
  }
  else if (d.type === 'rect') { S.live.x1 = p.x; S.live.y1 = p.y; }
  else if (d.type === 'lasso') S.live.pts.push(p);
  else if (d.type === 'paint') { paint(d.last, p); d.last = p; return; }
  redraw();
});
V.addEventListener('pointerup', e => {
  const d = drag; drag = null; if (!d) return;
  V.style.cursor = { move: 'default', hand: 'grab', zoom: 'zoom-in' }[S.tool] || 'crosshair';
  if (d.type === 'moveLayer') { if (d.L.x !== d.x0 || d.L.y !== d.y0) push('Dời layer'); }
  else if (d.type === 'moveSel') {
    if (d.pending) return;
    if (d.dx || d.dy) { const t = mk(W(), H()); cx(t).drawImage(S.sel, d.dx, d.dy); S.sel = t; computeSel(); }
    push(d.copy ? 'Tách (copy) + dời' : 'Tách (cắt) + dời'); toast(d.copy ? 'Đã copy ra layer mới' : 'Đã tách ra layer mới; chỗ khuyết là vùng đỏ, bấm Gen để lấp');
  }
  else if (d.type === 'rect') {
    const lv = S.live; S.live = null; const t = mk(W(), H()), g = cx(t); g.fillStyle = '#fff';
    g.fillRect(Math.min(lv.x0, lv.x1), Math.min(lv.y0, lv.y1), Math.abs(lv.x1 - lv.x0), Math.abs(lv.y1 - lv.y0)); finishShape(t, d.mode, 'Khung chữ nhật');
  }
  else if (d.type === 'lasso') {
    const pts = S.live.pts; S.live = null;
    const t = mk(W(), H()), g = cx(t); g.fillStyle = '#fff'; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p.x, p.y) : g.moveTo(p.x, p.y)); g.closePath(); g.fill();
    finishShape(pts.length < 3 ? mk(W(), H()) : t, d.mode, 'Lasso');
  }
  else if (d.type === 'paint') {
    const t = S.tmp; S.tmp = null;
    S.tmpInk = false;
    if (d.force) { regForceStroke(t, d.erase); }
    else if (d.hid) { regHidStroke(t, d.erase); }
    else if (d.ink) { regFromStroke(t, d.erase, d.extend); }
    else if (d.gen) { genAdd(t, d.erase); push(d.erase ? 'Xoá bớt vùng gen' : 'Tô vùng gen'); redraw(); }
    else finishShape(t, d.mode, 'Brush chọn');
  }
  redraw();
});
V.addEventListener('dblclick', e => { if (S.tool === 'poly') polyClose(); });
function zoomAt(e, f) {
  const r = V.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top, nz = Math.min(32, Math.max(0.05, S.z * f));
  S.px = mx - (mx - S.px) * nz / S.z; S.py = my - (my - S.py) * nz / S.z; S.z = nz; redraw();
}
V.addEventListener('wheel', e => { if (!S.doc) return; e.preventDefault(); zoomAt(e, e.deltaY < 0 ? 1.12 : 1 / 1.12); }, { passive: false });

/* ---------------- phím ---------------- */
addEventListener('keydown', e => {
  if (/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;
  const k = e.key.toLowerCase(), ctl = e.ctrlKey || e.metaKey;
  if (k === ' ') { S.space = true; V.style.cursor = 'grab'; e.preventDefault(); return; }
  if (ctl) {
    if (k === 'z') { e.shiftKey ? redo() : undo(); e.preventDefault(); }
    else if (k === 'y') { redo(); e.preventDefault(); }
    else if (k === 'a') { if (S.doc) selectAll(); e.preventDefault(); }
    else if (k === 'd') { deselect(); e.preventDefault(); }
    else if (k === 'i' && e.shiftKey) { invertSel(); e.preventDefault(); }
    else if (k === 'j') { cutToLayer(!e.shiftKey); e.preventDefault(); }
    else if (k === 's') { e.preventDefault(); (e.shiftKey ? saveAs() : saveDoc()).catch(er => toast('Lỗi lưu: ' + er.message)); }
    else if (k === 'o') { $('#file').click(); e.preventDefault(); }
    else if (k === 'n' && e.altKey) { blankDialog(); e.preventDefault(); }
    else if (k === 'v' && e.shiftKey) { pasteNewDoc(); e.preventDefault(); }
    else if (k === 'e' && e.shiftKey) { exportPsd(); e.preventDefault(); }
    else if (k === '0') { if (S.doc) { fit(); redraw(); } e.preventDefault(); }
    else if (k === '1') { S.z = 1; redraw(); e.preventDefault(); }
    return;
  }
  if (k === 'enter') { if (S.tool === 'poly') polyClose(); return; }
  if (k === 'escape') { S.live = null; S.tmp = null; S.tmpInk = false; drag = null; redraw(); return; }
  if (k === '[') { S.o.brush = Math.max(2, S.o.brush - 4); S.o.genbrush = Math.max(2, S.o.genbrush - 4); S.o.ink = Math.max(1, S.o.ink - 2); optbar(); redraw(); return; }
  if (k === ']') { S.o.brush += 4; S.o.genbrush += 4; S.o.ink += 2; optbar(); redraw(); return; }
  if (k.startsWith('arrow') && S.tool === 'move' && actL()) {
    const L = actL(), n = e.shiftKey ? 10 : 1; L.x += k === 'arrowright' ? n : k === 'arrowleft' ? -n : 0; L.y += k === 'arrowdown' ? n : k === 'arrowup' ? -n : 0;
    push('Nhích layer'); redraw(); e.preventDefault(); return;
  }
  const t = TOOLS.find(d => d && d[1].toLowerCase() === k); if (t) setTool(t[0]);
});
addEventListener('keyup', e => { if (e.key === ' ') { S.space = false; setTool(S.tool); } });
addEventListener('resize', redraw);

/* ---------------- menu ---------------- */
const px = (msg, def) => { const v = prompt(msg, def); return v === null ? null : Math.max(0, +v || 0); };
const MENUS = {
  File: [['Doc trống…', 'Ctrl+Alt+N', blankDialog], ['Doc mới từ ảnh…', '', newDocFromImage], ['Doc mới từ clipboard (dán)', 'Ctrl+Shift+V', pasteNewDoc], ['Mở ảnh (thêm layer)…', 'Ctrl+O', () => $('#file').click()], ['Phiên làm việc đã lưu… (mở / xoá)', '', () => toggleDocs(true)], null,
    ['Lưu', 'Ctrl+S', () => saveDoc().catch(er => toast('Lỗi lưu: ' + er.message))], ['Lưu thành…', 'Ctrl+Shift+S', () => saveAs().catch(er => toast('Lỗi: ' + er.message))],
    ['Tự lưu mỗi 15 giây: bật / tắt', '', () => { S.o.autosave = !S.o.autosave; localStorage.setItem('as_autosave', S.o.autosave ? '1' : '0'); toast('Tự lưu: ' + (S.o.autosave ? 'BẬT' : 'TẮT')); }], null,
    ['Xuất PSD + PNG từng layer', 'Ctrl+Shift+E', exportPsd]],
  Edit: [['Hoàn tác', 'Ctrl+Z', undo], ['Làm lại', 'Ctrl+Shift+Z', redo]],
  Select: [['Tất cả', 'Ctrl+A', () => S.doc && selectAll()], ['Bỏ chọn', 'Ctrl+D', deselect], ['Đảo vùng chọn', 'Ctrl+Shift+I', invertSel], null,
    ['Mở rộng…', '', () => { const r = px('Mở rộng bao nhiêu px?', 4); if (r) selOp('grow', r); }],
    ['Thu hẹp…', '', () => { const r = px('Thu hẹp bao nhiêu px?', 2); if (r) selOp('shrink', r); }],
    ['Làm mượt…', '', () => { const r = px('Làm mượt (px)', 4); if (r) selOp('smooth', r); }],
    ['Feather (mép mềm)…', '', () => { const r = px('Feather (px)', 4); if (r) selOp('feather', r); }], null,
    ['Tinh chỉnh mép bằng AI (GrabCut)', '', async () => { if (!S.sel) return toast('Chưa có vùng chọn'); try { const t = await grabcutOf(S.sel); mergeSel(t, 'new', 'GrabCut'); } catch (er) { toast('Lỗi: ' + er.message); } }],
    ['Tách các vùng (✏) ra layer + gen lấp', '', splitGen],
    ['Chọn pixel của layer đang chọn', '', selFromLayer], ['Vùng chọn → vùng gen', '', () => S.sel ? (genAdd(S.sel), push('Vùng chọn → vùng gen')) : toast('Chưa có vùng chọn')]],
  Layer: [['Xoá nền tự động (layer đang chọn)', '', () => removeBg()], null, ['Layer mới', '', addEmpty], ['Nhân đôi', '', dupLayer], ['Xoá layer', '', () => actL() && delLayer(actL())], null,
    ['Tách vùng chọn ra layer (cắt, để lại chỗ khuyết)', 'Ctrl+Shift+J', () => cutToLayer(false)], ['Tách vùng chọn ra layer (copy)', 'Ctrl+J', () => cutToLayer(true)]],
  View: [['Hiện / ẩn History', '', () => foldPanel('#histPanel', '#histTab', !$('#histPanel').classList.contains('folded'), 'as_histFold')], null, ['Vừa khung', 'Ctrl+0', () => { if (S.doc) { fit(); redraw(); } }], ['100%', 'Ctrl+1', () => { S.z = 1; redraw(); }]],
};
function buildMenus() {
  const host = $('#menus');
  for (const [name, items] of Object.entries(MENUS)) {
    const m = document.createElement('div'); m.className = 'menu'; m.innerHTML = `<b>${name}</b><div class="drop"></div>`;
    const dr = m.querySelector('.drop');
    items.forEach(it => { if (!it) { dr.appendChild(document.createElement('hr')); return; } const d = document.createElement('div'); d.innerHTML = `<span>${it[0]}</span><i>${it[1]}</i>`; d.onclick = () => { m.classList.remove('open'); it[2](); }; dr.appendChild(d); });
    m.querySelector('b').onclick = () => { const o = m.classList.contains('open'); document.querySelectorAll('.menu.open').forEach(x => x.classList.remove('open')); if (!o) m.classList.add('open'); };
    host.appendChild(m);
  }
  addEventListener('pointerdown', e => { if (!e.target.closest('.menu')) document.querySelectorAll('.menu.open').forEach(x => x.classList.remove('open')); });
}

/* ---------------- file vào ---------------- */
async function fileIn(f) { if (!f || !f.type.startsWith('image/')) return toast('Không phải file ảnh'); const u = URL.createObjectURL(f); try { await openImage(u, f.name); } finally { URL.revokeObjectURL(u); } }
$('#file').onchange = e => { fileIn(e.target.files[0]); e.target.value = ''; };
$('#emptyopen').onclick = () => $('#file').click();
$('#emptyblank').onclick = blankDialog; $('#emptypaste').onclick = pasteNewDoc; $('#lbg').onclick = () => removeBg();
const stage = $('#stage');
addEventListener('dragover', e => { e.preventDefault(); $('#drop').style.display = 'flex'; });
addEventListener('dragleave', e => { if (!e.relatedTarget) $('#drop').style.display = 'none'; });
addEventListener('drop', e => { e.preventDefault(); $('#drop').style.display = 'none'; fileIn(e.dataTransfer.files[0]); });
addEventListener('paste', e => { for (const it of e.clipboardData.items) if (it.type.startsWith('image/')) { if (S.pasteNew) { S.pasteNew = false; S.newDoc = true; } fileIn(it.getAsFile()); break; } });
$('#modal').onclick = e => { if (e.target.id === 'modal') e.target.style.display = 'none'; };

/* ---------------- panel phải ---------------- */
$('#lnew').onclick = () => S.doc && addEmpty(); $('#ldup').onclick = dupLayer;
$('#lcut').onclick = () => cutToLayer(false); $('#lcopy').onclick = () => cutToLayer(true);
$('#lop').oninput = e => { const L = actL(); if (!L) return; L.opacity = e.target.value / 100; $('#lopv').textContent = e.target.value; redraw(); };
$('#lop').onchange = () => push('Opacity');
$('#gshow').onchange = redraw;
$('#docbtn').onclick = e => { e.stopPropagation(); toggleDocs(); };
addEventListener('pointerdown', e => { if (!e.target.closest('#docdrop') && !e.target.closest('#docbtn')) toggleDocs(false); });
$('#histFold').onclick = () => foldPanel('#histPanel', '#histTab', true, 'as_histFold'); $('#histTab').onclick = () => foldPanel('#histPanel', '#histTab', false, 'as_histFold');
foldPanel('#histPanel', '#histTab', localStorage.getItem('as_histFold') === '1', 'as_histFold');
$('#file').addEventListener('cancel', () => { S.newDoc = false; });
setInterval(() => {   // tự lưu tiến trình mỗi 15 giây (doc = một phiên làm việc, mở lại từ danh sách File)
  if (!S.doc || S.busy || drag || !S.o.autosave) return;
  if (S.dirty) saveDoc(true).catch(() => {});
}, 15000);
addEventListener('beforeunload', e => { if (S.dirty && S.doc) { e.preventDefault(); e.returnValue = ''; } });
$('#qabtn').onclick = () => runQA(false);
$('#segbtn').onclick = () => runSegment(false);
$('#segshow').onchange = () => redraw();
$('#gbtn').onclick = gen;
document.querySelectorAll('input[name=gmode]').forEach(r => r.onchange = () => { S.o.genMode = r.value; genUI(); });
$('#g2sel').onclick = () => S.sel ? (genAdd(S.sel), push('Vùng chọn → vùng gen')) : toast('Chưa có vùng chọn');
$('#rclr').onclick = () => { if (S.regs.length) { S.regs = []; S.seg = null; S.regActive = null; push('Xoá hết vùng tách'); panels(); redraw(); } };
$('#gclr').onclick = () => { if (S.gen) { setGen(null); push('Xoá vùng gen'); } };

/* ---------------- khởi động ---------------- */
buildMenus(); buildTools(); setTool('move'); info(); genUI();
fetch('/api/asset/info').then(r => r.json()).then(j => { const e = $('#codexst'); e.textContent = j.gen === 'lama' ? 'Tạo ảnh: chỉ có LaMa, lấp phần khuất nhỏ' : j.codex ? `Tạo ảnh (${j.gen}): sẵn sàng` : 'Tạo ảnh: chưa có công cụ'; e.className = j.codex ? 'ok' : 'bad'; }).catch(() => {});
window.AS = { runSegment, segFresh, regForceStroke, runQA, moveReg, regHidStroke, removeBg, createBlank, docList, deleteDoc, closeDoc, toggleDocs, renderHist, saveAs, uniqueName, splitGen, genUI, regFromStroke, regOf, S, mk, cx, clone, openImage, autoRegion, wand, lift, cutToLayer, mergeSel, setTool, saveDoc, exportPsd, loadDoc, undo, redo, selOp, genAdd, applyPatch, grabcutOf, render, push, panels, fit };
const m = location.search.match(/[?&]doc=([^&]+)/); if (m) loadDoc(decodeURIComponent(m[1])).catch(e => toast('Không mở được: ' + e.message));
else if (!/[?&]selftest/.test(location.search)) {   // vào trang: tự mở lại phiên làm việc gần nhất (như Spine Live)
  api('/docs').then(r => { const last = localStorage.getItem('as_last'), d = r.docs.find(x => x.name === last) || r.docs[0]; if (d && !S.doc) return loadDoc(d.name); }).catch(() => {});
}
if (/[?&]selftest/.test(location.search)) { const s = document.createElement('script'); s.src = '/asset/selftest.js'; document.body.appendChild(s); }
redraw();
})();

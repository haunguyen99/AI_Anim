/* Tự kiểm (?selftest): dựng ảnh giả, chạy Auto Region → tách → gen mask → lưu → xuất PSD; kết quả ghi vào #testout */
(async () => {
  const out = []; const ok = (n, v, x = '') => out.push((v ? 'PASS ' : 'FAIL ') + n + ' ' + x);
  try {
    const A = window.AS, S = A.S;
    const c = A.mk(640, 480), g = A.cx(c);
    g.fillStyle = '#e8dcc0'; g.fillRect(0, 0, 640, 480);
    g.fillStyle = '#c84040'; g.beginPath(); g.arc(200, 240, 100, 0, 7); g.fill(); g.lineWidth = 5; g.strokeStyle = '#141414'; g.stroke();
    g.fillStyle = '#3c78c8'; g.beginPath(); g.arc(470, 240, 80, 0, 7); g.fill(); g.stroke();
    await A.openImage(c.toDataURL(), 'selftest');
    ok('doc', S.doc && S.doc.w === 640 && S.layers.length === 1);
    A.setTool('region'); S.o.tol = 14;
    await A.autoRegion(200, 240, 'new');
    ok('region sel', !!S.selInfo, JSON.stringify(S.selInfo));
    const w = S.selInfo.x1 - S.selInfo.x0; ok('region size ~200', w > 190 && w < 215, w);
    A.setTool('wand'); S.o.tol = 20;
    A.mergeSel(A.wand(470, 240), 'new', 'wand'); ok('wand', S.selInfo && S.selInfo.x1 - S.selInfo.x0 > 130);
    await A.autoRegion(200, 240, 'new');
    A.cutToLayer(false);
    ok('layers 2', S.layers.length === 2, S.layers.map(l => l.name).join(','));
    ok('gen mask', !!S.gen);
    const hole = A.cx(S.layers[0].c).getImageData(200, 240, 1, 1).data[3]; ok('hole alpha 0', hole === 0, hole);
    A.undo(); ok('undo', S.layers.length === 1 && !S.gen);
    A.redo(); ok('redo', S.layers.length === 2 && !!S.gen);
    A.selOp('grow', 6); ok('grow', true);
    await A.saveDoc(true); ok('save', true);
    const r = await fetch('/api/asset/export', { method: 'POST', body: JSON.stringify({ name: 'selftest', w: 640, h: 480, layers: S.layers.map(l => ({ id: l.id, name: l.name, x: l.x, y: l.y, vis: l.vis, opacity: l.opacity, png: l.c.toDataURL() })) }) }).then(r => r.json());
    ok('psd', !!r.psd, r.psd || r.error);
    // --- thao tác chuột thật: lasso quanh hình xanh, rồi Move kéo ra ---
    A.undo(); A.undo(); A.undo();   // về 1 layer, không chọn
    const V = document.getElementById('view'), r0 = V.getBoundingClientRect();
    const ev = (t, x, y, o = {}) => V.dispatchEvent(new PointerEvent(t, Object.assign({ bubbles: true, pointerId: 1, button: 0, clientX: r0.left + S.px + x * S.z, clientY: r0.top + S.py + y * S.z }, o)));
    A.setTool('lasso'); ev('pointerdown', 370, 140);
    for (const [x, y] of [[570, 140], [570, 340], [370, 340]]) ev('pointermove', x, y);
    ev('pointerup', 370, 340);
    ok('lasso sel', !!S.selInfo && S.selInfo.x1 - S.selInfo.x0 > 190, JSON.stringify(S.selInfo));
    A.setTool('move'); ev('pointerdown', 470, 240); ev('pointermove', 472, 241);
    ok('click nhẹ chưa tách', S.layers.length === 1);
    ev('pointermove', 520, 300); ev('pointermove', 560, 330); ev('pointerup', 560, 330);
    ok('move tách layer', S.layers.length === 2 && S.layers[1].x > 400, S.layers.map(l => l.name + '@' + l.x + ',' + l.y).join(' '));
    ok('sel dời theo', S.selInfo && S.selInfo.x0 > 450, JSON.stringify(S.selInfo));
    ok('vùng gen có', !!S.gen);
    A.setTool('genbrush'); ev('pointerdown', 100, 100); ev('pointermove', 140, 120); ev('pointerup', 140, 120);
    ok('gen brush', !!S.gen);
    A.setTool('poly'); ev('pointerdown', 50, 50); ev('pointerdown', 120, 50); ev('pointerdown', 120, 120); V.dispatchEvent(new MouseEvent('dblclick', { bubbles: true }));
    ok('poly sel', !!S.selInfo && S.selInfo.x1 - S.selInfo.x0 >= 65, JSON.stringify(S.selInfo));
    // --- tách kiểu PSD: vùng (z-order) + dò asset khi Gen + Thân còn lại + bù phần khuất từng phần + tự kiểm (server ASSET_FAKE_CODEX=1) ---
    S.doc = null; S.hist = []; S.hi = -1; S.regs = [];
    const c2 = A.mk(800, 560), g2 = A.cx(c2); g2.fillStyle = '#e8dcc0'; g2.fillRect(0, 0, 800, 560);
    g2.fillStyle = '#3c78c8'; g2.fillRect(100, 150, 300, 150);      // "thân" xanh dương (đi dưới tay)
    g2.fillStyle = '#c84040'; g2.fillRect(250, 100, 200, 250);      // "tay" đỏ đè lên thân
    g2.fillStyle = '#3ca050'; g2.beginPath(); g2.arc(710, 470, 55, 0, 7); g2.fill();   // tròn xanh lá, rời xa
    g2.fillStyle = '#e0b020'; g2.fillRect(480, 30, 70, 60);         // khối vàng KHÔNG khoanh => "Thân còn lại"
    await A.openImage(c2.toDataURL(), 'selftest_reg');
    const V2 = document.getElementById('view'), q0 = V2.getBoundingClientRect();
    const ev2 = (t, x, y, o = {}) => V2.dispatchEvent(new PointerEvent(t, Object.assign({ bubbles: true, pointerId: 1, button: 0, clientX: q0.left + S.px + x * S.z, clientY: q0.top + S.py + y * S.z }, o)));
    const stroke = async pts => { ev2('pointerdown', pts[0][0], pts[0][1]); pts.slice(1).forEach(([x, y]) => ev2('pointermove', x, y)); ev2('pointerup', pts[pts.length - 1][0], pts[pts.length - 1][1]); await new Promise(r => setTimeout(r, 120)); };
    const ring = (cx0, cy0, rad) => Array.from({ length: 41 }, (_, i) => [cx0 + rad * Math.cos(i / 40 * 6.2832), cy0 + rad * Math.sin(i / 40 * 6.2832)]);
    A.setTool('ink'); S.o.ink = 16;
    const f0 = window.fetch; let segN = 0, cpN = 0, smN = 0; window.fetch = (u, o) => { if (String(u).includes('/seg')) segN++; if (String(u).includes('/segment')) smN++; if (String(u).includes('/complete')) cpN++; return f0(u, o); };
    await stroke([[85, 135], [300, 135], [300, 315], [85, 315], [85, 135]]);   // 1: thân (khoanh quanh khối xanh dương, lấn ra nền và sang tay)
    await stroke([[240, 90], [460, 90], [460, 360], [240, 360], [240, 90]]);   // 2: tay (vẽ sau = ở trước)
    await stroke(ring(710, 470, 80));                                          // 3: tròn xanh lá
    ok('vẽ xong KHÔNG gọi dò asset (chỉ dò khi Gen)', segN === 0 && S.regs.length === 3, 'seg=' + segN + ' regs=' + S.regs.length);
    const [r1, r2, r3] = S.regs, al = (r, x, y) => A.cx(r.mask).getImageData(x, y, 1, 1).data[3];
    ok('nét giữ nguyên như đã vẽ (ruột vòng khoanh chưa tô)', al(r1, 180, 230) === 0 && al(r1, 180, 135) > 200, 'ruột=' + al(r1, 180, 230));
    A.moveReg(r1.id, 1); ok('▲ đưa vùng 1 lên trước vùng 2', S.regs[1].id === r1.id && S.regs[0].id === r2.id, S.regs.map(r => r.name).join(',')); A.moveReg(r1.id, -1); ok('▼ đưa lại ra sau', S.regs[0].id === r1.id);
    // Vùng bù: tô phần thân bị tay che kéo dài sang phải (x 330..380) — cần bù xa hơn mức tự động
    S.regActive = r1.id; A.setTool('hid'); S.o.hid = 20; await stroke([[262, 220], [385, 220]]); A.setTool('ink');
    ok('Vùng bù lưu vào vùng đang chọn', !!S.regs[0].hid, 'hid=' + !!S.regs[0].hid);
    S.regs[0].note = 'thân áo xanh'; A.undo(); A.redo();
    document.getElementById('gbg').checked = true;
    {   // ① phân vùng + xem trước, sửa bằng Tô chọn (F), chia lại ngay
      const sg = await A.runSegment(false);
      ok('① phân vùng có kết quả + xem trước', !!sg && sg.n === 3 && A.segFresh(S.layers[0]) && !!sg.view, sg && ('n=' + sg.n + ' rest=' + sg.rest_px));
      const lb = (x, y) => S.seg.lab[y * S.doc.w + x];
      ok('MobileSAM có tham gia phân vùng (điểm khớp vòng)', sg.info.some(x => x.sam != null && x.sam > 0), JSON.stringify(sg.info.map(x => x.sam)));
      ok('chỗ chỉ một vòng thuộc đúng vòng đó (thân xanh dương)', lb(150, 200) === 1 && lb(350, 200) === 2, lb(150, 200) + ',' + lb(350, 200));
      ok('khối vàng không khoanh = Thân còn lại (nhãn 4)', lb(510, 60) === 4, lb(510, 60));
      ok('nền ngoài asset = 0', lb(20, 20) === 0, lb(20, 20));
      ok('bảng phân vùng liệt kê đủ phần', document.querySelectorAll('#segbox .segrow').length === 4, document.querySelectorAll('#segbox .segrow').length);
      const fresh0 = A.segFresh(S.layers[0]); S.layers[0].c = A.clone(S.layers[0].c); ok('đổi ảnh gốc thì xem trước thành cũ', fresh0 && !A.segFresh(S.layers[0]));
      await A.runSegment(false);
      // Tô chọn: ép dải x 255..285 (trong tay đỏ) về vùng 1
      S.regActive = S.regs[0].id; A.setTool('force'); S.o.force = 12; await stroke([[262, 330], [280, 330]]); A.setTool('ink');
      for (let i = 0; i < 40 && !S.seg.lab[330 * S.doc.w + 270]; i++) await new Promise(r => setTimeout(r, 100));
      await new Promise(r => setTimeout(r, 600));
      ok('Tô chọn lưu hạt giống vào vùng', !!S.regs[0].force);
      ok('Tô chọn ép pixel về vùng 1 và chia lại ngay', S.seg.lab[330 * S.doc.w + 270] === 1, 'nhãn=' + S.seg.lab[330 * S.doc.w + 270]);
      A.undo();
    }
    S.o.genMode = 'split'; A.genUI(); document.getElementById('gdo').checked = true; document.getElementById('gbg').checked = true; document.getElementById('gcm').value = 'hole';
    const nL0 = S.layers.length;
    await A.splitGen();
    for (let i = 0; i < 80 && S.job; i++) await new Promise(r => setTimeout(r, 500));
    window.fetch = f0;
    ok('phân vùng chạy khi Gen', smN >= 1, 'segment=' + smN);
    {   // chế độ "Vẽ cả vật": API trực tiếp, model giả vẽ thêm một dải quanh phần nhìn thấy
      const cc = A.mk(300, 220), g3 = A.cx(cc); g3.fillStyle = '#e8dcc0'; g3.fillRect(0, 0, 300, 220); g3.fillStyle = '#3c78c8'; g3.fillRect(60, 60, 120, 100); g3.fillStyle = '#c84040'; g3.fillRect(140, 40, 90, 140);
      const vis = A.mk(300, 220), occ = A.mk(300, 220); A.cx(vis).fillStyle = '#fff'; A.cx(vis).fillRect(60, 60, 80, 100); A.cx(occ).fillStyle = '#fff'; A.cx(occ).fillRect(140, 40, 90, 140);
      const rg = await fetch('/api/asset/complete', { method: 'POST', body: JSON.stringify({ mode: 'object', name: 'selftest_obj', image: cc.toDataURL(), prompt: '', parts: [{ name: 'thân', vis: vis.toDataURL(), occ: occ.toDataURL(), occ_names: ['tay'] }] }) }).then(r => r.json());
      let jr = null; for (let i = 0; i < 60; i++) { jr = await fetch('/api/asset/job?id=' + rg.job).then(r => r.json()); if (jr.status !== 'run') break; await new Promise(r => setTimeout(r, 500)); }
      const it = jr && jr.results && jr.results[0];
      ok('chế độ Vẽ cả vật: có kết quả bù', !!(it && it.png), jr && JSON.stringify(jr.results).slice(0, 200));
      ok('Vẽ cả vật: phần bù mọc ra dưới phần che (rộng hơn phần nhìn thấy 80 px)', it && it.png && it.w > 90 && it.x <= 60, it && (it.w + 'x' + it.h + '@' + it.x));
    }
    const lname = l => l.name, byName = n => S.layers.find(l => l.name === n);
    ok('ảnh gốc giữ nguyên + ẩn', S.layers[0].vis === false && /Ảnh gốc/.test(S.layers[0].name) && A.cx(S.layers[0].c).getImageData(300, 200, 1, 1).data[0] > 150, S.layers.map(lname).join(' | '));
    ok('có layer "Thân còn lại" (khối vàng không khoanh) ở sau cùng', byName('Thân còn lại') && S.layers.indexOf(byName('Thân còn lại')) === 1, S.layers.map(lname).join(' | '));
    ok('4 phần + gốc = 5 layer, thứ tự sau → trước', S.layers.length === 5 && S.layers.map(lname).slice(2).join(',') === 'Vùng 1,Vùng 2,Vùng 3', S.layers.map(lname).join(' | '));
    ok('gọi bù phần khuất đúng 1 lần (job)', cpN === 1, 'complete=' + cpN);
    const body = byName('Vùng 1'), arm = byName('Vùng 2'), circ = byName('Vùng 3'), pxl = (L, x, y) => A.cx(L.c).getImageData(x - L.x, y - L.y, 1, 1).data;
    ok('thân được vẽ đủ hình theo Vùng bù: phần dưới tay có pixel (270,220)', body && pxl(body, 270, 220)[3] > 200, body && (body.x + ',' + body.y + ' ' + body.c.width + 'x' + body.c.height));
    ok('thân kéo dài theo Vùng bù (x=375)', body && body.x + body.c.width > 372 && pxl(body, 375, 220)[3] > 200, body && ('phải=' + (body.x + body.c.width)));
    ok('pixel nhìn thấy của thân giữ nguyên 100 % (x=150 vẫn xanh dương)', body && pxl(body, 150, 200)[2] > 150 && pxl(body, 150, 200)[0] < 90, body && Array.from(pxl(body, 150, 200)).join(','));
    ok('tay (phần trước nhất) không bị gen: kích thước = phần nhìn thấy', arm && arm.c.width <= 205 && arm.c.height <= 255, arm && (arm.c.width + 'x' + arm.c.height));
    ok('tròn rời không bị gen', circ && circ.c.width <= 145, circ && circ.c.width);
    ok('vùng đã dùng hết', S.regs.length === 0);
    const qa = document.getElementById('qabox').textContent; ok('bảng Kiểm tra anim có kết quả', /Ghép lại so với ảnh gốc/.test(qa), qa.slice(0, 90));
    ok('ghép lại ≈ ảnh gốc (thiếu < 1 % bóng)', /thiếu 0(\.\d+)?%|thiếu [01](\.\d+)?%/.test(qa) && !/thiếu [2-9]/.test(qa), qa.slice(0, 70));
    await A.runQA(true); const qa2 = document.getElementById('qabox').textContent; ok('QA liệt kê từng phần', /Vùng 1/.test(qa2) && /Vùng 2/.test(qa2), qa2.slice(0, 160));
    A.undo(); A.undo(); ok('undo các bước bù', true);
    // --- xoá nền không lẹm + doc trống + dán ---
    await A.createBlank(300, 200, null, 'selftest_blank'); ok('doc trống trong suốt', S.doc.w === 300 && S.doc.h === 200 && S.layers.length === 1 && A.cx(S.layers[0].c).getImageData(5, 5, 1, 1).data[3] === 0, S.doc.name);
    await A.createBlank(100, 80, '#ffffff', 'selftest_blank'); ok('doc trống nền trắng', S.doc.w === 100 && A.cx(S.layers[0].c).getImageData(5, 5, 1, 1).data[0] === 255 && S.doc.name !== 'selftest_blank', S.doc.name);
    {   // dán ảnh thành doc mới (giả lập sự kiện paste)
      const pc = A.mk(120, 90); A.cx(pc).fillStyle = '#4080c0'; A.cx(pc).fillRect(0, 0, 120, 90);
      const blob = await new Promise(r => pc.toBlob(r)), dt = new DataTransfer(); dt.items.add(new File([blob], 'x.png', { type: 'image/png' }));
      const before = S.doc.name; S.pasteNew = true; window.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt }));
      for (let i = 0; i < 40 && S.doc.name === before; i++) await new Promise(r => setTimeout(r, 100));
      ok('dán ảnh thành doc mới', S.doc.name !== before && S.doc.w === 120 && S.doc.h === 90 && S.layers.length === 1, S.doc.name + ' ' + S.doc.w + 'x' + S.doc.h);
      dt.items.clear(); dt.items.add(new File([blob], 'y.png', { type: 'image/png' })); const n1 = S.layers.length;
      window.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt })); for (let i = 0; i < 40 && S.layers.length === n1; i++) await new Promise(r => setTimeout(r, 100));
      ok('Ctrl+V khi đã có doc = thêm layer', S.layers.length === n1 + 1, 'layers=' + S.layers.length);
    }
    {   // xoá nền: nền beige + hình tròn viền mịn (canvas tự khử răng cưa)
      const bc = A.mk(400, 300), bg = A.cx(bc); bg.fillStyle = '#e8dcc0'; bg.fillRect(0, 0, 400, 300);
      bg.fillStyle = '#c84040'; bg.beginPath(); bg.arc(200, 150, 90.5, 0, 7); bg.fill(); bg.lineWidth = 4; bg.strokeStyle = '#782020'; bg.stroke();
      S.doc = null; await A.openImage(bc.toDataURL(), 'selftest_bg');
      const ok1 = await A.removeBg(S.layers[0], true); ok('xoá nền chạy', ok1 === true);
      const d = A.cx(S.layers[0].c).getImageData(0, 0, 400, 300).data; let area = 0, outside = 0, hole = 0;
      for (let y = 0; y < 300; y++) for (let x = 0; x < 400; x++) { const a = d[(y * 400 + x) * 4 + 3], r = Math.hypot(x - 200, y - 150); area += a / 255; if (r > 96 && a > 8) outside++; if (r < 86 && a < 250) hole++; }
      const ideal = Math.PI * 92.5 * 92.5; ok('xoá sạch nền ngoài, không để viền', outside === 0, 'outside=' + outside);
      ok('không lẹm vào asset (không lỗ, diện tích đúng ±3%)', hole === 0 && Math.abs(area - ideal) / ideal < 0.03, 'hole=' + hole + ' area=' + Math.round(area) + ' ideal=' + Math.round(ideal));
      const e = A.cx(S.layers[0].c).getImageData(200 + 92, 150, 1, 1).data; ok('mép giữ màu asset (không ám màu nền)', e[3] === 0 || e[0] < 200 || e[2] < 150, Array.from(e).join(','));
      A.undo(); ok('Ctrl+Z huỷ xoá nền', A.cx(S.layers[0].c).getImageData(5, 5, 1, 1).data[3] === 255);
    }
    // --- lưu tiến trình / danh sách phiên làm việc / History ---
    await A.saveDoc(true); ok('lưu xong thì hết dirty', S.dirty === false);
    S.layers[0].opacity = .5; A.push('Opacity 50'); ok('sửa thì dirty', S.dirty === true);
    const hr = document.querySelectorAll('#histList .hrow'); ok('panel History đủ dòng', hr.length === S.hist.length, hr.length + '/' + S.hist.length);
    document.querySelectorAll('#histList .hrow')[0].click(); ok('bấm dòng History = nhảy tới bước đó', S.hi === 0, 'hi=' + S.hi);
    const nm = await A.uniqueName(S.doc.name); ok('tên doc không trùng', nm !== S.doc.name, nm);
    const cur = S.doc.name;
    await A.saveDoc(true);
    await fetch('/api/asset/save', { method: 'POST', body: JSON.stringify({ name: 'selftest_del', w: 8, h: 8, layers: [{ id: 'L1', name: 'x', x: 0, y: 0, vis: true, opacity: 1, png: A.mk(8, 8).toDataURL() }], next: 2, active: 'L1' }) });
    A.toggleDocs(true); await A.docList();
    const rows = document.querySelectorAll('#docdrop .drow'); ok('danh sách phiên làm việc mở ra, có doc hiện tại + doc thử', rows.length >= 2 && [...rows].some(r => r.dataset.n === cur) && [...rows].some(r => r.dataset.n === 'selftest_del'), rows.length + ' dòng');
    const dq = document.getElementById('dq'); dq.value = 'selftest_del'; dq.dispatchEvent(new Event('input')); ok('ô lọc tên phiên', document.querySelectorAll('#docdrop .drow[data-n]').length === 1, document.querySelectorAll('#docdrop .drow[data-n]').length + ' dòng'); dq.value = ''; dq.dispatchEvent(new Event('input'));
    ok('có nhóm theo ngày', !!document.querySelector('#docdrop .dg'));
    ok('mỗi dòng có nút ✕ xoá', [...rows].filter(r => r.dataset.n).every(r => r.querySelector('.x')));
    await A.deleteDoc('selftest_del', true);
    const after = await fetch('/api/asset/docs').then(r => r.json()); ok('xoá phiên không đang mở', !after.docs.some(d => d.name === 'selftest_del'));
    await A.deleteDoc(cur, true); ok('xoá phiên đang mở thì đóng doc', S.doc === null && S.layers.length === 0);
    const after2 = await fetch('/api/asset/docs').then(r => r.json()); ok('doc đã vào thùng rác, hết trong danh sách', !after2.docs.some(d => d.name === cur));
    A.toggleDocs(false);
  } catch (e) { ok('exception', false, e.stack || e.message); }
  const pre = document.createElement('pre'); pre.id = 'testout'; pre.textContent = out.join('\n'); document.body.appendChild(pre);
  console.log('SELFTEST\n' + out.join('\n'));
  fetch('/api/asset/info?selftest=' + encodeURIComponent(out.join('|')));
})();

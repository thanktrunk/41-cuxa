// Chạy ngay khi trang vừa mở (trước khi giải mã mô hình): vẽ mặt đứng chính theo đúng khung của góc "mặt đứng",
// để khi mô hình sẵn sàng thì nét vẽ chồng khít lên căn bếp thật.
(() => {
  const $ = (id) => document.getElementById(id), strip = $('strip'), stage = $('stage'), sheet = $('sheet');
  const L = [], T = [], rect = (x0, x1, y0, y1) => L.push(`M${x0} ${-y0}H${x1}V${-y1}H${x0}Z`);
  // cánh: hình chữ nhật + chữ V chỉ phía bản lề, như trên bản vẽ
  const doors = (xs, y0, y1, hinge) => xs.slice(1).forEach((b, i) => {
    const a = xs[i], h = hinge[i]; rect(a, b, y0, y1);
    if (h) T.push(h === 'L' ? `M${b} ${-y0}L${a} ${-(y0 + y1) / 2}L${b} ${-y1}` : `M${a} ${-y0}L${b} ${-(y0 + y1) / 2}L${a} ${-y1}`);
  });
  doors([0, 350, 700, 1150, 1600, 2050, 2500, 2950, 3430, 3830, 4230], 2200, 2800, 'LRLRLRRLLR');
  doors([700, 1150, 1600], 1500, 2200, 'LR'); doors([1600, 2050, 2500], 1700, 2200, 'LR'); doors([2500, 2950], 1500, 2200, 'R');
  doors([2950, 3430, 3830, 4230], 1850, 2200, 'LLR');
  // tủ dưới phương án 2: cánh góc, hai tủ ba ngăn kéo, một tủ hai ngăn
  doors([600, 1150], 50, 750, 'R'); rect(2500, 2950, 50, 315); rect(2500, 2950, 345, 750);
  for (const [a, b] of [[1150, 1600], [1600, 2500]]) { rect(a, b, 50, 315); rect(a, b, 345, 550); rect(a, b, 550, 750); }
  doors([2950, 3430], 50, 1850, 'R');
  rect(0, 600, 1500, 2200); rect(0, 600, 1500, 1850); rect(0, 2950, 770, 810); rect(3031, 3350, 129, 1766);
  rect(3450, 4190, 0, 1776); rect(3450, 4190, 79, 1282); rect(3505, 3535, 990, 1194);
  L.push('M1631-1527Q2049-1739 2466-1527', 'M1948-1700V-1633M2150-1700V-1633');
  for (const y of [50, 500, 530, 980, 1010, 1460, 1500]) L.push(`M4230 ${-y}H4980`);
  L.push('M4980-1500V0H4230');
  const [thin, line, edge] = sheet.querySelectorAll('path');
  thin.setAttribute('d', T.join('')); line.setAttribute('d', L.join('')); edge.setAttribute('d', 'M0 0H4230V-2850H0Z');

  // góc nhìn lấy từ meta. Góc nhìn thẳng (chính diện, mặt bên, mặt bằng) đổi sang ống kính dài để gần như
  // không còn phối cảnh, giữ nguyên khung hình tại mặt tủ; thiếu góc nào thì thêm.
  const meta = JSON.parse($('meta').textContent), cams = (meta.cameras ??= []);
  const PLANE = { front: [2, 0.6], side: [0, 0.6], plan: [1, 0.83] }, LENS = 9;
  const straighten = (c) => {
    const d = c.pos.map((v, i) => v - c.target[i]), g = Object.keys(PLANE).find((k) => { const [n] = PLANE[k]; return d[n] > 1 && d.every((v, i) => i === n || Math.abs(v) < 0.02 * d[n]); });
    if (!g) return c;
    const [n, at] = PLANE[g], h = 2 * (c.pos[n] - at) * Math.tan((c.fov * Math.PI) / 360), pos = [...c.target], target = [...c.target];
    target[n] = at; pos[n] = at + h / 2 / Math.tan((LENS * Math.PI) / 360);
    return { ...c, pos, target, fov: LENS, flat: g };
  };
  cams.forEach((c, i) => { cams[i] = straighten(c); });
  const need = (g, at, c) => { if (!cams.some((x) => x.flat === g)) cams.splice(at < 0 ? cams.length : at, 0, straighten(c)); };
  if (!cams.length) cams.push({ id: 'toan-canh', label: 'Toàn cảnh', pos: [3.6, 1.6, 3.1], target: [1.6, 1.1, 0.5], fov: 60 });
  need('front', 1, { id: 'chinh-dien', label: 'Chính diện', pos: [2.45, 1.42, 20], target: [2.45, 1.42, 0.6], fov: 9 });
  need('side', cams.findIndex((c) => c.flat === 'front') + 1, { id: 'mat-ben', label: 'Mặt bên', pos: [20, 1.42, 1.3], target: [0.6, 1.42, 1.3], fov: 9.2 });
  need('plan', -1, { id: 'mat-bang', label: 'Mặt bằng', pos: [1.9, 22, 1.65], target: [1.9, 0.83, 1.65], fov: 10.5 });
  $('views').replaceChildren(...cams.map((c) => Object.assign(document.createElement('button'), { type: 'button', textContent: c.label, ariaPressed: 'false' })));
  const front = cams.find((c) => c.flat === 'front');
  // chính diện phải thấy trọn từ vách trái tới hết kệ hở 750 (0 -> 4980)
  const lens = 2 * Math.tan((front.fov * Math.PI) / 360), tall = 5.16 / 1.5, seen = (front.pos[2] - front.target[2]) * lens;
  if (seen < tall) { front.target[0] = front.pos[0] = 2.49; front.pos[2] = front.target[2] + tall / lens; }
  window.BEP = { meta, front, progress(p) { sheet.style.setProperty('--p', p); $('bar').value = p; } };
  const place = () => {
    document.documentElement.style.setProperty('--strip', strip.offsetHeight + 'px');
    const w = stage.clientWidth, h = stage.clientHeight, d = Math.hypot(...front.pos.map((v, i) => v - front.target[i]));
    // tâm ngắm giữ ở giữa khung; mặt tủ ở z = 0.6; màn hẹp hơn 1.5 thì lùi máy (giống Rig.fit)
    const D = d * Math.max(1, 1.5 / (w / h)), s = h / (2 * (D + front.target[2] - 0.6) * Math.tan((front.fov * Math.PI) / 360));
    Object.assign(sheet.style, { left: w / 2 - front.target[0] * s + 'px', top: h / 2 - (2.85 - front.target[1]) * s + 'px', width: 4.98 * s + 'px', height: 2.85 * s + 'px' });
    sheet.setAttribute('viewBox', '0 -2850 4980 2850');
  };
  place(); new ResizeObserver(place).observe(document.body); new ResizeObserver(place).observe(strip);
  window.BEP.progress(0.05);
})();

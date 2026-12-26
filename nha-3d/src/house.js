// Dựng phần xây: sàn, tường, cột, ô mở, trần, mái, thang, cửa. Số liệu D đến từ spec.py.
import { Group } from 'three';
import { Builder } from './geo.js';

const lerp = (p, q, x) => p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]);
export const roofAt = (D, x, mid = x) => { const r = D.roofs, k = mid < 4350 ? r.xe : mid < 12980 ? r.khach : mid < 21080 ? r.truoc : r.sau; return lerp(k[0], k[1], x); };
/** Đỉnh tường chạm mái: danh sách điểm (x, h) từ x0 đến x1, gãy tại nóc. */
const roofTop = (D, x0, x1) => {
  const e = 1, pts = [[x0, roofAt(D, x0, x0 + e)]];
  if (x0 < 21080 && x1 > 21080) pts.push([21080, 8160]);
  pts.push([x1, roofAt(D, x1, x1 - e)]);
  return pts;
};
function wall(B, D, mat, r, b, t) {
  if (t === 'mai') B.side(mat, [[r[0], b], ...roofTop(D, r[0], r[2]), [r[2], b]], r[1], r[3]);
  else B.rect(mat, r, b, t);
}

export function buildHouse(D) {
  const B = new Builder(), F1 = D.F1;
  B.group = 'nha';
  for (const s of D.slabs) B.rect(s.b > 0 ? 'san_lau' : 'be_tong', s.r, s.b, s.t);
  for (const s of D.beams) B.rect('tuong', s.r, s.b, s.t);
  for (const f of D.floors) B.rect(f.m, f.r, f.h - 12, f.h);
  for (const w of D.walls) wall(B, D, w.side ? 'ngoai' : 'tuong', w.r, w.b, w.t);
  for (const c of D.cols) wall(B, D, 'tuong', c.r, c.b, c.t);
  for (const s of D.steps) B.rect('da', s.r, s.b, s.t);
  B.rect('ngoai', [0, 500, 200, 3000], D.STREET, D.YARD - 12);
  B.rect('duong', [-3000, -500, 0, 4000], D.STREET - 60, D.STREET);
  // ốp tường hai bên chỗ để xe
  for (const [y0, y1] of [[100, 112], [3388, 3400]]) B.box('op', 200, 4350, D.YARD, 2700, y0, y1, false);

  for (const o of D.open) {
    const [x0, y0, x1, y1] = o.r, z = o.f ? F1 : 0, along = x1 - x0 > y1 - y0;
    wall(B, D, 'tuong', o.r, z + o.head, o.top);
    if (o.sill || o.base !== undefined) B.rect('tuong', o.r, o.base ?? (o.f ? z - 12 : z), z + (o.sill ?? 0) - (o.sill ? 0 : 12));
    if (!o.glass) continue;
    const a0 = along ? x0 : y0, a1 = along ? x1 : y1, m = along ? (y0 + y1) / 2 : (x0 + x1) / 2, h0 = z + o.sill, h1 = z + o.head, F = 45;
    const bar = (mat, p, q, b, t, d, solid) => (along ? B.box(mat, p, q, b, t, m - d, m + d, solid) : B.box(mat, m - d, m + d, b, t, p, q, solid));
    bar('thep', a0, a1, h0, h0 + F, 25); bar('thep', a0, a1, h1 - F, h1, 25); bar('thep', a0, a0 + F, h0 + F, h1 - F, 25); bar('thep', a1 - F, a1, h0 + F, h1 - F, 25);
    bar('kinh', a0 + F, a1 - F, h0 + F, h1 - F, 4, false);
  }
  for (const t of D.transom) {
    const [x0, y0, x1, y1] = t.r, [h0, h1] = t.h, mat = t.k === 'cong' ? 'thep' : 'go_dam';
    B.box(mat, x0, x1, h0, h0 + 50, y0, y1); B.box(mat, x0, x1, h1 - 50, h1, y0, y1);
    if (t.k === 'cong') for (let y = y0 + 50; y < y1; y += 100) B.box(mat, 90, 110, h0 + 50, h1 - 50, y, y + 20, false);
    else { for (const y of [y0, (y0 + y1) / 2 - 25, y1 - 50]) B.box(mat, x0, x1, h0 + 50, h1 - 50, y, y + 50); B.box('kinh', (x0 + x1) / 2 - 4, (x0 + x1) / 2 + 4, h0 + 50, h1 - 50, y0 + 50, y1 - 50, false); }
  }
  stairs(B, D);
  B.group = 'tran';
  for (const c of D.ceils) B.rect('tran', c.r, c.h, c.h + 60);
  B.group = 'mai';
  roofs(B, D);
  return B;
}

function stairs(B, D) {
  for (const s of D.stairs) { B.plan('san_lau', s.p, s.b, s.t - 25); B.plan('go', s.p, s.t - 25, s.t); }
  // tay vịn: song sắt mỗi bậc ở mép trong, thanh gỗ chạy theo độ dốc
  const xa = 13960 - 35, xb = 14200 + 35, R = D.rail, T = (i) => D.stairs[i].t;
  const flight = (x, ys, ids) => {
    ys.forEach((y, k) => B.box('thep', x - 9, x + 9, T(ids[k]), T(ids[k]) + R - 20, y - 9, y + 9, false));
    const n = ys.length - 1, y0 = ys[0], y1 = ys[n], h0 = T(ids[0]) + R - 20, h1 = T(ids[n]) + R - 20;
    const q = (dx, dh) => [[x + dx, h0 + dh, y0], [x + dx, h1 + dh, y1]], [p1, p2] = q(-25, 0), [p3, p4] = q(25, 0), [p5, p6] = q(25, 45), [p7, p8] = q(-25, 45);
    B.prism('go_dam', [p1, p3, p5, p7], [p2, p4, p6, p8]);
  };
  flight(xa, [0, 1, 2, 3, 4, 5].map((i) => 1255 + 230 * i), [0, 1, 2, 3, 4, 5]);
  flight(xb, [0, 1, 2, 3, 4, 5].map((i) => 2405 - 230 * i), [11, 12, 13, 14, 15, 16]);
  // vế ngang giữa hai vế thang, trên bậc 9
  for (const x of [13960, 14080, 14200]) B.box('thep', x - 9, x + 9, T(8), T(8) + R + 160, 2520, 2538, false);
  B.box('go_dam', 13935, 14225, T(8) + R + 160, T(8) + R + 205, 2505, 2555);
  for (const g of D.guard) {
    const [h0, h1] = g.h, y = g.a[1];
    for (let x = g.a[0] + 40; x < g.b[0]; x += 110) B.box('thep', x - 8, x + 8, h0, h1 - 45, y - 38, y - 22, false);
    B.box('go_dam', g.a[0], g.b[0], h1 - 45, h1, y - 55, y - 5);
  }
}

function roofs(B, D) {
  const { roofs: R, sky: S } = D, W = D.W;
  const sheet = (mat, [p, q], x0, x1, y0, y1, up = 0) => {      // tấm lợp có sóng chạy theo chiều dốc
    // sóng tính chung từ y = 0 để các tấm ghép cạnh nhau khớp sóng
    const h = (x) => lerp(p, q, x) + 25 + up, w = [[0, 0], [90, 0], [110, 28], [160, 28], [180, 0]];
    const wave = (y) => { const d = y % 180, i = w.findIndex((k) => k[0] > d), [a, b] = [w[i - 1], w[i]]; return a[1] + (b[1] - a[1]) * (d - a[0]) / (b[0] - a[0]); };
    const e = [[y0, wave(y0)]];
    for (let y = Math.floor(y0 / 180) * 180; y < y1; y += 180) for (const [d] of w.slice(0, 4)) if (y + d > y0 && y + d < y1) e.push([y + d, wave(y + d)]);
    e.push([y1, wave(y1)]);
    for (let i = 0; i < e.length - 1; i++) { const [a, za] = e[i], [b, zb] = e[i + 1]; B.face(mat, [[x0, h(x0) + za, a], [x1, h(x1) + za, a], [x1, h(x1) + zb, b], [x0, h(x0) + zb, b]], [x0, -1e5, a]); }
  };
  const band = (mat, [p, q], x0, x1, y0, y1, a, b) => B.side(mat, [[x0, lerp(p, q, x0) + a], [x1, lerp(p, q, x1) + a], [x1, lerp(p, q, x1) + b], [x0, lerp(p, q, x0) + b]], y0, y1);
  const purlins = (line, x0, x1, step, skip) => { for (let x = x0; x <= x1; x += step) { const t = lerp(line[0], line[1], x); for (const [a, b] of skip && x > S.x[0] && x < S.x[1] ? [[100, S.y[0]], [S.y[1], W - 100]] : [[100, W - 100]]) B.box('thep', x - 25, x + 25, t - 100, t - 4, a, b, false); } };

  // mái chỗ để xe: khung thép + tấm lấy sáng (vật liệu là giả định)
  const xe = R.xe, h = (x) => lerp(xe[0], xe[1], x);
  for (const x of [-170, 170, 1560, 2950, 4310]) B.box('thep', x - 30, x + 30, h(x) - 90, h(x), 30, W - 30);
  for (const y of [30, 875, 1750, 2625, W - 90]) band('thep', xe, -200, 4350, y, y + 60, -50, 0);
  for (const x of [170, 1560, 2950]) for (const y of [30, W - 90]) B.box('thep', x - 25, x + 25, D.FRONT_TOP, h(x) - 60, y, y + 50);
  B.face('lay_sang', [[-200, h(-200) + 12, 0], [4350, h(4350) + 12, 0], [4350, h(4350) + 12, W], [-200, h(-200) + 12, W]], [0, -1e5, 0]);
  for (const [x0, x1, b, t] of D.gutter) B.box('ton', x0, x1, b, t, 0, W);

  sheet('ton', R.khach, ...[3750, 12980], 0, W); purlins(R.khach, 3780, 3781, 1); purlins(R.khach, 4470, 12950, D.purlin.khach * .993);
  sheet('ton', R.truoc, 12980, S.x[0], 0, W); sheet('ton', R.truoc, S.x[0], 21080, 0, S.y[0]); sheet('ton', R.truoc, S.x[0], 21080, S.y[1], W);
  sheet('ton', R.sau, 21080, S.x[1], 0, S.y[0]); sheet('ton', R.sau, 21080, S.x[1], S.y[1], W); sheet('ton', R.sau, S.x[1], 27280, 0, W);
  purlins(R.truoc, 13260, 21000, D.purlin.truoc * .985, true); purlins(R.sau, 21180, 26300, D.purlin.sau * .985, true); purlins(R.sau, 27227, 27228, 1);
  for (const [line, x0, x1] of [[R.khach, 3750, 12980], [R.truoc, 12980, 21080], [R.sau, 21080, 27280]]) for (const y of [-12, W - 48]) band('ton', line, x0, x1, y, y + 60, -40, D.roofT + 10);
  for (const [a, b] of [[0, S.y[0]], [S.y[1], W]]) B.side('ton', [[20860, 8160 + 20], [21080, 8160 + 65], [21300, 8160 + 20], [21300, 8160 + 5], [20860, 8160 + 5]].slice(0, 3), a, b);

  // mái lấy sáng nâng cao 350
  for (const [line, x0, x1] of [[R.truoc, S.x[0], 21080], [R.sau, 21080, S.x[1]]]) {
    const u = (x) => lerp(line[0], line[1], x) + 25 + S.up;
    B.face('lay_sang', [[x0, u(x0) + 20, S.y[0] - 40], [x1, u(x1) + 20, S.y[0] - 40], [x1, u(x1) + 20, S.y[1] + 40], [x0, u(x0) + 20, S.y[1] + 40]], [x0, -1e5, 0]);
    const a0 = Math.max(x0, S.x[0] + 20), a1 = Math.min(x1, S.x[1] - 20);
    for (const y of [S.y[0], S.y[1] - 40]) { band('thep', line, a0, a1, y, y + 40, S.up - 30, S.up + 30); band('ton', line, a0, a1, y + 15, y + 25, -20, S.up - 30); }
    for (let x = x0 + 25; x <= x1; x += 880) B.box('thep', x - 20, x + 20, u(x) - 60, u(x) - 10, S.y[0], S.y[1], false);
  }
  for (const [x, l] of [[S.x[0], R.truoc], [S.x[1] - 20, R.sau]]) { const t = lerp(l[0], l[1], x); B.box('ton', x, x + 20, t, t + S.up + 38, ...S.y); }
  // tấm lấy sáng trên sân sau
  const [x0, y0, x1, y1] = D.well.rect, [t0, t1] = D.well.h, t = (y) => t0 + (t1 - t0) * (y - y0) / (y1 - y0);
  const strip = (mat, a, b, lo, hi, p, q) => B.across(mat, [[a, t(a) + lo], [b, t(b) + lo], [b, t(b) + hi], [a, t(a) + hi]], p, q);
  B.group = 'nha';
  strip('lay_sang', y0, y1, 4, 14, x0, x1);
  for (const y of [y0, y1 - 40]) strip('thep', y, y + 40, -40, 0, x0, x1); for (const x of [x0, (x0 + x1) / 2 - 20, x1 - 40]) strip('thep', y0 + 40, y1 - 40, -40, 0, x, x + 40);
  for (const x of [x0 + 5, x1 - 45]) B.box('thep', x, x + 40, D.PARAPET, t(y0) - 40, y0, y0 + 40);
  B.group = 'mai';
}

/** Cánh cửa: mỗi cánh là một Group quay quanh bản lề. set(t): 0 đóng, 1 mở. */
export function buildDoors(D, mats, parent) {
  const out = [];
  const leaf = (kind, w, h0, h1, len = w) => {
    const g = new Group(), B = new Builder(), T = 20; B.group = 'cua';
    const frame = (mat, f) => { B.box(mat, 0, f, h0, h1, -T, T); B.box(mat, len - f, len, h0, h1, -T, T); B.box(mat, f, len - f, h0, h0 + f, -T, T); B.box(mat, f, len - f, h1 - f, h1, -T, T); };
    if (kind === 'cong') { frame('thep', 45); B.box('thep', 45, len - 45, h0 + 45, h0 + 900, -4, 4); B.box('thep', 45, len - 45, h0 + 900, h0 + 940, -T, T); for (let x = 90; x < len - 60; x += 85) B.box('thep', x, x + 18, h0 + 940, h1 - 45, -9, 9); }
    else if (kind === 'chinh') { frame('go_dam', 95); B.box('go_dam', 95, len - 95, h0 + 95, h0 + 780, -12, 12); B.box('go_dam', 95, len - 95, h0 + 780, h0 + 860, -T, T); B.box('kinh', 95, len - 95, h0 + 860, h1 - 95, -4, 4); B.box('inox', len - 60, len - 40, h0 + 900, h0 + 1250, -55, 55); }
    else if (kind === 'kinh') { frame('thep', 55); B.box('kinh', 55, len - 55, h0 + 55, h1 - 55, -4, 4); if (len > 500) B.box('inox', len - 40, len - 22, h0 + 950, h0 + 1100, -50, 50); }
    else if (kind === 'wc') { frame('trang', 45); B.box('trang', 45, len - 45, h0 + 45, h1 - 45, -8, 8); }
    else { B.box('go', 0, len, h0, h1, -T, T); B.box('inox', len - 110, len - 50, h0 + 1000, h0 + 1020, -60, 60); }
    B.meshes(mats, g); parent.add(g); g.userData.leaf = true; return g;
  };
  for (const d of D.doors) {
    const [x, y, r, open, shut] = d.d, z = d.f ? D.F1 : 0, g = leaf(d.k, r - 4, z + d.h[0], z + d.h[1]);
    let o = open; while (o - shut > 180) o -= 360; while (o - shut < -180) o += 360;
    // trục quay nằm giữa bề dày tường hoặc tại đúng bản lề của mặt bằng
    g.position.set(x / 1000, 0, y / 1000);
    const rad = shut * Math.PI / 180, ex = x + Math.cos(rad) * r, ey = y + Math.sin(rad) * r;
    // box: chỗ cánh chắn lối khi đóng, để người đi bộ không xuyên qua
    out.push({ parts: [g], f: d.f, box: [Math.min(x, ex) - 20, Math.max(x, ex) + 20, z + d.h[0], z + d.h[1], Math.min(y, ey) - 20, Math.max(y, ey) + 20], set(t) { g.rotation.y = -(shut + (o - shut) * t) * Math.PI / 180; } });
  }
  for (const d of D.folds) {
    const [x0, x1] = d.x, w = (x1 - x0) / 2, z = d.f ? D.F1 : 0, p = leaf('wc', w, z + 10, z + 2190), q = leaf('wc', w, z + 10, z + 2190);
    // hai cánh gập về phía bản lề, đỉnh chữ V hướng ra ngoài WC (y nhỏ) như ký hiệu trên mặt bằng
    const left = d.pivot === x0, at = left ? x0 : x1, dir = left ? 1 : -1, base = left ? 0 : Math.PI;
    out.push({ parts: [p, q], f: d.f, box: [x0, x1, z, z + 2200, d.y - 20, d.y + 20], set(t) {
      const a = t * 1.38, c = Math.cos(a) * w, s = Math.sin(a) * w;
      p.position.set(at / 1000, 0, d.y / 1000); p.rotation.y = base + dir * a;
      q.position.set((at + dir * c) / 1000, 0, (d.y - s) / 1000); q.rotation.y = base - dir * a;
    } });
  }
  for (const o of out) { o.t = o.goal = 0; o.set(0); for (const p of o.parts) p.traverse((m) => { m.userData.door = o; }); }
  return out;
}

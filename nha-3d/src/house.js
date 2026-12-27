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
  altarWall(B, D.altar);
  for (const c of D.cols) wall(B, D, 'tuong', c.r, c.b, c.t);
  for (const s of D.steps) B.rect('da', s.r, s.b, s.t);
  B.rect('ngoai', [0, 500, 200, 3000], D.STREET, D.YARD - 12);
  B.rect('duong', [-3000, -500, 0, 4000], D.STREET - 60, D.STREET);
  // sơn nâu mặt ngoài tường quanh cổng, vòng vào má cổng tới sát khung: chủ nhà yêu cầu nâu ngả đỏ; mã màu [ASSUMED]
  { const [, a, , b] = D.open[0].r, h = D.open[0].head, S = D.STREET, T = D.FRONT_TOP, e = 5;
    B.box('nau', -e, 0, S, T, 0, a + e, false); B.box('nau', -e, 0, S, T, b - e, D.W, false); B.box('nau', -e, 0, h - e, T, a + e, b - e, false); B.box('nau', -e, 0, S, D.YARD - 12, a + e, b - e, false);
    B.box('nau', 0, 55, D.YARD, h, a, a + e, false); B.box('nau', 0, 55, D.YARD, h, b - e, b, false); B.box('nau', 0, 55, h - e, h, a + e, b - e, false); }
  // ốp tường hai bên chỗ để xe
  for (const { r, f, h, hole, z: z0 = 0, m = 'gach_the' } of D.opWc) {
    // gạch ốp tường WC: chia theo mép các ô cửa rồi bỏ ô rỗng
    const z = (f ? F1 : 0) + z0, lie = r[2] - r[0] > r[3] - r[1], cut = (p, i) => [...new Set([...p, ...hole.flatMap((o) => [o[i], o[i + 1]])])].sort((a, b) => a - b), U = cut(lie ? [r[0], r[2]] : [r[1], r[3]], 0), H = cut([0, h], 2);
    for (let i = 1; i < U.length; i++) for (let j = 1; j < H.length; j++) if (!hole.some((o) => U[i - 1] >= o[0] && U[i] <= o[1] && H[j - 1] >= o[2] && H[j] <= o[3])) B.rect(m, lie ? [U[i - 1], r[1], U[i], r[3]] : [r[0], U[i - 1], r[2], U[i]], z + H[j - 1], z + H[j], false);
  }
  for (const [y0, y1, t] of [[100, 112, 2700], [3388, 3400, D.yardWall]]) B.box('op', 200, 4350, D.YARD, t, y0, y1, false);
  for (const g of D.bonggio) { breeze(B, { r: g.r, sill: g.b, head: g.t, bonggio: g.n }, 0); B.rect('ngoai', g.r, g.t, g.top); }

  for (const o of D.open) {
    const [x0, y0, x1, y1] = o.r, z = o.f ? F1 : 0, along = x1 - x0 > y1 - y0;
    wall(B, D, 'tuong', o.r, z + o.head, o.top);
    if (o.sill || o.base !== undefined) B.rect('tuong', o.r, o.base ?? (o.f ? z - 12 : z), z + (o.sill ?? 0) - (o.sill ? 0 : 12));
    if (o.bonggio) breeze(B, o, z);
    if (o.cuaso) for (const [p, q, b, t] of [[y0, y1, 0, 40], [y0, y1, o.head - o.sill - 40, o.head - o.sill], [y0, y0 + 40, 40, o.head - o.sill - 40], [y1 - 40, y1, 40, o.head - o.sill - 40]]) B.box('nhom', x0 - 10, x1 + 10, z + o.sill + b, z + o.sill + t, p, q);
    if (!o.glass) continue;
    const a0 = along ? x0 : y0, a1 = along ? x1 : y1, m = along ? (y0 + y1) / 2 : (x0 + x1) / 2, h0 = z + o.sill, h1 = z + o.head, F = 45;
    const bar = (mat, p, q, b, t, d, solid) => (along ? B.box(mat, p, q, b, t, m - d, m + d, solid) : B.box(mat, m - d, m + d, b, t, p, q, solid));
    bar('nhom', a0, a1, h0, h0 + F, 25); bar('nhom', a0, a1, h1 - F, h1, 25); bar('nhom', a0, a0 + F, h0 + F, h1 - F, 25); bar('nhom', a1 - F, a1, h0 + F, h1 - F, 25);
    bar('kinh', a0 + F, a1 - F, h0 + F, h1 - F, 4, false);
  }
  for (const t of D.transom) {
    const [x0, y0, x1, y1] = t.r, [h0, h1] = t.h, mat = t.k === 'cong' ? 'trang' : 'nhom';
    B.box(mat, x0, x1, h0, h0 + 50, y0, y1); B.box(mat, x0, x1, h1 - 50, h1, y0, y1);
    if (t.k === 'cong') for (let y = y0 + 50; y < y1; y += 100) B.box(mat, 90, 110, h0 + 50, h1 - 50, y, y + 20, false);
    else { for (const y of [0, 1, 2, 3, 4].map((i) => y0 + (y1 - y0 - 50) * i / 4)) B.box(mat, x0, x1, h0 + 50, h1 - 50, y, y + 50); B.box('kinh', (x0 + x1) / 2 - 4, (x0 + x1) / 2 + 4, h0 + 50, h1 - 50, y0 + 50, y1 - 50, false); }
  }
  for (const r of D.rem) { const [a, b] = r.y, z = r.f ? F1 : 0, t = z + r.h[1]; B.box('nhom', r.x + 50, r.x + 70, t, t + 20, a - 40, b + 40, false); for (const y of [a - 20, b]) B.box('nhom', r.x, r.x + 50, t, t + 20, y, y + 20, false); }
  stairs(B, D);
  B.group = 'tran';
  for (const c of D.ceils) B.rect('tran', c.r, c.h, c.h + 60);
  B.rect('tran', D.drop.r, ...D.drop.h);
  for (const q of D.quat) { const [x, y] = q.p, h = q.top - q.drop; B.plan('nhom', disc(14, x, y), h + 55, q.top - 60); B.plan('nhom', disc(70, x, y), q.top - 60, q.top); }
  B.group = 'mai';
  roofs(B, D);
  return B;
}

/** Bông gió: mỗi viên là khung vuông, trong có hình thoi nối giữa bốn cạnh. Tường chạy theo chiều nào thì xếp viên theo chiều đó. */
function breeze(B, o, z) {
  const [x0, y0, x1, y1] = o.r, along = x1 - x0 > y1 - y0, [u0, u1, v0, v1] = along ? [x0, x1, y0, y1] : [y0, y1, x0, x1];
  const [n, m] = o.bonggio, w = (u1 - u0) / n, h = (o.head - o.sill) / m, T = 14, S = 24, a = v0 + 10, b = v1 - 10;
  const bar = (p, q, lo, hi) => (along ? B.box('trang', p, q, lo, hi, a, b) : B.box('trang', a, b, lo, hi, p, q));
  const quad = (pts) => (along ? B.side('trang', pts, a + 8, b - 8) : B.across('trang', pts, a + 8, b - 8));
  for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) {
    const p = u0 + i * w, q = z + o.sill + j * h, c = p + w / 2, k = q + h / 2, r = w / 2 - T, s = h / 2 - T;
    bar(p, p + w, q, q + T); bar(p, p + w, q + h - T, q + h); bar(p, p + T, q + T, q + h - T); bar(p + w - T, p + w, q + T, q + h - T);
    for (const [e, f] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) quad([[c + e * r, k], [c, k + f * s], [c, k + f * (s - S)], [c + e * (r - S), k]]);
  }
}

/** Vách thờ: hốc vòm nửa tròn lõm vào mặt phía phòng khách, bên phải là tường thấp chừa ô trống phía trên. */
function altarWall(B, A) {
  const [x0, x1] = A.x, [y0, y1] = A.y, { y: [n0, n1], spring, d } = A.niche, xm = x0 + d, c = (n0 + n1) / 2, R = (n1 - n0) / 2, N = 28;
  B.box('tuong', xm, x1, 0, A.top, y0, y1);
  B.box('tuong', x0, xm, 0, A.top, y0, n0); B.box('tuong', x0, xm, 0, A.top, n1, y1);
  const p = (i) => { const t = Math.PI * i / N; return [c - Math.cos(t) * R, spring + Math.sin(t) * R]; };
  for (let i = 0; i < N; i++) { const a = p(i), b = p(i + 1); B.across('tuong', [a, b, [b[0], A.top], [a[0], A.top]], x0, xm); }
  B.box('tuong', x0, x1, 0, A.low[1], y1, A.low[0]);
  breeze(B, { r: [x0, y1, x1, A.low[0]], sill: A.low[1], head: A.top, bonggio: A.bonggio }, 0);
}

function stairs(B, D) {
  for (const s of D.stairs) { B.plan('san_lau', s.p, s.b, s.t - 25); B.plan('da_thang', s.p, s.t - 25, s.t); }
  // tay vịn: song sắt mỗi bậc ở mép trong, thanh gỗ chạy theo độ dốc
  const xa = 13960 - 35, xb = 14200 + 35, R = D.rail, T = (i) => D.stairs[i].t;
  const flight = (x, ys, ids) => {
    ys.forEach((y, k) => B.box('trang', x - 9, x + 9, T(ids[k]), T(ids[k]) + R - 20, y - 9, y + 9, false));
    const n = ys.length - 1, y0 = ys[0], y1 = ys[n], h0 = T(ids[0]) + R - 20, h1 = T(ids[n]) + R - 20;
    const q = (dx, dh) => [[x + dx, h0 + dh, y0], [x + dx, h1 + dh, y1]], [p1, p2] = q(-25, 0), [p3, p4] = q(25, 0), [p5, p6] = q(25, 45), [p7, p8] = q(-25, 45);
    B.prism('go_dam', [p1, p3, p5, p7], [p2, p4, p6, p8]);
  };
  flight(xa, [0, 1, 2, 3, 4, 5].map((i) => 1255 + 230 * i), [0, 1, 2, 3, 4, 5]);
  flight(xb, [0, 1, 2, 3, 4, 5].map((i) => 2405 - 230 * i), [11, 12, 13, 14, 15, 16]);
  // vế ngang giữa hai vế thang, trên bậc 9
  for (const x of [13960, 14080, 14200]) B.box('trang', x - 9, x + 9, T(8), T(8) + R + 160, 2520, 2538, false);
  B.box('go_dam', 13935, 14225, T(8) + R + 160, T(8) + R + 205, 2505, 2555);
  for (const g of D.guard) {      // a → b là mép sàn; song và tay vịn lùi vào trong sàn 30
    const [h0, h1] = g.h, lie = g.a[1] === g.b[1], [e, u0, u1] = lie ? [g.a[1], g.a[0], g.b[0]] : [g.a[0], g.a[1], g.b[1]];
    const bar = (mat, p, q, lo, hi, a, b, solid) => (lie ? B.box(mat, p, q, lo, hi, a, b, solid) : B.box(mat, a, b, lo, hi, p, q, solid));
    for (let u = u0 + 40; u < u1; u += 110) bar('trang', u - 8, u + 8, h0, h1 - 45, e - 38, e - 22, false);
    bar('go_dam', u0, u1, h1 - 45, h1, e - 55, e - 5);
  }
  for (const g of D.rao) {        // hàng rào sân sau: trụ 40, ba thanh ngang, song 16 nhô đầu nhọn
    const [h0, h1] = D.raoH, lie = g.a[1] === g.b[1], [e, u0, u1] = lie ? [g.a[1], g.a[0], g.b[0]] : [g.a[0], g.a[1], g.b[1]], at = (u, v, h) => (lie ? [u, h, v] : [v, h, u]);
    const bar = (p, q, lo, hi, r) => (lie ? B.box('trang', p, q, lo, hi, e - r, e + r, false) : B.box('trang', e - r, e + r, lo, hi, p, q, false));
    for (const h of [h0 + 70, h0 + 500, h1 - 130]) bar(u0, u1, h, h + 30, 13);
    const n = Math.ceil((u1 - u0) / 1100); for (let i = 0; i <= n; i++) { const u = u0 + 20 + (u1 - u0 - 40) * i / n; bar(u - 20, u + 20, h0, h1 - 60, 20); }
    const k = Math.ceil((u1 - u0) / 110); for (let i = 1; i < k; i++) {
      const u = u0 + (u1 - u0) * i / k, t = h1 - 60, sq = [[-8, -8], [8, -8], [8, 8], [-8, 8]].map(([a, b]) => at(u + a, e + b, t)); bar(u - 8, u + 8, h0 + 40, t, 8);
      sq.forEach((p, j) => B.face('trang', [p, sq[(j + 1) % 4], at(u, e, h1)], at(u, e, t)));
    }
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
  const purlins = (line, x0, x1, step, skip, mat = 'thep') => { for (let x = x0; x <= x1; x += step) { const t = lerp(line[0], line[1], x); for (const [a, b] of skip && x > S.x[0] && x < S.x[1] ? [[100, S.y[0]], [S.y[1], W - 100]] : [[100, W - 100]]) B.box(mat, x - 25, x + 25, t - 100, t - 4, a, b, false); } };

  // mái chỗ để xe: khung thép + tấm lấy sáng (vật liệu là giả định)
  const xe = R.xe, h = (x) => lerp(xe[0], xe[1], x);
  for (const x of [-170, 170, 1560, 2950, 4310]) B.box('trang', x - 30, x + 30, h(x) - 90, h(x), 30, W - 30);
  for (const y of [30, 875, 1750, 2625, W - 90]) band('trang', xe, -200, 4350, y, y + 60, -50, 0);
  for (const x of [170, 1560, 2950]) for (const y of [30, W - 90]) B.box('trang', x - 25, x + 25, D.FRONT_TOP, h(x) - 60, y, y + 50);
  B.face('lay_sang', [[-200, h(-200) + 12, 0], [4350, h(4350) + 12, 0], [4350, h(4350) + 12, W], [-200, h(-200) + 12, W]], [0, -1e5, 0]);
  for (const [x0, x1, b, t] of D.gutter) B.box('ton', x0, x1, b, t, 0, W);

  sheet('ton', R.khach, ...[3750, 12980], 0, W); purlins(R.khach, 3780, 3781, 1, false, 'trang'); purlins(R.khach, 4470, 12950, D.purlin.khach * .993);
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

/** Mọi cửa trừ cổng là nhôm Xingfa sơn trắng theo yêu cầu chủ nhà; kính mờ ở phòng ngủ và WC là [ASSUMED].
 *  Cánh cửa: mỗi cánh là một Group quay quanh bản lề. set(t): 0 đóng, 1 mở. */
const disc = (r, x = 0, y = 0, n = 24) => Array.from({ length: n }, (_, i) => [x + Math.cos(i / n * Math.PI * 2) * r, y + Math.sin(i / n * Math.PI * 2) * r]);
export function buildDoors(D, mats, parent) {
  const out = [];
  const leaf = (kind, w, h0, h1, len = w) => {
    const g = new Group(), B = new Builder(), T = 20; B.group = 'cua';
    const frame = (mat, f) => { B.box(mat, 0, f, h0, h1, -T, T); B.box(mat, len - f, len, h0, h1, -T, T); B.box(mat, f, len - f, h0, h0 + f, -T, T); B.box(mat, f, len - f, h1 - f, h1, -T, T); };
    if (kind === 'cong') { frame('trang', 45); B.box('trang', 45, len - 45, h0 + 45, h0 + 900, -4, 4); B.box('trang', 45, len - 45, h0 + 900, h0 + 940, -T, T); for (let x = 90; x < len - 60; x += 85) B.box('trang', x, x + 18, h0 + 940, h1 - 45, -9, 9); }
    else if (kind === 'chinh' || kind === 'chinh_tay') { frame('nhom', 75); B.box('nhom', 75, len - 75, h0 + 75, h0 + 780, -12, 12); B.box('nhom', 75, len - 75, h0 + 780, h0 + 850, -T, T); B.box('kinh', 75, len - 75, h0 + 850, h1 - 75, -4, 4); if (kind === 'chinh_tay') B.box('inox', len - 60, len - 40, h0 + 900, h0 + 1250, -55, 55); }
    else if (kind === 'kinh') { frame('nhom', 65); B.box('kinh', 65, len - 65, h0 + 65, h1 - 65, -4, 4); if (len > 500) B.box('inox', len - 40, len - 22, h0 + 950, h0 + 1100, -50, 50); }
    else if (kind === 'cuaso') { frame('nhom', 50); B.box('nhom', 50, len - 50, h1 - 380, h1 - 355, -12, 12); B.box('kinh', 50, len - 50, h0 + 50, h1 - 50, -3, 3); }
    else if (kind === 'wc') { frame('nhom', 45); B.box('nhom', 45, len - 45, h0 + 880, h0 + 925, -T, T); B.box('kinh_mo', 45, len - 45, h0 + 45, h0 + 880, -4, 4); B.box('kinh_mo', 45, len - 45, h0 + 925, h1 - 45, -4, 4); }
    else { frame('nhom', 75); B.box('nhom', 75, len - 75, h0 + 75, h0 + 850, -12, 12); B.box('nhom', 75, len - 75, h0 + 850, h0 + 920, -T, T); B.box('kinh_mo', 75, len - 75, h0 + 920, h1 - 75, -4, 4); B.box('inox', len - 130, len - 30, h0 + 1000, h0 + 1020, -60, 60); }      // phòng ngủ: pa nô nhôm dưới, kính mờ trên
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
  for (const d of D.bifold) {
    // cửa chính: cánh ngoài quay quanh bản lề ở tường, cánh trong gập ngược lại, đỉnh chữ V hướng ra chỗ để xe
    const { x, y, s, w, h } = d, p = leaf('chinh', w - 4, ...h), q = leaf('chinh_tay', w - 4, ...h), base = s * Math.PI / 2;
    out.push({ parts: [p, q], f: 0, box: [x - 20, x + 20, ...h, Math.min(y, y + 2 * s * w), Math.max(y, y + 2 * s * w)], set(t) {
      const a = t * 1.42, u = base + s * a;
      p.position.set(x / 1000, 0, y / 1000); p.rotation.y = -u;
      q.position.set((x + Math.cos(u) * w) / 1000, 0, (y + Math.sin(u) * w) / 1000); q.rotation.y = -(base - s * a);
    } });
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
  for (const o of D.open.filter((q) => q.cuaso)) {
    // cửa sổ lùa: hai cánh trên hai ray, mở thì cánh này trượt chồng lên cánh kia, không chắn lối đi
    const [x0, y0, x1, y1] = o.r, z = o.f ? D.F1 : 0, xm = (x0 + x1) / 2, len = (y1 - y0 - 80) / 2 + 25, h = [z + o.sill + 42, z + o.head - 42], p = leaf('cuaso', len, ...h), q = leaf('cuaso', len, ...h), run = y1 - y0 - 80 - len;
    for (const [g, dx, y] of [[p, -22, y0 + 40], [q, 22, y1 - 40 - len]]) { g.rotation.y = -Math.PI / 2; g.position.set((xm + dx) / 1000, 0, y / 1000); }
    out.push({ parts: [p, q], f: o.f, box: [x0, x1, ...h, y0, y1], set(t) { q.position.z = (y1 - 40 - len - run * t) / 1000; } });
  }
  for (const r of D.rem) {
    // rèm: nhấp vào để kéo; không chạy theo nút Mở cửa (own) và không chắn người đi. n = 2: hai cánh vén về hai bên
    const n = r.n ?? 1, len = (r.y[1] - r.y[0]) / n, folds = Math.round(len / 100), N = folds * 11, z = r.f ? D.F1 : 0, parts = [];
    for (let k = 0; k < n; k++) {
      const g = new Group(), B = new Builder(), s = k ? 1 : -1, p = (i) => [60 + Math.sin(i / N * Math.PI * 2 * folds) * 24, s * len * i / N]; B.group = 'cua';
      for (let i = 0; i < N; i++) { const [a, u] = p(i), [b, v] = p(i + 1); B.face('rem', [[a, z + r.h[0], u], [b, z + r.h[0], v], [b, z + r.h[1], v], [a, z + r.h[1], u]]); }
      B.meshes(mats, g); parent.add(g); g.position.set(r.x / 1000, 0, r.y[k ? 0 : 1] / 1000); parts.push(g);
    }
    out.push({ parts, f: r.f, own: true, init: r.open, box: [0, 0, -1e6, -1e6, 0, 0], set(t) { for (const g of parts) g.scale.z = 1 - .78 * t; } });
  }
  for (const q of D.quat) {
    // quạt trần: bầu và cánh quay quanh ty treo; nhấp vào để bật, tắt; ẩn cùng trần
    const g = new Group(), B = new Builder(), h = q.top - q.drop, R = q.d / 2; B.group = 'tran';
    B.plan('nhom', disc(105), h - 45, h + 55); B.plan('nhom', disc(65), h - 75, h - 45);
    for (let i = 0; i < 5; i++) { const a = i * Math.PI * .4, c = Math.cos(a), s = Math.sin(a), P = (u, v) => [u * c - v * s, u * s + v * c]; B.plan('nhom', [P(80, -18), P(190, -18), P(190, 18), P(80, 18)], h - 4, h + 2); B.plan('go_dam', [P(170, -45), P(R - 40, -72), P(R, -50), P(R, 50), P(R - 40, 72), P(170, 45)], h + 2, h + 10); }
    for (const m of B.meshes(mats, g)) m.castShadow = false;
    parent.add(g); g.position.set(q.p[0] / 1000, 0, q.p[1] / 1000);
    out.push({ parts: [g], f: q.f, own: true, fan: g, at: h / 1000, init: 1, box: [0, 0, -1e6, -1e6, 0, 0], set() {} });
  }
  for (const o of out) { o.t = o.goal = o.init ?? 0; o.set(o.t); for (const p of o.parts) p.traverse((m) => { m.userData.door = o; }); }
  return out;
}

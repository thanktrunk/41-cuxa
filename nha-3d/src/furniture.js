// Đồ đạc dựng đơn giản để đọc không gian; bếp và khu thay đồ lấy đúng kích thước đã thiết kế.
import { CylinderGeometry, SphereGeometry, TorusGeometry, PlaneGeometry, Matrix4, Euler, Quaternion, Vector3 } from 'three';

const M = .001, put = (g, x, h, y, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) => g.applyMatrix4(new Matrix4().compose(new Vector3(x * M, h * M, y * M), new Quaternion().setFromEuler(new Euler(rx, ry, rz)), new Vector3(sx, sy, sz)));
const cyl = (B, mat, x, y, h0, h1, r, r2 = r) => B.add(mat, put(new CylinderGeometry(r * M, r2 * M, (h1 - h0) * M, 24), x, (h0 + h1) / 2, y));

/** Khung riêng của món đồ: u ngang (0..w), v từ lưng ra mặt trước (0..d). */
function local(B, r, face) {
  const [x0, y0, x1, y1] = r, lie = face[0] === 'y', w = lie ? x1 - x0 : y1 - y0, d = lie ? y1 - y0 : x1 - x0;
  const pt = { 'y+': (u, v) => [x0 + u, y0 + v], 'y-': (u, v) => [x1 - u, y1 - v], 'x+': (u, v) => [x0 + v, y1 - u], 'x-': (u, v) => [x1 - v, y0 + u] }[face];
  const box = (mat, u0, u1, h0, h1, v0, v1, solid) => { const [a, b] = pt(u0, v0), [c, e] = pt(u1, v1); B.box(mat, Math.min(a, c), Math.max(a, c), h0, h1, Math.min(b, e), Math.max(b, e), solid); };
  return { w, d, box, pt };
}
const KIND = {
  tu(B, { box, w, d }, f, z0, z1) {
    box('trang', 0, w, z0 + 60, z1, 0, d - 20); box('den', 20, w - 20, z0, z0 + 60, 20, d - 60);
    for (let i = 0; i < f.n; i++) { const a = w / f.n * i, b = w / f.n * (i + 1); box('go', a + 2, b - 2, z0 + 60, z1 - 2, d - 18, d, false); const s = i % 2 ? a + 30 : b - 42, m = Math.min(z0 + 1000, (z0 + z1) / 2 + 100); box('thep', s, s + 12, m - 90, m + 90, d, d + 22, false); }
  },
  ke(B, { box, w, d }, f, z0, z1) {
    box('go', 0, 20, z0, z1, 0, d); box('go', w - 20, w, z0, z1, 0, d); box('trang', 20, w - 20, z0, z1, 0, 12);
    for (let i = 0; i <= f.n; i++) { const h = z0 + 60 + (z1 - z0 - 80) * i / f.n; box('go', 20, w - 20, h, h + 20, 12, d); if (i < f.n) for (let u = 60, k = i * 3; u < w - 200; k++) { const t = [28, 40, 22, 34, 46][k % 5]; if (k % 7 === 3) { u += 170; continue; } box(['ao1', 'ao2', 'ao3', 'trang', 'ao4'][k % 5], u, u + t, h + 20, h + 210 + (k * 37) % 70, 40, 230, false); u += t + 2; } }
  },
  hoc(B, { box, w, d }, f, z0, z1) {
    box('go', 0, w, z0 + 20, z1, 0, d - 20); if (z0 % 3250 < 20) box('den', 20, w - 20, z0, z0 + 20, 20, d - 50);
    for (let i = 0; i < f.n; i++) box('trang', w / f.n * i + 3, w / f.n * (i + 1) - 3, z0 + 24, z1 - 20, d - 20, d, false);
  },
  tv(B, { box, w, d }, f, z0, z1) { box('den', 0, w, z0, z1, 0, d); },
  sofa(B, { box, w, d }, f, z) {
    box('go', 0, w, z + 120, z + 230, 0, d); for (const u of [30, w - 90]) for (const v of [30, d - 90]) box('go', u, u + 60, z, z + 120, v, v + 60);
    box('vai', 0, 120, z + 230, z + 600, 0, d); box('vai', w - 120, w, z + 230, z + 600, 0, d); box('vai', 120, w - 120, z + 230, z + 800, 0, 190);
    for (let i = 0; i < 3; i++) { const s = (w - 240) / 3; box('nem', 124 + s * i, 116 + s * (i + 1), z + 230, z + 430, 190, d); }
  },
  khoi(B, L, f, z0, z1) { L.box(f.m, 0, L.w, z0, z1, 0, L.d); },
  lam(B, { box, w, d }, f, z0, z1) { box('trang', 0, w, z0, z1, 0, d - 30); for (let u = 0; u < w; u += 60) box('go_dam', u, Math.min(w, u + 34), z0, z1, d - 30, d, false); },
  tho(B, { box, w, d }, f, z0, z1) {
    box('go_dam', 0, w, z0 + 60, z1 - 40, 0, d - 60); box('go_dam', -10, w + 10, z1 - 40, z1, 0, d); box('go_dam', 40, w - 40, z0, z0 + 60, 40, d - 100);
    for (let i = 0; i < 4; i++) box('go', w / 4 * i + 12, w / 4 * (i + 1) - 12, z0 + 90, z1 - 80, d - 60, d - 46, false);
    const m = w / 2; box('go', m - 350, m + 350, z1, z1 + 60, 60, 260); box('ao3', m - 130, m + 130, z1 + 60, z1 + 420, 70, 90);
    const [x, y] = [m, d - 190]; const p = (u, v, r, h, mat) => { const [a, b] = this.pt(u, v); cyl(B, mat, a, b, z1, z1 + h, r, r * .8); };
    p(x, y, 90, 130, 'inox'); p(x - 500, y, 60, 240, 'su'); p(x + 500, y, 60, 240, 'su');
  },
  ban(B, { box, w, d }, f, z0, z1) { box('go', 0, w, z1 - 35, z1, 0, d); for (const u of [50, w - 100]) for (const v of [50, d - 100]) box('go', u, u + 50, z0, z1 - 35, v, v + 50); },
  ghe(B, { box, w, d }, f, z0, z1) { for (const u of [20, w - 50]) for (const v of [20, d - 50]) box('go_dam', u, u + 30, z0, z0 + 430, v, v + 30, false); box('go_dam', 10, w - 10, z0 + 430, z0 + 455, 10, d - 10); box('go_dam', 20, 50, z0 + 455, z1, 20, 45, false); box('go_dam', w - 50, w - 20, z0 + 455, z1, 20, 45, false); box('go_dam', 20, w - 20, z1 - 190, z1, 20, 40); },
  lavabo(B, { box, w, d }, f, z0, z1) {
    box('da', 0, w, z1 - 40, z1, 0, d > 700 ? d : d); box('go', 20, w - 20, z1 - 400, z1 - 40, 20, d - 20);
    cyl(B, 'su', f.c[0], f.c[1], z1, z1 + 130, 205, 160); cyl(B, 'den', f.c[0], f.c[1], z1 + 131, z1 + 133, 165);
  },
  voisen(B, { box, w, pt }, f, z) { const m = w / 2; cyl(B, 'inox', ...pt(m, 32), z + 950, z + 2100, 11); box('inox', m - 9, m + 9, z + 2085, z + 2100, 20, 330, false); cyl(B, 'inox', ...pt(m, 330), z + 2070, z + 2084, 110); box('inox', m - 110, m + 110, z + 940, z + 985, 0, 50, false); },
  kinh(B, L, f, z0, z1) { const [a, b, c, d] = f.r; B.box('kinh', a, c, z0 + 10, z1, b, d); B.box('thep', a - 6, c + 6, z0, z0 + 14, b, d, false); B.box('thep', a - 6, c + 6, z1, z1 + 14, b, d, false); },
  xi(B, { box, w, d, pt }, f, z) {
    box('su', 20, w - 20, z + 380, z + 780, 0, 180); box('su', 10, w - 10, z + 780, z + 810, 0, 190); box('su', 90, w - 90, z, z + 380, 60, 460);
    const [x, y] = pt(w / 2, 420); B.add('su', put(new CylinderGeometry(.19, .12, .4, 28), x, z + 200, y, 0, 0, 0, 1, 1, 1.3)); B.add('su', put(new CylinderGeometry(.2, .2, .03, 28), x, z + 415, y, 0, 0, 0, 1, 1, 1.3));
  },
  giuong(B, { box, w, d }, f, z0, z1) {
    box('go', 0, w, z0, z1, 0, 60); box('go', 0, w, z0 + 60, z0 + 280, 60, d); box('nem', 25, w - 25, z0 + 280, z0 + 480, 70, d - 20); box('chan', 10, w - 10, z0 + 300, z0 + 510, d * .38, d - 5);
    box('trang', 10, w - 10, z0 + 480, z0 + 520, d * .33, d * .38); for (const u of [90, w / 2 + 50]) box('trang', u, u + w / 2 - 140, z0 + 480, z0 + 600, 110, 510);
  },
  giat(B, { box, w, d, pt }, f, z0, z1) {
    box('su', 0, w, z0 + 10, z1, 0, d); box('inox', 40, w - 40, z1 - 110, z1 - 30, d, d + 3, false);
    const [x, y] = pt(w / 2, d + 5), side = f.face[0] === 'x'; const rx = side ? 0 : Math.PI / 2, rz = side ? Math.PI / 2 : 0;
    B.add('inox', put(new CylinderGeometry(.2, .2, .03, 32), x, z0 + 390, y, rx, 0, rz)); B.add('den', put(new CylinderGeometry(.155, .155, .036, 32), x, z0 + 390, y, rx, 0, rz));
  },
  banviet(B, L, f, z0, z1) { B.plan('go', f.p, z1 - 30, z1); const z = z1 - 750; B.box('trang', 25100, 25130, z, z1 - 30, 120, 480); B.box('trang', 25800, 26200, z + 60, z1 - 30, 120, 640); B.box('den', 25450, 25950, z1 + 60, z1 + 380, 180, 200); B.box('den', 25670, 25730, z1, z1 + 80, 170, 230); },
  don(B, L, f, z0, z1) { const [a, b, c, d] = f.r; cyl(B, 'vai', (a + c) / 2, (b + d) / 2, z1 - 80, z1, 175); cyl(B, 'thep', (a + c) / 2, (b + d) / 2, z0, z1 - 80, 25); cyl(B, 'thep', (a + c) / 2, (b + d) / 2, z0, z0 + 20, 160); },
  cay(B, L, f, z0, z1) {
    const [a, b, c, d] = f.r, x = (a + c) / 2, y = (b + d) / 2, R = Math.min(c - a, d - b) / 2, pot = f.pot !== 0, base = pot ? z0 + 330 : z0 + 380;
    if (pot) cyl(B, 'chau_cay', x, y, z0, z0 + 330, R * .55, R * .42);
    for (let i = 0; i < 26; i++) {
      const t = i * 2.4, k = (i + 1) / 26, len = (z1 - base) * (.55 + .45 * (1 - k)), tilt = .15 + k * .95, g = new PlaneGeometry(.085, len * M, 2, 5), p = g.attributes.position;
      for (let j = 0; j < p.count; j++) { const v = p.getY(j) / (len * M) + .5; p.setX(j, p.getX(j) * Math.sin(Math.PI * Math.min(1, v * .9 + .1)) * 1.3); p.setZ(j, -Math.abs(p.getX(j)) * .4 + v * v * len * M * .28 * k); p.setY(j, v * len * M * (1 - .25 * k * v)); }
      g.computeVertexNormals(); B.add('la', put(g, x, base, y, 0, 0, 0).applyMatrix4(new Matrix4().makeTranslation(-x * M, -base * M, -y * M)).applyMatrix4(new Matrix4().makeRotationX(tilt * .6)).applyMatrix4(new Matrix4().makeRotationY(t)).applyMatrix4(new Matrix4().makeTranslation(x * M, base * M, y * M)));
    }
  },
};

export function buildFurniture(B, D) {
  B.group = 'do';
  for (const f of D.furn) { const z = f.f && f.k !== 'x' ? D.F1 : 0, L = local(B, f.r, f.face ?? 'y+'); KIND[f.k].call(L, B, L, f, z + f.h[0], z + f.h[1]); }
  kitchen(B, D.bep); closet(B, D.td);
}

function kitchen(B, K) {
  const b = (mat, X0, X1, h0, h1, Z0, Z1, s) => B.box(mat, K.x0 - X1, K.x0 - X0, h0, h1, K.y0 - Z1, K.y0 - Z0, s), c = (mat, X, Z, h0, h1, r, r2) => cyl(B, mat, K.x0 - X, K.y0 - Z, h0, h1, r, r2);
  const G = 2, D = K.d, tall = K.base.find((q) => q[0] === 'K1'), fr = K.base.find((q) => q[0] === 'TL'), E = tall[1], [st0, st1] = K.stone, zEnd = K.sinkz.at(-1);
  const front = (mat, X0, X1, h, d) => b(mat, X0 + G, X1 - G, h[0] + G, h[1] - G, d - 20, d, false);
  // tủ dưới: ngăn kéo theo phương án 2
  b('trang', 0, E, K.kick, st0, 0, D - 20); b('trang', 0, D - 20, K.kick, st0, D - 20, zEnd); b('den', 0, E, 0, K.kick, 0, D - 60); b('den', 0, D - 60, 0, K.kick, D - 60, zEnd - 20);
  front('go', ...K.corner.right, [50, 750], D); b('go', D - 20, D, 52, 748, K.corner.left[0] + G, K.corner.left[1] - G, false);
  for (const [run, [p, q], h] of K.drawers) run === 'chinh' ? front('go', p, q, h, D) : b('go', D - 20, D, h[0] + G, h[1] - G, p + G, q - G, false);
  b('da', 0, E, st0, st1, 0, D); b('da', 0, D, st0, st1, D, zEnd);
  const S = K.sink; for (const [p, q] of [[S.z[0], S.divider - 12], [S.divider + 12, S.z[1]]]) { b('inox', S.x[0], S.x[1], st1, st1 + 4, p, q, false); b('den', S.x[0] + 25, S.x[1] - 25, st1 + 4, st1 + 5, p + 25, q - 25, false); }
  c('inox', S.faucet[0], S.faucet[1], st1, st1 + 300, 13); b('inox', S.faucet[0], S.faucet[0] + 200, st1 + 288, st1 + 306, S.faucet[1] - 10, S.faucet[1] + 10, false);
  const H = K.hob; b('den', H.x[0], H.x[1], st1, st1 + 9, H.z[0], H.z[1], false); for (const [x, z] of H.burners) { c('thep', x, z, st1 + 9, st1 + 34, H.r); c('den', x, z, st1 + 34, st1 + 38, H.r * .5); }
  // kính ốp, dừng ở đỉnh vách thấp
  const [s0, s1] = K.splash; b('kinh_op', 0, E, s0, s1, 0, 8, false); b('kinh_op', 0, 8, s0, s1, 8, K.sinkWall[0], false); b('kinh_op', 0, 8, s0, K.sinkWall[2], K.sinkWall[0], zEnd, false);
  // tủ treo
  const [m0, m1] = K.midY, W = K.midD, O = K.open;
  for (const h of [m0, O.mid - 9, m1 - 18]) b('go', O.x[0], O.x[1], h, h + 18, 8, W); for (const x of [0, O.x[1] - 18]) b('go', x, x + 18, m0, m1, 8, W);
  b('trang', 600, K.hoodX[0], m0, m1, 0, W - 20); b('trang', K.hoodX[1], E, m0, m1, 0, W - 20); b('trang', ...K.hoodX, ...K.hoodCab, 0, W - 20);
  for (const [p, q] of [[600, 700], [700, 1150], [1150, 1600], [2500, E]]) front('trang', p, q, K.midY, W); for (const [p, q] of [[1600, 2050], [2050, 2500]]) front('trang', p, q, K.hoodCab, W);
  b('inox', K.hoodX[0] + 30, K.hoodX[1] - 34, K.hoodBot + 40, K.hoodBot + 110, 10, 500); b('inox', 1760, 2343, K.hoodBot + 110, K.hoodCab[0], 10, 380);
  // tủ kho + tủ lạnh + tủ trên
  b('trang', E, tall[2], K.kick, K.tallY[1], 0, D - 20); b('den', E, tall[2], 0, K.kick, 0, D - 60); front('go', E, tall[2], K.tallY, D);
  b('trang', E, K.run, ...K.overY, 0, D - 20); for (const [p, q] of [[E, tall[2]], [fr[1], fr[1] + 400], [fr[1] + 400, K.run]]) front('trang', p, q, K.overY, D);
  const F = K.fridge, x0 = fr[1] + 30, x1 = fr[2] - 30; b('inox', x0, x1, 40, F.split - 4, F.z[0], F.z[1]); b('inox', x0, x1, F.split + 4, F.y[1], F.z[0], F.z[1]); b('den', x0 + 10, x1 - 10, 0, F.y[1] - 10, F.z[0], F.z[1] - 40); for (const h of [[950, 1230], [1330, 1500]]) b('thep', x0 + 40, x0 + 58, ...h, F.z[1], F.z[1] + 35, false);
  b('trang', 0, K.run, K.topY[0], 2900, 0, K.topD - 20); for (let x = 0; x < K.run - 10; x += K.run / 9) front('trang', x, x + K.run / 9, K.topY, K.topD); b('trang', 0, K.run, K.topY[1], 2900, K.topD - 20, K.topD);
}

function closet(B, C) {
  const b = (mat, X0, X1, h0, h1, Z0, Z1, s) => B.box(mat, C.x0 - X1, C.x0 - X0, h0, h1, C.y0 - Z1, C.y0 - Z0, s), t = C.t, [a0, a1] = C.T2.x, zF = C.T2.z[1], [b0, b1] = C.T1.x, [z0, z1] = C.T1.z;
  const cloth = ['ao1', 'ao2', 'ao3', 'ao4', 'trang'];
  // T2: treo hai tầng; để trống mặt trước vì chưa chốt kính, rèm hay cánh gỗ
  b('go', a0, b1, 0, C.kick, 20, zF - 40); b('go', a0, b1, C.kick, C.kick + t, 0, zF); b('go', a0, b1, C.top - t, C.top, 0, zF); b('trang', a0, b1, C.kick, C.top, 0, 8, false);
  b('go', a0, a0 + t, C.kick, C.top, 0, zF); b('go', C.mid - t / 2, C.mid + t / 2, C.kick, C.top, 0, zF - 90); b('go', a1, a1 + 90, C.kick, C.top, zF - 90, zF); b('go', a0, b1 - t, C.shelf - t, C.shelf, 8, zF - 90);
  b('go', b1 - t, b1, 0, C.top, 0, zF);      // lưng tủ ở góc khuất, phía giường; góc không ngăn vách, thanh treo T2 chạy vào tới đây
  const hang = (p, q, rail, len, k0) => { b('inox', p, q, rail - 12, rail + 12, C.railZ - 12, C.railZ + 12, false); for (let x = p + 40, k = k0; x < q - 50; x += 52, k++) if (k % 9 !== 5) b(cloth[(k * 7) % 5], x, x + 34, rail - len + (k * 53) % 160, rail - 40, C.railZ - 215, C.railZ + 215, false); };
  for (const [p, q, k] of [[a0 + t, C.mid - t / 2, 0], [C.mid + t / 2, b1 - t, 4]]) { hang(p, q, C.railLow, 900, k); hang(p, q, C.railHigh, 860, k + 2); }
  // T1: trên treo đồ dài sau hai cánh gỗ trượt, dưới 6 ngăn kéo
  b('go', b0 + 20, b1, C.kick, C.top, z0, z1); b('go', b0 + 60, b1, 0, C.kick, z0, z1);
  for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) b('trang', b0, b0 + 20, C.drawer[i] + 2, C.drawer[i + 1] - 2, C.t1z[j] + 3, C.t1z[j + 1] - 3, false);
  C.t1doors.forEach(([p, q], i) => b('go', b0 + i * 22 - 24, b0 + i * 22 - 4, ...C.t1doorY, p, q, false));
  // tủ sát trần + gương
  b('trang', a0, b1, C.top, C.loft, 0, zF - 20); b('trang', b0 + 20, b1, C.top, C.loft, zF - 20, z1);
  for (let i = 0; i < 4; i++) b('trang', a0 + a1 / 4 * i + 2, a0 + a1 / 4 * (i + 1) - 2, C.top + 3, C.loft - 3, zF - 20, zF, false); for (const [p, q] of [[z0, 1140], [1140, z1]]) b('trang', b0, b0 + 20, C.top + 3, C.loft - 3, p + 2, q - 2, false);
  b('guong', 0, 10, ...C.mirror.y, ...C.mirror.z, false); b('thep', 0, 6, C.mirror.y[0] - 12, C.mirror.y[1] + 12, C.mirror.z[0] - 12, C.mirror.z[1] + 12, false);
}

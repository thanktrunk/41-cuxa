// Đồ đạc dựng đơn giản để đọc không gian; bếp và khu thay đồ lấy đúng kích thước đã thiết kế.
import { Shape, ExtrudeGeometry, SplineCurve, LatheGeometry, Vector2, CylinderGeometry, SphereGeometry, TorusGeometry, PlaneGeometry, Matrix4, Euler, Quaternion, Vector3 } from 'three';

const M = .001, put = (g, x, h, y, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) => g.applyMatrix4(new Matrix4().compose(new Vector3(x * M, h * M, y * M), new Quaternion().setFromEuler(new Euler(rx, ry, rz)), new Vector3(sx, sy, sz)));
const cyl = (B, mat, x, y, h0, h1, r, r2 = r) => B.add(mat, put(new CylinderGeometry(r * M, r2 * M, (h1 - h0) * M, 24), x, (h0 + h1) / 2, y));

/** Thanh tròn nối hai điểm (mét), bán kính mm. */
const rod = (B, mat, a, b, r, r2 = r) => { const d = b.clone().sub(a); B.add(mat, new CylinderGeometry(r2 * M, r * M, d.length(), 14).applyMatrix4(new Matrix4().compose(a.clone().add(b).multiplyScalar(.5), new Quaternion().setFromUnitVectors(new Vector3(0, 1, 0), d.normalize()), new Vector3(1, 1, 1)))); };

/** Bộ dựng xe máy: u từ đầu xe ra sau, h từ mặt sân, s lệch ngang so với tim xe. Đầu xe quay về phía cổng (x nhỏ). */
function bike(B, [x0, y0, x1, y1], z) {
  const yc = (y0 + y1) / 2, P = (u, h, s = 0) => new Vector3((x0 + u) * M, (z + h) * M, (yc + s) * M);
  const tube = (mat, a, b, r, r2) => rod(B, mat, P(...a), P(...b), r, r2), pair = (mat, a, b, r, r2) => { for (const k of [-1, 1]) tube(mat, [a[0], a[1], a[2] * k], [b[0], b[1], b[2] * k], r, r2); };
  // khối thân: biên dạng nhìn ngang, bo cạnh
  const hull = (mat, pts, wide, { s = 0, bevel = 28, round = true } = {}) => {
    const v = pts.map(([u, h]) => new Vector2(u * M, h * M)), g = new ExtrudeGeometry(new Shape(round ? new SplineCurve([...v, v[0]]).getPoints(64).slice(0, -1) : v), { depth: (wide - 2 * bevel) * M, bevelThickness: bevel * M, bevelSize: bevel * M, bevelOffset: -bevel * M, bevelSegments: 4 });
    B.add(mat, g.applyMatrix4(new Matrix4().makeTranslation(x0 * M, z * M, (yc + s - wide / 2 + bevel) * M)));
  };
  const blob = (mat, p, a, b, c) => B.add(mat, new SphereGeometry(M, 20, 14).applyMatrix4(new Matrix4().compose(P(...p), new Quaternion(), new Vector3(a, b, c))));
  const wheel = (u, R, t, spokes) => {
    const at = (g) => g.applyMatrix4(new Matrix4().setPosition(P(u, R)));
    B.add('lop', at(new TorusGeometry((R - t) * M, t * M, 14, 40))); B.add('inox', at(new TorusGeometry((R - 2 * t) * M, 11 * M, 8, 40)));
    tube('thep', [u, R, -48], [u, R, 48], 42); for (let i = 0; i < spokes; i++) { const a = i / spokes * Math.PI * 2; tube('inox', [u, R, 0], [u + Math.cos(a) * (R - 2 * t), R + Math.sin(a) * (R - 2 * t), 0], 13, 9); }
  };
  const guard = (mat, u, R, a0, a1, wide) => { const p = []; for (let i = 0; i <= 14; i++) p.push([a0 + (a1 - a0) * i / 14, R + 32]); for (let i = 14; i >= 0; i--) p.push([a0 + (a1 - a0) * i / 14, R + 12]); hull(mat, p.map(([a, r]) => [u + Math.cos(a * Math.PI / 180) * r, R + Math.sin(a * Math.PI / 180) * r]), wide, { bevel: 4, round: false }); };
  const bars = (u, h) => { pair('thep', [u, h, 60], [u + 50, h + 15, 220], 13); pair('lop', [u + 50, h + 15, 215], [u + 75, h + 12, 335], 18); pair('thep', [u + 40, h + 15, 200], [u + 25, h + 135, 255], 6); for (const k of [-1, 1]) blob('lop', [u + 22, h + 165, k * 270], 14, 42, 62); };
  B.solids.push({ mat: 'lop', group: B.group, hide: 1, xh: [], box: [x0, x1, z, z + 1000, yc - 230, yc + 230] });
  return { tube, pair, hull, blob, wheel, guard, bars };
}

/** Khung riêng của món đồ: u ngang (0..w), v từ lưng ra mặt trước (0..d). */
function local(B, r, face) {
  const [x0, y0, x1, y1] = r, lie = face[0] === 'y', w = lie ? x1 - x0 : y1 - y0, d = lie ? y1 - y0 : x1 - x0;
  const pt = { 'y+': (u, v) => [x0 + u, y0 + v], 'y-': (u, v) => [x1 - u, y1 - v], 'x+': (u, v) => [x0 + v, y1 - u], 'x-': (u, v) => [x1 - v, y0 + u] }[face];
  const box = (mat, u0, u1, h0, h1, v0, v1, solid) => { const [a, b] = pt(u0, v0), [c, e] = pt(u1, v1); B.box(mat, Math.min(a, c), Math.max(a, c), h0, h1, Math.min(b, e), Math.max(b, e), solid); };
  return { w, d, box, pt };
}
/** Khối phẳng cắt theo biên dạng (u, h), dày từ v0 tới v1. */
const carve = (B, pt) => (mat, uh, v0, v1) => {
  const o = pt(0, 0), a = pt(1, 0), b = pt(0, 1), g = new ExtrudeGeometry(new Shape(uh.map(([u, h]) => new Vector2(u * M, h * M))), { depth: (v1 - v0) * M, bevelEnabled: false }), [x, y] = pt(0, v0);
  B.add(mat, g.applyMatrix4(new Matrix4().makeBasis(new Vector3(a[0] - o[0], 0, a[1] - o[1]), new Vector3(0, 1, 0), new Vector3(b[0] - o[0], 0, b[1] - o[1])).setPosition(x * M, 0, y * M)));
};
/** Tấm khảm xà cừ dựng đứng: k 0, 1 chọn ô hoa văn. */
const inlay = (B, pt, face, u, h, v, w, t, k) => {
  const [x, y] = pt(u, v), g = new PlaneGeometry(w * M, t * M), q = g.attributes.uv; for (let i = 0; i < q.count; i++) q.setXY(i, (k + q.getX(i)) / 4, .5 + q.getY(i) / 2);
  B.add('kham', put(g, x, h, y, 0, { 'y+': 0, 'y-': Math.PI, 'x+': Math.PI / 2, 'x-': -Math.PI / 2 }[face]));
};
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
  // ghế salon gỗ kiểu thập niên 1990: mặt ngồi liền tấm, chân quỳ, lưng ghép ô khảm xà cừ, đỉnh lưng uốn, tay vịn cuộn đầu
  salon(B, { box, w, d, pt }, f, z, z1) {
    const G = 'go_den', cut = carve(B, pt), P = (u, v, h) => { const [x, y] = pt(u, v); return new Vector3(x * M, h * M, y * M); }, seat = z + 430;
    box(G, 0, w, seat - 45, seat, 20, d); box(G, 40, w - 40, z + 330, seat - 45, 50, d - 40);
    for (const s of [0, 1]) { const m = (u) => s ? w - u : u; for (const [v0, v1] of [[30, 95], [d - 90, d - 25]]) cut(G, [[15, 385], [130, 385], [105, 300], [80, 200], [72, 90], [95, 30], [95, 0], [20, 0], [22, 100], [8, 240]].map(([u, h]) => [m(u), z + h]), v0, v1); }
    const k = f.n * 2 + 1, half = []; for (let i = 0; i <= k * 2; i++) { const u = 70 + (w - 140) * i / (k * 2); half.push([u, z + 330 - (i % 2 ? 48 : 12)]); } cut(G, [[70, z + 335], ...half, [w - 70, z + 335]], d - 60, d - 42);      // yếm dưới mặt ngồi
    for (const u of [0, w - 65]) box(G, u, u + 65, seat, z1 - 60, 20, 80);
    box(G, 65, w - 65, seat + 40, seat + 85, 28, 72); box(G, 65, w - 65, z1 - 130, z1 - 75, 28, 72);
    const top = []; for (let i = 0; i <= 48; i++) { const t = i / 48, c = Math.sin(t * Math.PI); top.push([w * t, z1 - 45 + 75 * c ** 3 + 18 * Math.abs(Math.sin(t * Math.PI * 3))]); } cut(G, [[0, z1 - 78], ...top, [w, z1 - 78]], 24, 76);
    const h0 = seat + 85, h1 = z1 - 130, s = (w - 130) / f.n;
    for (let i = 0; i < f.n; i++) {
      const a = 65 + s * i, b = a + s, c = (a + b) / 2, pw = Math.min(460, s - 170); if (i) box(G, a - 22, a + 22, h0, h1, 28, 72);
      box(G, c - pw / 2, c + pw / 2, h0, h1, 36, 62); inlay(B, pt, f.face, c, (h0 + h1) / 2, 64, pw - 20, h1 - h0 - 20, i % 2);
      for (const e of [-1, 1]) for (const q of [.33, .72]) rod(B, G, P(c + e * (pw / 2 + (s / 2 - pw / 2) * q), 50, h0), P(c + e * (pw / 2 + (s / 2 - pw / 2) * q), 50, h1), 11);
    }
    for (const u of [34, w - 34]) {
      rod(B, G, P(u, 60, seat + 265), P(u, d - 110, seat + 225), 27); rod(B, G, P(u, d - 125, seat), P(u, d - 125, seat + 225), 22); for (const v of [220, 340, 460]) if (v < d - 180) rod(B, G, P(u, v, seat), P(u, v, seat + 245), 11);
      const [x, y] = pt(u, d - 105); B.add(G, put(new CylinderGeometry(.058, .058, .07, 28), x, seat + 200, y, f.face[0] === 'y' ? 0 : Math.PI / 2, 0, f.face[0] === 'y' ? Math.PI / 2 : 0));
    }
  },
  // đôn vuông cùng bộ: chân quỳ, yếm quanh, mặt khảm
  donvuong(B, { box, w, d, pt }, f, z0, z1) {
    const G = 'go_den', cut = carve(B, pt), H = z1 - z0 - 35; box(G, 0, w, z1 - 35, z1, 0, d); box(G, 30, w - 30, z1 - 105, z1 - 35, 30, d - 30); box(G, 50, w - 50, z0 + 90, z0 + 110, 50, d - 50);
    for (const s of [0, 1]) for (const [v0, v1] of [[18, 68], [d - 68, d - 18]]) cut(G, [[14, 1], [105, 1], [84, .76], [64, .5], [58, .2], [74, .07], [74, 0], [14, 0], [16, .24], [6, .6]].map(([u, k]) => [s ? w - u : u, z0 + k * H]), v0, v1);
    const [x, y] = pt(w / 2, d / 2), g = new PlaneGeometry((w - 24) * M, (d - 24) * M), q = g.attributes.uv; for (let i = 0; i < q.count; i++) q.setXY(i, .5 + q.getX(i) / 4, .5 + q.getY(i) / 2); B.add('kham', put(g, x, z1 + 1.5, y, -Math.PI / 2));
  },
  // máy lọc nước nóng lạnh: hốc lấy nước ở nửa trên, vòi nóng đỏ, vòi lạnh xanh
  locnuoc(B, { box, w, d }, f, z0, z1) {
    const a = z1 - 420, b = z1 - 150;
    box('den', 15, w - 15, z0, z0 + 30, 15, d - 30); box('su', 0, w, z0 + 30, a, 0, d); box('su', 0, w, b, z1, 0, d); box('su', 0, w, a, b, 0, d - 130); for (const u of [0, w - 25]) box('su', u, u + 25, a, b, d - 130, d);
    box('den', 25, w - 25, a, b, d - 130, d - 126, false); box('inox', 40, w - 40, a, a + 12, d - 120, d - 8, false); box('den', 30, w - 30, b + 25, z1 - 25, d, d + 3, false);
    [['den_do', w * .33], ['ao_me', w * .67]].forEach(([mat, u]) => { box('inox', u - 12, u + 12, b - 60, b, d - 85, d - 60, false); box(mat, u - 20, u + 20, b - 22, b - 6, d - 60, d - 25, false); box(mat, u - 9, u + 9, z1 - 85, z1 - 67, d + 3, d + 5, false); });
    box('trang', 12, w - 12, z0 + 60, a - 30, d, d + 6, false); box('thep', w - 50, w - 40, z0 + 420, z0 + 560, d + 6, d + 14, false);
  },
  // bàn trà: mặt gỗ, ngăn dưới, khay với ấm và bốn chén
  banche(B, { box, w, d, pt }, f, z0, z1) {
    const G = 'go_den', cut = carve(B, pt); box(G, 0, w, z1 - 40, z1, 0, d); box(G, 45, w - 45, z1 - 110, z1 - 40, 45, d - 45); box(G, 80, w - 80, z0 + 110, z0 + 132, 80, d - 80);
    for (const s of [0, 1]) for (const [v0, v1] of [[30, 95], [d - 95, d - 30]]) cut(G, [[25, 440], [135, 440], [108, 340], [84, 220], [76, 90], [98, 30], [98, 0], [24, 0], [26, 100], [14, 260]].map(([u, h]) => [s ? w - u : u, z0 + h * (z1 - z0 - 40) / 440]), v0, v1);
    { const [x, y] = pt(w / 2, d / 2), g = new PlaneGeometry((w - 60) * M, (d - 60) * M), q = g.attributes.uv; for (let i = 0; i < q.count; i++) q.setY(i, q.getY(i) / 2); B.add('kham', put(g, x, z1 + 1.5, y, -Math.PI / 2)); }
    const m = w / 2, c = d / 2, at = (u, v, h) => { const [x, y] = pt(u, v); return new Vector3(x * M, (z1 + h) * M, y * M); };
    box('go_den', m - 230, m + 230, z1 + 2, z1 + 15, c - 150, c + 150, false);
    B.add('su', new SphereGeometry(.065, 24, 16).applyMatrix4(new Matrix4().compose(at(m, c, 70), new Quaternion(), new Vector3(1, .85, 1)))); B.add('su', new SphereGeometry(.012, 12, 8).applyMatrix4(new Matrix4().setPosition(at(m, c, 132)))); rod(B, 'su', at(m + 50, c, 60), at(m + 115, c, 110), 12, 7);
    for (const [u, v] of [[-160, -80], [-160, 80], [160, -90], [160, 90]]) rod(B, 'su', at(m + u, c + v, 15), at(m + u, c + v, 60), 20, 32);
  },
  // kệ thờ gia tiên treo tường: hai khung ảnh để trống, bát hương, đôi chân nến, bình hoa, đĩa quả
  giatien(B, { box, w, d, pt }, f, z0, z1) {
    box('go_dam', 0, w, z1 - 30, z1, 0, d); box('go', 20, w - 20, z0, z1 - 30, 0, d - 30); box('go_dam', w / 2 - 3, w / 2 + 3, z0 + 10, z1 - 36, d - 30, d - 26, false);
    for (const u of [90, w - 120]) { box('go_dam', u, u + 30, z0 - 200, z0, 0, 30); box('go_dam', u, u + 30, z0 - 30, z0, 30, d - 90); const p = (v, h) => { const [x, y] = pt(u + 15, v); return new Vector3(x * M, h * M, y * M); }; rod(B, 'go_dam', p(20, z0 - 180), p(d - 110, z0 - 20), 13); }
    const at = (u, v) => pt(u, v), lathe = (mat, u, v, prof) => { const [x, y] = at(u, v); B.add(mat, new LatheGeometry(prof.map(([r, h]) => new Vector2(r * M, h * M)), 28).applyMatrix4(new Matrix4().makeTranslation(x * M, z1 * M, y * M))); };
    for (const u of [w / 2 - 170, w / 2 + 170]) { box('go_thanh_gia', u - 125, u + 125, z1, z1 + 330, 25, 45); box('su', u - 105, u + 105, z1 + 20, z1 + 310, 45, 48, false); box('ao2', u - 80, u + 80, z1 + 45, z1 + 285, 48, 50, false); }
    lathe('su', w / 2, 300, [[0, 0], [45, 0], [50, 12], [82, 60], [88, 105], [78, 118], [70, 112], [0, 108]]);
    for (const [du, dv] of [[-14, 0], [0, 10], [14, -4]]) { const [x, y] = at(w / 2 + du, 300 + dv); cyl(B, 'xe_do', x, y, z1 + 105, z1 + 270, 2); }
    for (const u of [w / 2 - 200, w / 2 + 200]) { lathe('vang', u, 300, [[0, 0], [42, 0], [40, 10], [12, 22], [10, 95], [26, 108], [26, 116], [0, 116]]); const [x, y] = at(u, 300); cyl(B, 'su', x, y, z1 + 116, z1 + 215, 11); }
    lathe('su', 110, 250, [[0, 0], [38, 0], [62, 60], [58, 120], [28, 175], [34, 215], [28, 215], [0, 150]]);
    for (let i = 0; i < 9; i++) { const t = i * 2.4, r = 20 + i * 6, [x, y] = at(110, 250), a = new Vector3(x * M, (z1 + 190) * M, y * M), b = new Vector3((x + Math.cos(t) * r) * M, (z1 + 340 - i * 9) * M, (y + Math.sin(t) * r) * M); rod(B, 'la', a, b, 3); B.add('vang', new SphereGeometry(.024, 12, 8).applyMatrix4(new Matrix4().setPosition(b))); }
    lathe('su', w - 120, 270, [[0, 0], [45, 0], [48, 25], [105, 45], [100, 50], [0, 34]]);
    for (const [du, dv, h, m] of [[-42, 0, 78, 'den_do'], [38, 26, 78, 'den_do'], [20, -40, 78, 'vang'], [0, 0, 132, 'den_do']]) { const [x, y] = at(w - 120 + du, 270 + dv); B.add(m, new SphereGeometry(.037, 18, 12).applyMatrix4(new Matrix4().makeTranslation(x * M, (z1 + h) * M, y * M))); }
  },
  // Thánh Giá ở giữa, Đức Mẹ bên trái, Thánh Giuse bên phải (nhìn từ phòng khách); u ngang hốc, v từ lưng hốc ra ngoài
  tuongtho(B, { box, w, pt }, f, z0) {
    const P = (u, h, v) => { const [x, y] = pt(u, v); return new Vector3(x * M, h * M, y * M); };
    const limb = (...q) => rod(B, ...q);
    const ball = (mat, p, r, sy = 1) => B.add(mat, new SphereGeometry(r * M, 20, 14).applyMatrix4(new Matrix4().compose(p, new Quaternion(), new Vector3(1, sy, 1))));
    const H = f.statue, V = 95;
    const turn = (mat, u, prof, open) => B.add(mat, new LatheGeometry(prof.map(([r, h]) => new Vector2(r * H * M, h * H * M)), 36, open ? Math.PI * 1.5 + open / 2 : 0, Math.PI * 2 - (open ?? 0)).applyMatrix4(new Matrix4().compose(P(u, z0, V), new Quaternion(), new Vector3(.8, 1, 1))));
    const robe = [[0, 0], [.15, 0], [.145, .05], [.115, .35], [.1, .55], [.118, .7], [.085, .79], [.034, .83], [.03, .87]];
    for (const [u, who] of [[w * .2, 'me'], [w * .8, 'giuse']]) {
      const at = (du, h, dv) => P(u + du * H, z0 + h * H, V + dv * H), me = who === 'me', cloak = me ? 'ao_me' : 'ao_giuse';
      box('go_dam', u - 115, u + 115, z0 - 35, z0, 0, 190); box('go_dam', u - 60, u + 60, z0 - 95, z0 - 35, 0, 90);
      turn(me ? 'su' : 'ao2', u, robe); ball('da_tuong', at(0, .905, 0), .058 * H, 1.2);
      turn(cloak, u, [[.17, .02], [.135, .35], [.12, .55], [.136, .7], [.1, .8], ...(me ? [[.078, .85], [.078, .92], [.055, .975], [.001, .992]] : [[.06, .83]])], me ? 1.7 : 1.9);
      for (const s of [-1, 1]) limb(cloak, at(s * .115, .71, .01), at(s * .025, .62, .125), .034 * H, .026 * H);
      limb('da_tuong', at(0, .62, .125), at(0, .69, .115), .024 * H, .01 * H);
      if (me) { for (let i = 0; i < 12; i++) { const t = i / 12 * Math.PI * 2; ball('vang', at(Math.cos(t) * .11, 1.0 + Math.sin(t) * .03, -.02 + Math.sin(t) * .06), 5); } }
      else {
        ball('toc', at(0, .925, -.014), .061 * H, 1.1); ball('toc', at(0, .868, .028), .036 * H, 1.2);
        limb('go_thanh_gia', at(.16, .02, .07), at(.13, .98, .07), 5); for (const [a, b] of [[0, 1.0], [-.03, .97], [.03, .98], [.005, .94]]) ball('su', at(.13 + a, b, .08), 12);
      }
    }
    const c = w / 2, [h0, h1] = f.cross, hb = h0 + (h1 - h0) * .7, q = (du, h, v) => P(c + du, h, v);
    box('go_thanh_gia', c - 24, c + 24, h0, h1, 0, 26); box('go_thanh_gia', c - 260, c + 260, hb - 24, hb + 24, 0, 26.5);
    limb('su', q(0, hb - 215, 44), q(0, hb - 40, 46), 25, 38); limb('ao2', q(0, hb - 265, 46), q(0, hb - 200, 46), 36, 31);
    for (const s of [-1, 1]) { limb('su', q(s * 30, hb - 45, 46), q(s * 215, hb + 8, 36), 13, 9); limb('su', q(s * 15, hb - 255, 46), q(s * 10, hb - 390, 58), 18, 13); limb('su', q(s * 10, hb - 390, 58), q(s * 4, hb - 520, 38), 13, 9); }
    ball('su', q(8, hb + 8, 54), 27, 1.25); ball('toc', q(8, hb + 18, 46), 28, 1.1); box('trang', c - 42, c + 42, h1 - 75, h1 - 45, 26, 30, false);
  },
  ban(B, { box, w, d }, f, z0, z1) { box('go', 0, w, z1 - 35, z1, 0, d); for (const u of [50, w - 100]) for (const v of [50, d - 100]) box('go', u, u + 50, z0, z1 - 35, v, v + 50); },
  // xe số: bánh lớn, yếm hẹp, ống xả bên phải
  jupiter(B, L, f, z) {
    const { tube, pair, hull, blob, wheel, guard, bars } = bike(B, f.r, z), C = 'xe_den';
    wheel(290, 285, 38, 6); wheel(1550, 285, 42, 6); guard(C, 290, 285, 25, 150, 110); guard('lop', 1550, 285, 15, 120, 120);
    pair('inox', [290, 285, 62], [440, 800, 62], 17); hull(C, [[425, 850], [520, 880], [590, 720], [650, 520], [740, 340], [640, 300], [550, 440], [470, 640]], 320); hull('lop', [[560, 760], [610, 690], [690, 480], [760, 350], [735, 340], [650, 500], [580, 690]], 270, { bevel: 8 });
    hull(C, [[355, 905], [410, 990], [520, 1015], [575, 950], [520, 875], [420, 850]], 210, { bevel: 45 }); blob('kinh_op', [372, 922, 0], 34, 44, 78); for (const k of [-1, 1]) blob('vang', [425, 800, k * 105], 26, 22, 40); bars(490, 990);
    hull(C, [[620, 500], [760, 545], [900, 610], [1000, 700], [1300, 750], [1600, 790], [1870, 850], [1850, 770], [1650, 680], [1400, 570], [1150, 450], [900, 390], [680, 390]], 200);
    hull('lop', [[880, 715], [1000, 765], [1200, 775], [1420, 825], [1660, 850], [1690, 815], [1450, 760], [1150, 715], [950, 680]], 250, { bevel: 22 });
    hull('thep', [[700, 250], [700, 370], [880, 410], [1090, 380], [1120, 250], [960, 185], [780, 190]], 230); tube('inox', [720, 320, 0], [610, 335, 0], 55, 48);
    pair('thep', [1070, 330, 95], [1550, 285, 95], 18); pair('inox', [1510, 320, 118], [1400, 650, 108], 20, 26); pair('lop', [830, 265, 90], [830, 265, 250], 14); pair('lop', [1230, 330, 100], [1230, 330, 230], 12);
    tube('inox', [760, 230, 90], [1200, 215, 140], 17); tube('thep', [1200, 215, 145], [1800, 370, 150], 36, 48); pair('thep', [1100, 230, 70], [1190, 12, 130], 11);
    blob('den_do', [1868, 800, 0], 26, 34, 70); pair('thep', [1520, 800, 95], [1820, 895, 85], 10); tube('thep', [1820, 895, -85], [1820, 895, 85], 10); hull('trang', [[1850, 560], [1860, 560], [1880, 700], [1870, 700]], 190, { bevel: 2, round: false }); hull('lop', [[1740, 700], [1850, 760], [1885, 700], [1860, 520], [1845, 520], [1850, 660]], 130, { bevel: 6, round: false });
  },
  // xe tay ga: bánh nhỏ, sàn để chân phẳng, thân sau lớn
  lead(B, L, f, z) {
    const { tube, pair, hull, blob, wheel, guard, bars } = bike(B, f.r, z), C = 'xe_do';
    wheel(245, 235, 45, 5); wheel(1515, 220, 50, 5); guard(C, 245, 235, 5, 160, 130); pair('thep', [245, 235, 68], [400, 640, 68], 18);
    hull(C, [[325, 560], [350, 760], [420, 930], [520, 950], [570, 800], [575, 560], [620, 330], [560, 270], [500, 400], [420, 490]], 400, { bevel: 60 }); hull('lop', [[545, 880], [590, 780], [600, 560], [640, 340], [620, 330], [575, 560], [560, 780]], 340, { bevel: 7 });
    hull(C, [[350, 965], [410, 1035], [540, 1060], [600, 1005], [550, 935], [430, 915]], 260, { bevel: 45 }); blob('kinh_op', [372, 975, 0], 36, 36, 92); for (const k of [-1, 1]) blob('kinh_op', [365, 740, k * 118], 24, 52, 34); bars(520, 1020);
    hull('lop', [[560, 255], [560, 325], [930, 325], [930, 255]], 370, { bevel: 14, round: false }); hull(C, [[540, 215], [560, 275], [950, 275], [980, 215]], 330, { bevel: 14, round: false });
    hull(C, [[870, 300], [885, 520], [920, 690], [1080, 750], [1450, 785], [1790, 850], [1815, 760], [1700, 610], [1520, 500], [1300, 400], [1100, 300]], 370, { bevel: 65 });
    hull('lop', [[880, 720], [960, 780], [1180, 795], [1430, 845], [1660, 865], [1690, 825], [1420, 775], [1100, 725], [930, 690]], 330, { bevel: 26 });
    hull('thep', [[1080, 190], [1090, 300], [1420, 330], [1610, 280], [1610, 170], [1350, 145]], 130, { s: -125 }); tube('thep', [1220, 215, 130], [1420, 220, 145], 20); tube('thep', [1400, 225, 150], [1760, 290, 150], 52, 56); tube('inox', [1755, 289, 150], [1768, 291, 150], 40);
    pair('inox', [1560, 270, 105], [1500, 560, 105], 20, 26); pair('thep', [1180, 220, 60], [1250, 12, 120], 12);
    pair('inox', [1600, 850, 120], [1800, 905, 95], 12); tube('inox', [1800, 905, -95], [1800, 905, 95], 12); blob('den_do', [1795, 775, 0], 24, 38, 110); hull('lop', [[1690, 620], [1790, 700], [1815, 660], [1790, 430], [1775, 430], [1770, 600]], 140, { bevel: 6, round: false }); hull('trang', [[1782, 470], [1792, 470], [1812, 610], [1802, 610]], 190, { bevel: 2, round: false });
  },
  // bàn sát tường: màn hình 27 inch, bàn phím, chuột ở giữa; thùng máy dưới bàn
  maytinh(B, { box, w, d }, f, z0, z1) {
    const m = w / 2; box('go', 0, w, z1 - 35, z1, 0, d); for (const u of [0, w - 35]) box('go', u, u + 35, z0, z1 - 35, 20, d - 20); box('go', 35, w - 35, z1 - 335, z1 - 35, 20, 38);
    box('thep', m - 120, m + 120, z1, z1 + 12, 90, 270, false); box('thep', m - 25, m + 25, z1 + 12, z1 + 260, 120, 140, false);
    box('thep', m - 307, m + 307, z1 + 120, z1 + 480, 140, 170); box('den', m - 299, m + 299, z1 + 130, z1 + 472, 170, 173, false);
    box('thep', m - 220, m + 220, z1, z1 + 20, 380, 510, false); box('trang', m - 210, m + 210, z1 + 20, z1 + 25, 390, 500, false); box('den', m + 280, m + 342, z1, z1 + 32, 390, 495, false);
    box('den', w - 300, w - 90, z0 + 20, z0 + 470, 70, 500); box('inox', w - 205, w - 185, z0 + 420, z0 + 440, 500, 503, false);
  },
  ghe(B, { box, w, d }, f, z0, z1) { for (const u of [20, w - 50]) for (const v of [20, d - 50]) box('go_dam', u, u + 30, z0, z0 + 430, v, v + 30, false); box('go_dam', 10, w - 10, z0 + 430, z0 + 455, 10, d - 10); box('go_dam', 20, 50, z0 + 455, z1, 20, 45, false); box('go_dam', w - 50, w - 20, z0 + 455, z1, 20, 45, false); box('go_dam', 20, w - 20, z1 - 190, z1, 20, 40); },
  lavabo(B, { box, w, d }, f, z0, z1) {
    box('da', 0, w, z1 - 40, z1, 0, d > 700 ? d : d); box('go', 20, w - 20, z1 - 400, z1 - 40, 20, d - 20);
    cyl(B, 'su', f.c[0], f.c[1], z1, z1 + 130, 205, 160); cyl(B, 'den', f.c[0], f.c[1], z1 + 131, z1 + 133, 165);
  },
  // gương tròn gắn tường, đèn thanh trên mép gương hắt xuống; nguồn sáng thật đặt ở main.js
  guongden(B, { box, w, d, pt }, f, z0, z1) {
    for (const [mat, r, v0, v1] of [['nhom', w / 2, 0, 20], ['guong', w / 2 - 12, 20, 22]]) { const [x, y] = pt(w / 2, (v0 + v1) / 2); B.add(mat, put(new CylinderGeometry(r * M, r * M, (v1 - v0) * M, 72), x, (z0 + z1) / 2, y, Math.PI / 2)); }
    box('nhom', 70, w - 70, z1 + 9, z1 + 35, 0, d, false); box('den_sang', 85, w - 85, z1 + 5, z1 + 9, 45, d - 10, false);
  },
  voisen(B, { box, w, pt }, f, z) { const m = w / 2; cyl(B, 'inox', ...pt(m, 32), z + 950, z + 2100, 11); box('inox', m - 9, m + 9, z + 2085, z + 2100, 20, 330, false); cyl(B, 'inox', ...pt(m, 330), z + 2070, z + 2084, 110); box('inox', m - 110, m + 110, z + 940, z + 985, 0, 50, false); },
  kinh(B, L, f, z0, z1) { const [a, b, c, d] = f.r; B.box('kinh', a, c, z0 + 10, z1, b, d); B.box('thep', a - 6, c + 6, z0, z0 + 14, b, d, false); B.box('thep', a - 6, c + 6, z1, z1 + 14, b, d, false); },
  xi(B, { box, w, d, pt }, f, z) {
    box('su', 20, w - 20, z + 380, z + 780, 0, 180); box('su', 10, w - 10, z + 780, z + 810, 0, 190); box('su', 90, w - 90, z, z + 380, 60, 460);
    const [x, y] = pt(w / 2, 420); B.add('su', put(new CylinderGeometry(.19, .12, .4, 28), x, z + 200, y, 0, 0, 0, 1, 1, 1.3)); B.add('su', put(new CylinderGeometry(.2, .2, .03, 28), x, z + 415, y, 0, 0, 0, 1, 1, 1.3));
  },
  giuong(B, { box, w, d }, f, z0, z1) {
    box('go', 0, w, z0, z1, 0, 60); box('go', 0, w, z0 + 60, z0 + 280, 60, d); box('nem', 25, w - 25, z0 + 280, z0 + 480, 70, d - 20); box('chan', 10, w - 10, z0 + 300, z0 + 510, d * .38, d - 5);
    box('trang', 10, w - 10, z0 + 480, z0 + 520, d * .33, d * .38); for (const u of f.n === 1 ? [w / 2 - 300] : [90, w / 2 + 50]) box('trang', u, u + (f.n === 1 ? 600 : w / 2 - 140), z0 + 480, z0 + 600, 110, 510);
  },
  // bang = 1: bằng khen, khung mảnh không viền giấy, tấm hình 2 x 2 ô khổ A ngang
  // tranh treo tường: ds = [u, cao độ đáy, rộng, cao, số hình trong tấm 4 x 4, kiểu khung]; ảnh cắt giữa ô cho vừa tỷ lệ
  tranh(B, { box, pt }, f) {
    for (const [u, h, w, t, k, style] of f.ds) {
      const F = 20, m = f.bang ? 0 : w > 600 ? 60 : 40, mat = f.bang ? ['vang', 'go_thanh_gia', 'vang'][style] : ['go_thanh_gia', 'den', 'go'][style], a = w - 2 * F - 2 * m, b = t - 2 * F - 2 * m, [x, y] = pt(u + w / 2, 21);
      box(mat, u, u + F, h, h + t, 0, 28, false); box(mat, u + w - F, u + w, h, h + t, 0, 28, false); box(mat, u + F, u + w - F, h, h + F, 0, 28, false); box(mat, u + F, u + w - F, h + t - F, h + t, 0, 28, false);
      box('su', u + F, u + w - F, h + F, h + t - F, 0, 20, false);
      const g = new PlaneGeometry(a * M, b * M), q = g.attributes.uv, big = Math.max(a, b), sx = a / big * .24, sy = b / big * .24, cx = (k % 4 + .5) / 4, cy = 1 - (Math.floor(k / 4) + .5) / 4;
      if (f.bang) for (let i = 0; i < q.count; i++) q.setXY(i, (k % 2 + .002 + q.getX(i) * .996) / 2, ((k >> 1) % 2 + .002 + q.getY(i) * .996) / 2);
      else for (let i = 0; i < q.count; i++) q.setXY(i, cx + (q.getX(i) - .5) * sx, cy + (q.getY(i) - .5) * sy);
      B.add(f.bang ? 'bang_khen' : 'tranh', put(g, x, h + t / 2, y, 0, f.face === 'y-' ? Math.PI : 0));
    }
  },
  // kệ gắn tường để đồ giặt
  ketreo(B, { box, w, d, pt }, f, z0, z1) {
    const V = (u, v, h) => { const [x, y] = pt(u, v); return new Vector3(x * M, h * M, y * M); };
    box('nhom', 0, w, z0, z1, 0, d); box('nhom', 0, w, z1, z1 + 40, d - 15, d, false);
    for (const u of [60, w - 60]) { box('nhom', u - 15, u + 15, z0 - 260, z0, 0, 15); rod(B, 'nhom', V(u, 12, z0 - 235), V(u, d - 40, z0 - 8), 10); }
    [['ao_me', 260], ['trang', 230], ['chan', 280]].forEach(([m, h], i) => { const [x, y] = pt(90 + i * 125, 180); cyl(B, m, x, y, z1, z1 + h - 40, 50, 46); cyl(B, 'trang', x, y, z1 + h - 40, z1 + h, 22); });
    box('ao2', 430, 730, z1, z1 + 200, 50, 300, false);
  },
  // giàn phơi kéo lên xuống: z0 = cao thanh phơi, z1 = đáy hai xà đỡ; tay quay gắn tường cuối nhà
  gianphoi(B, { box, w, d, pt }, f, z0, z1) {
    const V = (u, v, h) => { const [x, y] = pt(u, v); return new Vector3(x * M, h * M, y * M); }, ends = [250, w - 250], K = .88;
    for (const u of ends) box('nhom', u - 20, u + 20, z1, z1 + 60, 0, d + 100, false);      // một đầu bắt tường cuối nhà, đầu kia bắt dưới mép sàn
    for (const [n, R] of [[0, 250], [1, 750]]) {
      rod(B, 'inox', V(100, R, z0), V(w - 100, R, z0), 14);
      for (const u of ends) { rod(B, 'thep', V(u, R, z0), V(u, R, z1), 2.5); rod(B, 'nhom', V(u - 14, R, z1 - 18), V(u + 14, R, z1 - 18), 22); }
      // áo quần: mỗi món nằm trong mặt phẳng vuông góc với thanh phơi
      const flat = (mat, u, t, P) => B.prism(mat, ...[u - t, u + t].map((q) => P.map(([v, h]) => { const [x, y] = pt(q, R + v * K); return [x, z0 - h * K, y]; })));
      const wear = [['chan', 0], ['trang', 0], ['vai', 2], ['ao_me', 0], ['trang', 1], ['ao3', 0], ['ao4', 2], ['ao1', 0], ['ao2', 1]];
      for (let i = 0; i < 8; i++) {
        const [mat, kind] = wear[(i + n * 5) % wear.length], u = 160 + i * 196;
        if (kind === 1) { flat(mat, u, 9, [[-190, 0], [190, 0], [190, 560], [-190, 560]]); continue; }
        rod(B, 'inox', V(u, R, z0 + 10), V(u, R, z0 - 50), 2.5); for (const s of [-1, 1]) rod(B, 'inox', V(u, R, z0 - 48), V(u, R + s * 165, z0 - 104), 4);
        if (kind === 2) { flat(mat, u, 14, [[-170, 120], [170, 120], [175, 260], [-175, 260]]); for (const s of [-1, 1]) flat(mat, u, 13, [[s * 175, 260], [s * 8, 260], [s * 40, 800], [s * 165, 800]]); continue; }
        flat(mat, u, 16, [[-70, 62], [70, 62], [195, 112], [185, 660], [-185, 660], [-195, 112]]);
        for (const s of [-1, 1]) flat(mat, u, 13, [[s * 190, 110], [s * 165, 230], [s * 215, 330], [s * 262, 300]]);
      }
    }
    const c = w - 270; box('nhom', c - 45, c + 45, 1150, 1290, 0, 50, false); rod(B, 'thep', V(c, 25, 1290), V(c, 25, z1), 2.5); rod(B, 'inox', V(c, 50, 1220), V(c, 95, 1220), 7); rod(B, 'inox', V(c, 95, 1220), V(c, 95, 1120), 7);
  },
  // tủ đồ khô cánh kính khung nhôm trắng, kệ gỗ, bên trong bày hũ, hộp, chai
  tukinh(B, { box, w, d, pt }, f, z0, z1) {
    const T = 18, K = z0 + 80, n = f.n, s = w / n, rows = f.rows, g = (z1 - T - K) / rows, tones = ['ao2', 'ao3', 'chan', 'su', 'go_thanh_gia', 'vang'];
    box('trang', 20, w - 20, z0, K, 20, d - 40); box('go', 0, T, K, z1, 0, d - 22); box('go', w - T, w, K, z1, 0, d - 22); box('go', T, w - T, K, z1, 0, 8); box('go', 0, w, z1 - T, z1, 0, d - 22); for (let i = 1; i < n; i++) box('go', i * s - 9, i * s + 9, K, z1 - T, 8, d - 24);
    for (let r = 0; r < rows; r++) {
      const h = K + r * g; box('go', T, w - T, h, h + T, 8, d - 26);
      for (let u = 60, i = r * 5; u < w - 110; i++) {
        const q = (i * 7 + r * 3) % 5, wide = [90, 110, 75, 130, 85][q], tall = Math.min(g - 70, [210, 160, 270, 190, 235][(q + r) % 5]), mat = tones[(i + r * 2) % 6];
        const e = Math.ceil(u / s) * s; if (u + wide > e - 14) { u = e + 22; continue; }      // không để đồ đè vách ngăn
        if (q % 2) box(mat, u, u + wide, h + T, h + T + tall, 60, 200, false);
        else { const [x, y] = pt(u + wide / 2, 130); cyl(B, mat, x, y, h + T, h + T + tall - 25, wide / 2 - 4); cyl(B, 'inox', x, y, h + T + tall - 25, h + T + tall, wide / 2 - 8); }
        u += wide + 24;
      }
    }
    for (let i = 0; i < n; i++) {
      const a = i * s + 2, b = (i + 1) * s - 2, F = 38, m = [d - 20, d];
      box('nhom', a, a + F, K, z1, ...m); box('nhom', b - F, b, K, z1, ...m); box('nhom', a + F, b - F, K, K + F, ...m); box('nhom', a + F, b - F, z1 - F, z1, ...m); box('kinh', a + F, b - F, K + F, z1 - F, d - 13, d - 8, false);
      const u = i % 2 ? a + 14 : b - 24; box('inox', u, u + 10, (z0 + z1) / 2, (z0 + z1) / 2 + 200, d, d + 25, false);
    }
  },
  // giường tầng: tầng trên rộng f.up, áp cạnh u = 0 (phía tường); thang nghiêng từ mép tầng dưới (u = w) lên mép tầng trên
  // f.dao: đảo đầu giường sang phía v = d, cạnh tường giữ nguyên
  giuongtang(B, { box: put0, w, d, pt }, f, z0, z1) {
    const V = (v) => f.dao ? d - v : v, box = (m, u0, u1, h0, h1, v0, v1, s) => put0(m, u0, u1, h0, h1, Math.min(V(v0), V(v1)), Math.max(V(v0), V(v1)), s);
    const P = 60, k = z0 + f.deck, W = f.up, L0 = d - 560, L1 = d - 130;      // L0..L1: chỗ thang
    for (const v of [0, d - P]) { for (const u of [0, W - P]) box('go', u, u + P, z0, z1, v, v + P); if (w > W) box('go', w - P, w, z0, z0 + 330, v, v + P); }
    const bed = (h, w) => {
      box('go', P, w - P, h - 60, h, P, d - P); for (const u of [0, w - 30]) box('go', u, u + 30, h - 110, h + 60, P, d - P); for (const v of [0, d - 30]) box('go', P, w - P, h - 110, h + 60, v, v + 30);
      box('nem', 35, w - 35, h, h + 170, 35, d - 35); box('chan', 33, w - 33, h + 20, h + 195, d * .4, d - 33); box('trang', 33, w - 33, h + 165, h + 205, d * .35, d * .4);
      for (const u of [80, w / 2 + 40]) box('trang', u, u + w / 2 - 120, h + 170, h + 280, 90, 470);
    };
    bed(z0 + 270, w); bed(k, W);
    for (const h of [k + 260, k + 400, z1 - 50]) {
      box('go_dam', 5, 25, h, h + 50, P, d - P); for (const v of [5, d - 25]) box('go_dam', P, W - P, h, h + 50, v, v + 20); box('go_dam', W - 25, W - 5, h, h + 50, P, L0);
    }
    box('go', W - 40, W, k + 60, z1, L0 - 40, L0);
    for (const h of [500, 640, 780]) box('go_dam', P, W - P, z0 + h, z0 + h + 60, 5, 25);
    // thang: đi thẳng theo đường nghiêng, chân ngoài mép tầng dưới 90, đầu tựa mép tầng trên
    const H = z1 - z0, at = (h, v) => { const [x, y] = pt(w + 90 - (w + 90 - W - 25) * h / H, V(v)); return new Vector3(x * M, (z0 + h) * M, y * M); };
    for (const v of [L0 + 20, L1 - 20]) rod(B, 'go', at(0, v), at(H, v), 21);
    for (let i = 1; i <= 5; i++) rod(B, 'go_dam', at(i * 275, L0 + 20), at(i * 275, L1 - 20), 16);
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

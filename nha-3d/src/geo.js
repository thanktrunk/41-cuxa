// Gom hình khối theo (nhóm, vật liệu) để ít lệnh vẽ. Mọi toạ độ vào là mm theo mặt bằng: x dọc nhà, y ngang nhà, h cao độ.
// Trong three.js: X = x, Y = h, Z = y (mét). Khối đặc được ghi lại để tô mặt cắt và tính bóng góc.
import { BufferGeometry, Float32BufferAttribute, Mesh, Vector3 } from 'three';

const M = 0.001, a = new Vector3(), b = new Vector3(), c = new Vector3();
const AXES = [[0, 1, 2], [1, 0, 2], [2, 0, 1]];

export class Builder {
  constructor() { this.bins = new Map(); this.solids = []; this.group = 'nha'; }
  bin(mat) {
    const k = this.group + '|' + mat;
    if (!this.bins.has(k)) this.bins.set(k, { p: [], n: [], u: [], group: this.group, mat });
    return this.bins.get(k);
  }
  /** Tứ giác lồi, 4 điểm (mm); out = điểm nằm phía trong khối, để hướng pháp tuyến ra ngoài. */
  face(mat, pts, inside) {
    const t = this.bin(mat);
    a.set(...pts[1]).sub(b.set(...pts[0])); c.set(...pts[2]).sub(b); a.cross(c).normalize();
    let P = pts;
    if (inside && a.dot(b.set(...inside).sub(c.set(...pts[0]))) > 0) { P = [...pts].reverse(); a.negate(); }
    const ax = Math.abs(a.x) > .7 ? 0 : Math.abs(a.y) > .7 ? 1 : 2, [, i, j] = AXES[ax];
    for (let k = 1; k < P.length - 1; k++) for (const q of [P[0], P[k], P[k + 1]]) {
      t.p.push(q[0] * M, q[1] * M, q[2] * M); t.n.push(a.x, a.y, a.z);
      ax === 0 ? t.u.push(q[2] * M, q[1] * M) : t.u.push(q[i] * M, q[j] * M);
    }
  }
  prism(mat, A, B) {      // hai đa giác lồi tương ứng (đã ở hệ three, mm)
    const all = [...A, ...B], mid = [0, 1, 2].map((i) => all.reduce((s, p) => s + p[i], 0) / all.length);
    this.face(mat, A, mid); this.face(mat, B, mid);
    A.forEach((p, i) => { const j = (i + 1) % A.length; this.face(mat, [p, A[j], B[j], B[i]], mid); });
  }
  box(mat, x0, x1, h0, h1, y0, y1, solid = true) {
    if (x1 - x0 < .5 || h1 - h0 < .5 || y1 - y0 < .5) return;
    const f = (y) => [[x0, h0, y], [x1, h0, y], [x1, h1, y], [x0, h1, y]];
    this.prism(mat, f(y0), f(y1));
    if (solid) this.solids.push({ mat, group: this.group, xh: [[x0, h0], [x1, h0], [x1, h1], [x0, h1]], y: [y0, y1], box: [x0, x1, h0, h1, y0, y1] });
  }
  rect(mat, r, h0, h1, solid) { this.box(mat, r[0], r[2], h0, h1, r[1], r[3], solid); }
  /** Biên dạng (x, h) kéo dài theo y: tường bao có đỉnh dốc. */
  side(mat, xh, y0, y1) {
    this.prism(mat, xh.map(([x, h]) => [x, h, y0]), xh.map(([x, h]) => [x, h, y1]));
    const X = xh.map((p) => p[0]), H = xh.map((p) => p[1]);
    this.solids.push({ mat, group: this.group, xh, y: [y0, y1], box: [Math.min(...X), Math.max(...X), Math.min(...H), Math.max(...H), y0, y1] });
  }
  /** Biên dạng (y, h) kéo dài theo x. */
  across(mat, yh, x0, x1) {
    this.prism(mat, yh.map(([y, h]) => [x0, h, y]), yh.map(([y, h]) => [x1, h, y]));
    const Y = yh.map((p) => p[0]), H = yh.map((p) => p[1]);
    this.solids.push({ mat, group: this.group, yh, box: [x0, x1, Math.min(...H), Math.max(...H), Math.min(...Y), Math.max(...Y)] });
  }
  /** Đa giác mặt bằng dựng lên theo chiều cao. */
  plan(mat, xy, h0, h1) {
    this.prism(mat, xy.map(([x, y]) => [x, h0, y]), xy.map(([x, y]) => [x, h1, y]));
    const X = xy.map((p) => p[0]), Y = xy.map((p) => p[1]);
    this.solids.push({ mat, group: this.group, xy, h: [h0, h1], box: [Math.min(...X), Math.max(...X), h0, h1, Math.min(...Y), Math.max(...Y)] });
  }
  /** Hình có sẵn của three (mét), đã đặt đúng chỗ. */
  add(mat, geo) {
    const g = geo.index ? geo.toNonIndexed() : geo, t = this.bin(mat);
    for (const [k, n] of [['p', 'position'], ['n', 'normal'], ['u', 'uv']]) for (const v of g.attributes[n].array) t[k].push(v);
  }
  meshes(mats, parent) {
    const list = [];
    for (const { p, n, u, group, mat } of this.bins.values()) {
      if (!mats[mat]) throw new Error('Thiếu vật liệu: ' + mat);
      const g = new BufferGeometry();
      g.setAttribute('position', new Float32BufferAttribute(p, 3)); g.setAttribute('normal', new Float32BufferAttribute(n, 3)); g.setAttribute('uv', new Float32BufferAttribute(u, 2));
      const m = new Mesh(g, mats[mat]);
      m.castShadow = !mats[mat].transparent; m.receiveShadow = true; m.userData.group = group; m.name = group + '|' + mat;
      parent.add(m); list.push(m);
    }
    return list;
  }
}

/** Giao của đa giác lồi 2D với đường v = c: trả về khoảng u. */
const cross = (pts, c) => {
  const u = [];
  pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length]; if ((p[1] - c) * (q[1] - c) < 0) u.push(p[0] + (q[0] - p[0]) * (c - p[1]) / (q[1] - p[1])); });
  return u.length > 1 ? [Math.min(...u), Math.max(...u)] : null;
};
/** Mặt tô tại chỗ cắt: axis 'h' (cắt ngang) hoặc 'y' (cắt dọc). Trả về danh sách đa giác (mm) theo vật liệu. */
export function sections(solids, axis, c) {
  const o = [];
  for (const s of solids) {
    if (s.hide) continue;                                // chỉ để chặn người đi bộ
    const [x0, x1, h0, h1, y0, y1] = s.box;
    if (axis === 'h') {
      if (c <= h0 || c >= h1) continue;
      if (s.xy) o.push([s, s.xy.map(([x, y]) => [x, c, y])]);
      else if (s.yh) { const r = cross(s.yh, c); if (r) o.push([s, [[x0, c, r[0]], [x1, c, r[0]], [x1, c, r[1]], [x0, c, r[1]]]]); }
      else { const r = cross(s.xh, c); if (r) o.push([s, [[r[0], c, y0], [r[1], c, y0], [r[1], c, y1], [r[0], c, y1]]]); }
    } else {
      if (c <= y0 || c >= y1) continue;
      if (s.xh) o.push([s, s.xh.map(([x, h]) => [x, h, c])]);
      else if (s.yh) { const r = cross(s.yh.map(([y, h]) => [h, y]), c); if (r) o.push([s, [[x0, r[0], c], [x1, r[0], c], [x1, r[1], c], [x0, r[1], c]]]); }
      else { const r = cross(s.xy, c); if (r) o.push([s, [[r[0], h0, c], [r[1], h0, c], [r[1], h1, c], [r[0], h1, c]]]); }
    }
  }
  return o;
}

// Đường kích thước vẽ trên canvas 2D phủ lên khung 3D, theo lối bản vẽ kiến trúc: gạch chéo 45°, số đậm hẹp đặt trên đường.
import { Vector3 } from 'three';

const INK = '#23211d', HALO = 'rgba(247,246,243,.9)';
const PERP = { front: ['x', 'y'], side: ['z', 'y'], plan: ['x', 'z'] };       // hai trục của mặt phẳng ghi kích thước
const NORMAL = { front: 'z', side: 'x', plan: 'y' };
const EXT = 0.05;                                                             // nửa chiều dài nét gióng (m)
const a = new Vector3(), b = new Vector3(), d = new Vector3();

/** Nhóm kích thước đang quay mặt về phía máy. */
export function facing(camera, target) {
  d.subVectors(camera.position, target).normalize();
  if (d.y > 0.8) return ['plan'];
  const best = d.x > d.z ? 'side' : 'front';
  return ['front', 'side'].filter((g) => g === best || d[NORMAL[g]] > 0.64);
}

const project = (p, cam, w, h, out) => {
  a.copy(p).applyMatrix4(cam.matrixWorldInverse);
  if (a.z > -cam.near) return null;
  a.applyMatrix4(cam.projectionMatrix);
  return ((out.x = (a.x + 1) * 0.5 * w), (out.y = (1 - a.y) * 0.5 * h), out);
};

// hai nhãn (chữ nhật xoay) có chạm nhau không
function hits(p, q) {
  for (const r of [p, q]) for (const [ux, uy] of [[r.c, r.s], [-r.s, r.c]]) {
    const ext = (o) => Math.abs(ux * o.c + uy * o.s) * o.w + Math.abs(-ux * o.s + uy * o.c) * o.h;
    if (Math.abs((p.x - q.x) * ux + (p.y - q.y) * uy) > ext(p) + ext(q)) return false;
  }
  return true;
}

export function prepare(dims) {
  return dims.map((m) => {
    const A = new Vector3(...m.a), B = new Vector3(...m.b), [u, v] = PERP[m.group] ?? PERP.front;
    const e = new Vector3(); e[Math.abs(B[u] - A[u]) >= Math.abs(B[v] - A[v]) ? v : u] = EXT;
    const out = e[u] ? u : v;                                                 // trục vuông góc với đường kích thước
    return { A, B, e, out, at: A[out], text: String(m.text), group: m.group, len: A.distanceTo(B) };
  });
}

/** Các hàng kích thước song song phải cách nhau ít nhất `gap` (m): màn hình nhỏ thì đẩy hàng ngoài ra xa. */
export function spread(dims, group, gap) {
  const own = dims.filter((m) => m.group === group);
  for (const out of ['x', 'y', 'z']) {
    const all = own.flatMap((m) => [m.A[out], m.B[out]]), mid = (Math.min(...all) + Math.max(...all)) / 2;
    for (const sign of [-1, 1]) {
      let prev = null, pos = 0;
      const rows = own.filter((m) => m.out === out && Math.sign(m.at - mid || 1) === sign).sort((p, q) => sign * (p.at - q.at));
      for (const m of rows) {
        if (prev === null) pos = m.at; else if (Math.abs(m.at - prev) > 0.02) pos = sign * Math.max(sign * m.at, sign * pos + gap);
        prev = m.at; m.A[out] = m.B[out] = pos;
      }
    }
  }
  return own;
}

export function draw(ctx, w, h, camera, dims, groups, fontPx) {
  const P = {}, Q = {}, R = {}, T = {}, segs = [], labels = [];
  for (const m of dims) {
    if (!groups.includes(m.group) || !project(m.A, camera, w, h, P) || !project(m.B, camera, w, h, Q)) continue;
    const L = Math.hypot(Q.x - P.x, Q.y - P.y);
    if (L < 3) continue;
    const s = { p: { ...P }, q: { ...Q }, L, m, ext: [] };
    for (const at of [m.A, m.B]) if (project(b.copy(at).add(m.e), camera, w, h, R) && project(b.copy(at).sub(m.e), camera, w, h, T)) s.ext.push({ ...R }, { ...T });
    segs.push(s);
  }
  if (!segs.length) return;
  const tick = fontPx * 0.36, path = (grow) => {
    ctx.beginPath();
    for (const { p, q, ext } of segs) {
      ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y);
      for (let i = 0; i < ext.length; i += 2) { ctx.moveTo(ext[i].x, ext[i].y); ctx.lineTo(ext[i + 1].x, ext[i + 1].y); }
    }
    ctx.stroke();
    if (grow) return;
    ctx.beginPath(); ctx.lineWidth = fontPx / 7;
    for (const { p, q, L } of segs) {
      const x = (q.x - p.x) / L, y = (q.y - p.y) / L, tx = (x + y) * 0.7071 * tick, ty = (y - x) * 0.7071 * tick;
      for (const o of [p, q]) { ctx.moveTo(o.x - tx, o.y - ty); ctx.lineTo(o.x + tx, o.y + ty); }
    }
    ctx.stroke();
  };
  ctx.lineCap = 'butt'; ctx.strokeStyle = HALO; ctx.lineWidth = fontPx / 4; path(true);
  ctx.strokeStyle = INK; ctx.lineWidth = Math.max(1, fontPx / 14); path(false);

  ctx.font = `650 condensed ${fontPx}px Archivo, "Arial Narrow", Arial, sans-serif`;
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  // số lớn (tổng) được ưu tiên chỗ; số nhỏ bị chạm thì né sang bên kia đường, rồi ra xa, hết chỗ thì ẩn
  for (const { p, q, L, m } of segs.sort((s, t) => t.m.len - s.m.len)) {
    let c = (q.x - p.x) / L, s = (q.y - p.y) / L;
    if (c < -0.35 || (c <= 0.35 && s > 0)) { c = -c; s = -s; }                  // số đứng luôn đọc từ dưới lên
    const tw = ctx.measureText(m.text).width, half = tw / 2 + 1, mx = (p.x + q.x) / 2, my = (p.y + q.y) / 2, o = fontPx * 0.72;
    const tries = tw < L - 2 ? [[0, -o], [0, o]] : [[0, -o], [0, o], [half + L / 2 + tick, -o], [-half - L / 2 - tick, -o], [0, -2.1 * o], [0, 2.1 * o]];
    for (const [du, dv] of tries) {
      const box = { x: mx + c * du - s * dv, y: my + s * du + c * dv, w: half, h: fontPx * 0.42, c, s };
      if (labels.some((l) => hits(l, box))) continue;
      labels.push(box);
      ctx.save(); ctx.translate(box.x, box.y); ctx.rotate(Math.atan2(s, c));
      ctx.strokeStyle = HALO; ctx.lineWidth = fontPx / 3.2; ctx.strokeText(m.text, 0, 0);
      ctx.fillStyle = INK; ctx.fillText(m.text, 0, 0); ctx.restore();
      break;
    }
  }
}

// Đi trong nhà: giữ tầm mắt 1,6 m, không xuyên tường, tự lên xuống cầu thang.
import { MathUtils, Vector3 } from 'three';

const EYE = 1.6, R = 180, STEP = 230;                    // bán kính người, bậc cao nhất bước được (mm)
const inside = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };

export class Walker {
  constructor(D, camera, solids, doors) {
    this.D = D; this.doors = doors; this.camera = camera; this.on = false; this.keys = new Set(); this.yaw = 0; this.pitch = 0; this.x = this.y = this.h = 0; this.goal = null; this.dir = new Vector3();
    this.floors = [...D.floors.map((f) => ({ r: f.r, h: f.h })), ...D.steps.map((s) => ({ r: s.r, h: s.t })), { r: [-3000, -500, 0, 4000], h: D.STREET }];
    const treads = new Set(D.stairs.map((s) => s.p));
    this.walls = solids.filter((s) => s.group !== 'mai' && s.group !== 'tran' && !treads.has(s.xy) && !(s.box[3] - s.box[2] < 30 && s.mat !== 'kinh')).map((s) => ({ b: s.box, do: s.group === 'do' }));
  }
  /** Mặt đứng được tại (x, y) khi đang ở cao độ h; null nếu không có hoặc bị chắn. */
  ground(x, y, h) {
    let g = null;
    for (const f of this.floors) if (x >= f.r[0] && x <= f.r[2] && y >= f.r[1] && y <= f.r[3] && f.h <= h + STEP && f.h > (g ?? -1e9)) g = f.h;
    for (const s of this.D.stairs) if (inside(s.p, x, y)) { if (s.t <= h + STEP) g = Math.max(g ?? -1e9, s.t); else if (s.b < h + 1700) return null; }
    return g === null || g < h - 420 ? null : g;
  }
  /** walls: chỉ xét tường, bỏ qua đồ đạc và cửa. */
  free(x, y, h, walls = false) {
    const hit = (b) => x > b[0] - R && x < b[1] + R && y > b[4] - R && y < b[5] + R && b[3] > h + STEP + 40 && b[2] < h + 1700;
    for (const { b, do: furn } of this.walls) if (!(furn && (walls || !this.furniture)) && hit(b)) return false;
    return walls || !this.doors.some((d) => !d.goal && hit(d.box));
  }
  tryMove(dx, dy) {
    // đang kẹt trong đồ đạc vừa hiện lại hoặc cửa vừa đóng thì cho bước ra, nhưng vẫn không qua tường
    const stuck = !this.free(this.x, this.y, this.h);
    for (const [mx, my] of [[dx, dy], [dx, 0], [0, dy]]) {
      if (!mx && !my) continue;
      const nx = this.x + mx, ny = this.y + my, g = this.ground(nx, ny, this.h);
      if (g !== null && this.free(nx, ny, g, stuck)) { this.x = nx; this.y = ny; this.h = g; return true; }
    }
    return false;
  }
  enter(x, y, h, yaw) { this.on = true; this.x = x; this.y = y; this.h = this.eyeH = h; this.yaw = yaw; this.pitch = -.06; this.goal = null; this.keys.clear(); }
  look(dx, dy) { this.yaw += dx; this.pitch = MathUtils.clamp(this.pitch + dy, -1.2, 1.2); }
  pose() {
    this.dir.set(Math.cos(this.yaw) * Math.cos(this.pitch), Math.sin(this.pitch), Math.sin(this.yaw) * Math.cos(this.pitch));
    return { pos: new Vector3(this.x / 1000, this.eyeH / 1000 + EYE, this.y / 1000), dir: this.dir };
  }
  /** Trả về true khi còn chuyển động. */
  step(dt) {
    const k = this.keys, f = (k.has('f') ? 1 : 0) - (k.has('b') ? 1 : 0), s = (k.has('r') ? 1 : 0) - (k.has('l') ? 1 : 0), turn = (k.has('tr') ? 1 : 0) - (k.has('tl') ? 1 : 0), v = 1900 * Math.min(dt, .05);
    let moved = false;
    if (turn) { this.yaw += turn * 1.7 * Math.min(dt, .05); moved = true; }
    if (f || s) {
      this.goal = null; const n = Math.hypot(f, s), c = Math.cos(this.yaw), q = Math.sin(this.yaw);
      moved = this.tryMove((c * f - q * s) / n * v, (q * f + c * s) / n * v) || moved;
    } else if (this.goal) {
      const dx = this.goal[0] - this.x, dy = this.goal[1] - this.y, d = Math.hypot(dx, dy);
      if (d < 40) this.goal = null;
      else { const m = Math.min(d, v * 1.25), px = this.x, py = this.y; if (!this.tryMove(dx / d * m, dy / d * m) || Math.hypot(this.x - px, this.y - py) < m * .2) this.goal = null; moved = true; }
    }
    const e = this.h - this.eyeH;
    if (Math.abs(e) > 1) { this.eyeH += e * (1 - Math.exp(-dt * 11)); moved = true; } else this.eyeH = this.h;
    return moved;
  }
}

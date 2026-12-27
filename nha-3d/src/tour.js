// Tham quan tự động: người đi bộ bám theo một điểm chạy trên lộ trình, tới chỗ dừng thì lần lượt nhìn các món đáng xem.
// Toạ độ mm như mặt bằng. see: [x, y, cao độ tuyệt đối, số giây]; v: tốc độ mm/s; cap: tên hiện trên màn hình; f: tầng (0 trệt, 1 lầu).
// Đổi tường, cửa hay đồ đạc thì xem lại lộ trình: __nha.checkTour() liệt kê những chỗ đi xuyên vật cản.
const U = 3250;
const PATH = [
  { p: [-1800, 1750], cap: 'Cổng nhà' },
  { p: [1500, 1750], cap: 'Để xe máy', see: [[2000, 450, 200, 1.8], [2700, 3200, 300, 2]] },
  { p: [4200, 1750] },
  { p: [5700, 1400], cap: 'Phòng khách', see: [[5300, 150, 850, 2], [5500, 3300, 1700, 1.8], [9000, 2700, 500, 1.8]] },
  { p: [7300, 1065] },
  { p: [10050, 1080], see: [[8300, 3200, 1500, 3], [8615, 130, 1700, 2]] },
  { p: [11500, 1100], see: [[11950, 100, 1700, 1.8]] },
  { p: [11750, 1650], cap: 'Không gian thờ', see: [[13080, 2020, 1950, 3.2], [12185, 3300, 1350, 2.4]] },
  { p: [12500, 800] }, { p: [13300, 660] }, { p: [14900, 600] },
  { p: [15700, 1450], cap: 'Bếp', see: [[18600, 2500, 900, 2.2]] },
  { p: [17500, 1650], see: [[17000, 3200, 1100, 2], [18900, 1500, 800, 2.2], [16800, 250, 800, 1.6]] },
  { p: [18050, 850] }, { p: [19200, 650] },
  { p: [20500, 750], cap: 'Lavabo', see: [[19750, 1900, 1200, 2]] },
  { p: [20620, 1500], v: 900 }, { p: [20620, 2150], v: 900 },
  { p: [20800, 2380], v: 700, cap: 'WC tầng trệt', see: [[19700, 2950, 1000, 2.4]] },
  { p: [19950, 2350], v: 700, see: [[20700, 3050, 450, 2.4]] },
  { p: [20600, 2330], v: 900 }, { p: [20620, 1950], v: 900 }, { p: [20620, 1300] },
  { p: [20600, 750] }, { p: [21500, 600] },
  { p: [22100, 750], cap: 'Phòng ngủ 1', see: [[23400, 2600, 1000, 2.4], [21650, 2500, 500, 1.6]] },
  { p: [24200, 950] },
  { p: [25350, 1450], cap: 'Thay đồ', see: [[25900, 3300, 1200, 2.4]] },
  { p: [25500, 900] },
  { p: [26600, 900], cap: 'Sân sau', see: [[28200, 1500, 1500, 1.6], [27900, 1000, 2700, 2.4]] },
  { p: [25500, 850], cap: 'Trở ra cầu thang', v: 2300 }, { p: [21500, 600], v: 2300 }, { p: [19200, 650], v: 2300 }, { p: [18050, 850], v: 2300 },
  { p: [17500, 1500], v: 2300 }, { p: [16100, 1350], v: 1800, cap: 'Bàn ăn', see: [[14500, 1850, 800, 2.2]] }, { p: [14950, 610], v: 1800 }, { p: [14100, 560], v: 1800 }, { p: [13570, 660] },
  { p: [13550, 1200], cap: 'Lên lầu 1', v: 850 }, { p: [13550, 2500], v: 850 }, { p: [13720, 2820], v: 700 }, { p: [14080, 2930], v: 700 }, { p: [14440, 2820], v: 700 }, { p: [14610, 2480], v: 700 },
  { p: [14610, 1100], v: 850, f: 1 }, { p: [14700, 650], f: 1 },
  { p: [15900, 1100], f: 1, cap: 'Không gian chung', see: [[18700, 2300, U + 900, 2.4]] },
  { p: [18000, 850], f: 1 }, { p: [19400, 600], f: 1 },
  { p: [20600, 900], f: 1, cap: 'Ô thông tầng', see: [[19600, 2600, 2200, 2.2], [19900, 3300, 6000, 2]] },
  { p: [21600, 600], f: 1 },
  { p: [21650, 1450], f: 1, v: 900 }, { p: [21650, 2100], f: 1, v: 900 },
  { p: [21600, 2380], f: 1, v: 700, cap: 'WC lầu 1', see: [[20100, 2950, U + 800, 2.4]] },
  { p: [20150, 2350], f: 1, v: 800, see: [[21300, 3080, U + 750, 2.6]] },
  { p: [21600, 2330], f: 1, v: 1000 }, { p: [21650, 1950], f: 1, v: 900 },
  { p: [21650, 850], f: 1 },
  { p: [22600, 900], f: 1, cap: 'Phòng ngủ 2', see: [[24300, 2500, U + 500, 2.2]] },
  { p: [25050, 900], f: 1 }, { p: [25400, 1050], f: 1 }, { p: [25320, 1900], f: 1 }, { p: [25800, 2600], f: 1 },
  { p: [27200, 2650], f: 1 }, { p: [27800, 2700], f: 1, cap: 'Ban công', see: [[28450, 1300, 4600, 1.8], [26900, 500, 4000, 2.4]] },
];
const EYE = 1600, wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a)), clamp = (x, m) => Math.max(-m, Math.min(m, x));

export class Tour {
  constructor() { this.i = 0; this.c = [...PATH[0].p]; this.k = 0; this.left = 0; this.vy = this.vp = 0; this.cap = PATH[0].cap; this.paused = false; }
  static get start() { return PATH[0].p; }
  /** Điểm trên lộ trình cách điểm chạy một đoạn d về phía trước. */
  ahead(d) {
    let [x, y] = this.c;
    for (let j = this.i + 1; j < PATH.length; j++) { const [a, b] = PATH[j].p, l = Math.hypot(a - x, b - y); if (l >= d) return [x + (a - x) * d / l, y + (b - y) * d / l]; d -= l; x = a; y = b; }
    return [x, y];
  }
  /** Đi tiếp dt giây; trả về true khi hết lộ trình. */
  step(w, dt) {
    const next = PATH[this.i + 1]; let gaze = null;
    if (this.left > 0) {
      const s = PATH[this.i].see; gaze = s[this.k]; this.left -= dt;
      if (this.left <= 0) { if (++this.k < s.length) this.left = s[this.k][3]; else if (!next) return true; }
    } else if (next) {
      let d = (next.v ?? 1200) * dt; const [a, b] = next.p, l = Math.hypot(a - this.c[0], b - this.c[1]);
      if (next.cap && (l < 1500 || !next.see)) this.cap = next.cap;
      if (next.see && l < 900) gaze = next.see[0];
      if (l <= d) { this.c = [a, b]; this.i++; this.k = 0; this.left = next.see?.[0][3] ?? 0; } else { this.c[0] += (a - this.c[0]) * d / l; this.c[1] += (b - this.c[1]) * d / l; }
    } else return true;
    const e = 1 - Math.exp(-dt * 3.4); w.x += (this.c[0] - w.x) * e; w.y += (this.c[1] - w.y) * e; w.h = w.ground(w.x, w.y, w.h) ?? w.h;
    let yaw, pitch = -.07;
    if (gaze) { const dx = gaze[0] - w.x, dy = gaze[1] - w.y; yaw = Math.atan2(dy, dx); pitch = Math.atan2(gaze[2] - w.eyeH - EYE, Math.hypot(dx, dy)); }
    else { const [a, b] = this.ahead(1100); yaw = Math.hypot(a - w.x, b - w.y) > 200 ? Math.atan2(b - w.y, a - w.x) : w.yaw; }
    const g = 1 - Math.exp(-dt * 5); this.vy += (clamp(wrap(yaw - w.yaw) * 2.3, 1.5) - this.vy) * g; this.vp += (clamp((pitch - w.pitch) * 2.3, .8) - this.vp) * g;
    w.yaw += this.vy * dt; w.pitch += this.vp * dt;
    return false;
  }
  /** Máy đặt giảm chuyển động: nhảy thẳng tới từng chỗ dừng, không lướt. */
  jump(w, dt, F1) {
    if (this.left > 0) { this.left -= dt; return false; }
    do { if (++this.i >= PATH.length) return true; } while (!PATH[this.i].see);
    const q = PATH[this.i], [x, y] = q.p, [a, b, h] = q.see[0]; let cap; for (let j = this.i; j >= 0 && !cap; j--) cap = PATH[j].cap;
    this.cap = cap; this.left = 3.5; w.x = x; w.y = y; w.h = w.eyeH = w.ground(x, y, q.f ? F1 : 0) ?? (q.f ? F1 : 0);
    w.yaw = Math.atan2(b - y, a - x); w.pitch = Math.atan2(h - w.h - EYE, Math.hypot(a - x, b - y)); return false;
  }
}

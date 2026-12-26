// Thứ tự mở của góc chữ L: hai cánh góc quét qua nhau và quét qua ngăn kéo sát bên, nên cái này phải chờ cái kia.
// Các ngưỡng lấy từ phép thử va chạm trên mô hình: cánh phải quá 75° thì cánh trái quay tự do, cánh trái quá 112° thì cánh phải quay tự do.
export class Corner {
  constructor(pivots) {
    const door = (c) => pivots.find((p) => p.corner === c);
    this.R = door('R'); this.L = door('L'); this.M = door('M'); this.on = !!(this.R && this.L);
    this.near = { R: pivots.filter((p) => p.near === 'R'), L: pivots.filter((p) => p.near === 'L') };
    if (this.on) { this.lo = this.R.all - 0.004; this.hi = this.R.all + 0.004; this.free = 112 / 155 + 0.03; }
  }

  get sweeping() { const { R } = this; return R.t !== R.goal && Math.min(R.t, R.goal) < this.lo; }
  clear(p) { return p.t === 0 || p.t >= this.free; }
  wide(p) { return p.t > this.hi || p.goal > this.hi; }

  /** Đích tạm thời: ngăn kéo lùi vào khi cánh góc cần chỗ quay, mâm xoay về vị trí nghỉ trước khi cánh đóng. */
  goal(p) {
    if (!this.on) return p.goal;
    if (p.near === 'L') return this.sweeping || this.wide(this.L) ? 0 : p.goal;
    if (p.near === 'R') return this.wide(this.R) ? 0 : p.goal;
    if (p === this.M) return this.ready ? p.goal : 0;
    if (p === this.L && this.sweeping && !this.clear(p) && p.goal) return 1;     // dừng lưng chừng thì cản cánh phải: mở rộng thêm rồi mới nhường
    return p.goal;
  }

  /** Cả hai cánh đã mở đủ để mâm xoay quay lọt. */
  get ready() { return [this.R, this.L].every((d) => d.t >= this.lo && d.goal >= this.lo); }

  /** p có được nhúc nhích ngay lúc này không. */
  may(p) {
    if (!this.on) return true;
    const { R, L, M, near } = this, shut = (list) => list.every((q) => q.t === 0);
    if ((p === R || p === L) && p.goal < this.lo && M?.t > 0) return false;
    if (p === R) return (!this.sweeping || (this.clear(L) && shut(near.L))) && (R.goal <= this.hi || shut(near.R));
    if (p === L) return !(R.t > 0 && R.t < this.lo) && !(this.sweeping && this.clear(L)) && (L.to <= this.hi || shut(near.L));
    return true;
  }

  /** Người dùng bấm vào p. Trả về câu giải thích nếu có thứ khác phải đóng theo. */
  press(p) {
    const why = this.#press(p), { R, L, M } = this;
    if (this.on && M && Math.min(R.goal, L.goal) < this.lo) M.goal = 0;    // cánh đóng thì mâm cũng về vị trí nghỉ, không giữ lệnh xoay treo
    return why;
  }

  #press(p) {
    const { R, L, M, near } = this;
    if (!this.on || !(p.near || p === R || p === L || p === M)) { p.goal = p.goal ? 0 : 1; return ''; }
    if (p === M) {
      if (!this.ready) return 'Mở cả hai cánh góc rồi mới xoay được mâm.';
      p.goal = p.goal ? 0 : 1; return '';
    }
    if (p.near) {
      p.goal = p.goal ? 0 : 1; const d = p.near === 'R' ? R : L;
      if (!p.goal || !this.wide(d)) return '';
      d.goal = 0; return `${d.label} đang chắn trước ngăn kéo này nên được đóng lại.`;
    }
    if (p.goal > this.hi) { p.goal = 0; return ''; }
    const both = p.goal > 0, open = [...near.L, ...(both || p === R ? near.R : [])].filter((q) => q.goal);
    for (const q of open) q.goal = 0;
    if (both) R.goal = L.goal = 1; else p.goal = 1;        // đang ở 90° (mở tất cả): bấm một cánh thì cả hai mở rộng
    return open.length ? 'Các ngăn kéo sát góc đóng lại để cánh góc mở rộng hết.' : '';
  }
}

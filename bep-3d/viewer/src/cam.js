// Máy quay: góc đặt sẵn, bay mượt (dolly-zoom tới ống kính dài cho mặt đứng / mặt bằng), giới hạn hợp lý.
import { Vector3, Spherical, MathUtils } from 'three';

const { clamp, lerp, degToRad, radToDeg } = MathUtils;
const REF_ASPECT = 1.5;                                   // tỷ lệ khung mà các góc đặt sẵn được căn theo
const TARGET_MIN = new Vector3(-0.3, 0.05, 0);            // vùng tâm ngắm được phép
const TARGET_MAX = new Vector3(4.9, 2.7, 3);
const H_MIN = 0.35;                                       // chiều cao khung nhìn nhỏ nhất tại tâm ngắm (m)
const tanHalf = (fov) => Math.tan(degToRad(fov) / 2);
const ease = (t) => (t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2);


export class Rig {
  constructor(camera, controls) {
    this.camera = camera; this.controls = controls; this.flight = null;
    this.v = new Vector3(); this.s = new Spherical();
    controls.minAzimuthAngle = -Math.PI / 2; controls.maxAzimuthAngle = Math.PI / 2;
    controls.addEventListener('start', () => { this.broke = !!this.flight; this.flight = null; });
  }

  get distance() { return this.camera.position.distanceTo(this.controls.target); }

  /** Trạng thái hiện tại; h = chiều cao khung nhìn tại tâm ngắm. */
  state() {
    const { camera, controls } = this;
    this.s.setFromVector3(this.v.subVectors(camera.position, controls.target));
    return { target: controls.target.clone(), theta: this.s.theta, phi: this.s.phi, fov: camera.fov, h: 2 * this.s.radius * tanHalf(camera.fov) };
  }

  /** Góc đặt sẵn -> trạng thái, nới khung cho màn hình hẹp / dọc. */
  fit(p, aspect = this.camera.aspect) {
    const target = new Vector3(...p.target);
    this.s.setFromVector3(new Vector3(...p.pos).sub(target));
    const s = { target, theta: this.s.phi < 0.01 ? 0 : this.s.theta, phi: Math.max(this.s.phi, 5e-4), fov: p.fov, h: 2 * this.s.radius * tanHalf(p.fov) };
    const k = REF_ASPECT / aspect;
    if (k > 1) {
      if (p.flat) s.h *= k;
      else {
        s.h *= Math.max(1, k * 0.74);
        s.fov = clamp(radToDeg(2 * Math.atan(tanHalf(p.fov) * Math.max(1, k * 0.74) ** 0.7)), p.fov, 74);
      }
    }
    return s;
  }

  /** Khung vừa khít một hộp bao (m) khi nhìn thẳng, chừa lề (px) cho chữ; dùng khi bật đường kích thước. */
  frame(p, box, lead, height, aspect = this.camera.aspect) {
    const s = this.fit(p, REF_ASPECT), size = box.getSize(new Vector3()), [u, v, n] = { front: ['x', 'y', 'z'], side: ['z', 'y', 'x'], plan: ['x', 'z', 'y'] }[p.flat];
    const keep = s.target[n]; box.getCenter(s.target); s.target[n] = keep;
    s.h = Math.max(size[v] / (1 - (2 * lead) / height), size[u] / (aspect - (2 * lead) / height));
    return s;
  }

  apply(s) {
    const { camera, controls } = this;
    camera.fov = s.fov;
    controls.target.copy(s.target);
    camera.position.setFromSphericalCoords(s.h / 2 / tanHalf(s.fov), s.phi, s.theta).add(s.target);
    camera.lookAt(s.target);
    this.limits();
  }

  /** Khoảng cách, góc nghiêng và mặt cắt gần/xa theo ống kính đang dùng. */
  limits() {
    const { camera, controls } = this, d = this.distance, t = 2 * tanHalf(camera.fov);
    controls.minDistance = H_MIN / t;
    controls.maxDistance = Math.max(8, 9 / camera.aspect) / t;
    controls.maxPolarAngle = Math.acos(clamp((0.06 - controls.target.y) / d, -1, 1));
    const near = Math.max(0.03, d - 9), far = d + 14;
    camera.near = near; camera.far = far;
    camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  }

  flyTo(s, ms) {
    this.settle();
    if (!ms) { this.flight = null; this.apply(s); return; }
    this.flight = { a: this.state(), b: s, t0: performance.now(), ms };
  }

  /** Tắt quán tính còn lại của lần kéo trước. */
  settle() {
    const c = this.controls;
    c.enableDamping = false; c.update(); c.enableDamping = true;
  }

  /** Trả về true khi còn chuyển động. */
  step(now, dt) {
    const f = this.flight;
    if (f) {
      const k = clamp((now - f.t0) / f.ms, 0, 1), e = ease(k), { a, b } = f;
      this.apply({
        target: this.v.lerpVectors(a.target, b.target, e).clone(), theta: lerp(a.theta, b.theta, e), phi: lerp(a.phi, b.phi, e),
        // nội suy tan(fov/2) và log(h): khung hình co giãn đều, không giật
        fov: radToDeg(2 * Math.atan(Math.exp(lerp(Math.log(tanHalf(a.fov)), Math.log(tanHalf(b.fov)), e)))),
        h: Math.exp(lerp(Math.log(a.h), Math.log(b.h), e)),
      });
      if (k === 1) this.flight = null;
      return true;
    }
    const moved = this.controls.update(dt);
    const { target } = this.controls;
    this.v.copy(target).clamp(TARGET_MIN, TARGET_MAX).sub(target);
    if (this.v.lengthSq() > 1e-12) { target.add(this.v); this.camera.position.add(this.v); }
    if (this.camera.position.y < 0.05) this.camera.position.y = 0.05;
    this.limits();
    return moved;
  }
}

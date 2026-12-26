// Vật liệu và bóng góc. three.js không tính ánh sáng hắt, nên đổ khối đặc vào lưới 3D, làm nhoè rồi dùng để tối dần ở góc, gầm, khe.
import { MeshStandardMaterial, MeshPhysicalMaterial, CanvasTexture, RepeatWrapping, SRGBColorSpace, Data3DTexture, RGFormat, UnsignedByteType, LinearFilter, Vector3, DoubleSide, FrontSide, ShaderChunk, Plane } from 'three';

export const cutH = new Plane(new Vector3(0, -1, 0), 100), cutY = new Plane(new Vector3(0, 0, 1), 100);
const MIN = new Vector3(-.56, -.72, -.32), VOX = .08, N = [372, 122, 52];
const SIZE = new Vector3(...N).multiplyScalar(VOX);
const U = { uOcc: { value: null }, uMin: { value: MIN }, uSize: { value: SIZE } };

function blur(src, r) {
  let s = src;
  const step = [1, N[0], N[0] * N[1]], w = 1 / (2 * r + 1);
  for (let ax = 0; ax < 3; ax++) {
    const d = new Float32Array(s.length), n = N[ax], st = step[ax], [p, q] = [0, 1, 2].filter((i) => i !== ax);
    for (let j = 0; j < N[q]; j++) for (let i = 0; i < N[p]; i++) {
      const base = i * step[p] + j * step[q]; let sum = 0;
      for (let k = 0; k <= r; k++) sum += s[base + k * st];
      for (let k = 0; k < n; k++) { d[base + k * st] = sum * w; if (k + r + 1 < n) sum += s[base + (k + r + 1) * st]; if (k - r >= 0) sum -= s[base + (k - r) * st]; }
    }
    s = d;
  }
  return s;
}
const baked = new Map();
/** key: cùng một bộ khối thì dùng lại bản đã tính. */
export function bakeOcclusion(solids, key) {
  if (baked.has(key)) { U.uOcc.value = baked.get(key); return; }
  const occ = new Float32Array(N[0] * N[1] * N[2]), idx = (v, i) => (v * .001 - MIN.getComponent(i)) / VOX - .5;
  for (const s of solids) {
    if (s.mat === 'kinh' || s.group === 'tran') continue;
    const b = s.box, lo = [0, 1, 2].map((i) => Math.max(0, Math.ceil(idx(b[2 * i], i)))), hi = [0, 1, 2].map((i) => Math.min(N[i] - 1, Math.floor(idx(b[2 * i + 1], i))));
    for (let z = lo[2]; z <= hi[2]; z++) for (let y = lo[1]; y <= hi[1]; y++) occ.fill(1, (z * N[1] + y) * N[0] + lo[0], (z * N[1] + y) * N[0] + hi[0] + 1);
  }
  const s = blur(occ, 1), l = blur(blur(occ, 3), 2), data = new Uint8Array(occ.length * 2);
  for (let i = 0; i < occ.length; i++) { data[2 * i] = s[i] * 255; data[2 * i + 1] = l[i] * 255; }
  const t = new Data3DTexture(data, ...N);
  t.format = RGFormat; t.type = UnsignedByteType; t.minFilter = t.magFilter = LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true;
  U.uOcc.value = t; baked.set(key, t);
}
const swap = (s, x, y) => { if (!s.includes(x)) throw new Error('three.js đã đổi shader, cần sửa shade.js: ' + x); return s.replace(x, y); };
// Khử răng cưa làm toạ độ cắt bị ngoại suy ra ngoài tam giác nhìn nghiêng, để lọt vệt sáng 1 px qua mặt cắt; lấy mẫu centroid thì hết.
const centroid = (s, k) => swap(s, `#include <${k}>`, swap(ShaderChunk[k], 'varying vec3 vClipPosition', 'centroid varying vec3 vClipPosition'));
function patch(m) {
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = swap(swap(sh.vertexShader, '#include <common>', '#include <common>\nvarying vec3 vWp, vWn;'), '#include <project_vertex>',
      '#include <project_vertex>\nvWp = ( modelMatrix * vec4( transformed, 1. ) ).xyz; vWn = mat3( modelMatrix ) * objectNormal;');
    sh.fragmentShader = swap(swap(sh.fragmentShader, '#include <common>', `#include <common>
varying vec3 vWp, vWn; uniform highp sampler3D uOcc; uniform vec3 uMin, uSize;
vec2 occ( vec3 p ) { vec3 q = ( p - uMin ) / uSize; return all( greaterThan( q, vec3( 0. ) ) ) && all( lessThan( q, vec3( 1. ) ) ) ? texture( uOcc, q ).rg : vec2( 0. ); }`),
    '#include <aomap_fragment>', `
	vec3 wn = normalize( vWn ) * ( gl_FrontFacing ? 1. : - 1. );
	float near = max( 0., occ( vWp + wn * .11 ).r - .12 ), far = max( 0., occ( vWp + wn * .34 ).g - .1 ), wide = occ( vWp + wn * .75 ).g;
	float ao = clamp( 1. - near * .55 - far * .75 - wide * .55, .22, 1. );
	reflectedLight.indirectDiffuse *= mix( vec3( ao * ao * .9 + ao * .1 ), vec3( ao ), vec3( .75, .6, .5 ) );
	reflectedLight.indirectSpecular *= ao * ao;`);
    sh.vertexShader = centroid(sh.vertexShader, 'clipping_planes_pars_vertex'); sh.fragmentShader = centroid(sh.fragmentShader, 'clipping_planes_pars_fragment');
  };
  return m;
}

const canvas = (w, h, draw) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new CanvasTexture(c); t.wrapS = t.wrapT = RepeatWrapping; t.colorSpace = SRGBColorSpace; t.anisotropy = 8; return t;
};
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const mix = (hex, k) => '#' + [1, 3, 5].map((i) => Math.max(0, Math.min(255, Math.round(parseInt(hex.slice(i, i + 2), 16) * k))).toString(16).padStart(2, '0')).join('');
// sàn gỗ: ván 150 x 1200; ảnh phủ 2400 x 1200 mm
const planks = (base) => canvas(1024, 512, (g, w, h) => {
  const row = h / 8;
  for (let r = 0; r < 8; r++) for (let k = 0, off = [0, .4, .75, .2, .6, .1, .5, .85][r] * w / 2; k < 3; k++) {
    const x = off + (k - 1) * w / 2, tone = .93 + rnd() * .13;
    for (const dx of [0, w]) {
      g.fillStyle = mix(base, tone); g.fillRect(x + dx, r * row, w / 2, row);
      g.globalAlpha = .1; g.strokeStyle = mix(base, .6);
      for (let i = 0; i < 9; i++) { const y = r * row + rnd() * row; g.lineWidth = .5 + rnd(); g.beginPath(); g.moveTo(x + dx, y); g.bezierCurveTo(x + dx + w / 6, y + rnd() * 6 - 3, x + dx + w / 3, y + rnd() * 6 - 3, x + dx + w / 2, y); g.stroke(); }
      g.globalAlpha = 1; g.fillStyle = mix(base, .7); g.fillRect(x + dx, r * row, 1.5, row);
    }
    g.fillStyle = mix(base, .72); g.fillRect(0, r * row, w, 1.2);
  }
});
const grid = (base, line, n = 2, vary = .03) => canvas(512, 512, (g, w) => {
  const s = w / n; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { g.fillStyle = mix(base, 1 - vary + rnd() * 2 * vary); g.fillRect(i * s, j * s, s, s); }
  g.fillStyle = line; for (let i = 0; i < n; i++) { g.fillRect(i * s, 0, 2.5, w); g.fillRect(0, i * s, w, 2.5); }
});
const grain = (base) => canvas(512, 512, (g, w) => {
  g.fillStyle = base; g.fillRect(0, 0, w, w); g.strokeStyle = mix(base, .72);
  for (let i = 0; i < 90; i++) { const x = rnd() * w; g.globalAlpha = .04 + rnd() * .12; g.lineWidth = .6 + rnd() * 2; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + rnd() * 14 - 7, w / 3, x + rnd() * 14 - 7, w / 1.5, x, w); g.stroke(); }
});
// ốp tường chỗ để xe: các viên cao 600, rộng 100/200/300 xen kẽ như hình vẽ trên mặt cắt
const clad = () => canvas(1024, 1024, (g, w, h) => {
  const row = h / 4, mm = w / 2400;
  for (let r = 0; r < 4; r++) for (let x = -[0, 130, 60, 200][r]; x < 2400;) for (const t of [300, 100, 200]) {
    g.fillStyle = mix('#b9b1a4', .9 + rnd() * .2); g.fillRect(x * mm, r * row, t * mm, row); g.fillStyle = '#8d867b'; g.fillRect(x * mm, r * row, 1.6, row); g.fillRect(x * mm, r * row, t * mm, 1.6); x += t;
  }
});
const scale = (t, x, y = x) => { t.repeat.set(1 / x, 1 / y); return t; };

export function materials() {
  const std = (color, roughness = .8, o = {}) => patch(new MeshStandardMaterial({ color, roughness, ...o }));
  const tex = (map, roughness, o) => std('#ffffff', roughness, { map, ...o });
  const m = {
    tuong: std('#f4f3f1', .92), ngoai: std('#edecea', .95), san_lau: std('#cfcac1', .95), tran: std('#f7f5f1', .95, { shadowSide: FrontSide }), be_tong: std('#a5a099', .95), duong: std('#8f8d89', 1),
    wood: tex(scale(planks('#c4a987'), 2.4, 1.2), .55), tile: tex(scale(grid('#c3beb5', '#a39d93'), 1.2), .6), wet: tex(scale(grid('#a9aca9', '#8c8f8c', 4), 1.2), .45), plain: std('#bdb8ae', .9),
    op: tex(scale(clad(), 2.4), .8), go: tex(scale(grain('#c9b08c'), 1.1), .6), go_dam: tex(scale(grain('#8f7052'), 1.1), .55), trang: std('#f6f4ef', .45), da: std('#eceae5', .25),
    thep: std('#3b3d3f', .5, { metalness: .5 }), inox: std('#c4c6c7', .3, { metalness: .85 }), den: std('#1f2122', .25), su: std('#fbfaf7', .15), vai: std('#b7b1a5', .95), nem: std('#f1ede5', .95), chan: std('#8e9a8f', .95),
    ton: std('#c9cdcd', .55, { metalness: .15, side: DoubleSide }), la: std('#5d7f4c', .8, { side: DoubleSide }), chau_cay: std('#b98f6d', .9),
    guong: std('#e9eef0', .04, { metalness: 1 }), ao1: std('#7d8a99', .95), ao2: std('#d8cdbd', .95), ao3: std('#a8705a', .95), ao4: std('#4d5358', .95), kinh_op: std('#cfd8d3', .12),
    kinh: patch(new MeshPhysicalMaterial({ color: '#cfe0e2', roughness: .08, transparent: true, opacity: .26, side: DoubleSide, depthWrite: false })),
    lay_sang: patch(new MeshPhysicalMaterial({ color: '#dcebee', roughness: .35, transparent: true, opacity: .5, side: DoubleSide, depthWrite: false })),
  };
  for (const k in m) { m[k].clippingPlanes = [cutH, cutY]; m[k].clipShadows = true; m[k].name = k; }
  return m;
}

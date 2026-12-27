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
    if (s.hide || s.mat === 'kinh' || s.group === 'tran') continue;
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
// gạch 600 x 1200, cạnh dài dọc nhà, mạch thẳng; ảnh phủ 2400 x 1200 mm
const slabs = (base, line) => canvas(1024, 512, (g, w, h) => {
  for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { g.fillStyle = mix(base, .985 + rnd() * .03); g.fillRect(i * w / 2, j * h / 2, w / 2, h / 2); }
  g.fillStyle = line; for (const k of [0, .5]) { g.fillRect(k * w, 0, 2, h); g.fillRect(0, k * h, w, 2); }
});
// đá granite: nền xám ấm, đốm mịn
const granite = (base) => canvas(512, 512, (g, w) => {
  g.fillStyle = base; g.fillRect(0, 0, w, w);
  for (let i = 0; i < 9000; i++) { g.globalAlpha = .1 + rnd() * .3; g.fillStyle = mix(base, rnd() < .5 ? .6 : 1.35); const s = 1 + rnd() * 2.2; g.fillRect(rnd() * w, rnd() * w, s, s); }
  g.globalAlpha = 1;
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
// 16 bức tranh tự vẽ, tấm 4 x 4 ô; mỗi hình vẽ trên khung 100 x 100, phần chính nằm giữa để cắt dọc hay ngang đều được
const tranh = () => canvas(2048, 2048, (g, W) => {
  const S = W / 4, C = { kem: '#efe6d3', son: '#b9563b', dat: '#c98a5e', vang: '#dfb257', reu: '#6f7f5c', la: '#4e6b52', xanh: '#4d7387', troi: '#b9d0d3', dem: '#2c3d4f', hong: '#d79a94', nau: '#6b4a36', trang: '#fbf7ee' };
  const bg = (a, b = a) => { const t = g.createLinearGradient(0, 0, 0, 100); t.addColorStop(0, a); t.addColorStop(1, b); g.fillStyle = t; g.fillRect(0, 0, 100, 100); };
  const o = (c, x, y, r, r2 = r, a = 0) => { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, r, r2, a, 0, 7); g.fill(); };
  const r = (c, x, y, w, h) => { g.fillStyle = c; g.fillRect(x, y, w, h); };
  const hill = (c, y, amp, f, ph) => { g.fillStyle = c; g.beginPath(); g.moveTo(0, 100); for (let x = 0; x <= 100; x += 2) g.lineTo(x, y + Math.sin(x * f + ph) * amp + Math.sin(x * f * 2.3 + ph) * amp * .35); g.lineTo(100, 100); g.fill(); };
  const line = (c, w, ...p) => { g.strokeStyle = c; g.lineWidth = w; g.lineCap = 'round'; g.beginPath(); g.moveTo(p[0], p[1]); p.length > 4 ? g.quadraticCurveTo(p[2], p[3], p[4], p[5]) : g.lineTo(p[2], p[3]); g.stroke(); };
  const poly = (c, ...p) => { g.fillStyle = c; g.beginPath(); for (let i = 0; i < p.length; i += 2) g.lineTo(p[i], p[i + 1]); g.fill(); };
  const art = [
    () => { bg(C.kem, C.hong); o(C.son, 55, 38, 13); hill(C.dat, 58, 6, .07, 1); hill(C.reu, 70, 5, .09, 3); hill(C.la, 83, 4, .06, 0); },
    () => { bg(C.trang); for (const [x, k] of [[50, 1], [40, -1], [60, 1]]) { line(C.la, .9, 50, 92, 50, 55, x + k * 6, 18); for (let i = 0; i < 6; i++) for (const s of [-1, 1]) o(i % 2 ? C.reu : C.la, 50 + (x + k * 6 - 50) * i / 6 + s * 6, 76 - i * 10, 6.5, 2.3, s * -.6); } },
    () => { bg(C.kem); for (const [c, q] of [[C.son, 34], [C.dat, 26], [C.vang, 18], [C.trang, 10]]) { o(c, 50, 56, q); r(c, 50 - q, 56, 2 * q, 44); } o(C.dem, 72, 18, 6); },
    () => { bg(C.troi, C.kem); hill(C.xanh, 36, 5, .08, 2); for (let i = 0; i < 8; i++) hill([C.vang, C.reu, '#c9b35a', C.la][i % 4], 46 + i * 7, 3.5, .06 + i * .004, i * .9); },
    () => { bg('#dfe8df', '#a9c0b0'); for (const [x, y, q] of [[24, 74, 17], [74, 80, 20], [50, 90, 16]]) o(C.la, x, y, q, q * .33); line(C.reu, 1.3, 50, 86, 47, 65, 50, 48); for (const a of [-1.1, -.75, -.38, 0, .38, .75, 1.1]) { g.save(); g.translate(50, 50); g.rotate(a); o(Math.abs(a) > .6 ? '#e8b3b0' : '#d9827f', 0, -13, 5, 14); g.restore(); } o(C.vang, 50, 47, 4, 3); },
    () => { bg('#f0d9b5', C.troi); r(C.xanh, 0, 58, 100, 42); for (let i = 0; i < 16; i++) line('#8fb0b8', .6, (i * 37) % 90, 62 + i * 2.3, (i * 37) % 90 + 10, 62 + i * 2.3); poly(C.nau, 32, 60, 68, 60, 61, 67, 39, 67); poly(C.trang, 49, 24, 49, 58, 30, 58); poly(C.son, 52, 30, 52, 58, 66, 58); },
    () => { bg(C.trang); g.globalAlpha = .85; o(C.xanh, 40, 42, 21); o(C.vang, 61, 52, 18); o(C.son, 45, 66, 13); o(C.dem, 66, 30, 7); g.globalAlpha = 1; line(C.dem, .6, 18, 84, 82, 18); },
    () => { bg('#eef0e2'); for (const [x, w] of [[36, 3.4], [50, 4.6], [65, 3]]) for (let i = 0; i < 6; i++) r(i % 2 ? C.reu : '#84946b', x - w / 2, i * 17, w, 16); for (let i = 0; i < 14; i++) { const x = [36, 50, 65][i % 3], y = 10 + i * 6, s = i % 2 ? 1 : -1; o(C.la, x + s * 9, y + 3, 8, 1.7, s * .5); } },
    () => { bg('#e9e4da', '#cfd6d6'); hill('#b7c4c8', 40, 9, .09, 1); hill('#8fa4ad', 54, 8, .08, 3); hill('#617c8a', 69, 7, .07, 5); hill(C.dem, 85, 5, .08, 2); o('#f4c98b', 34, 22, 6); },
    () => { bg('#d9c3a5'); r(C.nau, 0, 76, 100, 24); poly(C.xanh, 41, 50, 59, 50, 63, 66, 57, 80, 43, 80, 37, 66); for (const [x, y, c] of [[50, 26, C.son], [38, 34, C.vang], [62, 33, C.trang], [44, 20, C.hong], [57, 19, C.vang]]) { line(C.la, .8, 50, 50, x, y); o(c, x, y, 6); o(C.nau, x, y, 1.8); } o(C.son, 74, 77, 6); o(C.vang, 27, 78, 5); },
    () => { bg('#a9c4c9', C.kem); [[4, 40, C.vang], [26, 32, '#e2a94c'], [50, 44, C.dat], [72, 35, C.vang]].forEach(([x, y, c], i) => { r(c, x, y, 23, 50); poly(C.son, x - 2, y, x + 25, y, x + 20, y - 8, x + 3, y - 8); r(C.nau, x + 8, 72, 7, 18); for (const k of [4, 14]) r(C.la, x + k, y + 10, 5, 9); o(C.son, x + 11, y + 27, 2.6, 3.2); }); r('#8c7a63', 0, 90, 100, 10); },
    () => { bg(C.kem); [C.dem, C.xanh, C.troi, C.vang, C.dat, C.son].forEach((c, i) => r(c, 10 + i * 13.6, 14 + (i * 29) % 23, 11.5, 72 - (i * 17) % 28)); },
    () => { bg('#f2c78f', '#e8967a'); o('#fbe7bd', 36, 48, 12); r(C.xanh, 0, 72, 100, 14); r('#e9cf9f', 0, 84, 100, 16); line(C.nau, 2.4, 58, 90, 56, 55, 65, 30); for (let i = 0; i < 8; i++) { const a = -3.5 + i * .55; line(C.la, 2, 65, 30, 65 + Math.cos(a) * 14, 26 + Math.sin(a) * 12, 65 + Math.cos(a) * 24, 36 + Math.sin(a) * 12); } },
    () => { bg('#e7dccb'); for (let i = 0; i < 9; i++) { g.strokeStyle = i % 3 ? C.nau : C.son; g.lineWidth = i % 3 ? .7 : 1.6; g.beginPath(); for (let a = 0; a <= 6.4; a += .1) g.lineTo(50 + Math.cos(a) * (6 + i * 4.2 + Math.sin(a * 3 + i) * 1.8), 50 + Math.sin(a) * (6 + i * 4.2 + Math.cos(a * 2 + i) * 1.8)); g.stroke(); } },
    () => { bg(C.dem, '#4b6478'); o('#f3e6c4', 58, 34, 15); line('#1b2430', 2, 0, 74, 40, 66, 82, 42); line('#1b2430', 1.2, 36, 66, 48, 50, 50, 34); line('#1b2430', 1, 60, 57, 76, 60, 88, 56); for (let i = 0; i < 16; i++) o(i % 3 ? C.hong : C.trang, 22 + (i * 23) % 62, 68 - (i * 13) % 34, 2.3); },
    () => { bg(C.troi, C.trang); hill(C.reu, 48, 3, .07, 1); for (let i = 0; i < 130; i++) { const y = 52 + i * .36; o([C.son, C.vang, C.hong, C.trang][i % 4], (i * 61.8) % 100, y, .8 + (y - 50) * .045); } },
  ];
  art.forEach((draw, i) => { g.save(); g.translate(i % 4 * S, Math.floor(i / 4) * S); g.beginPath(); g.rect(0, 0, S, S); g.clip(); g.scale(S / 100, S / 100); draw(); g.restore(); });
});
// bằng khen mẫu: chỉ có tiêu đề và dòng chấm, không ghi tên người hay cơ quan
const bangKhen = () => canvas(2048, 1448, (g, W, H) => {
  [['BẰNG KHEN', '#fdf6e0', '#b3261e', '#c9992f'], ['GIẤY KHEN', '#fffaf0', '#c0392b', '#c0392b'], ['BẰNG KHEN', '#f8efcf', '#a51f1a', '#a87a1f'], ['GIẤY CHỨNG NHẬN', '#f7faf6', '#1f4e79', '#3f7a63']].forEach(([title, paper, ink, edge], i) => {
    g.save(); g.translate(i % 2 * W / 2, (i >> 1) * H / 2); g.scale(W / 2 / 420, H / 2 / 297);
    g.fillStyle = paper; g.fillRect(0, 0, 420, 297); g.strokeStyle = edge; g.lineWidth = 7; g.strokeRect(13, 13, 394, 271); g.lineWidth = 1.2; g.strokeRect(21, 21, 378, 255);
    for (const x of [28, 392]) for (const y of [28, 269]) { g.fillStyle = edge; g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); g.fillStyle = paper; g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill(); }
    g.fillStyle = edge; g.beginPath(); for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, r = k % 2 ? 6 : 14; g.lineTo(210 + Math.cos(a) * r, 52 + Math.sin(a) * r); } g.fill();
    g.fillStyle = ink; g.textAlign = 'center'; g.font = `bold ${title.length > 10 ? 31 : 42}px "Times New Roman", serif`; g.fillText(title, 210, 113);
    g.strokeStyle = '#7d7568'; g.lineWidth = 1.3; g.setLineDash([1.5, 3]); for (const [y, w] of [[143, 230], [165, 280], [187, 200]]) { g.beginPath(); g.moveTo(210 - w / 2, y); g.lineTo(210 + w / 2, y); g.stroke(); } g.setLineDash([]);
    g.globalAlpha = .8; g.strokeStyle = '#c62828'; g.lineWidth = 2.4; g.beginPath(); g.arc(300, 233, 21, 0, 7); g.stroke(); g.lineWidth = 1; g.beginPath(); g.arc(300, 233, 14, 0, 7); g.stroke(); g.globalAlpha = 1;
    g.strokeStyle = '#27407a'; g.lineWidth = 1.6; g.beginPath(); g.moveTo(292, 238); g.bezierCurveTo(305, 212, 314, 256, 324, 230); g.bezierCurveTo(332, 218, 334, 244, 352, 228); g.stroke();
    g.restore();
  });
});
// khảm xà cừ trên gỗ đen: hàng trên là ba ô vuông (hoa mai chim, mẫu đơn, mặt đôn), hàng dưới là mặt bàn
const kham = () => canvas(2048, 1024, (g, W, H) => {
  let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, xa = ['#f6f3ec', '#d3ebe5', '#f1d6e2', '#dfebcf', '#d2dcf4', '#efe3c8'], pick = () => xa[Math.floor(rnd() * xa.length)];
  const petal = (x, y, a, l, r) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = pick(); g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(l * .35, -r, l * .85, -r, l, 0); g.bezierCurveTo(l * .85, r, l * .35, r, 0, 0); g.fill(); g.restore(); };
  const flower = (x, y, R, n) => { for (let i = 0; i < n; i++) petal(x, y, i / n * 6.283 + .3, R, R * .42); if (n > 5) for (let i = 0; i < n - 2; i++) petal(x, y, i / (n - 2) * 6.283, R * .6, R * .27); g.fillStyle = '#171313'; g.beginPath(); g.arc(x, y, R * .16, 0, 7); g.fill(); };
  const twig = (p, w) => { g.strokeStyle = pick(); g.lineWidth = w; g.lineCap = 'round'; g.beginPath(); g.moveTo(p[0], p[1]); g.bezierCurveTo(...p.slice(2)); g.stroke(); };
  const bird = (x, y, s) => { g.save(); g.translate(x, y); g.scale(s, Math.abs(s)); petal(-34, 8, -.35, 62, 17); petal(-10, 0, 2.7, 58, 11); petal(-14, -2, 2.95, 66, 8); petal(-6, -4, -2.2, 46, 13); g.fillStyle = xa[0]; g.beginPath(); g.arc(28, -16, 11, 0, 7); g.fill(); petal(36, -17, .1, 15, 3); g.fillStyle = '#171313'; g.beginPath(); g.arc(31, -18, 2.4, 0, 7); g.fill(); g.restore(); };
  const edge = (x, y, w, h) => { g.strokeStyle = '#d9ebe6'; g.lineWidth = 5; g.strokeRect(x + 20, y + 20, w - 40, h - 40); g.lineWidth = 2; g.strokeRect(x + 32, y + 32, w - 64, h - 64); for (const [a, b] of [[x + 48, y + 48], [x + w - 48, y + 48], [x + 48, y + h - 48], [x + w - 48, y + h - 48]]) flower(a, b, 17, 5); };
  g.fillStyle = '#171313'; g.fillRect(0, 0, W, H); for (let i = 0; i < 900; i++) { g.strokeStyle = `rgba(${i % 2 ? '6,4,4' : '62,52,48'},.16)`; g.lineWidth = 1 + rnd() * 2; const y = rnd() * H; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(W * .3, y + 14, W * .6, y - 14, W, y + 6); g.stroke(); }
  // ô 0: cành mai và đôi chim
  edge(0, 0, 512, 512); twig([90, 440, 150, 330, 250, 360, 420, 110], 11); twig([215, 340, 180, 260, 150, 220, 130, 130], 7); twig([300, 285, 350, 300, 390, 320, 425, 350], 6);
  for (const [x, y, r] of [[130, 130, 36], [168, 215, 30], [412, 118, 38], [365, 190, 30], [425, 352, 34], [118, 395, 28], [330, 300, 26]]) flower(x, y, r, 5); for (let i = 0; i < 14; i++) petal(100 + rnd() * 310, 130 + rnd() * 290, rnd() * 6, 26, 7); bird(262, 215, 1.15); bird(235, 420, -.95);
  // ô 1: mẫu đơn
  g.save(); g.translate(512, 0); edge(0, 0, 512, 512); twig([256, 455, 240, 380, 270, 320, 256, 240], 10); twig([252, 400, 180, 380, 150, 340, 135, 300], 7); twig([258, 390, 330, 370, 360, 340, 385, 300], 7);
  for (const [x, y, a] of [[200, 400, 3.6], [312, 400, -.5], [180, 350, 2.6], [330, 345, .5], [215, 310, 3.9], [300, 305, -.9], [256, 440, .1], [250, 440, 3]]) petal(x, y, a, 70, 20); flower(256, 205, 88, 9); flower(130, 285, 50, 8); flower(388, 285, 50, 8); bird(120, 130, 1); bird(395, 125, -1); g.restore();
  // ô 2: hoa tròn cho mặt đôn
  g.save(); g.translate(1024, 0); edge(0, 0, 512, 512); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; flower(256 + Math.cos(a) * 155, 256 + Math.sin(a) * 155, 32, 5); petal(256 + Math.cos(a + .39) * 128, 256 + Math.sin(a + .39) * 128, a + .39, 62, 14); } flower(256, 256, 95, 10); g.restore();
  // mặt bàn: cành hoa hai bên, chừa giữa cho khay trà
  g.save(); g.translate(0, 512); g.scale(1, 1.05); g.beginPath(); edge(0, 0, 2048, 487); for (const s of [1, -1]) { g.save(); g.translate(1024, 0); g.scale(s, 1); twig([330, 410, 480, 250, 640, 380, 900, 110], 11); twig([560, 320, 560, 230, 520, 170, 470, 120], 7); twig([720, 275, 790, 320, 850, 350, 900, 370], 7); for (const [x, y, r] of [[470, 118, 40], [620, 310, 48], [890, 118, 44], [900, 368, 42], [780, 215, 34], [390, 360, 36], [545, 215, 30]]) flower(x, y, r, r > 41 ? 8 : 5); for (let i = 0; i < 18; i++) petal(370 + rnd() * 540, 110 + rnd() * 280, rnd() * 6, 32, 8); bird(680, 140, 1.2); bird(760, 400, -1); g.restore(); } g.restore();
});
// gạch vuông 100 x 100 xen kẽ be và nâu, mỗi màu 7 sắc độ, tông sáng, không có viên đậm (chủ nhà yêu cầu); ảnh phủ 1600 x 1600 mm
const mosaic = () => canvas(2048, 2048, (g, w) => {
  const s = w / 16, be = ['#f8f3e8', '#f3ebdb', '#eee4d1', '#e9dcc5', '#e4d5bb', '#f5efe2', '#ece0cc'], nau = ['#dcc5aa', '#d4b997', '#ccae8b', '#c4a27e', '#bb9773', '#d8bfa2', '#c9a985'];
  g.fillStyle = '#f1ece1'; g.fillRect(0, 0, w, w);
  for (let i = 0; i < 16; i++) for (let j = 0; j < 16; j++) {
    const c = ((i + j) % 2 ? nau : be)[Math.floor(rnd() * 7)], x = i * s + 3, y = j * s + 3, q = s - 6, t = g.createLinearGradient(x, y, x + q, y + q);
    t.addColorStop(0, mix(c, 1.06)); t.addColorStop(1, mix(c, .95)); g.fillStyle = t; g.beginPath(); g.roundRect(x, y, q, q, 5); g.fill();
  }
});
const scale = (t, x, y = x) => { t.repeat.set(1 / x, 1 / y); return t; };

export function materials() {
  const std = (color, roughness = .8, o = {}) => patch(new MeshStandardMaterial({ color, roughness, ...o }));
  const tex = (map, roughness, o) => std('#ffffff', roughness, { map, ...o });
  const m = {
    tuong: std('#f4f3f1', .92), ngoai: std('#edecea', .95), nau: std('#8f5645', .92), san_lau: std('#cfcac1', .95), tran: std('#f7f5f1', .95, { shadowSide: FrontSide }), be_tong: std('#a5a099', .95), duong: std('#8f8d89', 1),
    wood: tex(scale(planks('#c4a987'), 2.4, 1.2), .55), tile: tex(scale(grid('#c3beb5', '#a39d93'), 1.2), .6), men: tex(scale(slabs('#e9e5dc', '#bdb7ab'), 2.4, 1.2), .22), da_thang: tex(scale(granite('#8d8881'), .6), .25), wet: tex(scale(grid('#a9aca9', '#8c8f8c', 4), 1.2), .45), plain: std('#bdb8ae', .9),
    op: tex(scale(clad(), 2.4), .8), go: tex(scale(grain('#e9e1d2'), 1.1), .6), go_dam: tex(scale(grain('#e2d8c6'), 1.1), .55), go_thanh_gia: tex(scale(grain('#8f7052'), 1.1), .55), trang: std('#f6f4ef', .45), da: std('#eceae5', .25),
    thep: std('#3b3d3f', .5, { metalness: .5 }), nhom: std('#f8f8f6', .35), inox: std('#c4c6c7', .3, { metalness: .85 }), den: std('#1f2122', .25), su: std('#fbfaf7', .15), rem: std('#ddd2bf', .95, { side: DoubleSide }), vai: std('#b7b1a5', .95), nem: std('#f1ede5', .95), chan: std('#8e9a8f', .95),
    ton: std('#c9cdcd', .55, { metalness: .15, side: DoubleSide }), la: std('#5d7f4c', .8, { side: DoubleSide }), chau_cay: std('#b98f6d', .9),
    xe_do: std('#a8262b', .28), xe_den: std('#17181b', .18), lop: std('#26272a', .9), den_do: std('#c2231f', .3),
    ao_me: std('#7fa3cc', .6, { side: DoubleSide }), ao_giuse: std('#8a6240', .7, { side: DoubleSide }), da_tuong: std('#e3bd9c', .6), toc: std('#4a3426', .8), vang: std('#c9a24e', .35, { metalness: .7 }),
    guong: std('#e9eef0', .04, { metalness: 1 }), ao1: std('#7d8a99', .95), ao2: std('#d8cdbd', .95), ao3: std('#a8705a', .95), ao4: std('#4d5358', .95), kinh_op: std('#cfd8d3', .12),
    kinh: patch(new MeshPhysicalMaterial({ color: '#cfe0e2', roughness: .08, transparent: true, opacity: .26, side: DoubleSide, depthWrite: false })),
    kinh_mo: patch(new MeshPhysicalMaterial({ color: '#e3eaea', roughness: .6, transparent: true, opacity: .86, side: DoubleSide, depthWrite: false })),
    lay_sang: patch(new MeshPhysicalMaterial({ color: '#dcebee', roughness: .35, transparent: true, opacity: .5, side: DoubleSide, depthWrite: false })),
  };
  m.go_den = tex(scale(grain('#262120'), 1.1), .26); m.kham = tex(kham(), .22);
  m.nau_wc = tex(scale(grid('#5d3f2e', '#8b7363', 4, .07), 1.2), .5); m.nau_san = tex(scale(grid('#5d3f2e', '#8b7363', 2, .05), 1.2), .55); m.den_sang = std('#fff3dc', .5, { emissive: '#ffe2b0', emissiveIntensity: 2.2 }); m.gach_the = tex(scale(mosaic(), 1.6), .3); m.tranh = tex(tranh(), .7); m.bang_khen = tex(bangKhen(), .5);
  for (const k in m) { m[k].clippingPlanes = [cutH, cutY]; m[k].clipShadows = true; m[k].name = k; }
  return m;
}

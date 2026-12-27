import { WebGLRenderer, Scene, PerspectiveCamera, Color, HemisphereLight, DirectionalLight, PointLight, SpotLight, PMREMGenerator, NeutralToneMapping, PCFShadowMap, Group, Mesh, MeshBasicMaterial, BufferGeometry, Float32BufferAttribute, PlaneGeometry, CircleGeometry, ShadowMaterial, Raycaster, Vector2, Vector3, Box3, MathUtils, DoubleSide, Timer } from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { sections } from './geo.js';
import { materials, bakeOcclusion, cutH, cutY } from './shade.js';
import { buildHouse, buildDoors } from './house.js';
import { buildFurniture } from './furniture.js';
import { Walker } from './walk.js';
import { Tour } from './tour.js';

const $ = (s) => document.querySelector(s), D = JSON.parse($('#data').textContent), stage = $('#stage'), canvas = $('#gl');
const calm = matchMedia('(prefers-reduced-motion: reduce)'), say = (t) => { $('#say').textContent = t; };
const { clamp, lerp } = MathUtils;

let renderer;
try { renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); } catch (e) { $('#load').textContent = 'Trình duyệt này không mở được 3D (WebGL). Hãy thử Chrome hoặc Edge bản mới.'; throw e; }
renderer.toneMapping = NeutralToneMapping; renderer.toneMappingExposure = 1;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = PCFShadowMap; renderer.shadowMap.autoUpdate = false; renderer.localClippingEnabled = true;
const BG = new Color('#dde0df'), scene = new Scene(); scene.background = BG;
const camera = new PerspectiveCamera(35, 1, .05, 200);
const makeEnv = () => { const pm = new PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; pm.dispose(); };
makeEnv(); scene.environmentIntensity = .32;
canvas.addEventListener('webglcontextrestored', () => { makeEnv(); shade(); });      // điện thoại có thể thu hồi GPU khi trang nằm nền
scene.add(new HemisphereLight('#ffffff', '#dedcd8', 1.9));
const sun = new DirectionalLight('#fff6ea', 2.7), mid = new Vector3(14, 3, 1.75);
sun.position.copy(mid).add(new Vector3(-9, 19, 10)); sun.target.position.copy(mid); sun.castShadow = true;
Object.assign(sun.shadow.camera, { left: -17, right: 17, top: 13, bottom: -13, near: 1, far: 45 }); sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -.0004; sun.shadow.normalBias = .025; sun.shadow.radius = 2;
scene.add(sun, sun.target);
// gương lavabo hai tầng: đèn thanh rọi xuống, tầm ngắn nên không đổ bóng; mặt gương soi thật nhưng chỉ bật khi đang đứng gần phía trước vì mỗi khung hình phải vẽ thêm một lần
const glasses = D.furn.filter((f) => f.k === 'guongden').map(({ r, h, f }) => {
  const x = (r[0] + r[2]) / 2000, z = f ? D.F1 : 0, l = new SpotLight('#ffe6bd', 5, 1.9, 1.15, 1, 1.4); l.position.set(x, (z + h[1]) / 1000, r[3] / 1000 - .092); l.target.position.set(x, z / 1000, r[3] / 1000 - .212); scene.add(l, l.target);
  const m = new Reflector(new CircleGeometry((r[2] - r[0] - 24) / 2000, 72), { textureWidth: 1024, textureHeight: 1024, clipBias: .002, multisample: 4 }); m.position.set(x, z / 1000 + (h[0] + h[1]) / 2000, (r[3] - 23) / 1000); m.rotation.y = Math.PI; m.visible = false; scene.add(m); return m;
});
const lamps = [0, 1].map(() => { const l = new PointLight('#fff1de', 0, 7, 1.6); scene.add(l); return l; });

// --- mô hình
const mats = materials(), house = new Group(); scene.add(house);
const B = buildHouse(D); buildFurniture(B, D); bakeOcclusion(B.solids, 'du');
const meshes = B.meshes(mats, house), doors = buildDoors(D, mats, house);
const ground = new Mesh(new PlaneGeometry(120, 120), new ShadowMaterial({ opacity: .16 })); ground.rotation.x = -Math.PI / 2; ground.position.set(14, -.47, 1.75); ground.receiveShadow = true; scene.add(ground);

// --- mặt tô chỗ cắt
const caps = new Group(); scene.add(caps);
const STRUCT = new Set(['tuong', 'ngoai', 'san_lau', 'be_tong']), capMat = {};
const capColor = (m) => (STRUCT.has(m) ? '#4b4640' : m === 'go' || m === 'wood' ? '#c2b59c' : m === 'go_dam' ? '#b3a48a' : m === 'thep' || m === 'den' ? '#2d2f30' : m === 'trang' || m === 'tran' ? '#cfcac0' : '#' + mats[m].color.clone().multiplyScalar(.75).getHexString());
const hidden = new Set();
const mode = { cut: null, at: { h0: 2100, h1: D.F1 + 2100, y: 1760 } };
function redraw() {
  for (const m of caps.children) m.geometry.dispose(); caps.clear();
  // lệch 0,37 mm để mặt cắt không bao giờ trùng một mặt khối (nếu trùng sẽ nhấp nháy)
  const { cut, at } = mode, axis = cut === 'y' ? 'y' : 'h', v = cut ? at[cut] + .37 : 0, off = (g) => hidden.has(g) || (g === 'tran' && cut && axis === 'h');      // cắt ngang thì bỏ trần để nhìn vào phòng
  cutH.constant = cut && axis === 'h' ? v / 1000 : 1e3; cutY.constant = cut === 'y' ? -v / 1000 : 1e3;
  if (cut) {
    const bins = {};
    for (const [s, p] of sections(B.solids, axis, v)) {
      if (off(s.group) || s.mat === 'kinh' || s.mat === 'lay_sang') continue;
      const c = capColor(s.mat), t = (bins[c] ??= []), e = STRUCT.has(s.mat) ? .0012 : .0006;      // tường luôn nằm trên đồ đạc
      for (let k = 1; k < p.length - 1; k++) for (const q of [p[0], p[k], p[k + 1]]) t.push(q[0] / 1000, q[1] / 1000 + (axis === 'h' ? e : 0), q[2] / 1000 - (axis === 'y' ? e : 0));
    }
    for (const c in bins) { const g = new BufferGeometry(); g.setAttribute('position', new Float32BufferAttribute(bins[c], 3)); caps.add(new Mesh(g, capMat[c] ??= new MeshBasicMaterial({ color: c, side: DoubleSide }))); }
  }
  for (const m of meshes) m.visible = !off(m.userData.group);
  for (const d of doors) if (d.fan) d.fan.visible = !off('tran');
  shade();
}
const shade = () => { renderer.shadowMap.needsUpdate = true; dirty = true; };
let dirty = true;

// --- máy quay
const orbit = new OrbitControls(camera, canvas); orbit.enableDamping = !calm.matches; orbit.dampingFactor = .09; orbit.zoomToCursor = true; orbit.minDistance = 1.2; orbit.maxDistance = 140;
orbit.addEventListener('change', () => { dirty = true; }); orbit.addEventListener('start', () => { fly = null; });
const walker = new Walker(D, camera, B.solids, doors); walker.furniture = true;
const box = (x0, x1, h0, h1, y0 = 0, y1 = D.W) => new Box3(new Vector3(x0, h0, y0).divideScalar(1000), new Vector3(x1, h1, y1).divideScalar(1000));
const WHOLE = box(-420, D.L, -450, 8600), VIEWS = {
  tong: { name: 'Toàn cảnh', box: WHOLE, dir: [-1, .62, 1.15], tall: [-1, .75, .42], max: Math.PI / 2 - .02 },
  truoc: { name: 'Mặt trước', box: box(-420, 9000, -450, 5200), dir: [-1, .16, .3], tall: [-1, .16, .3], max: Math.PI / 2 - .02 },
  sau: { name: 'Phía sau', box: box(19000, D.L, -450, 8000), dir: [1, .55, .62], tall: [1, .6, .4], max: Math.PI / 2 - .02 },
  tret: { name: 'Tầng trệt', box: box(0, D.L, 0, 2100), dir: [-.12, 1, .62], tall: [-.55, 1, 0], cut: 'h0', f: 0, max: 1.45 },
  lau: { name: 'Lầu 1', box: box(12900, D.L, D.F1, D.F1 + 2100), dir: [-.12, 1, .62], tall: [-.55, 1, 0], cut: 'h1', f: 1, max: 1.45 },
  doc: { name: 'Cắt dọc', box: WHOLE, dir: [-.06, .1, -1], tall: [-.55, .25, -1], cut: 'y', max: Math.PI / 2 - .02 },
};
let view = 'tong', fly = null, fitAspect = 1;
/** Lùi máy vừa đủ để hộp bao nằm gọn trong khung, chừa lề. */
function fit(v) {
  const tall = camera.aspect < .95, d = new Vector3(...(tall ? v.tall : v.dir)).normalize(), t = v.box.getCenter(new Vector3()), fov = 30, H = stage.clientHeight, top = v.cut ? 76 / H : 0, half = Math.tan(MathUtils.degToRad(fov / 2)), k = half * .93 * (1 - top), kx = half * .93 * camera.aspect;
  const right = new Vector3().crossVectors(new Vector3(0, 1, 0), d).normalize(), up = new Vector3().crossVectors(d, right); let dist = 1;
  const corners = []; for (let i = 0; i < 8; i++) corners.push(new Vector3(i & 1 ? v.box.max.x : v.box.min.x, i & 2 ? v.box.max.y : v.box.min.y, i & 4 ? v.box.max.z : v.box.min.z).sub(t));
  // dời tâm để khung cân, rồi lấy khoảng cách lớn nhất cần cho 8 góc
  for (let it = 0; it < 6; it++) {
    dist = Math.max(...corners.map((p) => Math.max(Math.abs(p.dot(right)) / kx, Math.abs(p.dot(up)) / k) + p.dot(d)));
    const s = (ax) => { const q = corners.map((p) => p.dot(ax) / (dist - p.dot(d))); return (Math.max(...q) + Math.min(...q)) / 2 * dist; };
    const o = right.clone().multiplyScalar(s(right)).addScaledVector(up, s(up)); t.add(o); for (const p of corners) p.sub(o);
  }
  t.addScaledVector(up, half * dist * top);      // nhường chỗ cho thanh trượt mặt cắt ở mép trên
  return { pos: t.clone().addScaledVector(d, dist), target: t, fov };
}
const now = () => ({ pos: camera.position.clone(), target: walker.on ? camera.position.clone().add(walker.pose().dir.clone().multiplyScalar(3)) : orbit.target.clone(), fov: camera.fov });
function aim(p) { camera.position.copy(p.pos); camera.fov = p.fov; camera.updateProjectionMatrix(); camera.lookAt(p.target); dirty = true; }
function go(to, ms, done) {
  if (calm.matches || !ms) { fly = null; aim(to); done?.(); return; }
  fly = { a: now(), b: to, t: 0, ms, done }; dirty = true;
}
function setView(id, ms = 1100, glide = false) {
  endTour();
  const v = VIEWS[id], leaving = walker.on; view = id;
  const from = now(); walker.on = false; orbit.target.copy(from.target);
  stage.classList.remove('walk'); $('#pad').hidden = true;
  mode.cut = v.cut ?? null; if (leaving) { setDoors(false); for (const k of kept) { hidden.add(k); $(`[data-layer=${k}]`).checked = false; } kept.clear(); }
  lamps.forEach((l) => { l.intensity = 0; });
  orbit.maxPolarAngle = v.max; orbit.enabled = false;
  sun.position.z = mid.z + (v.cut === 'y' ? -10 : 10);      // cắt dọc nhìn từ bên trái nên cho nắng vào từ phía đó
  redraw(); chrome();
  const to = fit(v); fitAspect = camera.aspect;
  // xả quán tính còn lại của lần kéo trước, nếu không máy quay sẽ trôi tiếp sau khi tới nơi
  go(to, leaving && !glide ? 0 : ms, () => { orbit.enableDamping = false; orbit.update(); aim(to); orbit.target.copy(to.target); orbit.enabled = true; orbit.update(); orbit.enableDamping = !calm.matches; });
  say(v.name);
}
// --- vào phòng: chỗ đứng và điểm nhìn (mm)
const SPAWN = {
  xe: [600, 1500, 4350, 1900], khach: [5000, 1500, 11000, 1750], tho: [9600, 1500, 13080, 1850], bep: [15450, 1350, 18900, 2500], wc1: [20800, 2280, 20350, 3300, -.5], lavabo: [20700, 1050, 19700, 1900],
  ngu1: [21450, 1000, 24300, 1900], thaydo: [25000, 1500, 26200, 3000], san: [28000, 420, 26600, 1900], kho: [27250, 2000, 27700, 3300],
  chung: [15500, 1500, 19000, 2100], thong: [20850, 420, 19700, 1900, -.5], wc2: [21600, 2300, 20500, 3300, -.4], ngu2: [22350, 1000, 25600, 2300], bancong: [27900, 2850, 26700, 700, -.2],
};
let room = null, wide = false, from = null; const kept = new Set(); const SMALL = new Set(['wc1', 'wc2', 'kho', 'san', 'thaydo', 'lavabo']);
function enter(id) {
  endTour();
  const r = D.rooms.find((q) => q.id === id), [x, y, tx, ty, tilt] = SPAWN[id];
  orbit.enabled = false; mode.cut = null;
  roofOn();
  redraw(); setDoors(true, true);
  const h = r.f ? D.F1 : id === 'xe' ? D.YARD : 0; walker.enter(x, y, h, Math.atan2(ty - y, tx - x)); room = id; wide = SMALL.has(id); from = where()?.id; if (tilt) walker.pitch = tilt;
  stage.classList.add('walk'); $('#pad').hidden = false; view = null; fly = null; light(); chrome(); camera.fov = lens(); walkCam(); $('#pRooms').hidePopover(); canvas.focus({ preventScroll: true });
  say('Đang đứng trong ' + nice(r.name));
}
// trong phòng thì luôn có mái và trần; ra ngoài sẽ trả lại lựa chọn cũ
function roofOn() { for (const k of ['mai', 'tran']) if (hidden.delete(k)) { kept.add(k); $(`[data-layer=${k}]`).checked = true; } }

// --- tham quan tự động: từ toàn cảnh bay xuống cổng, đi hết hai tầng rồi bay ra phía sau
let tour = null, pace = 1; const PACE = [1, 1.2, 1.5, 2];      // bấm nút tốc độ thì đổi vòng qua các mức này
function startTour() {
  if (walker.on) setView('tong', 0);
  endTour(); tour = new Tour(); orbit.enabled = false; mode.cut = null; roofOn(); sun.position.z = mid.z + 10; view = null; redraw(); setDoors(true); chrome(); tourBar();
  const [x, y] = Tour.start, eye = new Vector3(x / 1000, D.STREET / 1000 + 1.6, y / 1000); wide = false;
  const walk = () => {
    walker.enter(x, y, D.STREET, 0); room = 'xe'; from = null; stage.classList.add('walk'); light(); chrome(); camera.fov = lens(); walkCam(); tourBar(); canvas.focus({ preventScroll: true });
  };
  go(fit(VIEWS.tong), 900, () => go({ pos: eye, target: eye.clone().add(new Vector3(3, 0, 0)), fov: lens() }, 4200, walk));
}
function endTour() { if (!tour) return; tour = null; tourBar(); }
/** Dừng giữa chừng: đang trong nhà thì đứng lại đó để tự đi tiếp, đang bay thì về toàn cảnh. */
function quitTour() { if (!tour) return; const inside = walker.on; endTour(); if (!inside) { setView('tong'); return; } $('#pad').hidden = false; chrome(); canvas.focus({ preventScroll: true }); }
function pauseTour(on = !tour.paused) { if (!tour || !walker.on) return; tour.paused = on; tourBar(); dirty = true; }
function tourBar() {
  $('#tourBar').hidden = !tour; if (!tour) return;
  $('#pad').hidden = true; $('#tourCap').textContent = tour.cap; $('#tourPause').textContent = tour.paused ? 'Đi tiếp' : 'Tạm dừng'; $('#tourPause').disabled = !walker.on;
}
const paceText = () => { const s = String(pace).replace('.', ','); $('#tourPace b').textContent = s + '×'; $('#tourPace').setAttribute('aria-label', `Tốc độ ${s} lần`); };
$('#tourPace').onclick = () => { pace = PACE[(PACE.indexOf(pace) + 1) % PACE.length]; paceText(); say($('#tourPace').getAttribute('aria-label')); }; paceText();
$('#tourPause').onclick = () => pauseTour(); $('#tourQuit').onclick = quitTour;
const lens = () => clamp((wide ? 80 : 68) / Math.sqrt(Math.max(.55, Math.min(1, camera.aspect))), 60, 88);
function walkCam() { const { pos, dir } = walker.pose(); camera.position.copy(pos); camera.updateProjectionMatrix(); camera.lookAt(pos.clone().add(dir)); dirty = true; }
/** Hai đèn trần đi theo người, chỉ sáng ở phòng đang đứng. */
const LAMP = { xe: null, san: null, bancong: null, khach: [[6800, 1700], [10400, 1700]], tho: [[6800, 1700], [10400, 1700]], bep: [[16700, 1700], [18300, 1700]], wc1: [[20200, 2700]], lavabo: [[20100, 700]], ngu1: [[22600, 1500], [25300, 2400]], thaydo: [[22600, 1500], [25600, 2250]], kho: [[27700, 3000]], chung: [[16300, 1700], [18300, 1700]], thong: [[18300, 1700], [20100, 600]], wc2: [[20700, 2700]], ngu2: [[23200, 1500], [25200, 1600]] };
const where = () => { const { x, y, h } = walker, f = h > 2000 ? 1 : 0;
  if (x > 19280 && x < 21080 && y < 1200) return D.rooms.find((r) => r.id === (f ? 'thong' : 'lavabo'));      // hành lang không thuộc phòng nào
  return D.rooms.filter((r) => r.f === f && r.rects.some((q) => x >= q[0] && x <= q[2] && y >= q[1] && y <= q[3])).sort((a, b) => size(a) - size(b))[0]; };
const size = (r) => r.rects.reduce((s, q) => s + (q[2] - q[0]) * (q[3] - q[1]), 0);      // khu nhỏ nằm trong phòng lớn (thờ, thay đồ) thì lấy khu nhỏ
function light() { const L = LAMP[room], f = walker.h > 2000 ? D.F1 : 0; lamps.forEach((l, i) => { const p = L?.[i]; l.intensity = p ? 3.2 : 0; if (p) l.position.set(p[0] / 1000, (f + 2450) / 1000, p[1] / 1000); }); }

// --- cửa
function setDoors(open, instant) { for (const d of doors) if (!d.own) { d.goal = open ? 1 : 0; if (instant || calm.matches) { d.t = d.goal; d.set(d.t); } } syncDoors(); shade(); }
const syncDoors = () => { const open = doors.every((d) => d.own || d.goal); $('#bDoors').textContent = open ? 'Đóng cửa' : 'Mở cửa'; $('#bDoors').dataset.open = open ? 1 : ''; };

// --- nhãn phòng
const tags = D.rooms.map((r) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'tag'; b.innerHTML = `<b></b>${r.area ? '<span></span>' : ''}`; b.firstChild.textContent = nice(r.name); if (r.area) b.lastChild.textContent = String(r.area).replace('.', ',') + ' m²'; b.title = 'Vào ' + nice(r.name); b.onclick = () => enter(r.id); $('#tags').append(b); return { b, r, p: new Vector3(r.at[0] / 1000, ((r.f ? D.F1 : 0) + 300) / 1000, r.at[1] / 1000) }; });
function nice(s) { return s === 'WC' ? s : s[0] + s.slice(1).toLowerCase(); }
let showTags = true; const v3 = new Vector3();
function placeTags() {
  const f = VIEWS[view]?.f, W = stage.clientWidth, H = stage.clientHeight, used = [], on = showTags && f !== undefined && !fly;
  for (const { b, r, p } of [...tags].sort((a, c) => (c.r.area ?? 1) - (a.r.area ?? 1))) {
    let ok = on && r.f === f;
    if (ok) {
      b.hidden = false; v3.copy(p).project(camera); const x = (v3.x + 1) / 2 * W, y = (1 - v3.y) / 2 * H, w = b.offsetWidth / 2 + 3, h = b.offsetHeight / 2 + 2;
      ok = v3.z < 1 && x > w && x < W - w && y > h && y < H - h && !used.some((q) => Math.abs(q[0] - x) < q[2] + w && Math.abs(q[1] - y) < q[3] + h);
      if (ok) { used.push([x, y, w, h]); b.style.translate = `${x}px ${y}px`; }
    }
    b.hidden = !ok;
  }
}

// --- giao diện
{ const b = document.createElement('button'); b.type = 'button'; b.dataset.view = 'tour'; b.innerHTML = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 4.2v11.6L15.5 10z"/></svg>Tham quan'; b.title = 'Máy quay tự đi một vòng khắp nhà'; b.onclick = startTour; $('#views').append(b); }
for (const [id, v] of Object.entries(VIEWS)) { const b = document.createElement('button'); b.type = 'button'; b.textContent = v.name; b.dataset.view = id; b.onclick = () => setView(id); $('#views').append(b); }
for (const f of [0, 1]) { const h = document.createElement('h3'); h.textContent = f ? 'Lầu 1' : 'Tầng trệt'; $('#rooms').append(h); const ul = document.createElement('div'); ul.className = 'grid'; for (const r of D.rooms.filter((q) => q.f === f)) { const b = document.createElement('button'); b.type = 'button'; b.dataset.room = r.id; b.textContent = nice(r.name); b.onclick = () => enter(r.id); ul.append(b); } $('#rooms').append(ul); }
const cutIn = $('#cut'), CUT = { h0: ['Cắt ngang ở độ cao', 200, 2900, 0], h1: ['Cắt ngang ở độ cao', D.F1 + 200, D.F1 + 2900, D.F1], y: ['Cắt dọc, cách tường trái', 60, 3440, 0] };
function chrome() {
  for (const b of $('#views').children) b.setAttribute('aria-pressed', b.dataset.view === (tour ? 'tour' : view)); for (const b of document.querySelectorAll('[data-room]')) b.setAttribute('aria-pressed', walker.on && b.dataset.room === room);
  $('#views [aria-pressed=true]')?.scrollIntoView({ inline: 'nearest', block: 'nearest' }); $('#bRooms').setAttribute('aria-pressed', walker.on && !tour); const c = CUT[mode.cut]; $('#cutBox').hidden = !c;
  if (c) { $('#cutName').textContent = c[0]; cutIn.min = c[1]; cutIn.max = c[2]; cutIn.value = mode.at[mode.cut]; cutText(); }
}
const cutText = () => { const v = mode.at[mode.cut] - CUT[mode.cut][3]; $('#cutVal').textContent = (v / 1000).toFixed(2).replace('.', ',') + ' m'; cutIn.setAttribute('aria-valuetext', $('#cutVal').textContent); };
cutIn.oninput = () => { mode.at[mode.cut] = +cutIn.value; cutText(); redraw(); };
$('#bDoors').onclick = () => setDoors(!$('#bDoors').dataset.open);
for (const i of document.querySelectorAll('[data-layer]')) i.onchange = () => { const k = i.dataset.layer; if (k === 'ten') { showTags = i.checked; dirty = true; return; } i.checked ? hidden.delete(k) : hidden.add(k); if (k === 'do') { walker.furniture = i.checked; bakeOcclusion(B.solids.filter((s) => i.checked || s.group !== 'do'), i.checked ? 'du' : 'trong'); } kept.delete(k); redraw(); };
$('#bShot').onclick = () => { render(); canvas.toBlob((b) => { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = `nha-3d-${view ?? room}.png`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1e4); }); };

// --- chuột, chạm, phím
const ray = new Raycaster(), pt = new Vector2(); let down = null;
function pick(e) {
  const r = canvas.getBoundingClientRect(); pt.set((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2); ray.setFromCamera(pt, camera);
  return ray.intersectObjects(house.children, true).find((h) => h.object.visible && cutH.distanceToPoint(h.point) >= 0 && cutY.distanceToPoint(h.point) >= 0);
}
// nhãn phòng để chuột và ngón tay đi xuyên xuống khung 3D (kéo, chụm, lăn vẫn chạy), nên chạm vào nhãn được dò ở đây
const tagAt = (e) => tags.find(({ b }) => { if (b.hidden) return false; const r = b.getBoundingClientRect(); return e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom; });
// kéo hoặc lăn chuột khi máy quay đang bay: dừng bay tại chỗ và cho điều khiển ngay
for (const k of ['pointerdown', 'wheel']) canvas.addEventListener(k, () => {
  if (!fly || walker.on || tour) return;
  orbit.target.copy(fly.a.target).lerp(fly.b.target, ease(fly.t)); fly = null; orbit.enableDamping = false; orbit.enabled = true; orbit.update(); orbit.enableDamping = !calm.matches;
}, { capture: true, passive: true });
canvas.addEventListener('pointerdown', (e) => { if (tour) pauseTour(true); if (down) { down.far = true; return; }      // ngón thứ hai: đang chụm, không phải chạm
  down = { x: e.clientX, y: e.clientY, px: e.clientX, py: e.clientY, id: e.pointerId, far: !!document.querySelector('.pop:popover-open') };      // đang mở bảng thì lần chạm này chỉ để đóng bảng
  if (walker.on) canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointermove', (e) => {
  if (down?.id === e.pointerId) {
    if (Math.hypot(e.clientX - down.x, e.clientY - down.y) > 6) down.far = true;
    if (walker.on) { const k = MathUtils.degToRad(camera.fov) / stage.clientHeight; walker.look(-(e.clientX - down.px) * k, (e.clientY - down.py) * k); walkCam(); }
    down.px = e.clientX; down.py = e.clientY;
  } else if (e.pointerType === 'mouse' && !e.buttons) canvas.classList.toggle('on', !!(tagAt(e) || pick(e)?.object.userData.door));
});
canvas.addEventListener('pointerup', (e) => {
  if (down?.id !== e.pointerId) return; const tap = !down.far; down = null; if (!tap || e.button) return;
  const tag = tagAt(e); if (tag) { enter(tag.r.id); return; }
  const h = pick(e), d = h?.object.userData.door;
  if (d) { d.goal = d.goal ? 0 : 1; syncDoors(); dirty = true; } else if (walker.on && !tour && h && h.face.normal.y > .8) walker.goal = [h.point.x * 1000, h.point.z * 1000];
  dirty = true;
});
for (const k of ['pointercancel', 'lostpointercapture']) canvas.addEventListener(k, (e) => { if (down?.id === e.pointerId) down = null; });
const KEY = { KeyW: 'f', ArrowUp: 'f', KeyS: 'b', ArrowDown: 'b', KeyA: 'l', KeyD: 'r', ArrowLeft: 'tl', ArrowRight: 'tr', KeyQ: 'tl', KeyE: 'tr' };
canvas.addEventListener('keydown', (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (tour) { if (e.key === ' ') { e.preventDefault(); pauseTour(); return; } if (e.key === 'Escape') { quitTour(); return; } if (KEY[e.code]) { if (!walker.on) return; quitTour(); } }
  const id = Object.keys(VIEWS)[+e.key - 1]; if (id) { setView(id); return; }
  if (walker.on) { if (KEY[e.code]) { walker.keys.add(KEY[e.code]); dirty = true; e.preventDefault(); } else if (e.key === 'Escape') setView(walker.h > 2000 ? 'lau' : 'tret'); return; }
  const turn = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key], zoom = { '+': .87, '=': .87, '-': 1.15 }[e.key]; if (!turn && !zoom || !orbit.enabled) return;
  e.preventDefault(); const o = camera.position.clone().sub(orbit.target);
  if (zoom) o.multiplyScalar(zoom).clampLength(orbit.minDistance, orbit.maxDistance);
  else { o.applyAxisAngle(new Vector3(0, 1, 0), turn[0] * .09); const r = o.length(), phi = clamp(Math.acos(o.y / r) + turn[1] * .07, .02, orbit.maxPolarAngle), az = Math.atan2(o.x, o.z); o.setFromSphericalCoords(r, phi, az); }
  camera.position.copy(orbit.target).add(o); orbit.update(); dirty = true;
});
// đang đi trong nhà mà bấm nút hay đóng bảng thì trả bàn phím về khung 3D
$('#strip').addEventListener('click', (e) => { if (walker.on && e.detail && !e.target.closest('[popovertarget]')) canvas.focus({ preventScroll: true }); });
for (const p of document.querySelectorAll('.pop')) p.addEventListener('toggle', (e) => { if (e.newState === 'closed' && walker.on && !document.querySelector('.pop:popover-open')) canvas.focus({ preventScroll: true }); });
addEventListener('keyup', (e) => walker.keys.delete(KEY[e.code])); addEventListener('blur', () => walker.keys.clear());
for (const b of $('#pad').children) { const k = b.dataset.k, off = () => walker.keys.delete(k); b.onpointerdown = (e) => { b.setPointerCapture(e.pointerId); walker.keys.add(k); dirty = true; }; b.onpointercancel = b.onlostpointercapture = off; b.onpointerup = () => { off(); canvas.focus({ preventScroll: true }); }; b.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); walker.keys.add(k); } }; b.onkeyup = b.onblur = off; b.oncontextmenu = (e) => e.preventDefault(); }

// --- vòng lặp: chỉ vẽ khi có thay đổi
let first = true;
new ResizeObserver(() => { const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return; renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); if (first) { first = false; setView('tong', 0); } else if (walker.on) { camera.fov = lens(); walkCam(); } else if (view && (camera.aspect / fitAspect < .95 || camera.aspect / fitAspect > 1.15)) setView(view, 0);      // fit() chỉ chừa lề 7%
  dirty = true; document.documentElement.style.setProperty('--strip', $('#strip').offsetHeight + 'px'); }).observe(stage);
const render = () => { for (const g of glasses) g.visible = walker.on && !hidden.has('do') && camera.position.z < g.position.z && camera.position.distanceTo(g.position) < (g.position.y > 3 ? 2.2 : 4.5); camera.near = walker.on ? .04 : .3; camera.updateProjectionMatrix(); renderer.render(scene, camera); };
const clock = new Timer(), ease = (t) => (t < .5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2);
renderer.setAnimationLoop((t) => {
  clock.update(t); const dt = Math.min(clock.getDelta(), .1);
  if (fly) {
    const f = fly; f.t = Math.min(1, f.t + dt * (tour ? pace : 1) * 1000 / f.ms); const k = ease(f.t), a = f.a, b = f.b;
    const target = a.target.clone().lerp(b.target, k), oa = a.pos.clone().sub(a.target), ob = b.pos.clone().sub(b.target), len = Math.exp(lerp(Math.log(oa.length()), Math.log(ob.length()), k));
    const pa = Math.acos(clamp(oa.y / oa.length(), -1, 1)), pb = Math.acos(clamp(ob.y / ob.length(), -1, 1)), za = Math.atan2(oa.x, oa.z); let zb = Math.atan2(ob.x, ob.z); zb += Math.round((za - zb) / (2 * Math.PI)) * 2 * Math.PI;
    aim({ pos: new Vector3().setFromSphericalCoords(len, lerp(pa, pb, k), lerp(za, zb, k)).add(target), target, fov: lerp(a.fov, b.fov, k) });
    if (f.t >= 1) { fly = null; f.done?.(); }
  } else if (walker.on) {
    const d = lens() - camera.fov; if (Math.abs(d) > .05) { camera.fov += calm.matches ? d : d * (1 - Math.exp(-dt * 9)); walkCam(); }
    if (tour && !tour.paused) {
      const cap = tour.cap, n = Math.ceil(dt * pace / .02), s = dt * pace / n; let end = false;      // chia nhỏ bước để chạy nhanh vẫn bám đúng lộ trình
      if (calm.matches) end = tour.jump(walker, dt * pace, D.F1); else for (let i = 0; i < n && !end; i++) end = tour.step(walker, s);
      if (end) { setView('sau', 2600, true); return; }
      walkCam(); if (tour.cap !== cap) tourBar();
    }
    if (walker.step(dt) || tour) { walkCam(); const r = where()?.id; if (r && r !== from) { from = null; if (r !== room) { room = r; wide = tour ? r === 'wc1' || r === 'wc2' : wide && SMALL.has(r); light(); chrome(); say('Đang đứng trong ' + nice(D.rooms.find((q) => q.id === r).name)); } } }
  } else if (orbit.enabled) orbit.update(dt);
  let swing = false;
  for (const d of doors) if (d.t !== d.goal) { d.t = calm.matches ? d.goal : clamp(d.t + Math.sign(d.goal - d.t) * dt * 1.7, 0, 1); d.set(ease(d.t)); swing = true; }
  // quạt chỉ quay khi đang đi trong nhà và quạt ở gần, phía trước mặt, để máy không phải vẽ liên tục
  if (walker.on && !fly && !calm.matches) for (const d of doors) if (d.fan?.visible && d.t > 0) {
    const v = new Vector3(d.fan.position.x, d.at, d.fan.position.z).sub(camera.position);
    if (v.length() < 11 && Math.abs(v.y) < 2.6 && v.dot(camera.getWorldDirection(new Vector3())) > -.8) { d.fan.rotation.y -= dt * 7 * d.t; dirty = true; }
  }
  if (swing) shade();
  if (dirty) { dirty = false; render(); placeTags(); document.documentElement.dataset.ready = '1'; $('#load').hidden = true; }
});
/** Chạy thử lộ trình tham quan không cần chờ: trả về thời lượng và các chỗ đi xuyên tường hoặc đồ đạc. */
function checkTour() {
  const w = new Walker(D, camera, B.solids, []), t = new Tour(), hit = []; w.furniture = true; w.enter(...Tour.start, D.STREET, 0); let s = 0, top = 0;
  while (!t.step(w, 1 / 60) && s < 600) { w.step(1 / 60); s += 1 / 60; top = Math.max(top, w.h); if (!w.free(w.x, w.y, w.h)) { const q = [Math.round(w.x), Math.round(w.y), Math.round(w.h)]; if (!hit.length || Math.hypot(q[0] - hit.at(-1)[0], q[1] - hit.at(-1)[1]) > 150) hit.push(q); } }
  return { giay: Math.round(s), cuoi: [Math.round(w.x), Math.round(w.y), Math.round(w.h)], vuong: hit };
}
window.__nha = { startTour, checkTour, D, B, walker, setView, enter, camera, orbit, doors, setDoors, renderer, mode, redraw };

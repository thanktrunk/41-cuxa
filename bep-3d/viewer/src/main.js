import { WebGLRenderer, Scene, PerspectiveCamera, CustomToneMapping, Raycaster, Vector2, Vector3, Box3, Box3Helper, Color, Quaternion, Plane, HemisphereLight, DirectionalLight, PCFShadowMap, PMREMGenerator, MathUtils } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Rig } from './cam.js';
import { Shade, ROOM, U } from './shade.js';
import { Corner } from './corner.js';
import { facing, prepare, spread, draw } from './dims.js';

const $ = (id) => document.getElementById(id);
const { meta, front, progress } = window.BEP;
const stage = $('stage'), canvas = $('gl'), over = $('dims'), intro = $('intro'), strip = $('strip'), tip = $('tip'), hint = $('hint');
const calm = matchMedia('(prefers-reduced-motion: reduce)'), touch = matchMedia('(pointer: coarse)');
const ms = (v) => (calm.matches ? 0 : v);
const say = (t) => { $('say').textContent = t; };
const breathe = () => new Promise((r) => { const c = new MessageChannel(); c.port1.onmessage = () => r(); requestAnimationFrame(() => c.port2.postMessage(0)); setTimeout(r, 120); });
const marks = {}, mark = (k) => { marks[k] = Math.round(performance.now()); };
strip.inert = true;

function fail(text, reload) {
  intro.classList.remove('out'); intro.classList.add('bad'); intro.hidden = false; $('loadText').textContent = text;
  if (reload) intro.querySelector('.load').append(Object.assign(document.createElement('button'), { type: 'button', textContent: 'Tải lại', onclick: () => location.reload() }));
}

/** base64 trong thẻ script -> bytes; chia khúc để trang không đứng hình. */
async function bytes(id, from, to) {
  const el = $(id), s = el.textContent.trim(); el.remove();
  if (!s) return null;
  if (Uint8Array.fromBase64) { await breathe(); const out = Uint8Array.fromBase64(s); progress(to); return out; }
  const out = new Uint8Array((s.length / 4) * 3 - (s.endsWith('==') ? 2 : s.endsWith('=') ? 1 : 0)), STEP = 4 << 20;
  for (let i = 0, o = 0; i < s.length; i += STEP) {
    const part = atob(s.slice(i, i + STEP));
    for (let j = 0; j < part.length; j++) out[o++] = part.charCodeAt(j);
    progress(from + ((to - from) * Math.min(1, (i + STEP) / s.length))); await breathe();
  }
  return out;
}

/** "z>3.3", ghép bằng && hoặc || -> hàm theo vị trí máy. */
function rule(text) {
  const one = (t) => { const m = /([xyz])\s*(<=|>=|<|>)\s*(-?[\d.]+)/.exec(t); if (!m) return () => false; const v = +m[3]; return m[2][0] === '>' ? (p) => p[m[1]] > v : (p) => p[m[1]] < v; };
  const any = String(text).split(/\|\||\bor\b|,/).map((t) => t.split(/&&|\band\b/).map(one));
  return (p) => any.some((all) => all.every((f) => f(p)));
}
const inherit = (o, key) => { for (; o; o = o.parent) if (o.userData[key] !== undefined) return o.userData[key]; };

async function start() {
  let renderer;
  try { renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); }
  catch { return fail('Trình duyệt này không hiển thị được 3D. Hãy mở tệp bằng Chrome, Edge hoặc Safari bản mới.'); }
  canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); fail('Khung 3D đã bị trình duyệt tạm dừng để tiết kiệm bộ nhớ.', true); });
  renderer.setClearColor(0xf1f0ed); renderer.toneMapping = CustomToneMapping;

  const lmBytes = await bytes('lightmap', 0.05, 0.12), glb = await bytes('glb', 0.12, 0.45);
  mark('base64'); await breathe();
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(glb.buffer, '');
  mark('glb'); progress(0.7); await breathe();
  const lightmap = lmBytes && (await createImageBitmap(new Blob([lmBytes]), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }));
  mark('lightmap'); progress(0.78); await breathe();

  // ---------- cảnh ----------
  const scene = new Scene(), camera = new PerspectiveCamera(50, 1, 0.05, 60), controls = new OrbitControls(camera, canvas), rig = new Rig(camera, controls);
  Object.assign(controls, { dampingFactor: 0.09, rotateSpeed: 0.55, zoomSpeed: 0.9, panSpeed: 0.9, zoomToCursor: true });
  scene.add(gltf.scene); scene.updateMatrixWorld(true);
  // mặt cắt cho góc "mặt bên": cắt ngang qua khoang bếp để thấy nhánh chậu rửa, như trên bản vẽ
  const CUT = 2.949, OPEN = 5.4, section = new Plane(new Vector3(-1, 0, 0), OPEN);
  renderer.clippingPlanes = [section];
  const stepSection = (dt) => {
    const goal = camera.fov < 20 && camera.position.x - controls.target.x > 0.93 * rig.distance ? CUT : OPEN, d = goal - section.constant;
    if (Math.abs(d) < 1e-3) { section.constant = goal; return false; }
    section.constant += calm.matches ? d : Math.sign(d) * Math.min(Math.abs(d), dt * 3.6); return true;
  };
  const shade = new Shade(renderer, scene, lightmap, meta.lightmapRange ?? 1);
  const meshes = [], pivots = [], byRole = new Map(), layers = { decor: true, stair: true };

  gltf.scene.traverse((o) => {
    const { kind } = o.userData;
    if (kind === 'door' || kind === 'drawer') {
      const e = o.userData;
      pivots.push({ node: o, name: o.name, label: e.label ?? 'Cánh tủ', use: e.use ?? '', t: 0, goal: 0, to: 0, from: 0, k: 1, open: { value: 0 }, all: e.all ?? 1, near: e.near, corner: e.corner, pos: o.position.clone(), rot: o.quaternion.clone(),
        angle: kind === 'door' ? MathUtils.degToRad(e.open ?? 90) : 0, move: new Vector3(e.dx ?? 0, e.dy ?? 0, e.dz ?? 0).multiplyScalar(kind === 'drawer' ? 0.001 : 0) });
    }
    if (o.isMesh) meshes.push(o);
  });
  const corner = new Corner(pivots);
  const ofPivot = new Map();
  for (const p of pivots) p.node.traverse((o) => { if (o.isMesh && !ofPivot.has(o)) ofPivot.set(o, p); });
  const info = meshes.map((m) => {
    const hide = inherit(m, 'hide');
    if (!byRole.has(m.material.name)) byRole.set(m.material.name, m.material);
    m.geometry.computeBoundingBox();
    const kind = !(shade.lm && m.geometry.attributes.uv1) ? 'live' : inherit(m, 'lit') ? (ofPivot.get(m)?.corner === 'M' ? 'turn' : 'inside') : ofPivot.has(m) ? 'door' : 'baked';
    return { m, src: m.material, kind, pivot: ofPivot.get(m), hide: hide && rule(hide), group: inherit(m, 'group'), front: inherit(m, 'front') };
  });
  const cut = (p) => { let ch = false; for (const i of info) { const v = !(i.hide?.(p) || layers[i.group] === false); if (v !== i.m.visible) { i.m.visible = v; ch = true; } } return ch; };
  const solid = info.filter((i) => i.kind === 'baked' || (i.kind === 'inside' && !i.pivot)).map((i) => i.m);
  for (const i of info) i.m.material = shade.of(i.src, i.kind, i.pivot);
  shade.spots(info.filter((i) => i.group === 'decor').map((i) => i.m), solid);
  const pickable = info.filter((i) => i.group !== 'decor').map((i) => i.m);

  if (!shade.lm) {                                        // chưa nướng sáng: đèn mềm + bóng đổ
    const env = new PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environment = env; scene.environmentIntensity = 0.55;
    const sun = new DirectionalLight('#fff3e2', 1.5); sun.position.set(0.6, 4.6, 4.4); sun.target.position.set(2.1, 0.7, 0.4); sun.castShadow = true;
    Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 3, bottom: -3, near: 0.5, far: 10 }); sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 9; sun.shadow.normalBias = 0.02; sun.shadow.bias = -0.0004;
    scene.add(sun, sun.target, new HemisphereLight('#ffffff', '#e9dfd0', 0.9));
    for (const i of info) if (/^(glass_clear|hood_glass)/.test(i.src.name)) i.m.material.envMap = env;   // để envMapIntensity của kính có tác dụng
    renderer.shadowMap.enabled = true; renderer.shadowMap.type = PCFShadowMap; renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = true;
    for (const i of info) { i.m.receiveShadow = true; i.m.castShadow = !/^(ceiling|wall|glass|hood_glass|downlight|led)/.test(i.src.name); }
  }

  // ---------- phương án màu ----------
  const schemes = meta.schemes?.length ? meta.schemes : null;
  const pick = (role) => byRole.get(role) ?? byRole.get('white_matte');
  let scheme = null;
  function setScheme(s, quiet) {
    scheme = s;
    for (const i of info) if (i.front && s.fronts?.[i.front] && /^(oak|white_matte)$/.test(i.src.name)) i.m.material = shade.of(pick(s.fronts[i.front]), i.kind, i.pivot);
    if (s.splash) for (const i of info) if (i.src.name === 'splash') i.m.material.color.set(s.splash);
    $('bScheme').querySelector('.sw').innerHTML = swatch(s);
    if (!quiet) { recapture(); say(`Màu tủ: ${s.label}`); }
  }
  const swatch = (s) => (s.swatches ?? []).map((c) => `<i style="background:${c}"></i>`).join('');
  function recapture() {
    if (!shade.lm) return invalidate();
    cut(ROOM.eye); shade.capture(); invalidate();
  }

  // ---------- kích thước khung, vẽ theo yêu cầu ----------
  const ctx = over.getContext('2d'), dims = prepare(meta.dims ?? []);
  const rest = 2, fine = Math.min(2, devicePixelRatio || 1);
  let W = 1, H = 1, ratio = 0, moving = fine, slow = 0, dimsOn = false, opening = !calm.matches, view = null, raf = 0, last = 0, lastMove = 0, began = 0;
  const setRatio = (r) => { if (r !== ratio) { ratio = r; renderer.setPixelRatio(r); } };
  const invalidate = () => { if (!raf) raf = requestAnimationFrame(frame); };
  function resize() {
    W = Math.max(1, stage.clientWidth); H = Math.max(1, stage.clientHeight);
    camera.aspect = W / H; renderer.setSize(W, H, false);
    over.width = Math.round(W * fine); over.height = Math.round(H * fine);
    if (view && !rig.flight) rig.apply(pose3(view)); else { rig.flight = null; rig.limits(); }
    lastMove = performance.now(); invalidate();
  }
  const font = () => (W < 640 ? 11 : 14), rowGap = (h) => (font() * 1.62 * h) / H;
  // góc nhìn thẳng mà đang bật kích thước thì lùi khung cho đủ chỗ ghi số
  const pose3 = (v) => {
    let s = rig.fit(v);
    if (!dimsOn || !v.flat || !dims.some((d) => d.group === v.flat)) return s;
    for (let i = 0; i < 4; i++) {                         // tỷ lệ khung và khoảng cách hàng phụ thuộc nhau: lặp vài lần
      const box = new Box3().setFromPoints(spread(dims, v.flat, rowGap(s.h)).flatMap((d) => [d.A, d.B]));
      if (v.flat === 'plan') box.expandByPoint(new Vector3(5.1, 0.83, 3.4));
      s = rig.frame(v, box, font() * 1.7, H);
    }
    return s;
  };
  function overlay(c, k) {
    c.setTransform(k, 0, 0, k, 0, 0);
    if (!dimsOn) return;
    const groups = facing(camera, controls.target), h = 2 * rig.distance * Math.tan(MathUtils.degToRad(camera.fov) / 2);
    for (const g of groups) spread(dims, g, rowGap(h));
    draw(c, W, H, camera, dims, groups, font());
  }
  function paint() {
    cut(camera.position);
    shade.fill(Math.max(...pivots.map((p) => p.t)), (OPEN - section.constant) / (OPEN - CUT));
    outline?.update();
    renderer.render(scene, camera);
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, over.width, over.height); overlay(ctx, fine);
  }
  const was = { p: new Vector3(), q: new Quaternion(), f: 0 };
  function frame(now) {
    raf = 0;
    const dt = Math.min(0.1, (now - last) / 1000 || 0.016); last = now;
    let busy = rig.step(now, dt);
    if (stepPivots(dt)) busy = true;
    if (stepSection(dt)) busy = true;
    if (was.f !== camera.fov || was.p.distanceToSquared(camera.position) > 1e-9 || 1 - Math.abs(was.q.dot(camera.quaternion)) > 1e-9) busy = true;
    was.p.copy(camera.position); was.q.copy(camera.quaternion); was.f = camera.fov;
    if (busy) {
      // máy yếu thì giảm nét trong lúc chuyển động, đứng yên lại nét đủ
      if (now - lastMove < 100) slow = slow * 0.85 + dt * 0.15; else slow = 0.016;
      if (slow > 0.034 && moving > 0.8) { moving = Math.max(0.75, moving * 0.8); slow = 0.016; }
      if (now - lastMove > 200) began = now;
      lastMove = now; if (now - began > 60) setRatio(moving);  // đổi tức thì (giảm chuyển động) thì giữ nguyên nét
      paint(); invalidate();
    } else if (now - lastMove < 140) { paint(); invalidate(); }
    else { setRatio(opening ? moving : rest); paint(); }
  }

  // ---------- cánh, ngăn kéo ----------
  const turn = new Quaternion(), UP = new Vector3(0, 1, 0);
  function pose(p) {
    p.open.value = p.t;
    p.node.quaternion.copy(p.rot).multiply(turn.setFromAxisAngle(UP, p.angle * p.t));
    p.node.position.copy(p.pos).addScaledVector(p.move, p.t);
  }
  function stepPivots(dt) {
    let busy = false;
    for (const p of pivots) {
      const to = corner.goal(p);
      if (to !== p.to) { p.to = to; p.from = p.t; p.k = 0; }
      if (p.t === p.to) { if (p.t !== p.goal) busy = true; continue; }        // đang tạm lùi để nhường chỗ
      busy = true;
      if (!corner.may(p)) continue;
      p.k = ms(1) ? Math.min(1, p.k + dt / (0.35 + 0.5 * Math.abs(p.to - p.from))) : 1;
      p.t = p.k === 1 ? p.to : p.from + (p.to - p.from) * p.k * p.k * (3 - 2 * p.k); pose(p);
    }
    if (busy) renderer.shadowMap.needsUpdate = true;
    return busy;
  }
  const anyOpen = () => pivots.some((p) => p.goal);
  const sync = () => { $('bDoors').textContent = anyOpen() ? 'Đóng tất cả' : 'Mở tất cả'; };
  let preset = false;                                     // cánh đang mở là do góc nhìn đặt sẵn, chưa ai bấm thêm
  function toggle(p) {
    preset = false;
    const why = corner.press(p); if (why) flash(why, 6000);
    sync(); say(`${p.label}: ${p.goal ? 'đang mở' : 'đã đóng'}.${why ? ` ${why}` : ''}`); invalidate();
  }
  const setAll = (g) => { preset = false; for (const p of pivots) p.goal = g ? p.all : 0; sync(); invalidate(); };
  /** Góc nhìn có sẵn trạng thái mở (mo) thì mở đúng các ngăn đó; rời góc ấy thì đóng lại. */
  const setPreset = (mo) => {
    if (mo) { setAll(0); for (const p of pivots) p.goal = mo[p.name] ?? 0; preset = true; sync(); } else if (preset) setAll(0);
  };

  const ray = new Raycaster(), ndc = new Vector2();
  function pickAt(x, y) {
    ray.setFromCamera(ndc.set((x / W) * 2 - 1, 1 - (y / H) * 2), camera);
    ray.near = camera.near;
    const hit = ray.intersectObjects(pickable.filter((m) => m.visible), false).find((h) => h.point.x < section.constant);
    return hit ? ofPivot.get(hit.object) ?? null : null;
  }
  let tipTimer = 0;
  function showTip(p, x, y, linger) {
    clearTimeout(tipTimer); tip.hidden = !p; if (!p) return;
    const [b, s] = tip.children; b.textContent = p.label; s.textContent = `${p.use ? `${p.use[0].toUpperCase()}${p.use.slice(1)}. ` : ''}${touch.matches ? 'Chạm' : 'Nhấp'} để ${p.corner === 'M' ? 'xoay' : !p.goal ? 'mở' : p.corner && p.goal <= corner.hi ? 'mở rộng' : 'đóng'}`;
    const w = tip.offsetWidth, h = tip.offsetHeight, gap = touch.matches ? 34 : 18;
    tip.style.translate = `${Math.round(Math.min(W - w - 8, Math.max(8, x - w / 2)))}px ${Math.round(y - h - gap < 8 ? y + gap : y - h - gap)}px`;
    if (linger) tipTimer = setTimeout(() => { tip.hidden = true; }, 1900);
  }
  let outline = null, chosen = -1;
  function choose(i) {                                    // chọn cánh bằng bàn phím
    chosen = (i + pivots.length) % pivots.length;
    if (outline) scene.remove(outline.h);
    const box = new Box3(), h = new Box3Helper(box, new Color('#7a5a30')), p = pivots[chosen];
    h.material.depthTest = false; h.renderOrder = 9; scene.add(h);
    outline = { h, update: () => box.setFromObject(p.node) }; say(`${p.label}${p.use ? `, ${p.use}` : ''}, ${p.goal ? 'đang mở' : 'đang đóng'}`); invalidate();
  }
  const unchoose = () => { if (outline) { scene.remove(outline.h); outline = null; chosen = -1; invalidate(); } };

  // ---------- chuột, chạm ----------
  const at = (e) => { const r = canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  let down = null, hover = 0, fingers = 0;
  canvas.addEventListener('pointerdown', (e) => {
    fingers++; down = fingers === 1 && e.button === 0 ? { x: e.clientX, y: e.clientY, t: e.timeStamp } : null;
    if (e.pointerType !== 'touch') tip.hidden = true;
    hint.hidden = true; unchoose();
  });
  const lift = (e) => { fingers = Math.max(0, fingers - 1); return e; };
  canvas.addEventListener('pointercancel', (e) => { lift(e); down = null; });
  canvas.addEventListener('pointerup', (e) => {
    lift(e);
    const d = down; down = null;
    if (!d || Math.hypot(e.clientX - d.x, e.clientY - d.y) > (e.pointerType === 'touch' ? 10 : 5) || e.timeStamp - d.t > 600) return;
    const [x, y] = at(e), p = pickAt(x, y);
    if (p) toggle(p);
    showTip(p, x, y, e.pointerType === 'touch');
  });
  canvas.addEventListener('pointermove', (e) => {
    if (e.pointerType === 'touch' || e.buttons || hover) return;
    hover = requestAnimationFrame(() => { hover = 0; const [x, y] = at(e), p = rig.flight ? null : pickAt(x, y); canvas.classList.toggle('on', !!p); showTip(p, x, y); });
  });
  canvas.addEventListener('pointerleave', () => { if (!touch.matches) tip.hidden = true; });
  let held = false;                                       // chỉ chạm để mở cánh thì vẫn coi là đang ở góc đặt sẵn
  controls.addEventListener('change', () => { if (held) { held = false; setView(null); } lastMove = performance.now(); invalidate(); });
  controls.addEventListener('start', () => { held = true; if (rig.broke) setView(null); invalidate(); });

  // ---------- góc nhìn ----------
  const viewButtons = [...$('views').children];
  function setView(v, time = 1500) {
    view = v; held = false;
    viewButtons.forEach((b, i) => { b.ariaPressed = String(meta.cameras[i] === v); });
    if (!v) return;
    const b = viewButtons[meta.cameras.indexOf(v)], box = b.parentElement;
    box.scrollTo({ left: b.offsetLeft - box.offsetLeft - (box.clientWidth - b.offsetWidth) / 2, behavior: calm.matches ? 'auto' : 'smooth' });
    setPreset(v.mo); rig.flyTo(pose3(v), ms(time)); tip.hidden = true; lastMove = performance.now(); invalidate();
  }
  viewButtons.forEach((b, i) => { b.onclick = () => { hint.hidden = true; setView(meta.cameras[i]); say(`Góc nhìn: ${b.textContent}`); }; });

  // ---------- nút ----------
  $('bDoors').onclick = () => { const g = anyOpen() ? 0 : 1; setAll(g); say(g ? 'Đã mở các cánh và ngăn kéo' : 'Đã đóng tất cả cánh và ngăn kéo'); };
  const setDims = (v) => { dimsOn = v; $('bDims').ariaPressed = String(v); if (view?.flat) rig.flyTo(pose3(view), ms(600)); invalidate(); };
  $('bDims').onclick = () => setDims(!dimsOn);
  $('bDims').hidden = !dims.length; $('bDoors').hidden = !pivots.length;
  const boxes = [...document.querySelectorAll('[data-layer]')].filter((b) => { const has = info.some((i) => i.group === b.dataset.layer); b.closest('label').hidden = !has; return has; });
  $('bLayers').hidden = !boxes.length;
  const setLayer = (b, v) => { b.checked = v; layers[b.dataset.layer] = v; if (b.dataset.layer === 'decor') shade.heal(!v); renderer.shadowMap.needsUpdate = true; invalidate(); };
  for (const b of boxes) b.onchange = () => { setLayer(b, b.checked); recapture(); };
  $('bScheme').hidden = !schemes;
  const options = (schemes ?? []).map((s, i) => {
    const l = document.createElement('label'), n = document.createElement('input'), t = document.createElement('span'); l.className = 'opt';
    Object.assign(n, { type: 'radio', name: 'scheme', checked: !i, onchange: () => setScheme(s) });
    t.append(Object.assign(document.createElement('b'), { textContent: s.label }), Object.assign(document.createElement('small'), { textContent: s.desc ?? '' }));
    l.append(n); l.insertAdjacentHTML('beforeend', `<span class="sw" aria-hidden="true">${swatch(s)}</span>`); l.append(t);
    $('pScheme').firstElementChild.append(l); return n;
  });
  $('bReset').onclick = () => {
    setAll(0); setDims(false); boxes.forEach((b) => setLayer(b, true)); unchoose();
    if (schemes && scheme !== schemes[0]) { options[0].checked = true; setScheme(schemes[0], true); recapture(); }
    setView(meta.cameras[0]); say('Đã về trạng thái ban đầu');
  };
  $('bShot').onclick = () => {
    const k = Math.min(4, Math.max(2, 2560 / W), 4096 / Math.max(W, H)), out = document.createElement('canvas');
    out.width = Math.round(W * k); out.height = Math.round(H * k);
    const c = out.getContext('2d'), had = outline; outline = null; if (had) had.h.visible = false;
    setRatio(k); paint(); c.drawImage(canvas, 0, 0, out.width, out.height); overlay(c, k);
    outline = had; if (had) had.h.visible = true; setRatio(rest); paint();
    out.toBlob((blob) => {
      if (!blob) return say('Không lưu được ảnh');
      const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(blob), download: `bep-3d-${view?.id ?? 'goc-tu-chon'}.png` });
      a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); say('Đã lưu ảnh'); flash('Đã lưu ảnh vào thư mục tải về');
    }, 'image/png');
  };
  let flashTimer = 0;
  function flash(t, time = 2600) { hint.textContent = t; hint.hidden = false; clearTimeout(flashTimer); if (time) flashTimer = setTimeout(() => { hint.hidden = true; }, time); }

  // ---------- bàn phím ----------
  canvas.addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const was = hint.hidden, arrow = { ArrowLeft: [1, 0], ArrowRight: [-1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key];
    hint.hidden = true;                                   // ẩn trước, để lời giải thích do phím này gây ra còn hiện lại được
    if (arrow) { setView(null); rig.flight = null; if (e.shiftKey) controls.pan(arrow[0] * 40, arrow[1] * 40); else { controls.rotateLeft(arrow[0] * 0.05); controls.rotateUp(arrow[1] * 0.05); } }
    else if ('+=-_−'.includes(e.key)) { setView(null); rig.flight = null; controls['+='.includes(e.key) ? 'dollyIn' : 'dollyOut'](0.93); }
    else if (e.key === '.' || e.key === ',') { if (pivots.length) choose(chosen < 0 ? 0 : chosen + (e.key === '.' ? 1 : -1)); }
    else if ((e.key === 'Enter' || e.key === ' ') && chosen >= 0) toggle(pivots[chosen]);
    else if (e.key === 'Escape') unchoose();
    else if (/^[1-9]$/.test(e.key) && meta.cameras[e.key - 1]) viewButtons[e.key - 1].click();
    else { hint.hidden = was; return; }
    e.preventDefault(); invalidate();
  });
  // thanh công cụ: một điểm Tab, mũi tên để đi qua các nút (khi trình duyệt chưa có focusgroup)
  if (!('focusGroup' in HTMLElement.prototype)) for (const bar of document.querySelectorAll('[role=toolbar]')) {
    const items = [...bar.querySelectorAll('button')], live = () => items.filter((b) => !b.hidden);
    items.forEach((b) => { b.tabIndex = -1; }); if (live()[0]) live()[0].tabIndex = 0;
    bar.addEventListener('focusin', ({ target }) => { if (items.includes(target)) items.forEach((b) => { b.tabIndex = b === target ? 0 : -1; }); });
    bar.addEventListener('keydown', (e) => {
      const l = live(), i = l.indexOf(document.activeElement), to = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: l.length - 1 }[e.key];
      if (to === undefined || i < 0) return;
      e.preventDefault(); l[(to + l.length) % l.length].focus();
    });
  }

  // ---------- lượt vẽ đầu ----------
  if (schemes) setScheme(schemes[0], true);
  const home = meta.cameras[0];
  resize(); progress(0.86); await breathe();
  cut(ROOM.eye);                                          // trong phòng: đủ tường, trần để chụp phản chiếu
  rig.apply(rig.fit({ pos: [3.3, 1.5, 3.1], target: [1.5, 1.15, 0.4], fov: 60 }, 1.6)); camera.aspect = 1.6; rig.limits();
  await shade.warm(camera); mark('compile');
  const auto = shade.expose(camera, 1.45);
  renderer.toneMappingExposure = meta.exposure ?? auto;
  camera.aspect = W / H;
  mark('expose'); progress(0.95); await breathe();
  await document.fonts.load('650 condensed 14px Archivo', '0123456789').catch(() => {});
  const still = calm.matches;
  view = still ? home : front; rig.apply(rig.fit(view));
  setRatio(opening ? moving : rest); paint();             // màn mở đầu giữ một cỡ khung
  progress(1); await breathe();
  new ResizeObserver(resize).observe(stage);
  strip.inert = false; intro.classList.add('out'); setTimeout(() => { intro.hidden = true; }, 1400);
  setView(view, 0);
  setTimeout(() => { opening = false; if (view === front && !still && !dimsOn && home !== front) setView(home, 2200); else invalidate(); }, 1150);
  flash(touch.matches ? 'Kéo để xoay. Chạm vào cánh tủ, ngăn kéo để mở.' : 'Kéo để xoay. Nhấp vào cánh tủ, ngăn kéo để mở.', 9000);

  window.BEP.debug = { marks, U, scene, camera, controls, rig, renderer, shade, pivots, corner, info, setView, setScheme, paint, at: (x, y) => { ray.setFromCamera(ndc.set((x / W) * 2 - 1, 1 - (y / H) * 2), camera); const h = ray.intersectObjects(meshes.filter((m) => m.visible), false)[0]; return h && [h.object.name, h.object.material.name, ...h.point.toArray().map((v) => +v.toFixed(3)), h.face.normal.toArray()]; }, get idle() { return !raf && !rig.flight; } };
}

start().catch((e) => { console.error(e); fail('Không dựng được mô hình 3D. Hãy tải lại trang hoặc mở bằng Chrome bản mới.', true); });

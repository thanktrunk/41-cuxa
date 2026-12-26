// Vật liệu: ánh sáng khuếch tán lấy từ lightmap nướng bằng Cycles, phản chiếu lấy từ môi trường chụp ngay trong phòng.
import {
  ShaderChunk, ShaderMaterial, NearestFilter, DataTexture, RGBAFormat, FloatType, Box3, NoColorSpace, UnsignedByteType, Vector3, Texture, SRGBColorSpace, LinearFilter, CustomBlending, OneFactor, OneMinusSrcAlphaFactor,
  CubeCamera, WebGLCubeRenderTarget, HalfFloatType, PMREMGenerator, WebGLRenderTarget, DataUtils, Color, Raycaster,
} from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';

export const ROOM = { min: new Vector3(-2.4, 0, 0), max: new Vector3(5, 2.85, 3.3), eye: new Vector3(2, 1.4, 2) };
export const U = { uBoxMin: { value: ROOM.min }, uBoxMax: { value: ROOM.max }, uBoxEye: { value: ROOM.eye }, uRef: { value: 1 }, uTint: { value: new Vector3(1, 1, 1) }, uFill: { value: 0 }, uCut: { value: 0 } };
// Mỗi cụm đồ trang trí là một cột texel: [min + độ sáng tại chỗ, max, ánh sáng mặt đỡ, ánh sáng vách sau, min và max của ngăn chứa nó]
const MAX = 48, SPOTS = new DataTexture(new Float32Array(MAX * 6 * 4), MAX, 6, RGBAFormat, FloatType);
Object.assign(U, { uSpots: { value: SPOTS }, uSpotN: { value: 0 }, uHeal: { value: 0 } });
const SPOT_HEAD = 'uniform sampler2D uSpots; uniform int uSpotN; uniform float uHeal;\n#define SPOT( i, r ) texelFetch( uSpots, ivec2( i, r ), 0 )\n';

const swap = (src, a, b) => {
  if (!src.includes(a)) throw new Error('three.js đã đổi shader, cần sửa shade.js: ' + a);
  return src.replace(a, b);
};

// Tone mapping AgX kèm look "Medium High Contrast" của Blender (log2, tương phản 1.2 quanh xám 18%),
// để trình xem ra cùng tông với ảnh render Cycles.
ShaderChunk.tonemapping_pars_fragment = swap(ShaderChunk.tonemapping_pars_fragment, 'vec3 CustomToneMapping( vec3 color ) { return color; }',
  ShaderChunk.tonemapping_pars_fragment.match(/vec3 AgXToneMapping\([\s\S]*?\n}\n/)[0]
    .replace('AgXToneMapping', 'CustomToneMapping')
    .replace('color = log2( color );', 'color = ( log2( color ) + 2.47393 ) * 1.2 - 2.47393;')
    // trắng sáng hơn ảnh render một chút nên bù bão hoà để gỗ sồi không bị bạc
    .replace('color = AgXOutsetMatrix * color;', 'color = mix( vec3( dot( color, vec3( .2627, .678, .0593 ) ) ), color, 1.22 );\n\tcolor = AgXOutsetMatrix * color;'));

// Phản chiếu hiệu chỉnh theo hộp phòng, để sàn / kính ốp phản chiếu đúng chỗ thay vì ở vô cực.
const ENV = swap(ShaderChunk.envmap_physical_pars_fragment,
  'reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );',
  'reflectVec = boxed( transformDirectionByInverseViewMatrix( reflectVec, viewMatrix ) );');
const HEAD = `
varying vec3 vWp;
uniform vec3 uBoxMin, uBoxMax, uBoxEye; uniform float uRef, uFill, uCut, uOpen; uniform vec3 uTint;
vec3 boxed( vec3 r ) {
  vec3 p = clamp( vWp, uBoxMin + .001, uBoxMax - .001 );
  vec3 q = max( ( uBoxMax - p ) / r, ( uBoxMin - p ) / r );
  return normalize( p + r * min( min( q.x, q.y ), q.z ) - uBoxEye );
}`;
// Mặt đã nướng sáng: bỏ phần khuếch tán của môi trường; chỗ tối (trong tủ, gầm) thì phản chiếu cũng tối theo.
let MAPS = swap(ShaderChunk.lights_fragment_maps, 'irradiance += getIBLIrradiance( geometryNormal );', '');
MAPS = swap(MAPS, 'lightMapTexel.rgb * lightMapIntensity;', 'lightMapTexel.rgb * lightMapIntensity * uTint;');
MAPS = swap(MAPS, 'irradiance += lightMapIrradiance;', `
		float lit = dot( lightMapIrradiance, vec3( .3333 ) ) / ( 3.1416 * uRef );
		// khi mở cánh hoặc cắt qua tủ sẽ lộ những mặt vốn khuất kín (bản nướng đen): cho chúng chút sáng nền
		#if defined( INSIDE )
			lightMapIrradiance = max( lightMapIrradiance, vec3( 3.1416 * uRef * ( .1 + .42 * uCut ) ) );
			#ifdef TURN
				// mâm xoay chỉ nướng ở vị trí nghỉ: xoay ra thì phần từng nằm khuất phải sáng dần theo hướng mặt
				vec3 tn = transformNormalByInverseViewMatrix( normal, viewMatrix );
				lightMapIrradiance = mix( lightMapIrradiance, 3.1416 * uRef * vec3( 1.02, 1., .96 ) * ( .4 + .2 * tn.y + .2 * max( 0., dot( tn.xz, vec2( .707 ) ) ) ), uOpen );
				lit = mix( lit, .42, uOpen );
			#endif
		#elif defined( DOOR )
			// mép cánh kín khít lúc đóng nên bản nướng đen; mở ra thì hứng sáng phòng, mép ngang hứng đèn trần nhiều hơn
			float ajar = max( uOpen, uCut ), ey = step( .5, abs( transformNormalByInverseViewMatrix( normal, viewMatrix ).y ) );
			float edge = .13 + ( .62 + .23 * ey ) * smoothstep( 0., .35, ajar ) * ( 1. - smoothstep( .15, .4, lit ) );
			lightMapIrradiance = max( lightMapIrradiance, vec3( 3.1416 * uRef * max( edge, .13 + .4 * ajar ) ) );
		#else
			// trong lòng tủ (sau mặt cánh) thì nâng cả những đốm lem nhem ở mép, chỗ khác chỉ nâng phần đen hẳn
			bool inner = vWp.x < 3.43 && min( vWp.x, vWp.z ) < .583 && vWp.y > .06 && ( vWp.y < .8 || vWp.y > 1.49 );
			lightMapIrradiance += vec3( 3.1416 * uRef * uFill ) * ( 1. - smoothstep( 0., inner ? .05 + max( 0., uFill - .13 ) : .05, lit ) );
		#endif
		// ẩn đồ trang trí: xoá bóng của chúng đã nướng vào mặt bếp, vách, kệ
		if ( uHeal > .5 ) {
			bool up = transformNormalByInverseViewMatrix( normal, viewMatrix ).y > .5;
			for ( int i = 0; i < uSpotN; i ++ ) {
				vec3 q = max( SPOT( i, 0 ).xyz - vWp, vWp - SPOT( i, 1 ).xyz ), heal = 3.1416 * uTint * SPOT( i, up ? 2 : 3 ).rgb;
				if ( all( greaterThan( vWp, SPOT( i, 4 ).xyz ) ) && all( lessThan( vWp, SPOT( i, 5 ).xyz ) ) )
					lightMapIrradiance = mix( lightMapIrradiance, max( lightMapIrradiance, heal ), 1. - smoothstep( .06, .22, max( q.x, max( q.y, q.z ) ) ) );
			}
		}
		// mặt ngoài vỏ phòng (thấy khi lùi máy ra xa) không có đèn nào chiếu: cho sáng đều, trung tính
		vec3 wn = transformNormalByInverseViewMatrix( normal, viewMatrix );
		if ( vWp.z > uBoxMax.z - .003 && wn.z > .5 || vWp.z > uBoxMax.z - .012 && abs( wn.y ) > .5 || vWp.z > uBoxMax.z + .004 || vWp.z < - .03 || vWp.y > uBoxMax.y + .06 && ( vWp.x < 4.2 || dot( vWp.xz - vec2( 4.6, 1.6 ), wn.xz ) > 0. ) || vWp.y > uBoxMax.y - .003 && wn.y > .5 )
			lightMapIrradiance = 3.1416 * uRef * vec3( 1.02, 1., .95 ) * ( .72 + .1 * abs( wn.z ) + .16 * abs( wn.y ) );
		// hông tủ trên tủ kho lộ ra ngoài nhưng bị cánh m3 áp sát lúc nướng nên đen: lấy sáng như mặt tủ bên cạnh
		if ( abs( vWp.x - 2.95 ) < .004 && wn.x < - .5 && lit < .1 ) lightMapIrradiance = max( lightMapIrradiance, 3.1416 * uRef * vec3( .8, .77, .71 ) );
		irradiance += lightMapIrradiance;
		float specOcc = clamp( lit * 1.8, 0., 1. );
		// kim loại không có khuếch tán nên bản nướng gần như đen: không dùng nó để che phản chiếu
		#ifdef INSIDE
			specOcc = mix( specOcc, lit < .004 ? .5 : clamp( lit * 1.15, .1, .85 ), step( .5, metalnessFactor ) );
		#else
			specOcc = mix( specOcc, lit < .01 ? .85 : max( specOcc, .5 ), step( .5, metalnessFactor ) );
		#endif`);
MAPS = swap(MAPS, 'radiance += iblRadiance;', 'radiance += iblRadiance * specOcc;');
MAPS = swap(MAPS, 'clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );',
  'clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness ) * specOcc;');

// Kim loại (không nướng): hơi tối hơn phòng trắng; lòng chậu rửa phản chiếu lẫn nhau nên tối dần xuống đáy.
// Đồ trang trí sáng tối theo chỗ đặt (trong kệ, dưới tủ treo, trên mặt bếp).
const LIVE = swap(swap(ShaderChunk.lights_fragment_maps, 'irradiance += getIBLIrradiance( geometryNormal );', `
			float spot = 1.;
			for ( int i = 0; i < uSpotN; i ++ ) if ( all( greaterThan( vWp, SPOT( i, 0 ).xyz ) ) && all( lessThan( vWp, SPOT( i, 1 ).xyz ) ) ) spot = SPOT( i, 0 ).w;
			irradiance += getIBLIrradiance( geometryNormal ) * spot;`), 'radiance += iblRadiance;', `
		float cavity = vWp.x < .56 && vWp.z > 1. && vWp.z < 1.9 && vWp.y > .5 ? mix( .2, 1., smoothstep( .69, .813, vWp.y ) ) : 1.;
		radiance += iblRadiance * mix( 1., .78 * cavity, metalnessFactor );`);

function patch(m, kind, open) {
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U, { uOpen: open });
    sh.vertexShader = swap(swap(sh.vertexShader, '#include <common>', '#include <common>\nvarying vec3 vWp;'),
      '#include <project_vertex>', '#include <project_vertex>\nvWp = ( modelMatrix * vec4( transformed, 1. ) ).xyz;');
    let f = swap(sh.fragmentShader, '#include <common>', '#include <common>' + HEAD);
    f = swap(f, '#include <envmap_physical_pars_fragment>', ENV);
    f = ({ door: '#define DOOR\n', inside: '#define INSIDE\n', turn: '#define INSIDE\n#define TURN\n' }[kind] ?? '') + SPOT_HEAD + swap(f, '#include <lights_fragment_maps>', kind === 'live' ? LIVE : MAPS);
    sh.fragmentShader = f;
  };
  m.customProgramCacheKey = () => kind;
  m.dithering = true;
  return m;
}

/** Kính trong: chỉ còn lớp phản chiếu cộng thêm trên nền, rẻ hơn transmission nhiều lần. */
function thinGlass(m) {
  m.transmission = 0; m.color = new Color(0); m.transparent = true; m.opacity = 0.07; m.depthWrite = false;
   m.blending = CustomBlending; m.blendSrc = OneFactor; m.blendDst = OneMinusSrcAlphaFactor;
  return m;
}

export class Shade {
  constructor(renderer, scene, lightmap, range) {
    this.renderer = renderer; this.scene = scene; this.cache = new Map(); this.live = [];
    this.range = range; this.lm = null; this.v = new Vector3();
    if (lightmap) {
      this.lm = this.smooth(lightmap); this.lm.channel = 1;
      const c = document.createElement('canvas'); c.width = c.height = 1024;
      const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(lightmap, 0, 0, 1024, 1024);
      this.px = x.getImageData(0, 0, 1024, 1024).data;
      this.reference();
    }
    this.pmrem = new PMREMGenerator(renderer);
    this.cubeRT = new WebGLCubeRenderTarget(512, { type: HalfFloatType });
    this.cube = new CubeCamera(0.03, 40, this.cubeRT); this.cube.position.copy(ROOM.eye);
  }

  /** Lọc khối JPEG và bậc màu 8-bit trong lightmap (bilateral, ngưỡng rất nhỏ nên bóng tiếp xúc giữ nguyên), rồi rải nhiễu khi lượng tử lại. */
  smooth(image) {
    const src = new Texture(image); src.colorSpace = NoColorSpace; src.flipY = false; src.generateMipmaps = false; src.minFilter = src.magFilter = NearestFilter; src.needsUpdate = true;
    const w = image.width, h = image.height, rt = new WebGLRenderTarget(w, h, { type: UnsignedByteType, colorSpace: SRGBColorSpace, minFilter: LinearFilter, magFilter: LinearFilter, depthBuffer: false });
    const quad = new FullScreenQuad(new ShaderMaterial({
      uniforms: { t: { value: src }, px: { value: [1 / w, 1 / h] } }, vertexShader: 'varying vec2 v; void main() { v = uv; gl_Position = vec4( position.xy, 0., 1. ); }',
      fragmentShader: `uniform sampler2D t; uniform vec2 px; varying vec2 v;
        float hash( vec2 p ) { return fract( 52.9829189 * fract( dot( p, vec2( .06711056, .00583715 ) ) ) ); }
        void main() {
          vec3 c = texture2D( t, v ).rgb, sum = vec3( 0. ); float n = 0.;
          sum = c; n = 1.;
          for ( int i = 0; i < 44; i ++ ) {
            float a = float( i ) * 2.399963, r = 1.2 + 1.35 * sqrt( float( i ) );
            vec3 s = texture2D( t, v + floor( vec2( cos( a ), sin( a ) ) * r + .5 ) * px ).rgb, d = abs( s - c ) * 255.;
            float e = max( d.r, max( d.g, d.b ) ), k = exp( - e * e / 26. );
            sum += s * k; n += k;
          }
          c = sum / n + ( hash( gl_FragCoord.xy ) - .5 ) / 255.;
          gl_FragColor = vec4( mix( pow( ( c + .055 ) / 1.055, vec3( 2.4 ) ), c / 12.92, step( c, vec3( .04045 ) ) ), 1. );
        }`,
    }));
    this.renderer.setRenderTarget(rt); quad.render(this.renderer); this.renderer.setRenderTarget(null);
    src.dispose(); quad.material.dispose(); quad.dispose();
    return rt.texture;
  }

  /** Bức xạ (linear, đã nhân range) tại một UV của lightmap. */
  rgb(uv) {
    const i = 4 * ((clampPx(uv.y) * 1024 + clampPx(uv.x)) | 0), g = (v) => (v / 255) ** 2.2 * this.range;
    return new Vector3(g(this.px[i]), g(this.px[i + 1]), g(this.px[i + 2]));
  }

  /** Gom đồ trang trí thành cụm (lưới ô 25 mm, loang các ô kề nhau), đo ánh sáng đã nướng ngay cạnh mỗi cụm.
      Dùng để chỉnh độ sáng món đồ cho hợp chỗ đặt, và để xoá bóng của chúng khi ẩn đi. */
  spots(meshes, solid) {
    if (!this.lm) return;
    const C = 0.025, cells = new Map(), a = new Vector3(), b = new Vector3(), key = (x, y, z) => (x + 512) * 1048576 + (y + 512) * 1024 + z + 512;
    for (const m of meshes) {
      const { index, attributes: { position: P } } = m.geometry, n = index ? index.count : P.count, at = (i) => (index ? index.getX(i) : i);
      for (let i = 0; i < n; i += 3) for (let e = 0; e < 3; e++) {
        a.fromBufferAttribute(P, at(i + e)).applyMatrix4(m.matrixWorld); b.fromBufferAttribute(P, at(i + ((e + 1) % 3))).applyMatrix4(m.matrixWorld);
        const steps = Math.ceil(a.distanceTo(b) / C) || 1;
        for (let k = 0; k <= steps; k++) {
          const x = a.x + ((b.x - a.x) * k) / steps, y = a.y + ((b.y - a.y) * k) / steps, z = a.z + ((b.z - a.z) * k) / steps, c = [x, y, z].map((v) => Math.floor(v / C)), id = key(...c), box = cells.get(id);
          if (box) box.expandByPoint(this.v.set(x, y, z)); else cells.set(id, Object.assign(new Box3(new Vector3(x, y, z), new Vector3(x, y, z)), { c }));
        }
      }
    }
    const groups = [];
    for (const [id, first] of cells) {
      cells.delete(id); const g = first.clone(), open = [first.c];
      while (open.length) {
        const [x, y, z] = open.pop();
        for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (let k = -1; k < 2; k++) {
          const n = key(x + i, y + j, z + k), o = cells.get(n);
          if (o) { cells.delete(n); g.union(o); open.push(o.c); }
        }
      }
      groups.push(g);
    }
    const down = new Vector3(0, -1, 0), back = new Vector3(0, 0, -1), size = new Vector3(), D = SPOTS.image.data, put = (i, r, v, w = 0) => D.set([v.x, v.y, v.z, w], 4 * (r * MAX + i));
    const read = (points, dir, far) => {
      const got = points.map((p) => new Raycaster(p, dir, 0, far).intersectObjects(solid, false)[0]).filter((h) => h?.uv1).map((h) => this.rgb(h.uv1)).sort((p, q) => p.y - q.y);
      return got[Math.floor(got.length * 0.9)] ?? new Vector3();
    };
    groups.sort((p, q) => q.getSize(size).length() - p.getSize(size).length()).slice(0, MAX).forEach(({ min, max }, i) => {
      const y = min.y + 0.03, cx = (min.x + max.x) / 2, cz = (min.z + max.z) / 2, h = (k) => min.y + (max.y - min.y) * k, under = [], behind = [];
      for (const g of [0.04, 0.09]) {
        under.push(...[[min.x - g, cz], [max.x + g, cz], [cx, max.z + g], [min.x - g, max.z], [max.x + g, max.z], [min.x, max.z + g], [max.x, max.z + g], [cx, min.z - g]].map(([x, z]) => new Vector3(x, y, z)));
        behind.push(...[[min.x - g, h(0.7)], [max.x + g, h(0.7)], [min.x - g, h(0.35)], [max.x + g, h(0.35)], [cx, max.y + g]].map(([x, yy]) => new Vector3(x, yy, max.z)));
      }
      const up = read(under, down, 0.12), side = read(behind, back, 0.5);
      const lit = (up.x + up.y + up.z) / 3;
      for (const j of ['x', 'y', 'z']) side[j] = Math.max(side[j], 0.55 * up[j]);        // khuất kín cả vùng đo thì ước theo mặt đỡ
      // thành ngăn quanh cụm: không để phần xoá bóng lan sang ngăn bên
      const lo = min.clone().subScalar(0.23), hi = max.clone().addScalar(0.23), mid = new Vector3(cx, h(0.5), cz);
      for (const j of ['x', 'y', 'z']) for (const s of [-1, 1]) for (const k of [0.25, 0.5, 0.75]) {
        const o = min.clone().lerp(max, k); o[j] = mid[j];
        const dir = new Vector3(); dir[j] = s; const half = (max[j] - min[j]) / 2, hit = new Raycaster(o, dir, Math.max(0, half - 0.01), half + 0.23).intersectObjects(solid, false)[0];
        if (hit) { if (s < 0) lo[j] = Math.max(lo[j], hit.point[j] - 0.006); else hi[j] = Math.min(hi[j], hit.point[j] + 0.006); }
      }
      put(i, 4, lo); put(i, 5, hi);
      put(i, 0, min.clone().subScalar(0.004), lit ? Math.min(1.25, Math.max(0.5, (lit / U.uRef.value) ** 0.6)) : 1);
      put(i, 1, max.clone().addScalar(0.004)); put(i, 2, up); put(i, 3, side);
    });
    U.uSpotN.value = Math.min(MAX, groups.length); SPOTS.needsUpdate = true;
  }

  heal(on) { U.uHeal.value = on ? 1 : 0; }

  reference() {
    const v = [];
    for (let i = 0; i < this.px.length; i += 4 * 97) { const l = this.px[i] + this.px[i + 1] + this.px[i + 2]; if (l > 60) v.push(this.range * (l / 765) ** 2.2); }
    v.sort((a, b) => a - b); U.uRef.value = v[v.length >> 1] || 1;
  }

  /** Biến thể vật liệu cho một lưới. kind: 'baked' | 'door' (nướng lúc đóng, nằm trên cánh mở được) | 'inside' (nướng lúc mở: lòng tủ, ngăn kéo, đồ trong tủ)
      | 'turn' (như inside, trên mâm xoay) | 'live' (không nướng). pivot: cánh chứa lưới đó, để sáng theo độ mở của riêng nó. */
  of(src, kind, pivot) {
    const own = (kind === 'door' || kind === 'turn') && pivot, key = src.uuid + kind + (own ? own.name : '');
    let m = this.cache.get(key);
    if (m) return m;
    m = src.clone(); m.name = src.name;
    for (const t of ['map', 'normalMap', 'roughnessMap', 'metalnessMap']) if (m[t]) m[t].anisotropy = Math.min(8, this.renderer.capabilities.getMaxAnisotropy());
    if (kind !== 'live') { m.lightMap = this.lm; m.lightMapIntensity = Math.PI * this.range; }
    else { const thin = /^(glass_clear|hood_glass)/.test(m.name); if (thin) thinGlass(m); m.envMapIntensity = thin ? 0.04 : m.name === 'curtain' ? 1.7 : 1; if (this.lm) { m.envMap = this.env?.texture ?? null; this.live.push(m); } }
    if (m.name === 'black_glass') m.clearcoat = 0;               // bớt một lớp bóng cho mặt bếp đen hẳn
    patch(m, kind, own ? own.open : { value: 0 }); this.cache.set(key, m);
    return m;
  }

  /** Sáng nền cho mặt khuất kín; luôn giữ một chút để khe hở là nét sẫm chứ không đen kịt. */
  fill(open, cut) { U.uFill.value = 0.13 + 0.4 * Math.max(open, cut); U.uCut.value = cut; }

  /** Chụp phòng làm môi trường phản chiếu. */
  capture(passes = 1) {
    const { renderer, scene } = this;
    for (let i = 0; i < passes; i++) {
      this.cube.update(renderer, scene);
      const rt = this.pmrem.fromCubemap(this.cubeRT.texture);
      scene.environment = rt.texture;
      for (const m of this.live) m.envMap = rt.texture;
      this.env?.dispose(); this.env = rt;
    }
  }

  /** Đo khung hình tuyến tính: màu và độ sáng của mảng trắng (bách phân vị 80). */
  meter(camera) {
    const w = 160, h = 100, rt = new WebGLRenderTarget(w, h, { type: HalfFloatType }), { renderer } = this;
    renderer.setRenderTarget(rt); renderer.clear(); renderer.render(this.scene, camera);
    const b = new Uint16Array(w * h * 4); renderer.readRenderTargetPixels(rt, 0, 0, w, h, b); renderer.setRenderTarget(null); rt.dispose();
    const px = [];
    for (let i = 0; i < b.length; i += 4) { const c = [0, 1, 2].map((j) => DataUtils.fromHalfFloat(b[i + j])); px.push([0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2], ...c]); }
    px.sort((p, q) => p[0] - q[0]);
    const band = px.slice(Math.floor(px.length * 0.7), Math.floor(px.length * 0.9)), avg = [0, 1, 2, 3].map((j) => band.reduce((n, p) => n + p[j], 0) / band.length);
    return { L: avg[0], rgb: avg.slice(1) };
  }

  /** Biên dịch song song mọi shader cho cả hai đích vẽ (texture nửa thực và màn hình) trước khi dùng. */
  async warm(camera) {
    const { renderer, scene, cubeRT } = this;
    if (this.lm) { renderer.setRenderTarget(cubeRT, 0); renderer.clear(); renderer.setRenderTarget(null); const rt = this.pmrem.fromCubemap(cubeRT.texture); scene.environment = rt.texture; for (const m of this.live) m.envMap = rt.texture; this.env = rt; }
    renderer.setRenderTarget(cubeRT, 0); const a = renderer.compileAsync(scene, camera);
    renderer.setRenderTarget(null); await Promise.all([a, renderer.compileAsync(scene, camera)]);
  }

  /** Cân bằng trắng (kéo mảng trắng về trắng trung tính hơi ấm) rồi chọn độ phơi sáng. */
  expose(camera, white, strength = 0.8) {
    if (this.lm) {
      this.capture(2);
      const { L, rgb } = this.meter(camera), want = [1.045, 1, 0.925];
      if (L > 0) { U.uTint.value.fromArray(rgb.map((c, i) => Math.min(1.5, Math.max(0.6, ((want[i] * L) / c) ** strength)))); this.capture(2); }
    }
    const e = white / this.meter(camera).L;
    return Number.isFinite(e) ? Math.min(20, Math.max(0.05, e)) : 1;
  }
}
const clampPx = (v) => Math.min(1023, Math.max(0, Math.floor(v * 1024)));

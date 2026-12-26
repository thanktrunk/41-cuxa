// Gói toàn bộ trình xem thành MỘT tệp HTML chạy offline.
// node build.mjs <thư mục đầu vào: bep.glb, meta.json, lightmap.*> <thư mục node_modules> [tệp ra]
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { join, dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const [inDir, nm, outArg] = process.argv.slice(2);
if (!inDir || !nm) { console.error('Cách dùng: node build.mjs <thư mục đầu vào> <node_modules> [tệp ra]'); process.exit(1); }
const input = resolve(inDir), modules = resolve(nm), out = resolve(outArg ?? join(here, '..', 'xem-3d.html'));
const { build } = await import(pathToFileURL(join(modules, 'esbuild/lib/main.js')));

const js = async (entry) => (await build({
  entryPoints: [join(here, 'src', entry)], bundle: true, minify: true, format: 'iife', target: 'es2022', write: false, legalComments: 'none',
  nodePaths: [modules], alias: { 'three/addons': join(modules, 'three/examples/jsm') }, logLevel: 'warning',
})).outputFiles[0].text.replace(/<\/script/gi, '<\\/script').replace(/<!--/g, '<\\!--');
const b64 = (p) => readFileSync(p).toString('base64');

const glb = readFileSync(join(input, 'bep.glb'));
const gltf = JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)).toString());
const known = ['KHR_materials_', 'KHR_texture_transform', 'KHR_mesh_quantization', 'EXT_meshopt_compression', 'EXT_texture_webp', 'EXT_texture_avif'];
const bad = (gltf.extensionsRequired ?? []).filter((e) => !known.some((k) => e.startsWith(k)));
if (bad.length) throw new Error('GLB cần phần mở rộng mà trình xem không hỗ trợ: ' + bad.join(', '));
const lm = ['webp', 'jpg', 'jpeg', 'png'].map((e) => join(input, 'lightmap.' + e)).find(existsSync);
const metaPath = join(input, 'meta.json'), meta = existsSync(metaPath) ? JSON.parse(readFileSync(metaPath, 'utf8')) : {};
const baked = gltf.meshes.some((m) => m.primitives.some((p) => 'TEXCOORD_1' in p.attributes));
if (lm && !baked) console.warn('Có lightmap nhưng GLB không có TEXCOORD_1: các mặt sẽ không dùng lightmap.');

const font = (s) => `data:font/woff2;base64,${b64(join(modules, `@fontsource-variable/archivo/files/archivo-${s}-wdth-normal.woff2`))}`;
const css = (await build({ stdin: { contents: readFileSync(join(here, 'style.css'), 'utf8'), loader: 'css' }, minify: true, write: false })).outputFiles[0].text
  .replace('/*FONT_LATIN*/', font('latin')).replace('/*FONT_VIET*/', font('vietnamese'));

const parts = { CSS: css, META: JSON.stringify(meta).replace(/</g, '\\u003c'), INTRO: await js('intro.js'), JS: await js('main.js'), LIGHTMAP: lm && baked ? b64(lm) : '', GLB: glb.toString('base64') };
const html = readFileSync(join(here, 'index.html'), 'utf8').replace(/\/\*([A-Z]+)\*\//g, (_, k) => parts[k]);
writeFileSync(out, html);
console.log(`${out}  ${(html.length / 1048576).toFixed(1)} MB  (GLB ${(glb.length / 1048576).toFixed(1)} MB, lightmap: ${lm && baked ? lm.split('/').pop() : 'không'})`);

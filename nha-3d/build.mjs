// Gói trình xem cả nhà thành MỘT tệp HTML chạy offline.
// node nha-3d/build.mjs <thư mục node_modules có three, esbuild, @fontsource-variable/archivo> [tệp ra]
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { join, dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), [nm, outArg] = process.argv.slice(2);
if (!nm) { console.error('Cách dùng: node nha-3d/build.mjs <node_modules> [tệp ra]'); process.exit(1); }
const modules = resolve(nm), out = resolve(outArg ?? join(here, 'xem-nha.html'));
const { build } = await import(pathToFileURL(join(modules, 'esbuild/lib/main.js')));
const data = execFileSync('python3', ['-B', join(here, 'spec.py')], { encoding: 'utf8' }).trim();
const js = (await build({
  entryPoints: [join(here, 'src/main.js')], bundle: true, minify: true, format: 'iife', target: 'es2022', write: false, legalComments: 'none',
  nodePaths: [modules], alias: { 'three/addons': join(modules, 'three/examples/jsm') }, logLevel: 'warning',
})).outputFiles[0].text.replace(/<\/script/gi, '<\\/script').replace(/<!--/g, '<\\!--');
const font = (s) => `data:font/woff2;base64,${readFileSync(join(modules, `@fontsource-variable/archivo/files/archivo-${s}-wdth-normal.woff2`)).toString('base64')}`;
const css = (await build({ stdin: { contents: readFileSync(join(here, 'style.css'), 'utf8'), loader: 'css' }, minify: true, write: false })).outputFiles[0].text
  .replace('/*FONT_LATIN*/', font('latin')).replace('/*FONT_VIET*/', font('vietnamese'));
const parts = { CSS: css, DATA: data.replace(/</g, '\\u003c'), JS: js };
const html = readFileSync(join(here, 'index.html'), 'utf8').replace(/\/\*(CSS|DATA|JS)\*\//g, (_, k) => parts[k]);
writeFileSync(out, html);
console.log(`${out}  ${(html.length / 1048576).toFixed(2)} MB`);

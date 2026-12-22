// アプリ用の www/ を作る。
// - index.html・bgm.js・lang.js（各言語の訳）をコピー
// - three.js を CDN ではなく同梱（オフラインでも動くように）。使うアドオンが import しているファイルもたどって全部コピー
// - 圧縮したモデル（*.glb）・だるまの顔の画像・アイコンをコピー
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'www');
const THREE = path.join(ROOT, 'node_modules', 'three');
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(path.join(OUT, 'vendor'), { recursive: true });

// --- three.js を同梱 ---
let html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const imap = html.match(/<script type="importmap">([\s\S]*?)<\/script>/);
if (!imap) throw new Error('importmap が見つかりません');
const addons = [...html.matchAll(/from\s+'three\/addons\/([^']+)'/g)].map(m => m[1]);
const seen = new Set();
function copyWithDeps(rel) {                       // rel は three パッケージ内の相対パス
  if (seen.has(rel)) return; seen.add(rel);
  const src = path.join(THREE, rel), dst = path.join(OUT, 'vendor', 'three', rel);
  fs.mkdirSync(path.dirname(dst), { recursive: true });
  const code = fs.readFileSync(src, 'utf8');
  fs.writeFileSync(dst, code);
  for (const m of code.matchAll(/(?:import|export)\s[^'"]*?from\s*['"](\.{1,2}\/[^'"]+)['"]/g))
    copyWithDeps(path.posix.normalize(path.posix.join(path.posix.dirname(rel), m[1])));
}
copyWithDeps('build/three.module.js');
if (fs.existsSync(path.join(THREE, 'build/three.core.js'))) copyWithDeps('build/three.core.js');
for (const a of addons) copyWithDeps('examples/jsm/' + a);
html = html.replace(imap[0], '<script type="importmap">' + JSON.stringify({
  imports: { three: './vendor/three/build/three.module.js', 'three/addons/': './vendor/three/examples/jsm/' }
}) + '</script>');
fs.writeFileSync(path.join(OUT, 'index.html'), html);
for (const f of ['bgm.js', 'lang.js']) fs.copyFileSync(path.join(ROOT, f), path.join(OUT, f));

// --- モデル（圧縮した .glb）と画像をコピー ---
const FILES = ['daruma_face.jpg', ...['', '-en', '-zh', '-ko'].flatMap(l => [`manifest${l}.webmanifest`, `privacy${l}.html`, `terms${l}.html`])];
for (const f of FILES) fs.copyFileSync(path.join(ROOT, f), path.join(OUT, f));
for (const d of ['icons', 'thumbs', 'models']) fs.cpSync(path.join(ROOT, d), path.join(OUT, d), { recursive: true });

const mb = f => (fs.statSync(path.join(OUT, f)).size / 1048576).toFixed(1) + ' MB';
console.log('www ready:', seen.size, 'three files,', fs.readdirSync(path.join(OUT, 'models')).map(f => f + ' ' + mb('models/' + f)).join(', '));

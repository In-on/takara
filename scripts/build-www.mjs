// アプリ用の www/ を作る。
// - index.html と bgm.js をコピー
// - three.js を CDN ではなく同梱（オフラインでも動くように）。使うアドオンが import しているファイルもたどって全部コピー
// - treasures.gltf.json（base64 埋め込み）を、同じ内容のバイナリ glTF（.glb）にしてサイズを減らす
//   GLTFLoader は中身の先頭で形式を判別するので、ファイル名はそのままでよい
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
fs.copyFileSync(path.join(ROOT, 'bgm.js'), path.join(OUT, 'bgm.js'));

// --- モデルを .glb に ---
const js = JSON.parse(fs.readFileSync(path.join(ROOT, 'treasures.gltf.json'), 'utf8'));
const uri = js.buffers[0].uri; const bin = Buffer.from(uri.slice(uri.indexOf(',') + 1), 'base64');
delete js.buffers[0].uri; js.buffers[0].byteLength = bin.length;
const pad = (b, c) => Buffer.concat([b, Buffer.alloc((4 - b.length % 4) % 4, c)]);
const jb = pad(Buffer.from(JSON.stringify(js)), 0x20), bb = pad(bin, 0);
const head = Buffer.alloc(12), jh = Buffer.alloc(8), bh = Buffer.alloc(8);
head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(12 + 8 + jb.length + 8 + bb.length, 8);
jh.writeUInt32LE(jb.length, 0); jh.writeUInt32LE(0x4e4f534a, 4); bh.writeUInt32LE(bb.length, 0); bh.writeUInt32LE(0x004e4942, 4);
fs.writeFileSync(path.join(OUT, 'treasures.gltf.json'), Buffer.concat([head, jh, jb, bh, bb]));

const mb = f => (fs.statSync(path.join(OUT, f)).size / 1048576).toFixed(1) + ' MB';
console.log('www ready:', seen.size, 'three files,', 'model', mb('treasures.gltf.json'));

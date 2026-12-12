// 使っていないモデルを除いた .gltf → meshopt で圧縮した .glb
// 位置（POSITION）は数値を変えない（ゲームの素材が、形の元の座標で模様を描くため）。法線と UV だけ量子化する
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { prune, dedup, quantize, reorder } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const [inp, out] = process.argv.slice(2);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(inp);
// ゲームで使わないモデルは、そのノードごと消す
const DROP = new Set((process.argv[4] || '').split(',').filter(Boolean));
const kill = n => { for (const c of n.listChildren()) kill(c); const m = n.getMesh(); n.dispose(); if (m && !m.listParents().some(p => p.propertyType === 'Node')) m.dispose() };
for (const n of doc.getRoot().listNodes()) if (DROP.has(n.getName())) kill(n);
await doc.transform(prune({ keepAttributes: true }), dedup({ keepUniqueNames: true }), reorder({ encoder: MeshoptEncoder }),
  quantize({ pattern: /^(NORMAL|TANGENT|TEXCOORD_\d+)$/, quantizeNormal: 10, quantizeTexcoord: 14 }));
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER });
await io.write(out, doc);

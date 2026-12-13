// `npx cap add ios` で作られた iOS プロジェクトに、歩数を読むための設定を入れる（何度実行しても同じ結果）。
// - native/ios/*.swift を App ターゲットに追加（PedometerPlugin と、それを登録する MainViewController）
// - 画面を CAPBridgeViewController から MainViewController に差し替え
// - Info.plist に「モーションとフィットネス」の利用目的（許可ダイアログに出る文）を追加、縦画面のみに
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import xcode from 'xcode';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const APP = path.join(ROOT, 'ios', 'App', 'App');
const PBX = path.join(ROOT, 'ios', 'App', 'App.xcodeproj', 'project.pbxproj');

// 1. Swift ファイルをコピーしてプロジェクトに登録
const proj = xcode.project(PBX); proj.parseSync();
const group = proj.findPBXGroupKey({ path: 'App' }) || proj.findPBXGroupKey({ name: 'App' });
if (!group) throw new Error('App グループが見つかりません');
const target = proj.getFirstTarget().uuid;
for (const f of fs.readdirSync(path.join(ROOT, 'native', 'ios')).filter(f => f.endsWith('.swift'))) {
  fs.copyFileSync(path.join(ROOT, 'native', 'ios', f), path.join(APP, f));
  if (!proj.hasFile(f)) { proj.addSourceFile(f, { target }, group); console.log('added', f); }
}
// iPhone 専用にする（iPad には歩数計がないため）
proj.updateBuildProperty('TARGETED_DEVICE_FAMILY', '1');
fs.writeFileSync(PBX, proj.writeSync());

// 2. 起動画面のビューコントローラを差し替え
const cv = path.join(APP, 'CapacitorView.swift');
let s = fs.readFileSync(cv, 'utf8');
s = s.replace(/^(\s*)CAPBridgeViewController\(\)$/m, '$1MainViewController()');
if (!s.includes('MainViewController()')) throw new Error('CapacitorView.swift を書き換えられませんでした');
fs.writeFileSync(cv, s);

// 3. Info.plist
const ip = path.join(APP, 'Info.plist');
let p = fs.readFileSync(ip, 'utf8');
if (!p.includes('NSMotionUsageDescription')) {
  p = p.replace(/<dict>\n/, '<dict>\n\t<key>NSMotionUsageDescription</key>\n\t<string>iPhone が記録している歩数を読み取り、歩いた分だけ宝箱を届けるために使います。</string>\n');
}
// iPhone は縦画面のみ
// 独自の暗号化は使っていない（App Store へ上げるたびの輸出コンプライアンスの質問を省く）
if (!p.includes('ITSAppUsesNonExemptEncryption')) p = p.replace(/<dict>\n/, '<dict>\n\t<key>ITSAppUsesNonExemptEncryption</key>\n\t<false/>\n');
p = p.replace(/(<key>UISupportedInterfaceOrientations<\/key>\s*<array>)[\s\S]*?(<\/array>)/, '$1\n\t\t<string>UIInterfaceOrientationPortrait</string>\n\t$2');
fs.writeFileSync(ip, p);
console.log('iOS setup done');

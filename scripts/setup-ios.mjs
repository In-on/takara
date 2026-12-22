// `npx cap add ios` で作られた iOS プロジェクトに、歩数を読むための設定を入れる（何度実行しても同じ結果）。
// - native/ios/*.swift を App ターゲットに追加（PedometerPlugin と、それを登録する MainViewController）
// - 画面を CAPBridgeViewController から MainViewController に差し替え
// - Info.plist に「モーションとフィットネス」の利用目的（許可ダイアログに出る文）を追加、縦画面のみに
// - 広告（AdMob）のアプリ ID・トラッキング許可の説明文・SKAdNetwork の一覧を Info.plist に入れる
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
let p = fs.readFileSync(ip, 'utf8').replace(/\r\n/g, '\n');   // Windows で取り出したときの改行をそろえる
if (!p.includes('NSMotionUsageDescription')) {
  p = p.replace(/<dict>\n/, '<dict>\n\t<key>NSMotionUsageDescription</key>\n\t<string>iPhone が記録している歩数を読み取り、歩いた分だけ宝箱を届けるために使います。</string>\n');
}
// iPhone は縦画面のみ
// 独自の暗号化は使っていない（App Store へ上げるたびの輸出コンプライアンスの質問を省く）
if (!p.includes('ITSAppUsesNonExemptEncryption')) p = p.replace(/<dict>\n/, '<dict>\n\t<key>ITSAppUsesNonExemptEncryption</key>\n\t<false/>\n');
// 対応する言語（日本語・英語・繁体字中国語・韓国語）。もとの言語は日本語。購入や許可のダイアログのボタンも、その言語になる
p = p.replace(/(<key>CFBundleDevelopmentRegion<\/key>\s*<string>)[^<]*(<\/string>)/, '$1ja$2');
p = p.replace(/\t<key>CFBundleLocalizations<\/key>\n\t<array>[\s\S]*?\n\t<\/array>\n/, '');
p = p.replace(/<dict>\n/, '<dict>\n\t<key>CFBundleLocalizations</key>\n\t<array>\n' + ['ja', 'en', 'zh-Hant', 'ko'].map(l => `\t\t<string>${l}</string>\n`).join('') + '\t</array>\n');
p = p.replace(/(<key>UISupportedInterfaceOrientations<\/key>\s*<array>)[\s\S]*?(<\/array>)/, '$1\n\t\t<string>UIInterfaceOrientationPortrait</string>\n\t$2');
// 広告（Google AdMob）：アプリ ID、トラッキング許可（ATT）の説明文、広告ネットワークの一覧（SKAdNetwork）
// ADMOB_APP_ID は AdMob の「アプリの設定」にある ID（~ を含む）。歩いてトレジャー用の本物の ID
const ADMOB_APP_ID = 'ca-app-pub-1415958216072215~4349726278';
p = p.replace(/\t<key>GADApplicationIdentifier<\/key>\n\t<string>[^<]*<\/string>\n/, '');
p = p.replace(/<dict>\n/, `<dict>\n\t<key>GADApplicationIdentifier</key>\n\t<string>${ADMOB_APP_ID}</string>\n`);
if (!p.includes('NSUserTrackingUsageDescription')) {
  p = p.replace(/<dict>\n/, '<dict>\n\t<key>NSUserTrackingUsageDescription</key>\n\t<string>お宝を 2 個にする広告を、あなたに合ったものにするために使います。許可しなくても広告は見られます。</string>\n');
}
const SKAN = ['cstr6suwn9', '4fzdc2evr5', '2fnua5tdw4', 'ydx93a7ass', 'p78axxw29g', 'v72qych5uu', 'ludvb6z3bs', 'cp8zw746q7',
  '3sh42y64q3', 'c6k4g5qg8m', 's39g8k73mm', 'wg4vff78zm', '3qy4746246', 'f38h382jlk', 'hs6bdukanm', 'mlmmfzh3r3', 'v4nxqhlyqp',
  'wzmmz9fp6w', 'su67r6k2v3', 'yclnxrl5pm', 't38b2kh725', '7ug5zh24hu', 'gta9lk7p23', 'vutu7akeur', 'y5ghdn5j9k', 'v9wttpbfk9',
  'n38lu8286q', '47vhws6wlr', 'kbd757ywx3', '9t245vhmpl', 'a2p9lx4jpn', '22mmun2rn5', '4468km3ulz', '2u9pt9hc89', '8s468mfl3y',
  'klf5c3l5u5', 'ppxm28t8ap', 'kbmxgpxpgc', 'uw77j35x4d', '578prtvx9j', '4dzt52r2t5', 'e5fvkxwrpn', '8c4e2ghe7u', '3rd42ekr43',
  '97r2b46745', '3qcr597p9d'];
p = p.replace(/\t<key>SKAdNetworkItems<\/key>\n\t<array>[\s\S]*?\n\t<\/array>\n/, '');
p = p.replace(/<dict>\n/, '<dict>\n\t<key>SKAdNetworkItems</key>\n\t<array>\n' +
  SKAN.map(k => `\t\t<dict>\n\t\t\t<key>SKAdNetworkIdentifier</key>\n\t\t\t<string>${k}.skadnetwork</string>\n\t\t</dict>\n`).join('') + '\t</array>\n');
fs.writeFileSync(ip, p);

// 4. アプリの名前と許可の説明文を、言語ごとに用意する（<言語>.lproj/InfoPlist.strings）
const STR = {
  ja: ['歩いてトレジャー', 'iPhone が記録している歩数を読み取り、歩いた分だけ宝箱を届けるために使います。', 'お宝を 2 個にする広告を、あなたに合ったものにするために使います。許可しなくても広告は見られます。'],
  en: ['Walk to Treasure', 'Used to read the steps recorded by your iPhone and deliver treasure chests for the distance you walk.', 'Used to make the ads that give you 2 items more relevant to you. You can still watch ads if you don’t allow this.'],
  'zh-Hant': ['走路尋寶', '用於讀取 iPhone 記錄的步數，並依您走的步數送出寶箱。', '用於讓可獲得 2 個物品的廣告更符合您的興趣。即使不允許，仍可觀看廣告。'],
  ko: ['걸어서 보물찾기', 'iPhone이 기록한 걸음 수를 읽어, 걸은 만큼 보물상자를 지급하기 위해 사용합니다.', '2개를 받을 수 있는 광고를 이용자에게 맞게 표시하기 위해 사용합니다. 허용하지 않아도 광고를 볼 수 있습니다.'],
};
for (const [l, [name, motion, track]] of Object.entries(STR)) {
  fs.mkdirSync(path.join(APP, l + '.lproj'), { recursive: true });
  fs.writeFileSync(path.join(APP, l + '.lproj', 'InfoPlist.strings'),
    `"CFBundleDisplayName" = "${name}";\n"NSMotionUsageDescription" = "${motion}";\n"NSUserTrackingUsageDescription" = "${track}";\n`);
}
// Xcode のプロジェクトに登録（言語ごとの InfoPlist.strings を 1 つの組にして、アプリに入れる）
let x = fs.readFileSync(PBX, 'utf8').replace(/\r\n/g, '\n');
if (!x.includes('InfoPlist.strings')) {
  const V = 'A1C0DE000000000000000001', B = 'A1C0DE000000000000000002', ids = Object.keys(STR).map((l, i) => [l, 'A1C0DE00000000000000001' + i]);
  const add = (at, text) => { if (!x.includes(at)) throw new Error('project.pbxproj に見つかりません: ' + at); x = x.replace(at, () => text) };
  add('/* End PBXBuildFile section */', `\t\t${B} /* InfoPlist.strings in Resources */ = {isa = PBXBuildFile; fileRef = ${V} /* InfoPlist.strings */; };\n/* End PBXBuildFile section */`);
  add('/* End PBXFileReference section */', ids.map(([l, id]) => `\t\t${id} /* ${l} */ = {isa = PBXFileReference; lastKnownFileType = text.plist.strings; name = "${l}"; path = "${l}.lproj/InfoPlist.strings"; sourceTree = "<group>"; };\n`).join('') + '/* End PBXFileReference section */');
  add('/* End PBXVariantGroup section */', `\t\t${V} /* InfoPlist.strings */ = {\n\t\t\tisa = PBXVariantGroup;\n\t\t\tchildren = (\n${ids.map(([l, id]) => `\t\t\t\t${id} /* ${l} */,\n`).join('')}\t\t\t);\n\t\t\tname = InfoPlist.strings;\n\t\t\tsourceTree = "<group>";\n\t\t};\n/* End PBXVariantGroup section */`);
  x = x.replace(/(\n\t\t\t\t)(\w+ \/\* Info\.plist \*\/,)/, (m, a, b) => `${a}${V} /* InfoPlist.strings */,${a}${b}`);
  x = x.replace(/(\n\t\t\t\t)(\w+ \/\* Assets\.xcassets in Resources \*\/,)/, (m, a, b) => `${a}${B} /* InfoPlist.strings in Resources */,${a}${b}`);
  x = x.replace(/knownRegions = \(\n[\s\S]*?\n(\t+)\);/, (m, t) => `knownRegions = (\n${['en', 'ja', '"zh-Hant"', 'ko', 'Base'].map(l => `${t}\t${l},\n`).join('')}${t});`);
  fs.writeFileSync(PBX, x);
}
console.log('iOS setup done');

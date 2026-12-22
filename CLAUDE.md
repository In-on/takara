# 歩いてトレジャー（takara）— 引き継ぎメモ

歩数で宝箱を開けて 3D のお宝を集める、スマホ向けの万歩計コレクションゲーム。
お宝の 3D モデルは Blender のスクリプトで作り、ゲームは three.js の 1 枚の HTML で動く。
このファイルは、別の Claude Code のセッションが続きから作業できるように、決まりと手順をまとめたもの。
**今の状態と次にやること（Codemagic でのビルド、広告・課金、App Store への提出）は `docs/引き継ぎ.md` にある。**

## ユーザーとのやりとりの決まり（いちばん大事）

- **返事は日本語。** ユーザーはスマホ（Remote Control）から見ていることが多い。最後は「何をしたか・確かめていないこと」と、選択肢つきの質問で締める。
- **頼まれていない変更はしない。** デザインを勝手に変えない・作り直さない。直したら、その部分だけを変える。
- **参考画像があるときは、形・飾り・配色をそのまま再現するのが最優先。** 別デザインに作り直したり、簡略化したりしない。正面と側面は同じモデルで整合させる。
- **複数作るときは 1 つ目で品質を確認してから残りへ進む。**
- 変えたら、必ずゲーム画面で撮った画像（変更前後や参考画像との比較）をユーザーに送る。
- 「元に戻して」と言われたら、どの時点かを確かめて、その時点のファイルを git から戻す（スクリーンショットが来たらそれと一致させる）。
- ユーザーのメールアドレスなどの個人情報は外部に出さない。

## ファイル

| パス | 中身 |
|---|---|
| `index.html` | ゲーム本体（万歩計・宝箱・図鑑・3D 表示）。three@0.170.0 を CDN から読む |
| `models/*.glb` | **ゲームが実際に読むモデル。** 下の `*.gltf.json` から、使っていないモデルを除いて圧縮したもの（`tools/pack.mjs`）。合計約 11.5MB |
| `thumbs/*.webp` | 図鑑・交換の小さな画像。起動を軽くするため、あらかじめ作っておく |
| `treasures.gltf.json` | お宝のモデル（ランプ・望遠鏡・聖杯・砂時計・魔導書・王冠・クリスタル・ダイヤ・鍵・海賊帽・壺・地図・銀の延べ棒・薬瓶・ギフト箱・ベル など） |
| `coins.gltf.json` | コイン 4 種（coin_compass, coin_crown, coin_paw, coin_swords） |
| `gear.gltf.json` | ハートのペンダント・ルビーの指輪（heart_pendant, ruby_ring）。盾（shield_star）はユーザーの指示でゲームから外した |
| `junk.gltf.json` | ガラクタ 3 種（junk_bear, junk_car, junk_duck）。図鑑には出さず「交換」の画面で数を見せる。作り方は `blender/wave10.py`（ONLY で名前を挙げたときだけ作られる。作り直すときは `ONLY=junk_bear,junk_car,junk_duck`）。ウサギ（junk_rabbit）はユーザーの指示でゲームから外した（作り方は残っている。引き継ぎコードの並び `CODE_JUNK` にも残す） |
| `swords.gltf.json` | 剣 2 種（sword_crystal, sword_shadow）。ほかの 8 本はユーザーの指示でゲームから外した（作り方は `swords.py` に残っている） |
| `blender/treasures.py` | モデルを作って GLB に書き出す本体。`wave4.py`〜`wave7.py`・`swords.py` を読み込む |
| `blender/swords.py` | 剣 10 本（参考画像から起こす `ref_sword`） |
| `blender/glb2json.py` | GLB → ゲームが読む `*.gltf.json` に変換 |
| `blender/ref/` | 剣の参考画像 `swords_ref.png` と、そこから部位データ（`s1.npz`〜`s10.npz`）を作るスクリプト |
| `tools/cap.js`・`tools/cap_server.py` | ゲーム画面を自動で撮って保存する確認用の道具 |
| `bgm.js` | BGM |
| `lang.js` | 言語の切り替えと翻訳の表（日本語・英語・台湾の繁体字中国語・韓国語） |
| `scripts/build-docs.py` | 英・中・韓の `privacy-*`・`terms-*`・`support-*`.html と `manifest-*` を作る（作られたファイルは直接直さない） |
| `store/AppStore_多言語.md` | 英・中・韓の App Store 用の文 |
| `docs/iOSアプリ化.md`・`ios/`・`native/`・`scripts/` | iPhone アプリ版（Capacitor）。手順は docs を参照 |

ファイル 1 つは 32 MiB 以下にする（公開の上限）。大きくなったらモデルファイルを分ける。
`*.gltf.json` は Blender から作った元のファイル（ゲームはもう直接は読まない。`?models=test.gltf.json` での試作だけ）。

## 公開のしかた（変更のたびに全部やる）

1. **キャッシュの合言葉を上げる。** `index.html` の `?v=setNN`（全部同じ番号）を 1 つ上げる。上げないとスマホに古いモデルが残る。
   ```bash
   sed -i 's/?v=set93/?v=set94/g' index.html
   ```
2. **GitHub に push する。** リポジトリは `https://github.com/In-on/takara`。`main` へ push すると GitHub Pages が更新される（設定は README の「公開方法」。アドレスはふつう `https://in-on.github.io/takara/`）。コミットの最後には次の 1 行を入れる。
   `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
3. **claude.ai のアーティファクトには公開しない。** ユーザーはもう使っていない（2026-12-22 に確認）。公開先は GitHub Pages だけ。

## モデルの作り方（Blender 5.3）

```bash
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
# 例：剣だけを作る（ONLY に作る名前をカンマ区切りで）
ONLY=sword_crystal,sword_ice,sword_shadow,sword_flame,sword_angel,sword_leaf,sword_royal,sword_abyss,sword_light,sword_iron \
  "$B" -b --factory-startup -P blender/treasures.py -- "$(pwd -W)/swords.glb" > blender/log4.txt 2> blender/err4.txt
grep -E "Error|Traceback" blender/err4.txt; grep MODEL blender/log4.txt
python blender/glb2json.py swords.glb swords.gltf.json
```

- 1 つのファイルには、そのファイルのモデルを**全部** ONLY に並べて作る（上の「ファイル」の表の名前）。1 つだけ作って上書きすると、他のモデルが消える。
- 剣（`sword_*`）は ONLY で名前を挙げたときだけ作られる（treasures には入らない）。
- 剣のファイルを作り直すときは `ONLY=sword_crystal,sword_shadow`（宵闇の剣は `s8.npz` も使う）。
- **作り直したら、必ず圧縮版と小さな画像も作り直す**（下の「圧縮と小さな画像」）。
- 試すときは `test.glb` → `test.gltf.json` に書き出し、ゲームを `index.html?models=test.gltf.json` で開くと、そのファイルだけを読む（`test.*` は git に入れない）。
- 素材は名前で決まる。Blender 側の素材名（`get_mat('名前', …)`）と同じ名前の素材を、`index.html` の `MAT`（`Object.assign(MAT,{…})` のところ）に高品質な three.js の素材として書く。新しい素材名を増やしたら両方に足す。
- 図鑑での大きさ・向き：`index.html` の `SZ`（大きさの倍率）と `WF`（横幅の扱い）。図鑑の 3D 表示全体の大きさはカメラの距離 `VZ`（1.12 で、1 割ほど小さく見せている。大きくすると小さく見える）。最初の向きはモデルの根元の回転で決まる（剣は `ref_sword` の `yaw`・`lean`）。

### 剣（参考画像から起こす）

- 参考画像 `blender/ref/swords_ref.png` には、10 本の正面と側面が並んでいる（上段 1〜5、下段 6〜10）。
- 1 本目：`blender/ref/gen2.py` → `s1.npz`。2〜10 本目：`blender/ref/gen3.py` → `s2.npz`〜`s10.npz`。
  ```bash
  cd blender/ref && python gen3.py boxes.json specs.json 2,3,4,5,6,7,8,9,10 "$(pwd -W)"
  ```
  - `boxes.json`：各剣の正面・側面の切り抜き位置。`specs.json`：剣ごとの、鍔の始まりの行・握りの行・宝石のひし形（中心の行・縦横の半分）・刃の上の金の筋の輪郭・羽や葉など別素材の飾りの色の決まり。
  - 作ると `sN_seg.png`（部位の色分け）ができるので、参考画像と合っているか必ず見る。
- `swords.py` の `ref_sword` が npz から作るもの：研いだ刃（細い刃先・面取り・中央の色の筋）、彫りのある鍔と柄頭、カットした宝石、巻いた握り。
- 10 本とも共通：刃の長さ 1.55 倍、`yaw=-.4`・`lean=-.7`（斜めの向き）、`SZ` 1.78。
- 剣ごとの特別な点：
  - 1 本目（水晶の剣）：中央の筋と握りは赤（ユーザーの指定）。刃の根元の肩は立体の板（`roof_plate`）。
  - 3 本目（宵闇の剣）：刃の形は 8 本目（深淵の剣）と同じ（`blade_npz='s8.npz'`）。付け根は鍔の中まで差し込んである。
  - 4 本目（紅蓮の剣）：ゲームでは金属の刃を描かず、刃の形をした炎になる（`index.html` の `addFire`）。炎の粒は刃の表面から真上へ燃え上がる。
- まだ参考画像より形がぼやけているところ（ユーザーには伝えてある）：2 本目の鍔のとげ、6 本目の葉、7 本目の王冠。

### 圧縮と小さな画像（モデルを変えたら毎回）

```bash
# 1 回だけ：作業用フォルダに道具を入れる（リポジトリの外）
mkdir -p ~/gt && cd ~/gt && npm init -y && npm i @gltf-transform/cli@4 && cp <ゲーム>/tools/pack.mjs . && cd -
# 変えたファイルを圧縮（3 つめの引数は、ファイルに残っているがゲームで使わないモデル）
node ~/gt/pack.mjs treasures.gltf.json models/treasures.glb crystal
node ~/gt/pack.mjs gear.gltf.json models/gear.glb maneki_neko
node ~/gt/pack.mjs coins.gltf.json models/coins.glb      # swords・junk も同じ
```
- 位置の数値は変えない（素材が元の座標で模様を描くため）。UV などの属性も全部残す（消すと壺・地図・贈り物の模様が消える）。
- 小さな画像：ゲームを開き、読み込み後にページの中で次を実行 → `tools/out/th_<id>.webp` を `thumbs/<id>.webp` に移す。
  ```js
  const u=await Stage.thumbs();for(const k in u){const b=await fetch(u[k]).then(r=>r.blob());await fetch('http://127.0.0.1:8766/save?n=th_'+k+'.webp',{method:'POST',body:b,mode:'no-cors'})}
  ```
- 最後に `?v=setNN` を上げる（`models/` と `thumbs/` の両方に付いている）。

## ゲーム画面での確認（変更のたびに）

1. ゲームのフォルダでサーバーを 2 つ動かす（どちらも止めずに置いておく）。
   ```bash
   python -m http.server 8765 --bind 127.0.0.1     # ゲーム
   python tools/cap_server.py                       # 撮った画像を tools/out/ に保存
   ```
2. ブラウザ（Claude のブラウザペイン）をスマホの大きさ 430×900 にして、`http://127.0.0.1:8765/index.html?v=適当な文字#zukan` を開く（試作は `&models=test.gltf.json` も付ける）。
3. 読み込みを 10 秒ほど待ち、ページの中で次を実行すると、図鑑で開いた画像が `tools/out/<id>_<番号>.png` に保存される。
   ```js
   const s=document.createElement('script');s.src='/tools/cap.js?'+Date.now();document.head.append(s);
   await new Promise(r=>s.onload=r);
   await cap('sword_flame',4,0,1);   // (お宝のid, 何方向から撮るか, 始めの角度, 見た目のレベル)
   ```
   1 枚目（番号 0）が、図鑑を開いたときの最初の向き。
4. 終わったらブラウザの大きさを元（desktop）に戻す。
5. 画像を見て、参考画像と並べた比較画像を作ってユーザーに送る。

## 言語（lang.js）

- 端末の言語で自動で決まる（日本語・英語・中国語→繁体字・韓国語、それ以外は英語）。設定の「言語 / Language」で変えられる（`takara-lang`）。
- ゲームの中の文は日本語のまま `tr('日本語', {n:数})` で書く。日本語の文を足したり変えたりしたら、`lang.js` の表の同じ行も直す（表にない文は日本語のまま出て、`window.__trMiss` に入る）。
- `SALT`（`tk-宝箱-`）は訳さない（引き継ぎコードと保存が使えなくなる）。
- `privacy.html`・`terms.html`・`support.html` を変えたら、`scripts/build-docs.py` の訳も直して実行する。
- アプリ名と許可の文の訳は `scripts/setup-ios.mjs` → `ios/App/App/<言語>.lproj/InfoPlist.strings`。

## ゲームのしくみ（index.html）

- お宝の一覧は `const T=[…]`（id・名前・レア度 `rar`・出やすさ `w`・説明）。図鑑の並びは `IDS`。
- 宝箱：その日の 500・1,000・2,000・3,000・4,000・5,000・7,500・10,000 歩で 1 つずつ（1 日 8 個、10,000 歩まで。`index.html` の `MS`）。中身は UR 2%・SR 5%・R 43%・ガラクタ 50%（`RATE`）。歩数は毎日 0 時にリセット。宝箱も届いたその日のうちだけ開けられ、日付が変わると消える（`switchDay`。ガラクタの交換でもらったお宝確定 `S.sure` の分は残す。前の日の歩数から宝箱をさかのぼって届けることはしない：ユーザーの指示）。
- お宝のレベル：同じお宝を使って上げる（所持数から減る。`NEED`）。R は 15 個で Lv.2・さらに 35 個で Lv.3、SR は 7・15、UR は 2・5。使ったあとも 1 個は必ず残る（使う数＋1 個で上げられる）。レベル 2・3 の光は図鑑で見るときだけ。Lv.3 の回る光の筋は細い帯（真ん中が明るい `stTex`）で、そのまわりに細かいラメ（`lame`、1 本 50 粒）が少しだけ瞬く（もっと輝かせた版はユーザーの指示で元に戻した）（太くぼかした版はユーザーの指示で元に戻した）。
- `FREE_TRADE=false`：ガラクタがそろったときだけ交換できる（期間限定で無料にするときだけ true）。
- 設定には、テスト用の歩数ボタンと歩数センサーの感度の調整を置かない（App Store に出すため外した。感度は `thr()` で固定）。
- 交換を押すと、歩数計の画面に移って、その場でお宝確定（銀）の宝箱を開ける。お宝確定の宝箱は広告で 2 個にならない（広告パスでも 1 個）。
- お宝確定の宝箱が次に開ける宝箱のとき、宝箱の茶色の板は、継ぎ目のないツルツルの銀の金属になる（`setSilver`。`buildChest` の中に銀用の 1 枚の壁と丸いふた `SILV` があり、ふだんは隠している）。開けるときに中の光で真っ白にならないよう、銀は照り返しを控えめにし、内側は暗い板 `SILVIN` で覆っている。
- 歩数計の画面の「宝箱の確率を見る」で、レア度ごとの確率（UR・SR・R・ガラクタ）だけの表を出す（`probHTML()`。`RATE` から作る。日本語ではお宝ごとの細かい確率も、お宝確定の宝箱の確率も載せない：ユーザーの指示。英語・台湾・韓国の表示では、お宝ごとの確率と、お宝確定（銀）の宝箱の表も出す：2026-12-22 のユーザーの指示、`PROB_ALL`）。
- 広告を見終わっても宝箱は自動で開かない（ユーザーの指示）。見たことを `S.ad2` に保存し、「もう1個を見る」と同じカードで「1個目を見る」を出す（`showFirst`）。押したときに 1 個目が開く。カードが閉じたあと（開き直したときなど）は、上のボタンが「開けて2個もらう」になっていて、そこから開ける。途中で閉じたときは、宝箱を開けずに選ぶ画面に戻る。
- ガラクタの交換でもらう宝箱は「お宝確定」（`S.sure` の数だけ。開けるときは先に使い、ガラクタが出ない。UR 2%・SR 5%（ふつうと同じ）・R 93%。日本語の確率の表には載せない（ユーザーの指示）。引き継ぎコードにも入る）。
- 新しく始めた人は、ブラウザ版もアプリ版も何も持っていない状態から集める（以前ブラウザ版で全部 Lv.3 にしていた保存は残す）。画面確認で全部のお宝が要るときは、テスト用のコピーの中で `S.col`・`S.lv` を入れて `save()` する。
- 軽くするしくみ：3D が画面に見えていないあいだ（図鑑・交換の画面など）は描かない（`onScreen`）。図鑑・交換のカードは中身が変わったときだけ書きかえる（`setH`）。シェーダーの準備は `warm()` だけで行う。
- アプリ版では、設定のプライバシーポリシー・利用規約のリンクを公開中のページ（https://in-on.github.io/takara/）に差しかえて Safari で開く（アプリの中のページは新しい窓で開けないため）。アプリは iPhone 専用（`TARGETED_DEVICE_FAMILY = 1`。iPad には歩数計がない）。
- 保存は localStorage。ブラウザ版は加速度センサーで歩数を数え、iPhone アプリ版は iPhone の歩数記録から読む。
- **ずる対策**（`index.html` の「セーブ（ずる対策）」「時刻（ずる対策）」）：
  - 保存は `{v:2,d,h}` の形で、しるし（`sign`）付き。同じものを控え `tekuteku-v1.b` にも書く。しるしが合わない保存は使わない。テストで localStorage を直接書くと読まれないので、ゲームの中で `save()` を通す。
  - 日付は信用できる時刻（ブラウザ版はサーバーの Date、アプリ版は `Pedometer.clock`（起動からの経過時間）と `Pedometer.serverTime`）で決める。信用できる時刻がないあいだは日付を進めない。日付は戻らない（`S.hi`）。その日に数えた歩数は `S.got` に日ごとに残す。
  - 宝箱の中身は、保存の種 `S.seed` と何個目の宝箱か `S.opened` で決まる（`chestRng`）。保存や引き継ぎコードで開ける前に戻しても、同じお宝しか出ない。種と `opened` は引き継ぎコードにも入っている。中身を決めるところで `Math.random` を使わない。
  - 引き継ぎコードを発行すると、その端末は「引き継ぎ済み」（`S.out`）になり、宝箱・歩数・交換・レベルアップが止まる。「発行を取り消して、この端末で続ける」で戻せる（発行したコードはその端末では使えないまま）。
  - アプリ版で時計の機能を使うには、`PedometerPlugin.swift` を入れたアプリを作り直す必要がある（古いアプリは今までどおり端末の時計を使う）。
- 描画：three.js ＋ 光のにじみ（bloom）。スマホで壊れた値が出ないよう、にじませる前に値を整えるパスが入っている。そのパスで、いちばん明るい反射もなめらかに上限（`capPass` の `uCap`=3、宝箱が開く演出中は 12）まで抑えている。
- 図鑑で初めて押したときに待たされないよう、読み込み後に `warm()` で全部のお宝のシェーダーを先に作る（宝箱の明かりあり・なしの両方、透明な宝石は画面外で 1 回描く）。

# 歩いてトレジャー iPhone アプリ化の手順

## しくみ

- ゲーム本体（`index.html`・`bgm.js`・`treasures.gltf.json`）は、ブラウザ版とアプリ版で同じものを使います。
- アプリ版は [Capacitor](https://capacitorjs.com/) でゲームを iPhone アプリとして包んだものです。
- **歩数は iPhone が記録している歩数（ヘルスケアアプリと同じ記録）から読み取ります。** iPhone は画面が消えていても、アプリを閉じていても常に歩数を記録しています。そのためアプリは、開いたときに「今日 0 時から今まで何歩か」を問い合わせるだけで済みます。電池もほとんど使いません。
  - アプリを開いている間は、歩くたびに歩数が増えます。
  - 前回開いた日の残りと、アプリを開かなかった日の歩数も、7 日前までさかのぼって宝箱になります。宝箱の数はその日のルール（500・1,000・2,000・3,000・4,000・5,000・7,500・10,000 歩で 1 つずつ、1 日 10,000 歩まで）で数えます。
  - 初回起動時に「モーションとフィットネス」の許可を求めます。断られた場合は、iPhone の設定からオンにする方法を画面に表示します。
- ブラウザ版は今まで通り、加速度センサーで数えます（画面が点いている間だけ）。

| ファイル | 役割 |
|---|---|
| `native/ios/PedometerPlugin.swift` | iPhone の歩数記録（CoreMotion の CMPedometer）を読むプラグイン |
| `native/ios/MainViewController.swift` | 上のプラグインをアプリに登録する |
| `scripts/build-www.mjs` | アプリに入れる `www/` を作る（three.js を同梱してオフラインでも動くようにし、モデルをバイナリ形式にして 18MB → 13.5MB） |
| `scripts/setup-ios.mjs` | iOS プロジェクトに上の Swift ファイル、歩数の許可文、縦画面固定を設定する |
| `ios/` | Xcode プロジェクト（設定済み） |
| `index.html` の「アプリ版：iPhone の歩数記録から読む」 | アプリ版の歩数の読み取りと、開かなかった日の精算 |

## 必要なもの

1. **Mac**（Xcode が動くもの）。Windows ではアプリを作れません。
2. **Xcode**（Mac App Store から無料で入手）
3. **Node.js**（https://nodejs.org/ から入手）
4. **Apple Developer Program** への登録（年額 12,800 円）。iPhone 実機での確認と App Store への提出に必要です。

## Mac でのビルド手順

ターミナルで、このリポジトリを置いたフォルダに移動して実行します。

```sh
npm install
npm run sync          # www/ を作って iOS プロジェクトにコピー
npx cap open ios      # Xcode で開く
```

Xcode では次のように進めます。

1. 左のリストで「App」を選びます。「Signing & Capabilities」で自分の Team（Apple Developer のアカウント）を選びます。
2. 「Bundle Identifier」は `com.aruitetreasure.app` になっています。App Store Connect で登録するものと同じにしてください。他の人が使っていて登録できなければ、自分用に変えます（`capacitor.config.json` の `appId` も同じにします）。
3. iPhone をケーブルでつなぎ、上部で自分の iPhone を選んで ▶（Run）を押します。
4. iPhone でアプリが開いたら、「モーションとフィットネス」の許可を「OK」にします。

※ 歩数の記録はシミュレータでは取れないので、確認は実機で行います。

### ゲームを直したあと

`index.html` などを直したら、もう一度次を実行します。そのあと Xcode で ▶ を押せば反映されます。

```sh
npm run sync
```

### iOS プロジェクトを作り直すとき

`ios/` フォルダを消してから、次を実行します。Swift ファイルの追加と Info.plist の設定も自動で入ります。

```sh
npm run setup:ios
```

## 実機で確認すること

- [ ] 初回起動で「モーションとフィットネス」の許可ダイアログが出る
- [ ] 今日の歩数が、ヘルスケアアプリの歩数とだいたい同じになる
- [ ] 画面を消して歩いてからアプリを開くと、歩いた分が増えている
- [ ] アプリを開いたまま歩くと、歩数が増えていく
- [ ] 翌日に開くと、前日の残りの分の宝箱が届き、今日の歩数が今日の分になる
- [ ] 許可を「許可しない」にしたとき、設定の案内が表示される

## App Store に出す前に残っていること

- **アプリのアイコン**：今は Capacitor の仮アイコンです（`ios/App/App/Assets.xcassets/AppIcon.appiconset`）。1024×1024 の PNG が 1 枚必要です。
- **起動画面**：今は Capacitor の仮画像です（`Splash.imageset`）。
- **広告**：画面上部の広告枠は、まだ枠だけです。AdMob などを入れる場合は、別途 SDK と App Tracking Transparency（トラッキング許可）の対応が必要です。
- **App Store Connect への登録**：アプリ名、説明文、スクリーンショット、プライバシーポリシーの URL、年齢区分、プライバシーの申告（モーションデータを読むが外部には送らない、など）。
- **提出**：Xcode の「Product → Archive」→「Distribute App」→「App Store Connect」でアップロードし、App Store Connect から審査に出します。

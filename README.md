# てくてく宝物庫（takara）

歩いた歩数で宝箱がもらえ、王冠・聖杯・魔法ランプの3Dのお宝を集める、スマホのブラウザ向け万歩計コレクションゲームです。

## ファイル

- `index.html` … ゲーム本体（万歩計・宝箱・コレクション・3D表示）
- `treasures.gltf.json` … Blenderで制作したお宝の3Dモデル（`index.html` と同じ場所に置く）

## 遊び方

1. GitHub Pages で公開したURLをスマホで開く（センサーはHTTPSのページでのみ動きます）
2. 「万歩計をスタート」を押して、画面を点けたまま歩く
3. 一定の歩数ごとに宝箱が届くので「宝箱を開ける」

歩数はページを開いて画面が点いている間だけ数えます。設定の「テスト +100歩」でPCでも試せます。

## 公開方法（GitHub Pages）

Settings → Pages → Source を「Deploy from a branch」、Branch を `main` / `(root)` にして保存。
数分後に `https://<ユーザー名>.github.io/takara/` で遊べます。

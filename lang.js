/* 言語の切り替え（日本語・英語・台湾の繁体字中国語・韓国語）。
   ・もとの文はゲームの中の日本語。下の表は [日本語, 英語, 繁体字中国語, 韓国語]
   ・tr('日本語', {n:数}) で今の言語の文になる。{n} などは数や名前に置きかわる。表にない文は日本語のまま出る
   ・ページに最初から書いてある文は、下の applyDom() が起動時に置きかえる（日本語のときは何もしない）
   ・日本語の文を変えたら、この表の 1 つめも同じ文に変える */
(() => {
const SUP = ['ja', 'en', 'zh', 'ko'];
const pick = l => { l = String(l || '').toLowerCase().split(/[-_]/)[0]; return SUP.includes(l) ? l : null };
let saved = null; try { saved = localStorage.getItem('takara-lang') } catch (e) {}
const LANG = pick(saved) || [...(navigator.languages || []), navigator.language].map(pick).find(Boolean) || 'en';
const TAG = { ja: 'ja', en: 'en', zh: 'zh-Hant-TW', ko: 'ko' }[LANG];
const LOC = { ja: 'ja-JP', en: 'en-US', zh: 'zh-TW', ko: 'ko-KR' }[LANG];

const TABLE = [
/* ---- 名前・上のボタン ---- */
['歩いてトレジャー', 'Walk to Treasure', '走路尋寶', '걸어서 보물찾기'],
['音のオン・オフ', 'Sound on/off', '聲音開關', '소리 켜기/끄기'],
['お知らせ', 'News', '最新消息', '공지'],
['設定', 'Settings', '設定', '설정'],
['宝箱 {n}', 'Chests {n}', '寶箱 {n}', '상자 {n}'],
['宝箱 0', 'Chests 0', '寶箱 0', '상자 0'],
['画面の切り替え', 'Switch screens', '切換畫面', '화면 전환'],
['歩数計', 'Steps', '計步', '만보기'],
['図鑑', 'Collection', '圖鑑', '도감'],
['交換', 'Trade', '兌換', '교환'],
/* ---- 歩数計の画面 ---- */
['宝箱を開ける', 'Open Chest', '打開寶箱', '상자 열기'],
['開けて2個もらう', 'Open for 2', '開箱拿 2 個', '열고 2개 받기'],
['万歩計をスタート', 'Start Pedometer', '開始計步', '만보기 시작'],
['「万歩計をスタート」を押して、スマホを持って歩こう。', 'Tap “Start Pedometer” and walk with your phone.', '按下「開始計步」，帶著手機出門走走吧。', '‘만보기 시작’을 누르고 휴대폰을 들고 걸어 보세요.'],
['今日の歩数', 'Steps today', '今日步數', '오늘의 걸음 수'],
['歩', 'steps', '步', '걸음'],
['宝箱とお宝の3D表示（お宝はドラッグで回転）', '3D view of the chest and treasures (drag a treasure to rotate it)', '寶箱與寶物的 3D 畫面（拖曳可旋轉寶物）', '보물상자와 보물의 3D 화면 (드래그하면 보물이 회전)'],
['3D宝物庫を準備中…', 'Preparing the 3D vault…', '3D 寶庫準備中…', '3D 보물창고 준비 중…'],
['3D表示を読み込めませんでした（通信を確認してください）', 'Could not load the 3D view. Please check your connection.', '無法載入 3D 畫面，請檢查網路連線。', '3D 화면을 불러오지 못했습니다. 네트워크를 확인해 주세요.'],
['宝箱', 'Treasure Chest', '寶箱', '보물상자'],
['次の宝箱まで', 'Until the next chest', '距離下一個寶箱', '다음 상자까지'],
['あと <b>500歩</b> で宝箱', '<b>500 steps</b> to the next chest', '再走 <b>500 步</b>就有寶箱', '<b>500걸음</b> 더 걸으면 보물상자'],
['あと <b>{n}歩</b> で宝箱', '<b>{n} steps</b> to the next chest', '再走 <b>{n} 步</b>就有寶箱', '<b>{n}걸음</b> 더 걸으면 보물상자'],
['今日の宝箱は <b>ぜんぶ</b> 受け取りました', 'You have earned <b>every</b> chest for today', '今天的寶箱已<b>全部</b>領取', '오늘의 보물상자를 <b>모두</b> 받았습니다'],
['今日の宝箱 {a} / {b}（1日 10,000歩まで）', 'Today’s chests {a} / {b} (up to 10,000 steps a day)', '今日寶箱 {a} / {b}（每天最多 10,000 步）', '오늘의 상자 {a} / {b} (하루 10,000걸음까지)'],
['今日の歩数・宝箱リセットまで <b id="resetT">--:--:--</b>', 'Steps and chests reset in <b id="resetT">--:--:--</b>', '距離今日步數與寶箱重置 <b id="resetT">--:--:--</b>', '걸음 수·상자 초기화까지 <b id="resetT">--:--:--</b>'],
['宝箱の確率を見る', 'See chest odds', '查看寶箱機率', '상자 확률 보기'],
['宝箱の確率', 'Chest Odds', '寶箱機率', '상자 확률'],
['レア度', 'Rarity', '稀有度', '등급'],
['確率', 'Chance', '機率', '확률'],
['お宝確定の宝箱（銀）', 'Treasure-Guaranteed Chest (Silver)', '保證寶物的寶箱（銀色）', '보물 확정 상자(은색)'],
['お宝ごとの確率は、小数第4位を四捨五入しています。冬の限定お宝は12〜2月だけ出ます。', 'Chances for each treasure are rounded to three decimal places. Winter limited treasures appear only from December to February.', '各寶物的機率四捨五入至小數第 3 位。冬季限定寶物只在 12 月到 2 月出現。', '보물별 확률은 소수점 넷째 자리에서 반올림했습니다. 겨울 한정 보물은 12~2월에만 나옵니다.'],
/* ---- 広告パス ---- */
['広告パス', 'Ad-Free Pass', '免廣告通行證', '광고 제거 패스'],
['購入済み', 'Purchased', '已購買', '구매 완료'],
['広告なしで、宝箱から毎回お宝が <b>2個</b> 出ます。一度買えばずっと使えます。', 'Get <b>2</b> items from every chest with no ads. Buy once, keep it forever.', '不用看廣告，每個寶箱都能開出 <b>2 個</b>。買一次就能一直使用。', '광고 없이 상자마다 <b>2개</b>씩 나옵니다. 한 번 구매하면 계속 사용할 수 있습니다.'],
['広告パスを買う（480円）', 'Buy Ad-Free Pass (¥480)', '購買免廣告通行證（¥480）', '광고 제거 패스 구매 (¥480)'],
['広告パスを買う（{p}）', 'Buy Ad-Free Pass ({p})', '購買免廣告通行證（{p}）', '광고 제거 패스 구매 ({p})'],
['480円', '¥480', '¥480', '¥480'],
['購入を復元', 'Restore Purchase', '恢復購買', '구매 복원'],
['テスト版：実際の支払いはありません。', 'Test version: no real payment is made.', '測試版：不會實際收費。', '테스트 버전: 실제로 결제되지 않습니다.'],
['広告パス（{p}）を購入しますか？\n\n※ これはテスト版です。実際の支払いはありません。', 'Buy the Ad-Free Pass ({p})?\n\nThis is a test version. No real payment is made.', '要購買免廣告通行證（{p}）嗎？\n\n※ 這是測試版，不會實際收費。', '광고 제거 패스({p})를 구매하시겠습니까?\n\n※ 테스트 버전이며 실제로 결제되지 않습니다.'],
['広告パスを復元しました。', 'Your Ad-Free Pass has been restored.', '已恢復免廣告通行證。', '광고 제거 패스를 복원했습니다.'],
['この Apple アカウントで購入した広告パスは見つかりませんでした。', 'No Ad-Free Pass purchase was found for this Apple Account.', '找不到以此 Apple 帳號購買的免廣告通行證。', '이 Apple 계정으로 구매한 광고 제거 패스를 찾을 수 없습니다.'],
['復元できませんでした。通信のよい場所で、もう一度お試しください。', 'Could not restore. Please try again with a better connection.', '無法恢復購買。請在網路良好的地方再試一次。', '복원하지 못했습니다. 네트워크가 원활한 곳에서 다시 시도해 주세요.'],
['購入は承認待ちです。承認されると、広告パスが使えるようになります。', 'Your purchase is awaiting approval. The Ad-Free Pass will be available once it is approved.', '購買正在等待核准。核准後即可使用免廣告通行證。', '구매 승인을 기다리는 중입니다. 승인되면 광고 제거 패스를 사용할 수 있습니다.'],
/* ---- 宝箱を開ける画面・広告 ---- */
['広告を見てお宝を <b>2個</b> もらう', 'Watch an ad, get <b>2</b> items', '看廣告拿 <b>2 個</b>', '광고 보고 <b>2개</b> 받기'],
['そのまま開ける（お宝 1個）', 'Just open it (1 item)', '直接打開（1 個）', '그냥 열기 (1개)'],
['広告パスなら、広告なしでいつも2個', 'Always get 2 with no ads: Ad-Free Pass', '有免廣告通行證，不看廣告也能每次拿 2 個', '광고 제거 패스가 있으면 광고 없이 항상 2개'],
['やめる', 'Cancel', '取消', '취소'],
['広告', 'Ad', '廣告', '광고'],
['ここに動画広告が流れます（テスト表示）', 'A video ad plays here (test display)', '這裡會播放影片廣告（測試畫面）', '여기에 동영상 광고가 재생됩니다 (테스트 화면)'],
['あと <b id="adSec">5</b> 秒', '<b id="adSec">5</b> seconds left', '還有 <b id="adSec">5</b> 秒', '<b id="adSec">5</b>초 남음'],
['閉じて 宝箱へ', 'Close and go to the chest', '關閉並前往寶箱', '닫고 상자로'],
['広告を読み込んでいます…', 'Loading ad…', '正在載入廣告…', '광고를 불러오는 중…'],
['広告を読み込めませんでした。通信のよい場所で、もう一度お試しください。', 'Could not load an ad. Please try again with a better connection.', '無法載入廣告。請在網路良好的地方再試一次。', '광고를 불러오지 못했습니다. 네트워크가 원활한 곳에서 다시 시도해 주세요.'],
['宝箱を開けています…', 'Opening the chest…', '正在打開寶箱…', '상자를 여는 중…'],
['ガラクタを見つけた！', 'You found some junk!', '找到了雜物！', '잡동사니를 찾았다!'],
['レベルアップできます！', 'Ready to level up!', '可以升級了！', '레벨 업할 수 있어요!'],
['お宝が 2 個あります！', 'There are 2 items inside!', '裡面有 2 個！', '2개가 들어 있어요!'],
['1個目を見る', 'See the 1st', '看第 1 個', '첫 번째 보기'],
['もう 1 個お宝があります！', 'There’s one more!', '還有 1 個！', '하나 더 있어요!'],
['もう1個を見る', 'See the other one', '看另一個', '하나 더 보기'],
['閉じる', 'Close', '關閉', '닫기'],
['図鑑で見る', 'View in Collection', '在圖鑑中查看', '도감에서 보기'],
['交換で見る', 'View in Trade', '在兌換中查看', '교환에서 보기'],
/* ---- 宝箱の上の説明 ---- */
['図鑑でじっくり見られます', 'Take a closer look in your Collection', '可在圖鑑中仔細欣賞', '도감에서 자세히 볼 수 있어요'],
['交換で数を見られます', 'See how many you have in Trade', '可在兌換中查看數量', '교환에서 개수를 볼 수 있어요'],
['お宝確定の宝箱 ×{n} があります', 'Guaranteed-treasure chests ×{n}', '有寶物保證寶箱 ×{n}', '보물 확정 상자 ×{n}'],
['好きなタイミングで開けよう（お宝 2個）', 'Open it whenever you like (2 items)', '隨時都能打開（2 個）', '원할 때 열어 보세요 (2개)'],
['宝箱が届いています', 'A chest has arrived', '寶箱送到了', '상자가 도착했어요'],
['歩いて宝箱を集めよう', 'Walk to Earn Chests', '走路收集寶箱', '걸어서 상자를 모으자'],
/* ---- 図鑑 ---- */
['お宝図鑑', 'Treasure Collection', '寶物圖鑑', '보물 도감'],
['お宝を押すと、回してじっくり眺められます。', 'Tap a treasure to turn it around and take a closer look.', '點一下寶物，就能旋轉並仔細欣賞。', '보물을 누르면 돌려 보며 감상할 수 있습니다.'],
['発見 {a} / {b}', 'Found {a} / {b}', '已發現 {a} / {b}', '발견 {a} / {b}'],
[' ・ ', ' · ', ' · ', ' · '],
['限定', 'Limited', '限定', '한정'],
['未発見', 'Not found', '未發現', '미발견'],
['レベルアップできます', 'Can level up', '可以升級', '레벨 업 가능'],
['タップして見る', 'Tap to view', '點擊查看', '눌러서 보기'],
['所持数 ×{n}', 'Owned ×{n}', '持有 ×{n}', '보유 ×{n}'],
['見た目', 'Look', '外觀', '외형'],
['表示するレベル', 'Level to display', '顯示的等級', '표시할 레벨'],
['最大レベル（Lv.3）', 'Max level (Lv.3)', '最高等級（Lv.3）', '최대 레벨 (Lv.3)'],
['Lv.{l}まで あと{k}個（{n}個使って、1個は残る）', '{k} more to Lv.{l} (uses {n}, keeps 1)', '距離 Lv.{l} 還差 {k} 個（使用 {n} 個，保留 1 個）', 'Lv.{l}까지 {k}개 더 ({n}개 사용, 1개는 남음)'],
['Lv.{l}にレベルアップ（{n}個使う）', 'Level up to Lv.{l} (uses {n})', '升級到 Lv.{l}（使用 {n} 個）', 'Lv.{l}로 레벨 업 ({n}개 사용)'],
['前のお宝', 'Previous treasure', '上一個寶物', '이전 보물'],
['次のお宝', 'Next treasure', '下一個寶物', '다음 보물'],
['向きを戻す', 'Reset view', '恢復方向', '방향 초기화'],
['ドラッグで回転', 'Drag to rotate', '拖曳旋轉', '드래그하여 회전'],
/* ---- 交換 ---- */
['ガラクタ', 'Junk', '雜物', '잡동사니'],
['ガラクタ {n} 個', 'Junk {n}', '雜物 {n} 個', '잡동사니 {n}개'],
['宝箱から出たガラクタの数です。', 'Junk you have found in chests.', '從寶箱中開出的雜物數量。', '상자에서 나온 잡동사니의 개수입니다.'],
['今日の交換', 'Today’s Trade', '今日兌換', '오늘의 교환'],
['お宝確定', 'Treasure guaranteed', '保證寶物', '보물 확정'],
['交換する', 'Trade', '兌換', '교환하기'],
['ガラクタ合計 10 個で、お宝が必ず出る宝箱 1 つ。そろっていれば何回でも交換できます。交換の中身は毎日変わります。', 'Trade 10 pieces of junk for a chest that always holds a treasure. Trade as often as you like while you have the set. The set changes every day.', '用共 10 個雜物，兌換 1 個必出寶物的寶箱。只要湊齊就能無限次兌換。所需組合每天更換。', '잡동사니 총 10개로 보물이 반드시 나오는 상자 1개와 교환합니다. 조합이 모이면 몇 번이든 교환할 수 있습니다. 조합은 매일 바뀝니다.'],
['（今だけ、ガラクタが足りなくても交換できます）', ' (For now, you can trade even without enough junk.)', '（限時：雜物不足也能兌換）', ' (지금은 잡동사니가 부족해도 교환할 수 있습니다)'],
/* ---- 設定 ---- */
['音', 'Sound', '聲音', '소리'],
['BGM：オン', 'Music: On', '音樂：開', '배경음악: 켬'],
['BGM：オフ', 'Music: Off', '音樂：關', '배경음악: 끔'],
['効果音：オン', 'Effects: On', '音效：開', '효과음: 켬'],
['効果音：オフ', 'Effects: Off', '音效：關', '효과음: 끔'],
['データの引き継ぎ', 'Transfer Data', '資料轉移', '데이터 이전'],
['機種変更のときに使います。前の端末でパスワード（4 桁の数字）を決めて「引き継ぎコードを発行」し、新しい端末で「引き継ぎコードを入力」にコードとパスワードを入れてください。', 'For moving to a new phone. On the old device, choose a 4-digit passcode and tap “Create Transfer Code”. On the new device, tap “Enter Transfer Code” and type in the code and passcode.', '更換手機時使用。請在舊裝置設定 4 位數密碼並「產生轉移代碼」，再於新裝置的「輸入轉移代碼」填入代碼與密碼。', '기기를 바꿀 때 사용합니다. 이전 기기에서 비밀번호(숫자 4자리)를 정해 ‘이전 코드 발급’을 하고, 새 기기의 ‘이전 코드 입력’에 코드와 비밀번호를 입력하세요.'],
['引き継ぎコードを発行', 'Create Transfer Code', '產生轉移代碼', '이전 코드 발급'],
['パスワード（4 桁の数字）を決めてください', 'Choose a 4-digit passcode', '請設定 4 位數密碼', '비밀번호(숫자 4자리)를 정해 주세요'],
['コードを発行', 'Create Code', '產生代碼', '코드 발급'],
['引き継ぎコード', 'Transfer code', '轉移代碼', '이전 코드'],
['引き継ぎコードの入力', 'Enter transfer code', '輸入轉移代碼', '이전 코드 입력란'],
['パスワード：<b id="tcPwShow"></b>（コードと一緒に控えてください）', 'Passcode: <b id="tcPwShow"></b> (write it down with the code)', '密碼：<b id="tcPwShow"></b>（請與代碼一起記下）', '비밀번호: <b id="tcPwShow"></b> (코드와 함께 적어 두세요)'],
['コードをコピー', 'Copy Code', '複製代碼', '코드 복사'],
['コードとパスワードは他の人に教えないでください。', 'Do not share the code or passcode with anyone.', '請勿將代碼與密碼告訴他人。', '코드와 비밀번호를 다른 사람에게 알려주지 마세요.'],
['引き継ぎコードを入力', 'Enter Transfer Code', '輸入轉移代碼', '이전 코드 입력'],
['パスワード（4 桁の数字）', '4-digit passcode', '4 位數密碼', '비밀번호(숫자 4자리)'],
['引き継ぐ', 'Transfer', '轉移', '이전하기'],
['その他', 'Other', '其他', '기타'],
['遊び方を見る', 'How to Play', '查看玩法', '게임 방법 보기'],
['データをリセット', 'Reset Data', '重置資料', '데이터 초기화'],
['もう一度押すとリセット', 'Tap again to reset', '再按一次即重置', '한 번 더 누르면 초기화'],
['プライバシーポリシー', 'Privacy Policy', '隱私權政策', '개인정보 처리방침'],
['利用規約', 'Terms of Use', '使用條款', '이용약관'],
['歩数はこのページを開いて画面が点いている間だけ数えます（ブラウザの制限）。ポケットに入れる場合は画面ロックをオフに。センサーはHTTPSで公開したページで動きます。', 'Steps are counted only while this page is open and the screen is on (a browser limitation). If you keep the phone in your pocket, turn off auto-lock. The sensor works only on HTTPS pages.', '只有在開啟本頁且螢幕亮著時才會計步（瀏覽器限制）。放進口袋時，請關閉螢幕自動鎖定。感測器僅能在 HTTPS 網頁上使用。', '걸음 수는 이 페이지가 열려 있고 화면이 켜져 있는 동안에만 측정됩니다(브라우저 제한). 주머니에 넣을 때는 화면 자동 잠금을 꺼 주세요. 센서는 HTTPS 페이지에서만 작동합니다.'],
['歩数は iPhone が記録している歩数（ヘルスケアと同じ）から読み取ります。画面を消していても、アプリを閉じていても数えられます。宝箱は届いたその日のうちに開けてください（0 時に消えます）。', 'Steps are read from the step count your iPhone records. They count even when the screen is off or the app is closed. Open chests on the day they arrive (they disappear at midnight).', '步數來自 iPhone 所記錄的步數。即使關閉螢幕或關掉 App 也會計算。寶箱請在送達當天打開（午夜 0 點會消失）。', '걸음 수는 iPhone이 기록한 걸음 수에서 읽어 옵니다. 화면이 꺼져 있거나 앱을 닫아도 측정됩니다. 상자는 도착한 당일에 열어 주세요(자정에 사라집니다).'],
/* ---- 引き継ぎ済みの画面 ---- */
['この端末は引き継ぎ済みです', 'This device’s data has been moved', '此裝置的資料已轉移', '이 기기는 데이터 이전을 마쳤습니다'],
['引き継ぎコードを発行したので、この端末では宝箱を開けたり、歩数を数えたりできません。新しい端末で、コードとパスワードを入れてください。', 'A transfer code was created, so this device can no longer open chests or count steps. Enter the code and passcode on your new device.', '由於已產生轉移代碼，此裝置無法再打開寶箱或計步。請在新裝置輸入代碼與密碼。', '이전 코드를 발급했으므로 이 기기에서는 상자를 열거나 걸음 수를 측정할 수 없습니다. 새 기기에서 코드와 비밀번호를 입력해 주세요.'],
['パスワード：<b id="outPw"></b>', 'Passcode: <b id="outPw"></b>', '密碼：<b id="outPw"></b>', '비밀번호: <b id="outPw"></b>'],
['新しい端末でまだ使っていなければ', 'If you haven’t used the code yet', '若尚未在新裝置使用代碼', '새 기기에서 아직 사용하지 않았다면'],
['発行を取り消して、この端末で続ける', 'Cancel the code and keep playing here', '取消代碼，繼續使用此裝置', '발급을 취소하고 이 기기에서 계속하기'],
['別の引き継ぎコードを入力する', 'Enter a different transfer code', '輸入其他轉移代碼', '다른 이전 코드 입력'],
['コードかパスワードが違います。', 'The code or passcode is incorrect.', '代碼或密碼錯誤。', '코드 또는 비밀번호가 올바르지 않습니다.'],
['この端末で発行したコードは使えません。', 'A code created on this device can’t be used here.', '無法使用在此裝置產生的代碼。', '이 기기에서 발급한 코드는 사용할 수 없습니다.'],
['このコードはもう使いました。', 'This code has already been used.', '此代碼已使用過。', '이미 사용한 코드입니다.'],
['パスワードは 4 桁の数字にしてください。', 'The passcode must be 4 digits.', '密碼請使用 4 位數字。', '비밀번호는 숫자 4자리로 정해 주세요.'],
['発行すると、この端末では遊べなくなります（新しい端末で使う前なら取り消せます）。よければもう一度「コードを発行」を押してください。', 'Creating a code stops play on this device (you can cancel it until it is used on the new device). Tap “Create Code” again to continue.', '產生代碼後，將無法在此裝置繼續遊玩（在新裝置使用前可以取消）。確定的話，請再按一次「產生代碼」。', '코드를 발급하면 이 기기에서는 플레이할 수 없습니다(새 기기에서 사용하기 전이라면 취소 가능). 계속하려면 ‘코드 발급’을 한 번 더 눌러 주세요.'],
['コードを作れませんでした。', 'Could not create a code.', '無法產生代碼。', '코드를 만들지 못했습니다.'],
['コピーしました。', 'Copied.', '已複製。', '복사했습니다.'],
['新しい端末でもう使ったコードなら、取り消さないでください。取り消すときは、もう一度押してください。', 'Don’t cancel if the code was already used on the new device. To cancel, tap again.', '若代碼已在新裝置使用，請勿取消。確定要取消時，請再按一次。', '새 기기에서 이미 사용한 코드라면 취소하지 마세요. 취소하려면 한 번 더 눌러 주세요.'],
['コードを入力してください。', 'Please enter the code.', '請輸入代碼。', '코드를 입력해 주세요.'],
['パスワード（4 桁の数字）を入力してください。', 'Please enter the 4-digit passcode.', '請輸入 4 位數密碼。', '비밀번호(숫자 4자리)를 입력해 주세요.'],
['この端末のデータは、コードの中身に置きかわります。よければもう一度「引き継ぐ」を押してください。', 'The data on this device will be replaced. Tap “Transfer” again to continue.', '此裝置的資料將被代碼內容取代。確定的話，請再按一次「轉移」。', '이 기기의 데이터가 코드의 내용으로 바뀝니다. 계속하려면 ‘이전하기’를 한 번 더 눌러 주세요.'],
['引き継ぎました。', 'Transfer complete.', '轉移完成。', '이전을 완료했습니다.'],
['引き継げませんでした。', 'Transfer failed.', '轉移失敗。', '이전하지 못했습니다.'],
/* ---- 歩数の状態 ---- */
['一時停止中', 'Paused', '已暫停', '일시 정지 중'],
['センサーはHTTPSで開いたページでのみ使えます。', 'The sensor works only on HTTPS pages.', '感測器僅能在 HTTPS 網頁上使用。', '센서는 HTTPS 페이지에서만 사용할 수 있습니다.'],
['この端末・ブラウザは加速度センサーに対応していません。', 'This device or browser does not support the motion sensor.', '此裝置或瀏覽器不支援加速度感測器。', '이 기기 또는 브라우저는 가속도 센서를 지원하지 않습니다.'],
['センサーの使用が許可されませんでした。', 'Permission to use the sensor was denied.', '未允許使用感測器。', '센서 사용이 허용되지 않았습니다.'],
['センサーの許可を求められませんでした。もう一度押してください。', 'Could not ask for sensor permission. Please tap again.', '無法要求感測器權限，請再按一次。', '센서 권한을 요청하지 못했습니다. 다시 눌러 주세요.'],
['計測中（タップで停止）', 'Counting (tap to stop)', '計步中（點擊停止）', '측정 중 (눌러서 정지)'],
['計測中：スマホを持って歩こう', 'Counting: walk with your phone', '計步中：帶著手機走走吧', '측정 중: 휴대폰을 들고 걸어 보세요'],
['センサーの値が届いていません。この表示環境では使えない可能性があります。', 'No sensor data is coming in. It may not work in this environment.', '沒有收到感測器數值，此環境可能無法使用。', '센서 값이 들어오지 않습니다. 이 환경에서는 사용할 수 없을 수 있습니다.'],
['歩数の読み取りが許可されていません。iPhoneの「設定」→「プライバシーとセキュリティ」→「モーションとフィットネス」で「歩いてトレジャー」をオンにしてください。', 'Reading steps is not allowed. On your iPhone, go to Settings → Privacy & Security → Motion & Fitness and turn on Walk to Treasure.', '尚未允許讀取步數。請在 iPhone 的「設定」→「隱私權與安全性」→「動作與健身」開啟「走路尋寶」。', '걸음 수 읽기가 허용되지 않았습니다. iPhone의 ‘설정’ → ‘개인정보 보호 및 보안’ → ‘동작 및 피트니스’에서 ‘걸어서 보물찾기’를 켜 주세요.'],
['この端末では歩数を記録できません。', 'This device cannot record steps.', '此裝置無法記錄步數。', '이 기기에서는 걸음 수를 기록할 수 없습니다.'],
['iPhoneの歩数記録から自動で数えています（画面を消していてもOK）', 'Counting from your iPhone’s step record (works with the screen off)', '正自動讀取 iPhone 的步數記錄（關閉螢幕也沒問題）', 'iPhone의 걸음 기록에서 자동으로 측정 중 (화면이 꺼져 있어도 OK)'],
['歩数を読み込めませんでした。しばらくしてから開き直してください。', 'Could not read your steps. Please reopen the app in a little while.', '無法讀取步數，請稍後重新開啟。', '걸음 수를 불러오지 못했습니다. 잠시 후 다시 열어 주세요.'],
['歩数を読み込んでいます…', 'Reading your steps…', '正在讀取步數…', '걸음 수를 불러오는 중…'],
/* ---- お知らせ ---- */
['冬の限定お宝', 'Winter Limited Treasures', '冬季限定寶物', '겨울 한정 보물'],
['期間：毎年 12月1日 〜 2月末日', 'Every year, December 1 to the end of February', '期間：每年 12 月 1 日至 2 月底', '기간: 매년 12월 1일 ~ 2월 말일'],
['この期間だけ、宝箱から冬の限定お宝が出ます。', 'Winter limited treasures appear in chests only during this period.', '只有在這段期間，寶箱才會開出冬季限定寶物。', '이 기간에만 상자에서 겨울 한정 보물이 나옵니다.'],
['{a}（{b}）', '{a} ({b})', '{a}（{b}）', '{a} ({b})'],
['3月1日からは宝箱から出なくなります。手に入れたお宝は、そのまま図鑑に残ります。', 'They stop appearing on March 1. Treasures you have found stay in your Collection.', '3 月 1 日起將不再從寶箱出現。已取得的寶物會保留在圖鑑中。', '3월 1일부터는 상자에서 나오지 않습니다. 이미 얻은 보물은 도감에 그대로 남습니다.'],
['いま手に入ります', 'Available now', '現在可取得', '지금 얻을 수 있어요'],
['いまは手に入りません（次は12月から）', 'Not available now (returns in December)', '目前無法取得（下次為 12 月起）', '지금은 얻을 수 없어요 (12월부터 다시 등장)'],
/* ---- 遊び方 ---- */
['歩くと<b>宝箱</b>が届きます。500歩・1,000歩…と進むごとに1つずつ、<b>1日8個</b>（10,000歩）まで。歩数は毎日0時にリセットされます。届いた宝箱は<b>その日のうち</b>に開けよう（0時に消えます）。', 'Walking earns you <b>chests</b>: one at 500 steps, 1,000 steps and so on, up to <b>8 a day</b> (10,000 steps). Steps reset at midnight. Open your chests <b>the same day</b>, because they disappear at midnight.', '走路就能獲得<b>寶箱</b>。走到 500 步、1,000 步……時各得 1 個，<b>每天最多 8 個</b>（10,000 步）。步數於每天午夜 0 點重置。寶箱請在<b>當天</b>打開（0 點會消失）。', '걸으면 <b>보물상자</b>가 도착합니다. 500걸음, 1,000걸음…마다 1개씩, <b>하루 8개</b>(10,000걸음)까지. 걸음 수는 매일 자정에 초기화됩니다. 받은 상자는 <b>그날 안에</b> 열어 주세요(자정에 사라집니다).'],
['<small>最初に、iPhone の歩数を読み取る許可をお願いします。</small>', '<small>First, please allow the app to read your iPhone’s steps.</small>', '<small>首先，請允許讀取 iPhone 的步數。</small>', '<small>먼저 iPhone의 걸음 수를 읽을 수 있도록 허용해 주세요.</small>'],
['<small>ブラウザ版は「万歩計をスタート」を押して、画面を点けたままスマホを持って歩きます。</small>', '<small>In the browser version, tap “Start Pedometer” and walk with your phone while the screen stays on.</small>', '<small>瀏覽器版請按下「開始計步」，並在螢幕亮著的狀態下帶著手機走路。</small>', '<small>브라우저 버전은 ‘만보기 시작’을 누르고 화면을 켠 채 휴대폰을 들고 걸어 주세요.</small>'],
['宝箱を開けてお宝を手に入れる', 'Open Chests, Find Treasure', '打開寶箱，獲得寶物', '상자를 열어 보물을 얻자'],
['「宝箱を開ける」を押すと、3Dのお宝が出てきます。レア度は <b>R・SR・UR</b> の3つ。広告を見ると、お宝を<b>2個</b>もらえます。<small>冬（12〜2月）だけの限定のお宝もあります。</small>', 'Tap “Open Chest” and a 3D treasure appears. There are three rarities: <b>R, SR and UR</b>. Watch an ad to get <b>2</b> items.<small>Some treasures appear only in winter (December to February).</small>', '按下「打開寶箱」，就會出現 3D 寶物。稀有度分為 <b>R、SR、UR</b> 三種。觀看廣告可獲得 <b>2 個</b>。<small>也有只在冬季（12 月至 2 月）出現的限定寶物。</small>', '‘상자 열기’를 누르면 3D 보물이 나옵니다. 등급은 <b>R·SR·UR</b> 세 가지. 광고를 보면 <b>2개</b>를 받을 수 있습니다.<small>겨울(12~2월)에만 나오는 한정 보물도 있습니다.</small>'],
['図鑑に集めて、レベルアップ', 'Collect and Level Up', '收集圖鑑，提升等級', '도감에 모아 레벨 업'],
['手に入れたお宝は<b>図鑑</b>に並び、回してじっくり眺められます。同じお宝を集めて使うと<b>レベル</b>が上がり、きらめく光がつきます。', 'Your treasures line up in the <b>Collection</b>, where you can turn them and take a closer look. Collect copies of the same treasure and use them to raise its <b>level</b> and make it sparkle.', '獲得的寶物會陳列在<b>圖鑑</b>中，可以旋轉並仔細欣賞。收集並使用相同的寶物，就能提升<b>等級</b>，讓它閃耀光芒。', '얻은 보물은 <b>도감</b>에 진열되며 돌려 보며 감상할 수 있습니다. 같은 보물을 모아 사용하면 <b>레벨</b>이 오르고 반짝이는 빛이 더해집니다.'],
['ガラクタは交換で宝箱に', 'Trade Junk for Chests', '用雜物兌換寶箱', '잡동사니는 상자로 교환'],
['宝箱からは<b>ガラクタ</b>も出ます。「交換」で、その日の組み合わせのガラクタ<b>10個</b>を宝箱1つと交換できます。<small>さあ、歩いてお宝を集めましょう！</small>', 'Chests can also hold <b>junk</b>. In “Trade”, swap the day’s set of <b>10</b> pieces of junk for one chest.<small>Now, let’s walk and find some treasure!</small>', '寶箱也會開出<b>雜物</b>。在「兌換」中，可用當天指定組合的 <b>10 個</b>雜物兌換 1 個寶箱。<small>來吧，一起走路收集寶物！</small>', '상자에서는 <b>잡동사니</b>도 나옵니다. ‘교환’에서 그날의 조합에 맞는 잡동사니 <b>10개</b>를 상자 1개와 교환할 수 있습니다.<small>자, 걸어서 보물을 모아 봐요!</small>'],
['はじめる', 'Start', '開始', '시작하기'],
['次へ', 'Next', '下一步', '다음'],
['とばす', 'Skip', '略過', '건너뛰기'],
/* ---- お宝（名前と説明） ---- */
['黄金の魔法ランプ', 'Golden Magic Lamp', '黃金神燈', '황금 마법 램프'],
['こすると願いが叶う…かもしれない、古代の黄金ランプ。', 'An ancient golden lamp. Rub it and your wish may come true… perhaps.', '古代的黃金神燈，摩擦它，願望也許……就會實現。', '문지르면 소원이 이루어질…지도 모르는 고대의 황금 램프.'],
['真鍮の望遠鏡', 'Brass Telescope', '黃銅望遠鏡', '황동 망원경'],
['海の向こうの宝島まで見通せるという、航海士の望遠鏡。', 'A navigator’s telescope, said to see all the way to treasure islands across the sea.', '航海士的望遠鏡，據說能一眼望見大海彼端的寶島。', '바다 건너 보물섬까지 내다볼 수 있다는 항해사의 망원경.'],
['蒼玉の聖杯', 'Sapphire Chalice', '藍寶石聖杯', '사파이어 성배'],
['蒼玉をちりばめた聖杯。注いだ水は星の味がするという。', 'A chalice studded with sapphires. Water poured into it is said to taste of stars.', '鑲滿藍寶石的聖杯。據說倒入其中的水，有著星星的味道。', '사파이어를 촘촘히 박은 성배. 따른 물에서는 별의 맛이 난다고 한다.'],
['時の砂時計', 'Hourglass of Time', '時之沙漏', '시간의 모래시계'],
['砂が落ちきるまで、時の流れがほんの少しゆっくりになる砂時計。', 'Until the last grain falls, time flows just a little more slowly.', '在沙子落盡之前，時間會流逝得稍微慢一點的沙漏。', '모래가 다 떨어질 때까지 시간이 아주 조금 느리게 흐르는 모래시계.'],
['蒼玉の魔導書', 'Sapphire Grimoire', '藍寶石魔導書', '사파이어 마도서'],
['表紙に蒼玉をはめた古い魔導書。ページをめくると星図が浮かび上がる。', 'An old spellbook with a sapphire set in its cover. Turn the pages and star charts rise into view.', '封面鑲著藍寶石的古老魔導書。翻開書頁，便會浮現星圖。', '표지에 사파이어가 박힌 오래된 마도서. 책장을 넘기면 별자리 지도가 떠오른다.'],
['紅玉の王冠', 'Ruby Crown', '紅寶石王冠', '루비 왕관'],
['正面に大粒の蒼玉、まわりを紅玉と真珠で飾った王の冠。歴代の王だけがかぶることを許された。', 'A royal crown with a great sapphire at the front, ringed by rubies and pearls. Only kings were ever allowed to wear it.', '正面鑲有碩大藍寶石，四周飾以紅寶石與珍珠的王冠。只有歷代君王才能佩戴。', '정면에 큼직한 사파이어, 둘레에 루비와 진주를 장식한 왕관. 역대 왕만이 쓸 수 있었다.'],
['蒼天のダイヤモンド', 'Azure Sky Diamond', '蒼天鑽石', '창천의 다이아몬드'],
['空の青を閉じ込めた大粒のダイヤモンド。宝物庫でいちばん稀なお宝。', 'A great diamond holding the blue of the sky. The rarest treasure in the vault.', '封存了天空之藍的巨大鑽石，是寶庫中最稀有的寶物。', '하늘의 푸른빛을 가둔 큼직한 다이아몬드. 보물창고에서 가장 희귀한 보물.'],
['紅炎のダイヤモンド', 'Crimson Flame Diamond', '紅炎鑽石', '홍염의 다이아몬드'],
['夕焼けの炎を閉じ込めた大粒のダイヤモンド。蒼天のダイヤと対になる幻の宝石。', 'A great diamond holding the fire of sunset. The legendary twin of the Azure Sky Diamond.', '封存了晚霞烈焰的巨大鑽石，是與蒼天鑽石成對的夢幻寶石。', '노을의 불꽃을 가둔 큼직한 다이아몬드. 창천의 다이아몬드와 짝을 이루는 환상의 보석.'],
['黄金の鍵', 'Golden Key', '黃金鑰匙', '황금 열쇠'],
['蒼玉をはめた黄金の鍵。どこかの宝物庫の扉を開けるらしい。', 'A golden key set with a sapphire. It is said to open a vault somewhere.', '鑲著藍寶石的黃金鑰匙，似乎能打開某座寶庫的大門。', '사파이어를 박은 황금 열쇠. 어딘가의 보물창고 문을 연다고 한다.'],
['白銀の鍵', 'Silver Key', '白銀鑰匙', '백은 열쇠'],
['紅玉をはめた白銀の鍵。月夜にだけ開く扉の鍵だという。', 'A silver key set with a ruby. It fits a door that opens only on moonlit nights.', '鑲著紅寶石的白銀鑰匙，據說屬於一扇只在月夜開啟的門。', '루비를 박은 은빛 열쇠. 달밤에만 열리는 문의 열쇠라고 한다.'],
['舵輪の鍵', 'Ship’s Wheel Key', '舵輪鑰匙', '조타륜 열쇠'],
['船の舵輪をかたどった鍵。沈んだ海賊船の船長室を開ける。', 'A key shaped like a ship’s wheel. It opens the captain’s cabin of a sunken pirate ship.', '舵輪造型的鑰匙，能打開沉沒海盜船的船長室。', '배의 조타륜을 본뜬 열쇠. 가라앉은 해적선의 선장실을 연다.'],
['菱紋の鍵', 'Diamond-Crest Key', '菱紋鑰匙', '마름모 문양 열쇠'],
['菱形の持ち手に蒼玉をはめた銀の鍵。古い城の隠し部屋の鍵。', 'A silver key with a sapphire in its diamond-shaped bow. It opens a hidden room in an old castle.', '菱形握柄鑲著藍寶石的銀鑰匙，屬於古堡的密室。', '마름모꼴 손잡이에 사파이어를 박은 은 열쇠. 오래된 성의 비밀 방 열쇠.'],
['海賊船長の帽子', 'Pirate Captain’s Hat', '海盜船長帽', '해적 선장의 모자'],
['ドクロの紋章と赤い羽根をあしらった三角帽。七つの海を荒らした船長の愛用品。', 'A tricorn with a skull crest and a red feather, favored by a captain who terrorized the seven seas.', '飾有骷髏徽章與紅色羽毛的三角帽，是橫行七海的船長的愛用品。', '해골 문장과 붉은 깃털로 꾸민 삼각모. 일곱 바다를 누빈 선장의 애용품.'],
['青花の壺', 'Blue-and-White Vase', '青花瓷瓶', '청화 항아리'],
['白磁に藍色の草花を描いた壺。遠い国の王宮から船で運ばれてきた。', 'White porcelain painted with indigo flowers, brought by ship from the palace of a distant land.', '白瓷上繪有靛藍花草的瓷瓶，從遙遠國度的王宮乘船而來。', '백자에 쪽빛 풀꽃을 그린 항아리. 먼 나라의 왕궁에서 배로 실려 왔다.'],
['宝の地図', 'Treasure Map', '藏寶圖', '보물 지도'],
['古びた羊皮紙に描かれた島の地図。赤いバツ印の下に、まだ見ぬお宝が眠る。', 'A map of an island on worn parchment. Beneath the red X sleeps a treasure no one has seen.', '畫在老舊羊皮紙上的島嶼地圖。紅色叉號之下，沉睡著未知的寶物。', '낡은 양피지에 그려진 섬의 지도. 붉은 X 표시 아래 아직 보지 못한 보물이 잠들어 있다.'],
['銀の延べ棒', 'Silver Ingot', '銀錠', '은괴'],
['交差した道具の刻印が押された、ずっしり重い銀の延べ棒。', 'A heavy bar of silver stamped with crossed tools.', '刻有交叉工具印記，沉甸甸的銀錠。', '교차한 도구의 각인이 찍힌 묵직한 은괴.'],
['翠の秘薬', 'Emerald Elixir', '翠綠祕藥', '비취빛 비약'],
['光る粒が舞う緑の薬。ひと口飲めば一晩中歩いても疲れないという。', 'A green potion with drifting motes of light. One sip, they say, and you can walk all night without tiring.', '光點飛舞的綠色藥水。據說喝上一口，走一整晚也不會累。', '빛나는 알갱이가 떠다니는 초록빛 약. 한 모금 마시면 밤새 걸어도 지치지 않는다고 한다.'],
['聖夜の贈り物', 'Holy Night Gift', '聖夜禮物', '성야의 선물'],
['金の雪模様の包みに赤いリボン。開けるたびに中身が変わるという不思議な贈り物。', 'Golden snowflake wrapping and a red ribbon. A curious gift whose contents change each time it is opened.', '金色雪花包裝配上紅色緞帶。據說每次打開，內容物都不一樣的神奇禮物。', '금빛 눈꽃 무늬 포장에 빨간 리본. 열 때마다 내용물이 바뀐다는 신비한 선물.'],
['聖夜の金の鐘', 'Holy Night Golden Bell', '聖夜金鐘', '성야의 황금 종'],
['赤いリボンとヒイラギで飾った金の鐘。鳴らすと遠くの家まで祝福が届く。', 'A golden bell trimmed with red ribbon and holly. Its ring carries blessings to homes far away.', '以紅色緞帶與冬青裝飾的金鐘。鐘聲響起，祝福便會傳到遠方的家家戶戶。', '빨간 리본과 호랑가시나무로 장식한 황금 종. 울리면 먼 집까지 축복이 전해진다.'],
['王冠の金貨', 'Crown Gold Coin', '王冠金幣', '왕관 금화'],
['月桂樹に囲まれた王冠を刻んだ金貨。王家の祝いの日にだけ鋳造された記念の一枚。', 'A gold coin with a crown ringed by laurel, minted only on days of royal celebration.', '刻有月桂環繞王冠的金幣，只在王室慶典之日鑄造的紀念幣。', '월계수에 둘러싸인 왕관을 새긴 금화. 왕가의 경축일에만 주조된 기념주화.'],
['羅針の銀貨', 'Compass Silver Coin', '羅盤銀幣', '나침반 은화'],
['八方位の羅針を刻んだ銀貨。持ち主を次のお宝の在りかへ導くという。', 'A silver coin with an eight-point compass, said to guide its owner to the next treasure.', '刻有八方位羅盤的銀幣，據說會引導主人前往下一個寶物的所在。', '여덟 방위의 나침반을 새긴 은화. 주인을 다음 보물이 있는 곳으로 이끈다고 한다.'],
['双剣の金貨', 'Twin Swords Gold Coin', '雙劍金幣', '쌍검 금화'],
['交差した二本の剣と月桂樹を刻んだ金貨。勇者の誓いの証として贈られた。', 'A gold coin with two crossed swords and laurel, given as proof of a hero’s oath.', '刻有交叉雙劍與月桂的金幣，作為勇者誓言的證明而贈予。', '교차한 두 자루의 검과 월계수를 새긴 금화. 용사의 맹세의 증표로 주어졌다.'],
['肉球の銀貨', 'Paw Print Silver Coin', '肉球銀幣', '발바닥 은화'],
['まるい肉球を刻んだ銀貨。旅の途中で出会った猫が、そっと置いていったという。', 'A silver coin with a round paw print, quietly left behind by a cat met on the road.', '刻有圓圓肉球的銀幣，據說是旅途中遇見的貓咪悄悄留下的。', '동그란 발바닥을 새긴 은화. 여행길에 만난 고양이가 살며시 두고 갔다고 한다.'],
['紅いハートのペンダント', 'Crimson Heart Pendant', '紅心吊墜', '붉은 하트 펜던트'],
['炎のような金の縁にハートの紅玉。大切な人を想う心を映すといわれる。', 'A heart-shaped ruby in a flame-like gold setting, said to reflect your feelings for someone dear.', '火焰般的金邊襯著心形紅寶石，據說能映照出思念重要之人的心意。', '불꽃 같은 금테 속 하트 모양 루비. 소중한 사람을 생각하는 마음을 비춘다고 한다.'],
['王家の剣', 'Royal Sword', '王家之劍', '왕가의 검'],
['紅の筋が走る白銀の刃に、蒼玉をはめた金の鍔。王家に代々伝わり、刃は淡い光をまとう。', 'A silver blade with a crimson line and a gold guard set with a sapphire. Passed down through the royal family, it glows faintly.', '白銀劍刃上貫穿一道紅紋，金色護手鑲著藍寶石。王室代代相傳，劍刃散發著淡淡光芒。', '붉은 줄기가 흐르는 은빛 칼날에 사파이어를 박은 금빛 가드. 왕가에 대대로 전해지며 칼날은 은은한 빛을 두른다.'],
['宵闇の剣', 'Twilight Sword', '宵闇之劍', '어스름의 검'],
['夜色の刃に紫の光が走る。鎌のように反った鍔が闇を払う。', 'Violet light runs along a night-dark blade. Its scythe-like guard sweeps the darkness away.', '夜色劍刃上流轉著紫光，如鐮刀般彎曲的護手能斬開黑暗。', '밤빛 칼날에 보랏빛이 흐른다. 낫처럼 휜 가드가 어둠을 걷어 낸다.'],
['翠玉の指輪', 'Emerald Ring', '祖母綠戒指', '에메랄드 반지'],
['大粒の翠玉を、なめらかな金の台がしっかりと包む指輪。王家に伝わる秘宝。', 'A large emerald held firmly in smooth gold. A secret heirloom of the royal family.', '光滑的金色戒台穩穩包覆碩大的祖母綠，是王室相傳的祕寶。', '큼직한 에메랄드를 매끄러운 금 받침이 단단히 감싼 반지. 왕가에 전해지는 비보.'],
['ふわふわの雪玉', 'Fluffy Snowball', '鬆軟雪球', '폭신폭신 눈덩이'],
['初雪をぎゅっと丸めた雪玉。不思議と、手に持っても溶けない。', 'The first snow of the year, packed into a ball. Strangely, it never melts in your hand.', '用初雪捏成的雪球。不可思議的是，拿在手上也不會融化。', '첫눈을 꼭꼭 뭉친 눈덩이. 신기하게도 손에 들고 있어도 녹지 않는다.'],
['幸運のだるま', 'Lucky Daruma', '幸運達摩', '행운의 다루마'],
['王冠をかぶった金と赤のだるま。にらみをきかせた大きな目で、福を呼びこむ。', 'A gold-and-red daruma doll wearing a crown. Its big glaring eyes call in good fortune.', '戴著王冠的金紅達摩，用炯炯有神的大眼招來福氣。', '왕관을 쓴 금빛과 붉은빛의 다루마. 부리부리한 큰 눈으로 복을 불러들인다.'],
['クマのぬいぐるみ', 'Teddy Bear', '泰迪熊', '곰 인형'],
['ちょっと色あせた茶色のクマ。赤い蝶ネクタイがお気に入り。', 'A slightly faded brown bear. It loves its red bow tie.', '有點褪色的棕熊，最喜歡自己的紅色領結。', '조금 빛바랜 갈색 곰. 빨간 나비넥타이를 좋아한다.'],
['おもちゃの車', 'Toy Car', '玩具車', '장난감 자동차'],
['ころころ走る赤いミニカー。どこかの子どもの忘れ物。', 'A little red car that rolls right along. Some child must have left it behind.', '骨碌碌跑動的紅色小車，不知是哪個孩子遺落的。', '데굴데굴 달리는 빨간 미니카. 어느 아이가 두고 간 물건.'],
['ゴムのアヒル', 'Rubber Duck', '橡皮鴨', '고무 오리'],
['お風呂に浮かべる黄色いアヒル。押すとプーと鳴る。', 'A yellow duck for the bath. Squeeze it and it squeaks.', '泡澡時漂在水面的黃色小鴨，一捏就會嗶嗶叫。', '욕조에 띄우는 노란 오리. 누르면 삑 소리가 난다.'],
];

const COL = SUP.indexOf(LANG), D = new Map(TABLE.map(r => [r[0], r[COL]]));
const tr = (s, v) => { let o = COL ? D.get(s) : s; if (o == null) { (window.__trMiss = window.__trMiss || new Set()).add(s); o = s }
  return v ? o.replace(/\{(\w+)\}/g, (m, k) => k in v ? v[k] : m) : o };
Object.assign(window, { tr, LANG, LOC, __trTable: TABLE });
if (!COL) return;

/* ---- ページに最初から書いてある文 ---- */
const DOC = { en: '-en', zh: '-zh', ko: '-ko' }[LANG];
function applyDom(el) {
  for (const a of ['aria-label', 'placeholder']) { const v = el.getAttribute(a); if (v && D.has(v)) el.setAttribute(a, D.get(v)) }
  const h = el.innerHTML.trim(); if (D.has(h)) { el.innerHTML = D.get(h); return }
  for (const n of [...el.childNodes]) {
    if (n.nodeType === 1) { if (!/^(SCRIPT|STYLE|SVG)$/i.test(n.tagName) && n.id !== 'langSel') applyDom(n) }
    else if (n.nodeType === 3) { const t = n.data.trim(); if (t && D.has(t)) n.data = n.data.replace(t, D.get(t)) } } }
document.documentElement.lang = TAG;
document.title = tr('歩いてトレジャー');
const mt = document.querySelector('meta[name="apple-mobile-web-app-title"]'); if (mt) mt.content = document.title;
const mf = document.querySelector('link[rel="manifest"]'); if (mf) mf.href = 'manifest' + DOC + '.webmanifest';
applyDom(document.body);
/* 「広告を見て…」のように、記号のあとの文と太字が混ざるボタン */
const ad = document.getElementById('chAd'); if (ad) { const i = ad.querySelector('.ico'); i.remove(); const h = ad.innerHTML.trim(); if (D.has(h)) ad.innerHTML = D.get(h); ad.prepend(i) }
for (const a of document.querySelectorAll('.legal a')) a.setAttribute('href', a.getAttribute('href').replace('.html', DOC + '.html'));
/* 書体：日本語の書体にない字があるので、中国語と韓国語はその言語の書体にする */
const F = { zh: ['Noto Serif TC', 'Noto Sans TC'], ko: ['Noto Serif KR', 'Noto Sans KR'] }[LANG];
if (F) {
  const l = document.createElement('link'); l.rel = 'stylesheet';
  l.href = 'https://fonts.googleapis.com/css2?family=' + F[0].replace(/ /g, '+') + ':wght@700&family=' + F[1].replace(/ /g, '+') + ':wght@400;700&display=swap'; document.head.append(l);
  for (const s of document.querySelectorAll('style')) s.textContent = s.textContent.replaceAll('Zen Old Mincho', F[0]).replaceAll('Zen Kaku Gothic New', F[1]) }
const st = document.createElement('style');
st.textContent = (LANG === 'ko' ? 'body{word-break:keep-all;overflow-wrap:anywhere}' : '') + (LANG === 'en' ? 'h1{font-size:clamp(14px,4.4vw,34px);letter-spacing:0}.card .nm{overflow-wrap:anywhere;hyphens:auto}' : '');
document.head.append(st);
})();

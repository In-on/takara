# プライバシーポリシー・利用規約・サポートの英語・繁体字中国語・韓国語版（privacy-en.html など）と、
# 各言語の manifest を作る。見た目（style）は日本語版の *.html から取る。
# 日本語版の内容を変えたら、下の訳も直して実行する：python -X utf8 scripts/build-docs.py
import re, json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
MAIL = 'qrsummoner@gmail.com'
NAME = {'en': 'Walk to Treasure', 'zh': '走路尋寶', 'ko': '걸어서 보물찾기'}
TAG = {'en': 'en', 'zh': 'zh-Hant-TW', 'ko': 'ko'}
HL = {'en': 'en', 'zh': 'zh-TW', 'ko': 'ko'}
FONT = {'en': 'system-ui,-apple-system,"Segoe UI",sans-serif', 'zh': '"PingFang TC","Noto Sans TC",system-ui,sans-serif', 'ko': '"Apple SD Gothic Neo","Noto Sans KR",system-ui,sans-serif'}
TITLE = {'privacy': {'en': 'Privacy Policy', 'zh': '隱私權政策', 'ko': '개인정보 처리방침'},
         'terms': {'en': 'Terms of Use', 'zh': '使用條款', 'ko': '이용약관'},
         'support': {'en': 'Support', 'zh': '支援', 'ko': '고객 지원'}}
BACK = {'en': '← Back to the game', 'zh': '← 返回遊戲', 'ko': '← 게임으로 돌아가기'}
DATE = {'en': 'Established: December 13, 2026 / Revised: December 14, 2026', 'zh': '制定日：2026 年 12 月 13 日　修訂日：2026 年 12 月 14 日', 'ko': '제정일: 2026년 12월 13일 / 개정일: 2026년 12월 14일'}
NOTE = {'en': 'This is a translation. If it differs from the Japanese version, the <a href="{p}.html">Japanese version</a> prevails, except where the law of your country requires otherwise.',
        'zh': '本頁為譯文。若與日文版有出入，除您所在國家或地區的法律另有規定外，以<a href="{p}.html">日文版</a>為準。',
        'ko': '이 페이지는 번역본입니다. 일본어판과 차이가 있는 경우, 거주 국가의 법률에서 달리 정하지 않는 한 <a href="{p}.html">일본어판</a>이 우선합니다.'}

def H(t): return f'<h2>{t}</h2>'
def Q(t): return f'<h3>{t}</h3>'
def P(*t): return '\n'.join(f'<p>{x}</p>' for x in t)
def UL(*t): return '<ul>\n' + '\n'.join(f'<li>{x}</li>' for x in t) + '\n</ul>'
def OL(*t): return '<ol>\n' + '\n'.join(f'<li>{x}</li>' for x in t) + '\n</ol>'
def TB(head, *rows):
    return '<table>\n<tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr>\n' + '\n'.join(
        '<tr>' + ''.join(f'<td data-l="{h}">{c}</td>' for h, c in zip(head, r)) + '</tr>' for r in rows) + '\n</table>'
M = f'<a href="mailto:{MAIL}">{MAIL}</a>'
def G(l, a, b): return (f'<a href="https://policies.google.com/technologies/partner-sites?hl={HL[l]}">{a}</a>', f'<a href="https://policies.google.com/privacy?hl={HL[l]}">{b}</a>')

DOC = {}
# ---------------------------------------------------------------- プライバシーポリシー
g = G('en', 'How Google uses information from sites or apps that use its services', 'Google Privacy Policy')
DOC['privacy', 'en'] = [
P('“歩いてトレジャー運営” (the “Operator”), which runs “Walk to Treasure” (歩いてトレジャー, the “Game”), handles information about the people who play it (“you”) as described below. The Game has a version played in a browser (the “Browser Version”) and an iPhone app (the “App Version”).'),
H('1. Information the Operator does not collect'), P('The Game has no accounts or sign-in. The Operator does not collect your name, email address, phone number, address or location. Your step counts and play records are never sent to a server run by the Operator. However, the information described in “5. Advertising” is sent to an advertising service by ads in the App Version.'),
H('2. Information used only on your device'),
TB(['Information', 'Purpose', 'Where it is stored'],
   ['Steps (App Version: steps recorded by your iPhone / Browser Version: motion sensor readings)', 'To deliver treasure chests according to how much you walk', 'Only on your device'],
   ['Play records (chests, treasures, levels, daily steps, settings and so on)', 'To let you continue where you left off', 'On your device (browser or app storage)']),
UL('To read your steps, the App Version needs the iPhone “Motion &amp; Fitness” permission. You can withdraw it at any time in Settings on your iPhone.',
   'The Browser Version uses the motion sensor only after you tap “Start Pedometer”.',
   'Play records are erased when you use “Reset Data” in the settings, clear the browser’s site data, or delete the app.'),
H('3. Transfer codes'), P('A transfer code is your play record scrambled with a 4-digit passcode that you choose and turned into text. It is created on your device and is not sent to the Operator. Keep the code and passcode safe and do not share them with anyone.'),
H('4. Communication with external services'), P('To display and run the Game, the following services are contacted. Your IP address and the type of browser or device may reach them. Each service handles this information under its own privacy policy.'),
TB(['Service', 'Purpose'], ['GitHub Pages (GitHub, Inc.)', 'Delivering the Game’s pages. The current time is also received from the server so that the change of date is judged correctly'],
   ['Google Fonts (Google LLC)', 'Loading fonts'], ['jsDelivr', 'Loading the program used for 3D display (three.js)']),
H('5. Advertising'), P('The App Version uses “Google AdMob”, an advertising service of Google LLC, for the video ads that let you receive 2 items from a chest. Ads are shown only when you choose to watch one. Ads in the Browser Version are test displays and use no external advertising service.'),
TB(['Information sent to Google AdMob', 'Purpose'], ['Advertising identifier (IDFA, only if you allow tracking), IP address, device type and OS, app information, records of ad views and taps', 'Showing ads, choosing ads relevant to you, measuring ad performance, preventing fraud']),
UL('The first time ads are used, your iPhone asks whether to allow tracking. You can watch ads even if you do not allow it (in that case the advertising identifier is not used and ads are not personalized). You can change this at any time in Settings → Privacy &amp; Security → Tracking.',
   'In regions where the law requires consent, such as Europe, a consent screen is shown before ads.',
   f'Google handles information in accordance with “{g[0]}” and the {g[1]}.',
   'If you purchase the “Ad-Free Pass”, no ads are shown.'),
H('6. Purchases'), P('Payment for the “Ad-Free Pass” in the App Version is made through Apple’s App Store (In-App Purchase). The Operator never receives payment information such as credit card numbers, or your Apple Account information. Whether you have made the purchase is received by the app from Apple and used only on your device. The “Ad-Free Pass” in the Browser Version is a test display and no payment is made.'),
H('7. Children'), P('The Game is built so that the Operator does not collect personal information. Because the App Version contains ads and a paid item, children under 13 should use it only with the consent of a parent or guardian.'),
H('8. Disclosure to third parties'), P('The Operator does not collect your personal information and therefore does not provide it to third parties. Information sent to Google AdMob by ads in the App Version is described in “5. Advertising”.'),
H('9. Changes to this policy'), P('The Operator may change this policy when necessary. Changes will be announced on this page and the date at the top will be updated.'),
H('10. Contact'), P('For questions about this policy, please contact us here.', 'Email: ' + M)]

g = G('zh', 'Google 如何使用合作夥伴網站或應用程式中的資料', 'Google 隱私權政策')
DOC['privacy', 'zh'] = [
P('「走路尋寶」（歩いてトレジャー，以下稱「本遊戲」）的營運者「歩いてトレジャー運営」（以下稱「營運者」），依下列方式處理遊玩本遊戲者（以下稱「使用者」）的資訊。本遊戲有在瀏覽器遊玩的版本（以下稱「瀏覽器版」）與 iPhone App 版（以下稱「App 版」）。'),
H('1. 營運者不收集的資訊'), P('本遊戲沒有會員註冊或登入機制。營運者不收集使用者的姓名、電子郵件地址、電話號碼、住址或位置資訊，也不會將遊戲中記錄的步數或遊玩紀錄傳送到營運者的伺服器。但 App 版的廣告會將「5. 關於廣告」所載的資訊傳送給廣告服務。'),
H('2. 僅在使用者裝置中使用的資訊'),
TB(['資訊', '使用目的', '儲存位置'], ['步數（App 版：iPhone 記錄的步數／瀏覽器版：加速度感測器的動作）', '依走路的步數送出寶箱', '僅在使用者的裝置中'],
   ['遊玩紀錄（寶箱數量、收集的寶物、等級、每日步數、設定等）', '讓使用者能接續遊玩', '使用者的裝置中（瀏覽器或 App 的儲存空間）']),
UL('App 版讀取步數時，需要 iPhone 的「動作與健身」權限。可隨時在 iPhone 的「設定」中取消。', '瀏覽器版僅在使用者按下「開始計步」後才使用加速度感測器。', '使用設定中的「重置資料」、刪除瀏覽器的網站資料或刪除 App，即可清除遊玩紀錄。'),
H('3. 轉移代碼'), P('轉移代碼是以使用者設定的 4 位數密碼將遊玩紀錄混淆後轉成的文字。代碼在使用者的裝置中產生，不會傳送到營運者的伺服器。請妥善保管代碼與密碼，勿告訴他人。'),
H('4. 與外部服務的通訊'), P('為了顯示與執行本遊戲，會與下列服務通訊。此時使用者的 IP 位址、瀏覽器與裝置的種類等可能會傳送至各服務。這些資訊的處理依各服務的隱私權政策。'),
TB(['服務', '目的'], ['GitHub Pages（GitHub, Inc.）', '提供本遊戲的網頁。另外，為正確判斷日期變更，會從網頁提供來源取得目前時間'], ['Google Fonts（Google LLC）', '載入字型'], ['jsDelivr', '載入用於 3D 顯示的程式（three.js）']),
H('5. 關於廣告'), P('App 版為了讓使用者從寶箱獲得 2 個物品的影片廣告，使用 Google LLC 的廣告服務「Google AdMob」。僅在使用者選擇觀看廣告時才會顯示。瀏覽器版的廣告為測試畫面，未使用外部廣告服務。'),
TB(['傳送給 Google AdMob 的資訊', '使用目的'], ['廣告識別碼（IDFA，僅限使用者允許追蹤時）、IP 位址、裝置種類與作業系統、App 資訊、廣告顯示與點擊紀錄', '顯示廣告、選擇適合使用者的廣告、衡量廣告成效、防止不當行為']),
UL('首次使用廣告時，iPhone 會詢問是否允許追蹤。即使不允許也能觀看廣告（此時不會使用廣告識別碼，廣告也不會個人化）。可隨時在 iPhone 的「設定」→「隱私權與安全性」→「追蹤」中變更。', '在歐洲等法律要求取得同意的地區，會在廣告前顯示同意畫面。', f'Google 對資訊的處理，依「{g[0]}」與「{g[1]}」。', '購買「免廣告通行證」後，將不會顯示廣告。'),
H('6. 關於付費項目'), P('App 版的「免廣告通行證」透過 Apple 的 App Store（App 內購買）付款。營運者不會取得信用卡號碼等付款資訊或 Apple 帳號資訊。是否已購買的資訊由 App 從 Apple 取得，僅在使用者的裝置中使用。瀏覽器版的「免廣告通行證」為測試畫面，不會實際收費。'),
H('7. 兒童使用'), P('本遊戲的設計為營運者不收集個人資訊。由於 App 版含有廣告與付費項目，未滿 13 歲的兒童請在取得家長或監護人同意後使用。'),
H('8. 提供給第三方'), P('營運者不收集使用者的個人資訊，因此也不會提供給第三方。App 版廣告傳送給 Google AdMob 的資訊，如「5. 關於廣告」所述。'),
H('9. 本政策的變更'), P('營運者可能視需要變更本政策。變更時將在本頁公告，並更新頁面上方的日期。'),
H('10. 聯絡方式'), P('關於本政策的詢問，請透過以下方式聯絡。', '電子郵件：' + M)]

g = G('ko', 'Google에서 파트너 사이트나 앱의 정보를 사용하는 방법', 'Google 개인정보처리방침')
DOC['privacy', 'ko'] = [
P('‘걸어서 보물찾기’(歩いてトレジャー, 이하 ‘본 게임’)의 운영자 ‘歩いてトレジャー運営’(이하 ‘운영자’)은 본 게임을 이용하는 분(이하 ‘이용자’)의 정보를 다음과 같이 처리합니다. 본 게임에는 브라우저에서 즐기는 버전(이하 ‘브라우저 버전’)과 iPhone 앱 버전(이하 ‘앱 버전’)이 있습니다.'),
H('1. 운영자가 수집하지 않는 정보'), P('본 게임에는 회원 가입이나 로그인 기능이 없습니다. 운영자는 이용자의 이름, 이메일 주소, 전화번호, 주소, 위치 정보를 수집하지 않습니다. 또한 게임에서 기록한 걸음 수나 플레이 기록을 운영자의 서버로 전송하지 않습니다. 다만 앱 버전의 광고에서는 ‘5. 광고에 대하여’에 기재된 정보가 광고 서비스로 전송됩니다.'),
H('2. 이용자의 기기 안에서만 사용하는 정보'),
TB(['정보', '사용 목적', '저장 위치'], ['걸음 수(앱 버전: iPhone이 기록한 걸음 수 / 브라우저 버전: 가속도 센서의 움직임)', '걸은 만큼 보물상자를 지급하기 위해', '이용자의 기기 안에만 저장'],
   ['플레이 기록(상자 수, 모은 보물, 레벨, 일별 걸음 수, 설정 등)', '이어서 플레이할 수 있도록 하기 위해', '이용자의 기기 안(브라우저 또는 앱의 저장 영역)']),
UL('앱 버전에서 걸음 수를 읽으려면 iPhone의 ‘동작 및 피트니스’ 권한이 필요합니다. 권한은 iPhone의 ‘설정’에서 언제든지 철회할 수 있습니다.', '브라우저 버전의 가속도 센서는 이용자가 ‘만보기 시작’을 눌렀을 때만 사용합니다.', '플레이 기록은 설정의 ‘데이터 초기화’, 브라우저의 사이트 데이터 삭제 또는 앱 삭제로 지워집니다.'),
H('3. 이전 코드'), P('이전 코드는 플레이 기록을 이용자가 정한 4자리 비밀번호로 섞어 문자로 만든 것입니다. 코드는 이용자의 기기 안에서 만들어지며 운영자의 서버로 전송되지 않습니다. 코드와 비밀번호는 직접 안전하게 보관하고 다른 사람에게 알려주지 마세요.'),
H('4. 외부 서비스와의 통신'), P('본 게임을 표시하고 작동시키기 위해 다음 서비스와 통신합니다. 이때 이용자의 IP 주소, 브라우저와 기기의 종류 등이 각 서비스에 전달될 수 있습니다. 이러한 정보는 각 서비스의 개인정보 처리방침에 따라 처리됩니다.'),
TB(['서비스', '목적'], ['GitHub Pages(GitHub, Inc.)', '본 게임 페이지 제공. 또한 날짜 변경을 정확히 판단하기 위해 현재 시각을 받아 옵니다'], ['Google Fonts(Google LLC)', '글꼴 불러오기'], ['jsDelivr', '3D 표시를 위한 프로그램(three.js) 불러오기']),
H('5. 광고에 대하여'), P('앱 버전에서는 상자에서 2개를 받기 위한 동영상 광고에 Google LLC의 광고 서비스 ‘Google AdMob’을 사용합니다. 광고는 이용자가 광고 시청을 선택했을 때만 표시됩니다. 브라우저 버전의 광고는 테스트 화면이며 외부 광고 서비스를 사용하지 않습니다.'),
TB(['Google AdMob에 전송되는 정보', '사용 목적'], ['광고 식별자(IDFA, 이용자가 추적을 허용한 경우에만), IP 주소, 기기 종류와 OS, 앱 정보, 광고 표시 및 탭 기록', '광고 표시, 이용자에게 맞는 광고 선택, 광고 효과 측정, 부정 이용 방지']),
UL('광고를 처음 사용할 때 iPhone이 추적 허용 여부를 묻습니다. 허용하지 않아도 광고를 볼 수 있습니다(이 경우 광고 식별자는 사용되지 않으며 맞춤형이 아닌 광고가 표시됩니다). iPhone의 ‘설정’ → ‘개인정보 보호 및 보안’ → ‘추적’에서 언제든지 변경할 수 있습니다.', '유럽 등 법률상 동의가 필요한 지역에서는 광고 전에 동의 화면을 표시합니다.', f'Google의 정보 처리는 ‘{g[0]}’ 및 {g[1]}을 따릅니다.', '‘광고 제거 패스’를 구매하면 광고가 표시되지 않습니다.'),
H('6. 유료 상품 구매에 대하여'), P('앱 버전의 ‘광고 제거 패스’ 결제는 Apple의 App Store(앱 내 구입)를 통해 이루어집니다. 운영자는 신용카드 번호 등의 결제 정보나 Apple 계정 정보를 받지 않습니다. 구매 여부는 앱이 Apple로부터 받아 이용자의 기기 안에서만 사용합니다. 브라우저 버전의 ‘광고 제거 패스’는 테스트 화면이며 실제로 결제되지 않습니다.'),
H('7. 어린이의 이용'), P('본 게임은 운영자가 개인정보를 수집하지 않도록 만들어졌습니다. 앱 버전에는 광고와 유료 구매가 있으므로 만 14세 미만의 어린이는 보호자의 동의를 받은 후 이용해 주세요.'),
H('8. 제3자 제공'), P('운영자는 이용자의 개인정보를 수집하지 않으므로 제3자에게 제공하지도 않습니다. 앱 버전의 광고에서 Google AdMob에 전송되는 정보는 ‘5. 광고에 대하여’와 같습니다.'),
H('9. 방침의 변경'), P('운영자는 필요에 따라 이 방침을 변경할 수 있습니다. 변경 시 이 페이지에서 알리고 페이지 상단의 날짜를 갱신합니다.'),
H('10. 문의'), P('이 방침에 대한 문의는 아래로 연락해 주세요.', '이메일: ' + M)]

# ---------------------------------------------------------------- 利用規約
DOC['terms', 'en'] = [
P('These Terms of Use (the “Terms”) set out the conditions for using “Walk to Treasure” (歩いてトレジャー, the “Game”, including the browser version and the iPhone app), provided by “歩いてトレジャー運営” (the “Operator”). By using the Game, you (the “User”) agree to these Terms.'),
H('Article 1 (The Game)'), P('The Game lets Users receive treasure chests according to the number of steps they walk and collect 3D treasures. The Operator decides, and may change, how steps are counted, the number of chests, and how likely each treasure is to appear.'),
H('Article 2 (Playing safely)'), OL('Do not look at the screen while walking. Check that your surroundings are safe and follow traffic rules.', 'Walk within your limits and according to your physical condition. The step count is an estimate and is not an accurate value for medical or health management purposes.', 'The Operator is not liable for accidents or injuries that occur while playing the Game, except in cases of intent or gross negligence by the Operator.'),
H('Article 3 (In-game items)'), OL('Chests, treasures, junk, levels and other things obtained in the Game (“In-game Items”) are only for play within the Game. They cannot be exchanged for money or anything else.', 'In-game Items may not be sold or transferred to others.', 'The Operator may change In-game Items, the number needed to level up, and so on, to keep the Game balanced.'),
H('Article 4 (Paid services)'), OL('The “Ad-Free Pass” in the app (a one-time purchase) is a paid item. Its price is shown on the purchase screen. Payment is made through Apple’s App Store under Apple’s terms, and refunds follow Apple’s procedures.', 'The Ad-Free Pass works with the Apple Account that purchased it. After reinstalling the app or changing devices, restore it with “Restore Purchase” in the Ad-Free Pass section of the Steps screen. It is not moved by a transfer code.', 'The “Ad-Free Pass” in the browser version is a test display and no payment is made.', 'Minors must obtain the consent of a parent or guardian before making a purchase.'),
H('Article 5 (Play records and transfer)'), OL('Play records are stored only on the User’s device. The Operator cannot recover records lost through device failure or loss, deletion of the app, deletion of browser data, or similar causes.', 'Use a transfer code when changing devices. Users are responsible for managing their transfer code and passcode. The Operator is not liable for damage caused by others learning them.'),
H('Article 6 (Prohibited acts)'), P('Users must not do the following.'), OL('Obtain chests or In-game Items in ways other than normal play, such as changing the device clock, rewriting saved data, or using tools that falsely increase steps', 'Modify the Game’s program or operate it by improper means', 'Copy, distribute or sell the Game’s images, 3D models, music or other content without the Operator’s permission', 'Sell transfer codes or improperly use the codes of others', 'Violate laws or public order, or cause trouble to others'), P('If the Operator judges that a prohibited act has taken place, it may take measures such as invalidating the User’s records.'),
H('Article 7 (Changes, suspension and termination)'), P('The Operator may change the Game, or suspend or end it, without prior notice. When ending the Game, the Operator will give notice in the Game or on this page as far in advance as possible.'),
H('Article 8 (Disclaimer)'), OL('The Operator does not guarantee that the Game is free of defects, that it works correctly on every device, or that steps are counted accurately.', 'The Operator is not liable for damage to Users arising from use of the Game, except in cases of intent or gross negligence by the Operator.'),
H('Article 9 (Privacy)'), P('User information is handled as set out in the <a href="privacy-en.html">Privacy Policy</a>.'),
H('Article 10 (Changes to these Terms)'), P('The Operator may change these Terms when necessary. Changes will be announced on this page and the date at the top will be updated. Using the Game after a change means you agree to the revised Terms.'),
H('Article 11 (Governing law and jurisdiction)'), P('These Terms are governed by the laws of Japan. Any dispute concerning the Game is subject to the exclusive jurisdiction, in the first instance, of the district court with jurisdiction over the Operator’s address. This does not limit any consumer protection rights you have under the mandatory laws of the place where you live.'),
H('Contact'), P('Email: ' + M)]
DOC['terms', 'zh'] = [
P('本使用條款（以下稱「本條款」）規定營運者「歩いてトレジャー運営」（以下稱「營運者」）所提供之「走路尋寶」（歩いてトレジャー，以下稱「本遊戲」，包含瀏覽器版與 iPhone App 版）的使用條件。使用本遊戲者（以下稱「使用者」）視為同意本條款。'),
H('第 1 條（本遊戲的內容）'), P('本遊戲是依使用者走路的步數獲得寶箱，並收集 3D 寶物的遊戲。步數的計算方式、寶箱數量、寶物的出現機率等由營運者決定，並可能變更。'),
H('第 2 條（安全遊玩）'), OL('請勿邊走邊看螢幕。請確認周遭安全並遵守交通規則。', '請配合身體狀況，在不勉強的範圍內走路。本遊戲的步數僅供參考，並非用於醫療或健康管理的精確數值。', '對於遊玩本遊戲時發生的事故或受傷，營運者不負責任。但營運者有故意或重大過失時不在此限。'),
H('第 3 條（遊戲內物品）'), OL('寶箱、寶物、雜物、等級等在本遊戲中取得的內容（以下稱「遊戲內物品」）僅供在本遊戲中遊玩，不得兌換金錢或其他物品。', '不得販售遊戲內物品或轉讓給他人。', '為調整遊戲平衡，營運者可能變更遊戲內物品的內容或升級所需數量等。'),
H('第 4 條（付費服務）'), OL('App 版的「免廣告通行證」（一次買斷）為付費項目，價格顯示於購買畫面。付款透過 Apple 的 App Store 進行，並適用 Apple 的條款。退款亦依 Apple 規定的程序辦理。', '免廣告通行證可在購買時的 Apple 帳號使用。重新安裝 App 或更換裝置時，可透過計步畫面免廣告通行證欄位的「恢復購買」恢復。免廣告通行證不會隨轉移代碼轉移。', '瀏覽器版的「免廣告通行證」為測試畫面，不會實際收費。', '未成年人購買付費項目前，請取得家長或監護人同意。'),
H('第 5 條（遊玩紀錄與轉移）'), OL('遊玩紀錄僅儲存在使用者的裝置中。因裝置故障或遺失、刪除 App、刪除瀏覽器資料等導致紀錄消失時，營運者無法復原。', '更換裝置時請使用轉移代碼。轉移代碼與密碼由使用者自行管理，因他人得知而造成的損害，營運者不負責任。'),
H('第 6 條（禁止事項）'), P('使用者不得從事下列行為。'), OL('以更改裝置時間、改寫儲存資料、使用不當增加步數的工具等非正常方式取得寶箱或遊戲內物品', '改造本遊戲的程式或以不當方式執行', '未經營運者許可，複製、散布或販售本遊戲的圖像、3D 模型、音樂等', '販售轉移代碼或不當使用他人的代碼', '違反法律或公共秩序，或造成他人困擾'), P('營運者判斷有禁止行為時，可能採取使該使用者的紀錄失效等措施。'),
H('第 7 條（變更、停止與終止）'), P('營運者可能不經事先通知，變更本遊戲的內容，或暫停、終止提供。終止時將盡可能提前在遊戲中或本頁公告。'),
H('第 8 條（免責）'), OL('營運者不保證本遊戲沒有瑕疵、能在所有裝置上正常運作，或能正確計算步數。', '因使用本遊戲而造成使用者損害時，除營運者有故意或重大過失外，營運者不負責任。'),
H('第 9 條（隱私權）'), P('使用者資訊的處理依<a href="privacy-zh.html">隱私權政策</a>之規定。'),
H('第 10 條（本條款的變更）'), P('營運者可能視需要變更本條款。變更時將在本頁公告，並更新頁面上方的日期。變更後使用本遊戲者，視為同意變更後的條款。'),
H('第 11 條（準據法與管轄法院）'), P('本條款依日本法律解釋。與本遊戲相關的爭議，以管轄營運者住所地的地方法院為第一審專屬合意管轄法院。本條不影響使用者依居住地強制規定所享有的消費者保護權利。'),
H('聯絡方式'), P('電子郵件：' + M)]
DOC['terms', 'ko'] = [
P('이 이용약관(이하 ‘본 약관’)은 운영자 ‘歩いてトレジャー運営’(이하 ‘운영자’)이 제공하는 ‘걸어서 보물찾기’(歩いてトレジャー, 이하 ‘본 게임’. 브라우저 버전과 iPhone 앱 버전 포함)의 이용 조건을 정한 것입니다. 본 게임을 이용한 분(이하 ‘이용자’)은 본 약관에 동의한 것으로 봅니다.'),
H('제1조(본 게임의 내용)'), P('본 게임은 이용자가 걸은 걸음 수에 따라 보물상자를 받아 3D 보물을 모으는 게임입니다. 걸음 수 측정 방식, 상자 수, 보물의 출현 확률 등은 운영자가 정하며 변경될 수 있습니다.'),
H('제2조(안전한 이용을 위해)'), OL('걸으면서 화면을 보지 마세요. 주변의 안전을 확인하고 교통 규칙을 지켜 주세요.', '몸 상태에 맞게 무리하지 않는 범위에서 걸어 주세요. 본 게임의 걸음 수는 참고용이며 의료나 건강 관리를 위한 정확한 값이 아닙니다.', '본 게임을 이용하는 중에 발생한 사고나 부상에 대해 운영자는 책임을 지지 않습니다. 다만 운영자에게 고의 또는 중대한 과실이 있는 경우는 예외로 합니다.'),
H('제3조(게임 내 아이템)'), OL('상자, 보물, 잡동사니, 레벨 등 본 게임에서 얻는 것(이하 ‘게임 내 아이템’)은 본 게임 안에서만 즐기기 위한 것입니다. 돈이나 다른 것으로 교환할 수 없습니다.', '게임 내 아이템을 판매하거나 다른 사람에게 양도할 수 없습니다.', '운영자는 게임의 균형을 맞추기 위해 게임 내 아이템의 내용이나 레벨 업에 필요한 수 등을 변경할 수 있습니다.'),
H('제4조(유료 서비스)'), OL('앱 버전의 ‘광고 제거 패스’(일회성 구매)는 유료입니다. 가격은 구매 화면에 표시됩니다. 결제는 Apple의 App Store를 통해 이루어지며 Apple이 정한 조건을 따릅니다. 환불도 Apple이 정한 절차에 따릅니다.', '광고 제거 패스는 구매한 Apple 계정에서 사용할 수 있습니다. 앱을 다시 설치하거나 기기를 바꾼 경우 만보기 화면의 광고 제거 패스란에 있는 ‘구매 복원’으로 복원할 수 있습니다. 광고 제거 패스는 이전 코드로 옮겨지지 않습니다.', '브라우저 버전의 ‘광고 제거 패스’는 테스트 화면이며 실제로 결제되지 않습니다.', '미성년자가 유료 구매를 할 때는 보호자의 동의를 받아 주세요.'),
H('제5조(플레이 기록과 이전)'), OL('플레이 기록은 이용자의 기기 안에만 저장됩니다. 기기 고장·분실, 앱 삭제, 브라우저 데이터 삭제 등으로 기록이 사라진 경우 운영자는 복구할 수 없습니다.', '기기를 바꿀 때는 이전 코드를 사용해 주세요. 이전 코드와 비밀번호는 이용자가 직접 관리해 주세요. 다른 사람에게 알려져 발생한 손해에 대해 운영자는 책임을 지지 않습니다.'),
H('제6조(금지 사항)'), P('이용자는 다음 행위를 해서는 안 됩니다.'), OL('기기의 시각 변경, 저장 데이터 조작, 걸음 수를 부정하게 늘리는 도구 사용 등 본래의 방법과 다른 방법으로 상자나 게임 내 아이템을 얻는 행위', '본 게임의 프로그램을 개조하거나 부정한 방법으로 작동시키는 행위', '본 게임의 이미지, 3D 모델, 음악 등을 운영자의 허가 없이 복제·배포·판매하는 행위', '이전 코드를 판매하거나 다른 사람의 코드를 부정하게 사용하는 행위', '법률이나 공공질서에 반하는 행위, 다른 사람에게 피해를 주는 행위'), P('운영자는 금지 행위가 있었다고 판단한 경우 해당 이용자의 기록을 무효로 하는 등의 조치를 취할 수 있습니다.'),
H('제7조(변경·중단·종료)'), P('운영자는 사전 통지 없이 본 게임의 내용을 변경하거나 제공을 일시 중단·종료할 수 있습니다. 종료할 때는 가능한 한 미리 게임 안이나 이 페이지에서 알립니다.'),
H('제8조(면책)'), OL('운영자는 본 게임에 결함이 없는 것, 모든 기기에서 올바르게 작동하는 것, 걸음 수가 정확히 측정되는 것을 보증하지 않습니다.', '본 게임의 이용으로 이용자에게 손해가 발생한 경우, 운영자에게 고의 또는 중대한 과실이 있는 경우를 제외하고 운영자는 책임을 지지 않습니다.'),
H('제9조(개인정보)'), P('이용자의 정보 처리는 <a href="privacy-ko.html">개인정보 처리방침</a>에서 정한 바와 같습니다.'),
H('제10조(약관의 변경)'), P('운영자는 필요에 따라 본 약관을 변경할 수 있습니다. 변경 시 이 페이지에서 알리고 페이지 상단의 날짜를 갱신합니다. 변경 후 본 게임을 이용한 경우 변경된 약관에 동의한 것으로 봅니다.'),
H('제11조(준거법 및 관할)'), P('본 약관은 일본 법률에 따라 해석됩니다. 본 게임에 관한 분쟁은 운영자의 주소지를 관할하는 지방법원을 제1심 전속적 합의관할법원으로 합니다. 다만 이용자가 거주지의 강행규정에 따라 가지는 소비자 보호 권리에는 영향을 주지 않습니다.'),
H('문의'), P('이메일: ' + M)]

# ---------------------------------------------------------------- サポート
def mail(l, subj):
    from urllib.parse import quote
    return f'<a class="mail" href="mailto:{MAIL}?subject={quote(subj)}">{MAIL}</a>'
RP = 'https://reportaproblem.apple.com/'
DOC['support', 'en'] = [
P('“Walk to Treasure” is a pedometer game in which your steps earn treasure chests filled with 3D treasures. If something goes wrong, please check the FAQ below first. If that does not solve it, email us.'),
H('Contact'), P('Please email the address below. Telling us your iPhone model, iOS version and what happened helps us answer faster.', mail('en', 'Walk to Treasure support'), 'A reply may take several days.'),
H('FAQ'),
Q('My steps don’t increase (iPhone app)'), P('The app reads the steps recorded by your iPhone. In Settings → Privacy &amp; Security → Motion &amp; Fitness, check that “Fitness Tracking” and “Walk to Treasure” are both on.', 'Steps are counted even when the screen is off or the app is closed.'),
Q('My steps don’t increase (browser version)'), P('The browser version counts only after you tap “Start Pedometer” and walk with your phone while the screen stays on. It stops if you turn off the screen or switch to another app.'),
Q('When do chests arrive?'), P('One chest arrives at each of 500, 1,000, 2,000, 3,000, 4,000, 5,000, 7,500 and 10,000 steps in a day, up to 8 a day. Steps reset at midnight. Open chests on the day they arrive (they disappear at midnight). You can check the odds with “See chest odds” on the Steps screen.'),
Q('My Ad-Free Pass doesn’t work, or it disappeared after I changed phones'), P('Tap “Restore Purchase” in the Ad-Free Pass section of the Steps screen. If you are signed in with the same Apple Account you used to buy it, it is restored at no extra cost.', f'Refunds are handled by Apple. Please request one at <a href="{RP}" target="_blank" rel="noopener">Report a Problem</a>.'),
Q('Moving to a new phone'), P('Your treasures are stored on your device. In Settings on the old device, choose a 4-digit passcode and tap “Create Transfer Code”. On the new device, tap “Enter Transfer Code” and enter the code and passcode.', 'After you create a code, the old device can no longer open chests or count steps. The Ad-Free Pass is not moved by the code; tap “Restore Purchase” on the new device.'),
Q('What happens to my treasures if I delete the app?'), P('If you delete the app without creating a transfer code, your treasures cannot be recovered. Before deleting it, create a transfer code and write down the code and passcode.'),
Q('Ads don’t appear'), P('Please try again with a better connection. If an ad cannot be loaded, your chest stays unopened.')]
DOC['support', 'zh'] = [
P('「走路尋寶」是一款用走路步數打開寶箱、收集 3D 寶物的計步遊戲。遇到問題時，請先查看下方的常見問題。若仍無法解決，請來信聯絡。'),
H('聯絡方式'), P('請寄信至下列地址。若能附上機型、iOS 版本與遇到的問題，我們就能更快回覆。', mail('zh', '走路尋寶 詢問'), '回覆可能需要數天。'),
H('常見問題'),
Q('步數沒有增加（iPhone App 版）'), P('App 版會讀取 iPhone 記錄的步數。請在 iPhone 的「設定」→「隱私權與安全性」→「動作與健身」確認「健身追蹤」與「走路尋寶」皆已開啟。', '即使關閉螢幕或關掉 App，也會計算步數。'),
Q('步數沒有增加（瀏覽器版）'), P('瀏覽器版只有在按下「開始計步」，並在螢幕亮著的狀態下帶著手機走路時才會計算。關閉螢幕或切換到其他 App 時會停止。'),
Q('寶箱什麼時候會送到？'), P('當天走到 500、1,000、2,000、3,000、4,000、5,000、7,500、10,000 步時各得 1 個，每天最多 8 個。步數於每天午夜 0 點重置。寶箱請在當天打開（0 點會消失）。寶物的出現機率可在計步畫面的「查看寶箱機率」確認。'),
Q('買了免廣告通行證卻無法使用／更換手機後消失了'), P('請按計步畫面免廣告通行證欄位的「恢復購買」。只要以購買時的同一個 Apple 帳號登入，即可免費恢復。', f'退款由 Apple 受理，請至 <a href="{RP}" target="_blank" rel="noopener">Apple 的「回報問題」</a>頁面申請。'),
Q('更換手機時'), P('收集的寶物儲存在裝置中。請在舊裝置的「設定」設定 4 位數密碼並「產生轉移代碼」，再於新裝置的「輸入轉移代碼」填入代碼與密碼。', '產生代碼後，舊裝置將無法打開寶箱或計步。免廣告通行證不會隨代碼轉移，請在新裝置按「恢復購買」。'),
Q('刪除 App 後寶物會怎麼樣？'), P('若未產生轉移代碼就刪除 App，收集的寶物將無法復原。請在刪除前產生轉移代碼，並記下代碼與密碼。'),
Q('廣告沒有出現'), P('請在網路良好的地方再試一次。廣告無法載入時，寶箱會保持未開啟的狀態。')]
DOC['support', 'ko'] = [
P('‘걸어서 보물찾기’는 걸은 걸음 수로 보물상자를 열어 3D 보물을 모으는 만보기 게임입니다. 문제가 있을 때는 먼저 아래의 자주 묻는 질문을 확인해 주세요. 해결되지 않으면 이메일로 문의해 주세요.'),
H('문의'), P('아래 주소로 이메일을 보내 주세요. 기종, iOS 버전, 문제의 내용을 적어 주시면 더 빨리 답변해 드릴 수 있습니다.', mail('ko', '걸어서 보물찾기 문의'), '답변에는 며칠이 걸릴 수 있습니다.'),
H('자주 묻는 질문'),
Q('걸음 수가 늘지 않아요 (iPhone 앱 버전)'), P('앱 버전은 iPhone이 기록한 걸음 수를 읽어 옵니다. iPhone의 ‘설정’ → ‘개인정보 보호 및 보안’ → ‘동작 및 피트니스’에서 ‘피트니스 추적’과 ‘걸어서 보물찾기’가 켜져 있는지 확인해 주세요.', '화면이 꺼져 있거나 앱을 닫아도 걸음 수는 측정됩니다.'),
Q('걸음 수가 늘지 않아요 (브라우저 버전)'), P('브라우저 버전은 ‘만보기 시작’을 누르고 화면을 켠 채 휴대폰을 들고 걸을 때만 측정합니다. 화면을 끄거나 다른 앱으로 전환하면 멈춥니다.'),
Q('상자는 언제 도착하나요?'), P('하루에 500·1,000·2,000·3,000·4,000·5,000·7,500·10,000걸음에서 1개씩, 하루 최대 8개까지 도착합니다. 걸음 수는 매일 자정에 초기화됩니다. 받은 상자는 그날 안에 열어 주세요(자정에 사라집니다). 보물이 나올 확률은 만보기 화면의 ‘상자 확률 보기’에서 확인할 수 있습니다.'),
Q('광고 제거 패스를 샀는데 사용할 수 없어요 / 기기를 바꿨더니 사라졌어요'), P('만보기 화면의 광고 제거 패스란에 있는 ‘구매 복원’을 눌러 주세요. 구매할 때와 같은 Apple 계정으로 로그인되어 있으면 추가 결제 없이 복원됩니다.', f'환불은 Apple에서 접수합니다. <a href="{RP}" target="_blank" rel="noopener">Apple의 ‘문제 신고’</a> 페이지에서 신청해 주세요.'),
Q('기기를 바꿀 때는'), P('모은 보물은 기기 안에 저장되어 있습니다. 이전 기기의 ‘설정’에서 비밀번호(숫자 4자리)를 정해 ‘이전 코드 발급’을 하고, 새 기기의 ‘이전 코드 입력’에 코드와 비밀번호를 입력해 주세요.', '코드를 발급하면 이전 기기에서는 상자를 열거나 걸음 수를 측정할 수 없습니다. 광고 제거 패스는 코드로 옮겨지지 않으므로 새 기기에서 ‘구매 복원’을 눌러 주세요.'),
Q('앱을 삭제하면 보물은 어떻게 되나요?'), P('이전 코드를 발급하지 않고 앱을 삭제하면 모은 보물을 되돌릴 수 없습니다. 삭제하기 전에 이전 코드를 발급하고 코드와 비밀번호를 적어 두세요.'),
Q('광고가 나오지 않아요'), P('네트워크가 원활한 곳에서 다시 시도해 주세요. 광고를 불러오지 못한 경우 상자는 열리지 않고 그대로 남습니다.')]

for (page, l), body in DOC.items():
    style = re.search(r'<style>[\s\S]*?</style>', open(page + '.html', encoding='utf8').read()).group(0)
    style = style.replace('"Hiragino Sans","Noto Sans JP",system-ui,sans-serif', FONT[l])
    links = [f'<a class="back" href="./">{BACK[l]}</a>'] + [f'<a class="back" href="{o}-{l}.html">{TITLE[o][l]}</a>' for o in ('privacy', 'terms') if o != page]
    date = NAME[l] if page == 'support' else DATE[l] + '<br>' + NOTE[l].format(p=page)
    open(f'{page}-{l}.html', 'w', encoding='utf8', newline='\n').write(f'''<!DOCTYPE html>
<html lang="{TAG[l]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{TITLE[page][l]} | {NAME[l]}</title>
<meta name="theme-color" content="#120708">
{style}
</head>
<body>
<main>
<h1>{TITLE[page][l]}</h1>
<p class="date">{date}</p>

''' + '\n\n'.join(body) + '\n\n' + '　'.join(links) + '\n</main>\n</body>\n</html>\n')
m = json.load(open('manifest.webmanifest', encoding='utf8'))
for l, n in NAME.items():
    m['name'] = m['short_name'] = n
    json.dump(m, open(f'manifest-{l}.webmanifest', 'w', encoding='utf8', newline='\n'), ensure_ascii=False, indent=2)
print('docs ok')

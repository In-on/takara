# ゲーム画面の撮影を受け取って tools/out/ に保存する小さなサーバー（tools/cap.js から送られてくる）
# 実行: python tools/cap_server.py   （127.0.0.1:8766 で待つ）
import http.server, os, urllib.parse
root = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(root, 'out'); os.makedirs(out, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query); n = os.path.basename(q['n'][0])
        d = self.rfile.read(int(self.headers['Content-Length'])); open(os.path.join(out, n), 'wb').write(d)
        self.send_response(200); self.end_headers(); self.wfile.write(b'ok')
http.server.ThreadingHTTPServer(('127.0.0.1', 8766), H).serve_forever()

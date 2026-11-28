"""server.py — nối giao diện web (frontend/dist) với codebase/agent.py. Chỉ thư viện chuẩn.

Chạy:
    cd frontend && npm install && npm run build && cd ..     # build FE một lần
    python server.py                                          # http://localhost:8000
    python server.py 8080                                     # đổi cổng (hoặc biến PORT)

API (frontend/API_CONTRACT.md):
    GET  /api/health              → {ok, provider, model}
    GET  /api/days                → {days: [...]}                        (list_days)
    GET  /api/classes?day=Day04   → {day, classes, synthetic}            (list_classes)
    POST /api/summary             → response theo API_CONTRACT.md mục 4  (answer(text)["result"])
Không endpoint nào gửi tin, ghi điểm hay ghi vào hệ thống bài nộp. Duyệt / Sửa / Bỏ qua chỉ lưu ở trình duyệt.

Một luồng (HTTPServer, không Threading): tracing.py dùng biến toàn cục cho từng lượt hỏi.
CORS: mặc định chỉ cho localhost / 127.0.0.1 (FE chạy `npm run dev` ở cổng khác vẫn gọi được).
Đổi bằng biến CORS_ORIGINS="http://a:5173,http://b:5173" hoặc CORS_ORIGINS="*".
"""
import json
import mimetypes
import os
import re
import sys
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "codebase"))
import ai, tracing                                    # noqa: E401,E402
from agent import answer                              # noqa: E402
from tools import list_classes, list_days             # noqa: E402

DIST = os.path.join(ROOT, "frontend", "dist")
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("PORT", "8000"))
CORS = [o.strip() for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()]
LOCAL_ORIGIN = re.compile(r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$")
MAX_BODY = 64 * 1024

# Windows hay lấy MIME từ registry (".js" → text/plain), làm trình duyệt từ chối module script.
for ext, mime in {".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml",
                  ".json": "application/json", ".woff2": "font/woff2", ".woff": "font/woff"}.items():
    mimetypes.add_type(mime, ext)

NO_DIST = """<!doctype html><meta charset="utf-8"><title>PreBrief — chưa build FE</title>
<body style="font-family:system-ui;max-width:40rem;margin:4rem auto;line-height:1.6">
<h1>Chưa có frontend/dist</h1><p>Build giao diện một lần rồi tải lại trang:</p>
<pre>cd frontend
npm install
npm run build</pre><p>API vẫn chạy: thử <a href="/api/health">/api/health</a>.</p>"""


def to_text(body):
    """FE gửi {day, lop} (bộ chọn) hoặc {text} (tự gõ). Đưa về một câu để đi CÙNG luồng answer(text) với eval."""
    text = body.get("text")
    if isinstance(text, str) and text.strip():
        return text
    day = body.get("day") if isinstance(body.get("day"), str) else ""
    lop = body.get("lop") if isinstance(body.get("lop"), str) else ""
    out = "Tổng hợp câu hỏi học viên hay sai"
    if day.strip():
        out += " trong %s" % day.strip()
    if lop.strip():
        out += ", lớp %s" % lop.strip()
    return out


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=DIST, **kw)

    # ── tiện ích ─────────────────────────────────────────────────────────────────────────────────
    def cors_headers(self):
        origin = self.headers.get("Origin")
        if not origin:
            return
        if "*" in CORS:
            self.send_header("Access-Control-Allow-Origin", "*")
        elif origin in CORS or (not CORS and LOCAL_ORIGIN.match(origin)):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")

    def send_json(self, obj, code=200):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.cors_headers()
        self.end_headers()
        self.wfile.write(data)

    def send_error_json(self, code, message):
        self.send_json({"error": message}, code)

    # ── HTTP ─────────────────────────────────────────────────────────────────────────────────────
    def do_OPTIONS(self):
        self.send_response(204)
        self.cors_headers()
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Accept")
        self.send_header("Access-Control-Max-Age", "600")
        self.end_headers()

    def do_GET(self):
        url = urlparse(self.path)
        if url.path.startswith("/api/"):
            try:
                if url.path == "/api/health":
                    return self.send_json({"ok": True, "provider": ai.MODEL_PROVIDER,
                                           "model": ai.MODEL_NAME if ai.MODEL_PROVIDER != "fake" else "fake"})
                if url.path == "/api/days":
                    return self.send_json({"days": list_days()})
                if url.path == "/api/classes":
                    day = (parse_qs(url.query).get("day") or [""])[0]
                    return self.send_json(list_classes(day))
            except Exception as e:  # thiếu file dữ liệu… → lỗi kỹ thuật
                return self.send_error_json(500, "%s: %s" % (type(e).__name__, e))
            return self.send_error_json(404, "không có endpoint %s" % url.path)
        if not os.path.isdir(DIST):
            data = NO_DIST.encode("utf-8")
            self.send_response(503)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        return super().do_GET()  # file tĩnh của FE

    def do_POST(self):
        if urlparse(self.path).path != "/api/summary":
            return self.send_error_json(404, "không có endpoint %s" % self.path)
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            return self.send_error_json(400, "Content-Length không hợp lệ")
        if length > MAX_BODY:
            return self.send_error_json(413, "request quá lớn")
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        except (ValueError, UnicodeDecodeError):
            return self.send_error_json(400, "body không phải JSON hợp lệ")
        if not isinstance(body, dict):
            return self.send_error_json(400, "body phải là JSON object {day, lop} hoặc {text}")

        tracing.begin("api")
        try:
            res = answer(to_text(body))
        except Exception as e:  # model hết lượt, sai key, mất mạng… → HTTP 500, FE hiện "Chưa lấy được bản tin"
            tracing.end()
            return self.send_error_json(500, "%s: %s" % (type(e).__name__, e))
        summary, _events = tracing.end()

        result = dict(res.get("result") or {})
        result["output_text"] = res["output"]
        result["trace"] = dict(result.get("trace") or {}, model=", ".join(summary["models"]) or "—",
                               tokens_in=summary["tokens_in"], tokens_out=summary["tokens_out"],
                               model_calls=summary["model_calls"], tool_calls=summary["tool_calls"])
        return self.send_json(result)


def main():
    if not os.path.isdir(DIST):
        print("(Chưa có frontend/dist — chạy: cd frontend && npm install && npm run build. API vẫn chạy.)")
    print("PreBrief: http://%s:%d   (model: %s%s)" % (
        "localhost" if HOST in ("127.0.0.1", "0.0.0.0") else HOST, PORT, ai.MODEL_PROVIDER,
        " · " + ai.MODEL_NAME if ai.MODEL_NAME and ai.MODEL_PROVIDER != "fake" else ""))
    print("Dừng: Ctrl+C")
    try:
        HTTPServer((HOST, PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()

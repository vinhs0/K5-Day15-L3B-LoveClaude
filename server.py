"""server.py — nối giao diện web (frontend/dist) với codebase/agent.py, có đăng nhập. Chỉ thư viện chuẩn.

Chạy:
    cd frontend && npm install && npm run build && cd ..     # build FE một lần
    python server.py adduser coach01 --name "Lab Coach 01"   # tạo tài khoản (hỏi mật khẩu)
    python server.py                                          # http://localhost:8000
    python server.py 8080                                     # đổi cổng (hoặc biến PORT)
Quản lý tài khoản: python server.py users | adduser <tên> [--name "…"] | passwd <tên> | deluser <tên>

API (frontend/API_CONTRACT.md):
    GET  /api/health              → {ok, provider, model}                (không cần đăng nhập)
    POST /api/auth/login          {username, password} → {user} + cookie phiên
    POST /api/auth/logout         → {ok}  (xoá phiên)
    GET  /api/auth/me             → {user} | 401
    GET  /api/days                → {days: [...]}                        (list_days)           — cần đăng nhập
    GET  /api/classes?day=Day04   → {day, classes, synthetic}            (list_classes)        — cần đăng nhập
    POST /api/summary             → response theo API_CONTRACT.md mục 4  (answer(text))       — cần đăng nhập
    POST /api/chat                {scope, question, history, groups} → {status, answer, refs}  — cần đăng nhập
                                  (hỏi đáp về bản tin đang mở, codebase/chat.py)
Chưa đăng nhập / hết phiên → HTTP 401 {"error", "code": "chua_dang_nhap"}.
Không endpoint nào gửi tin, ghi điểm hay ghi vào hệ thống bài nộp. Tài khoản + phiên lưu ở SQLite (auth.py).

Một luồng (HTTPServer, không Threading): tracing.py dùng biến toàn cục cho từng lượt hỏi.
Cookie phiên: HttpOnly, SameSite=Lax; thêm Secure khi đặt COOKIE_SECURE=1 (chạy sau HTTPS).
POST chỉ nhận Content-Type application/json (chặn form giả mạo từ trang khác).
CORS: mặc định chỉ cho localhost / 127.0.0.1; đổi bằng CORS_ORIGINS="http://a:5173,http://b:5173".
"""
import getpass
import json
import mimetypes
import os
import re
import sys
from http.cookies import SimpleCookie
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "codebase"))
import ai, tracing                                    # noqa: E401,E402  (ai đọc .env — phải nạp trước auth)
import auth                                           # noqa: E402
from agent import answer                              # noqa: E402
import chat                                           # noqa: E402
from tools import list_classes, list_days             # noqa: E402

DIST = os.path.join(ROOT, "frontend", "dist")
HOST = os.environ.get("HOST", "127.0.0.1")
CORS = [o.strip() for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()]
LOCAL_ORIGIN = re.compile(r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$")
COOKIE = "prebrief_session"
COOKIE_SECURE = os.environ.get("COOKIE_SECURE") == "1"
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
        self._cookies_out = []
        super().__init__(*a, directory=DIST, **kw)

    # ── tiện ích ─────────────────────────────────────────────────────────────────────────────────
    def cors_headers(self):
        origin = self.headers.get("Origin")
        if not origin:
            return
        if "*" in CORS:  # mở cho mọi origin thì không cho gửi cookie
            self.send_header("Access-Control-Allow-Origin", "*")
        elif origin in CORS or (not CORS and LOCAL_ORIGIN.match(origin)):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Credentials", "true")
            self.send_header("Vary", "Origin")

    def send_json(self, obj, code=200):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for c in self._cookies_out:
            self.send_header("Set-Cookie", c)
        self.cors_headers()
        self.end_headers()
        self.wfile.write(data)

    def send_error_json(self, status, message, **extra):
        self.send_json(dict({"error": message}, **extra), status)

    def session_token(self):
        raw = self.headers.get("Cookie")
        if not raw:
            return None
        try:
            jar = SimpleCookie(raw)
        except Exception:
            return None
        return jar[COOKIE].value if COOKIE in jar else None

    def set_session_cookie(self, token, max_age):
        parts = ["%s=%s" % (COOKIE, token), "Path=/", "HttpOnly", "SameSite=Lax", "Max-Age=%d" % max_age]
        if COOKIE_SECURE:
            parts.append("Secure")
        self._cookies_out.append("; ".join(parts))

    def current_user(self):
        return auth.user_for_token(self.session_token())

    def require_user(self):
        """→ user, hoặc gửi 401 rồi trả None."""
        user = self.current_user()
        if not user:
            self.send_error_json(401, "Chưa đăng nhập hoặc phiên đã hết hạn", code="chua_dang_nhap")
        return user

    def read_json(self):
        """→ dict, hoặc gửi lỗi 4xx rồi trả None."""
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if ctype != "application/json":
            self.send_error_json(415, "chỉ nhận Content-Type: application/json")
            return None
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            self.send_error_json(400, "Content-Length không hợp lệ")
            return None
        if length > MAX_BODY:
            self.send_error_json(413, "request quá lớn")
            return None
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        except (ValueError, UnicodeDecodeError):
            self.send_error_json(400, "body không phải JSON hợp lệ")
            return None
        if not isinstance(body, dict):
            self.send_error_json(400, "body phải là JSON object")
            return None
        return body

    # ── HTTP ─────────────────────────────────────────────────────────────────────────────────────
    def do_OPTIONS(self):
        self.send_response(204)
        self.cors_headers()
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Accept")
        self.send_header("Access-Control-Max-Age", "600")
        self.end_headers()

    def do_HEAD(self):
        if urlparse(self.path).path == "/api/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return
        return super().do_HEAD()

    def do_GET(self):
        url = urlparse(self.path)
        if url.path.startswith("/api/"):
            try:
                if url.path == "/api/health":
                    return self.send_json({"ok": True, "provider": ai.MODEL_PROVIDER, "auth": True,
                                           "model": ai.MODEL_NAME if ai.MODEL_PROVIDER != "fake" else "fake"})
                if url.path == "/api/auth/me":
                    user = self.require_user()
                    return user and self.send_json({"user": user})
                if url.path in ("/api/days", "/api/classes"):
                    if not self.require_user():
                        return
                    if url.path == "/api/days":
                        return self.send_json({"days": list_days()})
                    day = (parse_qs(url.query).get("day") or [""])[0]
                    return self.send_json(list_classes(day))
            except Exception as e:  # thiếu file dữ liệu, lỗi DB… → lỗi kỹ thuật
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
        path = urlparse(self.path).path
        routes = {"/api/auth/login": self.post_login, "/api/auth/logout": self.post_logout,
                  "/api/summary": self.post_summary, "/api/chat": self.post_chat}
        if path not in routes:
            return self.send_error_json(404, "không có endpoint %s" % path)
        body = self.read_json()
        if body is None:
            return
        try:
            return routes[path](body)
        except Exception as e:
            return self.send_error_json(500, "%s: %s" % (type(e).__name__, e))

    def post_login(self, body):
        username = body.get("username") if isinstance(body.get("username"), str) else ""
        password = body.get("password") if isinstance(body.get("password"), str) else ""
        ip = self.client_address[0]
        wait = auth.locked_for(ip, username)
        if wait:
            return self.send_error_json(429, "Sai quá nhiều lần. Thử lại sau %d giây." % wait, code="tam_khoa")
        try:
            token, user = auth.login(username, password, ip)
        except auth.AuthError as e:
            return self.send_error_json(401, str(e), code="sai_dang_nhap")
        self.set_session_cookie(token, auth.SESSION_SECONDS)
        return self.send_json({"user": user})

    def post_logout(self, _body):
        auth.logout(self.session_token())
        self.set_session_cookie("", 0)
        return self.send_json({"ok": True})

    def post_summary(self, body):
        if not self.require_user():
            return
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

    def post_chat(self, body):
        """Hỏi đáp về bản tin đang mở (codebase/chat.py). Body: {scope: {day, lop}, question, history, groups}."""
        if not self.require_user():
            return
        tracing.begin("chat")
        try:
            res = chat.ask(body.get("scope"), body.get("question"), body.get("history"), body.get("groups"))
        except Exception as e:  # lỗi gọi model → HTTP 500, FE hiện lỗi trong cửa sổ chat
            tracing.end()
            return self.send_error_json(500, "%s: %s" % (type(e).__name__, e))
        summary, _events = tracing.end()
        res["trace"] = {"model": ", ".join(summary["models"]) or "—", "tokens_in": summary["tokens_in"],
                        "tokens_out": summary["tokens_out"]}
        return self.send_json(res)


# ── dòng lệnh quản lý tài khoản ──────────────────────────────────────────────────────────────────────
def ask_password():
    pw = getpass.getpass("Mật khẩu (ít nhất %d ký tự): " % auth.MIN_PASSWORD)
    if pw != getpass.getpass("Nhập lại mật khẩu: "):
        raise auth.AuthError("Hai lần nhập không khớp")
    return pw


def manage(args):
    cmd = args[0]
    try:
        if cmd == "users":
            rows = auth.list_users()
            if not rows:
                print("Chưa có tài khoản. Tạo: python server.py adduser <tên> --name \"Tên hiển thị\"")
            for r in rows:
                print("%-20s %-28s tạo %s · đăng nhập gần nhất %s"
                      % (r["username"], r["display_name"], r["created_at"], r["last_login_at"] or "—"))
        elif cmd in ("adduser", "passwd", "deluser") and len(args) >= 2:
            name = args[1]
            if cmd == "adduser":
                display = args[args.index("--name") + 1] if "--name" in args[:-1] else None
                print("Đã tạo tài khoản %s" % auth.create_user(name, ask_password(), display))
            elif cmd == "passwd":
                auth.set_password(name, ask_password())
                print("Đã đổi mật khẩu %s (mọi phiên đang mở đã bị đăng xuất)" % name)
            else:
                auth.delete_user(name)
                print("Đã xoá tài khoản %s" % name)
        else:
            print(__doc__.split("API (")[0].strip())
            return 2
    except auth.AuthError as e:
        print("Lỗi: %s" % e)
        return 1
    except (KeyboardInterrupt, EOFError):
        print()
        return 1
    return 0


def main(argv):
    if argv and not argv[0].isdigit():
        return manage(argv)
    port = int(argv[0]) if argv else int(os.environ.get("PORT", "8000"))
    if not os.path.isdir(DIST):
        print("(Chưa có frontend/dist — chạy: cd frontend && npm install && npm run build. API vẫn chạy.)")
    if not auth.list_users():
        print("(Chưa có tài khoản nào — tạo: python server.py adduser <tên> --name \"Tên hiển thị\")")
    print("PreBrief: http://%s:%d   (model: %s%s · DB: %s)" % (
        "localhost" if HOST in ("127.0.0.1", "0.0.0.0") else HOST, port, ai.MODEL_PROVIDER,
        " · " + ai.MODEL_NAME if ai.MODEL_NAME and ai.MODEL_PROVIDER != "fake" else "",
        os.path.relpath(auth.DB_PATH, ROOT)))
    print("Dừng: Ctrl+C")
    try:
        HTTPServer((HOST, port), Handler).serve_forever()
    except KeyboardInterrupt:
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

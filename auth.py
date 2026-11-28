"""auth.py — tài khoản + phiên đăng nhập cho server.py, lưu trong SQLite. Chỉ thư viện chuẩn.

Bảng:
    users(id, username UNIQUE, display_name, password_hash, created_at, last_login_at)
    sessions(token_hash PRIMARY KEY, user_id, created_at, expires_at)
Mật khẩu: PBKDF2-HMAC-SHA256, salt ngẫu nhiên 16 byte, lưu "pbkdf2_sha256$<vòng>$<salt hex>$<hash hex>".
Phiên: token ngẫu nhiên gửi cho trình duyệt qua cookie HttpOnly; DB chỉ giữ SHA-256 của token,
nên lộ file DB cũng không dùng lại được phiên đang mở.

File DB mặc định: data/prebrief.db (đổi bằng DB_PATH trong .env hoặc biến môi trường; đường dẫn tương đối
tính từ gốc repo). Không nên commit: file có mật khẩu đã băm (.gitignore: *.db).
Tài khoản tạo bằng dòng lệnh (không có trang tự đăng ký):
    python server.py adduser <tên> [--name "Tên hiển thị"]
    python server.py passwd <tên> · python server.py deluser <tên> · python server.py users
"""
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import time
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))
_db = (os.environ.get("DB_PATH") or "").strip() or os.path.join("data", "prebrief.db")
DB_PATH = _db if os.path.isabs(_db) else os.path.join(ROOT, _db)  # đường dẫn tương đối tính từ gốc repo
SESSION_SECONDS = int(os.environ.get("SESSION_HOURS", "12")) * 3600
PBKDF2_ROUNDS = 260_000
MIN_PASSWORD = 8
USERNAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{2,31}$")

# Chặn dò mật khẩu: sai MAX_FAILS lần trong FAIL_WINDOW giây (theo IP + tên) → khoá LOCK_SECONDS giây.
MAX_FAILS, FAIL_WINDOW, LOCK_SECONDS = 5, 600, 300
_fails = {}  # (ip, username) → [thời điểm sai, ...]   (bộ nhớ, mất khi khởi động lại — đủ cho bản chạy thử)

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    display_name  TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    created_at    TEXT NOT NULL,
    last_login_at TEXT
);
CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at INTEGER NOT NULL,
    expires_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
"""


class AuthError(Exception):
    """Lỗi người dùng nhìn thấy được (sai mật khẩu, tên không hợp lệ…)."""


def _now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


# ── mật khẩu ─────────────────────────────────────────────────────────────────────────────────────────
def hash_password(password, salt=None, rounds=PBKDF2_ROUNDS):
    salt = salt or secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, rounds)
    return "pbkdf2_sha256$%d$%s$%s" % (rounds, salt.hex(), dk.hex())


def verify_password(password, stored):
    try:
        algo, rounds, salt_hex, hash_hex = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(rounds))
    except (ValueError, AttributeError):
        return False
    return hmac.compare_digest(dk.hex(), hash_hex)


_DUMMY_HASH = hash_password(secrets.token_hex(8))  # so khớp giả khi không có tên, để thời gian trả lời như nhau


def normalize_username(username):
    return (username or "").strip().lower()


def _public(row):
    return {"username": row["username"], "display_name": row["display_name"]}


# ── quản lý tài khoản (dòng lệnh) ────────────────────────────────────────────────────────────────────
def create_user(username, password, display_name=None):
    username = normalize_username(username)
    if not USERNAME_RE.match(username):
        raise AuthError("Tên đăng nhập 3–32 ký tự: chữ thường không dấu, số, dấu . _ -")
    if len(password) < MIN_PASSWORD:
        raise AuthError("Mật khẩu cần ít nhất %d ký tự" % MIN_PASSWORD)
    with connect() as conn:
        try:
            conn.execute("INSERT INTO users (username, display_name, password_hash, created_at) VALUES (?, ?, ?, ?)",
                         (username, (display_name or "").strip() or username, hash_password(password), _now_iso()))
        except sqlite3.IntegrityError:
            raise AuthError("Tên đăng nhập %s đã có" % username)
    return username


def set_password(username, password):
    if len(password) < MIN_PASSWORD:
        raise AuthError("Mật khẩu cần ít nhất %d ký tự" % MIN_PASSWORD)
    with connect() as conn:
        row = conn.execute("SELECT id FROM users WHERE username = ?", (normalize_username(username),)).fetchone()
        if not row:
            raise AuthError("Không có tài khoản %s" % username)
        conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(password), row["id"]))
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (row["id"],))  # đổi mật khẩu → đăng xuất mọi nơi


def delete_user(username):
    with connect() as conn:
        cur = conn.execute("DELETE FROM users WHERE username = ?", (normalize_username(username),))
        if not cur.rowcount:
            raise AuthError("Không có tài khoản %s" % username)


def list_users():
    with connect() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT username, display_name, created_at, last_login_at FROM users ORDER BY username")]


# ── đăng nhập / phiên ────────────────────────────────────────────────────────────────────────────────
def _token_hash(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def locked_for(ip, username):
    """Số giây còn bị khoá (0 = không khoá)."""
    key = (ip, normalize_username(username))
    now = time.time()
    recent = [t for t in _fails.get(key, []) if now - t < FAIL_WINDOW]
    if recent:
        _fails[key] = recent
    else:
        _fails.pop(key, None)
    if len(recent) >= MAX_FAILS:
        return max(0, int(recent[-1] + LOCK_SECONDS - now))
    return 0


def login(username, password, ip=""):
    """→ (token, user). Sai → AuthError (cùng một câu cho sai tên lẫn sai mật khẩu)."""
    username = normalize_username(username)
    if not username or not password:
        raise AuthError("Nhập tên đăng nhập và mật khẩu")
    with connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        ok = verify_password(password, row["password_hash"] if row else _DUMMY_HASH) and row is not None
        if not ok:
            _fails.setdefault((ip, username), []).append(time.time())
            raise AuthError("Sai tên đăng nhập hoặc mật khẩu")
        _fails.pop((ip, username), None)
        token = secrets.token_urlsafe(32)
        now = int(time.time())
        conn.execute("DELETE FROM sessions WHERE expires_at < ?", (now,))
        conn.execute("INSERT INTO sessions (token_hash, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
                     (_token_hash(token), row["id"], now, now + SESSION_SECONDS))
        conn.execute("UPDATE users SET last_login_at = ? WHERE id = ?", (_now_iso(), row["id"]))
    return token, _public(row)


def user_for_token(token):
    """Người dùng của phiên còn hạn, hoặc None."""
    if not token:
        return None
    with connect() as conn:
        row = conn.execute(
            "SELECT u.username, u.display_name FROM sessions s JOIN users u ON u.id = s.user_id "
            "WHERE s.token_hash = ? AND s.expires_at > ?", (_token_hash(token), int(time.time()))).fetchone()
    return _public(row) if row else None


def logout(token):
    if not token:
        return
    with connect() as conn:
        conn.execute("DELETE FROM sessions WHERE token_hash = ?", (_token_hash(token),))

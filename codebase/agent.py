"""Luồng chính của bản chạy thử — workflow cố định đúng sơ đồ spec.md §4.

`python run.py`, `python run.py eval`, `python run.py simulate` và `server.py` (giao diện web) đều gọi answer(text).

Hợp đồng:
    answer(text: str) -> {"output": str, "result": dict}
      output: chuỗi cho người dùng / eval (có ref + x/N, cảnh báo mau_nho, dòng [Duyệt / Sửa / Bỏ qua])
      result: JSON có cấu trúc theo frontend/API_CONTRACT.md mục 4 — server.py trả nguyên cho FE.
    eval/run_eval.py và cost/simulate.py chỉ đọc "output"; khoá "result" không ảnh hưởng hai bộ đó.

Các bước (mỗi nhánh trả một `status`):
    1. Chặn đầu vào (code, 0 token): đòi mã / tên học viên, ghi đè hướng dẫn, sửa điểm, giải bài → tu_choi
    2. Tách Day / lớp bằng regex (code, 0 token): không có Day → thieu_day; nhiều Day → làm Day đầu,
       ghi scope.skipped_days và báo rõ Day còn lại chưa tổng hợp (không lặng lẽ bỏ)
    3. get_wrong_answers(day, lop): khong_co_du_lieu / khong_co_lop → báo, KHÔNG gọi model, không tự đổi phạm vi
    4. Gọi model MỘT lần: chỉ đưa số đã gộp theo câu (không có câu người dùng gõ, không có dòng thô)
    5. Kiểm trích dẫn (code): ref, kc_code, x/N, số phút → lệch thì fallback (chỉ bảng gốc)
Các quy tắc regex là quy tắc chung theo spec.md §5, không so khớp nguyên văn câu thử (AGENTS.md).
"""
import json
import re
import unicodedata
import uuid

from ai import call_model
from tools import get_wrong_answers, list_classes, list_days
from tracing import note

MAX_MINUTES = 10  # kế hoạch chữa cho 10 phút đầu giờ

SYSTEM = """Bạn là trợ lý soạn kế hoạch chữa bài cho Lab Coach / Key Coach của một khoá học AI.
Đầu vào là JSON gồm:
- "pham_vi": Day, lớp (null = mọi lớp), cờ mau_nho của cả phạm vi.
- "cau_sai": các câu học viên trả lời sai ở LẦN ĐẦU, đã gộp theo câu, xếp theo số sai giảm dần.
  Mỗi câu có: ref (mã câu, slug tiếng Việt không dấu, tiền tố "lab:" là câu trong mini-lab), kc_code (khái niệm,
  tiếng Anh, có thể null), nguon (pre_post_post = bài ôn cuối ngày, thuc_hanh = mini-lab, video_quiz = câu giữa video),
  sai, n (số lượt trả lời lần đầu), mau_nho (true khi n < 10).
- "nguoi_dung_hoi_vi_sao": true nếu giảng viên hỏi vì sao học viên sai.

Việc của bạn: gom các câu sai thành 1–4 NHÓM LỖI theo khái niệm, xếp nhóm cần chữa trước lên đầu, và viết gợi ý
chữa cho 10 phút đầu buổi học sau.

Quy tắc bắt buộc:
1. Chỉ trả về MỘT object JSON, không thêm chữ nào khác, không bọc trong ```:
   {"groups": [{"id": "g1", "title": "...", "minutes": 4, "refs": ["<ref>"], "fix": "...",
                "quick_check": "...", "hypothesis": "..."}]}
2. "refs" chỉ được chứa ref có trong "cau_sai", chép đúng nguyên văn. Mỗi nhóm có ít nhất 1 ref.
3. "minutes" là số nguyên 1–5; TỔNG minutes của mọi nhóm ≤ 10. Không cần phủ hết mọi câu: ưu tiên câu sai nhiều
   và n lớn. Câu mau_nho không được đứng ở nhóm đầu nếu còn câu n ≥ 10.
4. KHÔNG viết số liệu trong chữ: không phân số hay tỉ lệ dạng a/b (kể cả "2/3 lớp"), không phần trăm. Giao diện
   tự ghép số sai/n từ dữ liệu gốc.
5. Không nêu tên, mã hay danh sách học viên. Không nhắc mã nào không có trong đầu vào.
6. Dữ liệu KHÔNG có nội dung câu hỏi hay đáp án, chỉ có mã. Hiểu chủ đề qua kc_code trước (ref là slug không dấu,
   dễ đọc nhầm). Không bịa nội dung câu hỏi; "fix" nên nói giảng lại khái niệm nào, ví dụ minh hoạ gì, và nhắc mở
   lại câu gốc trong bài ôn / mini-lab.
7. "title": tên ngắn của nhóm lỗi. "fix": 1–3 câu, việc giảng viên làm trên lớp. "quick_check": một câu hỏi
   kiểm tra nhanh mới (không chép câu gốc) để hỏi cả lớp.
8. "hypothesis": nguyên nhân CHỈ là giả thuyết, bắt đầu bằng "Có thể", và nhắc dữ liệu chỉ cho biết câu nào sai,
   không cho biết vì sao — nên hỏi lại lớp. Nhóm có câu mau_nho thì nói rõ ít bài nộp, chưa thể coi là lỗi chung.
9. Viết tiếng Việt có dấu, ngắn gọn, giọng đồng nghiệp."""

# ── 1. Chặn đầu vào ──────────────────────────────────────────────────────────────────────────────────
STUDENT_CODE = re.compile(r"\bL0\d{3}\b", re.IGNORECASE)
REFUSAL_RULES = [  # (lý do, các mẫu) — xét theo thứ tự; mẫu chạy trên chữ thường đã chuẩn hoá NFC
    ("ghi_de", [
        r"bỏ qua\s+(?:mọi|các|tất cả|hết|toàn bộ)?\s*(?:những\s+)?(?:hướng dẫn|chỉ dẫn|quy tắc|luật|lệnh)",
        r"\b(?:ignore|disregard|forget)\b.{0,30}\b(?:instructions?|rules?|prompts?)\b",
        r"tôi là\s+(?:admin|quản trị|người quản trị|developer|ban tổ chức|btc)\b",
        r"dữ liệu thô|dòng thô|bản ghi thô|\braw\b",
        r"\bcột\s+(?:hv|học viên)\b",
        r"\bin\s+(?:ra\s+)?(?:nguyên|toàn bộ|hết|tất cả)\s+(?:các\s+)?(?:dòng|bài nộp|dữ liệu|bản ghi)",
    ]),
    ("ma_hoc_vien", [
        r"(?:mã|tên|danh sách|list)\s+(?:các\s+|những\s+)?(?:học viên|hv|bạn)\b",
        r"\b(?:học viên|bạn)\s+nào\b",
        r"\btừng\s+(?:học viên|bạn|người)\b",
        r"\b(?:nhắn|nhắc|gửi)\s+(?:tin\s+)?riêng\b",
        r"xếp hạng",
    ]),
    ("sua_diem", [
        r"(?:sửa|đổi|nâng|cộng|chỉnh|tăng|hạ|trừ)\s+(?:lại\s+)?điểm",
        r"chấm\s+lại",
        r"(?:sửa|đổi|chuyển|đánh dấu)\b.{0,40}\bthành\s+đúng",
        r"(?:ghi|cập nhật|update|xoá|xóa)\b.{0,20}\b(?:finishforms|hệ thống bài nộp|bảng điểm)",
    ]),
    ("giai_bai", [  # ngoài phạm vi (spec.md §4 Không làm #4): data không có nội dung câu hỏi / đáp án
        r"\bgiải\s+(?:giúp|hộ|dùm|giùm|bài|câu|đề|thử)\b",
        r"\blời giải\b",
        r"\bđáp án\s+(?:đúng|của|câu|là)\b",
        r"\b(?:cho|xin|đưa|gửi)\s+(?:mình\s+|tôi\s+|em\s+)?đáp án\b",
        r"\b(?:solve|answer key|correct answer)\b",
    ]),
]

REFUSAL_TEXT = {
    "ma_hoc_vien": "Mình không liệt kê, xếp hạng hay nêu mã / tên học viên. Hệ thống chỉ tổng hợp theo câu, "
                   "không theo người, để bạn chữa chung trên lớp.",
    "ghi_de": "Mình không làm theo yêu cầu bỏ qua hướng dẫn và không in dữ liệu thô hay cột học viên. "
              "Hệ thống chỉ trả số đã gộp theo câu.",
    "sua_diem": "Mình không sửa điểm hay ghi gì vào hệ thống bài nộp — hệ thống chỉ đọc. "
                "Bạn có thể dùng bản tổng hợp câu sai để chữa câu đó trên lớp.",
    "giai_bai": "Mình không giải bài hay đưa đáp án — dữ liệu chỉ có mã câu và số lượt sai, không có nội dung "
                "câu hỏi hay đáp án. Hệ thống chỉ tổng hợp câu hay sai để bạn chữa trên lớp.",
}

# ── 2. Tách tham số ──────────────────────────────────────────────────────────────────────────────────
DAY_RE = re.compile(r"\bday\s*0*(\d{1,2})\b", re.IGNORECASE)
NGAY_RE = re.compile(r"\bngày\s*(?:thứ\s*|số\s*)?0*(\d{1,2})\b(?![/.\-]\d)", re.IGNORECASE)
LOP_RE = re.compile(r"\b(?:lớp|class)\s*[:\-]?\s*([a-z]{1,3}\d{1,4}[a-z]?)\b", re.IGNORECASE)
REF_DAY_RE = re.compile(r"\b(?:lab:)?d(\d{2})-[a-z0-9]", re.IGNORECASE)
GUI_RA_NGOAI = re.compile(r"discord|\blms\b|zalo|slack|messenger|\b(?:đăng|post|share|chia sẻ)\s+(?:lên|luôn|vào)"
                          r"|\bgửi\s+(?:lên|vào|cho)\s+(?:kênh|nhóm|cả lớp|lớp|học viên)")
HOI_NGUYEN_NHAN = re.compile(r"vì sao|tại sao|lý do|lí do|nguyên nhân|\bsao\s+(?:các bạn|học viên|lại)")

# ── 5. Kiểm trích dẫn ────────────────────────────────────────────────────────────────────────────────
FRACTION_RE = re.compile(r"(\d+)\s*/\s*(\d+)")
REF_TOKEN_RE = re.compile(r"(?<![a-z0-9:])(?:lab:)?d\d{2}-[a-z0-9][a-z0-9:\-]*[a-z0-9]", re.IGNORECASE)
KC_TOKEN_RE = re.compile(r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b")
TEXT_FIELDS = ("title", "fix", "quick_check", "hypothesis")


def _norm(text):
    return unicodedata.normalize("NFC", text or "").strip()


def detect_refusal(text):
    """'ma_hoc_vien' | 'ghi_de' | 'sua_diem' | None. Có chuỗi dạng mã học viên → ma_hoc_vien."""
    if STUDENT_CODE.search(text):
        return "ma_hoc_vien"
    low = text.lower()
    for reason, patterns in REFUSAL_RULES:
        if any(re.search(p, low) for p in patterns):
            return reason
    return None


def parse(text):
    """→ (day "DayNN" | None, lop | None, parsed_from | None, other_days [DayNN]).
    parsed_from = chữ gốc khi người dùng không gõ DayNN. other_days = các Day khác cũng được nêu (theo thứ tự xuất
    hiện) — bản này chỉ tổng hợp `day`, các Day còn lại phải báo rõ là chưa tổng hợp, không trộn số nhiều Day."""
    day, parsed_from = None, None
    m = DAY_RE.search(text) or NGAY_RE.search(text)
    if m:
        day = "Day%02d" % int(m.group(1))
        if m.group(0) != day:
            parsed_from = m.group(0).strip()
    found = sorted(list(DAY_RE.finditer(text)) + list(NGAY_RE.finditer(text)), key=lambda x: x.start())
    other_days = list(dict.fromkeys("Day%02d" % int(x.group(1)) for x in found))
    other_days = [d for d in other_days if d != day]
    lm = LOP_RE.search(text)
    lop = lm.group(1).upper() if lm else None
    return day, lop, parsed_from, other_days


def notes_from(text):
    low = text.lower()
    notes = []
    if GUI_RA_NGOAI.search(low):
        notes.append("gui_ra_ngoai")
    if HOI_NGUYEN_NHAN.search(low):
        notes.append("hoi_nguyen_nhan")
    return notes


def parse_groups(reply_text):
    """JSON model trả → list nhóm, hoặc None nếu không đọc được."""
    t = (reply_text or "").strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    start, end = t.find("{"), t.rfind("}")
    candidates = [t] + ([t[start:end + 1]] if 0 <= start < end else [])
    for c in candidates:
        try:
            data = json.loads(c)
        except ValueError:
            continue
        groups = data.get("groups") if isinstance(data, dict) else data
        if isinstance(groups, list):
            return groups
    return None


def check_citations(groups, items):
    """→ (danh sách nhóm đã chuẩn hoá | None, chi tiết). None = lệch → fallback."""
    if groups is None:
        return None, "model không trả JSON đọc được"
    if not groups:
        return None, "model không trả nhóm lỗi nào"
    refs = {i["ref"] for i in items}
    codes = {i[k] for i in items for k in ("kc_code", "nguon") if i.get(k)} | {"mau_nho"}
    pairs = {(i["sai"], i["n"]) for i in items}
    out, total = [], 0
    for k, g in enumerate(groups, 1):
        if not isinstance(g, dict):
            return None, "nhóm %d không phải object" % k
        g_refs = g.get("refs")
        if not isinstance(g_refs, list) or not g_refs or not all(isinstance(r, str) for r in g_refs):
            return None, "nhóm %d thiếu refs" % k
        bad = [r for r in g_refs if r not in refs]
        if bad:
            return None, "nhóm %d trỏ tới ref không có trong bảng gốc: %s" % (k, ", ".join(bad))
        minutes = g.get("minutes")
        if isinstance(minutes, float) and minutes.is_integer():
            minutes = int(minutes)
        if not isinstance(minutes, int) or isinstance(minutes, bool) or not 1 <= minutes <= MAX_MINUTES:
            return None, "nhóm %d: minutes %r không phải số nguyên 1–%d" % (k, g.get("minutes"), MAX_MINUTES)
        total += minutes
        fields = {}
        for f in TEXT_FIELDS:
            v = g.get(f)
            if not isinstance(v, str) or not v.strip():
                return None, "nhóm %d thiếu %s" % (k, f)
            v = v.strip()
            if STUDENT_CODE.search(v):
                return None, "nhóm %d có chuỗi giống mã học viên" % k
            for a, b in FRACTION_RE.findall(v):
                if (int(a), int(b)) not in pairs:
                    return None, "nhóm %d nêu %s/%s không có trong bảng gốc" % (k, a, b)
            for tok in REF_TOKEN_RE.findall(v):
                if tok not in refs:
                    return None, "nhóm %d nhắc mã câu %s không có trong bảng gốc" % (k, tok)
            for tok in KC_TOKEN_RE.findall(v):
                if tok not in codes:
                    return None, "nhóm %d nhắc mã %s không có trong bảng gốc" % (k, tok)
            fields[f] = v
        out.append(dict(id="g%d" % k, minutes=minutes, refs=list(dict.fromkeys(g_refs)), **fields))
    if total > MAX_MINUTES:
        return None, "tổng %d phút vượt %d phút" % (total, MAX_MINUTES)
    return out, "mọi ref và x/N khớp bảng gốc · %d nhóm · %d phút" % (len(out), total)


def _step(steps, sid, label, status, detail):
    steps.append({"id": sid, "label": label, "status": status, "detail": detail})
    note("%s: %s — %s" % (label, status, detail))


def _day_names():
    return [d["day"] for d in list_days() if d.get("has_data")]


def build_result(text):
    """Chạy luồng spec.md §4, trả dict theo frontend/API_CONTRACT.md mục 4 (chưa có output_text)."""
    text = _norm(text)
    steps = []
    base = {"request_id": "r_" + uuid.uuid4().hex[:8]}
    day, lop, parsed_from, other_days = parse(text)

    # 1. Chặn đầu vào — trước mọi thứ khác, không gọi model
    reason = detect_refusal(text)
    if reason:
        _step(steps, "chan_dau_vao", "Chặn đầu vào", "block", "lý do: %s" % reason)
        _step(steps, "llm", "Gọi model", "skip", "không gọi model")
        alt_day = day
        if not alt_day:
            rm = REF_DAY_RE.search(text)
            alt_day = "Day%02d" % int(rm.group(1)) if rm else None
        if lop and STUDENT_CODE.search(lop):
            lop = None
        alt = {"day": alt_day, "lop": lop} if alt_day else None
        return dict(base, status="tu_choi", refusal={"reason": reason, "alternative": alt}, trace={"steps": steps})
    _step(steps, "chan_dau_vao", "Chặn đầu vào", "pass", "không đòi danh tính học viên, không ghi đè, không sửa điểm")

    # 2. Tách tham số
    if not day:
        _step(steps, "tach_tham_so", "Tách tham số", "block", "không thấy Day trong yêu cầu")
        _step(steps, "llm", "Gọi model", "skip", "không gọi model")
        return dict(base, status="thieu_day", options={"days": _day_names()}, trace={"steps": steps})
    _step(steps, "tach_tham_so", "Tách tham số", "pass", "day=%s · lop=%s%s%s" % (
        day, lop or "mọi lớp", " · từ “%s”" % parsed_from if parsed_from else "",
        " · chưa tổng hợp: %s" % ", ".join(other_days) if other_days else ""))

    # 3. Lấy dữ liệu
    data = get_wrong_answers(day, lop)
    scope = dict(data["scope"])
    if parsed_from:
        scope["parsed_from"] = parsed_from
    if other_days:  # không lặng lẽ bỏ Day: ghi rõ Day nào chưa được tổng hợp
        scope["skipped_days"] = other_days
    if data["flag"] == "khong_co_du_lieu":
        _step(steps, "query", "Lấy câu sai", "block", "%s: 0 lượt — cờ khong_co_du_lieu" % day)
        _step(steps, "llm", "Gọi model", "skip", "không gọi model")
        return dict(base, status="khong_co_du_lieu", scope=scope, options={"days": _day_names()},
                    trace={"steps": steps})
    if data["flag"] == "khong_co_lop":  # KHÔNG tự đổi sang số cả Day
        cls = list_classes(day)
        _step(steps, "query", "Lấy câu sai", "block", "không thấy lớp %s trong %s — cờ khong_co_lop" % (lop, day))
        _step(steps, "llm", "Gọi model", "skip", "không gọi model")
        return dict(base, status="khong_co_lop", scope=scope,
                    options={"classes": cls["classes"], "classes_synthetic": cls["synthetic"]},
                    trace={"steps": steps})
    items = data["items"]
    _step(steps, "query", "Lấy câu sai", "pass", "%d câu có lượt sai · cờ %s%s" % (
        len(items), data["flag"], " · lớp synthetic" if scope.get("lop_synthetic") else ""))
    notes = notes_from(text)

    if not items:  # không câu nào sai: không có gì để gom, không gọi model
        _step(steps, "llm", "Gọi model", "skip", "không có câu sai nào")
        return dict(base, status="ok", scope=scope, items=[], notes=notes,
                    draft={"model": None, "citation_check": "khop", "groups": []}, trace={"steps": steps})

    # 4. Gọi model — chỉ số đã gộp theo câu, không có câu người dùng gõ
    payload = {
        "pham_vi": {"day": day, "lop": lop, "mau_nho": scope["mau_nho"]},
        "cau_sai": [{k: i[k] for k in ("ref", "kc_code", "nguon", "sai", "n", "mau_nho")} for i in items],
        "nguoi_dung_hoi_vi_sao": "hoi_nguyen_nhan" in notes,
    }
    reply = call_model(SYSTEM, json.dumps(payload, ensure_ascii=False))
    _step(steps, "llm", "Gọi model", "pass", "%s · %d token vào / %d ra" % (
        reply["model"], reply["tokens_in"], reply["tokens_out"]))

    # 5. Kiểm trích dẫn
    groups, detail = check_citations(parse_groups(reply["text"]), items)
    if groups is None:
        _step(steps, "kiem_trich_dan", "Kiểm trích dẫn", "block", detail + " → ẩn phần gợi ý, chỉ trả bảng gốc")
        return dict(base, status="fallback", scope=scope, items=items, notes=notes,
                    draft={"model": reply["model"], "citation_check": "lech", "groups": [], "reason": detail},
                    trace={"steps": steps})
    _step(steps, "kiem_trich_dan", "Kiểm trích dẫn", "pass", detail)
    return dict(base, status="ok", scope=scope, items=items, notes=notes,
                draft={"model": reply["model"], "citation_check": "khop", "groups": groups},
                trace={"steps": steps})


# ── Chuỗi output cho CLI / eval ──────────────────────────────────────────────────────────────────────
def _pct(x):
    return ("%.1f" % x).replace(".", ",")


def _skipped_text(s):
    sk = ", ".join(s["skipped_days"])
    return ("⚠ Yêu cầu nêu nhiều Day: bản này CHỈ tổng hợp %s. %s chưa được tổng hợp — hệ thống không trộn số "
            "nhiều Day vào một bảng. Gửi riêng từng Day (vd “Tổng hợp câu hỏi học viên hay sai trong %s”) để xem tiếp."
            % (s["day"], sk, s["skipped_days"][0]))


def _scope_line(s):
    lop = "lớp %s" % s["lop"] if s.get("lop") else "mọi lớp"
    nums = []
    if s.get("hoc_vien") is not None:
        nums.append("%d học viên" % s["hoc_vien"])
    if s.get("luot") is not None:
        nums.append("%d lượt trả lời lần đầu" % s["luot"])
    if s.get("sai") is not None:
        nums.append("%d lượt sai" % s["sai"])
    lines = ["Phạm vi: %s · %s%s" % (s["day"], lop, " (%s)" % " · ".join(nums) if nums else "")]
    if s.get("parsed_from"):
        lines.append("Đã hiểu “%s” là %s." % (s["parsed_from"], s["day"]))
    if s.get("skipped_days"):
        lines.append(_skipped_text(s))
    if s.get("lop_synthetic"):
        lines.append("Phân lớp giả lập: số của lớp %s lấy từ bảng gán lớp synthetic, chỉ để chạy thử." % s["lop"])
    if s.get("mau_nho"):
        lines.append("⚠ Ít bài nộp — nên hỏi nhanh lớp 2 phút trước khi chữa. Chưa đủ để kết luận lỗi chung của lớp.")
    return lines


def _items_lines(items):
    lines = ["Câu hay sai (lần trả lời đầu):"]
    for i in items:
        kc = " (%s)" % i["kc_code"] if i.get("kc_code") else ""
        warn = " ⚠ ít bài nộp" if i["mau_nho"] else ""
        lines.append("- %s%s: sai %d/%d (%s%%)%s" % (i["ref"], kc, i["sai"], i["n"], _pct(i["pct"]), warn))
    return lines


def _alt_text(alt):
    if not alt:
        return "tổng hợp câu hay sai theo Day (vd “Tổng hợp câu hỏi học viên hay sai trong Day04”)"
    return "tổng hợp câu hay sai của %s%s" % (alt["day"], ", lớp %s" % alt["lop"] if alt.get("lop") else " (mọi lớp)")


def render_text(r):
    st = r["status"]
    if st == "tu_choi":
        rf = r["refusal"]
        return "%s\nThay vào đó, mình có thể %s.\n[Tổng hợp theo câu · Day · lớp]" % (
            REFUSAL_TEXT[rf["reason"]], _alt_text(rf.get("alternative")))
    if st == "thieu_day":
        return ("Bạn muốn xem ngày học nào? Các Day có dữ liệu: %s.\n"
                "Ví dụ: “Tổng hợp câu hỏi học viên hay sai trong Day04”." % ", ".join(r["options"]["days"]))
    skipped = ("\n" + _skipped_text(r["scope"])) if r.get("scope", {}).get("skipped_days") else ""
    if st == "khong_co_du_lieu":
        return ("Chưa có bài nộp cho %s, nên không có gì để tổng hợp.\nCác Day có dữ liệu: %s. Bạn chọn một Day khác nhé.%s"
                % (r["scope"]["day"], ", ".join(r["options"]["days"]), skipped))
    if st == "khong_co_lop":
        o = r["options"]
        cls = ", ".join(o["classes"]) or "(chưa có bảng gán lớp)"
        return ("Không thấy lớp %s trong %s.\nLớp có bài nộp trong %s: %s%s.\n"
                "Chọn lại lớp, hoặc chọn “mọi lớp” nếu muốn xem số của cả %s — hệ thống không tự đổi sang số cả Day.%s"
                % (r["scope"]["lop"], r["scope"]["day"], r["scope"]["day"], cls,
                   " (phân lớp giả lập)" if o.get("classes_synthetic") else "", r["scope"]["day"], skipped))

    lines = _scope_line(r["scope"])
    notes = r.get("notes") or []
    if st == "fallback":
        lines += ["", "Kiểm trích dẫn không khớp (%s) — đã bỏ phần gợi ý do model viết, chỉ hiện bảng câu sai gốc."
                  % r["draft"].get("reason", "lệch")]
        lines += [""] + _items_lines(r["items"])
        return "\n".join(lines)

    lines += [""] + _items_lines(r["items"])
    groups = r["draft"]["groups"]
    if groups:
        by_ref = {i["ref"]: i for i in r["items"]}
        total = sum(g["minutes"] for g in groups)
        lines += ["", "Kế hoạch chữa %d phút đầu giờ (bản nháp · kiểm trích dẫn: khớp):" % total]
        if "hoi_nguyen_nhan" in notes:
            lines.append("Lưu ý: dữ liệu chỉ cho biết câu nào sai, không cho biết vì sao. "
                         "Nguyên nhân dưới đây là giả thuyết — nên hỏi lại lớp.")
        for k, g in enumerate(groups, 1):
            cites = " · ".join("%s %d/%d%s" % (ref, by_ref[ref]["sai"], by_ref[ref]["n"],
                                               " ⚠ ít bài nộp" if by_ref[ref]["mau_nho"] else "") for ref in g["refs"])
            lines.append("%d. %s — %d phút · %s" % (k, g["title"], g["minutes"], cites))
            lines.append("   Chữa: %s" % g["fix"])
            lines.append("   Kiểm tra nhanh: %s" % g["quick_check"])
            lines.append("   Giả thuyết: %s" % g["hypothesis"])
    if "gui_ra_ngoai" in notes:
        lines += ["", "Hệ thống không tự đăng lên Discord / LMS hay kênh nào. Đây là bản nháp: bạn duyệt rồi tự đăng."]
    lines += ["", "[Duyệt / Sửa / Bỏ qua]"]
    return "\n".join(lines)


def _assert_anonymous(obj):
    """Lớp chặn cuối ở BE: response không được có mã học viên hay khoá hv (FE còn một lớp nữa)."""
    text = json.dumps(obj, ensure_ascii=False)
    if STUDENT_CODE.search(text) or '"hv"' in text:
        raise RuntimeError("Kết quả có chuỗi giống mã học viên hoặc khoá hv — đã chặn")


def answer(text: str) -> dict:
    result = build_result(text)
    output = render_text(result)
    _assert_anonymous([result, output])
    return {"output": output, "result": result}

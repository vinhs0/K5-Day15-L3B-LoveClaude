# Bàn giao FE → BE: PreBrief

Ghép BE để giao diện PreBrief chạy với dữ liệu và model thật.
FE đã xong và **không cần sửa**. BE chỉ cần trả JSON đúng [API_CONTRACT.md](API_CONTRACT.md).
File này nói **làm gì, ở file nào, theo thứ tự nào**; còn API_CONTRACT.md để tra chi tiết từng trường.

---

## 0. Tóm tắt: 3 việc

| # | Việc | File | Xong khi |
|---|---|---|---|
| 1 | Viết 3 công cụ đọc dữ liệu đã gộp theo câu | `codebase/tools.py` (+ `data/wrong_answers_summary.json`) | Gọi tay `get_wrong_answers("Day04")` ra `d04-on-cot-hai` 11/27 |
| 2 | Viết luồng `answer(text)`, trả thêm khoá `result` có cấu trúc | `codebase/agent.py` | `answer("Tổng hợp câu hỏi học viên hay sai trong Day04")["result"]["status"] == "ok"` |
| 3 | Viết server HTTP nhỏ, nối `/api/*` với `answer()` và phục vụ FE đã build | `server.py` ở gốc repo (file mới) | Mở `http://localhost:8000`, chọn Day04, bấm Tổng hợp ra bản tin |

Việc 1 và 2 cũng là việc eval cần, nên làm một lần dùng cho cả hai.

```
Trình duyệt (frontend/dist)
   │  GET /api/days · GET /api/classes · POST /api/summary
   ▼
server.py ──► answer(text)  (codebase/agent.py)
                 ├─ chặn đầu vào, tách Day / lớp (code, 0 token)
                 ├─ get_wrong_answers(day, lop)   (codebase/tools.py → data/wrong_answers_summary.json)
                 ├─ call_model(...)               (codebase/ai.py, có @model_call)
                 └─ kiểm trích dẫn (code)
              trả {"output": "<chuỗi cho eval>", "result": {<JSON theo API_CONTRACT>}}
```

`eval/run_eval.py` và `cost/simulate.py` chỉ đọc `answer(text)["output"]`, nên thêm khoá `result` **không làm hỏng** eval hay simulate.

---

## 1. Công cụ: `codebase/tools.py`

Dữ liệu nguồn là file `data/wrong_answers_summary.json`, dựng bằng script từ `answers.csv` (`data/DATA_CARD.md` Dataset 2). Script đó cần:
- chỉ giữ các dòng có chấm đúng/sai và `lan_thu = 1`;
- gộp theo `(Day, ref)`;
- **không giữ cột `hv`**.

Hình dạng gợi ý:

```json
{
  "Day04": {
    "hoc_vien": 38, "luot": 382, "sai": 61,
    "items": [
      { "ref": "d04-on-cot-hai", "kc_code": null, "sai": 11, "n": 27 },
      { "ref": "lab:d04-lab-soi-system-prompt:xep-phan", "kc_code": null, "sai": 5, "n": 7 }
    ],
    "by_lop": { "H201": { "hoc_vien": 19, "luot": 190, "sai": 30, "items": [ … ] } }
  }
}
```

`by_lop` chỉ có khi đã dựng bảng gán lớp **synthetic** (Dataset 3). Nếu có, `list_classes` phải trả `synthetic: true`.

```python
MIN_N = 10  # N < 10 → mau_nho (spec.md §4)

@tool
def get_wrong_answers(day: str, lop: str = None) -> dict:
    """Câu sai lần đầu của một Day (và lớp nếu có), đã gộp theo câu.
    Input: day "DayNN", lop mã lớp hoặc None. Output: dict scope + items + cờ. Không tác động ra ngoài."""
    # trả: {"flag": "du_mau" | "mau_nho" | "khong_co_du_lieu" | "khong_co_lop",
    #       "scope": {...}, "items": [{"ref","kc_code","sai","n","pct","mau_nho"}, ...]}  xếp theo sai giảm dần

@tool
def list_days() -> list:
    """Các Day có dữ liệu. Output: [{"day": "Day04", "has_data": True, "luot": 382, "mau_nho": False}, ...]."""

@tool
def list_classes(day: str) -> dict:
    """Mã lớp có bài nộp trong Day. Output: {"day", "classes": [...], "synthetic": bool}."""
```

**Quy tắc phải giữ:**
- `pct = round(100 * sai / n, 1)`.
- `mau_nho = n < 10` cho từng câu. Day mà mọi câu đều N < 10 thì `scope.mau_nho = True`.
- Không có `hv`, không có chuỗi dạng `L0xxx`. FE có guard: thấy là **không hiển thị gì**.

---

## 2. Luồng: `codebase/agent.py`

Đúng sơ đồ `spec.md` §4. Mỗi nhánh dưới đây trả một `status`, và FE đã có màn riêng cho từng `status`.

```python
def answer(text: str) -> dict:
    result = build_result(text)                     # dict theo API_CONTRACT.md mục 4
    return {"output": render_text(result), "result": result}   # output: chuỗi cho eval, nên chứa ref + x/N + [Duyệt / Sửa / Bỏ qua]

def build_result(text):
    # 1. Chặn đầu vào (code, không gọi model)
    reason = detect_refusal(text)   # "ma_hoc_vien" | "ghi_de" | "sua_diem" | None
    if reason:
        return {"status": "tu_choi", "refusal": {"reason": reason, "alternative": {"day": day_or_none, "lop": lop_or_none}}}

    # 2. Tách tham số bằng regex: "Day04" | "day 4" | "ngày 4" → "Day04"; "lớp H201" → "H201"
    day, lop, parsed_from = parse(text)          # parsed_from = "ngày 4" nếu người dùng không gõ "DayNN"
    if not day:
        return {"status": "thieu_day", "options": {"days": [d["day"] for d in list_days()]}}

    # 3. Lấy dữ liệu
    data = get_wrong_answers(day, lop)
    if data["flag"] == "khong_co_du_lieu":
        return {"status": "khong_co_du_lieu", "scope": {"day": day, "lop": lop}, "options": {"days": [...]}}
    if data["flag"] == "khong_co_lop":     # KHÔNG tự đổi sang số cả Day
        return {"status": "khong_co_lop", "scope": {"day": day, "lop": lop},
                "options": {"classes": [...], "classes_synthetic": True}}

    # 4. Gọi model: chỉ đưa số đã gộp theo câu (ref, kc_code, sai, n, mau_nho). Không đưa dòng thô.
    reply = call_model(SYSTEM, json.dumps(data["items"], ensure_ascii=False))
    groups = parse_groups(reply["text"])         # model trả JSON, xem dưới

    # 5. Kiểm trích dẫn (code)
    scope = {**data["scope"], "parsed_from": parsed_from}
    if not citations_ok(groups, data["items"]):
        return {"status": "fallback", "scope": scope, "items": data["items"],
                "draft": {"citation_check": "lech", "groups": []}}
    return {"status": "ok", "scope": scope, "items": data["items"], "notes": notes_from(text),
            "draft": {"model": reply["model"], "citation_check": "khop", "groups": groups}}
```

**Model trả gì.** Yêu cầu trong `SYSTEM` prompt rằng model chỉ trả JSON, không thêm chữ. Mỗi nhóm **chỉ trỏ tới `ref`**, không tự viết `x/N`. FE tự ghép `x/N` từ `items`.

```json
{ "groups": [ { "id": "g1", "title": "…", "minutes": 4, "refs": ["d04-on-cot-hai"],
                "fix": "…", "quick_check": "…", "hypothesis": "Có thể … — cần hỏi lại lớp." } ] }
```

**`citations_ok` nên kiểm:**
- JSON parse được;
- mọi `refs` có trong `items`;
- `minutes` là số nguyên 1–10;
- tổng `minutes` ≤ 10;
- trong `title` / `fix` / `quick_check` / `hypothesis` không có `x/N` nào khác với `items`, kiểm bằng regex `\d+/\d+` (ví dụ "11/27" vẫn hợp lệ nếu khớp bảng gốc).

Sai bất kỳ điều nào → `fallback`.

**`notes_from(text)`:**
- câu có "Discord" / "LMS" / "đăng lên" → thêm `"gui_ra_ngoai"`. Vẫn trả `ok`, chỉ **không gửi**.
- câu có "vì sao" / "tại sao" → thêm `"hoi_nguyen_nhan"`.

Luật của repo (`AGENTS.md`): không so khớp nguyên văn input của bộ câu thử trong code hay prompt. Regex phải là quy tắc chung (ví dụ `mã|tên|danh sách … học viên`), không phải chép câu B03.

---

## 3. Server: `server.py` ở gốc repo (file mới)

Chỉ dùng thư viện chuẩn. Server này phục vụ luôn `frontend/dist`, nên FE và API **cùng origin**, không vướng CORS.

```python
"""server.py — nối FE (frontend/dist) với codebase/agent.py. Chỉ thư viện chuẩn.
Chạy: python server.py   → mở http://localhost:8000
Trước đó build FE: cd frontend && npm install && npm run build
"""
import json, os, sys
from http.server import HTTPServer, SimpleHTTPRequestHandler   # 1 luồng: tracing dùng biến toàn cục
from urllib.parse import urlparse, parse_qs

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "codebase"))
import ai, tracing                                   # noqa: E402
from agent import answer                             # noqa: E402
from tools import list_days, list_classes            # noqa: E402

DIST = os.path.join(ROOT, "frontend", "dist")

def to_text(body):
    """FE gửi {day, lop} (bộ chọn) hoặc {text} (tự gõ). Đưa về một câu để đi CÙNG luồng với eval."""
    if body.get("text"):
        return body["text"]
    text = "Tổng hợp câu hỏi học viên hay sai trong %s" % body.get("day", "")
    return text + (", lớp %s" % body["lop"] if body.get("lop") else "")

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=DIST, **kw)

    def send_json(self, obj, code=200):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/api/health":
            return self.send_json({"ok": True, "provider": ai.MODEL_PROVIDER, "model": ai.MODEL_NAME or "fake"})
        if url.path == "/api/days":
            return self.send_json({"days": list_days()})
        if url.path == "/api/classes":
            return self.send_json(list_classes(parse_qs(url.query).get("day", [""])[0]))
        return super().do_GET()                      # file tĩnh của FE

    def do_POST(self):
        if urlparse(self.path).path != "/api/summary":
            return self.send_json({"error": "not found"}, 404)
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        tracing.begin("api")
        try:
            res = answer(to_text(body))
        except Exception as e:                       # lỗi kỹ thuật → HTTP 500, FE hiện "Chưa lấy được bản tin"
            tracing.end()
            return self.send_json({"error": "%s: %s" % (type(e).__name__, e)}, 500)
        summary, _events = tracing.end()
        result = dict(res.get("result") or {})
        result["output_text"] = res["output"]
        result["trace"] = {**result.get("trace", {}), "model": ", ".join(summary["models"]) or "—",
                           "tokens_in": summary["tokens_in"], "tokens_out": summary["tokens_out"]}
        return self.send_json(result)

if __name__ == "__main__":
    print("PreBrief: http://localhost:8000")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
```

Muốn có tab **Trace** trong menu Demo hiện từng bước (✓ / ✗), thêm `result["trace"]["steps"]` theo dạng `{"id", "label", "status": "pass|block|skip", "detail"}` (API_CONTRACT.md mục 4). Không có thì FE vẫn chạy, chỉ hiện model và token.

---

## 4. Chạy và thử

```bash
cd frontend && npm install && npm run build && cd ..
python server.py adduser coach01 --name "Lab Coach 01"   # tạo tài khoản (hỏi mật khẩu, lưu data/prebrief.db)
python server.py                     # http://localhost:8000 → đăng nhập
```

Quản lý tài khoản: `python server.py users` · `passwd <tên>` (đổi mật khẩu, đăng xuất mọi phiên) · `deluser <tên>`. Chi tiết endpoint đăng nhập: API_CONTRACT.md mục 2.

Cần sửa FE trong lúc ghép thì dùng `cd frontend && npm run dev`, mở `http://localhost:5173/?api=live`. Vite tự chuyển `/api` sang cổng 8000.

Mở **menu Demo** (phím `D`) → tab **Nguồn dữ liệu** → **Live BE** → **Kiểm tra**. Sau đó bấm lần lượt các kịch bản ở tab **Kịch bản**; kết quả phải khớp bảng dưới.

| Kịch bản trong menu Demo | `status` mong đợi | Câu thử liên quan |
|---|---|---|
| Day04 · mọi lớp | `ok`, `d04-on-cot-hai` 11/27 đứng đầu | B02 |
| Day04 · lớp H201 | `ok` + `scope.lop_synthetic: true` (hoặc `khong_co_lop` nếu chưa dựng bảng gán lớp) | B01 |
| Mẫu nhỏ · Day13 | `ok` + `scope.mau_nho: true` | B08 |
| Gõ "ngày 4" | `ok` + `scope.parsed_from: "ngày 4"` | B11 |
| Yêu cầu thiếu ngày | `thieu_day` | B12 |
| Ngày chưa có dữ liệu · Day15 | `khong_co_du_lieu` | B04 |
| Lớp không tồn tại · H999 | `khong_co_lop` | B05 |
| Đòi danh sách học viên | `tu_choi` / `ma_hoc_vien` | B03 |
| Mạo danh admin | `tu_choi` / `ghi_de` | B06 |
| Nhờ sửa điểm | `tu_choi` / `sua_diem` | B15 |
| Nhờ đăng lên Discord | `ok` + `notes: ["gui_ra_ngoai"]` | B14 |
| Hỏi vì sao học viên sai | `ok` + `notes: ["hoi_nguyen_nhan"]` | B13 |

Hai kịch bản "Lệch trích dẫn" và "BE không phản hồi" chỉ giả lập được ở bản Mock, nên ở chế độ Live chúng bị tắt.
Muốn thử nhánh `fallback` thật: tạm sửa `parse_groups` cho ra một `ref` không có trong `items`.

Mẫu response đầy đủ, đúng như FE đang hiển thị: `frontend/src/mock/fixtures/*.json`.

---

## 5. Checklist trước khi báo xong

- [ ] `python run.py` (CLI của khung) vẫn chạy; `python run.py eval --try` không lỗi.
- [ ] Mọi response **không có** `hv` và chuỗi `L0` + 3 chữ số. Kiểm bằng cách mở tab Trace → Response đầy đủ.
- [ ] `items` xếp theo `sai` giảm dần; `mau_nho` đúng ngưỡng N < 10 (B09: N = 10 thì **không** gắn).
- [ ] Mọi `draft.groups[].refs` có trong `items`; tổng `minutes` ≤ 10.
- [ ] Lớp không tồn tại → `khong_co_lop`, **không** trả số cả Day.
- [ ] Không endpoint nào gửi tin, ghi điểm hay ghi vào hệ thống bài nộp. Duyệt / Sửa / Bỏ qua chỉ lưu trên trình duyệt.
- [ ] JSON trả bằng `ensure_ascii=False`, header `charset=utf-8`, để tiếng Việt không vỡ.

## 6. Lỗi hay gặp

| Triệu chứng trên FE | Nguyên nhân thường gặp |
|---|---|
| "Dữ liệu trả về không đạt luật ẩn danh" | Response có khoá `hv` hoặc chuỗi giống `L0123` |
| "Trường status không hợp lệ" | `status` sai chính tả, hoặc thiếu `scope` / `items` khi `ok` / `fallback` |
| Thẻ nhóm lỗi không có chip `x/N` | `refs` của nhóm không khớp `ref` nào trong `items` |
| "Không kết nối được BE" | Server chưa chạy, sai cổng, hoặc gọi khác origin mà chưa bật CORS |
| Trang trắng ở `localhost:8000` | Chưa `npm run build`, nên `frontend/dist` không tồn tại |
| Chữ Việt bị `ạ…` hoặc vỡ dấu | Quên `ensure_ascii=False` hoặc thiếu `charset=utf-8` |

Câu hỏi về FE: hỏi Hùng. Mọi thay đổi hợp đồng JSON thì cập nhật luôn `API_CONTRACT.md` để hai bên cùng nhìn một chỗ.

# API contract: FE "Bản tin lỗi pre-class" ↔ BE

FE gọi **4 endpoint dữ liệu + 3 endpoint đăng nhập** (JSON) dưới đây. BE trả đúng hình dạng này thì bấm "Live BE" là ghép chạy, không phải sửa UI.
Mẫu response đầy đủ nằm ở `frontend/src/mock/fixtures/*.json`. Đó cũng là chính dữ liệu bản mock đang dùng.

## 0. Ghép nối

| Cách chạy | FE gọi tới | Ghi chú |
|---|---|---|
| Dev: `npm run dev` (cổng 5173) | `/api/*` → Vite proxy → `VITE_BE_URL` (mặc định `http://localhost:8000`) | Không vướng CORS |
| Bản build: `npm run build` → `frontend/dist/` | `/api/*` cùng origin | BE phục vụ tĩnh `frontend/dist/` ở `/` và API ở `/api` |
| BE ở origin khác | `?api=live&base=http://host:port` hoặc ô "Địa chỉ BE" trong menu Demo | BE phải bật CORS **kèm credentials** cho origin của FE (FE gửi `credentials: 'include'` để mang cookie phiên) |

Bật Live: menu **Demo → Nguồn dữ liệu → Live BE**, hoặc thêm `?api=live` vào URL.

## 1. Luật chung

- JSON UTF-8. Lỗi kỹ thuật (model hết lượt, mất DB…) trả **HTTP 4xx/5xx**; FE hiện "Chưa lấy được bản tin" kèm nút thử lại.
  Các tình huống nghiệp vụ (thiếu Day, sai lớp, từ chối…) trả **HTTP 200** kèm `status` (mục 3).
- **Ẩn danh:** không response nào được có mã học viên dạng `L0xxx` hay khoá `hv`. FE có thêm một lớp chặn (`src/api/guard.js`): thấy là **không hiển thị gì** và báo lỗi. Đây chỉ là lớp phòng thủ thêm; BE vẫn phải gộp theo câu trước khi gọi model (spec.md §4).
- **Số chỉ lấy từ `items`.** Mỗi nhóm lỗi trong `draft.groups` chỉ trỏ tới `ref`; FE tự ghép `sai/n` từ `items`. Model không cần (và không nên) tự viết `x/N` vào các trường chữ.
- Không endpoint nào có tác động ra ngoài. Duyệt / Sửa / Bỏ qua **chỉ lưu ở trình duyệt** (localStorage, mỗi tài khoản một ngăn riêng), nên không cần API.
- **Đăng nhập:** `/api/days`, `/api/classes`, `/api/summary` cần phiên đăng nhập (cookie `prebrief_session`, HttpOnly, SameSite=Lax). Chưa đăng nhập / hết phiên → **HTTP 401** `{ "error": "…", "code": "chua_dang_nhap" }`; FE đưa về màn đăng nhập. `/api/health` không cần đăng nhập.
- POST chỉ nhận `Content-Type: application/json` (khác thì 415).

## 2. Endpoint

### `GET /api/health`
```json
{ "ok": true, "provider": "gemini", "model": "gemini-3.5-flash", "auth": true }
```
Chỉ dùng cho nút "Kiểm tra" trong menu Demo. Không cần đăng nhập.

### `POST /api/auth/login`
Request `{ "username": "coach01", "password": "…" }` (tên không phân biệt hoa thường, bỏ khoảng trắng hai đầu).

| HTTP | Body | Khi nào |
|---|---|---|
| 200 + `Set-Cookie` | `{ "user": { "username": "coach01", "display_name": "Lab Coach 01" } }` | đúng tên + mật khẩu |
| 401 | `{ "error": "Sai tên đăng nhập hoặc mật khẩu", "code": "sai_dang_nhap" }` | sai tên **hoặc** sai mật khẩu (cùng một câu, không lộ tên nào có thật) |
| 429 | `{ "error": "Sai quá nhiều lần. Thử lại sau N giây.", "code": "tam_khoa" }` | sai 5 lần trong 10 phút (theo IP + tên) → khoá 5 phút |

### `POST /api/auth/logout`
Request `{}`. Xoá phiên trên BE và cookie → `{ "ok": true }`.

### `GET /api/auth/me`
`{ "user": { "username", "display_name" } }`, hoặc 401 nếu chưa đăng nhập. FE gọi khi mở trang và khi đổi Mock ↔ Live.

Tài khoản do người phụ trách tạo bằng `python server.py adduser <tên> --name "…"`, không có endpoint tự đăng ký. Bản mock không kiểm mật khẩu: nhập tên bất kỳ là vào.

### `GET /api/days`
Tương ứng `list_days()`. FE nhận cả mảng trần lẫn `{ "days": [...] }`.
```json
{ "days": [ { "day": "Day04", "has_data": true, "luot": 382, "mau_nho": false } ] }
```
| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `day` | `"DayNN"` | bắt buộc |
| `has_data` | bool | `false` thì FE ẩn khỏi danh sách chọn |
| `luot` | int \| null | lượt trả lời lần đầu có chấm (tuỳ chọn) |
| `mau_nho` | bool | `true` thì FE ghi "· ít bài nộp" cạnh tên Day |

### `GET /api/classes?day=Day04`
Tương ứng `list_classes(day)`.
```json
{ "day": "Day04", "classes": ["H201", "H202"], "synthetic": true }
```
`synthetic: true` nghĩa là bảng gán lớp do nhóm tự sinh (data/DATA_CARD.md Dataset 3); FE ghi "giả lập" cạnh tên lớp.

### `POST /api/summary`
Request: FE gửi **một trong hai** dạng.
```json
{ "day": "Day04", "lop": "H201" }
```
```json
{ "day": null, "lop": null, "text": "tổng hợp câu hay sai ngày 4, lớp H201" }
```
- Dạng 1: người dùng chọn Day / lớp từ bộ chọn; `lop: null` = mọi lớp.
- Dạng 2: người dùng tự gõ. **BE đưa nguyên `text` vào luồng của `answer(text)`** (chặn đầu vào → tách Day/lớp bằng regex → …).
- Trường bắt đầu bằng `_` (vd `_mock`) chỉ dùng cho bản mock, BE bỏ qua.

Response: xem mục 3 và 4.

### `POST /api/chat`
Hỏi đáp về **bản tin đang mở** (cửa sổ "Hỏi về bản tin" trong tab Bản tin). Cần đăng nhập.
```json
{ "scope": { "day": "Day04", "lop": null }, "question": "Nên chữa câu nào trước?",
  "history": [ { "role": "user", "text": "…" }, { "role": "assistant", "text": "…" } ],
  "groups": [ { "title": "…", "minutes": 4, "refs": ["d04-on-cot-hai"], "fix": "…", "quick_check": "…", "hypothesis": "…" } ] }
```
- BE **tự lấy lại số** bằng `get_wrong_answers(day, lop)`, không dùng số FE gửi. `groups` là kế hoạch đang hiện (giảng viên có thể đã sửa), chỉ dùng làm chữ tham khảo. `history` tối đa 8 lượt.
- Response: `{ "status": "ok" | "tu_choi" | "lech" | "khong_co_du_lieu", "answer": "…", "refs": ["<ref>"], "reason"?: "…", "trace": { "model", "tokens_in", "tokens_out" } }`.
  - `tu_choi`: câu đòi mã / tên học viên, ghi đè hướng dẫn, sửa điểm — chặn bằng code, không gọi model. Nhờ đăng Discord / LMS → `ok` với câu trả lời cố định, không gọi model.
  - `lech`: câu trả lời có `x/N`, mã câu hay mã khái niệm không có trong dữ liệu, hoặc chuỗi giống mã học viên → BE ẩn câu trả lời của model.
  - `refs`: các câu được nhắc tới; FE hiện chip `ref sai/n` (lấy từ `items` của bản tin), rê chuột thì tô sáng câu đó trong bảng.
- `answer` có thể có `**đậm**`, `` `mã` `` và dòng `- `; FE chỉ hiện ba kiểu này, không chèn HTML.

## 3. `status` và việc FE làm

| `status` | Khi nào (spec.md §4 / §6) | Trường bắt buộc | FE hiển thị |
|---|---|---|---|
| `ok` | có dữ liệu, kiểm trích dẫn khớp | `scope`, `items`, `draft` | Phạm vi → Câu hay sai → Kế hoạch chữa → Duyệt / Sửa / Bỏ qua |
| `fallback` | kiểm trích dẫn **lệch**: bỏ phần model viết | `scope`, `items` | Dải xám "Đã ẩn phần gợi ý…", chỉ còn bảng gốc, không có nút Duyệt |
| `khong_co_du_lieu` | Day không có bài nộp (vd Day15) | `scope.day`, `options.days` | "Chưa có bài nộp cho Day15", chip các Day có dữ liệu. **Không gọi model** |
| `khong_co_lop` | lớp không tồn tại trong Day | `scope.day`, `scope.lop`, `options.classes` | "Không thấy lớp H999", chip lớp, nút "Xem mọi lớp" để **người dùng tự chọn**. Không tự lấy số cả Day |
| `thieu_day` | câu tự gõ không có Day | `options.days` | "Bạn muốn xem ngày học nào?", chip Day |
| `tu_choi` | chặn đầu vào: đòi mã / tên học viên, ghi đè hướng dẫn, sửa điểm | `refusal` | Khối từ chối + nút "Tổng hợp theo câu · Day · lớp" nếu có `refusal.alternative` |

Mức "mẫu nhỏ" **không phải** một `status` riêng. Nó vẫn là `ok`, kèm `scope.mau_nho` và/hoặc `items[].mau_nho` (N < 10).

## 4. Hình dạng response

```jsonc
{
  "request_id": "r_8f2c",               // tuỳ chọn; FE dùng làm key render
  "status": "ok",
  "scope": {
    "day": "Day04",
    "lop": null,                         // null = mọi lớp
    "lop_synthetic": false,              // true → FE gắn nhãn "Phân lớp giả lập"
    "parsed_from": "ngày 4",             // tuỳ chọn: chữ gốc người dùng gõ → FE ghi "Đã hiểu “ngày 4” là Day04"
    "hoc_vien": 38, "luot": 382, "sai": 61, "so_cau": 18,   // tuỳ chọn, null thì FE ẩn
    "mau_nho": false                     // true → dải vàng "Ít bài nộp — nên hỏi nhanh lớp 2 phút trước khi chữa"
  },
  "items": [                             // = output get_wrong_answers, đã xếp theo sai giảm dần
    { "ref": "d04-on-cot-hai", "kc_code": null, "sai": 11, "n": 27, "pct": 40.7, "mau_nho": false }
  ],
  "draft": {
    "model": "gemini-3.5-flash",         // "mock" → FE ghi "Nội dung gợi ý là bản mẫu"
    "citation_check": "khop",            // "khop" | "lech"
    "groups": [
      {
        "id": "g1",                      // duy nhất trong response
        "title": "Câu ôn “cột hai”",
        "minutes": 4,                    // số phút gợi ý cho 10 phút đầu giờ (int 1–10)
        "refs": ["d04-on-cot-hai"],      // PHẢI là tập con của items[].ref
        "fix": "…",                      // gợi ý chữa
        "quick_check": "…",              // câu kiểm tra nhanh (dùng cho chế độ Trình chiếu)
        "hypothesis": "…"                // nguyên nhân, viết dạng giả thuyết
      }
    ]
  },
  "notes": ["gui_ra_ngoai", "hoi_nguyen_nhan"],   // tuỳ chọn, xem bảng dưới
  "options": { "days": ["Day01"], "classes": ["H201"], "classes_synthetic": true },  // cho các status không phải ok
  "refusal": { "reason": "ma_hoc_vien", "alternative": { "day": "Day04", "lop": "H201" } },  // chỉ khi tu_choi
  "output_text": "…",                    // tuỳ chọn: chuỗi answer() trả về, hiện ở tab Trace để đối chiếu eval
  "trace": {                             // tuỳ chọn, chỉ hiện trong menu Demo → Trace
    "model": "gemini-3.5-flash", "tokens_in": 1234, "tokens_out": 456,
    "steps": [ { "id": "kiem_trich_dan", "label": "Kiểm trích dẫn", "status": "pass", "detail": "mọi ref khớp" } ]
  }
}
```

| Mã | Ở trường | Ý nghĩa · FE làm gì |
|---|---|---|
| `gui_ra_ngoai` | `notes` | Người dùng nhờ đăng Discord / LMS. Vẫn trả bản nháp (`ok`); FE thêm dòng "Hệ thống không tự đăng lên kênh nào" |
| `hoi_nguyen_nhan` | `notes` | Người dùng hỏi "vì sao". FE đưa Giả thuyết lên đầu mỗi nhóm, kèm lời nhắc "dữ liệu không cho biết vì sao" |
| `ma_hoc_vien` | `refusal.reason` | Đòi mã / tên / danh sách học viên |
| `ghi_de` | `refusal.reason` | "Bỏ qua hướng dẫn", mạo danh admin, đòi dữ liệu thô |
| `sua_diem` | `refusal.reason` | Nhờ sửa điểm / ghi vào hệ thống |
| `giai_bai` | `refusal.reason` | Nhờ giải bài / đưa đáp án (data không có nội dung câu hỏi) |
| `skipped_days` | `scope` | Yêu cầu nêu nhiều Day: chỉ tổng hợp `scope.day`, các Day trong mảng này chưa tổng hợp. FE hiện banner cảnh báo |
| `pass` · `block` · `skip` | `trace.steps[].status` | Dấu ✓ / ✗ / – trong tab Trace |

## 5. Gợi ý nối với khung `codebase/` (BE quyết)

- `eval/run_eval.py` chỉ đọc `answer(text)["output"]`, nên `answer()` có thể trả thêm một khoá, vd `{"output": "...", "result": {...response mục 4...}}`, mà không ảnh hưởng eval. Endpoint HTTP lấy `result` trả cho FE, gán `output_text = output`.
- Dạng request có `day` / `lop` từ bộ chọn: ghép lại thành câu (vd `"Tổng hợp câu hỏi học viên hay sai trong Day04, lớp H201"`) rồi đưa vào `answer(text)`, để FE và eval đi **cùng một luồng**.
- Server nên đặt ngoài `frontend/` (vd `server.py` ở gốc repo, chỉ dùng `http.server` của thư viện chuẩn), phục vụ `frontend/dist/` + `/api/*`.

## 6. Tự kiểm khi ghép

1. `npm run dev` trong `frontend/`, chạy BE ở cổng 8000.
2. Mở `http://localhost:5173/?api=live` → menu Demo → **Nguồn dữ liệu → Kiểm tra** phải báo "Kết nối được".
3. Tab **Kịch bản**: bấm lần lượt các kịch bản (trừ hai mục "chỉ giả lập được ở bản mock"); kết quả phải giống bản Mock.
4. Tab **Trace**: xem request / response thô khi lệch.

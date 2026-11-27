# Frontend: Bản tin lỗi pre-class (FE Mock)

Giao diện cho Lab Coach / Key Coach:
1. chọn ngày học và lớp;
2. xem câu học viên hay sai;
3. đọc kế hoạch chữa 10 phút đầu giờ;
4. **Duyệt / Sửa / Bỏ qua**. Đây chỉ là bản nháp, hệ thống không tự gửi đi đâu.

Mọi thứ nằm trong `frontend/`, không đụng `codebase/`, `eval/`, `spec.md`, `run.py`.
`python run.py` của khung vẫn là bản chạy thử CLI như cũ.

## Chạy

Cần Node 20 trở lên.

```bash
cd frontend
npm install
npm run dev          # http://localhost:5173 (mặc định dùng dữ liệu mẫu)
npm run build        # ra frontend/dist/ để BE phục vụ tĩnh
```

- Mở **menu Demo** bằng nút góc phải hoặc phím `D`. Trong đó có các kịch bản đủ trạng thái `spec.md` §6, công tắc Mock ↔ Live BE và trace.
- **Bạn làm BE đọc [BE_HANDOFF.md](BE_HANDOFF.md) trước:** gồm 3 việc cần code, `server.py` mẫu và bảng kịch bản để tự kiểm. Chi tiết từng trường JSON ở [API_CONTRACT.md](API_CONTRACT.md).
- Nối BE: Nhanh nhất là `?api=live` trên URL, BE chạy ở `localhost:8000` (đổi qua `VITE_BE_URL`, xem `.env.example`).

## Cấu trúc

```
src/
├── App.jsx                 luồng màn hình + trạng thái bản nháp
├── api/
│   ├── index.js            điểm vào duy nhất UI dùng (createApi)
│   ├── config.js           công tắc Mock ↔ Live (URL → localStorage → .env)
│   ├── mockAdapter.js      trả đủ trạng thái, không gọi mạng
│   ├── liveAdapter.js      fetch /api/* theo API_CONTRACT.md
│   └── guard.js            chặn hiển thị nếu payload có mã học viên / khoá hv
├── mock/
│   ├── days.json · classes.json
│   └── fixtures/*.json     mẫu response /api/summary (BE dùng để đối chiếu)
├── components/             Shell (Sidebar + Header) · ScopeBar · ScopeSummary · ErrorSnapshot · PlanSection ·
│                           GroupCard · TimeBudget · ActionBar · StateNotice · DemoDrawer · DataSourceForm ·
│                           Presenter · Toast · Icon (icon + logo tự vẽ) · Badges
├── pages/                  InboxPage (mục Đã duyệt)
└── lib/                    format · storage (localStorage) · copyText
```

## Các trang

Sidebar chỉ có hai mục, bám đúng lát cắt. Phần kỹ thuật (Mock ↔ Live BE, kịch bản, trace) nằm trong **menu Demo**, không hiện trên màn của giảng viên.

| Trang | Làm gì |
|---|---|
| Bản tin | Lát cắt chính: chọn ngày / lớp → câu hay sai → kế hoạch chữa → Duyệt / Sửa / Bỏ qua |
| Đã duyệt (`#/inbox`) | Bản tin đã duyệt trên máy này: mở lại (không gọi lại BE), sao chép, xoá từng bản hoặc xoá tất cả |

Phím tắt: `D` mở menu Demo · `/` nhảy vào ô gõ yêu cầu.

```
Design tokens: src/index.css (@theme) — màu nhấn brand #a0153e, font Plus Jakarta Sans
```

## Dữ liệu mẫu: lấy từ đâu, giả ở đâu

| Phần | Nguồn | Nhãn trên UI |
|---|---|---|
| Số `sai/n` theo câu (Day01, 03, 04, 05, 07, 13) | `spec.md`, `eval/benchmark.csv`, `evidence/mining/h2-quiz.md`, đếm từ `answers.csv` | — |
| Số chưa có trong repo | để `null`, UI ẩn đi; Day khác báo "bản mẫu chưa có số" | "Dữ liệu mẫu" |
| Số theo lớp H201 | **synthetic**: data BTC không có cột lớp | "Phân lớp giả lập" |
| Tên nhóm lỗi, gợi ý chữa, giả thuyết | nhóm viết tay để thử giao diện, chưa qua model | "Nội dung gợi ý là bản mẫu" |
| Mã học viên, cột `hv` | **không có** | — |

## Màn chờ, trình chiếu, nhật ký duyệt

- **Màn chờ theo bước:** kiểm yêu cầu → lấy câu sai → gom nhóm lỗi → kiểm trích dẫn. Chờ quá 3 giây thì đếm giây, quá 15 giây thì nhắc "model có thể mất khoảng 30 giây". BE chỉ trả một response, nên hai bước đầu (do code làm, nhanh) chuyển theo nhịp ước lượng; bước gọi model đứng chờ đến khi có kết quả.
- **Trình chiếu đầu giờ:** đồng hồ chạy theo kế hoạch (tổng phút và từng nhóm, quá giờ thì đổi màu cam), danh sách tick "đã chữa". `Space` chạy / dừng · `Enter` đã chữa, sang nhóm sau · `←` `→` chuyển nhóm · `Esc` thoát. Khi thoát, kết quả được lưu vào bản đã duyệt.
- **So với bản AI:** mỗi nhóm giảng viên sửa có nhãn "Đã sửa so với bản AI"; khối kế hoạch tóm tắt giữ / sửa / bỏ / đổi thứ tự, và cho khôi phục nhóm đã bỏ. Trang Đã duyệt có **Xuất nhật ký duyệt**: sao chép một bảng Markdown để dán vào `validation/log.md`. Bảng có cột chế độ (mock / live) và model, để lượt chạy mock không bị nhầm là bằng chứng từ người dùng thật.

## Hai tương tác cho giảng viên

- **Ngân sách 10 phút:** mỗi nhóm lỗi có số phút, thanh trên đầu kế hoạch báo đủ / còn / lố. Khi Sửa, người dùng đổi được số phút, thứ tự và bỏ nhóm. Số `x/N` bị khoá.
- **Sao chép / Trình chiếu:** sau khi Duyệt, có hai lựa chọn:
  - sao chép bản tin dạng chữ để tự dán vào kênh lớp;
  - chiếu từng câu kiểm tra nhanh lên màn hình lớp, chữ to, dùng `←` `→` để chuyển, `Esc` để thoát.

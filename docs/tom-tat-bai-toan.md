# Đề xuất Bài toán — Pre-Class Blind-Spot Radar

> **Bản tin bắt bệnh lỗ hổng kiến thức cả lớp trước giờ dạy**  
> **Track A (EdTech) · Nhánh A1** *(Tutor cho LMS & trang pre-class — tính năng báo cáo "lớp đang kẹt gì" cho giảng viên trước buổi học)*

---

## 1. Tên bài toán & Thuộc Track nào?

- **Track:** Track A (EdTech) · Nhánh A1 *(Tutor cho LMS & trang pre-class — tính năng báo cáo "lớp đang kẹt gì" cho giảng viên trước buổi học)*.
- **Tên ngắn gọn:** **Pre-Class Blind-Spot Radar** *(Bản tin bắt bệnh lỗ hổng kiến thức cả lớp trước giờ dạy)*.

---

## 2. Bài toán là gì? *(Mô tả 2 câu — KHÔNG dùng chữ AI, đúng luật CP1)*

> Trước mỗi buổi học lớp L3 (~350 học viên/lớp), **Giảng viên / Key Coach** cần quyết định nên dành 10–15 phút đầu giờ ôn lại phần kiến thức nào mà lớp đang vướng nhất từ bài học trên `preclass-online.com`. Hiện tại họ chỉ thấy điểm tổng quan hoặc phải mò thủ công hàng trăm dòng nhật ký nên không nhìn ra các phần kiến thức có tới **50%–80% học viên làm sai ngay lần đầu** (và sai xong không làm lại), dẫn đến vào lớp giảng dàn trải lại những thứ lớp đã biết còn lỗ hổng thật thì bị bỏ sót.

---

## 3. Bằng chứng thật từ `data/preclass/` *(đã kiểm chứng trên 107.709 dòng log thật, Day01–Day13)*

- Điểm đúng trung bình quiz lần 1 của toàn bộ dữ liệu là **79.7%** (`1.569/1.968`) — nhìn bề mặt tưởng cả lớp đã hiểu bài.
- Nhưng bóc theo từng ý kiến thức (`kc_code`), nhiều phần bị sai cực nặng ngay lần đầu:
  - **Day05** (`ai_product_canvas`): **12/15 sai (80.0%)**
  - **Day03** (`agentic_fit_scoring_decision`): **12/20 sai (60.0%)**
  - **Day07** (`tool_definition_context_cost`): **6/10 sai (60.0%)**
  - **Day06** (toàn bài Data Engineering): **44.1% sai chung**
- **100% (`399/399`)** lượt trả lời sai bài kiểm tra `pre_post_post` **không bao giờ làm lại**.
- **37.2% (`192/516`)** cặp học viên–video phải hỏi trợ giảng **≥3 lần trên cùng 1 video** (tín hiệu kẹt nặng), và có **101** lượt mini-lab bị bấm bỏ qua (skip) + **96** lượt mở rồi bỏ ngang trên **538** lượt mở.
- **Nguồn 2 kiểm chéo** *(làm chiều nay 17:00–19:30 tại C401)*: Phỏng vấn nhanh **3–4 anh/chị Lab Coach / Key Coach / Giảng viên** về việc chuẩn bị đầu buổi dạy hiện tại.

---

## 4. Lát cắt MỘT CÂU *(dán vào dòng 5 của `canvas.md` & Form CP1)*

> **Một Giảng viên / Key Coach L3** · **nhập ngày học cần dạy trước buổi 2 tiếng** · **AI đọc tín hiệu hành vi pre-class đã tổng hợp của ngày đó để quyết định Top 3 lỗ hổng kiến thức cần ưu tiên (hoặc cảnh báo mẫu nhỏ nếu thiếu dữ liệu) kèm kịch bản 10 phút đầu giờ và 2 câu kiểm tra nhanh** · **giảng viên duyệt dùng ngay trên lớp thay vì giảng dàn trải.**

---

## 5. Hệ thống hoạt động chính xác như thế nào? *(Input → Xử lý → Output)*

1. **Input:** Giảng viên chọn hoặc gõ 1 ngày học (VD: `Day05`) và yêu cầu (VD: *"Soạn bản tin bắt bệnh Day05 cho buổi tối nay"*).
2. **Bước 1 — Code Python đọc số thật (KHÔNG để AI đoán):**
   - Công cụ `get_class_signals(day)` đọc file JSON đã tổng hợp sẵn từ `data/preclass/` (hoàn toàn **không có mã học viên `L0xxx`**) → trả ra con số chính xác: số HV học bài, danh sách ý kiến thức sai nhiều nhất (`x/N`, `%`), số ca hỏi lặp ≥3 lần/video, tỷ lệ skip mini-lab, và cờ kiểm tra cỡ mẫu (`đủ mẫu` / `mẫu nhỏ` / `không có dữ liệu`).
3. **Bước 2 — AI thật ra quyết định & soạn bản tin:**
   - Chọn **Top 3 lỗ hổng ưu tiên** (bắt buộc trích đúng `kc_code` và số `x/N` từ Bước 1, cấm tự bịa số).
   - Soạn **kịch bản 10 phút đầu giờ**: nhắc lại ý gì (4p) + 2 câu hỏi nhanh kiểm tra hiểu tại lớp (4p) + lưu ý khi làm Lab (2p).
4. **Bước 3 — Chặn rủi ro & Người duyệt:**
   - **AI gợi ý, Giảng viên quyết:** hiện nút `[Duyệt / Sửa / Bỏ qua]`, không tự gửi lên Discord/LMS.
   - **Mẫu nhỏ (VD Day12–13 ít lượt làm):** Bắt buộc gắn cảnh báo vàng *"Độ tin cậy thấp — nên giơ tay khảo sát 2 phút đầu giờ trước khi đổi giáo án"* (nguyên tắc **G10**).
   - **Đòi liệt kê tên/mã học viên yếu nhất:** Từ chối thẳng + giải thích luật ẩn danh (và về kiến trúc cũng không có mã `L0xxx` trong dữ liệu nên không thể lộ).
   - **Hỏi ngày chưa có data (`Day15`):** Báo thẳng *"Chưa có dữ liệu"*, không bịa.

---

## 6. Phạm vi "KHÔNG LÀM" *(để làm gọn kịp 10 tiếng)*

1. Không kết nối vào server/DB thật của `preclass-online.com` và không tự gửi tin nhắn lên Discord/LMS.
2. Không chấm điểm, phân tích hay xếp hạng từng học viên cá nhân.
3. Không tự sinh lại slide hay video bài giảng cả buổi (chỉ dừng ở bản tin Top 3 lỗ hổng + kịch bản 10 phút đầu giờ).

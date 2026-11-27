# Tổng hợp bằng chứng pain

> Điền ở guide bước 1.2, xong trước **CP3 10:00 Thứ Bảy 28/11**. Chấm ở rubric R1.
> **Trạng thái 27/11 (trước CP1):** đào data xong. Phỏng vấn **chưa làm**: cột P1–P3 để trống, **không điền số đoán**.

## 1. Nguồn đã dùng

| Nguồn | Đạt ngưỡng? | File |
|---|---|---|
| Đào data (x/N, %, cách đếm chạy lại được, ≥5 ví dụ) | ☑ (3 script, mẫu số 436 học viên có hoạt động, 7 ví dụ) | `evidence/data-mining.md` · `evidence/mining/` · `evidence/scripts/` |
| Phỏng vấn (≥3 người ngoài nhóm, đúng người dùng) | ☐ chưa làm, kịch bản đã có | `evidence/interviews/GUIDE.md` → `P1.md`… |
| Khảo sát (≥20 người ngoài nhóm, đúng người dùng) | ☑ 21 người (Lab Coach / Key Coach), 27/11. | `evidence/survey/results.csv` · `evidence/survey/questions.md` |

## 2. Số chính

- **Đào data (nguồn chính):**
  - 1.349/1.566 (86,1%) ngày học có hoạt động mà học viên chưa xong hết module của ngày đó. 1.085/1.566 (69,3%) là **mở nhưng không xong module nào**.
  - 429/436 (98,4%) học viên gặp ít nhất một lần. Trung bình 3,09 lần mỗi học viên trong 3 tuần, tức ~4,4 lần/tháng *(nhân 30/21)*.
  - 1.676/3.894 (43,0%) cặp học viên–video đã mở nhưng xem <10%. Tổng ≥140 giờ video đã mở mà chưa xem trong 3 tuần (cận dưới).
  - Rơi dần: 417 học viên có mặt Day01 → còn 84/417 (20,1%) ở Day ≥10.
  - **Không** phải học dồn đêm: chỉ 1.463/7.254 (20,2%) lượt mở video sau 21:00 VN. Đỉnh giờ học là 09h.
- Phỏng vấn: __/3 người gặp *(n nhỏ không ghi %)* · số lần / tháng: P1 __, P2 __, P3 __ · mỗi lần mất __–__ phút
- Khảo sát Lab Coach / Key Coach (bài đã đổi sang người đứng lớp, xem `spec.md` §1): n = 21 (20 Lab Coach, 1 Key Coach / Day Lead / TA), gửi 18:31–19:04 ngày 27/11, file `evidence/survey/results.csv`.
  - 15/21 (71,4%) không nắm rõ trước buổi học viên đã học pre-class đến đâu hoặc đang hiểu sai phần nào. 14/21 (66,7%) học viên kẹt cùng một lỗi cơ bản ở Lab, phải giải thích lặp lại.
  - Cách nắm trước buổi: 13/21 tự lọc file / mở lại slide để đoán · 13/21 không có chỗ xem thống kê câu sai hoặc chỉ thấy điểm chung · 9/21 đầu buổi mới hỏi hoặc vào Lab thấy kẹt mới biết.
  - Thời gian mất thêm ở lần gần nhất: 10–20 phút 12/21 · trên 20 phút (lẹm giờ chính / Lab) 8/21 · 5–10 phút 1/21.
  - Câu mô tả cụ thể (câu 5) trống 21/21, nên chưa có câu nguyên văn cho mục 3.
  - Cần xác nhận: 11 câu trả lời sau đến trong 19:02–19:04. Mỗi dòng phải là một người thật, ngoài nhóm, tự điền.

**Phỏng vấn** (P1–P3 chỉ điền sau khi phỏng vấn thật, không lấy từ khảo sát): không có, điền form

| | Vai | Gặp pain? | Số lần / 1 tháng qua | Lần gần nhất mất | Đang xoay xở bằng |
|---|---|---|---|---|---|
| P1 | *(chưa phỏng vấn)* | | | | |
| P2 | *(chưa phỏng vấn)* | | | | |
| P3 | *(chưa phỏng vấn)* | | | | |

**Khảo sát** (`evidence/survey/results.csv`, ba dòng tiêu biểu + tổng; "pain" = chọn "không nắm rõ trước buổi học viên đang hiểu sai phần nào" ở câu 2):

| | Vai | Gặp pain? | Số lần / 1 tháng qua | Lần gần nhất mất | Đang xoay xở bằng |
|---|---|---|---|---|---|
| R01 | Lab Coach | Có. Thêm: lớp chênh lệch trình độ, học viên kẹt cùng một lỗi ở Lab | *(form không hỏi)* | 10–20 phút | Không có chỗ xem thống kê câu sai, chỉ thấy điểm / tiến độ chung |
| R03 | Key Coach / Day Lead / TA | Có. Thêm: khó theo dõi tiến độ, góp ý kịp cho lớp đông | *(form không hỏi)* | 5–10 phút | Không có chỗ xem thống kê câu sai |
| R05 | Lab Coach | Có. Thêm: lớp chênh lệch trình độ, học viên kẹt cùng một lỗi ở Lab | *(form không hỏi)* | Trên 20 phút, lẹm sang phần chính / bài Lab | Không có chỗ xem thống kê, chỉ thấy điểm chung; đầu buổi mới hỏi hoặc vào Lab thấy kẹt mới biết |
| Tổng (n = 21) | 20 Lab Coach · 1 Key Coach / TA | 15/21 (71,4%) | *(form không hỏi)* | ≥ 10 phút: 20/21 (10–20′: 12 · > 20′: 8) · 5–10′: 1 | Tự lọc file / mở lại slide để đoán 13/21 · dựa kinh nghiệm hoặc được TA / Key Coach báo trước 12/21 · đầu buổi mới hỏi hoặc vào Lab thấy kẹt mới biết 9/21 |

## 3. ≥5 trích dẫn hoặc ví dụ nguyên văn (có nguồn, bỏ tên)

Hiện là **ví dụ từ data** (mã đã ẩn danh). Sau phỏng vấn, thêm ≥2 trích dẫn nguyên văn từ P1–P3.

1. L0002: mở 1 video Day01, xong 0/5 module, không quay lại từ Day03. Nguồn: `mining/h3-completion.md` §4.
2. L0004: video `d01-r1-v01` xem 0/344 giây, rời tab 3 lần. Nguồn: như trên.
3. L0009: Day11 xong 2/6 module dù hoạt động trải dài 4 ngày. Nguồn: như trên.
4. L0213 · A00611: sai câu ôn `d01-on-chatbot-la-ung-dung`, không thử lại lần 2. Nguồn: `mining/h2-quiz.md` §4.
5. L0424: 4 câu hỏi trợ giảng trong 3 phút, cùng tại giây 112 của `d01-r1-v02`. Nguồn: `mining/h1-tutor.md` §4.

## 4. Các nguồn có khớp nhau không

Data nói: học viên **mở pre-class nhưng không xem hết**, và học ban ngày nhiều hơn ban đêm. Người dùng nói: __ *(điền sau phỏng vấn)*. Cần kiểm nhất:
- (a) **vì sao** mở rồi bỏ;
- (b) thiếu pre-class có làm **hụt trên lớp** không. Data không đo được điều này.

## 5. Kết luận (tạm, chỉ từ data)

| Giả thuyết | Kết luận | Vì sao |
|---|---|---|
| H1 · hỏi trợ giảng rồi phải hỏi lại | **phải đổi** | `ask_count` > 1 chỉ 1,4%, thiếu ngữ cảnh 9,1% (đều <20%). Hỏi tiếp sau câu thiếu ngữ cảnh không nhiều hơn sau câu bình thường (82,3% vs 85,8%). Tín hiệu còn lại: 2/3 học viên chưa từng hỏi trợ giảng |
| H2 · bỏ qua câu hỏi giữa video | **sai** | Bỏ qua 1,0% (<30%), đúng lần đầu ở bài ôn 79,7% (>70%). Tín hiệu khác: sai rồi thì dừng, 398/399 không có lần đúng sau đó |
| H3 · không xem hết pre-class, học dồn tối | **đúng nửa đầu, sai nửa sau** | Không xong 86,1% (≥50%). Học sau 21:00 chỉ 20,2% (<40%). Câu sửa lại: *"học viên mở pre-class nhưng không xem hết, rồi rơi dần theo từng Day"* |

Điều vẫn chưa biết: vì sao học viên mở rồi bỏ, và việc đó có làm họ hụt trên lớp không. Hai câu này là mục tiêu của phỏng vấn.

## Lịch hẹn (dùng cho CP2 — chỉ ghi vai và giờ, không tên)

| Vai | Người hỏi | Giờ hẹn | Đã xong? |
|---|---|---|---|
| Lab coach/giảng viên chương trình (R01) | Vinh | 7:05 | x |
| Lab coach/giảng viên chương trình (R01) | Dung | 7:05 | x |
| Lab coach/giảng viên chương trình (R03) | Hùng | 7:05 | x |
| Lab coach/giảng viên chương trình (R05) | Đức | 7:05 | x |

# Đào data — cách đếm và kết quả

> Điền ở guide bước 1.2. Repo chỉ chứa số đã tổng hợp và vài mã ví dụ đã ẩn danh — không chép lại file data.
> Ba giả thuyết (`evidence/hypothesis.md`, viết trước khi đếm) được kiểm riêng, mỗi cái một file chi tiết + một script:
>
> | Giả thuyết | Chi tiết | Script |
> |---|---|---|
> | H1 · hỏi trợ giảng AI rồi phải hỏi lại | [mining/h1-tutor.md](mining/h1-tutor.md) | [scripts/h1_tutor.py](scripts/h1_tutor.py) |
> | H2 · bỏ qua câu hỏi giữa video, sai bài ôn | [mining/h2-quiz.md](mining/h2-quiz.md) | [scripts/h2_quiz.py](scripts/h2_quiz.py) |
> | H3 · không xem hết pre-class, học dồn tối | [mining/h3-completion.md](mining/h3-completion.md) | [scripts/h3_completion.py](scripts/h3_completion.py) |
>
> **Chạy lại:** `python evidence/scripts/h3_completion.py <đường-dẫn>/data/preclass` (tương tự h1, h2). Chỉ dùng thư viện chuẩn Python, mọi số dưới đây đều in ra từ script.

## 1. Cách đếm — viết TRƯỚC khi chạy

- **Data dùng:** `data/preclass/` do BTC cấp (nhật ký hành vi thật, đã ẩn danh), 05/11/2026 → 25/11/2026, Day01–Day13. Giờ trong data là UTC, đổi sang giờ VN (+7).
- **Mẫu số mặc định:** **436 học viên có hoạt động**, không phải 721 tài khoản. Từng chỉ số ghi rõ mẫu số riêng của nó (learner-day, cặp học viên–video, lượt hỏi…).
- **H3:** đếm *learner-day* = cặp (học viên, DayNN) có ≥1 sự kiện gắn bài của Day đó. "Chưa xong" = chưa đánh dấu xong hết các module của Day đó (`completed_items.csv`). Mẫu số = 1.566 learner-day có hoạt động. Giờ học: lượt `video_opened` sau 21:00 VN, trên 7.254 lượt mở video.
- **H2:** bỏ qua = `quiz_item_dismissed` có `skipped_stop` = true, trên các lượt `quiz_item_opened`. Đúng lần đầu = `answers.csv` có `nguon` = `pre_post_post` và `lan_thu` = 1.
- **H1:** hỏi lại = `ask_count` > 1 trong `chat_sent`, hoặc ≥2 câu hỏi trợ giảng của cùng một học viên trên cùng một video trong ≤5 phút. Thiếu ngữ cảnh = `missing_context` = true trong `agent_replied`. Mẫu số = 1.091 lượt hỏi trợ giảng.
- Ngưỡng "đúng / sai" của từng giả thuyết lấy nguyên văn từ `hypothesis.md`, không chỉnh sau khi thấy số. Các phép đếm **thêm vào sau khi đã thấy data** được ghi nhãn *(bổ sung)* trong từng file chi tiết.

## 2. Đọc trước, đếm sau

Đã đọc từ điển cột, `event_types.csv` và 30–50 dòng JSON trong cột `data` của từng loại sự kiện. Các *kiểu* hành vi thấy được:
- mở bài / mở video rồi rời đi gần như ngay (coverage ≈ 0%) · xem hết video đến cuối;
- học nhiều Day trong cùng một ngày lịch · mở lại cùng một video nhiều lần;
- hỏi trợ giảng thành chuỗi nhiều câu liền nhau tại đúng một giây video;
- bạn học AI xen vào hàng nghìn lượt, gần như không ai đáp lại;
- trả lời sai ở bài ôn, xem đáp án, rồi không làm lại.

## 3. Kết quả

| Đếm gì | x / N | % | Ghi chú |
|---|---|---|---|
| **Learner-day có hoạt động mà chưa xong hết module của Day đó** | **1.349 / 1.566** | **86,1%** | H3 tiêu chí 1, ngưỡng ≥50% → **đạt** |
| …trong đó **0 module xong** (mở rồi không xem) | 1.085 / 1.566 | 69,3% | "bỏ dở giữa chừng" chỉ 264/1.566 (16,9%) |
| …bản chặt: chỉ tính ngày đã mở ≥2 video | 508 / 725 | 70,1% | loại người chỉ ghé qua, vẫn >50% |
| Học viên có ≥1 Day hoạt động mà chưa xong hết | 429 / 436 | 98,4% | |
| Cặp (học viên, video) đã mở nhưng xem <10% | 1.676 / 3.894 | 43,0% | ≥90%: 1.768/3.894 (45,4%), tức phân bố hai cực |
| Học viên Day01 còn hoạt động ở Day ≥10 | 84 / 417 | 20,1% | Day ≥05: 228/417 (54,7%) |
| Lượt mở video sau 21:00 VN | 1.463 / 7.254 | 20,2% | H3 tiêu chí 2, ngưỡng ≥40% → **không đạt**. Đỉnh giờ học là 09h (15,9%) |
| Câu hỏi giữa video bị bỏ qua | 21 / 2.153 | 1,0% | H2 (a), ngưỡng ≥30% → **không đạt** |
| Đúng lần đầu ở bài ôn cuối ngày | 1.569 / 1.968 | 79,7% | H2 (b), ngưỡng <70% → **không đạt**. Chỉ 77/436 người làm bài ôn |
| Sai lần đầu ở bài ôn mà sau đó không có câu đúng nào cùng ý kiến thức | 398 / 399 | 99,7% | 0/399 làm lại |
| Học viên từng hỏi trợ giảng AI | 143 / 436 | 32,8% | |
| Lượt hỏi trợ giảng có `ask_count` > 1 | 15 / 1.091 | 1,4% | H1, ngưỡng ≥20% → không đạt |
| Câu hỏi trợ giảng là hỏi tiếp cùng video trong ≤5 phút | 512 / 1.091 | 46,9% | H1, ngưỡng ≥20% → đạt *theo chữ*; 81% hỏi tại cùng một giây video, không tua |
| Câu trả lời trợ giảng bị ghi thiếu ngữ cảnh | 98 / 1.076 | 9,1% | H1, ngưỡng ≥20% → không đạt |
| Lượt bạn học AI xen vào có học viên đáp lại | 89 / 7.992 | 1,1% | |

## 4. Ví dụ cụ thể (mã đã ẩn danh, chọn theo quy tắc cố định "mã đầu tiên thoả điều kiện")

1. **L0002:** Day01 mở 1 video, xong 0/5 module, chỉ có mặt ngày 09/11 lúc 09:17 VN, không quay lại từ Day03 (mở rồi không học).
2. **L0004:** video `d01-r1-v01` xem 0/344 giây, rời tab 3 lần.
3. **L0009:** Day11 xong 2/6 module (module 1 và 4), hoạt động kéo dài 4 ngày (20/11 → 24/11) mà vẫn không xong.
4. **L0008:** ngày 13/11 mở video của Day 1, 5 và 7 trong cùng một ngày lịch (học dồn nhiều Day).
5. **L0213 · A00611:** câu ôn `d01-on-chatbot-la-ung-dung` chọn C, sai, không có lần thử thứ 2. Cả lớp đúng câu này 25/41 (61,0%).
6. **L0424 · C00581, C00499, C01138, C01085:** bốn câu hỏi trợ giảng trong khoảng 3 phút, cả bốn ở giây 112 của video `d01-r1-v02`.
7. **L0006:** bạn học AI `note_taker` xen vào ngày 05/11 (chunk-4). Cả data không có lượt nào đáp lại `note_taker` (0/2.696).

Thêm ví dụ: mục 4 của từng file trong `mining/`.

## 5. Giới hạn của data

- Data cho biết người ta **làm gì**, không cho biết **vì sao**. Không có chữ học viên viết (chỉ có độ dài). "Không xong" có thể vì thiếu thời gian, đã biết rồi, học ở chỗ khác, hoặc vì pre-class được dùng để ôn sau buổi.
- **Không có lịch lớp thật.** "Ngày lớp" của mỗi Day được suy từ ngày đông nhất (giả định, ghi ở `mining/h3-completion.md` §3e).
- **Không đo được hậu quả trên lớp** ("lên lớp thiếu nền"). Đây là vế quan trọng nhất của pain và chỉ kiểm được bằng phỏng vấn.
- Coverage tính từ `segments` là **cận dưới**. Tốc độ phát luôn = 1 nên không kết luận gì về xem tăng tốc.
- Cửa sổ chỉ 3 tuần. Nhân 30/21 để ra "mỗi tháng" là giả định.
- 436 học viên gồm cả L3A và L3B (không có cột lớp).

→ **Kiểm lại bằng phỏng vấn** ≥3 học viên L3 ngoài nhóm: kịch bản ở [interviews/GUIDE.md](interviews/GUIDE.md), câu 1–4 và 9 nhắm đúng các chỗ data không trả lời được.

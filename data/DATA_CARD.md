# Data card — dữ liệu bản chạy thử dùng

> Điền ở guide bước 2.4 (bản đầu ở CP2, đủ ở CP3). Ôn lại: ngày 6 · lab ngày 6. Chấm ở rubric R4.
> Một trang. Mỗi dataset một mục. Dữ liệu chạy thử (bài mẫu, thông báo mẫu, đoạn transcript…) để trong thư mục `data/` này.
> Không commit nguyên tài liệu khoá, dữ liệu cá nhân thật hay nguyên file data BTC cấp — chỉ đoạn trích ngắn, bản viết lại, hoặc số đã tổng hợp.

## Dataset 1 · Bài trả lời pre-class (`answers.csv`, data BTC)

| | |
|---|---|
| Dùng để làm gì | Đào bằng chứng (`spec.md` §1–§2) · đầu vào để dựng Dataset 2 · số `expected` của các câu thử `data_that` (B02, B04, B07–B10) |
| Từ đâu | Data BTC cấp `data/preclass/answers.csv` (repo đề). Trong repo này nằm ở `data/data/preclass/`, **không commit** (`.gitignore`) |
| Xử lý những bước gì | Lọc: câu có chấm đúng / sai (`was_correct` = True / False), chỉ lần trả lời đầu (`lan_thu = 1`). Lấy Day từ `lesson_id` (`program-dayNN:…`). Gộp theo `ref`, ra `sai/N`. Ẩn danh: BTC đã thay tên bằng mã `L0xxx`; số tổng hợp không giữ mã này. Script: `evidence/scripts/teacher_wrong_answers.py` |
| Số dòng / số đoạn | 3.776 dòng. Sau khi lọc: 2.478 lượt trả lời lần đầu có chấm, 123 học viên, 13 Day (Day01–Day13), 197 cặp (Day, `ref`). 424 lượt sai lần đầu |
| Phiên bản / ngày lấy | Bản BTC cấp, cửa sổ 05–25/11/2026 (21 ngày) |
| Nhãn | thật |
| Giới hạn | **Không có cột lớp**, nên không lọc được theo lớp. **Không có nội dung câu hỏi / đáp án**, chỉ có mã `ref`. Day09–Day13 mọi câu có N < 10, nên các Day này rơi vào `mau_nho`. Chỉ 123/436 học viên có hoạt động có câu chấm, nên mẫu thiên về người có làm bài |

## Dataset 2 · Bản tổng hợp câu sai theo Day (`data/wrong_answers_summary.json`)

| | |
|---|---|
| Dùng để làm gì | Nguồn duy nhất cho công cụ `get_wrong_answers(day, lop=None)`, `list_classes(day)`, `list_days()` (`spec.md` §4) |
| Từ đâu | Sinh bằng script từ Dataset 1 (+ Dataset 3 nếu lọc lớp). Người phụ trách: Hùng *(theo phân công trong nhóm)* |
| Xử lý những bước gì | Như Dataset 1, rồi ghi ra JSON theo Day và theo lớp (Dataset 3): mỗi câu có `ref` · `kc_code` (giá trị hay gặp nhất; bằng `module_code` thì để null) · `nguon` · `sai` · `n`. `pct` và cờ `mau_nho` (N < 10) / `khong_co_du_lieu` / `khong_co_lop` do `codebase/tools.py` tính khi đọc. **Không có cột `hv`, không có mã `L0xxx`**: script tự dừng, không ghi file nếu thấy. Script: `python data/build_summary.py` |
| Số dòng / số đoạn | 13 Day · 197 cặp (Day, `ref`) · 2.478 lượt lần đầu có chấm · 424 lượt sai (khớp `teacher_wrong_answers.py`) |
| Phiên bản / ngày lấy | Dựng 28/11/2026 từ bản Dataset 1 ở trên |
| Nhãn | thật (số tổng hợp từ data BTC). Phần chia theo lớp, nếu có, là `synthetic` (xem Dataset 3) |
| Giới hạn | Kế thừa mọi giới hạn của Dataset 1 |

## Dataset 3 · Bảng gán học viên → lớp (`hv → lop`) — **`synthetic`**

| | |
|---|---|
| Dùng để làm gì | Chỉ để chạy thử nhánh "có lớp" của §4 (câu thử B01, B05, B10). **Không** dùng làm bằng chứng |
| Từ đâu | Nhóm tự sinh, vì data BTC không gắn học viên với lớp. Lớp L3A / L3B ở `data/training-ops/` là data giả của khoá khác, không nối được với `hv` |
| Xử lý những bước gì | Xếp các mã `hv` có trong `answers.csv` theo thứ tự, xáo với seed = 42, chia lần lượt vào H201 / H202. Bảng gán **chỉ nằm trong bộ nhớ** lúc chạy, không ghi ra file; chỉ số đã gộp theo lớp được ghi vào `by_lop` của Dataset 2. Script: `data/build_summary.py` |
| Số dòng / số đoạn | 2 lớp (H201, H202). Ví dụ Day04: H201 19 học viên / 174 lượt, H202 19 học viên / 208 lượt |
| Phiên bản / ngày lấy | 28/11/2026 |
| Nhãn | `synthetic` (API trả `synthetic: true`, giao diện ghi "Phân lớp giả lập") |
| Giới hạn | Số theo lớp là **giả**: chỉ kiểm được code lọc đúng, không nói gì về lớp thật. Mã lớp "H201" trong câu thử chưa xác nhận là mã thật |

**Data `synthetic` (nhóm tự sinh):** cách sinh: xáo mã học viên rồi chia đều 2 lớp (`data/build_summary.py`) · seed 42 · người kiểm __ · số dòng đã kiểm tay __. Data tự dựng **không phải bằng chứng pain**.

## Dataset 5 · Dữ liệu thử câu đúng / sai (`data/test/`) — **`synthetic`**

| | |
|---|---|
| Dùng để làm gì | **Chỉ** để test giao diện và luồng (thứ tự câu, ngưỡng `mau_nho` N = 9 / 10, Day toàn mẫu nhỏ, Day không có câu sai, bỏ qua lượt làm lại và dòng không chấm). **Không** dùng làm bằng chứng, **không** chạy eval |
| Từ đâu | Nhóm tự sinh bằng `python data/make_test_answers.py` (seed 2026). Số `sai/N` mỗi câu đặt trước trong script; chỉ việc học viên nào sai là ngẫu nhiên |
| Xử lý những bước gì | Ghi `data/test/answers_test.csv` cùng cột với Dataset 1, rồi dựng `data/test/wrong_answers_summary_test.json` bằng `data/build_summary.py` (cùng script với data thật). Dùng bằng biến `SUMMARY_PATH` |
| Số dòng / số đoạn | 425 dòng · 5 Day · 22 câu · 402 lượt lần đầu có chấm · 96 lượt sai · 91 học viên giả lập (`T0001`…) |
| Phiên bản / ngày lấy | 28/11/2026 |
| Nhãn | `synthetic` (JSON có `meta.du_lieu_thu: true`) |
| Giới hạn | Mã câu và khái niệm do nhóm đặt, không phải câu thật của khoá. Bảng kết quả mong đợi: `data/test/README.md` |

## Dataset 4 · Khảo sát Lab Coach / Key Coach (`evidence/survey/results.csv`)

| | |
|---|---|
| Dùng để làm gì | Đào bằng chứng pain của người dùng chính (`spec.md` §0–§2, `evidence/summary.md`). **Không** dùng cho công cụ |
| Từ đâu | Google Form 5 câu của nhóm (`evidence/survey/questions.md`). Bản xuất gốc `data/data/khaosat.xlsx`, không commit |
| Xử lý những bước gì | Đọc file xuất, giữ giờ gửi và câu trả lời, đặt mã R01–R21. Form không thu tên, email. Đếm từng lựa chọn bằng chuỗi con |
| Số dòng / số đoạn | 21 câu trả lời (20 Lab Coach, 1 Key Coach / Day Lead / TA) |
| Phiên bản / ngày lấy | 27/11/2026, gửi 18:31–19:04 |
| Nhãn | thật *(chờ xác nhận mỗi dòng là một người ngoài nhóm tự điền)* |
| Giới hạn | Câu 5 (đoạn văn) trống 21/21. Hai lựa chọn của câu 3 bị dính làm một chuỗi trong file xuất. Lựa chọn "phòng học / lịch dạy" chỉ có từ R11. 11 dòng R11–R21 đến trong 19:02–19:04 |

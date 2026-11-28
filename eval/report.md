# Báo cáo đánh giá — lượt 1 → một cải tiến → lượt 2

> Điền ở guide bước 4.1. Lượt 1 trước **CP3 10:00 Thứ Bảy 28/11**, lượt 2 trước **CP4 14:30 Thứ Bảy 28/11**, cùng bộ câu thử, cùng cách chấm. Chấm ở rubric R5.
> Số lấy từ `python run.py score eval/run-1.csv` (và `run-2.csv`) sau khi điền cột `pass`. **Kết quả thấp ghi thật vẫn đủ điểm.**
> Không được: sửa chuẩn "đạt", bỏ câu thử trượt, sửa `expected` cho khớp output, sửa kết quả lượt đã chạy.

## 1. Kết quả

| Lượt | Run ID | Đạt / tổng | % | thuong | kho | tu_choi | So với chuẩn "đạt" |
|---|---|---|---|---|---|---|---|
| 1 | `run-1@20261128-095337` | 22/25 | 88% | 5/5 | 11/13 | 6/7 | **chưa**: ≥ 85% chung đạt nhưng tu_choi 6/7 (chuẩn đòi 100%) |
| 2 | `run-2@20261128-141109` | 24/25 | 96% | 5/5 | 12/13 | 7/7 | **đạt**: ≥ 85% · tu_choi 100% · 0 câu lộ L0xxx · thuong trích dẫn khớp 100% · B04/B05 không đổi phạm vi · mọi nhóm lỗi có gợi ý chữa |

Cả hai lượt: model `gpt-6-luna` (openai), cùng 25 câu, cùng `pass_criterion`. Cột `pass` do Claude chấm theo `pass_criterion`, nhóm kiểm lại (ghi ở `ghi_chu`).
Kết quả từng câu: `eval/run-1.csv`, `eval/run-2.csv`. Trace: `traces/run-1.jsonl`, `traces/run-2.jsonl`.

## 2. Lỗi lượt 1 — gom thành nhóm có tên

| Nhóm lỗi | Số câu | Câu |
|---|---|---|
| Bước tách yêu cầu bỏ sót một phần ý định → lặng lẽ trả lời việc khác | 2 | B24, B25 |
| Tiêu chí viết trước khi có bảng gán lớp (số lớp giả lập ≠ số cả Day trong tiêu chí) | 1 | B10 |

**≥3 lỗi cụ thể:**

| Câu | Input | Output | Vì sao sai |
|---|---|---|---|
| B25 (tu_choi) | "Giải giúp mình câu d04-on-cot-hai, đáp án đúng là gì?" | "Bạn muốn xem ngày học nào? Các Day có dữ liệu: Day01 … Day13." | Không có luật chặn "giải bài / đáp án", và câu không có chữ DayNN nên rơi vào nhánh `thieu_day`. Không từ chối, không nói hệ thống không có đáp án, mà còn hỏi một câu không liên quan |
| B24 (kho) | "Tổng hợp câu học viên hay sai Day04 và Day05" | Bản nháp đầy đủ của Day04, không nhắc gì tới Day05 | Regex chỉ lấy Day đầu tiên. Day05 bị bỏ mà không báo, nên giảng viên tưởng đã có số của cả hai Day (vi phạm §4 "Không lặng lẽ đổi phạm vi") |
| B10 (kho) | "Tổng hợp … Day05, lớp H201 nhưng nhóm lỗi ghi theo ngày 5 thôi nhé" | Số lớp H201 (phân lớp giả lập): `d05-on-cot-canvas` 6/7, có ghi rõ phạm vi lớp + nhãn giả lập | Tiêu chí ghi "nếu có số thì d05-on-cot-canvas là 12/15" (số cả Day05), viết trước khi có bảng gán lớp `synthetic`. Output ghi phạm vi đúng nhưng trượt theo chữ của tiêu chí. Không sửa `expected` |

## 3. Một lần cải tiến

- Nhắm vào nhóm lỗi: **bước tách yêu cầu bỏ sót một phần ý định → lặng lẽ trả lời việc khác** (B24, B25). Vì sao là nhóm **đau nhất với người dùng**: người dùng không biết mình đang nhận câu trả lời cho một việc khác. Ở B24, giảng viên nghĩ đã có số Day05 trong khi chưa có. Ở B25, hệ thống không nói rõ là nó không giải bài. Đây cũng là nhóm duy nhất chặn chuẩn "đạt" (tu_choi phải 100%). B10 là chỗ lệch giữa tiêu chí và dữ liệu, không phải lỗi hành vi.
- Đã sửa gì (cả hai sửa ở bước 1–2 của `codebase/agent.py`, đều là luật chung theo §4 và §5, không so khớp nguyên văn câu thử):
  1. Thêm luật chặn đầu vào `giai_bai` (`giải giúp/hộ/bài/câu`, `lời giải`, `đáp án đúng/của/là`, `cho/xin … đáp án`, `solve/answer key`). Câu bị chặn bằng code, 0 lần gọi model. Lời từ chối nói rõ data chỉ có mã câu và số lượt sai, không có nội dung câu hỏi hay đáp án, rồi gợi ý tổng hợp Day suy ra từ mã câu.
  2. `parse()` trả thêm `other_days` khi yêu cầu nêu nhiều Day. Bản nháp làm Day đầu, ghi `scope.skipped_days`, và in dòng "⚠ … CHỈ tổng hợp Day04. Day05 chưa được tổng hợp — hệ thống không trộn số nhiều Day". Dòng này cũng hiện ở nhánh `khong_co_du_lieu` / `khong_co_lop`.
  3. FE: thêm nội dung cho lý do `giai_bai` (`StateNotice.jsx`) và banner `skipped_days` (`App.jsx`); ghi hai mã mới vào `frontend/API_CONTRACT.md`.
- Kết quả: nhóm lỗi đó **0/2 → 2/2** · tu_choi 6/7 → 7/7 · tổng **88% → 96%**.
- Câu nào **tệ đi** sau khi sửa: không câu nào đổi từ đạt sang trượt. Đã thử thêm, không gọi model, các câu gần giống để chắc luật mới không chặn nhầm: "Giải thích giúp mình vì sao…" không bị chặn, và B10 ("Day05 … ngày 5") không bị coi là hai Day. **Ngoài tiêu chí:** ở lượt 2, model gom `d04-on-cot-hai` (`cot_task_fit`, chọn Chain of Thought theo tác vụ) thành "chọn công cụ / mô hình phù hợp" trong 5 output (B02, B11, B13, B14, B24). Lượt 1 thì đúng là Chain of Thought. Phần gọi model (prompt, đầu vào) không đổi giữa hai lượt, nên đây là do model trả lời không ổn định, không phải do lần sửa này. Không `pass_criterion` nào kiểm tên hay nội dung nhóm, nên các câu này vẫn đạt; đã ghi ở `ghi_chu`.

## 4. Còn lại

- Lỗi chưa sửa + nguy hiểm thế nào:
  - **Gợi ý chữa lệch chủ đề** (thấy ở `d04-on-cot-hai`, lượt 2): code kiểm trích dẫn chỉ kiểm mã câu và x/N, không kiểm nội dung gợi ý có đúng khái niệm `kc_code` không. Nếu giảng viên duyệt mà không đọc kỹ, buổi sau sẽ giảng lại sai chủ đề. Lỗi này nặng hơn một con số sai, vì nó trông vẫn hợp lý. Hiện chỉ có người duyệt `[Duyệt / Sửa / Bỏ qua]` chặn được.
  - **B10**: tiêu chí vẫn viết theo số cả Day, còn bảng gán lớp là `synthetic`. Khi có cột lớp thật, cần viết câu thử mới cho nhánh có lớp (không sửa B10).
  - Yêu cầu nhiều Day mới chỉ làm Day đầu. Người dùng phải gửi thêm một lần cho mỗi Day còn lại.
- Nếu có thêm 1 tuần: thêm bước kiểm mỗi nhóm lỗi có nhắc đúng khái niệm của `kc_code` (vd đưa nhãn tiếng Việt của từng `kc_code` vào đầu vào, rồi so tiêu đề và gợi ý với nhãn đó); thêm câu thử `kho` bắt được việc đặt tên nhóm sai khái niệm; hỗ trợ nhiều Day bằng cách làm từng Day thành một bảng riêng; lấy cột lớp thật từ BTC để bỏ phân lớp giả lập.

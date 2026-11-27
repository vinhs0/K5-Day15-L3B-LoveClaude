# H2 — Câu hỏi giữa video và bài ôn cuối ngày (đào data)

> Script chạy lại: `python starter-repo/evidence/scripts/h2_quiz.py [thư_mục_data]` (chỉ dùng thư viện chuẩn). Mọi số trong file này lấy từ output của script.

## 1. Cách đếm (viết trước khi chạy)

Giả thuyết H2 (viết trước khi đếm, không chỉnh theo số): *"Học viên bỏ qua hoặc tua qua câu hỏi giữa video để xem cho xong, nên không biết mình chưa hiểu chỗ nào trước khi lên lớp; hậu quả là sai ở bài ôn cuối ngày."* Đúng nếu: (a) >= 30% lượt câu hỏi giữa video bị bỏ qua, VÀ (b) tỉ lệ đúng lần đầu ở `pre_post_post` < 70%.

Quy ước chung: "active" = mã `hv` xuất hiện ít nhất 1 dòng trong `events.csv` (README nói 436; script kiểm lại). Cửa sổ dữ liệu 05/11–25/11/2026 = 21 ngày. Giờ UTC, chỉ dùng để xếp thứ tự.

| # | Đếm gì | Trên tập nào / lọc | Mẫu số |
|---|---|---|---|
| C1 | Bỏ qua câu hỏi giữa video | dòng `quiz_item_dismissed` có `skipped_stop`=true | (a) số dòng `quiz_item_opened` (2.153) — theo đúng chữ của giả thuyết; (b) số dòng `quiz_item_dismissed` (2.099) — để so |
| C2 | Mở câu hỏi mà không có dòng đóng nào theo sau | `quiz_item_opened` không có `quiz_item_dismissed` cùng (hv, question_id) trước lần mở kế tiếp | số dòng `quiz_item_opened` |
| C3 | Đóng rất nhanh (proxy "bấm cho qua") | thời gian từ mở tới đóng < 3s / < 5s / < 10s, ghép mở–đóng cùng (hv, question_id) | số cặp mở–đóng ghép được |
| C4 | Tua qua câu hỏi, theo cờ gốc | `video_seeked` có `crossed_stop`=true | tổng dòng `video_seeked` |
| C5 | Tua qua câu hỏi, tự tính lại (vì cờ gốc có thể không hoạt động) | `video_seeked` tiến (to > from) trên video có câu hỏi, và from < giây-hiện-câu-hỏi <= to, giây hiện lấy từ `quiz_item_opened.at_video_seconds` cùng `quiz_key` | số lượt tua tiến trên các video có câu hỏi |
| C6 | Xem lướt qua mốc câu hỏi mà không hiện câu | (hv, câu hỏi) có đoạn xem (`video_segments_flushed.segments`) phủ quá mốc + 2s nhưng học viên không có dòng `quiz_item_opened` nào cho câu đó | số (hv, câu hỏi) có đoạn xem tới mốc |
| C7 | Đúng lần đầu ở ôn cuối ngày | `answers.csv`, `nguon`=pre_post_post, `lan_thu`=1, `was_correct` True/False | số lần trả lời lần đầu (1.968) |
| C8 | Đúng lần đầu ở câu hỏi giữa video | `nguon`=video_quiz, `lan_thu`=1 | số dòng (rất ít, xem giới hạn) |
| C9 | Đúng lần đầu theo KC / bài / câu | như C7, nhóm theo `kc_code` / `lesson_id` / `ref`; chỉ liệt kê nhóm n >= 15 (KC, câu) hoặc mọi bài | số lần trả lời lần đầu của nhóm |
| C10 | Tương quan "có hiện câu giữa video" với đúng ở ôn cuối ngày | mức (hv, bài) trên bài có câu giữa video: nhóm A = có >= 1 `quiz_item_opened` trong bài **trước** lúc trả lời bài ôn; nhóm B = không; và nhóm C = có đóng nhanh < 5s / bỏ qua. So % đúng lần đầu | số lần trả lời lần đầu của từng nhóm. Chỉ là tương quan. Không ghép được tới từng KC vì `kc_code` của câu giữa video là mã module còn của bài ôn là mã khái niệm |
| C11 | Sau khi sai ở bài ôn | trong 399 lần sai lần đầu: có `lan_thu`=2 cho cùng câu không; có câu đúng sau đó cùng (hv, `kc_code`) không; có dòng thưởng `sua_sai` không; `co_feedback` | số lần sai lần đầu ở C7 |
| C12 | Câu dự đoán (`du_doan`=True) | đúng lần đầu, so với không phải dự đoán, ở `thuc_hanh` | số lần trả lời lần đầu cùng nhóm |
| C13 | Tự giải thích (`giai_thich`) | số lượt, số người, độ dài ký tự (`do_dai_noi_dung`), điểm rubric `y_moi` | mẫu số "cơ hội" gần đúng = số `lab_opened` của các lab có bước giải thích (suy ra từ `ref` explain:lab:...) |
| C14 | Mini-lab | `lab_completed` (steps_done, skipped) so với `lab_opened`; cặp (hv, lab) mở nhưng không hoàn thành | số (hv, lab) đã mở / số dòng `lab_completed` |
| C15 | Sổ hiểu bài | số người mở, số lượt mở có `y_da_viet`>0, số lượt AI nhận xét, mức đạt | số active (436) và số active có hoạt động từ 17/11 (ngày đầu tiên thấy sự kiện sổ) |
| C16 | Impact | người bị ảnh hưởng, tần suất/người, quy tháng, điểm thưởng | active = 436; quy tháng = nhân 30/21 |

Bộ lọc/ghi chú: không so `maic` với `tutor`. Không xếp hạng học viên; chỉ mã học viên dùng làm ví dụ. Không chỉnh ngưỡng sau khi thấy số (ngưỡng 30% và 70% là của giả thuyết).

Ngưỡng và định nghĩa ở trên giữ nguyên sau khi chạy, trừ hai chỗ phải sửa/thêm và được ghi rõ: (i) C5/C6 ban đầu ghép câu hỏi với video theo `quiz_key`, nhưng `quiz_key` hoá ra là một mã cho cả ngày, nên đã ghép lại theo (bài, module); (ii) C17/C18 là phần khám phá thêm, thêm sau khi đã thấy dữ liệu.

## 2. Đọc trước, đếm sau

Đọc 30–50 dòng JSON mỗi loại (`quiz_item_opened`, `quiz_item_dismissed`, `video_seeked`, `answer_submitted`, `lab_*`, `so_hieu_bai_*`) rồi đối chiếu `answers.csv`. Các *kiểu* hành vi thấy được:

1. Câu hỏi giữa video: mỗi lần mở là một cặp `quiz_item_opened` → `quiz_item_dismissed`; `skipped_stop` hầu hết là `false`; trung vị mở→đóng là 15,6s. Có 13 `quiz_key` nhưng chúng là mã `dXX-rY-v01` chung cho cả ngày, không phải mã video của từng module.
2. **Không có dòng trả lời nào cho câu giữa video trước ngày 25/11.** `answers.csv` chỉ có 7 dòng `video_quiz` (tất cả Day13, 25/11, 2 người). 2.123 trong 2.153 lượt mở (UTC) xảy ra trước 25/11 và không có dòng trả lời đi kèm. Với 7 lượt mở Day13 ngày 25/11 thì có đúng 7 dòng trả lời khớp. Nghĩa là: không quan sát được đúng/sai hay có trả lời của câu giữa video trước 25/11, chỉ có cờ `skipped_stop`.
3. Cờ `crossed_stop` của `video_seeked` luôn `false` (0/4.322): cờ này không dùng được. Tôi tự tính lại bằng giây hiện câu hỏi (C5) và bằng đoạn xem (C6).
4. Câu ôn cuối ngày (`pre_post_post`): mỗi câu chỉ có **một lần** trả lời lần đầu (`lan_thu`=1); chỉ có 2 dòng `lan_thu`=2 trong cả nhóm. Mỗi câu ứng với đúng một KC (156 câu = 156 KC). Mọi dòng đều có `co_feedback`=True (xem đáp án ngay).
5. Chỉ 77 người (17,7% trên 436) có dòng `pre_post_post`, mỗi người trung bình 25,6 câu.
6. Câu dự đoán (`du_doan`=True) chỉ xuất hiện trong `thuc_hanh` (219 dòng); không có ở video hay bài ôn.
7. `giai_thich` nằm ở 5 lab có ô "lý do/viết lại"; mini-lab có thể bấm bỏ qua (`skipped`=true, `steps_done` < `steps`).
8. Sổ hiểu bài chỉ có sự kiện từ 17/11; phần lớn lượt mở có `y_da_viet`=0.

## 3. Kết quả

Mọi số lấy từ output `h2_quiz.py` (mã C trùng mục 1).

### 3.1 Điều kiện (a): bỏ qua / tua qua câu hỏi giữa video

| Đếm gì | x/N | % | Ghi chú |
|---|---|---|---|
| C1a `skipped_stop`=true / lượt mở câu hỏi | 21/2.153 | 1,0% | Ngưỡng H2: >= 30%. **Không đạt** |
| C1b `skipped_stop`=true / lượt đóng | 21/2.099 | 1,0% | |
| Người có >= 1 lần bỏ qua | 17/436 | 3,9% | 189/436 (43,3%) người từng thấy >= 1 câu |
| C2 mở mà không có lượt đóng theo sau | 54/2.153 | 2,5% | rời trang/đóng tab |
| C3 đóng nhanh < 3s / 5s / 10s (proxy bấm cho qua) | 25/2.099; 153/2.099; 650/2.099 | 1,2%; 7,3%; 31,0% | Chỉ mức < 10s chạm 30%, nhưng 10s là ngưỡng tự đặt khi trung vị đọc+chọn là 15,6s; không coi là "bỏ qua" |
| C4 `crossed_stop`=true / lượt tua | 0/4.322 | 0,0% | Cờ không hoạt động |
| C5 lượt tua tiến vượt qua mốc một câu (tự tính) | 341/1.638 | 20,8% | 111/436 người (25,5%). Tua tiến là 1.638/4.322 lượt tua |
| C6 (người, câu) xem tới mốc, có đoạn xem phủ qua mốc mà **không** hiện câu | 130/2.135 | 6,1% | 46/436 người (10,6%) |
| C6b gộp: không hiện câu hoặc chỉ có lượt đóng bỏ qua | 143/2.135 | 6,7% | 52/436 người (11,9%) |

Đọc: mọi cách đếm "bỏ qua" đều dưới 30% (1,0% / 6,7%), trừ proxy lỏng nhất. Hơn 20% lượt tua tiến có vượt mốc câu hỏi, nhưng chỉ 6,1% (người, câu) cuối cùng không được hiện câu.

### 3.2 Điều kiện (b): đúng lần đầu ở ôn cuối ngày

| Đếm gì | x/N | % | Ghi chú |
|---|---|---|---|
| C7 `pre_post_post` lần đầu đúng | 1.569/1.968 | 79,7% | Ngưỡng H2: < 70%. **Không đạt** (cao hơn 70%). Chỉ 77 người làm |
| C8 `video_quiz` lần đầu đúng | 5/7 | 71,4% | Chỉ 7 dòng, Day13, 2 người: không kết luận |
| C9a bài thấp nhất | Day13 9/19; Day06 52/93; Day05 125/180 | 47,4%; 55,9%; 69,4% | Các bài còn lại 75,0%–89,6%. Day13 n nhỏ |
| C9b KC (= một câu) thấp nhất, n >= 15 | ai_product_canvas 3/15; agentic_fit_scoring_decision 8/20; feedback_signal_types 7/15; react_reasoning_acting_pattern 9/18; ai_uncertainty_layers 8/15 | 20,0%; 40,0%; 46,7%; 50,0%; 53,3% | Có 59 KC n >= 15 trên 156 KC; 17/59 đúng >= 90%. Aggregate theo KC, không theo người |
| C9c câu tương ứng | `d05-on-cot-canvas`, `d03-on-tong-5-diem`, `d05-on-tin-hieu-ngam`, `d03-on-buoc-quan-sat`, `d05-on-khong-doi-code` | | cùng thứ tự với dòng trên |
| Người có >= 1 lần sai lần đầu | 69/436 (69/77 người làm ôn) | 15,8% (89,6%) | 46 người sai >= 3 câu; trung bình 5,78 câu sai/người có sai |
| Đúng khi trả lời < 5s vs >= 5s | 20/27 vs 1.547/1.937 | 74,1% vs 79,9% | n nhỏ (27) ở nhóm nhanh; trung vị 20,5s/câu |

### 3.3 Tương quan: hiện câu giữa video vs đúng ở bài ôn (C10, chỉ tương quan, n nhỏ)

| Nhóm (người, bài) trên các bài có câu giữa video | đúng lần đầu | Ghi chú |
|---|---|---|
| A: có hiện >= 1 câu trước khi làm bài ôn | 1.332/1.646 (80,9%) | 64 người |
| B: không hiện câu nào trước khi làm bài ôn | 237/322 (73,6%) | 21 người; 8 người nằm ở cả A và B |
| Chỉ 8 người ở cả hai nhóm (so trong cùng người) | A 127/149 (85,2%) vs B 74/99 (74,7%) | n rất nhỏ |
| Trong A: có đóng nhanh < 5s ở bài đó | 454/553 (82,1%) | vs không đóng nhanh 878/1.093 (80,3%) |
| Trong A: có `skipped_stop` ở bài đó | 36/42 (85,7%) | vs không skip 1.296/1.604 (80,8%); chỉ 42 lần trả lời |

Hướng ngược với H2: người bỏ qua không sai nhiều hơn (85,7% vs 80,8%, n=42, không có ý nghĩa thống kê); người **không** thấy câu giữa video có tỉ lệ đúng thấp hơn 7,3 điểm phần trăm (73,6% vs 80,9%).

### 3.4 Sau khi sai, dự đoán, tự giải thích, lab, Sổ hiểu bài

| Đếm gì | x/N | % | Ghi chú |
|---|---|---|---|
| C11 sai lần đầu ở ôn rồi trả lời lại cùng câu (`lan_thu`>=2) | 0/399 | 0,0% | |
| ... sau đó có câu đúng khác cùng người + `kc_code` | 1/399 | 0,3% | Không có câu thứ hai cho cùng KC để kiểm lại |
| ... có thấy đáp án/lời giải (`co_feedback`) | 1.968/1.968 | 100% | Xem được nhưng không có vòng kiểm lại |
| Thưởng `sua_sai` / lần sai lần đầu | 9/399 | 2,3% | 8 người, 18 điểm; 4 trong 9 từ bài ôn, 5 từ thực hành (quy tắc thưởng của hệ thống rộng hơn so khớp `kc_code` của tôi) |
| Nhắn AI trong 10 phút sau lần sai đầu | 52/399 | 13,0% | |
| C12 `thuc_hanh` lần đầu đúng, câu `du_doan`=True | 219/219 | 100,0% | 87 người; tất cả được thưởng `du_doan` |
| ... câu không phải dự đoán | 261/284 | 91,9% | |
| C13 `giai_thich` / lượt mở lab có ô giải thích | 20/49 | 40,8% | 18 người; mẫu số gần đúng = 49 lượt `lab_opened` của 5 lab có ô giải thích |
| ... độ dài ký tự | trung vị 81 (20–370) | | 5/20 (25,0%) < 30 ký tự; 9/20 (45,0%) >= 100 |
| ... điểm `y_moi`=2 (ý riêng) | 4/18 đã chấm | 22,2% | 2 dòng `bo_qua`; 0 thưởng `giai_thich` |
| C14 (người, lab) mở nhưng không có `lab_completed` | 96/538 | 17,8% | 147 người mở lab |
| ... `lab_completed` có `skipped`=true | 102/453 | 22,5% | 63/147 người mở lab (42,9%) có >= 1 lần bỏ qua |
| ... lab có nhiều lượt hoàn thành là bỏ qua (opened >= 15) | d02-lab-hoi-dong-gate 10/17; d07-lab-ngan-sach-context 5/10; d08-lab-crash-test 9/19 | 59%; 50%; 47% | % = bỏ qua / lượt hoàn thành. `thuc_hanh` lần đầu đúng chung 480/503 (95,4%) |
| C15 mở Sổ hiểu bài | 51/436 người; 228 lượt | 11,7% | 51/183 (27,9%) người active từ 17/11 |
| ... lượt mở có >= 1 ý đã viết | 13/228 | 5,7% | |
| ... AI nhận xét | 56 lượt, 9 người | | mức: hieu_tot 24, can_cung_co 22, xem_lai 10 |
| ... thẻ ôn tập hiện / bấm | 2 / 1 | | |

### 3.5 Khám phá thêm (thêm sau khi thấy dữ liệu; C17/C18)

| Đếm gì | x/N | % | Ghi chú |
|---|---|---|---|
| C17 (người, video có câu hỏi) đã mở và xem tới câu hỏi đầu tiên của video | 1.982/3.885 | 51,0% | Gần nửa lượt mở video chưa tới câu hỏi đầu (theo `segments`, có thể thiếu đoạn chưa flush) |
| Người mở >= 1 video có câu hỏi và thấy >= 1 câu | 189/430 | 44,0% | |
| C18 (người, bài) đã mở video và có làm bài ôn cuối ngày | 181/1.563 | 11,6% | |
| Người mở video và có làm >= 1 bài ôn | 77/431 | 17,9% | |
| C18b (người, bài) có đánh dấu xong >= 1 module và có làm bài ôn | 161/481 | 33,5% | |
| C18c (người, bài) đánh dấu xong >= 4 module và có làm bài ôn | 151/273 | 55,3% | |

## 4. Ví dụ cụ thể

1. **Bỏ qua câu hỏi (C1):** L0503 bấm bỏ qua `day01-ai-llm-foundation:m01:s007` lúc 2026-11-05T13:32 UTC (đóng sau 2,5s: 13:32:42,2 → 13:32:44,7) và `day02-ai-problem-definition:m01:s006` ngày 09/11. L0379 và L0488 cũng bỏ qua `day01...:m01:s007` (10/11 và 11/11); 11/21 lần bỏ qua nằm ở Day01.
2. **Sai ở bài ôn (A00611):** L0213 trả lời `d01-on-chatbot-la-ung-dung` lần đầu, chọn C, sai, mất 32,2s (`answered_after_ms`=32.189); không có `lan_thu`=2. Câu này toàn lớp đúng 25/41 (61,0%).
3. **Câu khó nhất theo aggregate:** `d05-on-cot-canvas` (KC `ai_product_canvas`) đúng 3/15 (20,0%); `d03-on-tong-5-diem` 8/20 (40,0%).
4. **Sửa sai được ghi nhận:** `sua_sai` chỉ 9 dòng; hai dòng nguồn bài ôn là A03431 (L0698, `d02-on-can-agent`, đúng) và A01729 (L0698, `d02-on-chua-ai-chiu-trach-nhiem`, đúng).
5. **Video quiz Day13 duy nhất có dữ liệu trả lời:** A01200 (L0247, `day13-launch-economics:m01:s008`, sai, 25/11 00:16 UTC) và A01809 (L0247, `...:m03:s024`, sai); 7 dòng video_quiz, 5 đúng.
6. **Tự giải thích rất ngắn:** A01160 (L0211, `lab:d04-lab-soi-system-prompt:viet-lai`) và A01229 (L0608, `lab:d02-lab-hoi-dong-gate:ly-do`), mỗi câu 20 ký tự.
7. **Bấm bỏ qua mini-lab:** L0287, `d01-lab-ban-la-llm`, `lab_completed` có `skipped`=true, `steps_done`=1/2 lúc 2026-11-05T18:16 UTC; trước đó A01733 (`doan-roi-chay`, câu dự đoán) đúng.
8. **Sổ hiểu bài trống:** L0057 mở sổ 3 lần liên tiếp ngày 17/11 (04:35–04:36 UTC), module-2, `y_da_viet`=0/4 ý.

## 5. Giới hạn của data + câu hỏi phỏng vấn để kiểm lại

Giới hạn (data nói *cái gì*, không nói *vì sao*):

- `skipped_stop`=false **không chứng minh** đã trả lời: dòng trả lời câu giữa video chỉ được ghi từ 25/11 (7 dòng). Tỉ lệ bỏ qua 1,0% chỉ dựa vào cờ này.
- Cờ `crossed_stop` hỏng (0/4.322); C5/C6 là ước lượng tự tính từ `at_video_seconds` ghép theo (bài, module) và `segments` (có thể thiếu đoạn xem chưa kịp flush).
- Tỉ lệ đúng 79,7% đến từ **77 người làm bài ôn** (17,7% active); người không làm không có trong mẫu số, nên không biết cả lớp đúng bao nhiêu. Có thể người yếu hơn không làm bài ôn (thiên lệch chọn mẫu), hoặc bài ôn không bắt buộc / khó tìm (data không cho biết).
- Mỗi câu ôn chỉ làm một lần và mỗi KC chỉ có một câu: không đo được "sửa sai" hay tiến bộ theo thời gian; "0/399 làm lại" có thể do giao diện không cho làm lại chứ không phải do học viên không muốn.
- C10 là tương quan; (người, bài) lặp trong cùng người; nhóm bỏ qua chỉ 42 lượt trả lời; câu giữa video và câu ôn không ghép được theo KC (mã khác nhau).
- Ngưỡng "đóng nhanh" (3/5/10s) là proxy tự đặt, không có đáp án đúng. Sổ hiểu bài chỉ có sự kiện từ 17/11. Không so `maic` với `tutor`.
- Không có chữ học viên viết, nên không biết chất lượng ý, chỉ biết độ dài và điểm rubric.

Câu hỏi phỏng vấn để kiểm lại:

1. "Khi câu hỏi hiện giữa video, bạn thường làm gì (trả lời / bấm đóng / đọc lướt rồi tiếp tục)? Lần gần nhất thì sao?"
2. "Sau khi xem đáp án sai ở bài ôn, bạn làm gì tiếp (đọc lại video, hỏi AI, bỏ qua)? Bạn có muốn làm lại cùng ý đó không?"
3. "Bài ôn cuối ngày: bạn có biết nó ở đâu không, có coi là bắt buộc không, vì sao làm hoặc không làm?"
4. "Video thường dừng ở phút nào thì bạn thoát? Vì sao (dài, khó, hết giờ, mạng)?"
5. "Khi bấm bỏ qua mini-lab, bạn nghĩ gì? Lab nào bạn thấy khó hoặc vô ích?"
6. "Sổ hiểu bài: bạn có biết nó dùng để làm gì không? Điều gì khiến bạn mở nhưng không viết?"

## 6. Số cho bảng impact

Quy mô: cửa sổ 21 ngày (05/11–25/11); quy tháng = nhân 30/21 = 1,43 *(tự ước tính, giả định hành vi 3 tuần lặp lại đều)*.

| Chỉ số | Số từ data | Quy tháng |
|---|---|---|
| Người sai >= 1 lần đầu ở bài ôn | 69/436 (15,8%); 69/77 người làm ôn (89,6%) | |
| Số lần sai lần đầu | 399; 0,92/người active; 5,78/người có sai (21 ngày) | 1,31/người active; 8,26/người có sai *(tự ước tính)* |
| Người thấy >= 1 câu giữa video / người mở video có câu | 189/430 (44,0%) | |
| Người có >= 1 lần bỏ qua câu giữa video | 17/436 (3,9%) | 21 lượt/3 tuần ≈ 30 lượt/tháng *(tự ước tính)* |
| Lượt mở video không tới câu hỏi đầu | 1.903/3.885 (49,0% = 100% − 51,0%) | |
| Người mở video nhưng không làm bài ôn nào | 354/431 (82,1% = 431 − 77) | |
| Sai mà không có vòng kiểm lại (không `lan_thu`=2, không câu đúng sau cùng KC) | 398/399 (99,7%) | |
| Điểm thưởng `sua_sai` đã nhận | 9 dòng = 18 điểm (`diem`=2 mỗi dòng) | |
| Điểm `sua_sai` chưa nhận trên các lần sai | 390 lần x 2 = 780 điểm | *(tự ước tính, nếu mỗi lần sai đều có cơ hội sửa)* |
| Lab bỏ qua | 102/453 (22,5%); 63/147 người (42,9%) | |
| Sổ hiểu bài được dùng | 51/436 (11,7%); 13/228 lượt có ý đã viết (5,7%) | |

Không đo được từ data: thời gian mất khi sai, điểm kiểm tra thật, lý do bỏ video. Mọi con số tiền/thời gian nếu dùng phải đánh dấu *(tự ước tính)*.

## 7. Kết luận

**H2 sai (không được ủng hộ) ở cả hai điều kiện.**

- (a) Bỏ qua câu hỏi giữa video: 21/2.153 (1,0%), không đạt ngưỡng 30%. Cờ tua `crossed_stop` hỏng (0/4.322); cách tự tính thì (người, câu) bị bỏ là 143/2.135 (6,7%). Chỉ khi coi "đóng dưới 10 giây" là bỏ qua mới tới 31,0%, mà đó là ngưỡng lỏng không có cơ sở.
- (b) Đúng lần đầu ở bài ôn: 1.569/1.968 (79,7%), cao hơn 70%, và đây còn là mẫu tự chọn 77 người.
- Tương quan C10 đi ngược H2: người bỏ qua đúng 85,7% (36/42); người không thấy câu giữa video đúng 73,6% (237/322) so với 80,9% khi có thấy (1.332/1.646). Nhỏ và chỉ là tương quan.

**Cần đổi giả thuyết.** Dữ liệu chỉ ra các nỗi đau mạnh hơn trong cùng khu vực (đều là "WHAT", chưa phải "WHY"):

1. **Bài ôn cuối ngày ít được làm:** 181/1.563 (11,6%) cặp (người, bài) đã mở video có làm bài ôn; 77/431 (17,9%) người mở video làm >= 1 bài ôn. Ngay cả khi đã đánh dấu xong >= 4 module thì chỉ 151/273 (55,3%) làm bài ôn.
2. **Sai xong là hết, không có vòng kiểm lại:** 0/399 làm lại, 398/399 không có câu đúng sau cùng KC, thưởng `sua_sai` chỉ 9/399 (2,3%). Học viên có xem đáp án (100%) nhưng không có bước thử lại. Sai tập trung ở vài KC (ai_product_canvas 3/15, agentic_fit_scoring_decision 8/20) và bài Day06 (52/93, 55,9%).
3. **Rời video trước khi tới câu hỏi:** 1.982/3.885 (51,0%) lượt mở video có câu hỏi mới tới câu đầu tiên; 241/430 (56,0%) người mở video chưa từng thấy câu nào. Vấn đề không phải "bỏ qua câu hỏi" mà là "không tới được câu hỏi".
4. **Tự giải thích mỏng, Sổ hiểu bài và lab bị bỏ:** `giai_thich` 20 lượt, trung vị 81 ký tự, `y_moi`=2 chỉ 4/18; Sổ hiểu bài 13/228 lượt mở có ý đã viết; lab bấm bỏ qua 102/453 (22,5%).

Giả thuyết thay thế đề xuất, cần kiểm bằng phỏng vấn: *"Học viên không quay lại sửa chỗ sai vì quy trình dừng ở lúc xem đáp án, và phần lớn không bao giờ tới được câu hỏi hoặc bài ôn."* Chưa chứng minh được nguyên nhân; xem câu hỏi ở mục 5.

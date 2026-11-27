# H3 — Không kịp xem hết pre-class, học dồn tối hôm trước hoặc bỏ dở

> Script chạy lại được: `starter-repo/evidence/scripts/h3_completion.py [thư_mục_data]` (stdlib, đọc stream events.csv, in mọi số trong file này). Data: `data/preclass/` (05/11–25/11/2026, Day01–Day13). Giờ UTC đã đổi sang giờ Việt Nam (UTC+7).

**Giả thuyết H3 (viết trước khi đếm):** "Học viên không kịp xem hết pre-class trước buổi học trên lớp, học dồn vào tối hôm trước hoặc bỏ dở, nên lên lớp thiếu nền."
**Đúng nếu:** (1) ≥50% học viên có hoạt động ở một ngày học mà không xong hết các module của ngày đó, **HOẶC** (2) ≥40% lượt học diễn ra sau 21:00 giờ VN.

---

## 1. Cách đếm (viết trước khi chạy)

**Tập học viên.** A = học viên có ≥1 dòng `actor = learner` trong `events.csv` → kỳ vọng **436/721 tài khoản** (khớp README). Mẫu số từng phép tính ghi ngay cột "x/N" ở mục 3; không phép nào dùng 721.

**Gán sự kiện vào DayNN.** `lesson_id` dạng `program-dayNN:…`; nếu trống (2.518 dòng video không có lesson_id) thì lấy từ mã video `dNN-…`. Dòng AI (`actor = agent`, 1.260 dòng) bị bỏ.

**"Hoạt động ở Day D" (hv, D)** = hv có ≥1 dòng học viên gắn với Day D (mở bài, mở/xem video, trả lời, hoàn thành module…) hoặc có module hoàn thành của Day D. Đơn vị đếm chính: **learner-day = một cặp (học viên, Day) có hoạt động**.

**"Xong hết module của ngày"** = `completed_items.csv` có đủ `module-1…module-M` của Day đó. M lấy từ data (module-N lớn nhất thấy được): Day01 = 5, Day02–Day13 = 6. Lab và `kiem-tra-cuoi-ngay` **không** tính là module (coi là thêm).

**Tiêu chí 1 (chốt trước):** số learner-day chưa xong hết / tổng learner-day có hoạt động. Mẫu số của từng Day = học viên có hoạt động đúng Day đó (không phải 436). Cách tính phụ (nêu rõ là phụ): theo học viên = hv có ≥1 Day hoạt động mà chưa xong hết / 436. Biến thể chặt hơn: chỉ learner-day mở ≥2 video khác nhau (loại người chỉ ghé qua).

**Tiêu chí 2 (chốt trước):** "lượt học" = một dòng `video_opened`; đếm lượt có giờ VN 21:00–23:59 / tổng 7.254 lượt. Phụ: `session_started`, mọi sự kiện học viên (trừ `app_visibility_changed`), giây xem từ segments, module hoàn thành; 00:00–04:59 báo riêng.

**Video.** Xem hết = có `video_ended` cho cặp (hv, video) (mẫu số: cặp đã mở). Coverage = hợp các đoạn `segments` của mọi lần flush / độ dài video (mẫu số: cặp đã mở và biết độ dài; 6 cặp không biết độ dài bị loại). Tốc độ phát: `last_rate`, `rate_changes`. Stall: `stall_count`, `stall_ms`. Rời tab: `hidden_count` trong flush và `app_visibility_changed`.

**Gần giờ lớp.** Data **không có lịch lớp thật**. *Giả định (tự suy, không bịa lịch):* "ngày lớp" DayNN ≈ ngày VN có nhiều sự kiện học viên nhất gắn với Day đó ("ngày đông nhất"); khung giờ lớp nghi ngờ = khung (ngày, giờ VN) có ≥30 học viên khác nhau cùng mở video. Cả hai chỉ là proxy, nêu rõ ở mục 3 và 5.

**Rời bỏ.** Cohort = hv hoạt động Day01; hỏi còn hoạt động ở Day ≥ k. Thiết bị = `session_started.device_class`.

**Quy ước tần suất.** Cửa sổ dữ liệu 21 ngày (05–25/11). Tháng = nhân 30/21, giả định nhịp học giữ nguyên (khoá thật chỉ chạy Day01–13 nên đây là ước lượng thô).

*Thứ tự làm việc, nói thật:* tiêu chí 1–2 và các định nghĩa trên được chốt sau khi đọc mẫu dữ liệu, trước khi chạy đếm. Hai kiểm tra **bổ sung sau khi thấy kết quả** (khung giờ đồng thời; đối chiếu `video_ended` với module) được gắn nhãn "bổ sung" bên dưới, không dùng để quyết định ngưỡng H3.

## 2. Đọc trước, đếm sau

Đã đọc 30–50 dòng mỗi loại sự kiện chính; các **loại hành vi** thấy được:

- **Mở bài / phiên:** `session_started` (device_class computer/phone/tablet), `logged_in`, `lecture_opened` (3.982), `view_opened`.
- **Video:** `video_opened` có `open_count` (mở lần thứ mấy) và `resume_from`; `video_segments_flushed` ghi định kỳ khi **pause / hidden / ended / unmount** (13.328 / 7.070 / 1.867 / 486 trên 22.751) — nhiều flush `hidden` có `segments` rỗng (12.356/22.751 flush rỗng), tức mở video rồi chuyển tab trước khi có đoạn nào được ghi; `video_ended`; `video_seeked` (`by = player` 4.282, `link` 40).
- **Tab:** `app_visibility_changed` 30.948 dòng (53,3% là visible = false).
- **Câu hỏi:** `quiz_item_opened/dismissed`, `answer_submitted`; **lab** `lab_opened/lab_completed` (có `skipped`).
- **Tiến độ:** `item_completed` (2.472, trùng `completed_items.csv`), gồm module-1…6, lab, kiểm tra cuối ngày.
- **Hỏi AI, gõ chữ:** không phải trọng tâm H3.
- **Phát hiện khi đọc payload:** `last_rate` luôn = 1 và `rate_changes` luôn = 0 → data **không có hành vi tăng tốc** (không test được "xem tốc độ cao"). `stall_count` > 0 chỉ 2/22.751 flush. Mốc ghi nhật ký: `video_opened`, `session_started` từ 05/11 04:11 UTC; `video_ended`, flush, `item_completed`, `answer_submitted` từ khoảng 05/11 09:28–13:35 UTC (vài giờ sau) — chênh nhỏ, nhưng có.
- Dữ liệu 05/11–08/11 rất ít (≤135 lượt mở video/ngày) so với 09/11 (758): khoá chạy chính thức từ ~09/11.

## 3. Kết quả

### 3a. Hai tiêu chí của H3

| Đếm gì | x/N | % | Ghi chú |
|---|---|---|---|
| **TC1** learner-day chưa xong hết module của ngày | 1.349/1.566 | **86,1%** | N = cặp (hv, Day) có hoạt động, 13 Day gộp. Ngưỡng ≥50% → **ĐẠT** |
| TC1 phụ: hv có ≥1 Day hoạt động mà chưa xong hết | 429/436 | 98,4% | N = hv hoạt động |
| TC1 chặt: learner-day mở ≥2 video khác nhau, chưa xong hết | 508/725 | 70,1% | loại người chỉ ghé qua |
| **TC2** lượt `video_opened` sau 21:00 VN | 1.463/7.254 | **20,2%** | ngưỡng ≥40% → **KHÔNG đạt** |
| TC2 mở rộng 21:00–04:59 | 2.048/7.254 | 28,2% | vẫn <40% |
| session_started sau 21:00 | 195/1.395 | 14,0% | |
| mọi sự kiện học viên (trừ tab) sau 21:00 | 15.152/75.501 | 20,1% | |
| giây video xem (segments) sau 21:00 | 136.504/560.207 | 24,4% | |
| module hoàn thành sau 21:00 | 467/1.876 | 24,9% | |
| hv có ≥1 lượt mở video sau 21:00 | 176/431 | 40,8% | **đừng nhầm với tiêu chí**: đây là % *người*, không phải % *lượt* |
| hv có >50% lượt mở video sau 21:00 | 37/431 | 8,6% | thiểu số "học đêm" thật sự |

**Kết luận sơ bộ:** TC1 đạt, TC2 không đạt. H3 theo luật "HOẶC" là đúng về hình thức, nhưng vế "học dồn tối" không có bằng chứng (xem mục 7).

### 3b. Phễu theo Day (N mỗi dòng = hv hoạt động đúng Day đó; cột 2 so với 436)

| Day | Hoạt động /436 | ≥1 module xong | Xong HẾT | Chưa xong hết | Bỏ dở (có ≥1 nhưng chưa hết) |
|---|---|---|---|---|---|
| D01 (M=5) | 417 (95,6%) | 77/417 (18,5%) | 35/417 (8,4%) | 382/417 (91,6%) | 42/77 (54,5%) |
| D02 | 180 (41,3%) | 52/180 (28,9%) | 29/180 (16,1%) | 151/180 (83,9%) | 23/52 (44,2%) |
| D03 | 154 (35,3%) | 54/154 (35,1%) | 20/154 (13,0%) | 134/154 (87,0%) | 34/54 (63,0%) |
| D04 | 145 (33,3%) | 59/145 (40,7%) | 31/145 (21,4%) | 114/145 (78,6%) | 28/59 (47,5%) |
| D05 | 134 (30,7%) | 41/134 (30,6%) | 19/134 (14,2%) | 115/134 (85,8%) | 22/41 (53,7%) |
| D06 | 103 (23,6%) | 44/103 (42,7%) | 16/103 (15,5%) | 87/103 (84,5%) | 28/44 (63,6%) |
| D07 | 86 (19,7%) | 28/86 (32,6%) | 15/86 (17,4%) | 71/86 (82,6%) | 13/28 (46,4%) |
| D08 | 109 (25,0%) | 46/109 (42,2%) | 22/109 (20,2%) | 87/109 (79,8%) | 24/46 (52,2%) |
| D09 | 75 (17,2%) | 37/75 (49,3%) | 11/75 (14,7%) | 64/75 (85,3%) | 26/37 (70,3%) |
| D10 | 44 (10,1%) | 14/44 (31,8%) | 5/44 (11,4%) | 39/44 (88,6%) | 9/14 (64,3%) |
| D11 | 43 (9,9%) | 14/43 (32,6%) | 7/43 (16,3%) | 36/43 (83,7%) | 7/14 (50,0%) |
| D12 | 26 (6,0%) | 4/26 (15,4%) | 4/26 (15,4%) | 22/26 (84,6%) | 0/4 |
| D13 | 50 (11,5%) | 11/50 (22,0%) | 3/50 (6,0%) | 47/50 (94,0%) | 8/11 (72,7%) |
| **Gộp** | 1.566 learner-day | 481/1.566 (30,7%) | 217/1.566 (13,9%) | 1.349/1.566 (86,1%) | 264/481 (54,9%) |

Đọc: **1.085/1.566 (69,3%) learner-day có hoạt động nhưng 0 module xong** (= 1.566 − 481); "bỏ dở giữa chừng" chỉ là 264/1.566 (16,9%). Phần lớn "chưa xong" là **mở rồi không học**, không phải học nửa chừng.

Học viên xong hết ≥1 Day: 77/436 (17,7%); có hoạt động Day nhưng chưa từng xong hết Day nào: 355/436 (81,4%). Số Day chưa-xong-hết mỗi hv (432 hv có Day hoạt động): TB 3,12, trung vị 2; số Day hoạt động/hv: TB 3,62, trung vị 3.

*(Bổ sung) Phép đối chiếu tính hợp lệ của "xong module":* ở Day01 và Day03–Day13 (bỏ Day02 vì mã video lẫn nhiều phiên bản), 100% learner-day đã `video_ended` đủ 5–6 video chính đều có đủ module-1…M (151/151 gộp lại: 31+14+24+16+11+11+18+10+4+6+3+3 = 151). Vì vậy "xong module" thực tế = xem hết video tới cuối, không phải thao tác bấm riêng bị ghi thiếu → TC1 không bị thổi phồng do lỗi ghi.

### 3c. Video

| Đếm gì | x/N | % | Ghi chú |
|---|---|---|---|
| `video_ended` / `video_opened` (dòng) | 1.867/7.254 | 25,7% | tính theo lượt mở (mở lại nhiều lần → thấp) |
| Cặp (hv, video) đã mở có `video_ended` | 1.676/3.900 | 43,0% | N = cặp đã mở |
| Coverage ≥90% | 1.768/3.894 | 45,4% | N = cặp đã mở có biết độ dài |
| Coverage ≥50% | 1.948/3.894 | 50,0% | |
| **Coverage <10% (mở rồi bỏ)** | 1.676/3.894 | **43,0%** | segments chỉ ghi khi pause/hidden/ended/unmount: cận dưới của coverage |
| Cặp có ended nhưng coverage <90% | 49/1.676 | 2,9% | cho thấy coverage từ segments khá khớp `video_ended` |
| Cặp mở ≥2 lần | 1.489/3.900 | 38,2% | |
| Tốc độ: flush có rate_changes>0 hoặc last_rate≠1 | 0/22.751 | 0% | **không có dữ liệu tăng tốc** |
| Stall: flush có stall_count>0 | 2/22.751 | 0,01% | tổng 1,6 phút → không phải ma sát |
| Cặp có rời tab ≥1 lần | 1.917/3.894 | 49,2% | |
| Coverage ≥90% khi CÓ rời tab vs KHÔNG | 914/1.917 vs 854/1.977 | 47,7% vs 43,2% | rời tab **không** làm giảm xem hết (còn hơi ngược) |
| Tua (video_seeked) vượt câu hỏi | 0/4.322 | 0% | |
| Bỏ qua câu hỏi giữa video | 21/2.099 | 1,0% | |
| Lab bấm bỏ qua | 102/453 | 22,5% | |
| Cặp video đã ended theo Day | D01 26,5% → D08 60,1% → D13 35,5% | | D01 thấp nhất (nhiều người mở thử) |

### 3d. Giờ trong ngày, thứ trong tuần (giờ VN)

- Lượt mở video theo giờ (% trên 7.254): đỉnh **09h 15,9%**, 08h 7,5%, 14h 7,7%, 22h 7,8%, 23h 8,7%, 00h 5,1%; đáy 03–04h (0,1–0,2%).
- Ngày thường 6.074/7.254 (83,7%); cuối tuần 1.180/7.254 (16,3%). Trung bình/ngày: thường 405, cuối tuần 197 (15 ngày thường + 6 ngày cuối tuần trong 05–25/11).
- Sau 21:00: ngày thường **1.026/6.074 (16,9%)**, cuối tuần **437/1.180 (37,0%)**. Cuối tuần học muộn hơn rõ, nhưng cuối tuần chỉ chiếm 16,3% lượt.
- session_started cuối tuần: 162/1.395 (11,6%).

*(Bổ sung, sau khi thấy đỉnh 09h)* **8 khung (ngày, giờ) có ≥30 hv cùng mở video:** 09/11 9h (140 hv), 10/11 14h (95), 12/11 9h (55), 11/11 18h (39), 16/11 9h (38), 13/11 9h (35), 10/11 8h và 17h (33 mỗi khung). Chúng chứa 1.291/7.254 (17,8%) lượt mở video; 323/431 (74,9%) hv có ≥1 lượt trong các khung đó. *Giả định:* đây là giờ lớp/buổi live mà học viên mở trang pre-class cùng lúc — chưa có bằng chứng nào xác nhận từ lịch lớp.

### 3e. Gần giờ lớp (theo "ngày đông nhất" — giả định)

Ngày đông nhất theo Day (số event học viên gắn Day): D01 09/11 (T2), D02 09/11, D03 11/11 (T4), D04 10/11, D05 12/11, D06 13/11, D07 14/11 (T7), D08 16/11 (T2), D09 17/11, D10 18/11, D11 19/11, D12 22/11 (CN), D13 21/11 (T7). Ngày đầu có hoạt động thường sớm hơn 1 ngày so với ngày đông nhất (D01 là ngoại lệ vì mở sớm cho thử).

| Đếm gì | x/N | % | Ghi chú |
|---|---|---|---|
| Learner-day bắt đầu học TRƯỚC ngày đông nhất | 321/1.566 | 20,5% | N = learner-day có event gắn Day |
| …ĐÚNG ngày đông nhất | 671/1.566 | 42,8% | |
| …SAU ngày đông nhất | 574/1.566 | 36,7% | trong đó ≥2 ngày sau: 364/1.566 (23,2%) |
| `video_opened` trước / đúng / sau ngày đông nhất | 837 / 2.429 / 3.988 trên 7.254 | 11,5% / 33,5% / 55,0% | tính từ phân bố (ngày − ngày đông nhất) |
| `video_opened` tối ≥21h HÔM TRƯỚC ngày đông nhất | 403/7.254 | 5,6% | "học dồn đêm trước" gần như không có |
| (hv, ngày lịch) mở video của ≥3 Day khác nhau trong 1 ngày | 293/1.397 | 21,0% | học dồn nhiều Day một ngày; 176/431 hv (40,8%) từng làm vậy |
| Learner-day học trải trên ≥2 ngày lịch | 775/1.566 | 49,5% | |
| Learner-day xong hết: từ event đầu tới module cuối | trung vị 4,4 giờ (p25 0,6; p75 33,2) | | n = 217; ≤2 giờ: 98/217 (45,2%); >24 giờ: 63/217 (29,0%) |

### 3f. Rời bỏ Day01 → Day13 (cohort = hv hoạt động Day01: 417/436)

| Mốc | x/417 | % |
|---|---|---|
| Còn hoạt động Day ≥ D02 | 317 | 76,0% |
| ≥ D03 | 293 | 70,3% |
| ≥ D05 | 228 | 54,7% |
| ≥ D08 | 151 | 36,2% |
| **≥ D10** | **84** | **20,1%** |
| ≥ D12 | 58 | 13,9% |
| ≥ D13 | 48 | 11,5% |

- Xong hết Day01: 35/417 (8,4%); trong số đó còn hoạt động Day10+: 12/35 (34,3%). Chưa xong hết Day01 (382) còn Day10+: 72/382 (18,8%).
- Hv có mở video theo tuần (N = 436): 05–11/11 342 (78,4%); 12–18/11 262 (60,1%); 19–25/11 136 (31,2%).
- Lưu ý: Day12–13 chỉ mở từ ~20–21/11, nên "còn hoạt động Day ≥ D12" có phần là do chưa tới ngày — phần rơi ở D03→D10 (70,3% → 20,1%) tin cậy hơn.

### 3g. Thiết bị

- session_started: computer 1.236/1.395 (88,6%), phone 153 (11,0%), tablet 6 (0,4%).
- Hv có ≥1 phiên trên phone: 65/436 (14,9%); thiết bị chính phone: 28/436 (6,4%).
- Cặp (hv, video) của hv thiết bị chính computer: ended 1.609/3.697 (43,5%), coverage ≥90% 1.687/3.697 (45,6%); của hv thiết bị chính phone: ended 62/180 (34,4%), coverage ≥90% 73/180 (40,6%). Mẫu phone nhỏ, chênh nhỏ, **không** đủ để kết luận.

## 4. Ví dụ cụ thể (mã đã ẩn danh; chọn bằng quy tắc cố định "học viên đầu tiên theo thứ tự mã thoả điều kiện", không xếp hạng ai)

1. **L0009 (bỏ dở giữa chừng):** Day11 xong module [1, 4]/6, hoạt động từ 20/11 00:33 đến 24/11 01:04 (VN) — ngày học kéo dài 4 ngày, vẫn không xong.
2. **L0002 (mở rồi không học):** Day01 mở 1 video, 0/5 module, chỉ học ngày 09/11, bắt đầu 09:17; không hoạt động Day03+. Một trường hợp "ghé thử, không vào".
3. **L0008 (học dồn nhiều Day một ngày):** 13/11 mở video của Day 1, 5 và 7 trong cùng một ngày lịch.
4. **L0203 (học khuya):** 17/17 lượt mở video đều sau 21:00 VN (ví dụ 08/11 22:44, d01-r1-v01). Thuộc nhóm thiểu số 37/431 (8,6%) có >50% lượt học sau 21:00.
5. **L0004 (mở rồi rời tab):** video d01-r1-v01 coverage 0% (0/344 giây), rời tab 3 lần.
6. **L0010 (xong dồn một mạch buổi tối):** Day02, 6 module xong trong 34 phút, xong lúc 08/11 23:04 VN. Đây là trường hợp học dồn tối thật, nhưng rất hiếm hơn ta tưởng.
7. **L0150 (bền bỉ — phản ví dụ):** xong hết Day01 và còn hoạt động Day10+; dùng để nhớ rằng nhóm này có tồn tại (12/35 người xong hết Day01 còn tới Day10+).
8. **L0039 (điện thoại):** thiết bị chính phone (1/1 phiên), Day01 xong 0/5 module.

## 5. Giới hạn của data và câu hỏi phỏng vấn để kiểm lại

**Giới hạn**

- Data nói **CÁI GÌ** (bao nhiêu người, bao nhiêu lần), **không nói TẠI SAO**. "Không xong module" có thể là không có thời gian, không muốn học, đã biết rồi, đang học ở nơi khác (xem trên thiết bị khác, tải video, học nhóm), hay trang gặp trục trặc.
- **Không có lịch lớp thật.** "Ngày lớp = ngày đông nhất" là proxy; đỉnh có thể là ngày mở bài hoặc buổi live. "Sau ngày đông nhất" (55,0% lượt mở video) vì vậy không đồng nghĩa "học sau lớp".
- **Hoạt động ≠ ý định học:** "có hoạt động ở Day D" gồm cả mở bài giảng 1 lần. Vì vậy TC1 86,1% cao một phần do người chỉ ghé qua; biến thể chặt cho 70,1% (vẫn >50%).
- **"Xong module" = xem video tới cuối** (đã đối chiếu), nên không đo được việc xem nửa chừng nhưng vẫn học (ví dụ đọc slide, học bằng cách khác).
- **Coverage từ segments là cận dưới:** flush chỉ ghi khi pause/hidden/ended/unmount; 12.356/22.751 flush rỗng.
- **Mốc ghi nhật ký khác nhau theo loại dữ liệu** (`video_opened`, `session_started` từ 05/11 04:11 UTC; `video_ended`, flush, `item_completed`, `answer_submitted` từ ~05/11 09:28–13:35 UTC). Ảnh hưởng nhỏ lên Day01.
- **Không đo được tốc độ phát** (luôn = 1) → không thể kết luận gì về "xem tăng tốc". Stall gần như không có.
- Day12–13 mới mở cuối cửa sổ, nên mức rời bỏ cuối khoá bị trộn với "chưa tới ngày".
- 436 hv là cả L3A và L3B (không có cột lớp); khung đồng thời (≥30 hv/giờ) chưa xác nhận là buổi live.
- Chỉ 3 tuần; nhân 30/21 để ra "mỗi tháng" là giả định.
- Không xếp hạng hay đoán danh tính; mã L… chỉ dùng làm ví dụ.

**Câu hỏi phỏng vấn để kiểm lại (hỏi WHY)**

1. "Hôm gần nhất mở bài pre-class rồi tắt, chuyện gì xảy ra? Bạn định quay lại lúc nào?" (kiểm "mở rồi không học": 69,3% learner-day 0 module).
2. "Bạn thường học bài trước giờ lớp lúc nào, ở đâu, bằng thiết bị gì? Có mở bài ngay trong giờ lớp không?" (kiểm khung đồng thời 09h/14h và đỉnh "đúng ngày đông nhất").
3. "Một video 6 phút, bạn thấy có đáng xem hết không? Cái gì khiến bạn bỏ giữa chừng?" (kiểm 43,0% cặp coverage <10%).
4. "Nếu chưa xem hết pre-class, lên lớp bạn thấy thế nào? Có bị hụt gì không, hay vẫn theo kịp?" (kiểm vế "lên lớp thiếu nền" — data hiện không đo được kết quả trên lớp).
5. "Bạn có hay học bù sau buổi lớp không? Lúc nào?" (kiểm 55,0% lượt mở video xảy ra sau ngày đông nhất).
6. "Bạn thôi học pre-class từ Day mấy, vì sao?" (kiểm 70,3% → 20,1% từ D03 → D10).
7. "Nếu bỏ rời tab khi xem video, bạn làm gì ở tab khác?" (rời tab ở 49,2% cặp nhưng không làm giảm xem hết).

## 6. Số cho bảng impact

| Chỉ số | Giá trị | Nguồn / cách tính |
|---|---|---|
| Số học viên bị ảnh hưởng | **429/436 (98,4%)** có ≥1 Day hoạt động mà chưa xong hết module | script mục 8; phụ: 355/436 (81,4%) chưa từng xong hết Day nào |
| Số lần mỗi người | **3,09 learner-day chưa xong / hv (436) trong ~3 tuần**; 3,14 / hv bị ảnh hưởng (n=429) | 1.349 learner-day / 436; trung vị 2 Day/hv (n=432) |
| Quy ra tháng | **4,42 lần / hv / tháng** (4,49 / hv bị ảnh hưởng) | nhân 30/21; giả định nhịp học giữ nguyên *(tự ước tính phần nhân tháng)* |
| Module chưa xong | 7.103 module trong các learner-day có hoạt động; 16,6 module / hv bị ảnh hưởng (3 tuần) | M − module xong, cộng theo learner-day |
| Video chưa xem (cận dưới, chỉ video đã mở) | **8.422 phút = 140,4 giờ** trên 431 hv → **19,5 phút/hv/3 tuần (trung vị 14,4)** → ~27,9 phút/hv/tháng | độ dài video − coverage cho từng cặp (hv, video); không tính video chưa từng mở nên **thật sự còn cao hơn** |
| Mở rồi bỏ | 1.676/3.894 cặp (43,0%) coverage <10% | |
| Tỷ lệ đạt trọn một ngày | 217/1.566 learner-day (13,9%) | |
| Thời gian từ bắt đầu tới xong hết (người xong) | trung vị 4,4 giờ; 45,2% xong ≤2 giờ | n=217 |
| Rời bỏ | Day01 → Day10+: 84/417 (20,1%) | |
| Chi phí phi-data (thời gian giảng viên dạy lại phần nền, học viên hụt kiến thức) | *(tự ước tính — không có trong data)* | cần phỏng vấn/khảo sát |

## 7. Kết luận: H3 đúng / sai / phải đổi

**H3 phải đổi: đúng nửa đầu, sai nửa sau.**

- **Đúng — "không xong hết pre-class":** TC1 đạt rất xa ngưỡng: **1.349/1.566 (86,1%)** learner-day chưa xong hết module; 429/436 (98,4%) hv có ít nhất một ngày như vậy; chỉ 217/1.566 (13,9%) ngày hoạt động được hoàn tất. Còn 70,1% (508/725) khi chỉ lấy người mở ≥2 video. Kết luận này đứng vững dù đổi cách đếm, và phép đối chiếu cho thấy "xong module" khớp với "xem hết video" (151/151) nên không phải lỗi ghi.
- **Sai — "học dồn vào tối hôm trước":** TC2 không đạt: **1.463/7.254 (20,2%)** lượt mở video sau 21:00 (28,2% nếu tính cả 00–05h), thấp hơn một nửa ngưỡng 40%. Tối ≥21h *hôm trước ngày đông nhất*: 403/7.254 (5,6%). Đỉnh giờ học là **09h (15,9%)** — gần giờ lớp, không phải đêm. Người học khuya có thật nhưng là thiểu số: 37/431 (8,6%) có >50% lượt sau 21:00. Cuối tuần học muộn hơn (37,0% sau 21:00) nhưng cuối tuần chỉ 16,3% lượt; ngày thường 16,9%.
- **Phải đổi — "bỏ dở" mạnh hơn "học dồn":** *nỗi đau mạnh nhất data chỉ ra* là **"mở bài nhưng không xem"** và **"rơi dần qua các Day"**, không phải thiếu thời gian buổi tối:
  1. 1.085/1.566 (69,3%) learner-day hoạt động có **0 module xong**; "bỏ dở giữa chừng" chỉ 264/1.566 (16,9%).
  2. 1.676/3.894 (43,0%) cặp (hv, video) đã mở có coverage <10%.
  3. Phễu rơi: 417 hv Day01 → 317 (76,0%) ở ≥D02 → 228 (54,7%) ≥D05 → 84 (20,1%) ≥D10; hv mở video theo tuần 342 → 262 → 136 trên 436 (78,4% → 60,1% → 31,2%).
  4. Phần lớn lượt học xảy ra *sau* ngày đông nhất (55,0%) hoặc vào đúng khung đồng thời (17,8% lượt mở nằm trong 8 khung giờ có ≥30 hv) — nghi là học trong/sau giờ lớp, chứ không phải tối trước. *Cần xác nhận bằng lịch lớp thật.*
- **Yếu tố ma sát bị loại:** stall 2/22.751 flush; rời tab không làm giảm xem hết (47,7% vs 43,2%); điện thoại chỉ 11,0% phiên; không có dữ liệu tăng tốc. Hành vi bỏ qua câu hỏi/tua thấp (1,0%; 0%), nên không phải "lướt cho xong".
- **Câu H3 sửa lại, đề xuất:** "Phần lớn học viên mở bài pre-class nhưng không xem hết video (69,3% ngày có hoạt động không xong module nào), rồi rơi dần theo từng Day; việc học dồn tối hôm trước không phải mô hình chính (20,2% lượt sau 21:00). Lên lớp thiếu nền *nếu* thiếu pre-class — chưa kiểm chứng được từ data."
- **Mức tin cậy:** cao cho "không xong"; vừa cho "mở rồi bỏ" (cận dưới coverage, và mẫu "ghé thử" lớn ở Day01); thấp cho mọi suy luận về "gần giờ lớp" vì không có lịch lớp thật; **vế "nên lên lớp thiếu nền" không kiểm được từ data này** — cần phỏng vấn (mục 5) hoặc nối với kết quả trên lớp.

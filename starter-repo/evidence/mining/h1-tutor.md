# H1 — Trợ giảng AI: hỏi lại, thiếu ngữ cảnh, hành vi sau câu trả lời

Script chạy lại được: `starter-repo/evidence/scripts/h1_tutor.py` (stdlib, tham số tuỳ chọn là thư mục data; mặc định `../../../data/preclass`). Mọi số trong file này lấy từ output của script. Giờ UTC; cửa sổ dữ liệu 05/11–25/11/2026 = 21 ngày.

**Giả thuyết H1 (viết trước khi đếm):** "Học viên kẹt ở một đoạn video thì hỏi trợ giảng AI, nhưng câu trả lời không bám đúng đoạn hoặc không đủ ý nên phải hỏi lại / tua lại video." Đúng nếu ≥20% lượt hỏi trợ giảng là hỏi lại (`ask_count` > 1, hoặc ≥2 câu cùng video trong vài phút) HOẶC ≥20% câu trả lời bị ghi `missing_context`.

---

## 1. Cách đếm (viết trước khi chạy)

Sau khi đọc 3 file mô tả và xem mẫu JSON (mục 2), tôi chốt các định nghĩa sau, rồi mới chạy script. Không chỉnh ngưỡng sau khi thấy kết quả; ngưỡng 5 phút, 60 giây, 10 giây là chọn trước, các ngưỡng khác chỉ in thêm để xem độ nhạy.

| Mã | Đếm gì | Trên tập nào | Lọc | Mẫu số |
|---|---|---|---|---|
| A0 | **Tập TA**: lượt học viên chủ động hỏi trợ giảng | `chat.csv` | `agent_id = teaching_assistant` và `kind = question` (1.090 lượt `video_question` + 1 lượt `session_question`) | 1.091 lượt |
| A1 | Số học viên từng hỏi trợ giảng | tập TA | ≥1 lượt | **436 học viên có hoạt động** (có ≥1 dòng trong `events.csv`; không dùng 721) |
| B1 | Hỏi lại theo `ask_count` | `chat_sent` của tập TA | `ask_count` > 1 | (a) số dòng có trường `ask_count`; (b) toàn bộ 1.091 |
| B2 | Hỏi lại theo thời gian | tập TA | cùng `hv` + cùng `transcript` (video), cách câu TA liền trước ≤ 5 phút (in thêm 2/10/30 phút) | 1.091 lượt; và theo người: mẫu số = người có hỏi TA |
| C1 | Trả lời bị ghi thiếu ngữ cảnh | `agent_replied` ứng với tập TA | `missing_context = true` | số reply TA **có trường** `missing_context` (không tính dòng vắng trường) |
| C2 | Chuỗi nhân quả "thiếu ngữ cảnh → hỏi lại" | các cặp (câu TA, câu TA kế tiếp cùng hv + video) | có câu kế tiếp ≤ 5 phút, tách theo `missing_context` của câu trước | các câu TA có câu kế tiếp cùng hv + video |
| C3 | Độ trễ, cached | reply TA | `latency_ms`, `cached` | 1.091 reply |
| C4 | Có trích mốc giây | reply TA | trường `moc_trich_dan` tồn tại (chỉ ghi từ 13/11) và danh sách không rỗng | reply TA có trường |
| D1 | Tua lui sau khi nhận trả lời | `video_seeked` cùng hv + cùng video với câu hỏi | `by = player`, `from − to ≥ 10 s`, trong 3 hoặc 5 phút sau `agent_replied` | 1.090 lượt hỏi TA có video. **Đối chứng:** cùng độ dài cửa sổ nhưng *trước* lúc hỏi |
| D2 | Rời tab sau câu trả lời | `app_visibility_changed` `visible=false` | trong 60 s sau reply; đối chứng 60 s trước lúc hỏi | 1.091 lượt |
| E1 | Bạn học AI xen vào có được học viên trả lời | `agent_message_shown` có `intervention_id`, agent là `classmate_*` | cặp (hv, `intervention_id`) có chat cùng cặp (đã khớp: 0 chat lạc cặp) | cặp (hv, intervention) được hiển thị |
| E2 | Rời tab sau khi bạn học AI hiện | như D2, cửa sổ 60 s sau, đối chứng 60 s trước | | lượt hiển thị bạn học AI có `intervention_id` |
| F | Quy mô cho impact | | quy tháng = × 30/21 (21 ngày dữ liệu) | |

Loại khỏi tập TA: 61 lượt `video_discussion_reply` gửi tới TA và 1 `mention` TA (là trả lời khung thảo luận, không phải câu hỏi chủ động). Không loại ai theo `learning_mode` (chỉ có từ 25/11, không so sánh chế độ).

## 2. Đọc trước, đếm sau — các kiểu hành vi thấy được

Đọc ~40 dòng JSON mỗi loại (`chat_sent`, `agent_replied`, `agent_message_shown`, `video_seeked`, `app_visibility_changed`) rồi đếm tần suất của khoá. Điều thấy:

1. **Trường dữ liệu không phủ đều.** `ask_count` chỉ có ở 137/1.260 dòng `chat_sent` (cùng lúc với `coach_state`), `video_seconds` ở 1.025/1.260, `moc_trich_dan` ở 604/1.260 (chỉ từ 13/11), `ngu_canh` ở 549/1.260 (từ 13/11, nên nhiều hơn mốc 25/11 trong README nói), `verdict`/`reply_kind` chỉ 46 và 169 dòng — và **chỉ nằm ở trả lời của bạn học AI / khung thảo luận, không có ở trợ giảng trả lời câu hỏi**. Vì vậy `verdict`, `reply_kind` không dùng được cho câu hỏi TA.
2. **Hỏi liền nhiều câu trên cùng một điểm dừng.** Ví dụ L0424 hỏi 4 câu liên tiếp ở đúng giây 112,0 của video d01-r1-v02 (video tạm dừng, gõ nhiều câu liền). Đây là kiểu "hội thoại nhiều lượt tại một chỗ", chứ chưa chắc là "hỏi lại cùng một câu".
3. **Tua video rất phổ biến, phần lớn là kéo thanh trượt.** 4.322 sự kiện tua; 4.282 do `player`, 40 do `link`; 2.602 (60%) là tua lùi. Nghĩa là tua lùi là hành vi nền, nên chỉ đáng đếm khi so với đối chứng.
4. **Chuyển tab** (`app_visibility_changed`) 30.948 dòng, toàn bộ do học viên; là hành vi nền thường xuyên.
5. **Bạn học AI xen vào**: 13.975 dòng `agent_message_shown`, trong đó 5.875 là trợ giảng hiện lại câu trả lời (không phải xen vào) và 8.100 là bạn học AI (note_taker 2.696, deep_thinker 2.569, inquisitive 2.416, clown 419). Chat trả lời lại bạn học AI có `intervention_id` (144 dòng) gồm kind `reply` tới deep_thinker/inquisitive/clown và 54 dòng tới TA. Note_taker không bao giờ nhận được trả lời.
6. **Kênh/kind**: 1.090/1.260 (86,5%) là `video_question` tới TA; 151 là `video_discussion_reply`; 1 là `session_question`; 18 là `mention` (gọi tên bạn học AI hoặc TA).
7. **Thiếu ngữ cảnh co cụm theo thời gian và video**, không rải đều (xem mục 3).

## 3. Kết quả

Học viên hoạt động N = 436; tập TA = 1.091 lượt (143 người).

| Đếm gì | x/N | % | Ghi chú |
|---|---|---|---|
| Học viên từng hỏi trợ giảng AI (kind=question) | 143/436 | 32,8% | 293/436 (67,2%) chưa hỏi lần nào. Hỏi bất kỳ AI nào (cả bạn học AI): 145/436 (33,3%) |
| Hỏi TA ≥3 lần | 89/436 | 20,4% | ≥2: 105/436 (24,1%); ≥5: 70/436 (16,1%); ≥10: 33/436 (7,6%) |
| Lượt hỏi/người (trong 143 người có hỏi) | trung vị 4 | — | TB 7,63; p90 17 (chỉ mô tả phân bố, không xếp hạng) |
| Chọn bôi đen slide hỏi TA (`slide_text_asked`) | 66/436 | 15,1% | 433 lượt |
| **B1** `ask_count` > 1 (trên dòng có trường) | 15/137 | 10,9% | Trên toàn bộ 1.091 lượt TA: 15/1.091 = 1,4%. Dưới 20% cả hai cách; mẫu 137 là tập con có `coach_state` nên không đại diện |
| **B2** hỏi lại cùng hv + cùng video ≤ 5 phút sau câu TA trước | 512/1.091 | **46,9%** | ≤2 phút 40,1%; ≤10 phút 50,2%; ≤30 phút 52,6%. Số người: 94/143 người có hỏi (65,7%) = 94/436 (21,6%) học viên hoạt động |
| B2' trong 512 câu hỏi-lại: cùng giây video với câu trước (<1 s) | 415/512 | 81,1% | Video đứng yên ở một điểm khi hỏi tiếp: hội thoại tại chỗ, không phải tua rồi hỏi |
| Độ dài chuỗi hỏi-lại 5 phút | 264 chuỗi | — | 2 câu: 112 chuỗi; 3: 101; 4: 24; 5: 16; 6: 7; 7: 3; 10: 1 |
| **C1** `missing_context = true` (reply TA có trường) | 98/1.076 | **9,1%** | Dưới ngưỡng 20%. 49/143 người hỏi gặp ≥1 lần (34,3%). Toàn bộ agent_replied: 101/1.245 (8,1%) |
| C1 theo giai đoạn | 74/602 → 24/474 | 12,3% → 5,1% | Đến 13/11 so với từ 14/11 (UTC). Giảm rõ theo thời gian |
| C1 theo video | Day01: 39/329 (11,9%); khác: 59/747 (7,9%) | | Nhiều nhất d01-r1-v01: 18/83; d02-r2-v01: 9/50. 25/66 video (37,9%) có ≥1 lần |
| C1 theo `ngu_canh` (từ 13/11) | hep 4/91 (4,4%); ca_ngay 34/443 (7,7%) | | Mẫu nhỏ, chỉ để tham khảo; không so được chế độ |
| **C2** có câu hỏi kế tiếp ≤5 phút, khi reply trước thiếu ngữ cảnh | 51/62 | 82,3% | Khi reply trước **không** thiếu: 454/529 (85,8%). Thiếu ngữ cảnh **không** làm tăng hỏi lại, nên không ủng hộ nhân quả |
| **C3** độ trễ reply TA | trung vị 2,44 s | — | TB 2,84 s; p90 4,6 s; ≥5 s: 72/1.091 (6,6%); >10 s: 1/1.091. Tổng 52 phút chờ trong 3 tuần |
| `cached = true` | 15/1.091 | 1,4% | |
| Độ dài câu hỏi / trả lời (trung vị ký tự) | 57 / 384 | — | Chỉ có độ dài, không có chữ |
| **C4** reply TA có trích mốc giây (trong 557 dòng có trường, từ 13/11) | 326/557 | 58,5% | TB 2,9 mốc/reply có mốc. Trong 38 reply `missing_context=true` có trường, chỉ 1 reply có mốc; 37/38 không có mốc |
| **D1** tua lùi ≥10 s trong 5 phút **sau** reply | 80/1.090 | 7,3% | Đối chứng 5 phút **trước** lúc hỏi: 246/1.090 (22,6%). Sau câu trả lời học viên tua lùi **ít hơn** trước khi hỏi. 3 phút: 60 (5,5%) vs 154 (14,1%) |
| D1 phút xem lại sau reply | 99 phút/1.090 lượt | 5,4 s/lượt | Đối chứng trước: 13,3 s/lượt |
| **D2** rời tab ≤60 s sau reply TA | 365/1.091 | 33,5% | Đối chứng 60 s trước lúc hỏi: 198/1.091 (18,1%). Cao hơn ~15 điểm % |
| **E1** bạn học AI xen vào: cặp được học viên trả lời | 89/7.992 | **1,1%** | 8.083 lượt hiển thị (313 `intervention_id`) cho 273/436 học viên (62,6%). Theo agent: deep_thinker 41/2.564, inquisitive 46/2.411, clown 2/412, note_taker 0/2.696. Học viên từng trả lời ≥1 lần: 31/436 (7,1%) |
| **E2** rời tab ≤60 s sau bạn học AI hiện | 1.337/8.083 | 16,5% | Đối chứng 60 s trước: 865/8.083 (10,7%). Chênh ~6 điểm %; còn lẫn yếu tố khác (xem mục 5) |
| Điều phối lớp (class_events) | 385/761 | 50,6% | Số lần `director_decided` có `inserted = true` |

Đối chiếu tiêu chí H1:
- Tiêu chí "`ask_count` > 1": 1,4% (15/1.091) hoặc 10,9% (15/137) → **không đạt**.
- Tiêu chí "≥2 câu cùng video trong vài phút": 46,9% → **đạt trên định nghĩa**, nhưng 81,1% những câu đó nằm đúng cùng giây video và tần suất hỏi tiếp *không khác* sau câu trả lời tốt hay thiếu ngữ cảnh (85,8% vs 82,3%). Số này đo "hội thoại nhiều lượt", chưa chứng minh "câu trả lời không đủ".
- Tiêu chí `missing_context` ≥20%: 9,1% → **không đạt**.

## 4. Ví dụ cụ thể (mã đã ẩn danh)

1. **Chuỗi hỏi liền tại một giây — L0424, video d01-r1-v02.** C00581 (13:55:11 UTC), C00499 (13:56:20), C01138 (13:57:24), C01085 (13:58:08): bốn câu trong ~3 phút, cả bốn ở giây 112,0 của video; cả bốn reply không bị ghi `missing_context`. Câu sau đó C01122 ở giây 207,6. Gợi ý: học viên đào sâu một chỗ, không có dấu hiệu câu trả lời bị đánh thiếu.
2. **Hỏi lại sau câu thiếu ngữ cảnh — L0141, d01-r1-v01.** C00509 (02:20:11), reply bị ghi `missing_context=true`; 11 giây sau C00701 (câu 30 ký tự). Khớp đúng chuỗi H1, nhưng tính chung C2 cho thấy cả những câu không thiếu cũng bị hỏi tiếp tương đương.
3. **Hỏi lại sau câu thiếu ngữ cảnh — L0573, d01-r1-v01.** C00504 (03:23:56; reply `missing_context=true`) rồi C00178 (03:26:27, ~2,5 phút sau).
4. **`ask_count` tăng 2→3→4 trong 90 giây — L0400, d07-r2-v01, giây 255,2.** C00139 (ask_count 2, 01:03:38), C00020 (3, 01:04:06), C00179 (4, 01:04:28). Hỏi lại thật theo cờ của chính hệ thống.
5. **`ask_count` 2→3 trong 29 giây — L0658, d01-r1-v05, giây 125,8.** C00199 (12:32:47) và C00357 (12:33:16).
6. **`ask_count` 2→3 cách 93 giây — L0247, d13-r1-v01, giây 246,9** (25/11): C01126 (00:25:27), C00157 (00:27:00).
7. **Reply đầu tiên trong data bị thiếu ngữ cảnh — C00983, L0213, d01-r1-v05** (05/11, câu hỏi 29 ký tự, trả lời 182 ký tự, latency 2.336 ms). Nhiều `missing_context=true` nằm ở Day01 và đầu kỳ (12,3% đến 13/11).
8. **Bạn học AI xen vào và được trả lời — C00869 và C00128, L0384**, cùng `intervention_id` chunk-15 của classmate_deep_thinker (hai tin trả lời cho cùng một lượt xen vào). Đây là 2 trong 89 cặp; 7.903/7.992 cặp không có trả lời nào. Ví dụ không được trả lời: L0006 được note_taker xen vào lúc 05/11 10:55 (chunk-4, module-1); note_taker không có lượt trả lời nào trong toàn bộ data.

## 5. Giới hạn của data và câu hỏi phỏng vấn để kiểm lại

**Giới hạn**
- Data chỉ cho biết **học viên làm gì, không cho biết vì sao**. Không có chữ câu hỏi lẫn câu trả lời, chỉ có độ dài, nên không thể biết "hỏi lại" là cùng một ý hay ý khác, và không thể đánh giá chất lượng trả lời.
- `missing_context` là nhãn máy tự gắn, chưa kiểm lại; không rõ tiêu chí. Nó có thể đo "AI tự nhận thiếu ngữ cảnh" chứ không phải học viên cảm thấy thiếu.
- `ask_count` chỉ có ở 137/1.091 dòng nên B1 không đại diện; `moc_trich_dan` chỉ từ 13/11 (557/1.091), `ngu_canh` cũng từ 13/11; `verdict`/`reply_kind` không có cho câu hỏi TA.
- B2 không phân biệt "hỏi lại vì chưa hiểu" với "hỏi tiếp vì tò mò" hay "gõ ngắt thành nhiều tin". 81% xảy ra cùng giây video nên không phải tua lại.
- D1/D2/E2 so sánh trước/sau trong cùng cửa sổ chứ không phải thí nghiệm. Rời tab sau câu trả lời có thể do đang gõ câu hỏi (đối chứng "trước" thấp hơn vì lúc đó đang xem/gõ trong app), do đọc nơi khác, hoặc do nghỉ; không kết luận được là phản ứng với chất lượng trả lời. Rời tab sau bạn học AI cũng có thể là hiệu ứng thời điểm (xen vào đúng lúc hết đoạn).
- Tua lùi thường là kéo thanh trượt; ngưỡng ≥10 s là lựa chọn của tôi.
- Dữ liệu chỉ 21 ngày, 1 khoá; học viên có thể hỏi/ học ở nơi khác (Zalo, ChatGPT) ngoài trang. 67% học viên hoạt động không hỏi TA trên trang không có nghĩa là họ không kẹt.
- Không so `maic`/`tutor` (chỉ có từ 25/11).

**Câu hỏi phỏng vấn kiểm lại WHY**
1. "Lần gần nhất bạn hỏi trợ giảng 2–3 câu liền nhau ở một chỗ trong video: câu trả lời đầu thiếu gì? hay bạn muốn đào sâu?"
2. "Sau khi nhận trả lời, bạn làm gì: quay lại video, mở tab khác, copy sang công cụ khác?" (kiểm D2)
3. "Khi AI trả lời, bạn có biết nó dựa vào đoạn nào của video không? Nếu có mốc giây bạn có bấm không?"
4. Với nhóm 293 người chưa hỏi TA: "Bạn có kẹt chỗ nào không? Bạn làm gì thay vì hỏi?" (nghi ngờ do ngại/ không biết có nút hỏi/ hỏi ở nơi khác)
5. "Khi bạn học AI chen vào giữa bài, bạn thấy hữu ích, gây xao nhãng, hay bỏ qua? Vì sao không trả lời?"
6. Xin xem 1–2 câu trả lời bị ghi `missing_context` (chỉ với người đồng ý) để kiểm nhãn có khớp cảm nhận không.

## 6. Số cho bảng impact

Quy tháng: số 3 tuần (21 ngày) × 30/21 = × 1,43 (giả định hành vi giữ nguyên nhịp; kỳ này gồm các ngày học dày/mỏng không đều, nên chỉ là ước lượng thô *(tự ước tính)*).

| Đại lượng | Từ data | Quy tháng *(tự ước tính)* |
|---|---|---|
| Học viên bị ảnh hưởng — hỏi TA ≥1 lần | 143/436 (32,8%) | — |
| Học viên có chuỗi hỏi-lại 5 phút (B2) | 94/436 (21,6%) | — |
| Học viên gặp ≥1 reply `missing_context` | 49/436 (11,2%) | — |
| Lượt hỏi TA / người có hỏi | 7,63 (trung vị 4) | ~10,9 |
| Câu hỏi-lại (B2) / người có chuỗi | 5,45 (512 câu / 94 người) | ~7,8 |
| Reply thiếu ngữ cảnh / người gặp | 98/49 = 2,0 | ~2,9 |
| Chờ trả lời (latency) | 2,8 s/lượt; tổng 52 phút/1.091 lượt | ~7,6 s/lượt không đổi; tổng ~74 phút toàn lớp/tháng |
| Xem lại sau reply | 5,4 s/lượt (99 phút/1.090 lượt); ít hơn đối chứng trước | không đáng kể: <2 phút/người/tháng |
| Rời tab ≤60 s sau reply | 33,5% (so 18,1% đối chứng) | chưa quy ra phút được |
| Bạn học AI xen vào, có trả lời | 1,1% (89/7.992 cặp); 31/436 người từng trả lời | — |
| Học viên không hỏi TA | 293/436 (67,2%) | — |

Chi phí thời gian đo được từ data là **nhỏ**: chờ ~2,8 s/lượt, xem lại ~5 s/lượt. Chi phí lớn hơn (thời gian hỏi lại, mất mạch học) *(tự ước tính)* chưa đo được từ data; cần phỏng vấn.

## 7. Kết luận: H1 đúng, sai hay phải đổi

**H1 phải đổi (đúng một phần theo chữ, sai về cơ chế).**

- **Về chữ:** tiêu chí hỏi lại theo thời gian đạt (46,9% ≥ 20%), nhưng hai tiêu chí còn lại không đạt: `ask_count` > 1 chỉ 1,4% (15/1.091) hoặc 10,9% (15/137); `missing_context` chỉ 9,1% (98/1.076).
- **Về cơ chế ("vì câu trả lời không đủ nên phải hỏi lại / tua lại"):** không được ủng hộ.
  - Tỷ lệ hỏi tiếp trong 5 phút sau câu thiếu ngữ cảnh (51/62 = 82,3%) không cao hơn sau câu bình thường (454/529 = 85,8%).
  - 81,1% câu hỏi-lại xảy ra ở cùng giây video, tức học viên đứng yên và hỏi tiếp, không tua.
  - Tua lùi sau câu trả lời là 80/1.090 (7,3%), *thấp hơn* cửa sổ trước khi hỏi (246/1.090 = 22,6%).
- **Phần còn sống:** `missing_context` có thật, nhỏ (9,1%), tập trung ở đầu kỳ (12,3% → 5,1%), Day01 (11,9%) và 37/38 reply thiếu ngữ cảnh không có mốc giây. Sửa được bằng cách ép trích mốc cho các đoạn đó, nhưng đây không phải nỗi đau lớn.
- **H1 đổi thành:** "Học viên đào sâu bằng chuỗi nhiều câu hỏi liền nhau tại một điểm dừng (21,6% học viên hoạt động, 512 câu) và đa số (67,2%) không dùng trợ giảng; AI bạn học chủ động xen vào gần như không được đáp lại." Cần phỏng vấn mới biết chuỗi nhiều câu là tín hiệu kẹt hay tò mò.

**Tín hiệu đau mạnh hơn trong cùng hướng (có số):**
1. **Mức tiếp cận thấp:** chỉ 143/436 (32,8%) từng hỏi trợ giảng; 293/436 (67,2%) chưa hỏi lần nào dù có 21 ngày. Chưa biết vì họ không kẹt, không biết có nút, hay hỏi nơi khác (cần phỏng vấn).
2. **Bạn học AI xen vào gần như không tạo tương tác:** 8.083 lượt hiển thị cho 273/436 học viên (62,6%), chỉ 89/7.992 cặp (1,1%) có học viên trả lời, 31/436 (7,1%) người từng trả lời; note_taker 0/2.696. Học viên rời tab ≤60 s sau khi bạn học AI hiện: 16,5% so với 10,7% đối chứng (tín hiệu yếu, nhiều yếu tố lẫn).
3. **Rời tab sau câu trả lời TA:** 33,5% so với 18,1% đối chứng. Chưa biết là đi đọc/ thử ở nơi khác hay bỏ đi; đáng phỏng vấn trước khi đầu tư vào chất lượng câu trả lời.

Không có tín hiệu về độ trễ là vấn đề (trung vị 2,4 s, chỉ 1 lượt >10 s).

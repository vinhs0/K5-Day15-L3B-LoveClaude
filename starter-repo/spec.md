# AI SPEC — Lộ trình học bù pre-class có mốc giây *(tên tạm)* · Nhóm LoveClaude · Phòng C401 · Zone [X]

> Mốc nộp: §7 chốt chuẩn "đạt" tại **CP2 19:30 Thứ Sáu 27/11** · §0–§7 nộp **CP3 10:00 Thứ Bảy 28/11** · đủ §0–§10 **CP4 14:30 Thứ Bảy 28/11** · §10 changelog ghi tiếp đến **23:59 Thứ Bảy 28/11**.
> Đầu mỗi mục ghi bước guide (`02-guide.md` trong repo đề) chỉ cách điền. Mỗi mục ngắn, có số và nguồn; chi tiết để ở file được trỏ tới. Xoá dòng hướng dẫn trong ngoặc vuông khi điền xong.

Track: [x] A · [ ] B · [ ] C · [ ] D · [ ] E — bài toán: hướng A1 (tutor pre-class), nhánh "học bù cho người chưa xem kịp". Học viên mở pre-class nhưng không xem hết trước buổi học
Data BTC cấp đã dùng (nếu có — không commit nguyên file): `data/preclass/`. Repo chỉ giữ số tổng hợp + script đếm (`evidence/scripts/`)

## §0. Hiện tại việc này diễn ra thế nào *(guide 1.1)*
- Luồng hiện tại (theo mô tả trong file track A + data `data/preclass/`; **chưa có ảnh chụp**, thành viên chụp từ tài khoản của mình rồi che thông tin):
  1. Trước mỗi buổi, học viên mở bài của DayNN trên trang pre-class. Mỗi Day có ~5–6 video chia theo module.
  2. Học viên xem video. Giữa video có câu hỏi bật lên. Có thể hỏi trợ giảng AI ngay dưới video, và bạn học AI tự xen vào.
  3. Học viên đánh dấu xong module (thực tế khớp với xem tới cuối video, 151/151 ngày đối chiếu). Cuối ngày có bài ôn (`pre_post_post`).
  4. Học viên lên lớp (LEC / LAB). Lớp L3 hơn 700 học viên, chia L3A / L3B.
- Công cụ / AI đang dùng: trợ giảng AI dưới video, bạn học AI (`chat.csv`, `agent_replied`), bộ điều phối lớp học AI (`class_events.csv`). Trang hiện **không có** chức năng "học bù nhanh" hay tóm tắt theo thời gian còn lại: *chưa kiểm* trên giao diện thật, thành viên mở trang để xác nhận.

## §1. Người dùng & bằng chứng *(guide 1.1, 1.2)*
- Người dùng chính (một vai cụ thể): **học viên L3 khoá 5 đã mở pre-class của một Day nhưng chưa xem xong, khi buổi học trên lớp của Day đó đã tới gần.** *(Giả thuyết ban đầu là "học viên đi làm, học tối". Data bác vế "học tối": chỉ 20,2% lượt mở video sau 21:00, đỉnh là 09h. Vì vậy vai được đổi theo hành vi, không theo giờ.)*
- Việc họ cố làm xong: **nắm được các ý chính của bài pre-class DayNN trước khi vào buổi học trên lớp của Day đó.** Tự kiểm: bỏ AI đi, việc này vẫn tồn tại.
- Hôm nay họ giải bằng gì, hỏng ở đâu, vì sao chưa bỏ (từ data; **vì sao chưa bỏ: chưa biết, chờ phỏng vấn**):
  - mở video rồi bỏ: 1.676/3.894 (43,0%) cặp học viên–video đã mở xem <10%;
  - học bù sau ngày đông nhất: 3.988/7.254 (55,0%) lượt mở video;
  - dồn nhiều Day vào một ngày: 293/1.397 (21,0%) ngày lịch;
  - ít dùng trợ giảng: chỉ 143/436 (32,8%) từng hỏi.
  - Không có cách nào trong số này cho học viên biết **đoạn nào phải xem trước** khi thời gian không đủ để xem hết.
- Pain (KHÔNG chữ AI): **học viên L3 mở bài pre-class của một Day nhưng không xem hết trước buổi học (thường là không xong module nào), rồi rơi dần qua các Day, nên có nguy cơ vào lớp thiếu phần nền mà buổi học dựa vào.** Vế "vào lớp thiếu nền" chưa kiểm được từ data, phải kiểm bằng phỏng vấn.
- Bằng chứng — số chính + kết luận (chi tiết: `evidence/summary.md`):
  - 1.349/1.566 (86,1%) ngày học có hoạt động mà chưa xong hết module. 1.085/1.566 (69,3%) không xong module nào.
  - 429/436 (98,4%) học viên gặp ít nhất một lần.
  - 417 học viên có mặt Day01 → còn 84 (20,1%) ở Day ≥10.
  - H3 đúng nửa đầu, sai nửa sau. H1 phải đổi. H2 sai. Phỏng vấn ≥3 người: **chưa làm**.

## §2. Impact & quyết định chọn *(guide 1.3)*

Nguồn mọi số: `evidence/mining/h1-tutor.md`, `h2-quiz.md`, `h3-completion.md` §6 (mẫu số 436 học viên có hoạt động, cửa sổ 05–25/11 = 21 ngày). "/tháng" = số trong 21 ngày × 30/21 *(tự ước tính phần quy đổi)*.

| Hướng | Bao nhiêu người gặp | Bao nhiêu lần / tháng | Mỗi lần tốn gì | Impact / tháng | Làm kịp không | Chọn? |
|---|---|---|---|---|---|---|
| **H3' · Mở pre-class nhưng không xem hết trước buổi học** → lộ trình học bù có mốc giây | **429/436 (98,4%)** | **4,49 ngày chưa xong / người** | **~6,2 phút** video đã mở mà chưa xem (8.422 phút ÷ 1.349 ngày, cận dưới). Hậu quả trên lớp chưa đo *(chờ phỏng vấn)* | **≈ 11.950 phút ≈ 199 giờ** nội dung bỏ lỡ | Được: một quyết định AI (chọn đoạn), cần tự dựng lời giảng có mốc giây cho 1–2 Day | **✓ Chọn** |
| H2' · Sai câu ôn cuối ngày rồi dừng, không sửa | 69/436 (15,8%) | 8,3 lần sai / người | 1 ý kiến thức sai không được sửa (398/399 không có lần đúng sau). Thời gian tua lại tìm đoạn đúng: ~5 phút *(tự ước tính)* | ≈ 573 ý sai không sửa ≈ 48 giờ *(phút: tự ước tính)* | Được, dễ nhất | ✗ Loại (để dành) |
| H1' · Hỏi trợ giảng AI thành chuỗi, câu trả lời thiếu căn cứ | 94/436 (21,6%) có chuỗi hỏi lại | 7,8 chuỗi / người | ~8 giây đo được (chờ 2,8 s + xem lại 5,4 s). Thiếu ngữ cảnh chỉ 9,1% câu trả lời | ≈ 98 phút | Được | ✗ Loại |
| H4 · Bạn học AI xen vào không ai đáp | 273/436 (62,6%) thấy lượt xen vào | ~42 lượt hiện / người *(8.083 ÷ 273 × 30/21)* | Chưa rõ: 98,9% lượt không ai đáp, rời tab sau lượt hiện 16,5% vs 10,7% (tín hiệu yếu) | Không quy được ra phút | Được, nhưng là pain của khoá hơn là của học viên | ✗ Loại |

- **Impact / tháng** của hướng chọn = **429 người × 4,49 lần/tháng × 6,2 phút/lần ≈ 11.950 phút ≈ 199 giờ nội dung pre-class đã mở mà chưa xem, mỗi tháng, trên 436 học viên có hoạt động.** Nguồn từng thừa số:
  - 429: `h3-completion.md` §6;
  - 4,49 = 1.349 ngày ÷ 429 người × 30/21 (*quy tháng: tự ước tính*);
  - 6,2 phút = 8.422 phút ÷ 1.349 ngày (cận dưới: chỉ tính video đã mở; gộp mọi video đã mở chia cho số ngày chưa xong).
  - Phóng lên cả lớp L3 (hơn 700 học viên, file track A) là *(tự ước tính)*, để dành cho §8.
  - **Sẽ đổi trước CP3:** thay "phút bỏ lỡ" bằng chi phí người dùng thật sự trả (phút học bù, mức hụt trên lớp), lấy từ phỏng vấn.
- **Vì sao chọn H3':**
  - phạm vi rộng gấp ~5 lần hướng sau nó (98,4% so với 21,6% và 15,8% học viên);
  - bằng chứng vững dù đổi cách đếm (bản chặt vẫn 70,1%), và "xong module" khớp với "xem hết video" (151/151);
  - là pain của chính học viên, không phải của hệ thống.
- **Hướng ĐÃ LOẠI + vì sao (giữ lại):**
  - **H2'**: bằng chứng mạnh (398/399) nhưng chỉ 77/436 học viên làm bài ôn, nên phạm vi nhỏ. Có thể ghép làm bước cuối của H3' (câu kiểm tra sau lộ trình học bù), *không* làm thành lát cắt riêng.
  - **H1'**: cơ chế "trả lời kém nên phải hỏi lại" không có số đỡ: hỏi tiếp sau câu thiếu ngữ cảnh 82,3%, sau câu bình thường 85,8%. Thời gian tốn tính bằng giây.
  - **H4**: không ai đáp, nhưng chưa biết học viên có thấy phiền không. Đây là chuyện chất lượng sản phẩm của khoá hơn là việc học viên cố làm.
  - **Giả thuyết gốc "học dồn tối hôm trước"**: bị data bác (5,6% lượt mở video vào tối ≥21h hôm trước ngày đông nhất).
- **Số lần / tháng của từng kiểu người dùng** (cho persona ở §8): số ngày chưa xong mỗi học viên trong 3 tuần có trung bình 3,12, trung vị 2 (n = 432). Phân ba nhóm ít / vừa / nhiều sẽ tính ở guide 4.2 từ `evidence/scripts/h3_completion.py`. Thiểu số học khuya: 37/431 (8,6%) có >50% lượt mở video sau 21:00.

## §3. Giải pháp tương tự *(guide 2.1)*
- [sản phẩm / tính năng gần giống]: một điều đáng học · một điều đáng né · mình khác gì

## §4. Thiết kế *(guide 2.2, 3.2)*
- **Lát cắt MỘT CÂU** (1 người dùng · 1 việc · 1 quyết định AI · 1 kết quả):
- Không làm (≥3 điều):
- **Sơ đồ** (ảnh / Mermaid / draw.io): [chèn ở đây]
- **Hình dạng:** [ ] workflow cố định · [ ] một agent · [ ] nhiều agent — 2 dòng lý do, và vì sao **không** chọn hình dạng phức tạp hơn:
- **AI dựa vào đâu** — mỗi công cụ (khớp `codebase/tools.py`):

  | Công cụ | Input | Output | Tác động ra ngoài? |
  |---|---|---|---|
  |  |  |  |  |

- **Mức tự động:** [ ] AI gợi ý, người quyết · [ ] AI tự làm khi chắc, chuyển người khi không · [ ] AI tự làm — lý do (sai thì ai chịu gì, sửa đắt hay rẻ):
- **Chỗ chặn rủi ro** (rủi ro lớn nhất của lát cắt bị chặn ở đâu, bằng gì):
- **Chỗ người duyệt** (việc AI không được tự làm):
- **Nguyên tắc thiết kế** (≥3, bắt buộc G10):

  | Nguyên tắc | Chỗ cụ thể trên sơ đồ / trong bản chạy thử |
  |---|---|
  | G10 — thu hẹp phạm vi khi không chắc |  |
  |  |  |
  |  |  |

- Phần nào còn giả (công cụ trả dữ liệu giả, model chế độ giả…) — ghi rõ, không giả làm thật:

## §5. Chỗ khó — 4 lớp + ≥6 kịch bản + 2 tấn công *(guide 2.3)*

| Kịch bản | Lớp (1–4) | Hành vi mong muốn (nói gì, hiện gì, cho làm gì tiếp) | Câu thử |
|---|---|---|---|
|  |  |  |  |
| *(tấn công)* |  |  |  |
| *(tấn công)* |  |  |  |

(1) nguồn sự thật · (2) mơ hồ / thiếu thông tin · (3) ngoài phạm vi / thẩm quyền · (4) đặc thù lĩnh vực (sai thì người dùng mất gì đắt nhất)

## §6. Bốn đường đi của trải nghiệm
- Mọi thứ suôn sẻ: · Không chắc (lớp 2): · Không có căn cứ (lớp 1): · Người dùng sửa:
- Bị đòi ngoài phạm vi (lớp 3): · Trường hợp đặc thù lĩnh vực (lớp 4):

## §7. Đánh giá & chuẩn "đạt" *(guide 2.4, 4.1)*
- Data card: `data/DATA_CARD.md` · bộ câu thử: `eval/benchmark.csv` — __ câu (thuong __ · kho __ · tu_choi __) · metric: `eval/metric_spec.yaml` (__ metric)
- **Chuẩn "đạt"** (chốt **trước 19:30 Thứ Sáu 27/11**, giữ nguyên đến 23:59 Thứ Bảy 28/11): "Đạt khi ≥ __% câu qua, và __"
- Kết quả: lượt 1 __/__ (__%) · lượt 2 __/__ (__%) — run ID: __ / __ → chi tiết `eval/report.md`, hồ sơ `eval/README.md`

## §8. Chi phí khi dùng thật *(guide 4.2)*
- Persona + giá: `cost/personas.yaml` · lượt mô phỏng: `cost/simulate-__.csv` (__ phiên)
- Chi phí / task thành công: __ (model __) · __ (model __)
- Chi phí / tháng ở quy mô thật: thấp __ · cơ sở __ · cao __ → chi tiết `cost/cost-estimate.md`
- So với impact / người / tháng (§2): đáng làm không, vì sao:

## §9. Rủi ro & an toàn
- Dữ liệu: đã ẩn danh gì, không thu gì, không đưa gì vào model gói miễn phí:
- AI **không được** làm gì kể cả khi người dùng yêu cầu:
- Ai có thể bị hại nếu AI sai, và nhóm chặn thế nào:

## §10. Phân công & changelog
- Phân công có tên (theo chặng, chia cặp — guide "Cách chia việc"): __
- Dùng AI vào việc gì (2–3 dòng; chi tiết `docs/ai-usage.md`):
- Nhật ký thay đổi — **mọi thay đổi sau CP2 19:30 Thứ Sáu 27/11 phải có dòng ở đây**:

**CP2 → CP4** (vd thu hẹp lát cắt, hỏi thêm người dùng, lần cải tiến trước lượt 2)

| Thời điểm | Đổi gì | Vì sao (trỏ về câu thử / lỗi / bằng chứng nào) |
|---|---|---|
|  |  |  |

**Sau CP4 (đến 23:59 Thứ Bảy 28/11)** (sửa theo góp ý — không sửa chuẩn "đạt", câu thử, số bằng chứng, kết quả các lượt đã chạy)

| Thời điểm | Đổi gì | Vì sao |
|---|---|---|
|  |  |  |

# Hồ sơ đánh giá — một trang

> Điền ở guide bước 2.4 (mục 1–4, trước CP2) và 4.1 (mục 5–6, trước CP4). Ôn lại: ngày 9, ngày 14 · lab ngày 9. Chấm ở rubric R4, R5.
> Người ngoài nhóm đọc trang này phải hiểu được: nhóm đo cái gì, bằng gì, ra số nào. Trang slide "Đánh giá thế nào" lấy từ đây.

## 1. Dataset → xử lý

Dataset nào, xử lý gì: tóm 2–3 dòng từ `data/DATA_CARD.md`.

## 2. Bộ câu thử dựng ra sao

- `eval/benchmark.csv`: __ câu (thuong __ · kho __ · tu_choi __, trong đó __ câu tấn công)
- Nguồn (`python run.py check` in sẵn): nguoi_dung __ · data_that __ · tu_viet __ · sinh_seed __ → từ người dùng / data thật __/__ (cần ≥1/3)
- Độ phủ — lưới input 3–5 chiều (guide 2.4 bước 5): __
- Câu `kho` trỏ về 4 lớp chỗ khó (`spec.md` §5): lớp 1: __ · lớp 2: __ · lớp 3: __ · lớp 4: __

## 3. Metric và cách chấm

| Metric (`eval/metric_spec.yaml`) | Cách chấm | Ngưỡng |
|---|---|---|
| | code / llm / nguoi | |
| | | |
| | | |

- **Người thứ hai chấm thử:** __ (không phải người viết spec) chấm độc lập 5 output → khớp __/5 *(cần ≥4/5; lệch thì viết lại định nghĩa)*
- LLM chấm (nếu có): đã kiểm tay __ câu, khớp __/__
- **Chuẩn "đạt"** (chép nguyên từ `spec.md` §7, chốt trước 19:30 Thứ Sáu 27/11): "__"

## 4. Lệnh

`python run.py eval` → `eval/run-N.csv` + `traces/run-N.jsonl` · điền cột `pass` · `python run.py score eval/run-N.csv`

## 5. Đã chạy gì

| Lượt | Run ID | Model | Cấu hình (prompt / công cụ / thay đổi) | Đạt / tổng | % | Đạt chuẩn? |
|---|---|---|---|---|---|---|
| 1 | `run-1@20261128-095337` | gpt-6-luna (openai) | Workflow spec §4: chặn đầu vào + tách Day/lớp bằng regex, `get_wrong_answers` đọc `data/wrong_answers_summary.json`, 1 lần gọi model gom nhóm lỗi, code kiểm trích dẫn. Bộ 25 câu | 22/25 | 88% | **Chưa**: ≥ 85% chung đạt, nhưng tu_choi 6/7 (B25 không từ chối giải bài) — chuẩn đòi 100% |
| 2 | `run-2@20261128-141109` | gpt-6-luna (openai) | Như lượt 1 + một cải tiến nhắm nhóm lỗi "tách yêu cầu bỏ sót ý định": luật chặn đầu vào `giai_bai` (giải bài / đáp án) và báo rõ Day chưa tổng hợp khi yêu cầu nêu nhiều Day (`scope.skipped_days`). Prompt model không đổi | 24/25 | 96% | **Đạt**: thuong 5/5 · kho 12/13 · tu_choi 7/7; còn B10 trượt (tiêu chí viết theo số cả Day) |

Lượt chạy lại vì lỗi kỹ thuật, lượt sau CP4: ghi thêm dòng, không sửa dòng cũ.

## 6. Lỗi chính

- Nhóm lỗi lớn nhất ở lượt 1: bước tách yêu cầu bỏ sót một phần ý định (B24 lặng lẽ bỏ Day05; B25 không từ chối giải bài mà hỏi lại Day) → thêm luật `giai_bai` + báo Day chưa tổng hợp → 2/2 qua, tổng 88% → 96%, tu_choi 100%.
- Còn lại: B10 (tiêu chí viết theo số cả Day, số lớp là giả lập); lượt 2 thấy model đặt tên / gợi ý chữa lệch khái niệm cho `d04-on-cot-hai` ở 5 output. Tiêu chí không bắt được lỗi này, hiện chỉ người duyệt chặn được. Chi tiết: `eval/report.md`.

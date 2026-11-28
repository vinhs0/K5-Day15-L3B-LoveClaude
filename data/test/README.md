# Dữ liệu thử (synthetic) — chỉ để test giao diện và luồng

> **Không phải dữ liệu thật. Không dùng làm bằng chứng, không chạy eval với bộ này.**
> Mã học viên là `T0001`…`T0091`, do script tự đặt, không trùng dạng `L0xxx` của data BTC. Không có nội dung câu hỏi, chỉ có mã câu (giống data thật).

| File | Là gì |
|---|---|
| `answers_test.csv` | 425 dòng, cùng cột với `answers.csv` của BTC |
| `wrong_answers_summary_test.json` | bản gộp theo câu, dựng bằng đúng `data/build_summary.py` dùng cho data thật |

Sinh lại (kết quả giống hệt nhau vì seed cố định): `python data/make_test_answers.py`

## Dùng

```powershell
# PowerShell
$env:SUMMARY_PATH = "data/test/wrong_answers_summary_test.json"; python server.py
Remove-Item Env:SUMMARY_PATH      # quay về data thật
```
```bash
# Git Bash
SUMMARY_PATH=data/test/wrong_answers_summary_test.json python server.py
```

Không ghi `SUMMARY_PATH` vào `.env` nếu sắp chạy `python run.py eval`: eval cũng đọc `.env`, và số `expected` của bộ câu thử lấy từ data thật.

## Kết quả mong đợi

Số `sai/N` đặt trước trong script, chỉ việc *học viên nào* sai là ngẫu nhiên. Cột "status" là khi đã nối model thật. Với model giả (`MODEL_PROVIDER=fake`), các dòng `ok` có câu sai sẽ ra `fallback`, vì model giả không trả JSON.

| Gõ / chọn | status | Phải thấy |
|---|---|---|
| Day01 · mọi lớp | `ok` | `d01-on-prompt-vai-tro` 18/40 · `d01-on-few-shot-vi-du` 12/40 · `d01-on-nhiet-do` 9/40 · `d01-on-dinh-dang-dau-ra` 9/38 · `lab:d01-lab-viet-prompt:sua-loi` 6/8 ⚠ · `d01-on-gioi-han-context` 3/39. Hai câu cùng 9 sai thì câu N = 40 đứng trước câu N = 38. Câu 0 sai (`d01-on-llm-la-gi`, `…:chay-thu`) **không** hiện |
| Day02 · mọi lớp | `ok` | `d02-on-rag-chia-doan` 7/10 **không** có ⚠ (N = 10) · `d02-on-rag-embedding` 6/9 **có** ⚠ (N = 9) · `d02-on-rag-top-k` 2/10 |
| Day03 · mọi lớp | `ok` + dải vàng "Ít bài nộp" | mọi câu có ⚠: 3/4 · 2/3 · 1/4 · câu video `day03-agent-co-ban:m02:s010` 1/2 |
| Day04 · mọi lớp | `ok`, không có câu sai | 0 lượt sai trên 44 lượt, không gọi model, không có kế hoạch chữa |
| Day05 · mọi lớp | `ok` | `d05-on-trace-token` 8/20 · `d05-on-chi-phi-thang` 5/20 · `lab:d05-lab-doc-trace:tim-buoc-loi` 4/12. Các lượt làm lại (`lan_thu = 2`) và 10 dòng chat không chấm **không** được cộng vào |
| Day06 (hoặc Day bất kỳ khác) | `khong_co_du_lieu` | chip Day01–Day05 |
| Day01 · lớp H201 / H202 | `ok` + "Phân lớp giả lập" | số mỗi lớp nhỏ hơn số cả Day; số H201 + H202 = số cả Day (vd Day01 H201: 10/22 câu vai trò) |
| Day01 · lớp H999 | `khong_co_lop` | chip H201, H202; **không** hiện số cả Day |

Tổng: 5 Day · 22 câu · 402 lượt lần đầu có chấm · 96 lượt sai · 91 học viên giả lập.

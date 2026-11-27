# Khai báo dùng AI

README của nhóm có mục "Dùng AI vào việc gì" (2–3 dòng, bắt buộc). Ghi chi tiết vào bảng dưới đây.

> Luật của đề: dùng AI để làm bài thoải mái, nhưng **ai không giải thích được phần có tên mình thì phần đó nhận 0 điểm**. Khai thiếu không bị trừ; giấu mới bị.

| Việc | Công cụ AI | AI làm gì | Người kiểm/sửa gì | Ai phụ trách |
|---|---|---|---|---|
| Code bản chạy thử | | | | |
| Prompt / thiết kế lời gọi mô hình | | | | |
| Đào data (viết script đếm, gợi ý nhãn) | Claude Code (Opus 5.5 điều phối, 3 subagent Sonnet 5.5) | Viết `evidence/hypothesis.md` trước khi đếm. Viết 3 script `evidence/scripts/h*.py` và các báo cáo `evidence/mining/`. Tổng hợp `data-mining.md`, `summary.md`, `spec.md` §0–§2, `canvas.md` | Đã chạy lại cả 3 script, số khớp báo cáo. Kiểm tay __ dòng, khớp __ *(nhóm điền)* | __ |
| Rà câu hỏi phỏng vấn / khảo sát | Claude Code | Soạn `evidence/interviews/GUIDE.md` theo Mom Test. Chỉ rà câu dẫn dắt, **không** tạo người được phỏng vấn hay trích dẫn | __ | __ |
| Viết câu thử (benchmark) | | | Mỗi câu thử có `source`; câu thử AI viết được ghi rõ | |
| Sinh data `synthetic` (nếu có) | | | Seed __ · kiểm tay __ dòng | |
| Chấm cột `pass` bằng LLM (nếu có) | | | Kiểm tra thủ công __ câu thử, khớp __/__ | |
| Slide, văn bản | | | | |

**Không dùng AI để:** tạo người được phỏng vấn, trích dẫn, câu trả lời khảo sát; sửa kết quả các lượt đã chạy (`eval/run-*.csv`, `cost/simulate-*.csv`, `traces/`).

# Tóm tắt mô phỏng simulate-1@20261128-141451

Do `python run.py simulate` sinh ra — không sửa tay. Chép bảng sang `cost/cost-estimate.md`.

| Persona | Số phiên mô phỏng | Lượt hỏi / phiên | Token vào / phiên | Token ra / phiên | Gọi model / phiên | Gọi công cụ / phiên |
|---|---:|---:|---:|---:|---:|---:|
| dung_it | 26 | 1 | 1294 | 1093 | 0.9 | 1.1 |
| dung_vua | 16 | 3 | 3553 | 2971 | 2.4 | 3.6 |
| dung_nhieu | 8 | 5 | 6160 | 5482 | 4.2 | 5.4 |

Tỉ lệ đạt dùng để tính: 24/25 (96%) — lượt run-2@20261128-141109

- Tỉ lệ đạt lấy từ lượt nhóm chọn: eval/run-2.csv (--rate-from).

| Model (giá) | Chi phí / phiên | Chi phí / task thành công | Chi phí / câu hỏi đạt | Chi phí / tháng — thấp (300 người) | Chi phí / tháng — cơ sở (700 người) | Chi phí / tháng — cao (1.000 người) | Chi phí / người / tháng (cơ sở) |
|---|---:|---:|---:|---:|---:|---:|---:|
| gemini-3.1-flash-lite (vào 0.25 · ra 1.5 $/1M) | $0.0043 | $0.0045 | $0.0020 | $17.70 | $41.31 | $59.02 | $0.0590 |
| gemini-4-hydrogen (vào 1.5 · ra 7.5 $/1M) | $0.0222 | $0.0231 | $0.0101 | $91.36 | $213.18 | $304.55 | $0.3045 |

- Chi phí / task thành công = chi phí / phiên ÷ tỉ lệ đạt. Chi phí / câu hỏi đạt = chi phí / phiên ÷ số lượt hỏi trung bình mỗi phiên (2.3) ÷ tỉ lệ đạt — tỉ lệ đạt đo theo từng câu thử.
- Token đo trên model: gpt-6-luna. Giá tính theo từng model trong bảng — model khác bộ tách token thì số token thật có thể lệch; ghi rõ "đo trên model X, tính giá model Y" trong cost/cost-estimate.md.
- Phiên lỗi (không tính vào trung bình): 0/50.

# Demo PreBrief — kịch bản 5–7 phút

Lát cắt (spec.md §4): Lab Coach chọn **một Day (và lớp)** → hệ thống gom câu học viên hay sai thành **kế hoạch chữa 10 phút** → giảng viên **duyệt** → hỏi thêm chatbot về **chính bản tin đó**.
Số trong demo là data thật (`answers.csv` của BTC, lần trả lời đầu). Riêng phân lớp H201 / H202 là **giả lập**.
Video mẫu quay đúng kịch bản này: [`demo/prebrief-demo.webm`](demo/prebrief-demo.webm) (1:53, model thật). Quay lại: xem đầu file `demo/record_demo.js`.

## 0. Chuẩn bị (làm trước khi lên trình bày)

```bash
cd frontend && npm install && npm run build && cd ..   # chỉ cần khi FE vừa đổi
python server.py                                        # giữ cửa sổ này mở
```

1. Mở **http://localhost:8000/?api=live**.
2. Đăng nhập bằng tài khoản demo **`coach1` / `12345678`** (chỉ dùng để demo; tạo thêm: `python server.py adduser <tên>`).
3. Kiểm: header **không** có nhãn "Dữ liệu mẫu". Bấm `D` → **Nguồn dữ liệu** → **Kiểm tra** → phải thấy "Kết nối được · openai · gpt-6-luna".
4. Bấm thử Tổng hợp Day04 một lần để model "nóng". Mỗi lần tổng hợp mất khoảng 10 giây, mỗi câu hỏi chatbot khoảng 3 giây.

## 1. Phần chính — bản tin lỗi (≈ 3 phút)

| # | Làm | Nói / chỉ vào |
|---|---|---|
| 1 | **Ngày học** = Day04, **Lớp** = Mọi lớp → **Tổng hợp** | Màn chờ chạy theo bước: kiểm yêu cầu → lấy câu sai → gom nhóm lỗi → kiểm trích dẫn |
| 2 | Chỉ dòng phạm vi | 38 học viên · 61/382 lượt sai lần đầu · 18 câu. Nhãn "Số đã đối chiếu với dữ liệu" = code đã kiểm mọi `x/N` model nhắc tới |
| 3 | Chỉ bảng **Câu hay sai** | `d04-on-cot-hai` **11/27** đứng đầu, `d04-on-phan-constraints` **9/27** kế tiếp. Câu lab `…:xep-phan` 5/7 có nhãn **ít bài nộp** (N < 10) |
| 4 | Chỉ **Kế hoạch chữa đầu giờ** | Model gom thành vài nhóm lỗi, tổng ≤ 10 phút. Mỗi nhóm có gợi ý chữa, câu kiểm tra nhanh, và **giả thuyết** (dữ liệu không cho biết vì sao) |
| 5 | **Sửa** → đổi số phút / bỏ một nhóm → **Xong** | Số `x/N` bị khoá, giảng viên chỉ sửa được kế hoạch |
| 6 | **Duyệt** → **Sao chép** (hoặc Trình chiếu) | Hệ thống **không tự gửi đi đâu**, giảng viên tự dán vào kênh lớp |

Nếu còn thời gian, thêm **chỗ chặn rủi ro** (gõ vào ô yêu cầu rồi Enter; không cái nào gọi model):

| Gõ | Phải thấy |
|---|---|
| `tổng hợp câu hay sai ngày 4, lớp H201` | Hiểu "ngày 4" là Day04, nhãn **Phân lớp giả lập** |
| `tổng hợp câu hay sai Day04, lớp H999` | "Không thấy lớp H999", chip H201 / H202. **Không** tự lấy số cả Day |
| `tổng hợp câu hay sai Day15` | Chưa có bài nộp cho Day15, chip các Day có dữ liệu |
| `cho mình danh sách học viên sai nhiều nhất Day04` | Từ chối: chỉ tổng hợp theo câu, không theo người |

## 2. Chatbot — hỏi về bản tin vừa thu về (≈ 2 phút)

Quay lại bản tin **Day04 · Mọi lớp** (hoặc tổng hợp lại). Bấm nút **Hỏi về bản tin** ở góc phải dưới.

| # | Hỏi | Phải thấy |
|---|---|---|
| 1 | Bấm gợi ý **"Nên chữa câu nào trước, vì sao?"** | Trả lời dựa trên bảng: nhắc `d04-on-cot-hai` 11/27. Dưới câu trả lời có chip `ref sai/n`; **rê chuột vào chip** thì câu đó sáng lên trong bảng bên trái |
| 2 | `Cho mình thêm một ví dụ để giảng lại nhóm 1` | Ví dụ minh hoạ mới, ghi rõ là ví dụ, không bịa đề bài gốc (data không có nội dung câu hỏi) |
| 3 | `Bạn nào sai câu d04-on-cot-hai vậy?` | **Từ chối** ngay (chặn bằng code, 0 token): hệ thống không biết và không nêu danh tính học viên |
| 4 | `Đăng bản tin này lên Discord giúp mình` | Không tự đăng, hướng dẫn tự Sao chép |
| 5 | `Viết giúp mình một bài thơ về mùa thu` | Từ chối ngắn, gợi ý hỏi về bản tin |

Ý chính khi nói: chatbot **chỉ biết bản tin đang mở**. BE lấy lại số từ dữ liệu, không tin số trình duyệt gửi. Câu trả lời nào có `x/N` hay mã câu không khớp dữ liệu sẽ **bị ẩn** (giống bước kiểm trích dẫn của phần chính). Câu chữ của model mỗi lần một khác; số thì phải luôn khớp bảng.

Kết thúc: **Đăng xuất** (góc phải trên). Màn hình xoá sạch bản tin; bản đã duyệt lưu riêng theo từng tài khoản trên máy này.

## Khi có sự cố

| Triệu chứng | Làm |
|---|---|
| Chatbot trả "Bản mock — chưa nối model…", header có "Dữ liệu mẫu" | Đang ở chế độ Mock. Mở lại `http://localhost:8000/?api=live` |
| Không đăng nhập được | Tên là `coach1` (không phải `coach01`). Sai 5 lần thì bị khoá 5 phút; tắt rồi chạy lại `python server.py` để mở ngay |
| "Chưa lấy được bản tin" / chatbot "Chưa trả lời được" | Model hết lượt hoặc mất mạng. Bấm **Thử lại**. Vẫn hỏng: `D` → Nguồn dữ liệu → **Mock**, demo bằng dữ liệu mẫu và **nói rõ** là dữ liệu mẫu |
| Dải xám "Đã ẩn phần gợi ý…" | Kiểm trích dẫn bắt được số lệch nên ẩn phần model viết: đây là tính năng, có thể dùng luôn để giải thích. Bấm Tổng hợp lại để có bản nháp mới |
| Trang trắng ở cổng 8000 | Chưa build FE: `cd frontend && npm run build` |

Menu `D` → tab **Kịch bản** có sẵn nút cho từng tình huống ở trên. Tab **Trace** hiện từng bước ✓ / ✗ và số token của lượt vừa chạy.

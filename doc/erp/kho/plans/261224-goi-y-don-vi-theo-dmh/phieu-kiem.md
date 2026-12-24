# Phiếu kiểm: Kho › Mã chưa có đơn vị

| Mục | Nội dung |
|---|---|
| Bản | 0.1, 24/12/2026, Agent 4 (quản lý kiểm thử) viết từ [plan.md](plan.md) bản 0.4 |
| Màn | `https://deverp.degoholding.vn/inventory/unit-suggestions` |
| Môi trường | dev 5c146f647, tài khoản chủ dự án đã đăng nhập sẵn. Không gõ mật khẩu, không bấm *Đổi tài khoản nhanh* |
| Bề rộng | 1440 x 900 và 1024 x 768 |
| Không kiểm đợt này | Xuất / nhập Excel (tải tệp cần chủ dự án cho phép); quyền theo từng vai (chỉ có một tài khoản) |

Mỗi dòng ghi **Đạt** / **Không đạt** / **Không kiểm được** (kèm lý do). Không đạt thì ghi bước tái hiện và thấy gì.

## A. Mở màn, bố cục (plan 3.2, 3.3, 3.4)

| # | Bấm gì | Phải thấy gì |
|---|---|---|
| A1 | Menu Kho | Có mục **Mã chưa có đơn vị** ngay dưới *Chi tiết một mã* |
| A2 | Bấm mục đó | Màn mở, không trắng, không có lỗi đỏ. Console không có lỗi, không có API trả 4xx/5xx |
| A3 | Đọc đầu màn | Dòng đếm dạng *Còn N mã chưa có đơn vị: a có gợi ý một đơn vị, b nhiều đơn vị, c chưa mua lần nào*; a + b + c (+ số có cảnh báo nếu tách riêng) khớp N |
| A4 | Đọc tiêu đề bảng | Có đủ: ô tick, Mã, Tên, Nhóm hàng, Đơn vị gợi ý, Lý do, Đơn vị chọn. Không có cột *Thao tác* |
| A5 | 1440 và 1024 | Chữ không tràn ô, cột không bị cắt mất, không có thanh cuộn ngang thừa ở 1440. Ở 1024 bảng cuộn ngang được, nút không đè lên nhau |

## B. Ba kiểu dòng (plan 3.3, 4.3)

| # | Bấm gì | Phải thấy gì |
|---|---|---|
| B1 | Lọc Kiểu dòng *Một đơn vị*, xem 3 dòng | Ô *Đơn vị chọn* có sẵn đúng đơn vị ở cột gợi ý. Lý do dạng *N lần mua đều ghi X; gần nhất …* |
| B2 | Lọc *Nhiều đơn vị*, xem 2 dòng | Cột gợi ý liệt kê nhiều đơn vị, xếp theo số lần nhiều trước, ngăn bằng dấu *·*. Ô *Đơn vị chọn* **trống** |
| B3 | Lọc *Chưa mua lần nào* | Cột gợi ý ghi *Chưa mua lần nào trên hệ thống*; ô chọn trống |
| B4 | Lọc *Có cảnh báo đóng gói* | Có dòng thì: chữ cảnh báo màu vàng dưới lý do, ô chọn **không** có sẵn giá trị. Không có dòng nào thì ghi số 0 và coi là Đạt nếu dòng đếm cũng 0 |
| B5 | Tìm một mã có chữ ĐVT lạ (nếu có) | Có dòng *chữ đang ghi: X, chưa khớp danh mục*. Không tìm được mã như vậy thì ghi *Không kiểm được* |

## C. Lọc (plan 3.4)

| # | Bấm gì | Phải thấy gì |
|---|---|---|
| C1 | Ô tìm gõ một phần mã, rồi một phần tên | Bảng chỉ còn mã khớp; dòng đếm đổi theo |
| C2 | Chọn một Nhóm hàng | Mọi dòng đúng nhóm đó |
| C3 | Ô *Đơn vị gợi ý* chọn *Cái* | Mọi dòng có gợi ý Cái |
| C4 | Bật *Hiện cả mã ngưng dùng* | Số dòng tăng hoặc giữ nguyên, không giảm |
| C5 | Đổi cỡ trang 10 / 20 / 50 / 100 | Mặc định 50; đổi được; chuyển trang được |
| C6 | Kết hợp 2 bộ lọc rồi xóa hết | Về lại đúng số ban đầu; không màn trắng |

## D. Popup chi tiết (plan 3.3)

| # | Bấm gì | Phải thấy gì |
|---|---|---|
| D1 | Bấm một dòng kiểu *Một đơn vị* | Popup có đủ các cột của bảng ngoài, kèm danh sách lần mua: Nguồn (ĐMH / lịch sử mua cũ / Misa), Số chứng từ, Ngày, Đơn vị, Số lượng, NCC; tối đa 20 lần, mới nhất trước |
| D2 | Bấm một dòng *Chưa mua lần nào* | Popup mở được, danh sách lần mua trống, có câu giải thích |

## E. Chọn nhanh, điền nhanh (plan 3.5)

| # | Bấm gì | Phải thấy gì |
|---|---|---|
| E1 | Lọc *Cái*, bấm **Chọn nhanh các mã một đơn vị** | Máy tick dòng ở **mọi trang**, tối đa 500; có câu dạng *500 trong N mã* (hoặc *N trong N* khi ít hơn 500). Dòng có cảnh báo đóng gói không bị tick |
| E2 | Bỏ tick hết | Không còn dòng nào tick |
| E3 | Lọc *Chưa mua lần nào*, tick 2 dòng, ô **Điền cho các dòng đã tick** chọn *Cái*, bấm Áp dụng | Hai ô *Đơn vị chọn* thành Cái; **chưa** ghi gì (dòng đếm không đổi, tải lại trang thì mất) |
| E4 | Tick 1 dòng có ô chọn trống, bấm **Ghi đơn vị** | Báo *1 mã chưa chọn đơn vị*, không gửi (không có yêu cầu POST apply) |
| E5 | Ô *Đơn vị chọn* của một dòng: bấm vào, gõ vài chữ | Ô gõ tìm trong danh mục đơn vị, chọn được |

## F. Ghi thử (plan 3.5, 6) — mã thật trên dev, chỉ 2 đến 3 mã

Chọn 2 đến 3 mã kiểu *Một đơn vị*, gợi ý *Cái*, tên rõ là hàng đếm cái. Ghi lại mã nào, đơn vị nào.

| # | Bấm gì | Phải thấy gì |
|---|---|---|
| F1 | Tick 2 đến 3 mã đó, bấm **Ghi đơn vị** | Hộp xác nhận ghi *Ghi đơn vị cho N mã. Sau khi ghi, đổi đơn vị của mã đã có tồn kho sẽ bị chặn. Ghi?* |
| F2 | Bấm Ghi | Câu *Đã ghi N mã*; các dòng đó biến khỏi bảng; dòng đếm giảm đúng N |
| F3 | Kho › Chi tiết một mã, gõ một mã vừa ghi | Trang mở, đơn vị tồn là đơn vị vừa ghi |
| F4 | Màn Sản phẩm, mở mã đó (chỉ xem, không sửa) | Ô đơn vị tính là đơn vị vừa ghi; nhật ký có dòng *Ghi đơn vị tồn … từ màn gợi ý* |

## G. Lỗi chung

| # | Bấm gì | Phải thấy gì |
|---|---|---|
| G1 | Suốt quá trình | Không có API trả 4xx/5xx ngoài các ca chủ ý; console không có lỗi đỏ |
| G2 | Gõ thẳng `/inventory/unit-suggestions?kind=xyz` | Không màn trắng; bảng về *Tất cả* hoặc báo lỗi dễ hiểu |

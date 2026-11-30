# CÂU HỎI CẦN PHÒNG SẢN XUẤT CHỐT

| | |
|---|---|
| Bản | 0.2 |
| Ngày | 30/11/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Chủ dự án đọc và xác nhận trước khi gửi phòng Sản xuất |
| CR liên quan | — |

Thư mục này giữ các câu hỏi gửi phòng Sản xuất, **mỗi tệp một phần để gửi từng đợt**. Bản 0.1 (26/11/2026) là một danh sách phẳng 71 câu; bản này giữ đủ nội dung nhưng chia theo khu vực và đánh trọng tâm: hỏi trước những chỗ quyết định cấu trúc dữ liệu (sai là phải làm lại), phần quy tắc thì đưa sẵn phương án để chỉ cần gật hoặc sửa.

## Các tệp

| Tệp | Nội dung | Số câu | Đợt gửi |
|---|---|---|---|
| [`01-san-pham-hien-trang.md`](01-san-pham-hien-trang.md) | Sản phẩm: một sản phẩm gồm những dữ liệu gì, nằm ở sheet nào, ai làm gì theo thứ tự nào | 19 | Đợt 1, gửi đầu tiên |
| [`02-san-pham-cau-truc-va-quyen-han.md`](02-san-pham-cau-truc-va-quyen-han.md) | Sản phẩm: bảy câu chọn A / B quyết định cấu trúc dữ liệu, bảng quyền hạn | 10 | Đợt 1, gửi cùng tệp 01 |
| [`03-san-pham-quy-tac-va-du-lieu.md`](03-san-pham-quy-tac-va-du-lieu.md) | Sản phẩm: quy tắc đặt mã, định mức, công thức (đã có phương án đề xuất) và dữ liệu cần trước khi chạy | 25 | Đợt 2 |
| [`11-kho-hien-trang-va-cau-truc.md`](11-kho-hien-trang-va-cau-truc.md) | Kho: ai quản tồn, hàng đi thế nào, chín câu chọn A / B quyết định cấu trúc | 15 | Đợt 3, sau khi phần Sản phẩm có trả lời |
| [`12-kho-quy-tac-va-du-lieu.md`](12-kho-quy-tac-va-du-lieu.md) | Kho: hao hụt, Min / MOQ, phí lưu kho, duyệt phiếu, chốt kỳ; số dư đầu kỳ, danh mục kho, mẫu biên bản | 20 | Đợt 4 |

Trước khi gửi: chủ dự án đọc từng tệp và xác nhận; câu nào đã tự trả lời được thì ghi luôn câu trả lời và bỏ khỏi bản gửi.

## Cách dùng

**Thứ tự gửi:** các tệp Sản phẩm gửi trước. Các tệp Kho gửi sau khi phần Sản phẩm có trả lời, vì kho đọc mã hàng và định mức từ
phần Sản phẩm.

**Có sáu loại câu, trả lời theo đúng kiểu ghi ở cột *Cách trả lời*:**

| Loại | Hỏi để làm gì | Cách trả lời | Khi nào cần |
|---|---|---|---|
| H — Hiện trạng dữ liệu | Xác nhận một sản phẩm gồm những dữ liệu gì, đang nằm ở tệp / sheet nào, ai nhập | Đúng / Sai, sai thì sửa ngay trên bảng | Trước khi thiết kế |
| T — Hiện trạng thao tác | Xác nhận ai làm gì theo thứ tự nào; cái nào là dữ liệu, cái nào là việc phải làm | Đúng / Sai / Thiếu bước nào | Trước khi thiết kế |
| S — Quyết định cấu trúc | Chốt chỗ không sửa rẻ được về sau | Chọn A hoặc B, kèm một ví dụ thật nếu câu có ghi | Trước khi thiết kế |
| Q — Quyền hạn | Ai tạo, sửa, duyệt, xem từng loại dữ liệu; ai xem được công thức và giá | Điền bảng vai trò × dữ liệu | Trước khi thiết kế |
| R — Quy tắc nghiệp vụ | Chốt cách tính, cách đặt tên, cách duyệt | Đồng ý phương án đề xuất, hoặc ghi cách đúng | Trước khi làm tính năng đó |
| D — Dữ liệu và vận hành | Nguồn nạp, số dư, mẫu in | Gửi tệp hoặc chỉ nguồn | Trước ngày chạy thật |

Trả lời câu nào thì ghi câu trả lời và ngày ngay dưới câu đó, rồi sửa tài liệu chức năng tương ứng
([`11`](../11-san-pham.md), [`12`](../12-kho.md)).

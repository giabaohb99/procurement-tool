# Soát câu báo Kho 25/12/2026 (bao-CR-810)

Đọc khoảng 430 câu báo người dùng thấy (lỗi 400, câu dòng chờ ĐMH và sổ kho, cảnh báo luật) ở `backend/app/modules/stock/` và
phần Kho của `goods_receipt/receiving_service.py`. Tiêu chí: chữ kỹ thuật; chỉ dẫn sai (nhất là làm theo thì số nhận bị cộng hai
lần); thiếu việc phải làm; câu tối nghĩa hoặc nói ngược với mã. Chủ dự án (qua A1) chọn nhóm làm ngay.

## Đã sửa

| Nhóm | Commit | Nội dung |
|---|---|---|
| A (1-4) | e993f70c1 | Thiếu quy cách trên đường đồng bộ ĐMH: bấm *Chọn quy cách* trên dòng chờ ở màn Nhận hàng của đơn (25/12, thay cho cách đưa số về rồi ghi lại, nay chỉ là đường dự phòng trong HDSD; Sửa số nhận không áp được vì phần chờ chưa có phiếu kho); Sửa số nhận không làm được thì hủy phiếu rồi ghi mới; Kho đã bật sổ thì bấm Sửa số nhận; phiếu theo ĐMH không sao chép thì sửa bằng Sửa số nhận |
| B (5-8) | f7165b23d | Thiếu đơn vị trong danh mục có việc phải làm; lệch đơn vị, số nhận không đủ, đơn / lần giao đã xóa, đơn chưa duyệt, đơn chưa có công ty nói ai làm gì; *Kho đã tắt sổ* tách ba ca; bỏ chữ *10 bước* |
| C (9-13) | commit kế (câu báo Kho nhóm C) | Bỏ tên lớp lỗi, mã loại nhập xuất, lệnh chạy seed / migration, tên trường; câu seri phiếu gửi nói đúng việc máy làm; *Không đủ tồn* nêu lô và chủ hàng |

## Để sau (A1 chốt ghi lại, chưa làm)

Số dòng theo mã ngày 25/12/2026.

| # | Chỗ | Câu | Vấn đề | Hướng sửa |
|---|---|---|---|---|
| 14a | `stock/rules.py:694` `SCRAP_ENTRY_ONLY` | Hàng vào kho Chờ hủy phải đi bằng phiếu hủy (Chuyển chờ hủy) | *phiếu hủy* trùng nghĩa phiếu đảo; nút thật là *Chuyển hủy* | Hàng vào ngăn Chờ hủy chỉ đi bằng phiếu chuyển loại Chuyển chờ hủy (nút Chuyển hủy ở bảng tồn) |
| 14b | `stock/rules.py:663` `SCRAP_EXIT_ONLY` | ... chỉ ra bằng phiếu xuất hủy kèm biên bản ... | biên bản chỉ là cảnh báo (luật 36); phiếu điều chỉnh cũng ra được; không nói cách gỡ khi chuyển nhầm | nêu Xuất hủy hoặc điều chỉnh; chuyển nhầm thì hủy phiếu chuyển hủy |
| 15a | `stock/posting_service.py:1117` | Phiếu hủy không hủy được ... | tối nghĩa | Đây là phiếu dùng để hủy phiếu khác nên không hủy tiếp được ... |
| 15b | `stock/doc_service.py:65` `missing_unit_message` | ... chọn đơn vị ở màn Sản phẩm | khác các câu đơn vị khác; thủ kho thường không sửa được mã | trỏ Kho › Mã chưa có đơn vị |
| 15c | `stock/doc_service.py:400`, `stock/posting_service.py:1122` | Phiếu do hệ thống sinh từ chứng từ khác ... đổi ở chứng từ gốc | không nêu chứng từ gốc | nêu số ĐMH `source_code` |
| 15d | `stock/approval_bridge.py:37-38` | Công tắc duyệt phiếu kho đang tắt / Không luồng duyệt nào khớp | không nói ai sửa | thêm *báo quản trị hệ thống ...* |
| 15e | `stock/rules.py:301` | Mã X không quản tồn (đã tắt ô *Hàng tồn kho* ...) | dấu `*` hiện nguyên trên màn; nhãn ô cần soát với màn Sản phẩm | bỏ dấu, dùng đúng nhãn |

Các mục soát thấy nhưng chưa chọn: `goods_receipt/receiving_service.py:634` và `:654` (chữ *gửi lên*, câu khó đọc),
`stock/rules.py:248` `NO_PRICE` (chưa bảo gõ đơn giá trước), `stock/posting_service.py:1082` và `rules.py:556` (người lập tự hủy /
xác nhận: thiếu *nhờ người khác*), `stock/posting_service.py:721` (ghi lùi ngày: câu mơ hồ).

# Phase 03: kiểm thử

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 14/12/2026 | NSU209 (giao qua A1 Điều phối) | Nháp, chờ rà cổng 2 | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Ký hiệu: (S) chạy SQLite trong bộ kiểm `test/backend`; (M) chạy MySQL qua `TestClient` hoặc script hai chế độ; (T) người dùng thử bằng
tay trên dev. Tệp bài kiểm: `test/backend/test_hop_dong_giay_phep_gia_cong_cr818.py` (+ tệp `_mysql` cho ca M).

## 1. Máy chủ

| # | Ca | Mong đợi | Loại |
|---|---|---|---|
| K01 | Migration lên, lùi, lên trên bản sao prod | Ba cột và bảng mới đủ; dòng hợp đồng cũ không đổi giá trị cột cũ; log ghi số hợp đồng đã tích sẵn | M |
| K02 | Tích sẵn `is_processing` | Chỉ hợp đồng `party_type = supplier` của nhà cung cấp `is_processor = 1`; chạy lại không đổi thêm | S, M |
| K03 | Tạo hợp đồng không gửi `is_processing`, bên ký là nơi gia công | Tự `true`; gửi rõ `false` thì giữ `false` | S |
| K04 | `renewal_note` 256 ký tự | 422 ở schema, không 500 | S |
| K05 | `expiry_state` mọi nhánh: không thời hạn, trống, còn xa, biên đúng N ngày, biên N+1 ngày, hôm nay, quá hạn, quá hạn đang gia hạn | Đúng số `LegalExpiryState`; bản Python và bản SQL cho cùng kết quả | S, M |
| K06 | Hợp đồng thường hết hạn sau 45 ngày | `expiry` vẫn *còn hạn* theo ngưỡng 30; không vào chuông; `processor_expiry` trống | S |
| K07 | Hợp đồng gia công hết hạn sau 45 ngày | `processor_expiry` *sắp hết hạn*, `days_left = 45`; có trong chuông | S |
| K08 | `end_date` sai dạng (`2026/12/01`, `abc`) | *Thiếu ngày*, không ném lỗi | S |
| K09 | Ô cấu hình trống, 0, `abc`, 5000 | Đọc ra 90, 90, 90, 3650 | S |
| K10 | Thêm giấy phép: thiếu loại, ngày hết hạn trước ngày cấp, năm 1800 | 422 với câu rõ | S |
| K11 | Gia hạn giấy | Giấy mới có `replaces_id`; giấy cũ `is_active = false`; một giao dịch; gia hạn lần hai trên giấy cũ bị từ chối | S, M |
| K12 | Hai người cùng gia hạn một giấy | Một thành công, một nhận câu *giấy đã được thay*, không có hai giấy thay cùng một giấy (unique `replaces_id`) | M |
| K13 | Xóa giấy đã thay hoặc đã bị thay | Chặn với câu báo; giấy lẻ xóa được, dây tệp bị xóa theo | S |
| K14 | Xóa nhà cung cấp còn giấy phép | Chặn, câu *đang có N giấy phép*, không 500 | S, M |
| K15 | Tệp giấy phép: người không có `supplier.read` tải theo id | 403 | S |
| K16 | Màn hạn gộp: người chỉ có `contract.read` phạm vi công ty A | Chỉ thấy hợp đồng công ty A, không thấy giấy phép | S |
| K17 | Màn hạn gộp: xếp theo ngày hết hạn, ô trống xuống cuối, khóa phụ `id`, phân trang không lặp dòng | Đúng | S |

## 2. Hàm kiểm `check_processor`

| # | Ca | Mong đợi |
|---|---|---|
| C01 | Nơi gia công có một hợp đồng còn 200 ngày, hai giấy còn hạn, không mã | `level = ok`, không dòng vàng / đỏ |
| C02 | Không có hợp đồng gia công | Một dòng vàng `contract_missing` |
| C03 | Hai hợp đồng: một hết hạn, một còn 30 ngày | Lấy hợp đồng còn 30 ngày: vàng `contract_expiring`, `days_left = 30` |
| C04 | Hợp đồng chỉ đứng tên công ty B, đơn của công ty A | Vàng `contract_other_company` |
| C05 | Hợp đồng chưa ký hoặc đã thanh lý | Không tính là hiệu lực: vàng `contract_missing`, câu có nhắc hợp đồng chưa ký |
| C06 | Hợp đồng hết hạn đang gia hạn | Vàng `contract_renewing` kèm ghi chú, không đỏ |
| C07 | Giấy phép hết hạn | Đỏ `license_expired` |
| C08 | Không có giấy phép nào | Dòng thông tin `license_none`, `level` tổng không lên vàng vì dòng này |
| C09 | Nhà cung cấp chưa có cờ nơi gia công | Dòng thông tin `supplier_not_processor` |
| C10 | Ba mã: một mã pháp lý hết hạn, một mã sắp hết, một mã đủ | Hai dòng `product_legal_*`, câu lấy từ `warning` của P3; mã đủ không ra dòng |
| C11 | Mã có hồ sơ giới hạn nơi làm, nơi này không nằm trong danh sách | Vàng `processor_not_allowed` |
| C12 | 201 mã | 422 |
| C13 | Số truy vấn với 1 mã và 200 mã | Bằng nhau (nhà cung cấp, hợp đồng, giấy phép, hai của pháp lý) |
| C14 | `on_date` trong quá khứ | Tính theo ngày đó cho cả ba phần |
| C15 | Mọi ca trên | Đường API trả 200, không có mã lỗi nào do cảnh báo |
| C16 | Người gọi chỉ có `supplier.read`, không có `contract.read` | Vẫn nhận dòng hợp đồng (mã, ngày, số ngày), không nhận nội dung khác của hợp đồng (quyết 8) |

## 3. Người dùng thử (T), trên dev, theo việc hằng ngày của phòng

Người thử: một người QLDL hoặc Điều phối của phòng Sản xuất. Ghi mọi chỗ vướng vào bảng cuối mục.

1. **Đánh dấu hợp đồng gia công.** Mở danh sách hợp đồng, bấm *Hợp đồng gia công*: thấy đúng các hợp đồng với nơi gia công; mở một
   hợp đồng chưa tích, tích, lưu; cột *Còn lại* hiện số ngày.
2. **Thêm giấy phép kèm tệp.** Mở một nơi gia công, tab *Hợp đồng và giấy phép*, thêm một giấy đủ điều kiện sản xuất kèm tệp quét;
   giấy hiện trong bảng với số ngày còn lại.
3. **Gia hạn.** Trên giấy vừa thêm bấm *Gia hạn*, nhập số giấy mới và ngày mới; bảng chỉ còn giấy mới, bật *Xem cả giấy đã thay* thì
   thấy giấy cũ và tệp cũ.
4. **Theo dõi hạn.** Mở *Hạn giấy tờ nơi gia công*: thấy cả hợp đồng và giấy sắp hết trong 90 ngày, bấm ô *Đã hết hạn* thì bảng lọc
   đúng; chuông có dòng tương ứng, bấm *Đánh dấu làm hết* thì dòng ẩn.

| Bước | Vướng ở đâu | Mức (chặn việc / khó chịu / góp ý) | Xử lý |
|---|---|---|---|
| | | | |

## 4. Không đổi hành vi Thu mua

| # | Ca | Mong đợi |
|---|---|---|
| T01 | Bài kiểm hợp đồng cũ (danh sách, lọc `expiry`, xóa, xóa hàng loạt, phạm vi) | Xanh, không sửa bài |
| T02 | Chuông với hợp đồng thường hết hạn trong 20 ngày | Giữ nguyên câu và key cũ |
| T03 | Công cụ MCP `contract_list_by_expiry`, `supplier_contracts`, `contract_count_by_status` | Kết quả y như trước trên cùng dữ liệu |
| T04 | Giao diện cũ `frontend/` mở màn hợp đồng | Không lỗi vì trường mới (chỉ thêm khóa vào JSON) |

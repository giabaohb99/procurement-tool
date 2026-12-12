# Rà mã sau lập trình P3 Pháp lý (duoc-CR-812), commit cb9ca6e17

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 11/12/2026 | agent rà độc lập (lưu bởi điều phối) | Hiệu lực | duoc-CR-812-san-pham-p3-phap-ly |

Kết luận: **Được gộp** (không có mục Chặn). Nên sửa N1 đến N4 trước khi P4 hoặc P7 dùng hàm kiểm và nạp `source_ref`.

Đã kiểm: migration `phaply812` chạy sạch trên bản sao `prod_snap` (so mô hình với DB lệch 0); script (M) đạt kể cả lỗi 1205 sau 61 giây,
CHECK, khóa ngoài, hai luồng, đối chứng tắt khóa; hàm kiểm đúng 13 tình huống của mục 6.8 trên MySQL; 159 bài P3 và 494 bài liên quan
xanh; ruff sạch; không chép giá trị thật vào commit.

## Nên sửa
- **N1** Chạy đua gắn tên với đổi tên làm chữ trên mã lệch vĩnh viễn: `product_link_service.py:26` đọc `db.get(LegalName)` thường,
  `update_name` khóa dòng tên bằng FOR UPDATE nhưng đường gắn không khóa. Sửa: `lock_row` dòng tên trước khi chép chữ ở `link_products`.
- **N2** Nhật ký thay đổi lưu nguyên văn `doc_no`, `party_name`, `note`, `document_url`, `source_ref` của bốn bảng pháp lý, không che
  theo quyền `legal_name` (`change_tracker.py:97-117`, `_table_field_denylist` đã che hợp đồng lao động). Sửa: thêm vào danh sách che.
- **N3** `source_ref: ""` lưu chuỗi rỗng, hồ sơ thứ hai đập ràng buộc unique với câu lỗi sai nghĩa (`schema_record.py:40`). Sửa: chuẩn
  hóa rỗng và toàn khoảng trắng về NULL.
- **N4** Câu cảnh báo lặp chữ "Giấy Giấy đăng ký, lưu hành" (`legal_check.py:72-77`).
- **N5** Bài `test_statuses_ts_matches_generator` kiểm lỏng, có thể bị bỏ qua trong container.
- **N6** Ca đo đổi tên 1.000 mã ghi trong kế hoạch chưa có trong script (M); đo qua API: 527 ms, dưới ngưỡng 1 giây.

## Gợi ý
- G1 `check_controller.py:21` coi `company_id` hoặc `processor_id` bằng 0 là giá trị thật: nên coi giá trị không dương là trống.
- G2 `check_product_legal` không kẹp `warn_days`: kẹp trong `today_and_warn_until`.
- G3 `delete_name` xóa dây chuyền hồ sơ, giấy, dây tệp mà nhật ký không ghi số liệu.
- G4 Quyết 13 không ghi lượt xem hay tải bản quét giấy, lệch chữ "mọi lượt xem phần nhạy cảm" ở mục 9: chốt lại một chỗ.
- G5 `product_artwork` và `product_certificate` không riêng tư: dặn Pháp lý không đưa bản quét giấy vào hai loại này.
- G6 Chạy đua xóa tên với gắn tên: 6 vòng không deadlock.
- Ngoài phạm vi: tệp 01 mục 4.8 còn tên mẫu `Mekongvil 5SC`, cần người quyết có coi là dữ liệu thật không.

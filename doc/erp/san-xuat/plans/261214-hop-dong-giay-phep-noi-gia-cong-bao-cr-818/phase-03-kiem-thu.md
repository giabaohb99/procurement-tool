# Phase 03: kiểm thử

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.3 | 14/12/2026 | NSU209 (giao qua A1 Điều phối) | Nháp, chờ rà cổng 2 vòng 2 | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Bản 0.3 (theo [báo cáo rà](reports/ra-ke-hoach.md)): bỏ K02 (không tích sẵn); K05 thêm dòng sai dạng; K19 thêm ca còn tham chiếu; K20
ba ca; K23, K24 thêm ca; thêm K26 đến K30 và C17 đến C22; C13 đổi thành *không tăng theo số mã*; C16 theo phạm vi; T03 ghi rõ.

Ký hiệu: (S) chạy SQLite trong bộ kiểm `test/backend`; (M) chạy MySQL qua `TestClient` hoặc script hai chế độ; (T) người dùng thử bằng
tay trên dev. Tệp bài kiểm: `test/backend/test_hop_dong_giay_phep_gia_cong_cr818.py` (+ tệp `_mysql` cho ca M).

**Mọi ca chạy bằng dữ liệu giả**: bài kiểm S và M dựng dữ liệu trong bài hoặc nạp tệp
`doc/erp/san-xuat/du-lieu/hop-dong-giay-phep-gia-cong-demo.json`; người thử T dùng bộ demo đã nạp lên dev. Không dùng hợp đồng hay giấy
phép thật của phòng. Ca K01 chỉ dùng bản sao cấu trúc và hợp đồng Thu mua sẵn có.

## 1. Máy chủ

| # | Ca | Mong đợi | Loại |
|---|---|---|---|
| K01 | Migration lên, lùi, lên trên bản sao prod | Ba cột và bảng mới đủ; mọi hợp đồng cũ `is_processing = 0`, cột cũ không đổi | M |
| K03 | Tạo hợp đồng không gửi `is_processing`, bên ký là nơi gia công | Tự `true`; gửi rõ `false` thì giữ `false` | S |
| K04 | `renewal_note` 256 ký tự; các cột chữ khác của giấy phép quá trần | 422 ở schema, không 500 | S |
| K05 | `compute_expiry_state` mọi nhánh: không thời hạn, trống, còn xa, biên đúng N ngày, biên N+1, hôm nay, quá hạn, quá hạn đang gia hạn; hợp đồng `end_date` sai dạng (`2026/12/01`, `abc`, `2026-1-5`) | Đúng số `LegalExpiryState`; bản Python và bản SQL cùng kết quả kể cả dòng sai dạng (*thiếu ngày*) | S, M |
| K06 | Hợp đồng thường hết hạn sau 45 ngày | `expiry` vẫn *còn hạn* theo 30; không vào chuông; `processor_expiry` trống | S |
| K07 | Hợp đồng gia công hết hạn sau 45 ngày | `processor_expiry` *sắp hết hạn*, `days_left = 45`; có trong chuông | S |
| K08 | Lọc `expiry=expiring` **không** gửi `is_processing`, có một hợp đồng gia công còn 45 ngày và một hợp đồng thường còn 45 ngày | Chỉ hợp đồng gia công ra; xếp cột *Hiệu lực* đặt hợp đồng gia công 45 ngày cùng nhóm *sắp hết hạn* (N1) | S |
| K09 | Ô cấu hình trống, 0, `abc`, 5000 | Đọc ra 90, 90, 90, 3650 | S |
| K10 | Thêm giấy phép: thiếu loại, ngày hết hạn trước ngày cấp, năm 1800, loại *Khác* thiếu tên | 422 với câu rõ | S |
| K11 | Gia hạn giấy | Giấy mới có `replaces_id`; giấy cũ ngưng; một giao dịch; gia hạn lần hai trên giấy cũ bị từ chối | S, M |
| K12 | Hai người cùng gia hạn một giấy | Một thành công, một nhận *giấy đã được thay*; không có hai giấy thay cùng một giấy | M |
| K13 | Xóa giấy đã thay hoặc đã bị thay | Chặn với câu báo; giấy lẻ xóa được, dây tệp bị xóa theo | S |
| K14 | Xóa nhà cung cấp còn giấy phép | Chặn, câu *đang có N giấy phép*, không 500 | S, M |
| K15 | Tệp giấy phép: người không có `supplier_license.read` tải theo id | 403 | S |
| K16 | Màn hạn gộp: người chỉ có `contract.read` phạm vi công ty A | Chỉ thấy hợp đồng công ty A, không thấy giấy phép | S |
| K17 | Màn hạn gộp: xếp theo ngày hết hạn, ô trống cuối, khóa phụ `id`, phân trang không lặp | Đúng | S |
| K18 | Script demo `--apply` trên SQLite với tệp JSON | Mỗi ca ở phase-01 mục 9.2 ra đúng nhãn và số ngày theo ngày chạy; chạy lại không thêm dòng; ô cấu hình khác 90 thì in cảnh báo | S |
| K19 | Script demo `--remove`; thêm ca một nhà cung cấp demo đã có khảo sát trỏ tới | Còn 0 dòng `DEMO` ở ba bảng trừ nhà cung cấp còn tham chiếu: bỏ qua và in tên, không lỗi khóa ngoài; dòng không phải demo giữ nguyên | S |
| K20 | Script demo, ba ca: `APP_ENV = prod`; `APP_ENV` rỗng và `DEV_MODE` tắt; `--db` không khớp `DB_NAME` hoặc là tên DB prod. Mỗi ca chạy cả `--apply` và `--remove` | Cả sáu lần từ chối, thoát mã 2, không ghi gì | S |
| K21 | Nhập Excel giấy phép, chạy thử: mã nơi gia công lạ, ngày hết hạn trước ngày cấp, loại *Khác* thiếu tên, một dòng đúng | Ba dòng lỗi đúng số dòng, cột, lý do; không ghi gì vào bảng | S |
| K22 | Nhập Excel giấy phép, ghi thật rồi hoàn tác | Thêm đúng số dòng hợp lệ; hoàn tác xóa hết; giấy đã gắn tệp, đã gia hạn hoặc sửa sau lô thì hoàn tác bị từ chối cả lượt | S |
| K23 | Nhập Excel hợp đồng gia công: (a) mã mới; (b) mã trùng một hợp đồng Thu mua, ô tên và ngày trong tệp khác; (c) mã trùng hợp đồng công ty B, người nhập phạm vi công ty A; (d) mã trùng hai hợp đồng; (e) mã chỉ trùng hợp đồng đã xóa mềm; (f) mã mới đứng tên công ty B | (a) tạo; (b) chỉ đổi ba cột mới, tên và ngày giữ nguyên, chạy thử ghi *chỉ đánh dấu gia công*; (c), (d), (f) lỗi dòng; (e) coi là mã mới | S |
| K24 | Hoàn tác lô hợp đồng: (a) không ai sửa; (b) Thu mua sửa ngày hết hạn sau lô; (c) dòng tạo mới đã ký sau lô; (d) dòng tạo mới có tệp đính kèm | (a) ba cột trả về cũ, dòng mới xóa mềm; (b), (c), (d) từ chối cả lượt với câu rõ | S |
| K25 | Tệp mẫu hai đối tượng | Tải được, đúng tên sheet và cột như phase-01 mục 9.1, có ô chọn loại giấy; đối tượng 7 không có cột *Hành động* | S |
| K26 | Gác quyền nhập: (a) có `import` thiếu `supplier_license.create` (đối tượng 8); (b) có `import` thiếu `contract.create` (7); (c) đủ quyền đối tượng thiếu `import`; (d) hoàn tác thiếu `import.delete`; (e) có `import.read` thiếu quyền đối tượng: xem lô, nhật ký, tải tệp gốc; (f) danh sách lô | (a) đến (e) 403; (f) không có lô của đối tượng không được xem | S |
| K27 | Bước gác `view` của khung không làm đổi đối tượng cũ | Bài kiểm nhập Nhân sự, định mức bao bì, danh mục cũ xanh nguyên | S |
| K28 | Đường đánh dấu: người có `supplier_license.write` không có `contract.write` gọi `PATCH /api/contracts/{cid}/processing-flags` gửi kèm `name` | Chỉ ba cột mới đổi, `name` bị bỏ qua; hợp đồng ngoài phạm vi đọc thì 404 | S |
| K29 | `POST /api/suppliers/{sid}/processing-contracts/mark` | Đánh dấu đúng các hợp đồng chưa tích, trong phạm vi đọc, chưa xóa mềm; trả số đã đánh dấu; gọi lại trả 0 | S |
| K30 | Khóa quyền `supplier_license` | Bài kiểm canh bảy sổ xanh; vai trò mẫu `stock_coordinator`, `stock_manager` có đúng quyền ở phase-01 mục 7 | S |

## 2. Hàm kiểm `check_processor`

| # | Ca | Mong đợi |
|---|---|---|
| C01 | Một hợp đồng còn 200 ngày, hai giấy còn hạn, không mã | `level = ok` |
| C02 | Không có hợp đồng gia công | Vàng `contract_missing` |
| C03 | Hai hợp đồng: một hết hạn, một còn 30 ngày | Lấy hợp đồng còn 30 ngày: vàng `contract_expiring`, `days_left = 30` |
| C04 | Hợp đồng chỉ đứng tên công ty B, đơn của công ty A | Vàng `contract_other_company` |
| C05 | Hợp đồng chưa ký, đã thanh lý, hoặc trạng thái `expired` | Không tính hiệu lực: vàng `contract_missing`, câu nhắc hợp đồng chưa ký / đã thanh lý |
| C06 | Hợp đồng hết hạn đang gia hạn | Vàng `contract_renewing` kèm ghi chú |
| C07 | Giấy phép hết hạn | Đỏ `license_expired` |
| C08 | Không có giấy phép nào | Thông tin `license_none` |
| C09 | Nhà cung cấp chưa có cờ nơi gia công | Thông tin `supplier_not_processor` |
| C10 | Người có `legal_name.read`, ba mã: một hết hạn, một sắp hết, một đủ | Hai dòng `product_legal_*`, câu lấy từ `warning` của P3 |
| C11 | Mã có hồ sơ giới hạn nơi làm, nơi này không có trong danh sách | Vàng `processor_not_allowed` |
| C12 | 201 mã | 422 |
| C13 | Số truy vấn với 1 mã và 200 mã | **Bằng nhau** và không quá trần ghi ở bài (không tăng theo số mã) |
| C14 | `on_date` trong quá khứ | Tính theo ngày đó cho cả ba phần |
| C15 | Mọi ca trên | Đường API trả 200 |
| C16 | Người gọi không có `contract.read`, hoặc có mà hợp đồng thuộc công ty ngoài phạm vi | Câu không kèm mã hợp đồng, `ref` trống; vẫn có ngày và số ngày |
| C17 | Người chỉ có `supplier.read` (vai trò kho), mã có pháp lý hết hạn | Dòng `product_legal_*` chỉ có nhãn và câu chung, không số giấy, không số hồ sơ, `ref` trống |
| C18 | Người không có `bom.read` lẫn `legal_name.read` | Không có dòng `processor_not_allowed`; có một dòng thông tin `legal_hidden` |
| C19 | Gửi mã ngoài phạm vi `product` của người gọi | Mã đó bị bỏ, không ra dòng nào |
| C20 | Mã có hồ sơ chỉ giới hạn nơi khác (bị loại vì chiều nơi gia công) | **Một** dòng `processor_not_allowed`, không có thêm dòng nhãn 8 cho cùng mã |
| C21 | Hợp đồng duy nhất có `company_id = 0` | Thông tin `contract_company_unknown`, không ra `contract_other_company` |
| C22 | Đường kiểm với nhà cung cấp không tồn tại | 404 |

## 3. Người dùng thử (T), trên dev, theo việc hằng ngày của phòng

Người thử: một người QLDL hoặc Điều phối của phòng Sản xuất, đăng nhập bằng tài khoản **vai trò mẫu Sản xuất** (không dùng quản trị),
trên bộ dữ liệu giả (`DEMOGC...`). Tệp quét dùng một PDF trắng. Ghi mọi chỗ vướng vào bảng cuối mục.

1. **Đánh dấu hợp đồng gia công.** Nhờ quản trị tích *Nơi gia công* cho nơi demo chưa bật; mở tab *Hợp đồng* của nơi đó, thấy dòng *Có N
   hợp đồng chưa đánh dấu*, bấm *Đánh dấu cả N*; mở danh sách hợp đồng, bấm chip *Gia công*: cột *Còn lại* hiện số ngày.
2. **Thêm giấy phép kèm tệp.** Mở nơi gia công demo chưa có giấy, tab *Giấy phép*, thêm một giấy (số bịa) kèm tệp.
3. **Gia hạn.** Bấm dòng giấy demo đã hết hạn, trong *Chi tiết giấy phép* bấm *Gia hạn*, nhập số và ngày mới; bật *Xem cả giấy đã thay*
   thì thấy giấy cũ. Với một giấy khác bấm *Đánh dấu đang gia hạn*, ghi chú: nhãn thành *Hết hạn, đang gia hạn*.
4. **Theo dõi hạn.** Mở *Hạn giấy tờ nơi gia công*: bấm ô *Đã hết hạn* thì bảng lọc đúng; bấm dòng giấy phép thì mở thẳng chi tiết giấy;
   chuông có dòng tương ứng.
5. **Tự nhập Excel.** (Quản trị gán `import` trước.) Bấm *Nhập Excel giấy phép*, tải mẫu, điền ba dòng cho nơi demo (cố ý một dòng sai
   ngày), chạy thử: thấy dòng lỗi; sửa, ghi thật; mở trang lô bấm *Hoàn tác*: các giấy vừa nhập biến mất.

| Bước | Vướng ở đâu | Mức (chặn việc / khó chịu / góp ý) | Xử lý |
|---|---|---|---|
| | | | |

## 4. Không đổi hành vi Thu mua

| # | Ca | Mong đợi |
|---|---|---|
| T01 | Bài kiểm hợp đồng cũ (danh sách, lọc `expiry`, xếp *Hiệu lực*, xóa, xóa hàng loạt, phạm vi) trên dữ liệu không có hợp đồng gia công | Xanh, không sửa bài |
| T02 | Chuông với hợp đồng thường hết hạn trong 20 ngày | Giữ nguyên câu và key cũ |
| T03 | Công cụ MCP `contract_list_by_expiry`, `supplier_contracts`, `contract_count_by_status` | Kết quả y như trước: các công cụ chọn trường tường minh nên cột mới không lọt ra. Hợp đồng không có đường xuất Excel ở máy chủ, không cần ca |
| T04 | Giao diện cũ `frontend/` mở màn hợp đồng | Không lỗi vì trường mới (chỉ thêm khóa vào JSON) |
| T05 | Thẻ Tổng quan *Hợp đồng sắp hết hạn* | Vẫn đếm theo 30 ngày |

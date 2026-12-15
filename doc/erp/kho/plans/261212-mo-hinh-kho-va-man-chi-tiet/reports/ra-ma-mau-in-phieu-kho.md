# Rà độc lập phần in phiếu kho (bao-CR-810 phase-02 mục 13)

Ngày rà: 15/12/2026. Người rà chỉ đọc mã, không sửa, không commit.

Thước đo: `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/phase-02-chuyen-hai-buoc-va-mau-in.md` mục 13 (13.2 đến 13.9) và
`mockup-mau-in-phieu-kho.html`.

Mã đã đọc: `backend/app/modules/stock/print_service.py`, `print_signature_cells.py`, `controller.py` (đường `GET /docs/{id}/print`,
`_load`, `_can_see_value`), `scope_guard.py`, `schema.py` (`StockDocPrintOut` và các khối con), `posting_service.py` (cách lưu
`amount`); giao diện `frontend-v2/src/modules/inventory/components/print/*`, `pages/stock-doc-print-page.tsx`,
`shared/print/print-signature-box.tsx`, `shared/utils/format-date.ts`, nút *In phiếu* ở `stock-doc-detail-page.tsx`.

## Cách kiểm

- Bài kiểm có sẵn: backend `test_mau_in_phieu_kho_cr810.py` 11/11 xanh; giao diện `components/print` + `stock-doc-print-page.test.tsx`
  34/34 xanh.
- Bài dò riêng (không nằm trong repo): `D:/tmp/ra_in_810/probe/test_probe_in.py`, `test_probe_huy.py`, chép vào `api:/tmp/probe_in/`,
  dựng trên `conftest` của `test/backend` (SQLite trong bộ nhớ, không đụng DB thật). Kết quả thô: `D:/tmp/ra_in_810/probe/out1.txt`.
- Lý do bài kiểm có sẵn không bắt được các lỗi dưới: giao diện thử bằng `stock-print-fixture.ts`, mà fixture điền tay những ô máy chủ
  thật để trống hoặc ghi khác (`to_label`, `date_line`, `sale_amount`); máy chủ thì không có bài nào đọc lại ô *Nhập tại kho*, *Thành
  tiền bán*, dấu tiền của phiếu điều chỉnh.

## Trả lời bốn câu hỏi

1. **Hợp đồng dữ liệu.** Tên khóa, kiểu, null khớp đúng giữa `schema.StockDocPrintOut` và `stock-print-types.ts` (đã soi từng
   trường: `templates`, `sheets[]`, `signature_cells[]`, `copy_kind`, `footer_line`, `value_toggle`, ô tiền; số `Decimal` ra chuỗi,
   kiểu `Num` nhận được; `signed_at` là chuỗi ISO giờ UTC không đuôi múi giờ, `toDate` tự gắn `Z`, container chạy UTC nên giờ in
   đúng). Lệch nằm ở **giá trị**, không ở tên khóa: C1, C2, N1 (dưới).
2. **Quyền và lộ tiền.** Không thấy đường lộ. Người thiếu `stock_value.read` (hoặc có nhưng ngoài công ty của phiếu) nhận mọi ô
   `unit_cost`, `amount`, `sale_price`, `sale_amount` là null, `total_amount` null, cột tiền bị bỏ khỏi `columns`, kể cả khi gửi
   `show_value=true` và kể cả tờ nhập của bộ hai tờ (thành tiền theo số nhận tính xong mới bị xóa ở `_finish_sheet`). Tiền bằng chữ
   tính ở giao diện từ `total_amount` nên cũng không có. `expense_amount` không bao giờ ra. Phạm vi: `_load(..., "print")` tra
   trước khi kiểm mẫu; người ngoài phạm vi nhận 404 (đã dò: thủ kho kho khác gọi phiếu gửi ra 404; thủ kho kho đi và kho đến đều in
   được phiếu gửi). Trang in gác `stock_doc.print` ở `print-route-access.ts`.
3. **Đúng nghiệp vụ mục 13.** Mẫu mở sẵn và danh sách đổi được đúng bảng 13.2; ô ký đúng bảng 13.5, 13.6, 13.7 (năm ô bộ hai tờ cùng
   thứ tự hai tờ, thủ kho là người bấm, *Người lập* không giờ, phiên duyệt mới nhất, phiên rút thì trống); bản đi đường / bản lưu
   đúng 13.6; phiếu nháp có chữ *NHÁP*, dòng *(nháp)*, cột thực trống. Chỗ sai: phiếu nhập mất *Nhập tại kho* (C1), mẫu 5 mất thành
   tiền bán (C2), tiền âm (C3), phiếu đã hủy in như phiếu sống (N2), tờ nhập của phiếu gửi nháp có số thực (N3).
4. **Lỗi ở trường hợp thường gặp:** C1, C2, C3, N1, N2, N4. Ca hiếm ghi riêng ở mục cuối.

## Phát hiện

### C1. Mẫu 2 (mọi phiếu nhập): dòng *Nhập tại kho* luôn trống

- Mức: C
- Chỗ: `backend/app/modules/stock/print_service.py:439-443` (`to_id = doc.to_warehouse_id` cho mọi phiếu không phải phiếu gửi),
  `:458` (`ctx["to_label"]`), `:482`; `frontend-v2/src/modules/inventory/components/print/apply-stock-print-mode.ts:224,264`
  (`Nhập tại kho` đọc `sheet.to_label || data.to_label`).
- Mô tả: phiếu nhập lưu kho ở `warehouse_id`, `to_warehouse_id` để trống (chỉ phiếu chuyển dùng). Máy chủ đặt kho nhập vào
  `from_label`, còn `to_label` và `sheet.to_label` rỗng, nên tờ *Phiếu đề nghị nhập kho* in *Nhập tại kho:* trống ở **mọi** phiếu
  nhập (nhập mua theo ĐMH, nhập khác, nhập tồn ban đầu). Fixture giao diện điền `to_label: 'AGRI'` nên bài kiểm giao diện xanh.
- Tái hiện: bài dò `test_phieu_nhap_mau2`: phiếu `NHAP_KHAC` đã xác nhận ở NM1, `GET /print` ra `template 2`,
  `from_label "Nhà máy thử › Nguyên liệu"`, `to_label ""`, `sheets[0].to_label ""`.
- Sửa gợi ý: phiếu nhập lấy `to_id = doc.warehouse_id` (hoặc giao diện mẫu 2 đọc `from_label`); thêm một khẳng định vào bài kiểm
  backend.

### C2. Mẫu 5 (xuất bán nội bộ): cột *Thành tiền bán* và dòng *Tổng cộng* luôn trống

- Mức: C
- Chỗ: `print_service.py:196` (chép thẳng `ln.sale_amount`), `:220-222` (`total_amount` theo `sale_amount`).
- Mô tả: không chỗ nào ở máy chủ tính `sale_amount` (grep `backend/app` không có phép gán nào); ô này chỉ đọc ở hộp dòng
  (`stock-doc-line-dialog.tsx:42`), màn chi tiết tự tính `qty × sale_price` khi trống (`stock-doc-line-fields.tsx:441`). Bản in thì
  không tính, nên người có quyền xem giá in mẫu 5 vẫn thấy *Thành tiền bán* trống, tổng trống, trong khi đây là mẫu mở sẵn của mọi
  phiếu `XUAT_BAN_NB` / `XUAT_BAN_GC`.
- Tái hiện: bài dò `test_ban_noi_bo_va_nhap_ma_nhap`: phiếu bán nội bộ `qty 1, sale_price 50` đã xác nhận, quản lý có
  `stock_value.read` in: `sale_price "50.0000"`, `sale_amount null`, `total_amount null`.
- Sửa gợi ý: `_line` lấy `sale_amount` khi có, không thì `qty × sale_price` (làm tròn 2 số), giống màn chi tiết.

### C3. Mẫu 8 phiếu điều chỉnh: thành tiền dòng giảm in số dương, tổng tiền và tiền bằng chữ sai dấu

- Mức: C
- Chỗ: `print_service.py:196` (`amount` chép thẳng), `:221-222` (cộng thẳng); nguồn dữ liệu `posting_service.py:712-716` lưu
  `amount = abs(...)` cho dòng có đổi số lượng, còn dòng chỉ đổi giá trị (`:701-708`) giữ đúng dấu; giao diện
  `stock-print-sheet.tsx:52-57` có nhánh *Âm ...* nhưng không bao giờ tới.
- Mô tả: phiếu điều chỉnh in *Số lượng (có dấu)* đúng (-3) nhưng *Thành tiền* +30. Phiếu kiểm kê có cả dòng tăng và dòng giảm thì
  tổng tiền là tổng trị tuyệt đối (ví dụ +2 x 10 và -3 x 10 in tổng 50 thay vì -10), dòng bằng chữ đọc *Năm mươi đồng chẵn*. Phiếu
  có cả dòng chỉ đổi giá trị (dấu thật) cộng lẫn với dòng trị tuyệt đối nên tổng vô nghĩa. Người thấy số này là kế toán.
- Tái hiện: bài dò `test_dieu_chinh_am`: phiếu `DC_KHAC` một dòng `qty -3, unit_cost 10` đã xác nhận, in ra dòng
  `qty "-3.000", amount "30.00"`, `total_qty "-3.000"`, `total_amount "30.00"`.
- Sửa gợi ý: ở bản in phiếu điều chỉnh (không phải dòng chỉ đổi giá trị), lấy dấu tiền theo dấu `qty`. Cùng chỗ nên xét luôn phiếu
  hủy (N5).

### N1. Dòng ngày đầu tờ thiếu chữ *Ngày* / *Ngày nhận*

- Mức: N
- Chỗ: máy chủ `print_service.py:458` (`date_line = "15/12/2026"`), `:351` (tờ nhập đã nhận: `"16/12/2026"`, chưa nhận:
  `"Ngày nhận: ..../..../........"`); giao diện `apply-stock-print-mode.ts:182-184` in nguyên `sheet.date_line`, chỉ thêm *Ngày* khi
  chuỗi rỗng; fixture `stock-print-fixture.ts:65` để rỗng, `:149` ghi `"Ngày nhận 16/12/2026"`.
- Mô tả: máy chủ thật luôn gửi `date_line` không nhãn, nên mọi tờ in đầu trang chỉ có *15/12/2026*; tờ nhập của bộ hai tờ không
  phân biệt ngày nhận với ngày xuất. Bản phác ghi *Ngày 15/12/2026*, *Ngày nhận 16/12/2026*. Bài kiểm giao diện xanh vì fixture
  ghi khác máy chủ.
- Tái hiện: bài dò `test_thu_kho_in_bo_hai_to_khong_lo_tien`: sau khi nhận, `date_lines = ["15/12/2026", "15/12/2026"]`.
- Sửa gợi ý: chốt một bên gắn nhãn (máy chủ gửi `Ngày ...` / `Ngày nhận ...` hoặc giao diện gắn theo `sheet.key`), sửa fixture theo
  đúng dữ liệu máy chủ.

### N2. Phiếu đã hủy in như phiếu còn hiệu lực; phiếu gửi đã hủy in thành *Bản đi đường*

- Mức: N
- Chỗ: `schema.py:324` (`PrintDocOut` không có trường trạng thái hủy), `print_service.py:325-326` (`copy_kind` chỉ xét nháp và có
  phiếu nhận), `stock-doc-detail-page.tsx:282` (nút *In phiếu* hiện cả với phiếu đã hủy).
- Mô tả: mục 13.4 chỉ nói phiếu nháp; phiếu `status = 3` in ra đầy đủ chữ ký, không dấu *ĐÃ HỦY*, nên tờ giấy của phiếu đã hủy trông
  như chứng từ thật. Phiếu gửi đã hủy (chưa nhận) còn mang dòng chân *Bản đi đường, in lúc xuất kho...* ở cả hai tờ. Thiết kế chưa
  nói phiếu đã hủy in thế nào; cần chủ dự án / A1 chốt (gợi ý: thêm `is_cancelled`, chữ *ĐÃ HỦY* như chữ *NHÁP*, bỏ dòng bản đi
  đường).
- Tái hiện: bài dò `test_huy_phieu`: phiếu xuất đã hủy in `template 1`, `doc` không có dấu hủy; phiếu gửi đã hủy in
  `copy_kind 2`, `footer_line` là câu bản đi đường ở cả hai tờ.

### N3. Phiếu gửi nháp: tờ nhập in số *SL thực xuất* trong khi tờ xuất để trống

- Mức: N
- Chỗ: `print_service.py:267` (`_line(..., draft=False)` trong `_receipt_lines_from_send`).
- Mô tả: mục 13.4 *Phiếu nháp: cột thực để trống cho viết tay*. Tờ 1 làm đúng (`qty null`), tờ 2 cùng cột *SL thực xuất* lại in số
  nháp, hai tờ của cùng một bộ lệch nhau.
- Tái hiện: bài dò `test_ban_noi_bo_va_nhap_ma_nhap` phần phiếu gửi nháp: `issue_qty null`, `receipt_qty "2.000"`.
- Sửa gợi ý: truyền `draft=_is_draft(send)`.

### N4. Đổi chế độ in làm công tắc *In giá* quay về mặc định

- Mức: N
- Chỗ: `frontend-v2/src/modules/inventory/pages/stock-doc-print-page.tsx:53` (lựa chọn giá gắn với `templateParam`), `:98` (mọi lần
  chọn trong ô *Mẫu in* đều ghi `template` vào URL).
- Mô tả: mở trang từ nút *In phiếu* (URL chưa có `template`), bật *In giá*, rồi chọn *Mẫu thường không chữ ký* của **cùng** mẫu: URL
  có `template=6`, khác `null` đã lưu, nên giá tắt lại (bộ hai tờ mặc định tắt). Người in phải bật lại sau mỗi lần đổi chế độ.
- Tái hiện: trên trang in phiếu gửi đã xác nhận, người có quyền xem giá bật *In giá*, đổi chế độ trong ô *Mẫu in*; cột giá biến mất.
- Sửa gợi ý: so theo `data.template` (mẫu đang in) thay cho tham số URL, hoặc chỉ ghi `template` khi mẫu đổi thật.

### N5. Phiếu hủy in bằng mẫu 8 không mang dấu

- Mức: N
- Chỗ: `print_service.py:193-196`.
- Mô tả: mục 13.7 mẫu 8 ghi *Số lượng (có dấu)*. Phiếu hủy lưu `qty` dương (model: luôn dương trừ phiếu điều chỉnh), nên phiếu hủy
  của một phiếu nhập in +5 (thực tế trừ tồn); tiền cũng dương. Cùng gốc với C3.
- Tái hiện: bài dò `test_probe_huy.py`: hủy phiếu xuất 2 cái, phiếu hủy in `PHIẾU HỦY`, `qty "2.000"`, `amount "20.00"`; với
  phiếu hủy của phiếu nhập dấu sẽ ngược chiều tồn.

### N6. Dòng tiền bằng chữ in cả ở mẫu mà mục 13.7 không có

- Mức: N (nhỏ)
- Chỗ: `apply-stock-print-mode.ts:357-360`.
- Mô tả: mục 13.7 chỉ ghi *bằng chữ* ở mẫu 1, 2, 6, 7; mẫu 3, 4, 8 chân là *Tổng cộng* (mẫu 3, 4 thêm số chứng từ gốc). Giao diện in
  dòng bằng chữ ở mọi mẫu có cột `amount`. Vô hại nhưng lệch sheet gốc; chốt lại cho khớp.

### N7. Mẫu 5: ô *Kho nhận* luôn trống

- Mức: N (nhỏ)
- Chỗ: `print_service.py:441-443` (phiếu xuất không có `to_warehouse_id`).
- Mô tả: mục 13.7 cho trống khi chưa có phiếu *nhập mua nội bộ* trỏ về, nhưng mã chưa tra phiếu đó bao giờ. Ghi lại để không ai
  tưởng đã làm.

## Ca hiếm (đánh dấu H)

- **H1.** Phiếu có `company_id` 0 hoặc trống (bẫy *Dego Organic company_id=0* ở thu mua): `print_service.py:469` coi 0 là không có,
  đầu trang ra tên, địa chỉ rỗng.
- **H2.** Chuyến chỉ có phiếu hao hụt, không phiếu nhận nào (mất hết dọc đường): `print_service.py:325` vẫn chọn *bản đi đường*,
  ngày nhận để chấm, dù chuyến đã đóng.
- **H3.** Phiếu hao hụt in mẫu 4 lấy ô duyệt theo phiên của **phiếu gửi** (`print_service.py:363`, `send` khác None). Nếu phiếu hao
  hụt có phiên duyệt riêng thì ô *Giám đốc / TP/BP* in người duyệt chuyến, không phải người duyệt phiếu hao hụt. Cần A1 chốt
  phiên nào là đúng cho mẫu 4.
- **H4.** Phiếu nhận cũ lập tay không trỏ `ref_line_id`: `_receipt_lines_from_send` (`:259-263`) không ra *Kho con nhận* cho dòng
  đó (số nhận vẫn đúng nhờ `send_line_states` chia theo khóa).
- **H5.** Phiếu hao hụt in mẫu 1 / 8: *Xuất tại kho* là kho đi của phiếu gửi (`:439`), không phải kho con Đang vận chuyển mà phiếu
  thực xuất.
- **H6.** Tổng tiền âm nhỏ hơn 0,5 đồng: `amountInWords` in *Âm không đồng chẵn* (`stock-print-sheet.tsx:53-57`).

## Điểm đã kiểm và đúng

- Mẫu mở sẵn, mẫu đổi được, 400 cho mẫu không đổi được sau khi tra phạm vi, 404 ngoài phạm vi.
- Ba chế độ in (`applyCellsMode`, `buildInfoGroups`, `buildSheetColumns`): không chữ ký và mẫu thuế xóa tên, ảnh, giờ; mẫu thuế bỏ
  dòng người, ghi chú dòng, ghi chú lúc nhận, số phiếu con, dòng phụ chuyến, cột *Xử lý phần thiếu*, *Kho con nhận*; giữ *NHÁP* và
  bản đi đường.
- Bộ hai tờ: hai tờ, ngắt trang sau tờ 1, năm ô cùng thứ tự, cùng người hai kho vẫn hai ô, quản lý nhận thay in tên quản lý, tờ
  nhập từ phiếu nhận chỉ một tờ và có liên kết *In cả bộ của chuyến*.
- Cột *Thương hiệu* chỉ khi có dòng đổi; đầu trang không có thương hiệu, bỏ dòng *Mã số thuế* khi trống.
- Công tắc *In giá*: tắt mặc định với mẫu 6 và khi dính nơi gia công; người thiếu quyền không thấy công tắc.
- Ghi nhận nội bộ không có nút in.

## Kết luận

NHẬN KÈM SỬA: sửa C1, C2, C3 (đều là sửa vài dòng ở `print_service.py`, kèm khẳng định trong bài kiểm backend) và N1, N3 trước khi
lên dev; N2 cần A1 chốt cách in phiếu đã hủy.

## Quyết định của điều phối (15/12)

- C1 trùng lệch (b) Agent 5 đã báo; N1 đã sửa ở 39e2b79c1 (giao diện).
- N2: phiếu đã hủy in kèm dòng *ĐÃ HỦY* đầu tờ, không in *Bản đi đường*; máy chủ gửi cờ, giao diện hiện.
- H3: phiếu hao hụt lấy ô duyệt theo phiên của phiếu gửi (phiếu hao hụt không có phiên riêng), giữ như hiện tại.
- Mẫu 4 in khối Thông tin chung dạng dòng, chưa dạng bảng như sheet: giữ, ghi là điểm khác bản phác.
- Giao máy chủ (Agent 4): C1, C2, C3, N2 (cờ), N3, N5, N7, H1, H2, H4, H5. Giao giao diện (Agent 5): N2 (hiện), N4, N6, H6.

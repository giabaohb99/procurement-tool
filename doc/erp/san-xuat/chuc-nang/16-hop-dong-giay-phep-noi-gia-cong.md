# 16 — HỢP ĐỒNG VÀ GIẤY PHÉP NƠI GIA CÔNG

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| CR | bao-CR-818 (KH-5.1), cụm 2 màn hình và cụm 3 nhập Excel |
| Giao diện | ERP v2, phân hệ Sản xuất, nhóm Nhà cung cấp: *Nhà cung cấp*, *Hợp đồng*; nhóm Pháp lý: *Hạn giấy tờ nơi gia công* |
| Bài Help Center | Thẻ *Hướng dẫn sử dụng Hợp đồng và giấy phép nơi gia công*, 6 bài; script `backend/scripts/seed_help_hop_dong_giay_phep_gia_cong_cr818.py` (chưa chạy trên dev, chờ hai lượt rà mã đạt và chủ dự án cho phép) |
| Hợp đồng kỹ thuật | [`../tai-lieu-ky-thuat/api.md`](../tai-lieu-ky-thuat/api.md) mục *Hợp đồng và giấy phép nơi gia công* |
| Nguồn | Kế hoạch [`../plans/261214-hop-dong-giay-phep-noi-gia-cong-bao-cr-818/plan.md`](../plans/261214-hop-dong-giay-phep-noi-gia-cong-bao-cr-818/plan.md) bản 0.6, phase-02 mục 10 |

Nội dung ở đây và ở seed phải khớp nhau. Mỗi mục dưới đây ứng với một bài HDSD cùng tên.

Hệ thống chỉ **cảnh báo**, không chặn việc gì. Ngưỡng nhắc của hợp đồng gia công và giấy phép là 90 ngày (ô cấu hình
*Báo hợp đồng gia công và giấy phép nơi gia công sắp hết hạn trước (ngày)*, khóa `processor_expiry_warn_days`, 1 đến 3650);
hợp đồng thường vẫn 30 ngày.

## 1. Bật nơi gia công, ai được làm gì và giao quyền

- Ô **Nơi gia công** trên biểu mẫu nhà cung cấp (trường `is_processor`), người có quyền sửa nhà cung cấp bật hoặc tắt. Người
  phòng Sản xuất (có `supplier_license.write`, không có `supplier.write`) có nút **Đánh dấu là nơi gia công**, chỉ bật, không tắt.
- Vai trò:

| Việc | Vai trò |
|---|---|
| Xem, thêm, sửa, gia hạn giấy phép; ba nút riêng ở chi tiết hợp đồng | *Kho sản xuất — Điều phối kho* hoặc *Kho sản xuất — Quản lý sản xuất* (`supplier_license` đọc, tạo, sửa) |
| Xóa giấy phép, hoàn tác lô nhập giấy phép | *Kho sản xuất — Quản lý sản xuất* (`supplier_license.delete`) |
| Tạo hợp đồng | Hai vai Kho ở trên (`contract` đọc, tạo, phạm vi công ty) |
| Sửa nội dung hợp đồng mình lập | Vai Kho **cộng** *Sản xuất — Sửa hợp đồng mình lập* (`contract.write`, phạm vi `own`) |

- Vai *Sản xuất — Sửa hợp đồng mình lập* chỉ có tác dụng khi đi kèm một vai có quyền tạo hợp đồng; gán riêng vai Kho thì tạo được
  mà không sửa được, kể cả hợp đồng mình vừa lập (rà cụm 1 vòng 2, M5).
- Quản trị tạo hợp đồng trên giao diện cũ `thumua` mà không gửi ô gia công thì vẫn tự đặt theo cờ nơi gia công của bên ký (quản
  trị có `supplier_license.write`).
- Thiếu quyền thì không thấy nút nào; quản trị gán ở *Phân quyền tài khoản*.

## 2. Tạo, đánh dấu và gia hạn hợp đồng gia công

- Ô **Hợp đồng gia công** trên biểu mẫu: bên ký là nơi gia công thì công tắc tự bật sẵn (chỉ với người có `supplier_license.write`); tắt
  được.
- Chi tiết hợp đồng (duoc-CR-870): biểu mẫu chia ba nhóm *Thông tin hợp đồng*, *Các bên ký kết*, *Thời hạn và ký kết*; cột phải là thời
  hạn, đối tác, tệp đính kèm, lịch sử. Điện thoại có hai nút chuyển *Thông tin* và *Thời hạn, đối tác, tệp*.
- Người sửa được hợp đồng dùng công tắc **Hợp đồng gia công**, **Đang gia hạn** trên biểu mẫu, thẻ *Thời hạn* chỉ còn nút **Gia hạn hợp
  đồng**. Người không sửa được hợp đồng có đủ ba nút ở thẻ đó (đường `PATCH /api/contracts/{cid}/processing-flags`, chỉ đổi bốn trường gia công):
  **Đánh dấu hợp đồng gia công** / **Bỏ đánh dấu hợp đồng gia công**; **Đánh dấu đang gia hạn** / **Bỏ đánh dấu đang gia hạn**
  (chỉ khi có ngày hết hạn); **Gia hạn hợp đồng** (ngày mới bắt buộc, ghi chú; lưu thì tự bỏ cờ đang gia hạn). Biểu mẫu đang sửa dở
  thì các nút tắt.
- Tab **Hợp đồng** của nhà cung cấp có nút **Thêm hợp đồng** (`contract.create`, duoc-CR-884): mở trang tạo, điền sẵn đối tác, tên hợp đồng (*mã đối tác - loại*, tự đổi theo tới khi người dùng tự gõ), ngày ký hôm nay, công ty ký và loại khi hợp đồng cũ chỉ có một giá trị; quay lại đúng tab.
- Tab **Hợp đồng** của nơi gia công: dòng nhắc *Có N hợp đồng của nơi này chưa đánh dấu hợp đồng gia công* và nút **Đánh dấu cả N**
  (đếm bên ký là nhà cung cấp, mã khớp nguyên văn).
- Ô **Đang gia hạn** chỉ hiện ở hợp đồng gia công có ngày hết hạn.
- Danh sách: ô tìm dò số, tên hợp đồng, tên và mã đối tác; điện thoại là thẻ, ô *Tình trạng hạn* luôn hiện.
- Lọc nhanh: **Tình trạng hạn** (Còn hạn, Sắp hết hạn, Hết hạn, Đang gia hạn, Không có ngày hết hạn), **Công ty ký** (cần quyền
  đọc công ty), **Hợp đồng gia công**. *Hết hạn* ra cả hợp đồng gia công đang gia hạn.
- Quyết 18: gia hạn hợp đồng gia công thì sửa ngày hết hạn ở màn Hợp đồng (nút *Gia hạn hợp đồng*). Giấy *Hợp đồng với nơi gia
  công* trong hồ sơ pháp lý sản phẩm là bản nộp cơ quan, không dùng để nhắc hạn.

## 3. Thêm, gia hạn và ngưng giấy phép của nơi gia công

- Tab **Giấy phép** hiện khi nhà cung cấp là nơi gia công hoặc đã có giấy, và người xem có `supplier_license.read`.
- **Thêm giấy phép**: Loại giấy, Số giấy, Nơi cấp, Ngày cấp, Ngày hết hạn, Không thời hạn; loại *Khác* cần Tên giấy. Tệp quét
  đính kèm ở khung *Chi tiết giấy phép*.
- **Gia hạn**: tạo giấy mới nối giấy cũ; giấy cũ thành *đã thay*, không còn nhắc. *Xem cả giấy đã thay* để xem lịch sử.
- **Đánh dấu đang gia hạn**, **Sửa**, **Ngưng dùng** (lý do vào ghi chú; giấy ngưng không nhắc, không tính khi kiểm), **Xóa** (xóa
  hẳn giấy và tệp).
- Chuyển tệp ĐKKD, hồ sơ năng lực đang đính kèm chung ở nhà cung cấp: tải về, thêm giấy đúng loại, đính kèm lại ở chi tiết giấy,
  kiểm rồi mới xóa tệp chung (rà kế hoạch G13).

## 4. Màn Hạn giấy tờ nơi gia công

- Đường `GET /api/processor-documents/due`. Mặc định *Cần chú ý* (đã hết hạn, sắp hết hạn, thiếu ngày, đang gia hạn). Máy tính có
  bốn số đếm đầu màn bấm để lọc; điện thoại ghi số giấy ngay trong ô **Tình trạng**, mỗi giấy là một thẻ, các ô lọc khác nằm trong tờ
  *Bộ lọc* (duoc-CR-871).
- Loại giấy và công ty ký ghi ở dòng nhỏ dưới số giấy, không còn là cột riêng.
- Bộ lọc: **Loại** (chỉ có lựa chọn của phần người xem đọc được), **Nơi gia công** (cần `supplier.read`), **Công ty ký** (cần
  `company.read`), ô tìm, **Mốc nhắc** (mặc định theo cấu hình, hoặc 30, 60, 90, 180 ngày). Bộ lọc và trang giữ trên đường dẫn.
- Bấm dòng nào cũng mở khung chi tiết ngay tại màn; khung hợp đồng có nút **Mở trang hợp đồng** để sửa đủ các ô.
- Mỗi lúc chỉ bày một danh sách (duoc-CR-917). Người có `legal_name.read` thấy hai nút đầu màn, mỗi nút ghi số giấy cần chú ý:
  **Giấy của nơi gia công** và **Giấy pháp lý sản phẩm**. Hai danh sách cùng cách dùng: bốn số đếm, ô tìm, hàng lọc, phân trang.
  Đổi danh sách thì giữ ô **Nơi gia công** và **Mốc nhắc**, bỏ các bộ lọc còn lại. Đang xem danh sách nào ghi ở `view=legal` trên đường dẫn.
- Danh sách **Giấy pháp lý sản phẩm** bỏ giấy loại 7 (quyết 18), tính cả giấy thiếu ngày hết hạn; lọc thêm được theo **Loại giấy** và
  **Thương hiệu** (cần `product.read`). Bấm dòng mở khung chi tiết, có nút **Mở hồ sơ pháp lý**.
- Chuông nhắc cho người đọc được giấy tờ đó; bấm mở đúng hợp đồng hoặc giấy; hợp đồng gia công đã hủy không nhắc.

## 5. Nhập hợp đồng gia công và giấy phép từ Excel

- Nút **Nhập Excel hợp đồng gia công** (màn Hợp đồng, đối tượng 7) và **Nhập Excel giấy phép** (màn Hạn giấy tờ, đối tượng 8),
  dùng khung *Nhập dữ liệu* có sẵn: *Tải file mẫu*, *Chạy thử*, *Ghi thật*, *Hoàn tác*.
- Cột hợp đồng: Mã hợp đồng *, Tên hợp đồng *, Mã nơi gia công *, Công ty ký (mã) *, Loại hợp đồng, Ngày bắt đầu, Ngày hết hạn,
  Đã ký (1/0), Đang gia hạn (1/0), Ghi chú gia hạn, Ghi chú. Cột giấy phép: Mã nơi gia công *, Loại giấy *, Tên giấy, Số giấy *,
  Nơi cấp, Ngày cấp, Ngày hết hạn, Không thời hạn (1/0), Đang gia hạn (1/0), Ghi chú. Tối đa 2.000 dòng.
- Luật: mã hợp đồng mới thì tạo (cần quyền tạo, công ty trong phạm vi lập); mã đã có thì chỉ đổi bốn ô gia công (cần
  `supplier_license.write`, mã nơi gia công khớp bên ký); giấy trùng nơi, loại, số thì cập nhật; giấy mới cùng loại với giấy đang
  có thì tạo kèm cảnh báo nên dùng Gia hạn.
- Ngày hết hạn theo cùng luật với nút **Gia hạn hợp đồng**: không trước ngày bắt đầu; ghi ngày mới mà để trống **Đang gia hạn**
  thì hợp đồng thôi đang gia hạn (đã ký lại xong). **Đang gia hạn** = 1 cần có ngày hết hạn. Mỗi hợp đồng nhập vào có một dòng
  lịch sử *Nhập Excel lô #N*. Không đặt mã hợp đồng dạng `HD` + 5 số (trùng kiểu mã máy tự sinh).
- Quyền: đối tượng 7 tải lên và hoàn tác cần `contract.create` hoặc `supplier_license.write`, xem cần `contract.read`; đối tượng 8
  tải lên cần `supplier_license.create`, hoàn tác cần `supplier_license.delete`, xem cần `supplier_license.read`. Lô ngoài quyền
  xem không hiện ở danh sách.
- Hoàn tác bị chặn kèm lý do từng dòng khi: đã sửa sau lô, đổi trạng thái ký, đã gắn tệp, giấy đã được gia hạn bằng giấy mới.

## 6. Lỗi thường gặp và dành cho quản trị

| Hiện tượng | Nghĩa là | Làm gì |
|---|---|---|
| Không thấy tab Giấy phép | Chưa bật Nơi gia công hoặc thiếu `supplier_license.read` | Bật ô; gán vai Kho sản xuất |
| Tạo được mà không sửa được hợp đồng mình lập | Thiếu vai *Sản xuất — Sửa hợp đồng mình lập* | Gán thêm vai |
| Không thấy nút gia hạn ở chi tiết hợp đồng gia công | Thiếu `supplier_license.write` | Gán vai Kho sản xuất |
| Các nút ở thẻ Thời hạn bị mờ | Biểu mẫu đang sửa dở | Lưu hoặc bỏ sửa |
| *Ngoài phạm vi được phép* | Công ty ký ngoài phạm vi | Chọn đúng công ty |
| Không thấy ô Công ty ký, Nơi gia công ở bộ lọc | Thiếu quyền đọc công ty / nhà cung cấp | Nhờ quản trị nếu cần |
| Muốn tắt cờ Nơi gia công | Phòng Sản xuất chỉ bật được | Nhờ Thu mua |

Quản trị: gán **cả hai** vai cho người phòng Sản xuất; đổi số ngày nhắc ở *Hệ thống* > *Cấu hình hệ thống*.

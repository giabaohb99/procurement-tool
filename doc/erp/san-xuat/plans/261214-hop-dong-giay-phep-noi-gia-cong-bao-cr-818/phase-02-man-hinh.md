# Phase 02: màn hình

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.6 | 14/12/2026 | NSU209 (giao qua A1 Điều phối) | Đã duyệt (rà vòng 4), đang viết mã | bao-CR-818-hop-dong-giay-phep-noi-gia-cong |

Bản 0.5 (rà vòng 3): nút *Sửa* hợp đồng theo trường `can_edit` (S10); nút *Đánh dấu là nơi gia công* chỉ bật, không có nút tắt (S7);
bài HDSD nói gán đủ hai vai trò (C8) và phòng chỉ nhập hợp đồng gia công (G7).

Bản 0.4 (rà vòng 2): phòng Sản xuất tự tạo hợp đồng gia công và có nút *Gia hạn hợp đồng* ghi ngày hết hạn mới (C7); nút *Đánh dấu là
nơi gia công* cho phòng (S2); màn hạn bỏ giấy loại 7 của hồ sơ pháp lý (quyết 18); khung F nói rõ hoàn tác (S3).

Bản 0.3 (theo [báo cáo rà](reports/ra-ke-hoach.md)): ô *Nơi gia công* trên biểu mẫu nhà cung cấp (C1); tab *Giấy phép* riêng thay tab
gộp, tab *Hợp đồng* cũ chỉ thêm cột (N2, D3); nút *Đánh dấu đang gia hạn* tách khỏi hộp gia hạn (N9); màn hạn mở thẳng chi tiết giấy
(N10), gộp thêm giấy pháp lý sản phẩm (N11), bỏ xuất Excel (D5); bộ lọc *Hạn* theo nhãn đang hiện, không phụ thuộc chip (N1); chip
*Gia công* (G15); quyền theo khóa `supplier_license` (C3) và bốn bước gác lô nhập (C5).

Bản 0.2: thêm khung F; luật D16: danh sách **không có cột thao tác**, bấm cả dòng mở chi tiết.

Bản phác: [mockup-hop-dong-giay-phep.html](mockup-hop-dong-giay-phep.html) (sáu khung A đến F). Mọi màn ở phân hệ **Sản xuất** của
`frontend-v2` (`src/modules/production/`). Từ ngữ người dùng thấy: *hợp đồng gia công*, *giấy phép*, *gia hạn*, *còn N ngày*, *đã quá
N ngày*; không hiện tên cột hay cờ kỹ thuật.

## 1. Danh sách hợp đồng (khung A): màn có sẵn, chỉ thêm

Cột hiện có giữ nguyên thứ tự (Số hợp đồng, Tên / Trích yếu, Bên ký kết, Loại hợp đồng, Ngày ký, Ngày hết hạn, Hiệu lực, Trạng thái
ký, Trạng thái, Ghi chú, Ngày cập nhật). Thêm:

| Thêm | Chi tiết |
|---|---|
| Chip *Gia công* | Cạnh số hợp đồng gia công |
| Cột *Còn lại* | Sau *Ngày hết hạn*: `còn 58 ngày`, `hôm nay hết hạn`, `đã quá 13 ngày`; ô trống khi không có ngày; xếp theo `end_date` |
| Cột *Hiệu lực* (có sẵn) | Hợp đồng gia công dùng nhãn theo ngưỡng 90; thêm nhãn vàng *Hết hạn, đang gia hạn*. Xếp cột này theo đúng nhãn đang hiện (N1) |
| Nút *Nhập Excel hợp đồng gia công* | Đầu màn, cạnh *Thêm hợp đồng*; mở hộp nhập khóa đối tượng 7 |

Bấm cả dòng mở chi tiết hợp đồng như hiện nay; không thêm cột nút.

## 2. Biểu mẫu và chi tiết hợp đồng (khung B): màn có sẵn, chỉ thêm

Biểu mẫu: ba ô thêm. Người phòng Sản xuất thấy nút *Thêm hợp đồng* (có `contract.create`) và nút *Sửa* chỉ trên hợp đồng mình lập;
hợp đồng Thu mua tạo thì phòng không thấy *Sửa*, dùng các nút ở chi tiết bên dưới. Nút *Sửa* hiện theo trường **`can_edit`** của chi
tiết hợp đồng (máy chủ tính theo phạm vi ghi, phase-01 mục 7, S10), không theo việc người dùng *có* `contract.write`; thiếu trường này
thì phòng thấy *Sửa* trên hợp đồng Thu mua rồi lưu ra 404.

| Ô | Kiểu | Luật |
|---|---|---|
| *Hợp đồng gia công* | Ô tích | Ô bên ký là **ô chữ** mã (`party_code`, N3). Khi rời ô bên ký, giao diện tra mã; nhà cung cấp có cờ nơi gia công mà người dùng chưa chạm ô tích thì tích sẵn. Người dùng chưa chạm ô thì **không gửi** trường, máy chủ tự đặt theo cờ |
| *Đang gia hạn* | Ô tích | Chỉ hiện khi hợp đồng đã có ngày hết hạn |
| *Ghi chú gia hạn* | Ô chữ, tối đa 255 ký tự | Hiện khi tích *Đang gia hạn* |

Chi tiết hợp đồng, vùng nút (người có `supplier_license.write` hoặc `contract.write`, hợp đồng trong phạm vi đọc):
- *Đánh dấu hợp đồng gia công* / *Bỏ đánh dấu hợp đồng gia công*: một bấm, gọi đường riêng (phase-01 mục 2.4).
- *Đánh dấu đang gia hạn* (chỉ hiện với hợp đồng gia công có ngày hết hạn): hộp nhỏ chỉ có ô ghi chú; đã đánh dấu thì nút thành *Bỏ đánh
  dấu đang gia hạn*. Còn 3 bước thay vì 4 qua biểu mẫu.
- *Gia hạn hợp đồng* (chỉ hiện với hợp đồng gia công, C7): hộp nhỏ có *Ngày hết hạn mới* (bắt buộc) và ghi chú; đầu hộp nhắc ngày hết hạn
  cũ. Lưu thì nhãn tự bỏ *đang gia hạn*, cột *Còn lại* tính theo ngày mới. Dùng được cả với hợp đồng Thu mua tạo; không sửa ô nào khác
  của hợp đồng.

Không đổi ô nào khác, không đổi luật xóa.

## 3. Nhà cung cấp (khung C)

### 3.1 Biểu mẫu: thêm ô *Nơi gia công* (C1)

Ô tích *Nơi gia công* trong nhóm thông tin chung của `supplier-crud.tsx` (người có `supplier.write`, như các ô khác). Dòng nhắc nhỏ:
*Bật để nhắc hạn hợp đồng, giấy phép và kiểm khi chọn nơi gia công trên đơn*. Ô lọc *Nơi gia công* ở danh sách (mục 8).

Người có `supplier_license.write` mà không có `supplier.write` (phòng Sản xuất): vùng nút của chi tiết nhà cung cấp **chưa là nơi gia
công** có **Đánh dấu là nơi gia công** (S2), gọi đường hẹp `processor-flag`; bật xong tab *Giấy phép* hiện ngay. **Không có nút tắt**
(S7): tắt cờ đổi định mức và nơi được phép của phần Sản phẩm, nên chỉ làm ở biểu mẫu nhà cung cấp; phòng cần tắt thì nhờ Thu mua.

### 3.2 Tab *Hợp đồng* (có sẵn): thêm cột và dòng nhắc

- Thêm cột *Còn lại* và chip *Gia công* vào bảng `supplier-contracts-table.tsx`; cột *Hiệu lực* theo nhãn gia công như khung A.
- Nhà cung cấp là nơi gia công mà còn N hợp đồng chưa đánh dấu: dòng nhắc trên bảng *Có N hợp đồng của nơi này chưa đánh dấu hợp đồng
  gia công* kèm nút *Đánh dấu cả N* (người có `supplier_license.write` hoặc `contract.write`; hộp hỏi lại liệt kê số các hợp đồng).

### 3.3 Tab mới *Giấy phép* (N2)

Thêm sau tab *Hợp đồng* trong `SUPPLIER_CRUD_CONFIG.tabs`. **Chỉ hiện** khi nhà cung cấp có cờ nơi gia công hoặc đã có giấy phép, và
người dùng có `supplier_license.read`; Thu mua xem nhà cung cấp thường không thấy tab.

1. **Dải tình trạng chung**: một dòng màu theo mức cao nhất (xanh *Đủ hợp đồng và giấy phép còn hạn*, vàng, đỏ) kèm các câu ngắn từ hàm
   kiểm (gọi `POST /api/processor-checks` không kèm mã). Hợp đồng ngoài phạm vi đọc của người xem hiện câu không mã (N6).
2. **Bảng giấy phép**: loại giấy, số giấy, nơi cấp, ngày cấp, ngày hết hạn, *Còn lại*, nhãn, số tệp; **không có cột nút**. Bấm cả dòng
   mở khung **Chi tiết giấy phép** bên phải: đủ thông tin, tệp quét, lịch sử; chân khung có *Đánh dấu đang gia hạn*, *Gia hạn*, *Sửa*,
   *Thêm tệp*, *Ngưng dùng*. Ô *Xem cả giấy đã thay* (mặc định tắt) hiện giấy cũ màu xám kèm *được thay bằng ...*; chi tiết giấy cũ chỉ
   xem và tải tệp. Nút *Thêm giấy phép* trên bảng.

Hộp **Thêm / sửa giấy phép**: Loại giấy (chọn *Khác* thì hiện ô *Tên giấy*), Số giấy, Nơi cấp, Ngày cấp, Ngày hết hạn, ô tích *Không
thời hạn* (tích thì khóa ô ngày hết hạn), Ghi chú, Tệp quét (kéo thả, nhiều tệp). Lỗi hiện ngay dưới ô.

Hộp **Gia hạn giấy phép**: đầu hộp nhắc giấy cũ (số, ngày hết hạn). Ô như hộp thêm, điền sẵn loại, tên, nơi cấp; số giấy và ngày để
trống. *Lưu giấy mới*: giấy cũ chuyển sang *đã thay*. Không còn ô tích đổi chế độ (N9).

Hộp **Đánh dấu đang gia hạn** (nút riêng): chỉ ô ghi chú; lưu thì giấy mang nhãn *Hết hạn, đang gia hạn* khi đã quá ngày.

Quyền: không có `supplier_license.write` thì chi tiết giấy chỉ xem (ẩn nút chân khung, nút thêm); *Ngưng dùng* và xóa giấy lẻ cần
`supplier_license.delete` cho xóa; tệp xem theo quyền đọc.

## 4. Màn mới *Hạn giấy tờ nơi gia công* (khung D)

Đường `production/processor-documents`, mục menu dưới *Hợp đồng*. Hiện khi có `supplier_license.read` hoặc `contract.read`. Khai đủ
sáu nơi theo skill `them-man-v2`.

| Thành phần | Chi tiết |
|---|---|
| Bốn ô số đầu màn | *Đã hết hạn* (đỏ), *Sắp hết hạn trong 90 ngày* (vàng), *Đang gia hạn* (vàng nhạt), *Thiếu ngày hết hạn* (xám); bấm ô là lọc |
| Ô lọc | Mục 8 |
| Bảng | Nơi gia công · Loại · Giấy / hợp đồng (mã hoặc loại + số) · Công ty ký · Ngày hết hạn · *Còn lại* · Tình trạng · Ghi chú gia hạn. Mặc định ngày hết hạn tăng dần, ô trống cuối; phân trang tại máy chủ |
| Bấm dòng | Hợp đồng: mở chi tiết hợp đồng. Giấy phép: mở thẳng khung *Chi tiết giấy phép* của giấy đó (N10), đóng khung thì về màn hạn |
| Nhóm *Giấy pháp lý sản phẩm* | Chỉ hiện với người có `legal_name.read`: bảng thứ hai dưới bảng chính, đọc `GET /api/legal-documents/expiring` cùng mốc ngày (N11); **bỏ dòng giấy loại 7** *Hợp đồng với nơi gia công* (hạn hợp đồng đã ở bảng chính, quyết 18); bấm dòng mở hồ sơ pháp lý. Nhập giấy pháp lý vẫn ở P9. **Để P9 (rà cụm 2, G3 và G4):** nhóm này nạp tối đa 200 dòng, chưa phân trang; dòng chưa bấm được vì v2 chưa có màn chi tiết hồ sơ pháp lý. Cả hai làm khi P9 mở nhập giấy và màn chi tiết |
| Nhập Excel giấy phép | Đầu màn; mở hộp nhập khóa đối tượng 8 |

Không có xuất Excel ở CR này (D5, ghi nợ).

## 5. Chuông (khung E, phần trên)

Dòng chuông theo phase-01 mục 6: *HĐ gia công sắp hết hạn: HD00041 · Nơi gia công A · còn 58 ngày*; *Giấy phép hết hạn: Giấy chứng
nhận đủ điều kiện sản xuất phân bón · Nơi gia công B · đã quá 13 ngày*. Bấm dòng mở đúng hợp đồng / chi tiết giấy phép.

## 6. Hộp cảnh báo khi chọn nơi gia công trên đơn (khung E, phần dưới): **mẫu cho phần đơn hàng gia công**

CR này **không làm màn đơn**; khung E chỉ cho thấy màn đơn sẽ dùng kết quả hàm kiểm thế nào:

- Chọn nơi gia công xong (và mỗi lần đổi danh sách mã) thì gọi `POST /api/processor-checks`.
- Một khung dưới ô chọn: mức cao nhất làm màu khung, các dòng nhóm theo *Hợp đồng*, *Giấy phép*, *Pháp lý sản phẩm*, *Nơi được phép*.
- Có ô **Lý do vẫn gửi đơn** (tùy chọn); có bắt buộc hay không do phần đơn hàng quyết theo luật 7 (G11). **Nút lưu không bao giờ bị
  khóa vì cảnh báo.**

## 7. Phòng tự nhập Excel (khung F)

Dùng lại `ImportUploadDialog` (khuôn `employee-import-button.tsx`, prop `lockedModule`) và trang chi tiết lô của *Quản lý Import*.

| Bước | Người dùng thấy |
|---|---|
| 1 Tải tệp | *Tải tệp mẫu* (tiêu đề, dòng hướng dẫn, ô chọn loại giấy); ô kéo thả; *Chạy thử trước* mặc định bật |
| 2 Kết quả chạy thử | Ba con số *hợp lệ / cảnh báo / lỗi*; bảng dòng lỗi (số dòng, mức, cột, lý do bằng lời thường). Dòng trùng mã hợp đồng đã có ghi *chỉ đánh dấu gia công, không đổi nội dung hợp đồng* |
| 3 Ghi | *Tải lại tệp đã sửa* hoặc *Ghi thật*; sai thì *Hoàn tác* cả lô ở trang lô. Hoàn tác bị từ chối cả lượt, kèm mã hợp đồng và lý do, khi có dòng đã sửa sau lô, đã gắn tệp, hoặc đã đổi trạng thái ký sau lô; hợp đồng nhập vào đã ký sẵn vẫn hoàn tác được |

Nút hiện khi có `import.create`, `import.read` và quyền `create` của đối tượng (hợp đồng: `contract.create` hoặc
`supplier_license.write`; giấy phép: `supplier_license.create`). Người chỉ có `supplier_license.write` nhập được dòng trùng mã (đánh
dấu, ngày hết hạn mới), dòng mới báo lỗi *Bạn chưa được tạo hợp đồng mới*. Nút *Hoàn tác* ở trang lô cần thêm `import.delete`. Máy
chủ gác lại y hệt (phase-01 mục 9.1). Tệp quét đính kèm sau ở chi tiết giấy phép hoặc chi tiết hợp đồng.

## 8. Bộ lọc (chủ dự án dặn 14/12/2026: rà lại, gom được thì gom, sửa màn cũ được)

Màn Hợp đồng đang có hai ô lọc nhanh (*Bên ký kết*, *Trạng thái*); máy chủ đã nhận `expiry` mà màn chưa gửi; chưa lọc được *công ty
ký*. Màn Nhà cung cấp: máy chủ đã nhận `is_processor`, `is_internal` mà màn chưa có ô. Mọi thay đổi ở màn cũ là **thêm ô**; tham số cũ
gọi như cũ ra kết quả như cũ, trừ một chỗ có chủ ý: lọc `expiry` với dòng hợp đồng gia công theo mốc 90 (bên dưới).

| Màn | Lọc nhanh (hàng ô trên bảng) | Lọc nâng cao | Gom |
|---|---|---|---|
| Hợp đồng (cũ) | *Bên ký kết*, *Trạng thái* (giữ); thêm **Hạn** (Còn hạn / Sắp hết hạn / Hết hạn / Đang gia hạn / Không có ngày hết hạn), **Công ty ký**, chip **Gia công** | *Hợp đồng gia công*, *Đang gia hạn*, *Công ty ký* | *Đang gia hạn* là một lựa chọn của ô **Hạn**. Ô Hạn lọc theo **đúng nhãn đang hiện ở cột Hiệu lực**: dòng gia công mốc 90, dòng thường mốc 30, **bật hay tắt chip đều vậy** (N1) |
| Nhà cung cấp (cũ) | *Vai trò*, *Trạng thái* (giữ); thêm **Nơi gia công** (Có / Không) | *Nơi gia công*, *Nội bộ* | — |
| Hạn giấy tờ nơi gia công (mới) | Ô tìm (mã hợp đồng, số giấy, tên nơi gia công); **Tình trạng** (mặc định *Cần chú ý* = hết hạn + sắp hết + đang gia hạn + thiếu ngày); **Loại** (Tất cả / Hợp đồng gia công / Giấy phép: tất cả / từng loại giấy); **Nơi gia công**; **Công ty ký**; **Mốc nhắc** (30 / 60 / 90 / 180 ngày, mặc định theo ô cấu hình) | Không cần | Bốn ô số **là** ô Tình trạng. *Loại hồ sơ* và *Loại giấy* gom thành một ô **Loại**. *Công ty ký* chỉ áp cho dòng hợp đồng |
| Tab *Giấy phép* (mới) | Ô tích *Xem cả giấy đã thay* | — | Bảng ngắn |

Tham số máy chủ (phase-01 mục 3 và 5): `GET /api/contracts` thêm `is_processing`, `company_id`, giá trị `expiry=renewing`,
`expiry=no_end`; `GET /api/processor-documents/due` nhận `q`, `state`, `kind`, `supplier_id`, `company_id`, `within_days`.

## 9. Bài kiểm giao diện

`vitest` ở `src/modules/production`: cột *Còn lại* (dương, 0, âm, trống); nhãn đang gia hạn; ô *Hợp đồng gia công* không gửi trường
khi chưa chạm, tích sẵn theo mã bên ký, không ghi đè khi người dùng đã bỏ; ô *Nơi gia công* trên biểu mẫu nhà cung cấp gửi đúng trường;
tab *Giấy phép* ẩn với nhà cung cấp thường không có giấy; dòng nhắc *Đánh dấu cả N*; bảng giấy phép không có cột nút, bấm dòng mở chi
tiết; chi tiết giấy ẩn nút khi thiếu `supplier_license.write`; hộp gia hạn và hộp *Đánh dấu đang gia hạn* gửi đúng thân; màn hạn gửi bộ
lọc khi bấm ô số, bấm dòng giấy phép mở chi tiết giấy, nhóm pháp lý sản phẩm ẩn khi thiếu `legal_name.read` và không có dòng loại 7;
hộp *Gia hạn hợp đồng* chỉ gửi `end_date` và ghi chú; nút *Sửa* hợp đồng theo `can_edit` (ẩn khi `false` dù có `contract.write`);
nút *Đánh dấu là nơi gia công* hiện khi có `supplier_license.write`, không có `supplier.write` và nơi chưa là nơi gia công, không có
nút tắt; nút *Nhập Excel* ẩn khi
thiếu quyền và khóa đúng mã đối tượng; ô lọc mới của màn Hợp đồng và Nhà cung cấp gửi đúng tham số.

## 10. Bài hướng dẫn sử dụng

Viết theo skill `viet-hdsd` khi cụm 2 lên dev: cách bật *Nơi gia công*, tạo hoặc đánh dấu hợp đồng gia công, gia hạn hợp đồng, thêm và
gia hạn giấy phép, đọc màn hạn, nhập Excel. Có câu (quyết 18): *Gia hạn hợp đồng gia công thì sửa ngày hết hạn ở màn Hợp đồng (nút Gia
hạn hợp đồng). Giấy "Hợp đồng với nơi gia công" trong hồ sơ pháp lý sản phẩm là bản nộp cơ quan, không dùng để nhắc hạn.* Đoạn giao
quyền: người phòng Sản xuất cần **cả hai** vai trò *Kho sản xuất — Điều phối kho* (hoặc *Quản lý sản xuất*) và *Sản xuất — Sửa hợp đồng
mình lập*; thiếu vai trò sau thì tạo được hợp đồng mà không sửa được. Phòng chỉ nhập hợp đồng gia công trên màn Hợp đồng (G7). Tắt cờ
nơi gia công nhờ Thu mua. Có một đoạn chỉ cách chuyển tệp ĐKKD, hồ sơ năng lực đang đính kèm chung ở nhà cung cấp sang mục giấy phép (G13), và
đoạn *thiếu quyền thì không thấy nút nào, nhờ quản trị gán*.

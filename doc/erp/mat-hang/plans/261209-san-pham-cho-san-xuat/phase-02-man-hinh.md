# Phase 02: màn hình của phần Sản phẩm cho Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 09/12/2026 | NSU209 (A1 Điều phối) | Nháp | — |

Kế hoạch: [`plan.md`](plan.md). Bản phác: [`mockup-san-pham.html`](mockup-san-pham.html) (mở bằng trình duyệt). Quy ước giao
diện chung: `.claude/rules/frontend-v2-ui-conventions.md`, `frontend-v2/docs/ui/table.md`. Lập trình chỉ bắt đầu khi bản phác
được duyệt. Bản 0.2 thêm thuộc tính, đơn vị quy đổi, mã theo nhà cung cấp, màn chi tiết vật tư, màn cấu hình thuộc tính.

## 1. Danh mục màn

| Mã | Màn | Đường | Mới hay sửa | Thay sheet |
|---|---|---|---|---|
| M1 | Danh sách mã hàng | `/production/products` | Sửa màn đã có | DANH SÁCH TỔNG, DM VTBB, DM CHAI, DM THÙNG, DM TÚINHÃN |
| M2 | Chi tiết thành phẩm | `/production/products/:id` | Sửa màn đã có | DANH SÁCH TỔNG (một dòng), Bang chi tiet dinh muc (một dòng) |
| M3 | Vật tư dùng ở đâu | hộp thoại mở từ M1, M4 | Mới | (hiện phải lọc tay trên sheet định mức) |
| M4 | Chi tiết vật tư | `/production/products/:id` (cùng màn, bố cục theo loại mã) | Sửa màn đã có | DM VTBB, DM CHAI, DM THÙNG, DM TÚINHÃN (một dòng) |
| M5 | Danh sách tên pháp lý | `/production/legal-names` | Mới | PHÁP LÝ SẢN PHẨM |
| M6 | Chi tiết tên pháp lý | `/production/legal-names/:id` | Mới | PHÁP LÝ SẢN PHẨM (một dòng) |
| M7 | Cấu hình thuộc tính | `/production/attributes` | Mới | (danh sách chọn đang nằm rải ở sheet DATA, QC) |

Nơi gia công không có màn mới: thêm hai ô đánh dấu *Là nơi gia công*, *Nhà máy riêng* trên màn nhà cung cấp sẵn có và một ô
lọc ở danh sách nhà cung cấp. Màn đơn vị tính sẵn có (`/production/units`) thêm các cột nhóm, ký hiệu, hệ số.

## 2. M1 Danh sách mã hàng

- **Trên cùng:** các nút chọn nhanh loại mã: *Tất cả · Thành phẩm · Vật tư bao bì · Nguyên liệu · Bán thành phẩm*; ô tìm (mã,
  tên, tên pháp lý); ô lọc thương hiệu, phân loại, nơi gia công, trạng thái kinh doanh.
- **Lọc theo thuộc tính:** khi đã chọn **một phân loại** (Chai, Nắp, Nhãn, Thùng) thì hiện thêm các ô lọc theo thuộc tính của
  phân loại đó và hai ba cột thuộc tính chính. Ví dụ Chai: cổ chai, dung tích (từ, đến, chọn đơn vị), màu, chất liệu.
- **Cột khi chọn Thành phẩm:** mã, tên, thương hiệu, phân loại, tên pháp lý, quy cách, quy cách thùng, nơi gia công, các nhãn
  trạng thái (pháp lý, nhãn, định mức); mã không còn kinh doanh có nhãn xám cạnh tên.
- **Cột khi chọn Vật tư bao bì:** mã, tên, phân loại, đơn vị tồn, các cột thuộc tính chính, *dùng ở mấy sản phẩm* (bấm mở M3).
- Bảng dùng `DataTable`, phân trang và xếp tại máy chủ; mọi cột hiện đều xếp được.

| Cột trên sheet DANH SÁCH TỔNG | Trên M1 |
|---|---|
| Mã HH, Tên sản phẩm | Cột mã, tên |
| Khách hàng / thương hiệu | Cột thương hiệu, ô lọc |
| Dòng sản phẩm | Cột phân loại, ô lọc |
| Tên đăng ký | Cột tên pháp lý (bấm sang M6) |
| Quy cách sản phẩm, quy cách thùng, ĐVT | Ba cột |
| NCC sản xuất | Cột nơi gia công, ô lọc |
| Tình trạng SP | Nhãn cạnh tên, ô lọc |
| Nguyên liệu (dạng, màu ruột) | Thuộc tính; lọc được |
| Các cột chất liệu, kích thước, lưu ý, hình ảnh | Xem ở M2, M4 |
| Các cột tồn | Bỏ (thuộc phần Kho) |

## 3. M2 Chi tiết thành phẩm

**Đầu trang:** mã, tên, các nhãn trạng thái. Bấm nhãn *Nhãn* mở hộp thoại *Đổi trạng thái*: chọn giá trị mới, ghi chú (bắt
buộc khi chuyển sang giá trị xấu hơn). Nhãn *Pháp lý*: mã **đã gắn** tên pháp lý có giấy tờ thì nhãn tự tính, bấm chỉ xem lý
do; mã **chưa gắn** thì người phụ trách đổi tay như nhãn *Nhãn*.

**Khung bên phải, luôn hiện: Thẻ sản phẩm cho đơn.** Đúng những gì yêu cầu sản xuất sẽ tự điền; ô gõ số thùng để đổi ra đơn
vị tồn; các dòng kiểm (kinh doanh, pháp lý, nhãn, định mức, nơi gia công).

**Các tab:**

| Tab | Nội dung | Sửa được |
|---|---|---|
| Thông tin | Thương hiệu, phân loại, lượng ruột (số + đơn vị), dòng công thức, công ty nhận hóa đơn đầu vào, lưu ý thiết kế, hình. Khối **Thuộc tính** theo bộ của phân loại (dạng ruột, màu ruột) | Thiết kế, QLDL |
| Định mức bao bì | Nhà máy đóng hàng; bảng dòng: loại, mã vật tư (ô chọn chỉ hiện vật tư bao bì), tên, số lượng trên một thành phẩm. Nút *Lấy nhãn chính dán thùng*. Dòng **kiểm ghép** dưới bảng (chai và nắp cùng cổ, thùng đúng số chai). Khối *Chung ruột với* | Điều phối VTBB, Thiết kế |
| Pháp lý | Tên pháp lý đang gắn (ô chọn), hoạt chất, bảng giấy tờ kèm hạn và cảnh báo (chỉ đọc, sửa ở M6) | Pháp lý gắn tên |
| Nơi gia công | Nơi gia công mặc định; danh sách nơi được phép theo tên pháp lý; cảnh báo khi nơi mặc định không thuộc danh sách | QLDL |
| Đơn vị quy đổi | Đơn vị tồn (hệ số 1); các dòng quy đổi (thùng = 20 chai), đánh dấu mặc định khi bán. Quy cách thùng lấy từ đây | Thiết kế |
| Mã nhà cung cấp | Bảng: nơi gia công hoặc nhà cung cấp, mã bên họ, tên bên họ, đơn vị bên họ, hệ số, mặc định, trạng thái | QLDL |
| Nhật ký | Ai đổi gì, lúc nào, ghi chú | Chỉ đọc |

Bảng dòng định mức dùng `LinesTable`.

| Cột trên sheet Bang chi tiet dinh muc | Trên tab Định mức bao bì |
|---|---|
| Mã HH, tên, tên pháp lý | Đầu trang (không nhập lại) |
| QC thùng | Tab Đơn vị quy đổi (dòng thùng) |
| Chai / túi / xô, nắp, nhãn, NDT, hộp, thùng, VTBB khác 1 đến 3 (tên) | Cột tên của từng dòng, tự hiện theo mã |
| Chín cột mã vật tư | Cột mã của từng dòng theo loại |
| Nhà máy đóng hàng | Ô nhà máy đóng hàng |
| Ghi chú | Ghi chú của định mức |
| (không có) | Số lượng trên một thành phẩm, dòng kiểm ghép: thêm mới |

## 4. M3 Vật tư dùng ở đâu

Hộp thoại: mã và tên vật tư; bảng các mã hàng đang dùng (mã, tên, loại trong định mức, số lượng, nơi gia công). Dùng khi đổi
mã chai, thùng hoặc khi vật tư hết hàng cần biết đơn nào ảnh hưởng.

## 5. M4 Chi tiết vật tư

Cùng đường với M2, bố cục theo loại mã.

| Tab | Nội dung |
|---|---|
| Thông tin | Mã, tên, tên trên hóa đơn, phân loại, đơn vị tồn, ghi chú |
| Thuộc tính | Các ô theo bộ của phân loại, gom theo nhóm (Bao bì, Kích thước). Ô số có ô chọn đơn vị bên cạnh (ml, l; mm, cm; g, kg); ô chọn là danh sách. Giá trị do máy tách từ tên có dấu *chờ soát*, bấm xác nhận từng ô hoặc cả bộ. Nút *Thêm thuộc tính* ngoài bộ |
| Đơn vị quy đổi | Đơn vị tồn và các dòng quy đổi (1 cuộn = n cái, 1 kg = n cái) |
| Mã nhà cung cấp | Như tab cùng tên ở M2; với vật tư là mã bên nhà cung cấp vật tư và bên nơi gia công |
| Dùng ở sản phẩm nào | Nội dung của M3 dạng tab |
| Nhật ký | |

Nút **Tìm vật tư thay thế** ở đầu trang: mở M1 đã lọc sẵn cùng phân loại và các thuộc tính chính của mã này (chai: cổ, dung
tích, hình dạng; thùng: dung tích chai, số chai một thùng).

| Cột trên sheet DM VTBB, DM CHAI, DM THÙNG, DM TÚINHÃN | Trên M4 |
|---|---|
| Mã VTBB, tên VTBB | Tab Thông tin |
| Kích thước nhãn / túi / thùng | Thuộc tính dài, rộng, cao, mép dán |
| Dung tích, cổ, trọng lượng, màu, chất liệu | Thuộc tính tương ứng |
| SP mẫu, nhà máy | Tab Dùng ở sản phẩm nào (tự có từ định mức) |
| NCC VTBB | Tab Mã nhà cung cấp |
| Ghi chú | Ô ghi chú |

## 6. M5 Danh sách tên pháp lý

- Ô tìm theo tên, hoạt chất; ô lọc phân loại, hiện trạng kinh doanh, hình thức sở hữu, cảnh báo hạn, nơi gia công.
- Cột: tên, phân loại, hoạt chất, hiện trạng, hình thức sở hữu, hình thức cung ứng, **giấy tờ gần hết hạn nhất** (loại giấy,
  ngày, nhãn *Còn hạn / Sắp hết hạn / Hết hạn / Chưa có*), số nơi gia công, số mã hàng đang dùng.
- Nút chọn nhanh *Sắp hết hạn trong 180 ngày* ngay trên bảng.

| Khối cột trên sheet PHÁP LÝ SẢN PHẨM | Trên M5, M6 |
|---|---|
| Phân loại, tên pháp lý, công thức pháp lý, hiện trạng KD | Cột của M5, đầu trang M6 |
| Ủy quyền; giấy đăng ký; chứng nhận hợp quy; công bố hợp quy; thông báo tiếp nhận (mỗi khối: số, ngày hiệu lực, ngày hết hạn, đơn vị, cảnh báo) | Mỗi khối là một dòng ở bảng giấy tờ của M6; cảnh báo tự tính |
| NCC1 đến NCC3 và phân loại sở hữu | Bảng nơi gia công được phép (không giới hạn ba) |
| Hình thức, đơn vị nhận hóa đơn đầu vào | Ô hình thức cung ứng; luồng hóa đơn theo từng nơi gia công |
| Hợp đồng nội bộ | Dòng giấy tờ loại hợp đồng nội bộ |
| Các thương hiệu đang sử dụng | Ô chọn nhiều thương hiệu |
| Link pháp lý | Ô đường dẫn hồ sơ |
| Lý do thuê, đơn vị liên hệ thuê, ghi chú cá nhân | Ô ghi chú chung; không tách cột |

## 7. M6 Chi tiết tên pháp lý

Đầu trang: tên, phân loại, hoạt chất, hiện trạng, hình thức sở hữu, hình thức cung ứng. Ba bảng: **Giấy tờ** (loại, số, ngày
hiệu lực, ngày hết hạn, đơn vị đứng tên, cảnh báo), **Nơi gia công được phép** (nơi gia công, quan hệ, luồng hóa đơn),
**Mã hàng đang dùng** (chỉ đọc, bấm sang M2). Thêm, sửa, bỏ dòng ngay trên bảng.

## 8. M7 Cấu hình thuộc tính

Hai bảng trên một màn:

- **Từ điển thuộc tính:** mã, tên, nhóm, kiểu dữ liệu, đơn vị gốc, số lựa chọn, đang dùng ở mấy mã. Mở một thuộc tính kiểu
  chọn để thêm, sửa nhãn, ngưng lựa chọn (không xóa lựa chọn đang có giá trị).
- **Bộ thuộc tính theo phân loại:** phân loại, các thuộc tính trong bộ, bắt buộc hay không, thứ tự. Sửa bộ không động tới mã
  đã có; muốn áp lại thì bấm *Áp bộ* trên từng mã.

Thêm một tính chất mới (ví dụ *số lớp carton*) là thêm một dòng ở đây, không cần lập trình.

## 9. Quyền

| Việc | Khóa quyền |
|---|---|
| Xem M1 đến M4 | `product.read` |
| Sửa hồ sơ thành phẩm, định mức, thuộc tính của mã, đơn vị quy đổi, mã nhà cung cấp, đổi nhãn trạng thái | `product.write` |
| Xem M5, M6 | `legal_name.read` |
| Sửa tên pháp lý, giấy tờ | `legal_name.write` |
| Xem, sửa M7 | `attribute.read`, `attribute.write` |

Tách quyền đổi từng nhãn trạng thái theo bộ phận là điều cần chốt số 5 của kế hoạch; mặc định ai có `product.write` đều
đổi được và nhật ký ghi lại.

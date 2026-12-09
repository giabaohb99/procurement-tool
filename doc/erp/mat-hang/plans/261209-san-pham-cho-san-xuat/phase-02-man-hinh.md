# Phase 02: màn hình của phần Sản phẩm cho Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 09/12/2026 | NSU209 (A1 Điều phối) | Nháp | — |

Kế hoạch: [`plan.md`](plan.md). Bản phác: `mockup-san-pham.html` cùng thư mục (mở bằng trình duyệt). Quy ước giao diện chung:
`.claude/rules/frontend-v2-ui-conventions.md`, `frontend-v2/docs/ui/table.md`. Lập trình chỉ bắt đầu khi bản phác được duyệt.

## 1. Danh mục màn

| Mã | Màn | Đường | Mới hay sửa | Thay sheet |
|---|---|---|---|---|
| M1 | Danh sách mã hàng | `/production/products` | Sửa màn đã có | DANH SÁCH TỔNG, DM VTBB |
| M2 | Chi tiết thành phẩm | `/production/products/:id` | Sửa màn đã có, thêm tab | DANH SÁCH TỔNG (một dòng), Bang chi tiet dinh muc (một dòng) |
| M3 | Vật tư dùng ở đâu | hộp thoại mở từ M1, M2 | Mới | (hiện phải lọc tay trên sheet định mức) |
| M4 | Danh sách tên pháp lý | `/production/legal-names` | Mới | PHÁP LÝ SẢN PHẨM |
| M5 | Chi tiết tên pháp lý | `/production/legal-names/:id` | Mới | PHÁP LÝ SẢN PHẨM (một dòng) |

Nơi gia công không có màn mới: thêm hai ô đánh dấu *Là nơi gia công*, *Nhà máy riêng* trên màn nhà cung cấp sẵn có và một ô
lọc ở danh sách nhà cung cấp.

## 2. M1 Danh sách mã hàng

- **Trên cùng:** các nút chọn nhanh loại mã: *Tất cả · Thành phẩm · Vật tư bao bì · Nguyên liệu · Bán thành phẩm*; ô tìm (mã,
  tên, tên pháp lý); ô lọc thương hiệu, phân loại, nơi gia công, trạng thái kinh doanh.
- **Cột khi chọn Thành phẩm:** mã, tên, thương hiệu, phân loại, tên pháp lý, quy cách, quy cách thùng, nơi gia công, ba nhãn
  trạng thái (kinh doanh, nhãn, pháp lý), nhãn *Định mức* (đủ, thiếu, chưa có).
- **Cột khi chọn Vật tư bao bì:** mã, tên, loại, đơn vị, kích thước, *dùng ở mấy sản phẩm* (bấm mở M3).
- Bảng dùng `DataTable`, phân trang và xếp tại máy chủ; mọi cột hiện đều xếp được.
- Không có nút xóa mã đã có chứng từ (luật sẵn có).

| Cột trên sheet DANH SÁCH TỔNG | Trên M1 |
|---|---|
| Mã HH, Tên sản phẩm | Cột mã, tên |
| Khách hàng / thương hiệu | Cột thương hiệu, ô lọc |
| Dòng sản phẩm | Cột phân loại, ô lọc |
| Tên đăng ký | Cột tên pháp lý (bấm sang M5) |
| Quy cách sản phẩm, quy cách thùng, ĐVT | Ba cột |
| NCC sản xuất | Cột nơi gia công, ô lọc |
| Tình trạng SP | Nhãn kinh doanh |
| Các cột chất liệu, kích thước, lưu ý, hình ảnh | Không ở danh sách; xem ở M2 |
| Các cột tồn | Bỏ (thuộc phần Kho) |

## 3. M2 Chi tiết thành phẩm

**Đầu trang:** mã, tên, ba nhãn trạng thái. Bấm một nhãn mở hộp thoại *Đổi trạng thái*: chọn giá trị mới, ghi chú (bắt buộc
khi chuyển sang giá trị xấu hơn). Nhãn pháp lý tự tính khi mã đã gắn tên pháp lý có giấy tờ; lúc đó hộp thoại chỉ cho xem lý
do.

**Các tab:**

| Tab | Nội dung | Sửa được |
|---|---|---|
| Thông tin | Thương hiệu, phân loại, đơn vị, quy cách (số + đơn vị), ruột (màu, dòng công thức), *chung ruột với* kèm danh sách mã cùng ruột, công ty nhận hóa đơn đầu vào, mô tả bao bì, lưu ý thiết kế, hình | Thiết kế, QLDL |
| Định mức bao bì | Quy cách thùng, nhà máy đóng hàng; bảng dòng: loại, mã vật tư (ô chọn chỉ hiện vật tư bao bì), tên, số lượng trên một thành phẩm. Dòng thùng và nhãn dán thùng tự đề xuất 1 chia quy cách thùng. Nút *Lấy nhãn chính dán thùng* | Điều phối VTBB, Thiết kế |
| Pháp lý | Tên pháp lý đang gắn (ô chọn), hoạt chất, bảng giấy tờ kèm hạn và cảnh báo (chỉ đọc, sửa ở M5) | Pháp lý gắn tên |
| Nơi gia công | Nơi gia công mặc định; danh sách nơi được phép theo tên pháp lý; cảnh báo khi nơi mặc định không thuộc danh sách | QLDL |
| Thẻ cho đơn | Xem trước đúng những gì yêu cầu sản xuất sẽ tự điền, kèm bốn kết quả kiểm (kinh doanh, pháp lý, nhãn, định mức) | Chỉ đọc |
| Nhật ký | Ai đổi gì, lúc nào, ghi chú | Chỉ đọc |

Bảng dòng định mức dùng `LinesTable`. Tab *Đơn vị quy đổi* thêm khi làm đợt nền sản phẩm.

| Cột trên sheet Bang chi tiet dinh muc | Trên tab Định mức bao bì |
|---|---|
| Mã HH, tên, tên pháp lý | Đầu trang (không nhập lại) |
| QC thùng | Ô quy cách thùng |
| Chai / túi / xô, nắp, nhãn, NDT, hộp, thùng, VTBB khác 1 đến 3 (tên) | Cột tên của từng dòng, tự hiện theo mã |
| Chín cột mã vật tư | Cột mã của từng dòng theo loại |
| Nhà máy đóng hàng | Ô nhà máy đóng hàng |
| Ghi chú | Ghi chú của định mức |
| (không có) | Số lượng trên một thành phẩm: thêm mới |

## 4. M3 Vật tư dùng ở đâu

Hộp thoại: mã và tên vật tư; bảng các mã hàng đang dùng (mã, tên, loại trong định mức, số lượng, nơi gia công). Dùng khi đổi
mã chai, thùng hoặc khi vật tư hết hàng cần biết đơn nào ảnh hưởng. Dữ liệu lấy từ chỉ mục tra ngược đã có của định mức.

## 5. M4 Danh sách tên pháp lý

- Ô tìm theo tên, hoạt chất; ô lọc phân loại, hiện trạng kinh doanh, hình thức sở hữu, cảnh báo hạn, nơi gia công.
- Cột: tên, phân loại, hoạt chất, hiện trạng, hình thức sở hữu, hình thức cung ứng, **giấy tờ gần hết hạn nhất** (loại giấy,
  ngày, nhãn *Còn hạn / Sắp hết hạn / Hết hạn / Chưa có*), số nơi gia công, số mã hàng đang dùng.
- Nút chọn nhanh *Sắp hết hạn trong 180 ngày* ngay trên bảng.

| Khối cột trên sheet PHÁP LÝ SẢN PHẨM | Trên M4, M5 |
|---|---|
| Phân loại, tên pháp lý, công thức pháp lý, hiện trạng KD | Cột của M4, đầu trang M5 |
| Ủy quyền; giấy đăng ký; chứng nhận hợp quy; công bố hợp quy; thông báo tiếp nhận (mỗi khối: số, ngày hiệu lực, ngày hết hạn, đơn vị, cảnh báo) | Mỗi khối là một dòng ở bảng giấy tờ của M5; cảnh báo tự tính |
| NCC1 đến NCC3 và phân loại sở hữu | Bảng nơi gia công được phép (không giới hạn ba) |
| Hình thức, đơn vị nhận hóa đơn đầu vào | Ô hình thức cung ứng; luồng hóa đơn theo từng nơi gia công |
| Hợp đồng nội bộ | Dòng giấy tờ loại hợp đồng nội bộ |
| Các thương hiệu đang sử dụng | Ô chọn nhiều thương hiệu |
| Link pháp lý | Ô đường dẫn hồ sơ |
| Lý do thuê, đơn vị liên hệ thuê, ghi chú cá nhân | Ô ghi chú chung; không tách cột |

## 6. M5 Chi tiết tên pháp lý

Đầu trang: tên, phân loại, hoạt chất, hiện trạng, hình thức sở hữu, hình thức cung ứng. Ba bảng: **Giấy tờ** (loại, số, ngày
hiệu lực, ngày hết hạn, đơn vị đứng tên, cảnh báo), **Nơi gia công được phép** (nơi gia công, quan hệ, luồng hóa đơn),
**Mã hàng đang dùng** (chỉ đọc, bấm sang M2). Thêm, sửa, bỏ dòng ngay trên bảng.

## 7. Quyền

| Việc | Khóa quyền |
|---|---|
| Xem M1 đến M3 | `product.read` |
| Sửa hồ sơ thành phẩm, định mức, đổi nhãn trạng thái | `product.write` |
| Xem M4, M5 | `legal_name.read` |
| Sửa tên pháp lý, giấy tờ | `legal_name.write` |

Tách quyền đổi từng nhãn trạng thái theo bộ phận là điều cần chốt số 5 của kế hoạch; mặc định ai có `product.write` đều
đổi được và nhật ký ghi lại.

# Phase 02: màn hình của phần Sản phẩm cho Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.4 | 09/12/2026 | NSU209 (A1 Điều phối) | Tạm gác | — |

> **Tạm gác từ 09/12/2026.** Chủ dự án chốt làm xong cơ sở dữ liệu trước ([`phase-01-du-lieu.md`](phase-01-du-lieu.md) bản
> 0.5) và đã bỏ bản phác HTML. Nội dung dưới đây viết theo cấu trúc dữ liệu bản 0.4, **chưa khớp bản 0.5** (định mức chung,
> mọi mã bình đẳng); chỉ giữ để tham khảo, sẽ viết lại sau khi cơ sở dữ liệu được duyệt.

Kế hoạch: [`plan.md`](plan.md). Quy ước giao diện chung: `.claude/rules/frontend-v2-ui-conventions.md`,
`frontend-v2/docs/ui/table.md`.

## 1. Ba luật riêng của các màn này

1. **Không dùng chữ *thuộc tính* trên màn.** Cổ chai, dung tích, màu sắc, chất liệu, kích thước là các **ô bình thường** trong
   phần thông tin của mã, cùng kiểu với ô phân loại, đơn vị. Không có tab riêng, không có dấu *chờ soát*.
2. **Ô số có đơn vị cố định** ghi sau ô (ml, g, cm); không có ô chọn đơn vị.
3. **Quy cách thùng là số điền sẵn.** Ở đâu có nhập số lượng theo thùng thì có ô quy cách sửa được ngay tại đó.

## 2. Danh mục màn

| Mã | Màn | Đường | Mới hay sửa | Thay sheet |
|---|---|---|---|---|
| M1 | Danh sách mã hàng | `/production/products` | Sửa màn đã có | DANH SÁCH TỔNG, DM VTBB, DM CHAI, DM THÙNG, DM TÚINHÃN |
| M2 | Chi tiết thành phẩm | `/production/products/:id` | Sửa màn đã có | DANH SÁCH TỔNG (một dòng), Bang chi tiet dinh muc (một dòng) |
| M3 | Vật tư dùng ở đâu | hộp thoại mở từ M1, M4 | Mới | (hiện phải lọc tay trên sheet định mức) |
| M4 | Chi tiết vật tư | `/production/products/:id` (cùng màn, bố cục theo loại mã) | Sửa màn đã có | DM VTBB, DM CHAI, DM THÙNG, DM TÚINHÃN (một dòng) |
| M5 | Danh sách tên pháp lý | `/production/legal-names` | Mới | PHÁP LÝ SẢN PHẨM |
| M6 | Chi tiết tên pháp lý | `/production/legal-names/:id` | Mới | PHÁP LÝ SẢN PHẨM (một dòng) |

Nơi gia công không có màn mới: thêm hai ô đánh dấu *Là nơi gia công*, *Nhà máy riêng* trên màn nhà cung cấp sẵn có. Việc khai
danh sách tính chất và các lựa chọn (thêm *số lớp carton*, thêm màu mới) là của người quản trị, đặt ở khu cấu hình, làm sau
cùng; trước đó nạp bằng script.

## 3. M1 Danh sách mã hàng

- **Trên cùng:** các nút chọn nhanh loại mã: *Tất cả · Thành phẩm · Vật tư bao bì · Nguyên liệu · Bán thành phẩm*; ô tìm (mã,
  tên, tên pháp lý); ô lọc thương hiệu, phân loại, nơi gia công, trạng thái kinh doanh.
- **Lọc theo tính chất:** khi đã chọn **một phân loại** (Chai, Nắp, Nhãn, Thùng) thì hiện thêm vài ô lọc của phân loại đó và
  hai ba cột tương ứng. Ví dụ Chai: cổ chai, dung tích, màu sắc.
- **Cột khi chọn Thành phẩm:** mã, tên, thương hiệu, phân loại, tên pháp lý, quy cách, quy cách thùng, nơi gia công, các nhãn
  trạng thái (pháp lý, nhãn, định mức); mã không còn kinh doanh có nhãn xám cạnh tên.
- **Cột khi chọn Vật tư bao bì:** mã, tên, phân loại, đơn vị, các cột tính chất chính, *dùng ở mấy sản phẩm* (bấm mở M3).
- Bảng dùng `DataTable`, phân trang và xếp tại máy chủ; mọi cột hiện đều xếp được.

| Cột trên sheet DANH SÁCH TỔNG | Trên M1 |
|---|---|
| Mã HH, Tên sản phẩm | Cột mã, tên |
| Khách hàng / thương hiệu | Cột thương hiệu, ô lọc |
| Dòng sản phẩm | Cột phân loại, ô lọc |
| Tên đăng ký | Cột tên pháp lý (bấm sang M6) |
| Quy cách sản phẩm, quy cách thùng, ĐVT | Ba cột |
| NCC sản xuất | Cột nơi gia công (lấy từ nhà máy đóng hàng của định mức), ô lọc |
| Tình trạng SP | Nhãn cạnh tên, ô lọc |
| Nguyên liệu (dạng, màu ruột) | Ô dạng ruột, màu ruột ở M2 (lọc được); ghi chú dòng ruột của định mức |
| Các cột chất liệu, kích thước, lưu ý, hình ảnh | Xem ở M2, M4 |
| Các cột tồn | Bỏ (thuộc phần Kho) |

## 4. M2 Chi tiết thành phẩm

**Đầu trang:** mã, tên, các nhãn trạng thái. Bấm nhãn *Nhãn* mở hộp thoại *Đổi trạng thái*: chọn giá trị mới, ghi chú (bắt
buộc khi chuyển sang giá trị xấu hơn). Nhãn *Pháp lý*: mã **đã gắn** tên pháp lý có giấy tờ thì nhãn tự tính, bấm chỉ xem lý
do; mã **chưa gắn** thì người phụ trách đổi tay.

**Khung bên phải, luôn hiện: Thẻ sản phẩm cho đơn.** Đúng những gì yêu cầu sản xuất sẽ tự điền; ô *số thùng*, ô *quy cách lần
này* (điền sẵn số mặc định, sửa được), ô *số lẻ*, và tổng theo đơn vị của mã; các dòng kiểm (kinh doanh, pháp lý, nhãn, định
mức, nơi gia công).

**Các tab:**

| Tab | Nội dung | Sửa được |
|---|---|---|
| Thông tin | Khối *Thông tin chung*: thương hiệu, phân loại, đơn vị, quy cách (1L), **quy cách thùng (mặc định)**. Khối *Quy cách*: dạng ruột, màu ruột và các ô khác của mã. Lưu ý thiết kế, hình. Nút *Thêm thông tin* để thêm một ô chưa có | Thiết kế, QLDL |
| Định mức | **Nhà máy đóng hàng** (nơi gia công gợi ý cho yêu cầu sản xuất). Bảng dòng, dòng đầu là **Ruột**: lượng cho một thành phẩm và đơn vị (1 l), ghi chú dạng, màu, dòng công thức, mã ruột nếu có, *chung ruột với* mã hàng nào. Các dòng bao bì: loại, mã vật tư, tên, số lượng trên một thành phẩm. Nút *Lấy nhãn chính dán thùng*. Dòng **kiểm ghép vật tư** dưới bảng. Danh sách các mã cùng ruột | Điều phối VTBB, Thiết kế |
| Pháp lý | Tên pháp lý đang gắn (ô chọn), hoạt chất, bảng giấy tờ kèm hạn và cảnh báo, **nơi gia công được phép** (chỉ đọc, sửa ở M6); cảnh báo khi nhà máy đóng hàng của định mức không thuộc danh sách | Pháp lý gắn tên |
| Mã nhà cung cấp | Bảng: nơi gia công hoặc nhà cung cấp, mã bên họ, tên bên họ, đơn vị bên họ, hệ số, mặc định, trạng thái | QLDL |
| Nhật ký | Ai đổi gì, lúc nào, ghi chú | Chỉ đọc |

Bảng dòng định mức dùng `LinesTable`.

| Cột trên sheet Bang chi tiet dinh muc | Trên M2 |
|---|---|
| Mã HH, tên, tên pháp lý | Đầu trang (không nhập lại) |
| QC thùng | Ô quy cách thùng (mặc định) ở tab Thông tin |
| Chai / túi / xô, nắp, nhãn, NDT, hộp, thùng, VTBB khác 1 đến 3 (tên) | Cột tên của từng dòng định mức, tự hiện theo mã |
| Chín cột mã vật tư | Cột mã của từng dòng theo loại |
| Nhà máy đóng hàng | Ô nhà máy đóng hàng ở tab Định mức |
| Ghi chú | Ghi chú của định mức |
| (không có) | Dòng ruột, số lượng trên một thành phẩm, dòng kiểm ghép: thêm mới |

## 5. M3 Vật tư dùng ở đâu

Hộp thoại: mã và tên vật tư; bảng các mã hàng đang dùng (mã, tên, loại trong định mức, số lượng, nơi gia công). Dùng khi đổi
mã chai, thùng hoặc khi vật tư hết hàng cần biết đơn nào ảnh hưởng.

## 6. M4 Chi tiết vật tư

Cùng đường với M2, bố cục theo loại mã.

| Tab | Nội dung |
|---|---|
| Thông tin | Khối *Thông tin chung*: mã, tên, tên trên hóa đơn, phân loại, đơn vị, ghi chú. Khối *Quy cách*: các ô của mã đó, ví dụ chai có chất liệu, hình dạng, cổ chai, dung tích (ml), trọng lượng (g), màu sắc, có ganty; nhãn có chất liệu, dài, rộng, mép dán (cm). Nút *Thêm thông tin* |
| Mã nhà cung cấp | Mã bên nhà cung cấp vật tư và bên nơi gia công |
| Dùng ở sản phẩm nào | Nội dung của M3 dạng tab |
| Nhật ký | |

Khi tạo mã mới, chọn phân loại xong thì khối *Quy cách* **hiện sẵn các ô hay dùng** của phân loại đó; không bắt buộc nhập.

Nút **Tìm vật tư thay thế** ở đầu trang: mở M1 đã lọc sẵn cùng phân loại và các ô chính của mã này (chai: cổ chai, dung tích,
hình dạng; thùng: dung tích chai, số chai một thùng).

| Cột trên sheet DM VTBB, DM CHAI, DM THÙNG, DM TÚINHÃN | Trên M4 |
|---|---|
| Mã VTBB, tên VTBB | Khối Thông tin chung |
| Kích thước nhãn / túi / thùng | Ô dài, rộng, cao, mép dán |
| Dung tích, cổ, trọng lượng, màu, chất liệu | Ô tương ứng ở khối Quy cách |
| SP mẫu, nhà máy | Tab Dùng ở sản phẩm nào (tự có từ định mức) |
| NCC VTBB | Tab Mã nhà cung cấp |
| Ghi chú | Ô ghi chú |

## 7. M5 Danh sách tên pháp lý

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

## 8. M6 Chi tiết tên pháp lý

Đầu trang: tên, phân loại, hoạt chất, hiện trạng, hình thức sở hữu, hình thức cung ứng. Ba bảng: **Giấy tờ** (loại, số, ngày
hiệu lực, ngày hết hạn, đơn vị đứng tên, cảnh báo), **Nơi gia công được phép** (nơi gia công, quan hệ, luồng hóa đơn),
**Mã hàng đang dùng** (chỉ đọc, bấm sang M2). Thêm, sửa, bỏ dòng ngay trên bảng.

## 9. Quyền

| Việc | Khóa quyền |
|---|---|
| Xem M1 đến M4 | `product.read` |
| Sửa thông tin mã, định mức, mã nhà cung cấp, đổi nhãn trạng thái | `product.write` |
| Xem M5, M6 | `legal_name.read` |
| Sửa tên pháp lý, giấy tờ | `legal_name.write` |

Tách quyền đổi từng nhãn trạng thái theo bộ phận là điều cần chốt số 4 của kế hoạch; mặc định ai có `product.write` đều
đổi được và nhật ký ghi lại.

# Kế hoạch: phần Sản phẩm cho Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 09/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án duyệt | Cấp số CR khi bắt đầu làm |

Trạng thái kế hoạch: **chờ duyệt**.

Bản 0.2 **gộp vào đây** ba phần mà bản 0.1 để sau: thuộc tính theo phân loại, đơn vị và quy đổi, mã theo nhà cung cấp. Lý do:
đơn vị, quy cách, ruột, màu, kích thước nhãn, cổ chai đều là tính chất của sản phẩm; thiếu chúng thì phần Sản phẩm không đủ
để ghép vật tư, tìm vật tư thay thế và đối chiếu với nơi gia công. Ba phần đó **đã có thiết kế** ở tài liệu
[02](../../tai-lieu-ky-thuat/02-thiet-ke-luu-san-pham-thuoc-tinh-bien-the.md) và
[03](../../tai-lieu-ky-thuat/03-thiet-ke-don-vi-va-he-so-quy-doi.md); kế hoạch này làm theo, không thiết kế lại.

Bộ tệp của giai đoạn (theo `.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md` mục 3):

| Tệp | Nội dung |
|---|---|
| `plan.md` (tệp này) | Mục đích, phạm vi, chức năng, xong khi, điểm khác với cách làm hiện tại |
| [`phase-01-du-lieu.md`](phase-01-du-lieu.md) | Bảng và cột, bộ mã, bộ thuộc tính theo phân loại, ánh xạ từ sheet, cách nạp |
| [`phase-02-man-hinh.md`](phase-02-man-hinh.md) | Bảy màn và một đường tra cứu, đối chiếu cột sheet với ô trên màn |
| [`phase-03-kiem-thu.md`](phase-03-kiem-thu.md) | Kịch bản dùng thử |
| [`mockup-san-pham.html`](mockup-san-pham.html) | Bản phác màn, mở bằng trình duyệt |
| [`../../du-lieu/mau-san-pham-san-xuat.json`](../../du-lieu/mau-san-pham-san-xuat.json) | Dữ liệu mẫu đã ánh xạ: 2 mã hàng, 5 vật tư, đơn vị và quy đổi, 14 thuộc tính, 5 bộ thuộc tính, mã theo nhà cung cấp, 2 định mức, 1 tên pháp lý |

## 1. Mục đích

Một mã (thành phẩm hay vật tư) có **đủ tính chất của nó** ở một chỗ, để:

1. Kinh doanh chọn một mã hàng trên yêu cầu sản xuất là phần mềm trả đủ thứ Điều phối cần: tên, thương hiệu, tên pháp lý và
   tình trạng giấy tờ, đơn vị và quy cách thùng, ruột, từng vật tư bao bì kèm số lượng, nơi gia công được phép.
2. Lập định mức thì phần mềm **kiểm ghép** được: chai và nắp cùng cổ, thùng đúng cho chai.
3. Thiếu một vật tư thì **lọc ra vật tư thay thế** theo tính chất.
4. Nhận số liệu của nhà cung cấp, nơi gia công (báo giá, hóa đơn, bảng tồn) thì **đổi được mã và đơn vị bên họ** về mã của
   mình.

Thay cho: sheet *DANH SÁCH TỔNG*, *DM VTBB*, *DM CHAI*, *DM THÙNG*, *DM TÚINHÃN*, *Bang chi tiet dinh muc*, *DM NSX* của tệp
Quản lý nhãn mác và sheet *PHÁP LÝ SẢN PHẨM* của tệp Pháp lý sản phẩm (chung), ở vai trò **tra cứu**. Bộ phận Thiết kế và
Pháp lý vẫn nhập trên sheet cho tới khi màn nhập trên ERP được duyệt dùng; trong lúc đó dữ liệu nạp định kỳ bằng script.

## 2. Phạm vi

| Làm | Không làm ở giai đoạn này |
|---|---|
| Loại mã trên `tab_product` (thành phẩm, vật tư bao bì, nguyên liệu, bán thành phẩm) | Biến thể: gom nhiều mã dưới một mã cha (chỉ thêm cột sẵn, chưa có màn) |
| **Đơn vị tồn và quy đổi** theo từng mã (chai, thùng; cái, cuộn, kg) | Mã vạch theo tầng đóng gói |
| **Thuộc tính theo phân loại** cho năm phân loại: Chai, Nắp, Nhãn và túi, Thùng, Thành phẩm; giá trị tách từ tên vật tư | Thuộc tính cho các phân loại khác (thêm dần bằng dữ liệu, không sửa mã) |
| **Mã theo nhà cung cấp và nơi gia công**, kèm đơn vị và hệ số bên họ | Tự đọc tệp tồn của nơi gia công (thuộc phần Kho) |
| Hồ sơ thành phẩm: thương hiệu, tên pháp lý, lượng ruột, dòng công thức, chung ruột, nơi gia công mặc định, ba trạng thái | Công thức ruột chi tiết, định mức bán thành phẩm |
| Định mức bao bì: thêm loại *Hộp*, *Vật tư khác*, số lượng trên một thành phẩm, nhà máy đóng hàng, **kiểm ghép theo thuộc tính** | Phiên bản định mức, luồng duyệt định mức, bên cung ứng theo dòng |
| Tên pháp lý, giấy tờ và hạn, nơi gia công được phép, thương hiệu được dùng | Hợp đồng thuê tên, chi phí thuê tên, duyệt pháp lý theo đơn |
| Cờ *là nơi gia công* trên nhà cung cấp, kể cả nhà máy riêng | Hồ sơ nơi gia công (phí, chính sách, đánh giá) |
| Đường tra cứu *thẻ sản phẩm* cho yêu cầu sản xuất | Giá, giá vốn |
| Script nạp từ hai tệp Sheets | Màn nhập Excel cho người dùng (dùng công cụ nhập sẵn có nếu kịp) |

[Kế hoạch đợt 1 nền sản phẩm](../261207-dot-1-nen-san-pham/plan.md) (loại mã theo biến thể, đơn vị và quy đổi, mã theo nhà
cung cấp, ô chọn mã nhanh) **đề xuất gộp vào kế hoạch này**: hai bên sửa cùng một bảng, làm một lần một migration thì gọn
hơn. Các bước P1 đến P3 của kế hoạch đó giữ nguyên nội dung và trở thành một phần của bước P1, P3 ở đây.

## 3. Cấu trúc

```
tab_product (mọi mã)
 │   cột thêm: item_role (loại mã) · stock_unit_id (đơn vị tồn) · item_group_id · product_kind, parent_id (để sẵn cho biến thể)
 │
 ├─ tab_product_unit ─────────── quy đổi theo mã: 1 thùng = 20 chai
 ├─ tab_attribute_value ──────── giá trị thuộc tính của mã (cổ chai 45, màu trắng, dài 28 cm)
 │     └─ tab_attribute, _option, _group, _scope, _template(+item), tab_product_attribute_set
 ├─ tab_product_supplier_code ── mã, tên, đơn vị, hệ số bên nhà cung cấp / nơi gia công
 │
 ├─ item_role = thành phẩm ──► tab_product_fg (hồ sơ thành phẩm, 1 – 1)
 │                               ├─ brand_id ────────────► tab_brand (đã có)
 │                               ├─ legal_name_id ───────► tab_legal_name ──┬─ tab_legal_document (giấy tờ, hạn)
 │                               │                                          ├─ tab_legal_name_processor (nơi gia công được phép)
 │                               │                                          └─ tab_legal_name_brand (thương hiệu được dùng)
 │                               └─ default_processor_id ─► tab_supplier (đã có, thêm is_processor, is_internal)
 │
 └─ fg_code ─────────────────► tab_packaging_bom (đã có) ── tab_packaging_bom_part (đã có, thêm qty_per_fg, loại 6 và 7)
                                                              └─ part_code ► tab_product (item_role = vật tư bao bì)
```

Chi tiết cột ở [`phase-01-du-lieu.md`](phase-01-du-lieu.md).

### 3.1 Tính chất nào để ở đâu

Luật chia: **tính chất dùng để tính toán hoặc quyết định nghiệp vụ là cột thật; tính chất mô tả, khác nhau theo phân loại là
thuộc tính.** Thêm một thuộc tính mới là thêm một dòng dữ liệu, không sửa phần mềm.

| Tính chất | Ví dụ | Để ở đâu | Vì sao |
|---|---|---|---|
| Loại mã | Thành phẩm, vật tư bao bì | Cột `item_role` | Quyết định mã được dùng ở đâu |
| Phân loại | Chai, Nhãn, Thuốc trừ bệnh | Cột `item_group_id` | Quyết định bộ thuộc tính |
| Đơn vị tồn | Chai, cái, kg | Cột `stock_unit_id` | Kho đếm theo đơn vị này |
| Quy cách thùng | 1 thùng = 20 chai | Bảng quy đổi theo mã | Đổi thùng ra chai trên đơn và phiếu kho |
| Lượng ruột một đơn vị | 1 l, 500 ml, 80 g | Cột ở hồ sơ thành phẩm (số + đơn vị) | Tính lượng ruột cần cho đơn |
| Dạng và màu ruột | Nước, vàng | Thuộc tính của thành phẩm | Mô tả, dùng để lọc và in |
| Dòng công thức gửi nơi gia công | Dòng V1 | Cột ở hồ sơ thành phẩm | In lên đơn gửi nơi gia công |
| Thương hiệu, tên pháp lý, nơi gia công mặc định | | Cột ở hồ sơ thành phẩm | Nối sang bảng khác |
| Chất liệu, hình dạng, cổ chai, dung tích, trọng lượng, màu, ganty | HDPE, tròn, 45, 1 l, 110 g, trắng | Thuộc tính của chai, nắp | Khác nhau theo phân loại; dùng để ghép và tìm thay thế |
| Dài, rộng, cao, mép dán | 28 × 13 cm | Thuộc tính của nhãn, thùng | Như trên |
| Mã, tên, đơn vị bên nhà cung cấp | | Bảng mã theo nhà cung cấp | Một mã có nhiều nhà cung cấp |
| Vật tư bao bì của thành phẩm | Chai, nắp, nhãn, thùng | Định mức bao bì | Nhiều dòng, có số lượng |
| Giấy tờ và hạn | | Bảng giấy tờ của tên pháp lý | Một tên dùng cho nhiều mã |

## 4. Chức năng

| Mã | Chức năng | Người dùng | ERP đã có | Màn |
|---|---|---|---|---|
| SP-1 | Lọc và xem mã theo **loại mã** | Mọi người | Một phần: có danh sách mã, chưa có loại mã | M1 |
| SP-2 | **Hồ sơ thành phẩm**: thương hiệu, tên pháp lý, lượng ruột, dòng công thức, nơi gia công mặc định, ghi chú thiết kế | Thiết kế, QLDL | Chưa | M2 |
| SP-3 | **Ba nhãn trạng thái** trên mã hàng: kinh doanh, nhãn, pháp lý. Bấm đổi kèm ghi chú, có nhật ký | Thiết kế, Pháp lý, Kinh doanh | Chưa | M2 |
| SP-4 | **Định mức bao bì**: dòng theo loại, số lượng trên một thành phẩm, nhà máy đóng hàng; tra ngược vật tư dùng ở mã nào | Điều phối VTBB, Thiết kế | Một phần: thiếu loại Hộp, Vật tư khác, số lượng | M2, M3 |
| SP-5 | **Tên pháp lý**: giấy tờ và hạn, cảnh báo dưới 180 ngày, nơi gia công được phép, thương hiệu được dùng | Pháp lý | Chưa | M5, M6 |
| SP-6 | **Nơi gia công**: cờ trên nhà cung cấp, nhà máy riêng là một dòng | QLDL | Một phần: có nhà cung cấp | Màn nhà cung cấp sẵn có |
| SP-7 | **Thẻ sản phẩm**: một đường tra cứu trả đủ thông tin và kết quả kiểm cho yêu cầu sản xuất | Hệ thống | Chưa | Khung bên phải của M2 |
| SP-8 | **Chung ruột**: ghi mã hàng dùng chung ruột, xem các mã cùng ruột | Thiết kế, Điều phối | Chưa | M2 |
| SP-9 | **Nạp dữ liệu** từ tệp Quản lý nhãn mác và Pháp lý sản phẩm, chạy lại được, báo dòng lệch | Người quản trị | Một phần: có công cụ nhập định mức | Script |
| SP-10 | **Thuộc tính theo phân loại**: chọn phân loại thì hiện đúng bộ ô; ô số có chọn đơn vị; lọc danh sách theo thuộc tính | Thiết kế, Điều phối VTBB | Chưa (đã có thiết kế) | M1, M2, M4, M7 |
| SP-11 | **Đơn vị và quy đổi**: đơn vị tồn của mã; quy đổi theo mã (thùng, cuộn, can); chặn số lẻ với đơn vị đếm | Thiết kế, Kho | Chưa (đã có thiết kế) | M2, M4 |
| SP-12 | **Mã theo nhà cung cấp, nơi gia công**: mã, tên, đơn vị, hệ số bên họ; tra ngược từ mã bên họ | QLDL, Thu mua | Chưa (đã có thiết kế) | M2, M4 |
| SP-13 | **Kiểm ghép vật tư** trên định mức: chai và nắp cùng cổ, thùng đúng dung tích và số chai; lệch thì cảnh báo | Điều phối VTBB | Chưa | M2 |
| SP-14 | **Tìm vật tư thay thế**: từ một vật tư, lọc các mã cùng phân loại khớp các thuộc tính chính | Điều phối VTBB | Chưa | M1, M4 |

## 5. Xong khi

1. Nạp đủ dữ liệu từ hai tệp; báo cáo nạp ghi số dòng vào, số dòng bỏ và lý do.
2. Gõ một mã hàng bất kỳ đang có đơn (97 đơn đang chạy) thì thẻ sản phẩm trả đủ tên pháp lý, quy cách thùng, chai, nắp, nhãn,
   thùng và nơi gia công, khớp với dòng tương ứng trên sheet điều phối.
3. Mọi mã chai, nắp, nhãn, thùng đang nằm trong định mức có giá trị cho các thuộc tính chính của phân loại mình; dòng máy
   tách không chắc được đánh dấu để Thiết kế soát.
4. Lọc *chai cổ 45, 1 lít* ra đúng các mã chai đó; định mức có chai và nắp lệch cổ hiện cảnh báo.
5. Người của Thiết kế và Pháp lý đổi được trạng thái nhãn, pháp lý trên màn và thấy nhật ký.
6. Phân hệ Thu mua đang chạy **không đổi hành vi** (bài kiểm cũ xanh).

## 6. Khác với cách làm hiện tại

| # | Hiện tại trên sheet | Trên ERP | Cần phòng xác nhận |
|---|---|---|---|
| 1 | Mã hàng, định mức, pháp lý nằm ở ba sheet, nối bằng công thức và gõ lại tên | Một mã hàng trỏ thẳng tới tên pháp lý và định mức | Không |
| 2 | Tên pháp lý trên sheet nhãn mác là chữ gõ tay, lệch chữ hoa và khoảng trắng với sheet pháp lý | Chọn từ danh mục tên pháp lý | Danh sách tên không khớp sau khi nạp |
| 3 | Hai sheet ghi khác nhau về cùng một mã (ví dụ loại thùng của một mã) | Định mức là nguồn duy nhất về vật tư | Sheet nào đúng khi lệch |
| 4 | *Lấy nhãn chính dán thùng* ghi bằng chữ | Dòng định mức loại nhãn dán thùng trỏ cùng mã nhãn, số lượng 1 chia quy cách thùng | Có |
| 5 | Sheet danh sách tổng còn cột tồn đầu kỳ, phát sinh từ 2019 | Bỏ; tồn thuộc phần Kho | Không |
| 6 | Trạng thái nhãn, pháp lý nằm rải ở nhiều cột ghi chú | Ba nhãn trạng thái có danh sách giá trị cố định và nhật ký | Danh sách giá trị ở phase-01 mục 3 |
| 7 | Hai mã hàng chỉ khác nhãn hoặc thùng là hai mã rời | Vẫn là hai mã rời, thêm ô *chung ruột với*. Chưa gom thành biến thể | Có (vòng 3 câu 3.11) |
| 8 | Nơi gia công ghi bằng tên viết tắt gõ tay | Chọn từ nhà cung cấp có cờ nơi gia công | Bảng tên viết tắt |
| 9 | Tính chất của vật tư dính trong tên (*Chai HDPE tròn cổ 45 1 lít 110g trắng*) | Tách thành thuộc tính từng ô; tên vẫn giữ nguyên | Giá trị máy tách không chắc |
| 10 | Chất liệu bao bì, chất liệu nhãn, loại thùng gõ lại ở dòng của mã hàng | Không gõ lại: đọc từ thuộc tính của vật tư trong định mức | Không |
| 11 | Quy cách thùng ghi ở hai sheet | Một nguồn: quy đổi đơn vị của mã (1 thùng = n) | Không |
| 12 | Mã bên nơi gia công nằm ở sheet riêng, đối chiếu bằng tay | Bảng mã theo nhà cung cấp, tra ngược được | Ai nhập và duyệt cặp mã |

## 7. Thứ tự làm

| Bước | Việc | Tệp |
|---|---|---|
| P1 | Bảng, cột, bộ mã, migration (gồm phần của đợt nền sản phẩm) | phase-01 mục 1 đến 3 |
| P2 | Danh mục đơn vị, từ điển thuộc tính và năm bộ theo phân loại (nạp bằng script, không để trong seed) | phase-01 mục 4 |
| P3 | Script nạp mã, hồ sơ, định mức, pháp lý; script tách thuộc tính từ tên; chạy trên bản sao, sửa lệch | phase-01 mục 5, 6 |
| P4 | Đường tra cứu thẻ sản phẩm và các đường đọc, ghi | phase-01 mục 7 |
| P5 | Màn M1 đến M7 theo bản phác đã duyệt | phase-02 |
| P6 | Dùng thử theo kịch bản, sửa | phase-03 |

## 8. Điều cần chốt

| # | Điều cần chốt | Ai chốt |
|---|---|---|
| 1 | Duyệt gộp kế hoạch đợt 1 nền sản phẩm vào kế hoạch này | Chủ dự án |
| 2 | Hồ sơ thành phẩm để ở bảng riêng `tab_product_fg` (đề xuất) hay thêm cột thẳng vào `tab_product` | Chủ dự án, người giữ phần Mặt hàng |
| 3 | Danh sách giá trị của ba nhãn trạng thái | Thiết kế, Pháp lý |
| 4 | Sheet nào đúng khi danh sách tổng và định mức lệch nhau | Thiết kế |
| 5 | Ai được sửa hồ sơ thành phẩm, định mức, thuộc tính, tên pháp lý trên ERP | Phòng Sản xuất |
| 6 | Mã gia công cho khách: tên khách nằm trong tên mã; có tách khách hàng thành ô riêng không | Kinh doanh |
| 7 | Bộ thuộc tính của năm phân loại (phase-01 mục 4) đã đủ chưa, danh sách lựa chọn (cổ chai, màu, chất liệu) | Thiết kế, Điều phối VTBB |
| 8 | Đơn vị tồn: 94 % mã cũ đang trống đơn vị; duyệt cách điền (đề xuất theo phân loại, phòng soát) | Thu mua, Thiết kế |
| 9 | Ai nhập và ai duyệt cặp mã của mình với mã nhà cung cấp, nơi gia công | Phòng Sản xuất (vòng 2 câu 2.3, 2.4) |

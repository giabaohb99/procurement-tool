# Kế hoạch: phần Sản phẩm cho Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.4 | 09/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án duyệt | Cấp số CR khi bắt đầu làm |

Trạng thái kế hoạch: **chờ duyệt**.

Bản 0.3 làm gọn theo góp ý của chủ dự án ngày 09/12:

1. **Không có bảng hồ sơ thành phẩm riêng.** Các ô của thành phẩm nằm ngay trên bảng sản phẩm.
2. **Chưa làm bộ tính chất theo phân loại.** Mỗi mã có tính chất nào thì hiện ô đó.
3. **Người dùng không thấy chữ *thuộc tính*.** Cổ chai, dung tích, màu sắc là các ô bình thường của mã.
4. **Quy cách thùng là một số mặc định.** Phần mềm chỉ điền sẵn; người dùng tự nhập số lượng và sửa quy cách trên từng chứng
   từ.
5. **Ruột là một dòng của định mức**, không phải ô của mã hàng: một chai cần bao nhiêu ruột.
6. **Nơi gia công không nằm trên mã hàng**: nhà máy đóng hàng ở định mức, danh sách được phép ở tên pháp lý, nơi làm thật
   chọn trên từng yêu cầu sản xuất.

Bộ tệp của giai đoạn (theo `.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md` mục 3):

| Tệp | Nội dung |
|---|---|
| `plan.md` (tệp này) | Mục đích, phạm vi, chức năng, xong khi, điểm khác với cách làm hiện tại |
| [`phase-01-du-lieu.md`](phase-01-du-lieu.md) | 12 bảng chia năm cụm, sơ đồ, ánh xạ tệp dữ liệu mẫu vào bảng, cột, cách nạp |
| [`phase-02-man-hinh.md`](phase-02-man-hinh.md) | Sáu màn và một đường tra cứu, đối chiếu cột sheet với ô trên màn |
| [`phase-03-kiem-thu.md`](phase-03-kiem-thu.md) | Kịch bản dùng thử |
| [`mockup-san-pham.html`](mockup-san-pham.html) | Bản phác màn, mở bằng trình duyệt |
| [`../../du-lieu/mau-san-pham-san-xuat.json`](../../du-lieu/mau-san-pham-san-xuat.json) | Dữ liệu mẫu đã ánh xạ: 2 mã hàng, 5 vật tư, 14 tính chất và giá trị, mã theo nhà cung cấp, 2 định mức, 1 tên pháp lý |

## 1. Mục đích

Một mã (thành phẩm hay vật tư) có **đủ thông tin của nó** ở một chỗ, để:

1. Kinh doanh chọn một mã hàng trên yêu cầu sản xuất là phần mềm trả đủ thứ Điều phối cần: tên, thương hiệu, tên pháp lý và
   tình trạng giấy tờ, đơn vị và quy cách thùng, ruột, từng vật tư bao bì kèm số lượng, nơi gia công được phép.
2. Lập định mức thì phần mềm **kiểm ghép** được: chai và nắp cùng cổ, thùng đúng cho chai.
3. Thiếu một vật tư thì **lọc ra vật tư thay thế** theo cổ chai, dung tích, màu.
4. Nhận số liệu của nhà cung cấp, nơi gia công thì **đổi được mã bên họ** về mã của mình.

Thay cho: sheet *DANH SÁCH TỔNG*, *DM VTBB*, *DM CHAI*, *DM THÙNG*, *DM TÚINHÃN*, *Bang chi tiet dinh muc*, *DM NSX* của tệp
Quản lý nhãn mác và sheet *PHÁP LÝ SẢN PHẨM* của tệp Pháp lý sản phẩm (chung), ở vai trò **tra cứu**. Bộ phận Thiết kế và
Pháp lý vẫn nhập trên sheet cho tới khi màn nhập trên ERP được duyệt dùng; trong lúc đó dữ liệu nạp định kỳ bằng script.

## 2. Phạm vi

| Làm | Để sau (đã có thiết kế, bật lên không đổi bảng đã làm) |
|---|---|
| Loại mã trên bảng sản phẩm; thương hiệu, tên pháp lý, ba nhãn trạng thái của thành phẩm nằm cùng bảng | Biến thể (gom nhiều mã dưới một mã cha) |
| **Tính chất của mã**: cổ chai, dung tích, màu, chất liệu, kích thước, dạng và màu ruột; lọc danh sách theo tính chất | Bộ tính chất bắt buộc theo phân loại; chọn đơn vị trên ô số |
| **Quy cách thùng mặc định** trên mã hàng; chứng từ điền sẵn, người dùng sửa được | Quy đổi nhiều đơn vị theo mã (can, cuộn, kg) |
| **Mã theo nhà cung cấp và nơi gia công** | Tự đọc tệp tồn của nơi gia công (thuộc phần Kho) |
| Định mức: thêm dòng **Ruột**, loại *Hộp*, *Vật tư khác*, số lượng trên một thành phẩm, nhà máy đóng hàng, kiểm ghép | Phiên bản định mức, luồng duyệt, bên cung ứng theo dòng |
| Tên pháp lý, giấy tờ và hạn, nơi gia công được phép, thương hiệu được dùng | Hợp đồng thuê tên, chi phí thuê tên, duyệt pháp lý theo đơn |
| Cờ *là nơi gia công* trên nhà cung cấp, kể cả nhà máy riêng | Hồ sơ nơi gia công (phí, chính sách, đánh giá) |
| Đường tra cứu *thẻ sản phẩm* cho yêu cầu sản xuất | Công thức ruột chi tiết, giá, giá vốn |
| Script nạp từ hai tệp Sheets | Màn nhập Excel cho người dùng |

[Kế hoạch đợt 1 nền sản phẩm](../261207-dot-1-nen-san-pham/plan.md) (biến thể, quy đổi nhiều đơn vị, ô chọn mã nhanh) **giữ
riêng, làm sau**; kế hoạch này chỉ lấy của nó phần *mã theo nhà cung cấp*.

## 3. Cấu trúc

```
tab_product (mọi mã; thêm cột loại mã, thương hiệu, tên pháp lý, ba nhãn trạng thái)
 │
 ├─ tab_attribute_value ──────── tính chất của mã (cổ chai 45, màu trắng, dài 28 cm)
 │     └─ tab_attribute, tab_attribute_option  (danh sách tính chất và lựa chọn)
 ├─ tab_product_supplier_code ── mã, tên, đơn vị, hệ số bên nhà cung cấp / nơi gia công
 │
 ├─ brand_id ──────────────────► tab_brand (đã có)
 ├─ legal_name_id ─────────────► tab_legal_name ──┬─ tab_legal_document (giấy tờ, hạn)
 │                                                ├─ tab_legal_name_processor (nơi gia công được phép)
 │                                                └─ tab_legal_name_brand (thương hiệu được dùng)
 │
 └─ fg_code ───────────────────► tab_packaging_bom (đã có; quy cách thùng mặc định, nhà máy đóng hàng ► tab_supplier)
                                   └─ tab_packaging_bom_part (đã có; thêm dòng RUỘT, hộp, vật tư khác, số lượng)

tab_supplier (đã có, thêm cờ nơi gia công, nhà máy riêng)
```

**12 bảng: 4 bảng đã có thêm cột, 8 bảng mới.** Chi tiết ở [`phase-01-du-lieu.md`](phase-01-du-lieu.md).

### 3.1 Thông tin nào để ở đâu

Luật chia: **thông tin dùng để tính toán hoặc quyết định nghiệp vụ là cột thật; thông tin mô tả, mã này có mã kia không, là
tính chất.** Thêm một tính chất mới là thêm một dòng dữ liệu, không sửa phần mềm. Trên màn, cả hai loại đều là **ô bình
thường**; người dùng không cần phân biệt.

| Thông tin | Ví dụ | Để ở đâu | Vì sao |
|---|---|---|---|
| Loại mã | Thành phẩm, vật tư bao bì | Cột của bảng sản phẩm | Quyết định mã được dùng ở đâu |
| Đơn vị | Chai, cái, kg | Cột của bảng sản phẩm (đã có) | Kho đếm theo đơn vị này |
| Quy cách thùng mặc định | 20 chai một thùng | Định mức bao bì (đã có) | Điền sẵn trên chứng từ |
| Quy cách sản phẩm | 1L, 500ml, 80gr | Cột của bảng sản phẩm (đã có) | Thông tin của chính mã |
| Thương hiệu, tên pháp lý | | Cột của bảng sản phẩm | Thông tin của chính mã hàng |
| Lượng ruột, dòng công thức, chung ruột | 1 l một chai, Dòng V1 | **Dòng ruột của định mức** | Ruột là thứ cấu thành như chai, nắp |
| Nơi gia công | Hà Long | **Định mức** (nhà máy đóng hàng), **tên pháp lý** (nơi được phép), **yêu cầu sản xuất** (nơi làm thật) | Một mã làm được ở nhiều nơi |
| Dạng và màu ruột | Nước, vàng | Tính chất | Mô tả, dùng để lọc và in |
| Chất liệu, hình dạng, cổ chai, dung tích, trọng lượng, màu, ganty | HDPE, tròn, 45, 1000 ml, 110 g, trắng | Tính chất | Mã có mã không; dùng để ghép và tìm thay thế |
| Dài, rộng, cao, mép dán | 28 × 13 cm | Tính chất | Như trên |
| Mã, tên, đơn vị bên nhà cung cấp | | Bảng mã theo nhà cung cấp | Một mã có nhiều nhà cung cấp |
| Vật tư bao bì của thành phẩm | Chai, nắp, nhãn, thùng | Định mức bao bì | Nhiều dòng, có số lượng |
| Giấy tờ và hạn | | Bảng giấy tờ của tên pháp lý | Một tên dùng cho nhiều mã |

## 4. Chức năng

| Mã | Chức năng | Người dùng | ERP đã có | Màn |
|---|---|---|---|---|
| SP-1 | Lọc và xem mã theo **loại mã** | Mọi người | Một phần | M1 |
| SP-2 | **Thông tin thành phẩm**: thương hiệu, tên pháp lý, quy cách, quy cách thùng mặc định, ghi chú thiết kế | Thiết kế, QLDL | Chưa | M2 |
| SP-3 | **Ba nhãn trạng thái** trên mã hàng: kinh doanh, nhãn, pháp lý. Bấm đổi kèm ghi chú, có nhật ký | Thiết kế, Pháp lý, Kinh doanh | Chưa | M2 |
| SP-4 | **Định mức**: dòng ruột và các dòng bao bì theo loại, số lượng trên một thành phẩm, nhà máy đóng hàng; tra ngược vật tư dùng ở mã nào | Điều phối VTBB, Thiết kế | Một phần | M2, M3 |
| SP-5 | **Tên pháp lý**: giấy tờ và hạn, cảnh báo dưới 180 ngày, nơi gia công được phép, thương hiệu được dùng | Pháp lý | Chưa | M5, M6 |
| SP-6 | **Nơi gia công**: cờ trên nhà cung cấp, nhà máy riêng là một dòng | QLDL | Một phần | Màn nhà cung cấp sẵn có |
| SP-7 | **Thẻ sản phẩm**: một đường tra cứu trả đủ thông tin và kết quả kiểm cho yêu cầu sản xuất | Hệ thống | Chưa | Khung bên phải của M2 |
| SP-8 | **Chung ruột**: trên dòng ruột của định mức ghi mã hàng cùng ruột; xem các mã cùng ruột | Thiết kế, Điều phối | Chưa | M2 |
| SP-9 | **Nạp dữ liệu** từ tệp Quản lý nhãn mác và Pháp lý sản phẩm, chạy lại được, báo dòng lệch | Người quản trị | Một phần | Script |
| SP-10 | **Tính chất của mã**: các ô cổ chai, dung tích, màu, chất liệu, kích thước ngay trong thông tin của mã; thêm ô khi cần; lọc danh sách theo các ô đó | Thiết kế, Điều phối VTBB | Chưa | M1, M2, M4 |
| SP-11 | **Quy cách thùng mặc định**: một số trên mã hàng; chứng từ điền sẵn, người dùng sửa quy cách và số lượng của lần đó | Thiết kế, Kinh doanh, Kho | Một phần (đã có ở định mức) | M2 |
| SP-12 | **Mã theo nhà cung cấp, nơi gia công**: mã, tên, đơn vị, hệ số bên họ; tra ngược từ mã bên họ | QLDL, Thu mua | Chưa | M2, M4 |
| SP-13 | **Kiểm ghép vật tư** trên định mức: chai và nắp cùng cổ, thùng đúng dung tích và số chai; lệch thì cảnh báo | Điều phối VTBB | Chưa | M2 |
| SP-14 | **Tìm vật tư thay thế**: từ một vật tư, lọc các mã cùng phân loại khớp cổ chai, dung tích, số chai một thùng | Điều phối VTBB | Chưa | M1, M4 |

## 5. Xong khi

1. Nạp đủ dữ liệu từ hai tệp; báo cáo nạp ghi số dòng vào, số dòng bỏ và lý do.
2. Gõ một mã hàng bất kỳ đang có đơn (97 đơn đang chạy) thì thẻ sản phẩm trả đủ tên pháp lý, quy cách thùng, chai, nắp, nhãn,
   thùng và nơi gia công, khớp với dòng tương ứng trên sheet điều phối.
3. Mọi mã chai, nắp, nhãn, thùng đang nằm trong định mức có cổ chai, dung tích hoặc kích thước; dòng máy tách không chắc nằm
   trong báo cáo để Thiết kế soát.
4. Lọc *chai cổ 45, 1000 ml* ra đúng các mã chai đó; định mức có chai và nắp lệch cổ hiện cảnh báo.
5. Người của Thiết kế và Pháp lý đổi được trạng thái nhãn, pháp lý trên màn và thấy nhật ký.
6. Phân hệ Thu mua đang chạy **không đổi hành vi** (bài kiểm cũ xanh).

## 6. Khác với cách làm hiện tại

| # | Hiện tại trên sheet | Trên ERP | Cần phòng xác nhận |
|---|---|---|---|
| 1 | Mã hàng, định mức, pháp lý nằm ở ba sheet, nối bằng công thức và gõ lại tên | Một mã hàng trỏ thẳng tới tên pháp lý và định mức | Không |
| 2 | Tên pháp lý trên sheet nhãn mác là chữ gõ tay, lệch với sheet pháp lý | Chọn từ danh mục tên pháp lý | Danh sách tên không khớp sau khi nạp |
| 3 | Hai sheet ghi khác nhau về cùng một mã (ví dụ loại thùng của một mã) | Định mức là nguồn duy nhất về vật tư | Sheet nào đúng khi lệch |
| 4 | *Lấy nhãn chính dán thùng* ghi bằng chữ | Dòng định mức loại nhãn dán thùng trỏ cùng mã nhãn, số lượng 1 chia quy cách thùng | Có |
| 5 | Sheet danh sách tổng còn cột tồn đầu kỳ, phát sinh từ 2019 | Bỏ; tồn thuộc phần Kho | Không |
| 6 | Trạng thái nhãn, pháp lý nằm rải ở nhiều cột ghi chú | Ba nhãn trạng thái có danh sách giá trị cố định và nhật ký | Danh sách giá trị ở phase-01 mục 3 |
| 7 | Hai mã hàng chỉ khác nhãn hoặc thùng là hai mã rời | Vẫn là hai mã rời, thêm ô *chung ruột với* | Có (vòng 3 câu 3.11) |
| 8 | Nơi gia công ghi bằng tên viết tắt gõ tay | Chọn từ nhà cung cấp có cờ nơi gia công | Bảng tên viết tắt |
| 9 | Cổ chai, dung tích, màu dính trong tên vật tư | Tách thành từng ô; tên vẫn giữ nguyên | Giá trị máy tách không chắc |
| 10 | Chất liệu bao bì, chất liệu nhãn, loại thùng gõ lại ở dòng của mã hàng | Không gõ lại: xem ở vật tư trong định mức | Không |
| 11 | Quy cách thùng ghi ở hai sheet, coi là cố định | Một số mặc định trên mã hàng; chứng từ sửa được theo từng lần | Có đơn nào đóng khác quy cách mặc định không |
| 12 | Mã bên nơi gia công nằm ở sheet riêng, đối chiếu bằng tay | Bảng mã theo nhà cung cấp, tra ngược được | Ai nhập và duyệt cặp mã |

## 7. Thứ tự làm

| Bước | Việc | Tệp |
|---|---|---|
| P1 | Bảng, cột, bộ mã, migration | phase-01 mục 1 đến 3 |
| P2 | Danh sách tính chất ban đầu (nạp bằng script, không để trong seed) | phase-01 mục 4 |
| P3 | Script nạp mã, định mức, pháp lý; tách tính chất từ tên; chạy trên bản sao, sửa lệch | phase-01 mục 6, 7 |
| P4 | Đường tra cứu thẻ sản phẩm và các đường đọc, ghi | phase-01 mục 8 |
| P5 | Màn M1 đến M6 theo bản phác đã duyệt | phase-02 |
| P6 | Dùng thử theo kịch bản, sửa | phase-03 |

## 8. Điều cần chốt

| # | Điều cần chốt | Ai chốt |
|---|---|---|
| 1 | Duyệt cấu trúc 12 bảng và bản phác | Chủ dự án |
| 2 | Danh sách giá trị của ba nhãn trạng thái | Thiết kế, Pháp lý |
| 3 | Sheet nào đúng khi danh sách tổng và định mức lệch nhau | Thiết kế |
| 4 | Ai được sửa thông tin thành phẩm, định mức, tên pháp lý trên ERP | Phòng Sản xuất |
| 5 | Mã gia công cho khách: tên khách nằm trong tên mã; có tách khách hàng thành ô riêng không | Kinh doanh |
| 6 | Danh sách tính chất ban đầu (phase-01 mục 4) và các lựa chọn (cổ chai, màu, chất liệu) | Thiết kế, Điều phối VTBB |
| 7 | Ai nhập và ai duyệt cặp mã của mình với mã nhà cung cấp, nơi gia công | Phòng Sản xuất (vòng 2 câu 2.3, 2.4) |

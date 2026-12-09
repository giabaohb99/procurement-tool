# Kế hoạch: phần Sản phẩm cho Sản xuất gia công

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 09/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án duyệt | Cấp số CR khi bắt đầu làm |

Trạng thái kế hoạch: **chờ duyệt**.

Bộ tệp của giai đoạn (theo `.claude/rules/san-xuat-tai-lieu-va-thiet-ke.md` mục 3):

| Tệp | Nội dung |
|---|---|
| `plan.md` (tệp này) | Mục đích, phạm vi, chức năng, xong khi, điểm khác với cách làm hiện tại |
| [`phase-01-du-lieu.md`](phase-01-du-lieu.md) | Bảng và cột, bộ mã, ánh xạ từ sheet, cách nạp |
| [`phase-02-man-hinh.md`](phase-02-man-hinh.md) | Năm màn và một đường tra cứu, đối chiếu cột sheet với ô trên màn |
| [`phase-03-kiem-thu.md`](phase-03-kiem-thu.md) | Kịch bản dùng thử |
| `mockup-san-pham.html` | Bản phác màn, mở bằng trình duyệt |
| [`../../du-lieu/mau-san-pham-san-xuat.json`](../../du-lieu/mau-san-pham-san-xuat.json) | Dữ liệu mẫu đã ánh xạ: 2 mã hàng, 5 vật tư, 2 định mức, 1 tên pháp lý |

## 1. Mục đích

Khi Kinh doanh chọn **một mã hàng** trên yêu cầu sản xuất, phần mềm tự trả đủ những gì Điều phối cần: tên, thương hiệu, tên
pháp lý và tình trạng giấy tờ, quy cách, quy cách thùng, ruột (màu, dòng công thức), từng vật tư bao bì kèm số lượng, nơi gia
công được phép. Phần Sản phẩm chỉ làm **đủ cho việc đó**; thuộc tính, biến thể, công thức ruột chi tiết, giá làm sau.

Thay cho: sheet *DANH SÁCH TỔNG*, *DM VTBB*, *Bang chi tiet dinh muc*, *DM NSX* của tệp Quản lý nhãn mác và sheet *PHÁP LÝ
SẢN PHẨM* của tệp Pháp lý sản phẩm (chung), ở vai trò **tra cứu**. Bộ phận Thiết kế và Pháp lý vẫn nhập liệu trên sheet cho
tới khi màn nhập trên ERP được duyệt dùng; trong lúc đó dữ liệu nạp định kỳ bằng script.

## 2. Phạm vi

| Làm | Không làm ở giai đoạn này |
|---|---|
| Loại mã trên `tab_product` (thành phẩm, vật tư bao bì, nguyên liệu, bán thành phẩm) | Thuộc tính và lựa chọn, biến thể (thiết kế đã có ở tài liệu 02, làm sau) |
| Hồ sơ thành phẩm: thương hiệu, tên pháp lý, ruột, nơi gia công mặc định, ba trạng thái | Công thức ruột chi tiết, định mức bán thành phẩm |
| Định mức bao bì: thêm loại *Hộp*, *Vật tư khác*, số lượng trên một thành phẩm, nhà máy đóng hàng | Phiên bản định mức, luồng duyệt định mức, bên cung ứng theo dòng |
| Tên pháp lý, giấy tờ và hạn, nơi gia công được phép, thương hiệu được dùng | Hợp đồng thuê tên, chi phí thuê tên, luồng duyệt pháp lý theo đơn |
| Cờ *là nơi gia công* trên nhà cung cấp, kể cả nhà máy riêng | Hồ sơ nơi gia công (phí, chính sách, đánh giá) |
| Đường tra cứu *thẻ sản phẩm* cho yêu cầu sản xuất | Giá, giá vốn |
| Script nạp từ hai tệp Sheets | Màn nhập Excel cho người dùng (dùng công cụ nhập sẵn có nếu kịp) |

Đơn vị và quy đổi, mã theo nhà cung cấp nằm ở [kế hoạch đợt 1 nền sản phẩm](../261207-dot-1-nen-san-pham/plan.md). Hai kế
hoạch không đụng cột của nhau; làm cái nào trước là điều cần chốt số 1.

## 3. Cấu trúc

```
tab_product (mọi mã, thêm cột item_role)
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

## 4. Chức năng

| Mã | Chức năng | Người dùng | ERP đã có | Màn |
|---|---|---|---|---|
| SP-1 | Lọc và xem mã theo **loại mã** | Mọi người | Một phần: có danh sách mã, chưa có loại mã | M1 |
| SP-2 | **Hồ sơ thành phẩm**: xem và sửa thương hiệu, tên pháp lý, quy cách, ruột, nơi gia công mặc định, ghi chú thiết kế | Thiết kế, QLDL | Chưa | M2 |
| SP-3 | **Ba nhãn trạng thái** trên mã hàng: kinh doanh, nhãn, pháp lý. Bấm đổi kèm ghi chú, có nhật ký | Thiết kế (nhãn), Pháp lý (pháp lý), Kinh doanh (kinh doanh) | Chưa | M2 |
| SP-4 | **Định mức bao bì**: dòng theo loại, số lượng trên một thành phẩm, nhà máy đóng hàng; tra ngược vật tư dùng ở mã nào | Điều phối VTBB, Thiết kế | Một phần: thiếu loại Hộp, Vật tư khác, số lượng | M2 (tab), M3 |
| SP-5 | **Tên pháp lý**: danh sách, giấy tờ và hạn, cảnh báo dưới 180 ngày, nơi gia công được phép, thương hiệu được dùng, mã hàng đang dùng | Pháp lý | Chưa | M4, M5 |
| SP-6 | **Nơi gia công**: cờ trên nhà cung cấp, nhà máy riêng là một dòng | QLDL | Một phần: có nhà cung cấp | Màn nhà cung cấp sẵn có |
| SP-7 | **Thẻ sản phẩm**: một đường tra cứu trả đủ thông tin và bốn kết quả kiểm cho yêu cầu sản xuất | Hệ thống | Chưa | (API) |
| SP-8 | **Chung ruột**: ghi mã hàng dùng chung ruột, xem các mã cùng ruột | Thiết kế, Điều phối | Chưa | M2 |
| SP-9 | **Nạp dữ liệu** từ tệp Quản lý nhãn mác và Pháp lý sản phẩm, chạy lại được, báo dòng lệch | Người quản trị | Một phần: có công cụ nhập định mức | Script |

## 5. Xong khi

1. Nạp đủ dữ liệu từ hai tệp; báo cáo nạp ghi số dòng vào, số dòng bỏ và lý do.
2. Gõ một mã hàng bất kỳ đang có đơn (97 đơn đang chạy) thì thẻ sản phẩm trả đủ tên pháp lý, quy cách thùng, chai, nắp, nhãn,
   thùng và nơi gia công, khớp với dòng tương ứng trên sheet điều phối.
3. Người của Thiết kế và Pháp lý đổi được trạng thái nhãn, pháp lý trên màn và thấy nhật ký.
4. Phân hệ Thu mua đang chạy **không đổi hành vi** (bài kiểm cũ xanh).

## 6. Khác với cách làm hiện tại

| # | Hiện tại trên sheet | Trên ERP | Cần phòng xác nhận |
|---|---|---|---|
| 1 | Mã hàng, định mức, pháp lý nằm ở ba sheet, nối bằng công thức và gõ lại tên | Một mã hàng trỏ thẳng tới tên pháp lý và định mức | Không |
| 2 | Tên pháp lý trên sheet nhãn mác là chữ gõ tay, lệch chữ hoa và khoảng trắng với sheet pháp lý | Chọn từ danh mục tên pháp lý | Danh sách tên không khớp sau khi nạp |
| 3 | Hai sheet ghi khác nhau về cùng một mã (ví dụ loại thùng của một mã) | Định mức là nguồn duy nhất về vật tư; cột mô tả ở hồ sơ chỉ để đọc | Sheet nào đúng khi lệch |
| 4 | *Lấy nhãn chính dán thùng* ghi bằng chữ | Dòng định mức loại nhãn dán thùng trỏ cùng mã nhãn, số lượng 1 chia quy cách thùng | Có |
| 5 | Sheet danh sách tổng còn cột tồn đầu kỳ, phát sinh từ 2019 | Bỏ; tồn thuộc phần Kho | Không |
| 6 | Trạng thái nhãn, pháp lý nằm rải ở nhiều cột ghi chú | Ba nhãn trạng thái có danh sách giá trị cố định và nhật ký | Danh sách giá trị ở phase-01 mục 3 |
| 7 | Hai mã hàng chỉ khác nhãn hoặc thùng là hai mã rời | Vẫn là hai mã rời, thêm ô *chung ruột với* để gom khi xem. Chưa gom thành biến thể | Có (vòng 3 câu 3.11) |
| 8 | Nơi gia công ghi bằng tên viết tắt gõ tay | Chọn từ nhà cung cấp có cờ nơi gia công | Bảng tên viết tắt |

## 7. Thứ tự làm

| Bước | Việc | Tệp |
|---|---|---|
| P1 | Bảng, cột, bộ mã, migration | phase-01 mục 1 đến 3 |
| P2 | Script nạp, chạy trên bản sao dữ liệu, sửa lệch | phase-01 mục 4, 5 |
| P3 | Đường tra cứu thẻ sản phẩm và các đường đọc, ghi | phase-01 mục 6 |
| P4 | Màn M1 đến M5 theo bản phác đã duyệt | phase-02 |
| P5 | Dùng thử theo kịch bản, sửa | phase-03 |

## 8. Điều cần chốt

| # | Điều cần chốt | Ai chốt |
|---|---|---|
| 1 | Làm kế hoạch này trước hay sau đợt 1 nền sản phẩm (đơn vị, quy đổi, mã nhà cung cấp) | Chủ dự án |
| 2 | Hồ sơ thành phẩm để ở bảng riêng `tab_product_fg` (đề xuất) hay thêm cột thẳng vào `tab_product` | Chủ dự án, người giữ phần Mặt hàng |
| 3 | Danh sách giá trị của ba nhãn trạng thái | Thiết kế, Pháp lý |
| 4 | Sheet nào đúng khi danh sách tổng và định mức lệch nhau | Thiết kế |
| 5 | Ai được sửa hồ sơ thành phẩm, định mức, tên pháp lý trên ERP | Phòng Sản xuất |
| 6 | Mã gia công cho khách: tên khách nằm trong tên mã; có tách khách hàng thành ô riêng không | Kinh doanh |

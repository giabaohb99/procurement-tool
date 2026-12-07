# Bản đồ sản phẩm: dữ liệu gồm gì, quy trình nào đụng tới

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.1 | 07/12/2026 | NSU209 (A1 Điều phối) | Nháp, chờ chủ dự án đọc | — |

Bản rút gọn để đọc nhanh: một sản phẩm của phòng Sản xuất gồm những khối dữ liệu nào, quy trình nào tạo ra hoặc dùng khối đó,
và ERP hiện đã có tới đâu. Chi tiết ở [`../chuc-nang/11-san-pham.md`](../chuc-nang/11-san-pham.md),
[`../chuc-nang/12-kho.md`](../chuc-nang/12-kho.md), kết quả vòng 1 ở
[`22-ket-qua-phong-van-vong-1-san-pham-kho.md`](22-ket-qua-phong-van-vong-1-san-pham-kho.md). Mô hình bảng sản phẩm hiện có của
ERP ở [`../../mat-hang/tai-lieu-ky-thuat/mo-hinh-du-lieu-san-pham.md`](../../mat-hang/tai-lieu-ky-thuat/mo-hinh-du-lieu-san-pham.md).

Cột *ERP đã có*: **Có** là bảng và màn đã chạy; **Một phần** là có bảng của Thu mua nhưng thiếu trường Sản xuất cần; **Chưa** là
chưa có gì.

## 1. Một sản phẩm gồm tám khối dữ liệu

```
Mã hàng hóa HH (thành phẩm)
 ├─ 1. Danh mục mã        mã, tên nội bộ, mã và tên thuế, loại, thương hiệu, mã gốc (mã hậu tố)
 ├─ 2. Công thức          dòng V, màu, hàm lượng, tỷ trọng  ->  ra mã bán thành phẩm (ruột)
 ├─ 3. Định mức           BTP · vật tư bao bì · thành phẩm · thuế; nhiều phiên bản, khác nhau theo nơi gia công
 ├─ 4. Nơi gia công       ai làm mã này, mã của họ, quy đổi đơn vị, phí gia công, hợp đồng
 ├─ 5. Giá                giá nhập theo lô · giá vốn ba lúc · giá thành phẩm · GVKD
 ├─ 6. Tồn kho            kho + công ty + thương hiệu + mã + tình trạng (+ lô cho NL / BTP)
 ├─ 7. Chất lượng         tiêu chí, kết quả Lab, CAS, hạn dùng
 └─ 8. Nhãn mác           mockup, cọc nhãn, mẫu cho tặng, khảo sát công nghệ
```

| # | Khối | Gồm gì | Đang nằm ở đâu | ERP đã có |
|---|---|---|---|---|
| 1 | Danh mục mã | Bốn loại mã: hàng hóa HH, bán thành phẩm (BTPR, BTPM, BTPNK, BTPCT), nguyên liệu (NLT, NLNK, NA), vật tư bao bì (11 tiền tố). Mỗi mã: tên nội bộ, ô mã và tên thuế, đơn vị tính, thương hiệu, mã gốc nếu là mã hậu tố, trạng thái duyệt | Sổ Quản lý nhãn mác, Data HH, Data VTBB, Data NL/BTP trên Drive | **Một phần**: bảng sản phẩm của Thu mua có mã, tên, tên hóa đơn, tên pháp lý, phân loại, đơn vị, mã HH liên kết. Thiếu loại mã theo tiền tố, thương hiệu, mã gốc, trạng thái duyệt |
| 2 | Công thức | Dòng V, màu, hàm lượng, tỷ trọng; tên thật phụ gia NA bảo mật | Drive 3, Lab | **Chưa** |
| 3 | Định mức | BTP (nguyên liệu ra ruột), vật tư bao bì (chai, nắp, nhãn, thùng...), thành phẩm (ruột + bao bì + phí gia công), thuế (bộ nộp cơ quan thuế). Đổi gì cũng lập định mức mới; nhiều phiên bản dùng song song, chọn theo lô; cùng mã làm ở hai nơi thì định mức khác | Sheet BĐM VTBB, BĐM BTP, BĐM TP, bảng định mức thuế | **Một phần**: có định mức bao bì theo mã HH (chai + nắp + nhãn + nhãn thùng + thùng, quy cách thùng) của phân hệ Giá NVL. Mỗi mã HH chỉ một bản, chưa có phiên bản, chưa theo nơi gia công. Định mức BTP, thành phẩm, thuế chưa có |
| 4 | Nơi gia công theo sản phẩm | Nơi nào làm mã nào; bảng đối chiếu mã DEGO với mã nơi gia công (nhiều - nhiều, khác đơn vị tính, cần hệ số quy đổi); bảng phí gia công (phí phối theo tên pháp lý + dòng V + màu, phí đóng gói theo khoảng thể tích); hợp đồng, giấy phép | Drive 1 Đầu vào NCC GC, bảng mã NCC GC | **Một phần**: có danh mục nhà cung cấp, hợp đồng kèm cảnh báo hết hạn, báo giá nhà cung cấp theo mã. Chưa có bảng đối chiếu mã, quy đổi đơn vị, bảng phí gia công |
| 5 | Giá | Giá nhập NL / BTP theo lô, vật tư bao bì theo đơn mua Misa; giá vốn tính ba lúc (khảo sát, có đơn, hàng về); giá thành phẩm = ruột + bao bì + phí đóng gói + chi phí khác, đã gồm VAT; GVKD là giá vốn cộng khoản Kinh doanh tự chọn. Không có giá vốn chuẩn cố định | Drive Giá vốn (khảo sát, duyệt giá, bảng giá Kinh doanh) | **Một phần**: có sổ giá đã mua theo mã và nhà cung cấp, lịch sử mua hàng, tác động giá bao bì lên mã HH. Chưa có giá theo lô, phiếu khảo sát giá vốn, giá thành phẩm, GVKD |
| 6 | Tồn kho | Khóa tồn: kho + công ty sở hữu hóa đơn + thương hiệu + mã + tình trạng (thường / lỗi); NL / BTP thêm lô, ngày sản xuất, hạn dùng. Bốn loại tồn: tạm, thực tế, lỗi, có thể sản xuất. Theo dõi cả tồn nội bộ và tồn thuế. Không cho âm, khóa sổ theo tháng | Drive 4 Xuất nhập tồn VTBB, sổ NL/BTP, Drive 7 Đối chiếu tồn | **Một phần**: có tồn theo công ty + kho + mã, giá bình quân gia quyền, sổ biến động từ nhận hàng. Thiếu thương hiệu, tình trạng lỗi, loại tồn, lô, tồn thuế, khóa kỳ, kho nơi gia công |
| 7 | Chất lượng | Tiêu chí công thức, mẫu, nguyên liệu, thành phẩm, vật tư bao bì; kết quả Lab, số CAS, trạng thái dùng được | Lab, KCS | **Chưa** |
| 8 | Nhãn mác và sổ phụ | Mockup gắn mã, cọc nhãn, mẫu cho tặng (không quản tồn), khảo sát vật tư hợp công nghệ nơi gia công | Sổ nhãn mác, Drive khảo sát | **Chưa** |

Ngoài tám khối còn danh mục dùng chung đã có sẵn: kho, đơn vị tính, thương hiệu, nhóm hàng, công ty.

**Bổ sung theo tài liệu phòng 07/12/2026** (chi tiết ở
[`25-tong-hop-tai-lieu-phong-san-xuat-0712.md`](25-tong-hop-tai-lieu-phong-san-xuat-0712.md) mục 3):

| Khối | Mới có |
|---|---|
| 1 Danh mục mã | Mẫu khai *21.MẪU KHAI BÁO* có ô chọn theo nhóm mã, tên ghép tự động từ thuộc tính; chỉ mã, tên, ĐVT lên cả Drive và Misa. Mẫu chưa có bảng cho mã HH; ĐVT vẫn gõ tay, chưa có quy đổi |
| 3 Định mức | Quy tắc mã định mức BTP, VTBB, TP và lệnh sản xuất đã sửa; *BĐM VTBB* có dữ liệu thật gồm ĐVT thành phẩm, dung tích, số mỗi hộp, số mỗi thùng (quy cách thùng nằm trên định mức); mỗi dòng định mức có số chuẩn, % hao hụt, số gồm hao hụt |
| 5 Giá | Bảng giá vốn kinh doanh có công thức tính lượng: số thành phẩm = số thùng × quy cách; lượng BTP = số thành phẩm × dung tích × (1 + % hao hụt); vật tư cộng 2 %, thùng làm tròn lên; giá VTBB = giá cao nhất 3 lần mua gần nhất + VAT + 2 % |
| 6 Tồn kho | Mẫu biên bản xác nhận tồn từng nơi gia công, biên bản hao hụt, chi phí hao hụt; lịch kỳ đối chiếu tồn hạn ngày 05 tháng sau |

## 2. Quy trình đụng tới sản phẩm

| # | Quy trình | Tạo hoặc sửa khối | Ai làm, ai duyệt | ERP đã có |
|---|---|---|---|---|
| Q1 | Khai báo mã mới | 1 | Người khai theo loại mã (Thiết kế, Điều phối NL/BTP, QLDL); QLSX duyệt (vòng 2 hỏi lại câu 1.3) | Chưa |
| Q2 | Sửa mã, tạo mã hậu tố | 1 | Người khai gửi yêu cầu, chỉ QLSX sửa; đổi tên thì tạo mã mới | Chưa |
| Q3 | Công thức mới và test mẫu | 2, 7 | Lab, Điều phối NL/BTP | Chưa |
| Q4 | Lập định mức BTP | 3 | Điều phối NL/BTP | Chưa |
| Q5 | Lập định mức vật tư bao bì | 3, 8 | Điều phối VTBB; QLSX hoặc Trưởng nhóm Điều phối duyệt | Một phần (định mức bao bì một bản) |
| Q6 | Lập định mức thành phẩm | 3 | QLDL | Chưa |
| Q7 | Lập định mức thuế | 3 | Pháp lý | Chưa |
| Q8 | Đối chiếu mã DEGO với mã nơi gia công | 4 | QLDL nhập, người chốt cặp mã duyệt | Chưa |
| Q9 | Khảo sát vật tư hợp công nghệ nơi gia công, cọc nhãn, mẫu tặng | 8 | Điều phối VTBB | Chưa |
| Q10 | Khảo sát và duyệt giá vốn (30 đến 41 yêu cầu mỗi tháng) | 5 | Nhóm Giá vốn; Trưởng phòng duyệt | Chưa |
| Q11 | Bảng giá gửi Kinh doanh, GVKD | 5 | Nhóm Giá vốn, Kinh doanh tự chọn khoản cộng | Chưa |
| Q12 | Nhập kho (VTBB theo đơn mua, NL / BTP theo lô, nhập tạm) | 5, 6 | Điều phối lập, QLSX duyệt | Một phần (nhận hàng Thu mua ghi tồn) |
| Q13 | Phối BTP (xuất nguyên liệu, nhập BTP) | 3, 5, 6 | Điều phối NL/BTP | Chưa |
| Q14 | Xuất vật tư theo đơn thành phẩm, trừ theo định mức và số thực nhận | 3, 6 | Điều phối; QLSX duyệt | Chưa |
| Q15 | Đối chiếu tồn với nơi gia công, chốt kỳ | 4, 6 | QLDL, mỗi tháng một lần | Chưa |

Đơn hàng gia công, pháp lý đơn, sự cố là quy trình **dùng** sản phẩm (đọc định mức, giá, tồn) chứ không tạo dữ liệu sản phẩm; nằm
ở các phần sau của lộ trình.

## 3. Đọc nhanh

- Ba khối là xương sống, phải làm trước: **1 Danh mục mã**, **3 Định mức**, **6 Tồn kho**. Giá (khối 5) tính ra từ định mức và
  tồn, nên đi sau.
- ERP đã có nền ở bốn khối (1, 3, 5, 6) nhờ phân hệ Thu mua và Giá NVL. Hướng làm là **mở rộng các bảng sẵn có**, không dựng bảng
  sản phẩm thứ hai. Bảng sản phẩm hiện có là bảng mã (SKU), nối các bảng khác bằng chuỗi mã; thêm tầng nào thì thêm ở trên, theo
  luật ở tài liệu mô hình dữ liệu sản phẩm.
- Hai điểm vòng 2 phải chốt trước khi dựng khối 1 và 6: mã tạo ở phần mềm hay Misa trước (câu 1.1), và mốc tồn đầu kỳ (câu 3.10).
- Khối 2 (công thức) và 7 (chất lượng) chưa có gì, nhưng phòng chưa xếp lên đầu; để sau định mức.

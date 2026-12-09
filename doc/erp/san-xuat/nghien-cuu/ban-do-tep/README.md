# Bản đồ các tệp của phòng Sản xuất

| | |
|---|---|
| Bản | dựng bằng máy |
| Người phụ trách | chưa giao |
| Trạng thái | Nháp |
| CR liên quan | — |

**Tệp sinh bằng máy, đừng sửa tay.** Dựng bằng `backend/scripts/dung_mo_hinh_tep_san_xuat.py` từ bản xuất .xlsx của các tệp Google Sheets phòng Sản xuất. Chỉ ghi cấu trúc (tệp, sheet, cột, công thức, liên kết), không ghi số liệu; tên người đã được che. Bản tra cứu dạng cây có ô tìm kiếm: tệp `tra-cuu.html` dựng cùng lúc (không nằm trong repo).

Quy mô: 30 tệp, 435 sheet, 9163 cột (1712 cột tính bằng công thức). Liên kết giữa các sheet: 149 theo công thức, 42 theo tệp hướng dẫn, 211 theo chữ chú, 72 đoán theo cột khóa chung.

## Tệp đang chạy thật nhận 08/12/2026 (31 tới 35, thêm tay 09/12/2026)

Năm trang dưới đây chép cấu trúc các tệp đang chạy thật mà phòng gửi ngày 08/12/2026. Chúng **không** do script trên dựng
và **không** nằm trong cây danh mục bên dưới. Danh mục các sheet báo cáo của cả 35 trang ở
[`chuc-nang/04-danh-muc-bao-cao.md`](../../chuc-nang/04-danh-muc-bao-cao.md).

> **Cảnh báo:** chạy lại `dung_mo_hinh_tep_san_xuat.py` sẽ xóa mọi tệp `NN-*.md` trong thư mục này (kể cả 31 tới 35) và ghi
> đè README này. Trước khi chạy lại, chép 31 tới 35 và mục này ra chỗ khác rồi đặt lại sau.

| Trang | Tệp nguồn | Sheet | Ghi chú |
|---|---|---|---|
| [31](31-sx-dieu-phoi-thanh-pham.md) | SX - ĐIỀU PHỐI THÀNH PHẨM | 45 | Tệp trung tâm của Điều phối thành phẩm (ĐIỀU PHỐI, HOÀN THÀNH, TỔNG PYC, PHÁP LÝ, phiếu in) |
| [32](32-yeu-cau-dat-hang-tp-thuong-hieu.md) | IDA, ABA, DR XANH, KHNB - YÊU CẦU ĐẶT HÀNG TP | 43 mục (bốn tệp) | Một trang cho bốn tệp; sheet chung chép một lần, có bảng so sánh chỗ khác nhau |
| [33](33-phap-ly-san-pham-chung.md) | PHÁP LÝ SẢN PHẨM (CHUNG) | 10 | Sổ pháp lý sản phẩm, quy tắc cảnh báo hạn 180 ngày |
| [34](34-phap-ly-san-xuat-0812.md) | Pháp Lý sản xuất | 9 | Cùng sheet với [20](20-phap-ly-san-xuat.md), bản mới hơn |
| [35](35-quy-trinh-san-xuat-muc-luc-drive-0812.md) | QUY TRÌNH SẢN XUẤT 09.07.2026 | 2 / 26 | Chỉ TIẾN ĐỘ DRIVE và 13. LINK DRIVE: tệp nào Sử dụng / Điều chỉnh / Bỏ |

Cách làm: đọc bản xuất .xlsx bằng script đặt ngoài repo (dùng lại hàm `model_sheet` của `dung_mo_hinh_tep_san_xuat.py`, thêm
đọc ô chọn và công thức mảng), rồi viết tay phần đầu mỗi trang. Lưu ý cho script trong repo: hàm đọc ô của nó chưa đổi công
thức mảng (ArrayFormula của openpyxl) thành chữ, nên ở các trang 01 tới 30 cột dùng công thức mảng có thể bị ghi là **nhập**.

## Cách đọc

- Bấm từng dòng để mở như cây thư mục: nhóm Drive, tệp, sheet. Mỗi sheet ở trang của tệp có: mục đích, bước làm việc, **nhận dữ liệu từ**, **cấp dữ liệu cho**, **liên quan (đoán)**, bảng cột.
- Độ tin của liên kết: *chắc chắn* (công thức trỏ sang) > *theo tệp hướng dẫn* > *theo chữ chú trong sheet* > *đoán theo cột khóa chung* (hai sheet có chung các cột mã như mã đơn, mã BTP; chỉ là gợi ý để hỏi lại).
- Cột **nhập** là người gõ; **lấy từ nơi khác** là cột có chữ chú *Lấy từ / Nhận từ* (chép từ sheet khác, không gõ tay); **tính** là công thức (ghi công thức ô đầu, ô dưới kéo theo); **ghi là tính, chưa có công thức** là sheet có chữ chú *Chạy công thức* / *CT* nhưng bản xuất chỉ có số gõ tay. *Hằng số* là số viết cứng trong công thức (vd 1.05), thường là quy ước cần hỏi phòng.
- Tra theo tên cột: [`chi-muc-cot.md`](chi-muc-cot.md).

## Cây danh mục

<details><summary><b>Drive QL Giá vốn</b> (6 tệp)</summary>

<blockquote><details><summary>0. HƯỚNG DẪN &amp; QUY TRÌNH LÀM VIỆC – DRIVE QL GIÁ VỐN (2 sheet)</summary>

- [Mở trang của tệp](01-0-huong-dan-quy-trinh-lam-viec-drive-ql-gia-von.md)
- [1. Quy trình làm việc](01-0-huong-dan-quy-trinh-lam-viec-drive-ql-gia-von.md#f01-s0)
- [2. Danh sách Drive](01-0-huong-dan-quy-trinh-lam-viec-drive-ql-gia-von.md#f01-s1)

</details></blockquote>

<blockquote><details><summary>1. ĐẦU VÀO GIÁ VỐN (30 sheet)</summary>

- [Mở trang của tệp](02-1-dau-vao-gia-von.md)
- [Mục Lục](02-1-dau-vao-gia-von.md#f02-s0)
- [Phí thuê tên và phí danh mục](02-1-dau-vao-gia-von.md#f02-s1) — - Nhận và báo cáo tự động, không xử lý - Chỉ dùng báo cáo chi phí ngoài giá vốn - Nếu cần 
- [Tổng pháp lý](02-1-dau-vao-gia-von.md#f02-s2) — Nhận thông tin danh mục pháp lý phục vụ cho việc tạo lịch sử sản phẩm (theo Mục lục)
- [Quản lý nhãn mác](02-1-dau-vao-gia-von.md#f02-s3) — Nhận thông tin danh mục nhãn mác, thương hiệu, mã hàng hóa và pháp nhân phân phối để kiểm 
- [Phí Lưu kho NCC GC (Hàng Tháng)](02-1-dau-vao-gia-von.md#f02-s4) — Nhận thông tin chi phí lưu kho phát sinh hàng tháng theo từng NCC gia công, chứng từ MISA 
- [Khảo sát NLBTPVTBB KD](02-1-dau-vao-gia-von.md#f02-s5)
- [ĐIỀU PHỐI](02-1-dau-vao-gia-von.md#f02-s6) — Nhận thông tin đơn đặt hàng thành phẩm (PO), quy cách đóng gói, số lượng và phân công NCC 
- [DUYỆT ĐƠN HÀNG (ĐP TP)](02-1-dau-vao-gia-von.md#f02-s7) — Nhận thông tin thẩm định và phê duyệt điều kiện sản xuất đơn hàng thành phẩm qua các bộ ph
- [YÊU CẦU XỬ LÝ LẠI ](02-1-dau-vao-gia-von.md#f02-s8) — Nhận thông tin đơn đặt hàng YÊU CẦU XỬ LÝ LẠI , quy cách đóng gói, số lượng và phân công N
- [1. DATA 1 (Admin)](02-1-dau-vao-gia-von.md#f02-s9) — Nhận thông tin danh mục hệ thống (phòng ban, thương hiệu, pháp nhân, mã số thuế, kho bãi) 
- [Data TP](02-1-dau-vao-gia-von.md#f02-s10) — B1 · Nhận thông tin hồ sơ NCC gia công thành phẩm (pháp lý, nhà máy/kho, quy định giao nhận, đầ
- [Data NCC GC](02-1-dau-vao-gia-von.md#f02-s11) — B1 · Nhận thông tin chính sách NCC gia công (thời hạn lưu kho miễn phí, biểu phí lưu kho, chu k
- [Bảng giá NCC GC](02-1-dau-vao-gia-von.md#f02-s12) — B1 · Nhận thông tin bảng giá gia công theo hợp đồng của từng NCC GC (hiệu lực, điều chỉnh giá, 
- [BDM TP](02-1-dau-vao-gia-von.md#f02-s13) — B1 · Nhận thông tin bảng định mức thành phẩm (BDM TP: thông số, thể tích quy đổi, quy cách thùn
- [CP khác từ NCC GC](02-1-dau-vao-gia-von.md#f02-s14) — Nhận thông tin các khoản chi phí khác phát sinh từ NCC gia công (kiểm mẫu, phát sinh đơn h
- [LSX TP](02-1-dau-vao-gia-von.md#f02-s15) — Nhận thông tin lệnh sản xuất thành phẩm (LSX TP: mã đơn, định mức, số lượng xuất xưởng) để
- [Phí phối NCC GC](02-1-dau-vao-gia-von.md#f02-s16) — B1 · Nhận thông tin đơn giá và biểu phí phối trộn nguyên liệu/BTP của từng NCC gia công (theo t
- [Phí đóng gói NCC GC](02-1-dau-vao-gia-von.md#f02-s17) — B1 · Nhận thông tin biểu phí dịch vụ đóng gói, sang chai, màng co và vật tư phụ trợ của NCC gia
- [Điều phối ĐH NLBTP](02-1-dau-vao-gia-von.md#f02-s18)
- [Thông tin trả kết quả khảo sát ](02-1-dau-vao-gia-von.md#f02-s19) — Nhận thông tin kết quả khảo sát (giá mua, MOQ, thời gian công nợ, tiến độ phản hồi) để tổn
- [Giá Nhập kho NLBTP](02-1-dau-vao-gia-von.md#f02-s20) — B1
- [Tồn kho chi tiết BTP SX](02-1-dau-vao-gia-von.md#f02-s21) — B1 · Nhận thông tin biến động nhập - xuất - tồn chi tiết BTP, số lô, hạn dùng và lượng BTP đang
- [Tồn kho tổng BTP SX](02-1-dau-vao-gia-von.md#f02-s22) — Nhận thông tin tổng hợp tồn kho BTP toàn hệ thống, đối chiếu tồn thực tế với NCC GC và cân
- [Tính lượng NL & giá BTP (Tạm du](02-1-dau-vao-gia-von.md#f02-s23)
- [Trang tính31](02-1-dau-vao-gia-von.md#f02-s24)
- [KHẢO SÁT CÔNG NGHỆ  VTBB](02-1-dau-vao-gia-von.md#f02-s25) — Nhận thông tin khảo sát công nghệ từ KD và trả kết quả khảo sát công nghệ. (theo Mục lục)
- [Giá Nhập kho VTBB](02-1-dau-vao-gia-von.md#f02-s26) — Nhận thông tin lô vật tư bao bì (VTBB) nhập kho (số lượng, giá gồm VAT/vận chuyển, hóa đơn
- [Tồn kho chi tiết VTBB SX](02-1-dau-vao-gia-von.md#f02-s27) — Nhận thông tin biến động nhập - xuất - tồn chi tiết VTBB, số lô và lượng bao bì đang treo 
- [Tồn kho tổng VTBB SX](02-1-dau-vao-gia-von.md#f02-s28) — Nhận thông tin tổng hợp tồn kho VTBB toàn hệ thống, đối chiếu tồn thực tế với NCC GC và cả
- [Tỷ giá & cước vận chuyển](02-1-dau-vao-gia-von.md#f02-s29) — B1 · Danh mục mã chuẩn NCC / NL / BTP / VTBB / TP – các Drive dùng chung 1 mã, tránh lệch tên (

</details></blockquote>

<blockquote><details><summary>2. KD CHÍNH SÁCH NCC GC – KHẢO SÁT GIÁ – ĐẶT HÀNG NL_BTP_VTBB (15 sheet)</summary>

- [Mở trang của tệp](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md)
- [Mục Lục](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s0)
- [Tổng Pháp Lý](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s1) — Tra cứu danh mục pháp lý sản phẩm (tên pháp lý, số công bố, thời hạn) – dùng khi KD phân t
- [Phân tích TP (Nhu cầu BTPVTBB)](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s2)
- [KHẢO SÁT CÔNG NGHỆ  VTBB](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s3)
- [Khảo sát NLBTPVTBB KD](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s4) — B2
- [Thông tin trả kết quả NLBTPVTBB](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s5)
- [YC mua NLBTP](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s6) — B3
- [YC mua VTBB](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s7) — B3 · KD lập yêu cầu mua VTBB (chai, nắp, nhãn, hộp, thùng…); theo dõi kế hoạch cấp hàng cho sản
- [Thông tin NCC GC](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s8) — B3 · Tra cứu NCC GC: pháp lý, địa chỉ nhà máy / kho, năng lực sản xuất, đầu mối liên hệ (theo M
- [Chính sách BTP và TP NCC GC](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s9) — B3 · Tra cứu chính sách NCC GC: MOQ, thời gian sản xuất, tỷ lệ hao hụt BTP / VTBB, thời hạn lưu
- [Tồn kho chi tiết BTP SX](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s10) — Xem nhập – xuất – tồn BTP theo lô, hạn dùng và lượng đang treo tại NCC GC (theo Mục lục)
- [Tồn kho tổng BTP SX](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s11) — Xem tồn BTP tổng và lượng khả dụng để KD lên đơn (theo Mục lục)
- [Tồn kho chi tiết VTBB SX](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s12) — Xem nhập – xuất – tồn VTBB theo lô, giá trị và lượng đang treo tại NCC GC (theo Mục lục)
- [Tồn kho tổng VTBB SX](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s13) — Xem tồn VTBB tổng, cảnh báo thiếu để KD đặt thêm kịp thời (theo Mục lục)
- [Phí Lưu kho NCC GC (Hàng Tháng)](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s14) — Xem phí lưu kho phát sinh hàng tháng tại từng NCC GC và tình trạng thanh toán – tính vào c

</details></blockquote>

<blockquote><details><summary>3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN (20 sheet)</summary>

- [Mở trang của tệp](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md)
- [Mục Lục](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s0)
- [Khảo sát NL-BTP-VTBB KD](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s1) — B8 · Nhận toàn bộ yêu cầu khảo sát của KD và phần kiểm tra lại của QLDL; tự tính Tiến độ chung 
- [Khảo sát NL-BTP (Tách từ KD)](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s2) — B4 · Tách dòng Nguyên liệu + BTP; thông tin chuẩn hóa ưu tiên QLDL; theo dõi hạn báo giá (theo 
- [Khảo sát VTBB (Tách từ KD)](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s3) — B4 · Tách dòng VTBB; thông tin chuẩn hóa ưu tiên QLDL; theo dõi hạn báo giá (theo Mục lục)
- [Thông tin trả kết quả NL-BTP KD](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s4) — B8 · GV nhập kết quả khảo sát NL/BTP – mỗi NCC 1 dòng; phần 2 kiểm tra lại & bổ sung; tự so sán
- [Thông tin trả kết quả VTBB KD](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s5) — GV nhập kết quả khảo sát VTBB – mỗi NCC 1 dòng; phần 2 kiểm tra lại & bổ sung; tự so sánh 
- [Tổng hợp trả KQ NL-BTP-VTBB KD](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s6) — B8 · Tự gộp 2 sheet Thông tin trả kết quả (NL/BTP trước, VTBB sau) – giữ nguyên form A–X (theo 
- [Phí phối và Phí đóng gói NCC GC](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s7) — B9 · Nhận thông tin đơn giá phối trộn, đóng gói, sang chai, màng co,.. của từng NCC gia công (t
- [Xử lý giá phí phối](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s8) — B9 · So sánh phí phối NCC báo mới với giá đang áp dụng; GV đề xuất, sếp chọn 1. Giữ giá cũ / 2.
- [Xử lý giá phí đóng gói](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s9) — So sánh phí đóng gói / sang chai NCC báo mới với giá đang áp dụng; sếp chọn 1. Giữ giá cũ 
- [Phí phối và phí đóng gói (Trả K](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s10)
- [Tính giá NLBTP (nhận tử ĐP BTP)](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s11) — B5, B6
- [Tính giá NLBTP (tự tính)](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s12) — B6
- [So sánh giá NLBTP (Duyệt & Báo ](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s13) — B7
- [Bảng giá NCC GC](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s14) — B10 · Bảng giá theo hợp đồng / báo giá NCC GC: thời gian HĐ, trạng thái, MOQ, chiết khấu, phí ph
- [Cập nhật bảng giá KD](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s15) — B10 · Bảng giá NCC gọn để cập nhật cho KD: mỗi lần báo giá 1 dòng; đổi giá thêm dòng mới, dòng c
- [Tổng hợp giá TP SX-KD (dự kiến ](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s16) — Đối chiếu giá TP sản xuất và kinh doanh theo từng đơn hàng (dự kiến và thực tế) để kiểm tr
- [Theo dõi SL đơn hàng theo HĐ](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s17) — B11 · Bên trái nhập hợp đồng (Mã HĐ, SL, giá chính sách, thời hạn); bên phải nhập từng đơn KD lê
- [Nhật ký duyệt giá](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s18) — B7 · Mỗi lần sếp duyệt giá ghi 1 dòng: ngày, loại, mặt hàng, NCC, giá cũ → giá duyệt, kết quả, 
- [Nhắc việc](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s19) — Gõ NHAC VIEC vào 1 ô trống → tự liệt kê: dòng chờ sếp duyệt, giá NCC sắp hết hạn giữ giá, 

</details></blockquote>

<blockquote><details><summary>5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) (18 sheet)</summary>

- [Mở trang của tệp](05-5-duyet-don-hang-btp-va-tp-gv.md)
- [Mục Lục](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s0)
- [Quản lý nhãn mác](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s1) — Tra cứu nhãn mác, mã nhãn của TP để tính đúng chi phí nhãn, bao bì khi duyệt đơn (theo Mục
- [ĐIỀU PHỐI](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s2) — B13 · Nhận đơn hàng TP từ Điều phối (mã TP, SL, NCC GC, ngày giao) làm căn cứ tính giá TP theo đ
- [DUYỆT ĐƠN HÀNG (ĐP TP)](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s3) — B13 · Nhận danh sách đơn Điều phối TP gửi duyệt; đối chiếu giá, SL trước khi GV / sếp duyệt (the
- [BDM TP](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s4) — Bảng định mức NL / BTP / VTBB cho 1 đơn vị TP – dùng tính giá TP theo đơn (theo Mục lục)
- [LSX TP](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s5) — Lệnh sản xuất TP: SL sản xuất, NCC GC, ngày SX – để đối chiếu giá dự kiến và thực tế (theo
- [Phí đóng gói NCC GC](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s6) — Phí đóng gói / sang chai của NCC GC – áp vào giá TP (theo Mục lục)
- [Giá Nhập kho VTBB](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s7) — Giá nhập kho thực tế VTBB (chai, nắp, nhãn, thùng…) – áp vào giá TP (theo Mục lục)
- [Giá Nhập kho NLBTP](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s8)
- [Bảng giá NCC GC](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s9) — Bảng giá theo HĐ / báo giá NCC GC (phí gia công, MOQ, công nợ) – áp vào giá TP tính giá vố
- [Cập nhật bảng giá KD](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s10) — Bảng giá NCC đã duyệt đang áp dụng (từ Drive 3) – lấy giá hiện hành để tính giá TP tính gi
- [Chi tiết giá TP SX-KD (dự kiến ](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s11) — B13 · Tính giá TP từng đơn: NL/BTP + VTBB + phí phối, đóng gói, gia công → giá dự kiến; cập nhật
- [Tổng hợp giá TP SX-KD (dự kiến ](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s12) — B13 · Tổng hợp giá TP theo đơn / mã: dự kiến – thực tế – chênh lệch, giá KD bán, biên lợi nhuận 
- [Mẫu duyệt giá TP](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s13) — B13 · Lập mẫu trình sếp duyệt giá TP theo đơn (giá dự kiến, giá KD, biên); ghi kết quả duyệt (th
- [Điều phối ĐH NLBTP](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s14)
- [Mẫu duyệt giá NLBTP](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s15)
- [Thông tin trả kết quả NLBTP KD](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s16)
- [YÊU CẦU XỬ LÝ LẠI ](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s17) — Nhận thông tin từ cột A -> BW Thực hiện từ cột BX -> BZ (theo Mục lục)

</details></blockquote>

<blockquote><details><summary>6. BÁO CÁO GIÁ VỐN KINH DOANH – GỬI KẾ TOÁN (4 sheet)</summary>

- [Mở trang của tệp](06-6-bao-cao-gia-von-kinh-doanh-gui-ke-toan.md)
- [Mục Lục](06-6-bao-cao-gia-von-kinh-doanh-gui-ke-toan.md#f06-s0)
- [0. Hướng dẫn](06-6-bao-cao-gia-von-kinh-doanh-gui-ke-toan.md#f06-s1) — Cách dùng file: các sheet, cách làm mỗi đợt gửi kế toán, quy ước màu. (theo Mục lục)
- [1. Báo cáo giá vốn KD 2026](06-6-bao-cao-gia-von-kinh-doanh-gui-ke-toan.md#f06-s2) — B14 · Danh sách đơn hàng + giá vốn KD gửi kế toán (đúng form file gửi (người)). Cột TỔNG GIÁ TP 
- [2. Thay đổi giá (báo KT)](06-6-bao-cao-gia-von-kinh-doanh-gui-ke-toan.md#f06-s3) — B14 · Ghi lại mỗi lần giá TP KD thay đổi (giá cũ → giá mới, lý do, người duyệt) và đã báo kế toá

</details></blockquote>

</details>

<details><summary><b>Drive QLDL (mới)</b> (9 tệp)</summary>

<blockquote><details><summary>0. HƯỚNG DẪN &amp; QUY TRÌNH LÀM VIỆC – DRIVE QLDL (3 sheet)</summary>

- [Mở trang của tệp](07-0-huong-dan-quy-trinh-lam-viec-drive-qldl.md)
- [1. Quy trình làm việc](07-0-huong-dan-quy-trinh-lam-viec-drive-qldl.md#f07-s0)
- [2. Danh sách Drive](07-0-huong-dan-quy-trinh-lam-viec-drive-qldl.md#f07-s1)
- [3. Chi tiết sheet từng Drive](07-0-huong-dan-quy-trinh-lam-viec-drive-qldl.md#f07-s2)

</details></blockquote>

<blockquote><details><summary>1. ĐẦU VÀO NCC GC (10 sheet)</summary>

- [Mở trang của tệp](08-1-dau-vao-ncc-gc.md)
- [Mục Lục](08-1-dau-vao-ncc-gc.md#f08-s0) — Danh sách sheet, bấm để mở
- [CÔNG NỢ NCC GC GỬI](08-1-dau-vao-ncc-gc.md#f08-s1) — B1 · Số liệu công nợ NCC GC gửi (chứng từ, hóa đơn, ngày, số tiền) → Drive 8 đối chiếu với MISA
- [Bảng giá NCC GC](08-1-dau-vao-ncc-gc.md#f08-s2) — B1 · Theo dõi, cập nhật giá BTP và giá các mặt hàng theo từng NCC GC.
- [Phí phối NCC GC](08-1-dau-vao-ncc-gc.md#f08-s3) — B1 · Theo dõi phí phối nguyên liệu, BTP theo từng NCC GC và sản phẩm.
- [Phí đóng gói NCC GC](08-1-dau-vao-ncc-gc.md#f08-s4) — B1 · Theo dõi phí đóng gói theo NCC GC, sản phẩm và quy cách đóng gói.
- [Pháp Lý NCC GC](08-1-dau-vao-ncc-gc.md#f08-s5) — B1 · Theo dõi tình trạng hồ sơ pháp lý, giấy phép và các tài liệu liên quan của NCC GC. bao gồm
- [Hợp đồng NCC](08-1-dau-vao-ncc-gc.md#f08-s6) — B1 · Lưu trữ và theo dõi hợp đồng gia công với từng NCC GC.
- [Tồn kho NCC](08-1-dau-vao-ncc-gc.md#f08-s7) — B1 · Theo dõi số lượng tồn kho NL/BTP tại NCC GC, tình trạng tồn và thời gian lưu kho.
- [Chi Phí hao hụt- lưu kho-CP khá](08-1-dau-vao-ncc-gc.md#f08-s8) — B1 · Theo dõi số lượng tồn kho NL/BTP tại NCC GC, tình trạng tồn và thời gian lưu kho.
- [Điều khoản thanh toán NCC](08-1-dau-vao-ncc-gc.md#f08-s9) — B1 · ★ MỚI – Số ngày công nợ, hạn thanh toán, lãi / phạt trả chậm, chiết khấu thanh toán sớm th

</details></blockquote>

<blockquote><details><summary>2. Đầu vào nội bộ QLDL (19 sheet)</summary>

- [Mở trang của tệp](09-2-dau-vao-noi-bo-qldl.md)
- [Mục lục](09-2-dau-vao-noi-bo-qldl.md#f09-s0) — Danh sách sheet, bấm để mở
- [Pháp lý sản phẩm](09-2-dau-vao-noi-bo-qldl.md#f09-s1) — B2 · Tổng hợp các đơn hàng phát sinh sự cố cần xử lý. · Nguồn: Pháp Lý sản xuất
- [Tổng hợp đơn hàng](09-2-dau-vao-noi-bo-qldl.md#f09-s2) — B2 · Tổng hợp toàn bộ đơn hàng gia công từ các NCC GC. · Nguồn: Bản sao của ĐIỀU PHỒI THÀNH PHẨ
- [Pháp lý đơn hàng](09-2-dau-vao-noi-bo-qldl.md#f09-s3) — Kiểm tra và theo dõi tình trạng pháp lý của đơn hàng trước khi sản xuất. · Nguồn: Pháp Lý 
- [Đơn hàng ĐP NLBTP](09-2-dau-vao-noi-bo-qldl.md#f09-s4)
- [Đơn hàng sự cố](09-2-dau-vao-noi-bo-qldl.md#f09-s5) — B2 · Tổng hợp các đơn hàng phát sinh sự cố cần xử lý. · Nguồn: Sự cố sản xuất
- [BĐM VTBB](09-2-dau-vao-noi-bo-qldl.md#f09-s6) — Theo dõi định mức VTBB theo sản phẩm. · Nguồn: 4. XUẤT NHẬP TỒN - VTBB
- [NHẬP KHO VTBB](09-2-dau-vao-noi-bo-qldl.md#f09-s7) — B2 · Nhận thông tin từ VTBB. Mục tiêu lấy giá VTBB · Nguồn: 4. XUẤT NHẬP TỒN - VTBB
- [BĐM BTP](09-2-dau-vao-noi-bo-qldl.md#f09-s8) — Theo dõi định mức BTP theo sản phẩm. · Nguồn: Bản sao của 3. XUẤT NHẬP TỒN NL, BTP
- [Nhập kho NLBTP](09-2-dau-vao-noi-bo-qldl.md#f09-s9)
- [Đối chiếu tồn kho VTBB](09-2-dau-vao-noi-bo-qldl.md#f09-s10) — B2 · Nhận đối chiếu số liệu tồn kho VTBB giữa dữ liệu theo dõi và NCC từ ĐP VTBB. · Nguồn: 4. X
- [Đối chiếu tồn kho BTP](09-2-dau-vao-noi-bo-qldl.md#f09-s11) — Nhận đối chiếu số liệu tồn kho BTP giữa dữ liệu theo dõi và NCC từ ĐP NL/BTP. · Nguồn: Bản
- [Tổng hợp sự cố](09-2-dau-vao-noi-bo-qldl.md#f09-s12) — Tổng hợp các đơn hàng phát sinh sự cố trong quá trình sản xuất. · Nguồn: Sự cố sản xuất
- [Chi Phí Xử Lý THỰC TẾ (sự cố)](09-2-dau-vao-noi-bo-qldl.md#f09-s13) — Theo dõi chi phí thực tế phát sinh khi xử lý sự cố đơn hàng. · Nguồn: Sự cố sản xuất
- [TIẾN ĐỘ XLY CÁC BP](09-2-dau-vao-noi-bo-qldl.md#f09-s14) — Theo dõi các đơn hàng xử lý lại do sự cố phát sinh. · Nguồn: Sự cố sản xuất
- [1. ĐỦ ĐK SX, BB](09-2-dau-vao-noi-bo-qldl.md#f09-s15) — Theo dõi tình trạng đáp ứng điều kiện sản xuất của đơn hàng. · Nguồn: Pháp Lý sản xuất
- [XUẤT NHẬP TP](09-2-dau-vao-noi-bo-qldl.md#f09-s16) — B2 · Theo dõi chi tiết nhập, xuất và tồn kho Dr.Xanh. · Nguồn: Bản sao của ĐIỀU PHỒI THÀNH PHẨM
- [XK SX BTP](09-2-dau-vao-noi-bo-qldl.md#f09-s17) — B2 · Theo dõi xuất kho BTP theo đơn hàng. · Nguồn: Bản sao của 3. XUẤT NHẬP TỒN NL, BTP
- [XK SX VTBB](09-2-dau-vao-noi-bo-qldl.md#f09-s18) — Theo dõi xuất kho VTBB theo đơn hàng. · Nguồn: 4. XUẤT NHẬP TỒN - VTBB

</details></blockquote>

<blockquote><details><summary>3. Duyệt đơn hàng QLDL (8 sheet)</summary>

- [Mở trang của tệp](10-3-duyet-don-hang-qldl.md)
- [Mục Lục](10-3-duyet-don-hang-qldl.md#f10-s0) — Danh sách sheet, bấm để mở
- [Tổng hợp đơn hàng](10-3-duyet-don-hang-qldl.md#f10-s1) — Tổng hợp toàn bộ đơn hàng gia công từ các NCC GC từ drive ĐPTP
- [Tổng duyệt đơn hàng](10-3-duyet-don-hang-qldl.md#f10-s2) — B3 · Tổng hợp và theo dõi tình trạng duyệt đơn hàng theo các điều kiện sản xuất từ drive ĐPTP
- [Chi tiết đơn hàng theo từng NCC](10-3-duyet-don-hang-qldl.md#f10-s3) — Theo dõi chi tiết đơn hàng, số lượng và thông tin sản xuất theo từng NCC GC.
- [Đơn hàng ĐP NLBTP](10-3-duyet-don-hang-qldl.md#f10-s4) — B3
- [Đơn hàng sự cố](10-3-duyet-don-hang-qldl.md#f10-s5) — Tổng hợp các đơn hàng phát sinh sự cố cần xử lý.
- [XỬ LÝ LẠI ](10-3-duyet-don-hang-qldl.md#f10-s6) — B3
- [Nhật ký phê duyệt](10-3-duyet-don-hang-qldl.md#f10-s7) — B3 · ★ MỚI – Ghi mỗi lần trình duyệt chiết khấu, phí phạt, xử lý sự cố, đơn hàng: người đề xuất

</details></blockquote>

<blockquote><details><summary>4. BDM thành phẩm (18 sheet)</summary>

- [Mở trang của tệp](11-4-bdm-thanh-pham.md)
- [Mục Lục](11-4-bdm-thanh-pham.md#f11-s0) — Danh sách sheet, bấm để mở
- [Bảng giá NCC GC](11-4-bdm-thanh-pham.md#f11-s1) — Theo dõi bảng giá gia công "1. ĐẦU VÀO NCC GC" · Nguồn: 1. ĐẦU VÀO NCC GC
- [ĐIỀU PHỐI](11-4-bdm-thanh-pham.md#f11-s2) — Theo dõi thông tin đơn hàng điều phối thành phẩm. · Nguồn: 2. Đầu vào nội bộ QLDL
- [XUẤT NHẬP TP](11-4-bdm-thanh-pham.md#f11-s3) — Theo dõi chi tiết nhập, xuất và tồn kho. · Nguồn: 2. Đầu vào nội bộ QLDL
- [BĐM VTBB](11-4-bdm-thanh-pham.md#f11-s4) — Theo dõi BĐM VTBB · Nguồn: 2. Đầu vào nội bộ QLDL
- [XK SX BTP](11-4-bdm-thanh-pham.md#f11-s5) — Tiếp nhận dữ liệu xuất kho phục vụ sản xuất BTP. · Nguồn: 2. Đầu vào nội bộ QLDL
- [XK SX VTBB](11-4-bdm-thanh-pham.md#f11-s6) — Tiếp nhận dữ liệu xuất kho sản xuất BTP. · Nguồn: 2. Đầu vào nội bộ QLDL
- [ Công nợ TP đóng gói](11-4-bdm-thanh-pham.md#f11-s7)
- [BDM TP](11-4-bdm-thanh-pham.md#f11-s8) — B4 · Tổng hợp và xử lý định mức thành phẩm. - BĐM BTP - BĐM VTBB - Phí đóng gói
- [CP khác từ NCC GC](11-4-bdm-thanh-pham.md#f11-s9) — B4 · Tổng hợp và theo dõi các chi phí phát sinh từ NCC GC.
- [Phiếu in Chiết khấu](11-4-bdm-thanh-pham.md#f11-s10) — Lập phiếu chiết khấu theo thông tin được duyệt.
- [Phiếu in phí phạt](11-4-bdm-thanh-pham.md#f11-s11) — Lập phiếu phí phạt theo các khoản phát sinh.
- [Tổng hợp LSX TP](11-4-bdm-thanh-pham.md#f11-s12) — B4 · Theo dõi và xử lý chi tiết lệnh sản xuất thành phẩm. · Nguồn: chi tiết LSX bao gồm toàn bộ
- [Phiếu in LSX](11-4-bdm-thanh-pham.md#f11-s13) — Xuất/in phiếu lệnh sản xuất thành phẩm.
- [LSX TP](11-4-bdm-thanh-pham.md#f11-s14) — Theo dõi và xử lý chi tiết lệnh sản xuất thành phẩm. (theo Mục lục)
- [Phiếu xuất kho SX TP](11-4-bdm-thanh-pham.md#f11-s15) — B4 · Lập phiếu xuất kho nguyên liệu phục vụ sản xuất thành phẩm.
- [Tổng hợp xuất bán TP](11-4-bdm-thanh-pham.md#f11-s16) — B4 · Tổng hợp dữ liệu xuất bán thành phẩm.
- [Phiếu in xuất bán TP](11-4-bdm-thanh-pham.md#f11-s17) — Lập/in phiếu xuất bán thành phẩm.

</details></blockquote>

<blockquote><details><summary>5. Theo dõi mua NL_BTP_VTBB (QLDL) (4 sheet)</summary>

- [Mở trang của tệp](12-5-theo-doi-mua-nl-btp-vtbb-qldl.md)
- [Mục lục](12-5-theo-doi-mua-nl-btp-vtbb-qldl.md#f12-s0) — Danh sách sheet, bấm để mở
- [Tiến độ mua, trả hàng](12-5-theo-doi-mua-nl-btp-vtbb-qldl.md#f12-s1) — B5 · Theo dõi mua hàng + test lab +kq test lab + vận chuyển
- [Phiếu chuyển kho](12-5-theo-doi-mua-nl-btp-vtbb-qldl.md#f12-s2) — B5 · Phiếu chuyển kho
- [PO ](12-5-theo-doi-mua-nl-btp-vtbb-qldl.md#f12-s3) — PO gửi NCC GC trong trường hợp mua từ NCC GC

</details></blockquote>

<blockquote><details><summary>6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn (15 sheet)</summary>

- [Mở trang của tệp](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md)
- [Mục Lục](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s0) — Danh sách sheet, bấm để mở
- [NHẬP-XUẤT TP](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s1) — Chi tiết nhập, xuất và tồn kho. · Nguồn: 2. Đầu vào nội bộ QLDL
- [ Công nợ TP đóng gói](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s2) — Giá NCC GC gửi theo từng đơn hàng xác nhận lại sau khi nhận đơn · Nguồn: 4. BDM thành phẩm
- [CN (Thành phẩm - Phí đóng gói)](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s3) — Theo dõi công nợ thành phẩm và phí đóng gói với NCC
- [CN Phí phối](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s4) — B6 · Theo dõi và đối chiếu công nợ phí phối trộn với NCC lấy từ Đơn hàng TP+Đơn hàng phối NL/BT
- [Theo dõi hiện trạng hoá đơn](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s5) — B6 · Xử lý và theo dõi số lượng hóa đơn cần lấy, đã lấy và còn thiếu theo từng đơn hàng
- [TỔNG HỢP CÔNG NỢ NCC](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s6) — Tổng hợp các loại công nợ từ các sheet: CN Phí phối CN (Thành phẩm - Phí đóng gói) CN phí 
- [CN XLSC](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s7) — B6 · Theo dõi công nợ và giá trị hàng hóa trả lại NCC. · Nguồn: 2. Đầu vào nội bộ QLDL
- [Chi Phí hao hụt- lưu kho-CP khá](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s8) — Theo dõi và đối chiếu chi phí lưu kho, hao hụt nguyên liệu, BTP tại NCC. Theo dõi các khoả
- [Chi phí hao hụt](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s9) — Theo dõi và đối chiếu chi phí lưu kho, hao hụt nguyên liệu, BTP tại NCC. Theo dõi các khoả
- [Biên bản hao hụt](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s10)
- [Phiếu in xuất bán TP](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s11)
- [CN chiết khấu và phí phạt NCC](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s12) — Theo dõi, đối chiếu các khoản chiết khấu và phí phạt với NCC. · Nguồn: 2. Đầu vào nội bộ Q
- [CN VTBB, NL, BTP](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s13) — Dữ liệu QLDL trực tiếp mua và theo dõi xử lý · Nguồn: 5. Theo dõi mua NL/BTP/VTBB (QLDL)
- [Form in YC xuất HĐ NCC](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s14) — Tổng hợp thông tin đơn hàng, số lượng và giá trị thành phẩm để lập thông tin in hóa đơn.

</details></blockquote>

<blockquote><details><summary>7. Đối chiếu tồn kho (11 sheet)</summary>

- [Mở trang của tệp](14-7-doi-chieu-ton-kho.md)
- [Mục Lục](14-7-doi-chieu-ton-kho.md#f14-s0) — Danh sách sheet, bấm để mở
- [Tồn kho từ NCC GC](14-7-doi-chieu-ton-kho.md#f14-s1) — Nhận thông tin tồn kho từ NCC GC lưu trữ. · Nguồn: 1. ĐẦU VÀO NCC GC
- [Đối chiếu tồn kho VTBB](14-7-doi-chieu-ton-kho.md#f14-s2) — Nhận thông tin tồn kho VTBB từ nguồn dữ liệu nội bộ QLDL. · Nguồn: 2. Đầu vào nội bộ QLDL
- [Đối chiếu tồn kho BTP](14-7-doi-chieu-ton-kho.md#f14-s3) — Nhận thông tin tồn kho NL/BTP từ nguồn dữ liệu nội bộ QLDL. · Nguồn: 2. Đầu vào nội bộ QLD
- [Đối chiếu tồn kho TP](14-7-doi-chieu-ton-kho.md#f14-s4) — Nhận thông tin 100% (theo Mục lục)
- [Đối chiếu tồn kho hàng lỗi](14-7-doi-chieu-ton-kho.md#f14-s5) — B7 · Nhận thông tin 100% (theo Mục lục)
- [Tổng hợp kết quả đối chiếu tồn ](14-7-doi-chieu-ton-kho.md#f14-s6) — B7 · Tổng hợp kết quả đối chiếu tồn kho VTBB và NL/BTP giữa dữ liệu nội bộ và NCC GC do Điều ph
- [So sánh các lần đồi chiếu (tồn ](14-7-doi-chieu-ton-kho.md#f14-s7) — Tổng hợp và so sánh kết quả đối chiếu tồn kho VTBB, NL/BTP giữa các kỳ đối chiếu.
- [Lịch sử đối chiếu (tồn kho)](14-7-doi-chieu-ton-kho.md#f14-s8) — Lưu trữ thông tin và kết quả đối chiếu tồn kho theo từng kỳ.
- [So sánh các lần đồi chiếu (LK -](14-7-doi-chieu-ton-kho.md#f14-s9) — So sánh kết quả đối chiếu phí lưu kho – hao hụt giữa các kỳ (theo Mục lục)
- [Lịch sử đối chiếu (LK-HH)](14-7-doi-chieu-ton-kho.md#f14-s10) — Lưu kết quả đối chiếu phí lưu kho – hao hụt từng kỳ (theo Mục lục)

</details></blockquote>

<blockquote><details><summary>8. Đối chiếu công nợ NCC, thanh toán và dự chi (QLDL) (16 sheet)</summary>

- [Mở trang của tệp](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md)
- [Mục Lục](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s0) — Danh sách sheet, bấm để mở
- [Phí lưu kho và hao hụt nội bộ](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s1) — Nhận thông tin và lưu trữ (theo Mục lục)
- [Phí lưu kho và hao hụt NCC GC](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s2) — Nhận thông tin và lưu trữ (theo Mục lục)
- [Đối chiếu phí lưu kho và hao hụ](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s3)
- [TỔNG HỢP CÔNG NỢ NCC (NỘI BỘ)](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s4) — Tổng hợp toàn bộ khoản công nợ phát sinh từ NCCbao gồm: - Đơn hàng, - Phí lưu kho, - Hao h
- [CÔNG NỢ MISA](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s5) — Xuất số liệu nợ: số chứng từ, hóa đơn, ngày ghi nhận, số tiền. · Nguồn: Xuất file từ phần 
- [ĐỐI CHIẾU CÔNG NỢ DRIVEAPP VÀ M](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s6)
- [CÔNG NỢ NCC GC GỬI](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s7) — NCC gửi số liệu nợ: số chứng từ, hóa đơn, ngày ghi nhận, số tiền. · Nguồn: 1. ĐẦU VÀO NCC 
- [ĐỐI CHIẾU CÔNG NỢ NCC GC VÀ MIS](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s8) — Đối chiếu số liệu giữa tổng hợp công nợ NCC và MISA: - xác định chênh lệch, - nguyên nhân 
- [So sánh các lần đồi chiếu](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s9) — Tổng hợp và so sánh kết quả đối chiếu công nợ NCC GC giữa các kỳ đối chiếu.
- [Lịch sử đối chiếu](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s10) — Lưu trữ thông tin và kết quả đối chiếu công nợ theo từng kỳ.
- [Dự chi NCC](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s11) — B8 · Tổng hợp nhu cầu thanh toán theo Số chứng từ misa, giá trị đơn hàng và thời gian dự kiến c
- [Chi tiết thanh toán](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s12) — B8 · Theo dõi hạn nợ, số đã trả, còn nợ và lãi phát sinh. Cập nhật từng lần thanh toán: mã hồ s
- [Tổng hợp thanh toán](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s13) — B8 · Tự động tổng hợp các lần thanh toán theo đơn hàng ; - Tính tổng đã thanh toán, - Số dư còn
- [BC DỰ CHI THEO THÁNG](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s14) — B8 · ★ MỚI – Tổng hợp các khoản công nợ Xem lại (người) cần gì chưa rõ · Nguồn: Tổng hợp từ she
- [Lịch kỳ đối chiếu & nhắc việc](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s15) — B8 · ★ MỚI – Lịch việc đối chiếu / rà soát từng kỳ ở Drive 6, 7, 8 và trạng thái

</details></blockquote>

</details>

<details><summary><b>Thư mục FORM DRIVE PHÒNG SẢN XUẤT (MỚI)</b> (8 tệp)</summary>

<blockquote><details><summary>BIÊN BẢN XÁC NHẬN TỒN KHO CÁC NCC GC (11 sheet)</summary>

- [Mở trang của tệp](16-bien-ban-xac-nhan-ton-kho-cac-ncc-gc.md)
- [Xac nhan ton kho ](16-bien-ban-xac-nhan-ton-kho-cac-ncc-gc.md#f16-s0)
- [danh sach ncc gia cong](16-bien-ban-xac-nhan-ton-kho-cac-ncc-gc.md#f16-s1)
- [Xac nhan ton kho Yamato](16-bien-ban-xac-nhan-ton-kho-cac-ncc-gc.md#f16-s2)
- [Xac nhan ton kho An Nông](16-bien-ban-xac-nhan-ton-kho-cac-ncc-gc.md#f16-s3)
- [Xac nhan ton kho Au Việt](16-bien-ban-xac-nhan-ton-kho-cac-ncc-gc.md#f16-s4)
- [Xac nhan ton kho BVTV viet n](16-bien-ban-xac-nhan-ton-kho-cac-ncc-gc.md#f16-s5)
- [Xac nhan ton kho Basel](16-bien-ban-xac-nhan-ton-kho-cac-ncc-gc.md#f16-s6)
- [Xac nhan ton kho Ha Long](16-bien-ban-xac-nhan-ton-kho-cac-ncc-gc.md#f16-s7)
- [Xac nhan ton kho Niem Tin Viet](16-bien-ban-xac-nhan-ton-kho-cac-ncc-gc.md#f16-s8)
- [Xac nhan ton kho- phap- chau au](16-bien-ban-xac-nhan-ton-kho-cac-ncc-gc.md#f16-s9)
- [Xac nhan ton kho Thai Nong](16-bien-ban-xac-nhan-ton-kho-cac-ncc-gc.md#f16-s10)

</details></blockquote>

<blockquote><details><summary>Bản sao của 3. XUẤT NHẬP TỒN NL, BTP (36 sheet)</summary>

- [Mở trang của tệp](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md)
- [QUY TẮC](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s0)
- [QUẢN LÝ NHÃN MÁC](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s1)
- [0. Mục lục](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s2)
- [Điều Phối (mới)](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s3)
- [1.Data 1 (CŨ)](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s4)
- [Data 1 (mới)](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s5)
- [1.1 DS Và Dòng công thức BTP](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s6)
- [2. Theo dõi công thức mới](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s7)
- [2.1 Theo dõi test mẫu](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s8)
- [3.BDM BTP](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s9)
- [3.1 Tính lượng NL & giá BTP (Tạ](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s10)
- [3.2 Kháo sát Giá NLBTP (mới)](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s11)
- [4. DS PHỐI BTP](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s12)
- [4.1 LSX BTP](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s13)
- [Nháp (cá nhân)](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s14)
- [5. Khảo sát NLBTP KD](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s15)
- [5.1 Thông tin trả kết quả NLBTP](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s16)
- [5.2 Điều phối ĐH NLBTP](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s17)
- [6. Xuất kho ngoài sản xuất](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s18)
- [6.1 Xuất kho Theo ĐH Thành Phẩm](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s19)
- [Nhập kho NLBTP](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s20)
- [8. Tồn kho chi tiết SX](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s21)
- [TỒN KHO MẪU 9.10](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s22)
- [8.1 Tồn kho Tổng SX](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s23)
- [LỊCH SỬ TỪ SỰ CỐ ](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s24)
- [YÊU CẦU XỬ LÝ LẠI ĐƠN HÀNG](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s25)
- [9. Tồn kho chi tiết Kinh Doanh](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s26)
- [9.1 Tồn kho Tổng Kinh Doanh](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s27)
- [10. DỮ LIỆU NCC](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s28)
- [10.1 ĐỐI CHIẾU NCC](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s29)
- [10.2 ĐỐI CHIẾU CÁC LẦN ](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s30)
- [10.3 LỊCH SỬ ĐỐI CHIẾU](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s31)
- [10.Sổ tổng hợp tồn kho - có giá](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s32)
- [Báo cáo](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s33)
- [Chi tiết báo cáo](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s34)
- [Báo cáo xử lý](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s35)

</details></blockquote>

<blockquote><details><summary>DEGO_Dieu_Phoi_San_Xuat_Checklist_Tai_Lieu_v2 (6 sheet)</summary>

- [Mở trang của tệp](18-dego-dieu-phoi-san-xuat-checklist-tai-lieu-v2.md)
- [Checklist_Ho_So](18-dego-dieu-phoi-san-xuat-checklist-tai-lieu-v2.md#f18-s0)
- [1_Vi_Du_Ma_Loai](18-dego-dieu-phoi-san-xuat-checklist-tai-lieu-v2.md#f18-s1)
- [2_Vi_Du_Phieu_Kho](18-dego-dieu-phoi-san-xuat-checklist-tai-lieu-v2.md#f18-s2)
- [3_Mau_Phieu_Dinh_Muc](18-dego-dieu-phoi-san-xuat-checklist-tai-lieu-v2.md#f18-s3)
- [4_Bien_Ban_Ton_Kho](18-dego-dieu-phoi-san-xuat-checklist-tai-lieu-v2.md#f18-s4)
- [6_Danh_Sach_Kho](18-dego-dieu-phoi-san-xuat-checklist-tai-lieu-v2.md#f18-s5)

</details></blockquote>

<blockquote><details><summary>DRIVE ĐẦU VÀO SX 11.09.2026 (chốt) (12 sheet)</summary>

- [Mở trang của tệp](19-drive-dau-vao-sx-11-09-2026-chot.md)
- [Nháp chung](19-drive-dau-vao-sx-11-09-2026-chot.md#f19-s0)
- [Mục lục](19-drive-dau-vao-sx-11-09-2026-chot.md#f19-s1)
- [Admin](19-drive-dau-vao-sx-11-09-2026-chot.md#f19-s2) — Quản lý thông tin lick chọn chung cho toàn bộ phận sản xuất Công ty (nội bộ) Bộ phận Kho Đ
- [Data thu mua](19-drive-dau-vao-sx-11-09-2026-chot.md#f19-s3) — Chính sách thu mua MOQ thu mua, thông tin sản phẩm thu mua, NCC thu mua, đơn vị vận chuyển
- [Data pháp lý (Tổng)](19-drive-dau-vao-sx-11-09-2026-chot.md#f19-s4)
- [Data NLBTP](19-drive-dau-vao-sx-11-09-2026-chot.md#f19-s5)
- [Data TP](19-drive-dau-vao-sx-11-09-2026-chot.md#f19-s6) — Dữ liệu ĐP TP quản lý liên quan NCC GC (theo Mục lục)
- [Data VTBB](19-drive-dau-vao-sx-11-09-2026-chot.md#f19-s7) — - Bao gồm: chai, túi/gói, xô, can, lon, hộp, thùng, nhãn dán thùng, cốc, seal... - Tiếp nh
- [Data đồng bộ NCC GC](19-drive-dau-vao-sx-11-09-2026-chot.md#f19-s8) — Cơ sở đồng bộ và đối chiếu mã, tên nguyên liệu/BTP giữa sxDEGO và nhà cung cấp (NCC), đảm 
- [Data NCC GC](19-drive-dau-vao-sx-11-09-2026-chot.md#f19-s9) — Có điều chỉnh giữ DATA TP- Xong (theo Mục lục)
- [Data QLDL](19-drive-dau-vao-sx-11-09-2026-chot.md#f19-s10) — Chi phí nhập khẩu Phí gia công phối trộn Phí gia công sang chai đóng gói (theo Mục lục)
- [Data HH](19-drive-dau-vao-sx-11-09-2026-chot.md#f19-s11) — Làm data gốc hàng hóa cho các bộ phận xử lý (theo Mục lục)

</details></blockquote>

<blockquote><details><summary>Pháp Lý sản xuất (9 sheet)</summary>

- [Mở trang của tệp](20-phap-ly-san-xuat.md)
- [Mục Lục](20-phap-ly-san-xuat.md#f20-s0)
- [DATA 1](20-phap-ly-san-xuat.md#f20-s1)
- [1. ĐỦ ĐK SX, BB](20-phap-ly-san-xuat.md#f20-s2) — Theo dõi điều kiện đủ điều kiện sản xuất / buôn bán của từng NCC: loại đủ điều kiện, nhóm 
- [2. SP](20-phap-ly-san-xuat.md#f20-s3) — Danh mục pháp lý sản phẩm: ủy quyền (số, ngày hiệu lực, ngày hết hạn, bên cho thuê – bên n
- [2.1 TRINH ABA](20-phap-ly-san-xuat.md#f20-s4) — Bảng pháp lý sản phẩm trình ABA: hiện trạng kinh doanh, ủy quyền, giấy đăng ký / lưu hành,
- [2.2 NCC GC SH](20-phap-ly-san-xuat.md#f20-s5) — Pháp lý sản phẩm của NCC gia công / sở hữu (cùng cấu trúc với sheet 2. SP): ủy quyền, giấy
- [3. SỰ CỐ](20-phap-ly-san-xuat.md#f20-s6) — Ghi nhận và xử lý sự cố phát sinh (chưa có giấy, hết hạn, sai…): phân rã công việc, phân t
- [4. DUYỆT ĐƠN HÀNG](20-phap-ly-san-xuat.md#f20-s7) — Duyệt đơn hàng: thông tin đơn đặt hàng (PO, NCC, mã hàng, số lượng, ngày yêu cầu, nhãn / B
- [HỢP ĐỒNG (coppy QLDL)](20-phap-ly-san-xuat.md#f20-s8)

</details></blockquote>

<blockquote><details><summary>QUY TRÌNH SẢN XUẤT 09.07.2026 (26 sheet)</summary>

- [Mở trang của tệp](21-quy-trinh-san-xuat-09-07-2026.md)
- [TIẾN ĐỘ DRIVE](21-quy-trinh-san-xuat-09-07-2026.md#f21-s0)
- [ĐẦU VÀO ĐẦU RA](21-quy-trinh-san-xuat-09-07-2026.md#f21-s1)
- [MỤC LỤC](21-quy-trinh-san-xuat-09-07-2026.md#f21-s2)
- [6. QT QUẢN LÝ NCC GC](21-quy-trinh-san-xuat-09-07-2026.md#f21-s3) — Lập BĐM TP, lấy hóa đơn, Lập Lệnh sản xuất, Phiếu xuất/nhập kho, đối chiếu, thanh toán Cập
- [1. QT LÀM VIỆC VỚI NCC MỚI](21-quy-trinh-san-xuat-09-07-2026.md#f21-s4) — Kiểm tra pháp lý, danh mục hợp tác, kiểm tra mẫu sản phẩm, chính sách hợp tác (Bảng giá, H
- [1.1 QT DỪNG LÀM VIỆC NCC GC.](21-quy-trinh-san-xuat-09-07-2026.md#f21-s5) — - Kiểm soát chặt chẽ toàn bộ quy trình chấm dứt hợp tác và ngưng giao dịch với Nhà cung cấ
- [2. QT KHAI BÁO SX](21-quy-trinh-san-xuat-09-07-2026.md#f21-s6) — Khai báo các mã (NL, BTP, VTBB, HH) của Công ty Đồng bộ được mã với NCC GC Khai báo tạo Da
- [2.1 QT KHAI BÁO MÃ YÊU CẦU ĐẶT ](21-quy-trinh-san-xuat-09-07-2026.md#f21-s7) — Khi phát sinh dữ liệu mới cần được quản lý Đảm bảo đồng bộ hệ thống quản lý dữ liệu sản xu
- [3. QT KHẢO SÁT VÀ TÍNH GIÁ VỐN](21-quy-trinh-san-xuat-09-07-2026.md#f21-s8) — Khảo sát và tính giá vốn theo yêu cầu khi chưa có đơn đặt hàng hoặc cập nhật khi có thay đ
- [4. QT QL ĐƠN HÀNG SX GC](21-quy-trinh-san-xuat-09-07-2026.md#f21-s9) — Tiếp nhận và xử lý dữ liệu Kiểm tra và duyệt đơn hàng: pháp lý, giá, dòng công thức, bản đ
- [5. QT PHÁP LÝ SẢN XUẤT](21-quy-trinh-san-xuat-09-07-2026.md#f21-s10) — Kiểm tra tên hoạt chất trong PHụ lục giấy đủ đk sx NCC GC ---> bổ sung drive lưu pháp lý g
- [7. QT BĐM THUẾ](21-quy-trinh-san-xuat-09-07-2026.md#f21-s11) — QUY TRÌNH THỰC HIỆN BẢNG ĐỊNH MỨC THUẾ (theo Mục lục)
- [8. QT QL NLBTP](21-quy-trinh-san-xuat-09-07-2026.md#f21-s12)
- [10. QT QL DVVC](21-quy-trinh-san-xuat-09-07-2026.md#f21-s13) — Thanh toán dịch vụ vận chuyển dựa trên bảng kê trên app mỗi tháng (theo Mục lục)
- [9. QT QL VTBB](21-quy-trinh-san-xuat-09-07-2026.md#f21-s14) — Khảo sát, bản định mức, dự trù, xuất, nhập, chuyển, tồn, công nghệ sản xuất, cọc nhãn, kiể
- [12. QT XL SỰ CỐ SAU SX](21-quy-trinh-san-xuat-09-07-2026.md#f21-s15) — Các bước tiếp nhận, xử lý và theo dõi tiến độ cho các sự cố phát sinh sau sản xuất và giao
- [11. QT XL SỰ CỐ TRONG SX](21-quy-trinh-san-xuat-09-07-2026.md#f21-s16) — Các bước tiếp nhận, xử lý và theo dõi tiến độ cho các sự cố phát sinh trong sản xuất (theo
- [13. LINK DRIVE](21-quy-trinh-san-xuat-09-07-2026.md#f21-s17) — Các tệp lưu trữ, xử lý thông tin cần quản lý, theo dõi được đề cập trong quy trình (theo M
- [14. MẪU BIỂU](21-quy-trinh-san-xuat-09-07-2026.md#f21-s18) — Các mẫu, biểu sử dụng trong toàn bộ quy trình (theo Mục lục)
- [15. NHÓM ZALO](21-quy-trinh-san-xuat-09-07-2026.md#f21-s19) — Các nhóm liên hệ xử lý công việc được đề cập trong quy trình (theo Mục lục)
- [16. THUẬT NGỮ, VIẾT TẮT](21-quy-trinh-san-xuat-09-07-2026.md#f21-s20) — Giải thích các từ ngữ viết tắt, các thuật ngữ được sử dụng trong quy trình (theo Mục lục)
- [17. TT NCC GC](21-quy-trinh-san-xuat-09-07-2026.md#f21-s21) — Thống kê các dữ liệu liên quan NCC GC (theo Mục lục)
- [18. TT SP](21-quy-trinh-san-xuat-09-07-2026.md#f21-s22) — Thống kê các dữ liệu liên quan đến sản phẩm sản xuất tại các NCC GC (theo Mục lục)
- [19. TIÊU CHÍ ĐÁNH GIÁ NCC GC](21-quy-trinh-san-xuat-09-07-2026.md#f21-s23) — Thông kê tiêu chí đánh giá NCC GC và thang điểm lựa chọn NCC GC trên năng lực và đáp ứng y
- [20. LƯU TRỮ](21-quy-trinh-san-xuat-09-07-2026.md#f21-s24) — Xây nguyên tắc đặt tên và cách lưu trữ file, folder (theo Mục lục)
- [21.MẪU KHAI BÁO](21-quy-trinh-san-xuat-09-07-2026.md#f21-s25)

</details></blockquote>

<blockquote><details><summary>Sự cố sản xuất (17 sheet)</summary>

- [Mở trang của tệp](22-su-co-san-xuat.md)
- [Mục Lục](22-su-co-san-xuat.md#f22-s0)
- [Nháp (xem lại)](22-su-co-san-xuat.md#f22-s1)
- [DATA](22-su-co-san-xuat.md#f22-s2)
- [Tồng hợp sự cố](22-su-co-san-xuat.md#f22-s3) — Tổng hợp ghi nhận tất cả sự cố (theo Mục lục)
- [TIẾN ĐỘ XLY CÁC BP](22-su-co-san-xuat.md#f22-s4) — Các bộ phận có liên quan phản hồi kết quả sự cố (theo Mục lục)
- [YÊU CẦU ĐP XLY LẠI](22-su-co-san-xuat.md#f22-s5)
- [Chi Phí Xử Lý (Hạo gửi KD)](22-su-co-san-xuat.md#f22-s6)
- [BC Chi Phí Xử Lý (Hạo gửi KD)](22-su-co-san-xuat.md#f22-s7)
- [FORM IN HẠO](22-su-co-san-xuat.md#f22-s8)
- [BC CHI PHÍ XỬ LÝ THỰC TẾ](22-su-co-san-xuat.md#f22-s9)
- [Chi Phí Xử Lý THỰC TẾ](22-su-co-san-xuat.md#f22-s10)
- [Chi tiết nhập xuất (NCC GC)](22-su-co-san-xuat.md#f22-s11) — Theo dõi chi tiết nhập xuất của NCC trong sự cố (theo Mục lục)
- [Tổng XNT (NCC GC)](22-su-co-san-xuat.md#f22-s12)
- [BC SỰ CỐ](22-su-co-san-xuat.md#f22-s13)
- [SỐ NGÀY LƯU KHO LỖI NCC GC](22-su-co-san-xuat.md#f22-s14)
- [THEO DÕI ĐƠN HÀNG LÙI DATE](22-su-co-san-xuat.md#f22-s15) — để theo dõi lịch sử lùi date đảm bảo pháp lý (theo Mục lục)
- [Huỳnh - Nội dung cần trao đổi v](22-su-co-san-xuat.md#f22-s16)

</details></blockquote>

<blockquote><details><summary>4. XUẤT NHẬP TỒN - VTBB (37 sheet)</summary>

- [Mở trang của tệp](23-4-xuat-nhap-ton-vtbb.md)
- [📖 HƯỚNG DẪN](23-4-xuat-nhap-ton-vtbb.md#f23-s0) — Gợi ý họp 23/06: Cần dữ liệu gì trong các báo cáo này Các điều kiện lọc theo tháng, NCC, K
- [MỤC LỤC](23-4-xuat-nhap-ton-vtbb.md#f23-s1)
- [DATA 1](23-4-xuat-nhap-ton-vtbb.md#f23-s2) — Danh mục, thông tin cố định phục vụ cho các sheet khác của link lấy từ DATA ĐẦU VÀO SX (th
- [DATA 2](23-4-xuat-nhap-ton-vtbb.md#f23-s3) — Mã VTBB, tên VTBB. Data được lấy từ DATA ĐẦU VÀO SX (theo Mục lục)
- [ĐIỀU PHỐI](23-4-xuat-nhap-ton-vtbb.md#f23-s4) — Data lấy dữ liệu của Điều phối Thành phẩm để lấy thông tin xuất đơn hàng Có trả thông tin 
- [YÊU CẦU XỬ LÝ LẠI ĐƠN HÀNG](23-4-xuat-nhap-ton-vtbb.md#f23-s5) — Data lấy dữ liệu của Điều phối Thành phẩm để lấy thông tin đơn hàng yêu cầu xử lý lại hàng
- [LỊCH SỬ TỪ SỰ CỐ ](23-4-xuat-nhap-ton-vtbb.md#f23-s6) — Data đầu vào - nhận từ XLSC (theo Mục lục)
- [DATA THU MUA TRẢ KQ](23-4-xuat-nhap-ton-vtbb.md#f23-s7) — Data lấy từ dữ liệu thu mua trả kết qua mua hàng để lấy thông tin cho nhận hàng Tự trích v
- [KHAI BÁO VTBB](23-4-xuat-nhap-ton-vtbb.md#f23-s8)
- [PYCMUA-KQMUA KD](23-4-xuat-nhap-ton-vtbb.md#f23-s9) — Phiếu yêu cầu mua KD và trả KQ mua cho KD (theo Mục lục)
- [PYC KHẢO SÁT VTBB](23-4-xuat-nhap-ton-vtbb.md#f23-s10) — Phiếu yêu cầu khảo sát KD bao gồm khảo sát giá+khảo sát công nghệ (theo Mục lục)
- [TRẢ KQ KHẢO SÁT VTBB](23-4-xuat-nhap-ton-vtbb.md#f23-s11) — Trả kết quả khảo sát KD (theo Mục lục)
- [KHẢO SÁT CÔNG NGHỆ  VTBB](23-4-xuat-nhap-ton-vtbb.md#f23-s12)
- [CỌC NHÃN VTBB](23-4-xuat-nhap-ton-vtbb.md#f23-s13)
- [MẪU CHO TẶNG VTBB](23-4-xuat-nhap-ton-vtbb.md#f23-s14)
- [THÔNG TIN](23-4-xuat-nhap-ton-vtbb.md#f23-s15) — Lấy từ DATA ĐẦU VÀO SX Thông tin MOQ đặt hàng thu mua, tỷ lệ hao hụt NCC gia công-> hỗ trợ
- [BDM VTBB](23-4-xuat-nhap-ton-vtbb.md#f23-s16) — Bảng định mức vật tư bao bì (theo Mục lục)
- [NHẬP KHO VTBB](23-4-xuat-nhap-ton-vtbb.md#f23-s17) — Nhập kho vật tư bao bì (theo Mục lục)
- [XUẤT KHO VTBB SX](23-4-xuat-nhap-ton-vtbb.md#f23-s18) — Xuất kho vật tư bao bì theo đơn hàng sản xuất - Nhập Mã đơn thì thông tin đơn hàng từ Điều
- [DATA MỚI](23-4-xuat-nhap-ton-vtbb.md#f23-s19)
- [XUẤT KHO VTBB NGOÀI SX](23-4-xuat-nhap-ton-vtbb.md#f23-s20) — Xuất kho VTBB ngoài sản xuất , bao gồm cả phát sinh phát sinh hao hụt (theo Mục lục)
- [TỒN KHO](23-4-xuat-nhap-ton-vtbb.md#f23-s21) — Tồn kho tổng của các thương hiệu, kho, vật tư bao bì luôn chạy mới nhất Tính tự động giá t
- [TỒN KHO THEO KỲ](23-4-xuat-nhap-ton-vtbb.md#f23-s22)
- [TỒN KHO MẪU 9.10](23-4-xuat-nhap-ton-vtbb.md#f23-s23)
- [LỊCH SỬ (BỎ)](23-4-xuat-nhap-ton-vtbb.md#f23-s24)
- [DỮ LIỆU NCC](23-4-xuat-nhap-ton-vtbb.md#f23-s25) — Dữ liệu NCC gia công gửi đối chiếu tồn kho và số lượng, copy dán đủ trường thông tin - đồn
- [ĐỐI CHIẾU NCC](23-4-xuat-nhap-ton-vtbb.md#f23-s26) — Tự động đối chiếu khi đủ dữ liệu của NCC gia công ở sheet" DỮ LIỆU NCC " đối chiếu số lượn
- [ĐỐI CHIẾU CÁC LẦN ](23-4-xuat-nhap-ton-vtbb.md#f23-s27) — Để đối chiếu chênh lệch giữa các lần NCC GC gửi Có lưu lịch sử NCC GC gửi (theo Mục lục)
- [LỊCH SỬ ĐỐI CHIẾU](23-4-xuat-nhap-ton-vtbb.md#f23-s28) — Lưu trữ lại kết quả đối chiếu chênh lệch Chưa theo dõi xử lý sau đối chiếu Chưa xác định P
- [1. Phiếu đề nghị mua hàng hoá d](23-4-xuat-nhap-ton-vtbb.md#f23-s29)
- [3.Phiếu yêu cầu xuất hoá đơn](23-4-xuat-nhap-ton-vtbb.md#f23-s30) — Sử dụng khi xuất hóa đơn theo yêu cầu (theo Mục lục)
- [2.Phiếu đề nghị xuất bán nội bộ](23-4-xuat-nhap-ton-vtbb.md#f23-s31) — Sử dụng khi xuất bán giữ các Thương hiệu (theo Mục lục)
- [4.Phiếu đề nghị xuất ](23-4-xuat-nhap-ton-vtbb.md#f23-s32) — Sử dụng khi nhập xuất vật tư bao bì (theo Mục lục)
- [5. Phiếu đề nghị nhập](23-4-xuat-nhap-ton-vtbb.md#f23-s33) — Sử dụng khi nhập nhập vật tư bao bì (theo Mục lục)
- [6. Phiếu đề nghị chuyển](23-4-xuat-nhap-ton-vtbb.md#f23-s34) — Sử dụng khi luân chuyển vật tư bao bì (theo Mục lục)
- [7.Phiếu đề nghị đưa vào chi phí](23-4-xuat-nhap-ton-vtbb.md#f23-s35) — Sử dụng khi VTBB cần lấy về chi phí công ty (theo Mục lục)
- [9.Phiếu BDM VTBB TP](23-4-xuat-nhap-ton-vtbb.md#f23-s36) — Sử dụng khi lập BDM VTBB thành phẩm (theo Mục lục)

</details></blockquote>

</details>

<details><summary><b>Bản cũ chưa có bản mới</b> (7 tệp)</summary>

<blockquote><details><summary>BC SỰ CỐ SX (25 sheet)</summary>

- [Mở trang của tệp](24-bc-su-co-sx.md)
- [Trang tính1](24-bc-su-co-sx.md#f24-s0)
- [Mục lục](24-bc-su-co-sx.md#f24-s1)
- [Danh mục](24-bc-su-co-sx.md#f24-s2) — Danh mục mã hàng: NCC GC, thương hiệu, QC thùng, giá vốn (theo Mục lục)
- [Mã hàng](24-bc-su-co-sx.md#f24-s3)
- [Sản lượng GC](24-bc-su-co-sx.md#f24-s4) — Sản lượng GC theo tháng và NCC - mẫu số tính tỷ lệ lỗi (theo Mục lục)
- [Tổng hợp sự cố](24-bc-su-co-sx.md#f24-s5) — Tổng hợp sự cố: nhập mã hàng, SL, loại lỗi, nơi phát sinh. Hệ thống tự tra NCC GC, thương 
- [Tiến độ XLY các BP](24-bc-su-co-sx.md#f24-s6) — Tiến độ XLY các BP: gửi yêu cầu Lab/Kế toán/Pháp lý/Kho... kèm hạn trả. Có đủ kết quả -> c
- [Yêu cầu ĐP XLY lại](24-bc-su-co-sx.md#f24-s7)
- [BC Chi tiết SC](24-bc-su-co-sx.md#f24-s8)
- [Chi Phí Xử Lý](24-bc-su-co-sx.md#f24-s9) — Chi phí xử lý, đối tượng chịu, hình thức thu và trạng thái chứng từ (theo Mục lục)
- [Nhập xuất (NCC GC)](24-bc-su-co-sx.md#f24-s10) — Nhập xuất (NCC GC): mọi di chuyển kho/trạng thái ghi 1 dòng. Tổng XNT và Tồn kho lỗi tự tí
- [BC Tổng quan](24-bc-su-co-sx.md#f24-s11) — BC Tổng quan (bức tranh chung) -> BC NCC GC (ai gây ra) -> BC Nhóm lỗi (lỗi ở công đoạn nà
- [Tổng XNT (NCC GC)](24-bc-su-co-sx.md#f24-s12)
- [BC NCC GC](24-bc-su-co-sx.md#f24-s13)
- [BC Nhóm lỗi](24-bc-su-co-sx.md#f24-s14)
- [BC Bộ phận](24-bc-su-co-sx.md#f24-s15)
- [BC Tồn kho lỗi](24-bc-su-co-sx.md#f24-s16)
- [Kiểm tra dữ liệu](24-bc-su-co-sx.md#f24-s17)
- [BC SC x Bộ phận](24-bc-su-co-sx.md#f24-s18)
- [BC Năm NCC](24-bc-su-co-sx.md#f24-s19)
- [BC Chi phí - Trách nhiệm](24-bc-su-co-sx.md#f24-s20)
- [BC Tồn kho chi tiết](24-bc-su-co-sx.md#f24-s21)
- [BC Tần suất lỗi](24-bc-su-co-sx.md#f24-s22)
- [BC Theo tuần](24-bc-su-co-sx.md#f24-s23)
- [Đối chiếu yêu cầu](24-bc-su-co-sx.md#f24-s24)

</details></blockquote>

<blockquote><details><summary>BC VTBB (10 sheet)</summary>

- [Mở trang của tệp](25-bc-vtbb.md)
- [HƯỚNG DẪN](25-bc-vtbb.md#f25-s0)
- [DASHBOARD](25-bc-vtbb.md#f25-s1)
- [BÁO CÁO THÁNG](25-bc-vtbb.md#f25-s2)
- [BÁO CÁO QUÝ](25-bc-vtbb.md#f25-s3)
- [TỔNG HỢP TÙY CHỌN](25-bc-vtbb.md#f25-s4)
- [XNT VTBB](25-bc-vtbb.md#f25-s5)
- [GIAO DỊCH VTBB](25-bc-vtbb.md#f25-s6)
- [DANH MỤC VTBB](25-bc-vtbb.md#f25-s7)
- [MIN MOQ](25-bc-vtbb.md#f25-s8)
- [CẤU HÌNH](25-bc-vtbb.md#f25-s9)

</details></blockquote>

<blockquote><details><summary>BC ĐP THÀNH PHẨM (7 sheet)</summary>

- [Mở trang của tệp](26-bc-dp-thanh-pham.md)
- [HƯỚNG DẪN](26-bc-dp-thanh-pham.md#f26-s0)
- [DASHBOARD](26-bc-dp-thanh-pham.md#f26-s1)
- [BÁO CÁO](26-bc-dp-thanh-pham.md#f26-s2)
- [ĐIỀU PHỐI](26-bc-dp-thanh-pham.md#f26-s3)
- [NHẬP-XUẤT TP](26-bc-dp-thanh-pham.md#f26-s4)
- [SỰ CỐ TP](26-bc-dp-thanh-pham.md#f26-s5)
- [DANH MỤC](26-bc-dp-thanh-pham.md#f26-s6)

</details></blockquote>

<blockquote><details><summary>Bản sao của ĐIỀU PHỒI THÀNH PHẨM (NHÁP) (19 sheet)</summary>

- [Mở trang của tệp](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md)
- [MỤC LỤC](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s0)
- [Data1](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s1) — Danh mục đầu vào ( có Data 1) (theo Mục lục)
- [Thông tin NCC(Data1)](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s2)
- [Quà tặng NCC GC](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s3) — Tặng quà NCC ĐP TP theo dõi để tặng quà NCC => mỗi bộ phận phải có 1 drive đánh giá riêng 
- [Data số ngày cập nhật cho KD](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s4) — Dữ liệu số ngày cần sản xuất cho 1 đơn hàng kèm điều kiện (theo Mục lục)
- [Kết quả KCS Kho Dr.Xanh](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s5) — Kho nhập KCS vào theo đơn hàng để đảm bảo chất lượng, nếu kho xác định đạt thì kho sẽ tự c
- [Lịch sử thông tin NCC GC](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s6) — Lưu lại lịch sử thay đổi của NCC GC trong suốt quá trình làm việc (theo Mục lục)
- [ĐIỀU PHỐI](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s7) — Quản lý tiến độ đơn hàng chưa hoàn thành (theo Mục lục)
- [họp07.10](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s8)
- [YÊU CẦU XỬ LÝ LẠI ](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s9) — Yêu cầu xử lý lại đối với hàng sự cố. Xem lại duyệt đơn hàng xử lý lại của sự cố có giống 
- [DUYỆT ĐƠN HÀNG](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s10) — Thông tin duyệt đơn của các nhóm bộ phận trong phòng sx: - ĐP NL/BTP - ĐP VTBB - GV - Pháp
- [GỬI ĐƠN NCC](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s11) — GỬI ĐƠN NCC (Công thức NL+link VTBB từ drive) (theo Mục lục)
- [NHẬP-XUẤT TP](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s12) — Xem lại quy tắc đặt mã đơn đặt hàng , mã đơn xử lý lại (theo Mục lục)
- [BC TỒN KHO TẠI NCC GC](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s13)
- [BC GỬI KHO](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s14) — Báo cáo lấy từ báo cáo tồn kho + với check hóa đơn của sheet Nhập xuất TP (theo Mục lục)
- [DS NHẬN HÀNG](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s15) — Phiếu gửi thông tin nhận hàng cho NCC GC (theo Mục lục)
- [LỊCH NGHỈ LỄ NCC](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s16) — Lịch nghỉ lễ các NCC GC điều phối TP cập nhật (theo Mục lục)
- [P.NHẬP KHO TP](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s17) — - Mẫu phiếu đề nghị nhập kho thành phẩm sau sản xuất - Xuất kho bán hàng cho các công ty n
- [P.XUẤT BÁN HÀNG](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s18) — - Mẫu phiếu đề nghị nhập kho thành phẩm sau sản xuất - Xuất kho bán hàng cho các công ty n

</details></blockquote>

<blockquote><details><summary>CHECKLIST NCC GC MỚI (7 sheet)</summary>

- [Mở trang của tệp](28-checklist-ncc-gc-moi.md)
- [DANH SÁCH TỔNG](28-checklist-ncc-gc-moi.md#f28-s0)
- [Mẫu 01 - Checklist DM hợp tác](28-checklist-ncc-gc-moi.md#f28-s1)
- [Mẫu 02 - Checklist HĐ](28-checklist-ncc-gc-moi.md#f28-s2)
- [Mẫu 03-Nhóm làm việc NCC GC](28-checklist-ncc-gc-moi.md#f28-s3)
- [Mẫu 04-TỔNG HỢP GIÁ NCC GC](28-checklist-ncc-gc-moi.md#f28-s4)
- [Mẫu 05- BIÊN BẢN NỘI BỘ](28-checklist-ncc-gc-moi.md#f28-s5)
- [Mẫu 06-CHECKLIST PHÁP LÝ NGƯNG ](28-checklist-ncc-gc-moi.md#f28-s6)

</details></blockquote>

<blockquote><details><summary>ĐÁNH GIÁ NGƯNG HỢP TÁC NCC (14 sheet)</summary>

- [Mở trang của tệp](29-danh-gia-ngung-hop-tac-ncc.md)
- [RÀ SOÁT QT DỪNG LÀM VIỆC](29-danh-gia-ngung-hop-tac-ncc.md#f29-s0)
- [TỔNG HỢP](29-danh-gia-ngung-hop-tac-ncc.md#f29-s1)
- [1.1 PHÁP LÝ SX](29-danh-gia-ngung-hop-tac-ncc.md#f29-s2)
- [1.2 ĐP VTBB](29-danh-gia-ngung-hop-tac-ncc.md#f29-s3)
- [1.3 ĐP NL-BTP](29-danh-gia-ngung-hop-tac-ncc.md#f29-s4)
- [1.4 ĐP TP](29-danh-gia-ngung-hop-tac-ncc.md#f29-s5)
- [1.5 QLDL](29-danh-gia-ngung-hop-tac-ncc.md#f29-s6)
- [1.6 GIÁ VỐN](29-danh-gia-ngung-hop-tac-ncc.md#f29-s7)
- [1.7 XLSC](29-danh-gia-ngung-hop-tac-ncc.md#f29-s8)
- [2 KINH DOANH](29-danh-gia-ngung-hop-tac-ncc.md#f29-s9)
- [3 R&D](29-danh-gia-ngung-hop-tac-ncc.md#f29-s10)
- [5 KHO](29-danh-gia-ngung-hop-tac-ncc.md#f29-s11)
- [6 GIÁM ĐỐC](29-danh-gia-ngung-hop-tac-ncc.md#f29-s12)
- [QT DỪNG LÀM VIỆC NCC GC](29-danh-gia-ngung-hop-tac-ncc.md#f29-s13)

</details></blockquote>

<blockquote><details><summary>ĐÁNH GIÁ ĐỊNH KÌ NCC GC (6 sheet)</summary>

- [Mở trang của tệp](30-danh-gia-dinh-ki-ncc-gc.md)
- [HƯỚNG DẪN](30-danh-gia-dinh-ki-ncc-gc.md#f30-s0)
- [NHẬP ĐIỂM](30-danh-gia-dinh-ki-ncc-gc.md#f30-s1)
- [VẤN ĐỀ & PHƯƠNG ÁN](30-danh-gia-dinh-ki-ncc-gc.md#f30-s2)
- [TỔNG HỢP](30-danh-gia-dinh-ki-ncc-gc.md#f30-s3)
- [ĐIỂM TIÊU CHÍ](30-danh-gia-dinh-ki-ncc-gc.md#f30-s4)
- [TIÊU CHÍ](30-danh-gia-dinh-ki-ncc-gc.md#f30-s5)

</details></blockquote>

</details>

## Bước làm việc theo tệp hướng dẫn

<details><summary><b>Drive QL Giá vốn</b> (14 bước)</summary>

| Bước | Việc | Tệp | Sheet | Kết quả / chuyển tiếp |
|---|---|---|---|---|
| B1 | Cập nhật dữ liệu gốc | [1. ĐẦU VÀO GIÁ VỐN](02-1-dau-vao-gia-von.md) | [Data TP](02-1-dau-vao-gia-von.md#f02-s10), [Data NCC GC](02-1-dau-vao-gia-von.md#f02-s11), [Bảng giá NCC GC](02-1-dau-vao-gia-von.md#f02-s12), [BDM TP](02-1-dau-vao-gia-von.md#f02-s13), [Phí phối NCC GC](02-1-dau-vao-gia-von.md#f02-s16), [Phí đóng gói NCC GC](02-1-dau-vao-gia-von.md#f02-s17), [Giá Nhập kho NLBTP](02-1-dau-vao-gia-von.md#f02-s20), [Tồn kho chi tiết BTP SX](02-1-dau-vao-gia-von.md#f02-s21), [Tỷ giá & cước vận chuyển](02-1-dau-vao-gia-von.md#f02-s29) | Nguồn cho Drive 2, 3, 5 |
| B2 | Nhận yêu cầu khảo sát của KD | [2. KD CHÍNH SÁCH NCC GC – KHẢO SÁT GIÁ – ĐẶT HÀNG NL_BTP_VTBB](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md) | [Khảo sát NLBTPVTBB KD](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s4) | Danh sách việc cần làm |
| B3 | Chính sách NCC & yêu cầu mua | [2. KD CHÍNH SÁCH NCC GC – KHẢO SÁT GIÁ – ĐẶT HÀNG NL_BTP_VTBB](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md) | [Thông tin NCC GC](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s8), [Chính sách BTP và TP NCC GC](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s9), [YC mua NLBTP](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s6), [YC mua VTBB](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s7) | KD tra cứu |
| B4 | Tách yêu cầu | [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md) | [Khảo sát NL-BTP (Tách từ KD)](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s2), [Khảo sát VTBB (Tách từ KD)](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s3) | Chuyển sang tính giá |
| B5 | Nhận giá BTP từ Điều phối | [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md) | [Tính giá NLBTP (nhận tử ĐP BTP)](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s11) | Giá BTP phía ĐP |
| B6 | GV tự tính giá BTP | [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md) | [Tính giá NLBTP (nhận tử ĐP BTP)](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s11), [Tính giá NLBTP (tự tính)](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s12) | Giá BTP phía GV |
| B7 | So sánh & sếp duyệt giá NL/BTP | [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md) | [So sánh giá NLBTP (Duyệt & Báo ](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s13), [Nhật ký duyệt giá](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s18) | Giá chốt; tick Đã báo KD |
| B8 | Trả kết quả khảo sát | [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md) | [Thông tin trả kết quả NL-BTP KD](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s4), [Khảo sát NL-BTP-VTBB KD](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s1), [Tổng hợp trả KQ NL-BTP-VTBB KD](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s6) | Drive 2: Thông tin trả kết quả NL/BTP/VTBB KD |
| B9 | Phí phối & phí đóng gói | [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md) | [Phí phối và Phí đóng gói NCC GC](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s7), [Xử lý giá phí phối](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s8) | Phí phối và phí đóng gói (Trả KQ KD) → Drive 4 |
| B10 | Bảng giá NCC GC | [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md) | [Bảng giá NCC GC](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s14), [Cập nhật bảng giá KD](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s15) | Drive 4: 4. Danh sách giá cập nhật liên tục |
| B11 | Theo dõi SL theo hợp đồng | [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md) | [Theo dõi SL đơn hàng theo HĐ](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s17) | SL còn lại, % thực hiện → Drive 4 sheet 5 |
| B12 | Cập nhật bảng giá cho KD |  |  | KD dùng báo giá khách |
| B13 | Duyệt đơn hàng & giá TP | [5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV)](05-5-duyet-don-hang-btp-va-tp-gv.md) | [ĐIỀU PHỐI](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s2), [DUYỆT ĐƠN HÀNG (ĐP TP)](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s3), [Chi tiết giá TP SX-KD (dự kiến ](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s11), [Tổng hợp giá TP SX-KD (dự kiến ](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s12), [Mẫu duyệt giá TP](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s13) | Đơn được duyệt; Drive 3 đối chiếu |
| B14 | Báo kế toán | [6. BÁO CÁO GIÁ VỐN KINH DOANH – GỬI KẾ TOÁN](06-6-bao-cao-gia-von-kinh-doanh-gui-ke-toan.md) | [1. Báo cáo giá vốn KD 2026](06-6-bao-cao-gia-von-kinh-doanh-gui-ke-toan.md#f06-s2), [2. Thay đổi giá (báo KT)](06-6-bao-cao-gia-von-kinh-doanh-gui-ke-toan.md#f06-s3) | KT xác nhận ở 3 cột KT |

</details>

<details><summary><b>Drive QLDL (mới)</b> (8 bước)</summary>

| Bước | Việc | Tệp | Sheet | Kết quả / chuyển tiếp |
|---|---|---|---|---|
| B1 | Nhận dữ liệu NCC GC | [1. ĐẦU VÀO NCC GC](08-1-dau-vao-ncc-gc.md) | [Bảng giá NCC GC](08-1-dau-vao-ncc-gc.md#f08-s2), [Phí phối NCC GC](08-1-dau-vao-ncc-gc.md#f08-s3), [Phí đóng gói NCC GC](08-1-dau-vao-ncc-gc.md#f08-s4), [Pháp Lý NCC GC](08-1-dau-vao-ncc-gc.md#f08-s5), [Hợp đồng NCC](08-1-dau-vao-ncc-gc.md#f08-s6), [Tồn kho NCC](08-1-dau-vao-ncc-gc.md#f08-s7), [Chi Phí hao hụt- lưu kho-CP khá](08-1-dau-vao-ncc-gc.md#f08-s8), [CÔNG NỢ NCC GC GỬI](08-1-dau-vao-ncc-gc.md#f08-s1), [Điều khoản thanh toán NCC](08-1-dau-vao-ncc-gc.md#f08-s9) | Giá → Drive 4 · Chi phí → Drive 6 · Tồn kho → Drive 7 · Công nợ → Drive 8 |
| B2 | Nhận dữ liệu nội bộ | [2. Đầu vào nội bộ QLDL](09-2-dau-vao-noi-bo-qldl.md) | [Tổng hợp đơn hàng](09-2-dau-vao-noi-bo-qldl.md#f09-s2), [Pháp lý sản phẩm](09-2-dau-vao-noi-bo-qldl.md#f09-s1), [NHẬP KHO VTBB](09-2-dau-vao-noi-bo-qldl.md#f09-s7), [XK SX BTP](09-2-dau-vao-noi-bo-qldl.md#f09-s17), [Đối chiếu tồn kho VTBB](09-2-dau-vao-noi-bo-qldl.md#f09-s10), [Đơn hàng sự cố](09-2-dau-vao-noi-bo-qldl.md#f09-s5), [XUẤT NHẬP TP](09-2-dau-vao-noi-bo-qldl.md#f09-s16) | → Drive 3, 4, 6, 7 |
| B3 | Duyệt đơn hàng | [3. Duyệt đơn hàng QLDL](10-3-duyet-don-hang-qldl.md) | [Tổng duyệt đơn hàng](10-3-duyet-don-hang-qldl.md#f10-s2), [Đơn hàng ĐP NLBTP](10-3-duyet-don-hang-qldl.md#f10-s4), [XỬ LÝ LẠI ](10-3-duyet-don-hang-qldl.md#f10-s6), [Nhật ký phê duyệt](10-3-duyet-don-hang-qldl.md#f10-s7) | Đơn đủ điều kiện → lập LSX ở Drive 4 |
| B4 | BDM TP, LSX, phiếu | [4. BDM thành phẩm](11-4-bdm-thanh-pham.md) | [BDM TP](11-4-bdm-thanh-pham.md#f11-s8), [Tổng hợp LSX TP](11-4-bdm-thanh-pham.md#f11-s12), [Phiếu xuất kho SX TP](11-4-bdm-thanh-pham.md#f11-s15), [Tổng hợp xuất bán TP](11-4-bdm-thanh-pham.md#f11-s16), [CP khác từ NCC GC](11-4-bdm-thanh-pham.md#f11-s9) | Công nợ TP đóng gói → Drive 6 |
| B5 | Theo dõi mua NL / BTP / VTBB | [5. Theo dõi mua NL_BTP_VTBB (QLDL)](12-5-theo-doi-mua-nl-btp-vtbb-qldl.md) | [Tiến độ mua, trả hàng](12-5-theo-doi-mua-nl-btp-vtbb-qldl.md#f12-s1), [Phiếu chuyển kho](12-5-theo-doi-mua-nl-btp-vtbb-qldl.md#f12-s2) | → Drive 6 (CN VTBB, NL, BTP) |
| B6 | Ghi nhận công nợ, chi phí, hóa đơn | [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md) | [CN Phí phối](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s4), [CN XLSC](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s7), [Theo dõi hiện trạng hoá đơn](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s5) | TỔNG HỢP CÔNG NỢ NCC → Drive 8 |
| B7 | Đối chiếu tồn kho & LK – HH | [7. Đối chiếu tồn kho](14-7-doi-chieu-ton-kho.md) | [Đối chiếu tồn kho hàng lỗi](14-7-doi-chieu-ton-kho.md#f14-s5), [Tổng hợp kết quả đối chiếu tồn ](14-7-doi-chieu-ton-kho.md#f14-s6) | Chênh lệch LK – HH → Drive 6 |
| B8 | Đối chiếu công nợ, dự chi, thanh toán | [8. Đối chiếu công nợ NCC, thanh toán và dự chi (QLDL)](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md) | [Dự chi NCC](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s11), [BC DỰ CHI THEO THÁNG](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s14), [Chi tiết thanh toán](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s12), [Tổng hợp thanh toán](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s13), [Lịch kỳ đối chiếu & nhắc việc](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s15) | Số dư công nợ, kế hoạch chi |

</details>

## Sheet có cột ghi là tính nhưng chưa có công thức

Các sheet này đang là bản phác: số gõ tay, chữ chú nói là công thức. Cần phòng cho công thức thật.

- [0. HƯỚNG DẪN & QUY TRÌNH LÀM VIỆC – DRIVE QL GIÁ VỐN · 1. Quy trình làm việc](01-0-huong-dan-quy-trinh-lam-viec-drive-ql-gia-von.md#f01-s0): B B. CÁC BƯỚC CHI TIẾT > Công việc, D B. CÁC BƯỚC CHI TIẾT > Sheet
- [1. ĐẦU VÀO GIÁ VỐN · YÊU CẦU XỬ LÝ LẠI ](02-1-dau-vao-gia-von.md#f02-s8): Q SẢN PHẨM SAU XỬ LÝ > Thương hiệu, S SẢN PHẨM SAU XỬ LÝ > Tên hàng, T SẢN PHẨM SAU XỬ LÝ > Tên pháp lý, U SẢN PHẨM SAU XỬ LÝ > ĐVT
- [1. ĐẦU VÀO GIÁ VỐN · Tính lượng NL & giá BTP (Tạm du](02-1-dau-vao-gia-von.md#f02-s23): E Chạy auto, F Chạy auto, G Chạy auto, H Chạy auto
- [1. ĐẦU VÀO GIÁ VỐN · Tỷ giá & cước vận chuyển](02-1-dau-vao-gia-von.md#f02-s29): C Giá trị, D ĐVT, F Đến ngày
- [2. KD CHÍNH SÁCH NCC GC – KHẢO SÁT GIÁ – ĐẶT HÀNG NL_BTP_VTBB · Mục Lục](03-2-kd-chinh-sach-ncc-gc-khao-sat-gia-dat-hang-nl-btp-vtbb.md#f03-s0): E NỘI DUNG THỰC HIỆN
- [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN · Mục Lục](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s0): B TÊN QUY TRÌNH, C GẮN LINK, E NỘI DUNG THỰC HIỆN
- [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN · Tính giá NLBTP (nhận tử ĐP BTP)](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s11): E Chạy auto, F Chạy auto, G Chạy auto, H Chạy auto
- [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN · So sánh giá NLBTP (Duyệt & Báo ](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s13): M TỰ TÍNH > Phí phối / kg, lít, Q SO SÁNH > Chênh lệch (Tự tính − ĐP)
- [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN · Tổng hợp giá TP SX-KD (dự kiến ](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s16): B CT, C CT, D CT, E CT, F CT, G CT, H CT, I CT, J CT, K CT, L CT, M CT, O CT, P CT, Q CT, R CT, S CT, T CT, U CT, V CT, W CT, X CT, Y CT, AD CT, AE CT, AF CT, AG CT, AH CT, AI CT, AJ CT, AM CT, AN CT
- [3. KHẢO SÁT GV - CÔNG VIỆC CẦN THỰC HIỆN · Theo dõi SL đơn hàng theo HĐ](04-3-khao-sat-gv-cong-viec-can-thuc-hien.md#f04-s17): L THỰC HIỆN HỢP ĐỒNG (tự tính) > SL KD đã lên
- [5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) · Tổng hợp giá TP SX-KD (dự kiến ](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s12): B CT, C CT, D CT, E CT, F CT, G CT, H CT, I CT, J CT, K CT, L CT, M CT, O CT, P CT, Q CT, R CT, S CT, T CT, U CT, V CT, W CT, X CT, Y CT, AD CT, AE CT, AF CT, AG CT, AH CT, AI CT, AJ CT, AM CT, AN CT
- [5. DUYỆT ĐƠN HÀNG BTP VÀ TP (GV) · YÊU CẦU XỬ LÝ LẠI ](05-5-duyet-don-hang-btp-va-tp-gv.md#f05-s17): Q SẢN PHẨM SAU XỬ LÝ > Thương hiệu, S SẢN PHẨM SAU XỬ LÝ > Tên hàng, T SẢN PHẨM SAU XỬ LÝ > Tên pháp lý, U SẢN PHẨM SAU XỬ LÝ > ĐVT
- [2. Đầu vào nội bộ QLDL · Pháp lý đơn hàng](09-2-dau-vao-noi-bo-qldl.md#f09-s3): AI Kết quả đã xử lý từ cột AK-AW > Dòng hoá đơn, AJ Kết quả đã xử lý từ cột AK-AW > Rủi ro phải chấp nhận
- [2. Đầu vào nội bộ QLDL · BĐM BTP](09-2-dau-vao-noi-bo-qldl.md#f09-s8): AA CHI TIẾT BDM / 1000KG > Chạy công thức tô màu
- [2. Đầu vào nội bộ QLDL · Chi Phí Xử Lý THỰC TẾ (sự cố)](09-2-dau-vao-noi-bo-qldl.md#f09-s13): C Chạy tự động từ Tồng hợp sự cố theo mã sự cố > Mã hàng, D Chạy tự động từ Tồng hợp sự cố theo mã sự cố > Tên hàng, E Chạy tự động từ Tồng hợp sự cố theo mã sự cố > TÊN PHÁP LÝ, F Chạy tự động từ Tồng hợp sự cố theo mã sự cố > Thương hiệu, G Chạy tự động từ Tồng hợp sự cố theo mã sự cố > NCC GC
- [3. Duyệt đơn hàng QLDL · XỬ LÝ LẠI ](10-3-duyet-don-hang-qldl.md#f10-s6): Q SẢN PHẨM SAU XỬ LÝ > Thương hiệu, S SẢN PHẨM SAU XỬ LÝ > Tên hàng, T SẢN PHẨM SAU XỬ LÝ > Tên pháp lý, U SẢN PHẨM SAU XỬ LÝ > ĐVT
- [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn · CN chiết khấu và phí phạt NCC](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s12): A STT LSX
- [7. Đối chiếu tồn kho · So sánh các lần đồi chiếu (tồn ](14-7-doi-chieu-ton-kho.md#f14-s7): A STT
- [7. Đối chiếu tồn kho · So sánh các lần đồi chiếu (LK -](14-7-doi-chieu-ton-kho.md#f14-s9): A STT
- [8. Đối chiếu công nợ NCC, thanh toán và dự chi (QLDL) · So sánh các lần đồi chiếu](15-8-doi-chieu-cong-no-ncc-thanh-toan-va-du-chi-qldl.md#f15-s9): A STT
- [Bản sao của 3. XUẤT NHẬP TỒN NL, BTP · 10.2 ĐỐI CHIẾU CÁC LẦN ](17-ban-sao-cua-3-xuat-nhap-ton-nl-btp.md#f17-s30): A STT
- [QUY TRÌNH SẢN XUẤT 09.07.2026 · 13. LINK DRIVE](21-quy-trinh-san-xuat-09-07-2026.md#f21-s17): D MỤC ĐÍCH
- [Sự cố sản xuất · YÊU CẦU ĐP XLY LẠI](22-su-co-san-xuat.md#f22-s5): Q SẢN PHẨM SAU XỬ LÝ > Thương hiệu, S SẢN PHẨM SAU XỬ LÝ > Tên hàng, T SẢN PHẨM SAU XỬ LÝ > Tên pháp lý, U SẢN PHẨM SAU XỬ LÝ > ĐVT
- [Sự cố sản xuất · Chi Phí Xử Lý (Hạo gửi KD)](22-su-co-san-xuat.md#f22-s6): D Mã hàng, E Tên hàng, F TÊN PHÁP LÝ, G Thương hiệu, H NCC GC, I Phương án kết luận > Nguyên nhân, J Phương án kết luận > Kết quả sự cố
- [Sự cố sản xuất · BC Chi Phí Xử Lý (Hạo gửi KD)](22-su-co-san-xuat.md#f22-s7): D Mã hàng, E Tên hàng, F NCC GC, G Phương án kết luận > Nguyên nhân, H Phương án kết luận > Kết quả sự cố
- [Sự cố sản xuất · BC CHI PHÍ XỬ LÝ THỰC TẾ](22-su-co-san-xuat.md#f22-s9): D Mã hàng, E Tên hàng, G Phương án kết luận > Kết quả sự cố
- [Sự cố sản xuất · Chi Phí Xử Lý THỰC TẾ](22-su-co-san-xuat.md#f22-s10): C Chạy tự động từ Tồng hợp sự cố theo mã sự cố > Mã hàng, D Chạy tự động từ Tồng hợp sự cố theo mã sự cố > Tên hàng, E Chạy tự động từ Tồng hợp sự cố theo mã sự cố > TÊN PHÁP LÝ, F Chạy tự động từ Tồng hợp sự cố theo mã sự cố > Thương hiệu, G Chạy tự động từ Tồng hợp sự cố theo mã sự cố > NCC GC
- [4. XUẤT NHẬP TỒN - VTBB · ĐỐI CHIẾU CÁC LẦN ](23-4-xuat-nhap-ton-vtbb.md#f23-s27): A STT
- [BC SỰ CỐ SX · Mục lục](24-bc-su-co-sx.md#f24-s1): D 1. DANH SÁCH SHEET > Nội dung
- [BC SỰ CỐ SX · Đối chiếu yêu cầu](24-bc-su-co-sx.md#f24-s24): G Ghi chú / cách đọc
- [BC ĐP THÀNH PHẨM · ĐIỀU PHỐI](26-bc-dp-thanh-pham.md#f26-s3): A Mã PO
- [Bản sao của ĐIỀU PHỒI THÀNH PHẨM (NHÁP) · YÊU CẦU XỬ LÝ LẠI ](27-ban-sao-cua-dieu-phoi-thanh-pham-nhap.md#f27-s9): Q SẢN PHẨM SAU XỬ LÝ > Thương hiệu, S SẢN PHẨM SAU XỬ LÝ > Tên hàng, T SẢN PHẨM SAU XỬ LÝ > Tên pháp lý, U SẢN PHẨM SAU XỬ LÝ > ĐVT
- [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC · 1.1 PHÁP LÝ SX](29-danh-gia-ngung-hop-tac-ncc.md#f29-s2): A STT
- [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC · 1.2 ĐP VTBB](29-danh-gia-ngung-hop-tac-ncc.md#f29-s3): A STT
- [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC · 1.3 ĐP NL-BTP](29-danh-gia-ngung-hop-tac-ncc.md#f29-s4): A STT
- [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC · 1.4 ĐP TP](29-danh-gia-ngung-hop-tac-ncc.md#f29-s5): A STT
- [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC · 1.5 QLDL](29-danh-gia-ngung-hop-tac-ncc.md#f29-s6): A STT
- [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC · 1.6 GIÁ VỐN](29-danh-gia-ngung-hop-tac-ncc.md#f29-s7): A STT
- [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC · 1.7 XLSC](29-danh-gia-ngung-hop-tac-ncc.md#f29-s8): A STT
- [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC · 2 KINH DOANH](29-danh-gia-ngung-hop-tac-ncc.md#f29-s9): A STT
- [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC · 3 R&D](29-danh-gia-ngung-hop-tac-ncc.md#f29-s10): A Nguồn: 2. Đầu vào nội bộ QLDL › BĐM BTP; 4. BDM th > STT
- [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC · 5 KHO](29-danh-gia-ngung-hop-tac-ncc.md#f29-s11): A STT
- [ĐÁNH GIÁ ĐỊNH KÌ NCC GC · ĐIỂM TIÊU CHÍ](30-danh-gia-dinh-ki-ncc-gc.md#f30-s4): A STT

## Chữ chú trỏ tới nguồn đã bỏ

Không cần xin thêm; các dòng chú này đã cũ, khi phòng sửa sheet nên xóa đi:

- chưa rõ: sheet 1.3 (sheet 1.x đã bỏ, chữ chú còn sót) (5 sheet)
- chưa rõ: sheet 1.1 (sheet 1.x đã bỏ, chữ chú còn sót) (4 sheet)
- chưa rõ: sheet 1.4 (sheet 1.x đã bỏ, chữ chú còn sót) (4 sheet)
- chưa rõ: sheet 1.4.1 (sheet 1.x đã bỏ, chữ chú còn sót) (4 sheet)
- chưa rõ: sheet 1.3 và sheet 1.4 (sheet 1.x đã bỏ, chữ chú còn sót) (3 sheet)
- chưa rõ: sheet 1.3.1 (sheet 1.x đã bỏ, chữ chú còn sót) (3 sheet)
- chưa rõ: sheet 1.2.1 nhập kho DR.XANH - Dữ liệu chạy tự động (sheet 1.x đã bỏ, chữ chú còn sót) (3 sheet)
- chưa rõ: sheet 1.2.1 (sheet 1.x đã bỏ, chữ chú còn sót) (2 sheet)
- chưa rõ: sheet 1.2 (sheet 1.x đã bỏ, chữ chú còn sót) (1 sheet)
- chưa rõ: sheet 1.5 (sheet 1.x đã bỏ, chữ chú còn sót) (1 sheet)
- chưa rõ: sheet 1.6 (sheet 1.x đã bỏ, chữ chú còn sót) (1 sheet)

## Nguồn ngoài chưa có trong bộ tệp

Sheet nhận dữ liệu từ những tệp dưới đây nhưng bộ tệp đang có không chứa chúng (cần xin thêm):

- chưa rõ: sheet 6. Chính sách NCC (2 sheet nhận)
- chưa rõ: sheet 2.SP (1 sheet nhận)
- chưa rõ: sheet 6. (1 sheet nhận)
- ngoài: mã đơn hàng/LSX (1 sheet nhận)
- ngoài: chi tiết LSX bao gồm toàn bộ cấu thành (1 sheet nhận)
- ngoài: Sheet 1, 2, 3 và kết quả đối chiếu từ Điều phối VTBB, Điều phối BTP. (1 sheet nhận)
- ngoài: 6. Công Nợ và Hoá Đơn (1 sheet nhận)
- ngoài: Xuất file từ phần mềm Misa (1 sheet nhận)
- ngoài: Dư chi đơn hàng, chính sách NCC theo đơn hàng (1 sheet nhận)
- ngoài: từ sheet "Dự chi theo đơn hàng" và xử lý thông tin (1 sheet nhận)
- ngoài: Tổng hợp từ sheet "Dự chi theo đơn hàng" (1 sheet nhận)
- tệp ngoài chưa có quyền xem, mã ...GRwqSU (1 sheet nhận)

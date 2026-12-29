# SẢN XUẤT (SX)

| | |
|---|---|
| Bản | 0.2 |
| Ngày | 14/12/2026 |
| Người phụ trách | chưa giao |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-712 |

## Phân hệ này là gì

Phân hệ **Quản lý sản xuất** của ERP DEGO: lập kế hoạch, điều phối, theo dõi và kiểm soát việc biến nguyên vật liệu thành
thành phẩm, dùng chung dữ liệu với Mua hàng, Tồn kho, Bán hàng và Kế toán. Theo khảo sát Phòng Sản xuất (19/10–26/10/2026),
Phần lớn là **gia công tại nhà cung cấp (NCC GC)**, cộng **nhà máy riêng** của DEGO (Cần Thơ, Đồng Tháp) nhận đơn như một
nơi gia công — DEGO giao nguyên liệu, bán thành phẩm, bao
bì; NCC đóng gói; DEGO nhận thành phẩm về kho. Hiện mới ở **giai đoạn nghiên cứu nghiệp vụ**: chưa có tài liệu yêu cầu
đã chốt, chưa có bảng, chưa có entity quyền. Trên giao diện v2, menu **Sản xuất** hiện chỉ chứa danh mục dùng chung (Nhà
cung cấp, Sản phẩm và Vật tư, Đơn vị tính, Phân loại, Hợp đồng — `frontend-v2/src/modules/production/routes.tsx`); các
danh mục đó thuộc tài liệu của Thu mua và Mặt hàng, không thuộc phân hệ này.

## Tới đâu rồi

| Mảng | Trạng thái | Ghi chú |
|---|---|---|
| Nghiên cứu nghiệp vụ chuẩn (Thông tư 99/2025) | Đã có tài liệu | [`10`](nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md), bản 1.0 21/10/2026 |
| Khảo sát hiện trạng Phòng Sản xuất | Đã gộp vào tài liệu chức năng | Kết quả vòng 1 ở [`22`](nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md); bản khảo sát 10–11/2026 đã gỡ ngày 07/12/2026 (còn trong lịch sử git) |
| Bản đồ tệp Sheets của phòng | Đã có, dựng bằng script | [`nghien-cuu/ban-do-tep/`](nghien-cuu/ban-do-tep/README.md): 30 tệp, 435 sheet, sheet nào nhận dữ liệu từ đâu và đi tới đâu; thêm 5 trang tệp thật nhận 08/12/2026 (31 tới 35) |
| Tài liệu yêu cầu (danh sách tính năng) | Đang làm: Sản phẩm (54 tính năng) và Kho (50 tính năng) đã viết 26/11/2026, Giá (34 tính năng) 07/12/2026, Đơn hàng gia công (37 tính năng), Sự cố (36 tính năng) 08/12/2026; phần còn lại chưa | [`01`](chuc-nang/01-yeu-cau-chuc-nang.md), [`11`](chuc-nang/11-san-pham.md), [`12`](chuc-nang/12-kho.md), [`13`](chuc-nang/13-gia-von.md), [`14`](chuc-nang/14-don-hang-gia-cong.md), [`21`](chuc-nang/21-yeu-cau-san-xuat.md), [`15`](chuc-nang/15-su-co.md); còn chờ trả lời 15 câu ở [`10`](nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md) §14 (việc SX1-1) |
| Mã nguồn (BOM, đơn gia công, lệnh sản xuất, phiếu kho sản xuất) | Chưa làm | [Kế hoạch theo module](../../plans/00-ke-hoach-theo-module.md) §12 |
| Kiểm thử nghiệp vụ phần Sản phẩm P1 đến P9 | Đã chạy thử trên máy local 15/12/2026 | [`kiem-thu/261215-chay-thu-nghiep-vu-san-pham-p1-p9.md`](kiem-thu/261215-chay-thu-nghiep-vu-san-pham-p1-p9.md): 87 kịch bản, 77 đạt, 10 không đạt, 0 chưa chạy |
| Rà tích hợp Sản phẩm và Kho | Rà 16/12/2026, không lỗi chặn, 2 khe hở cần sửa (N1, N2) | [`kiem-thu/261216-ra-tich-hop-san-pham-kho.md`](kiem-thu/261216-ra-tich-hop-san-pham-kho.md) |

## Ba điều quan trọng nhất

1. **Căn cứ là Thông tư 99/2025, không phải Thông tư 200.** Thông tư 200 hết hiệu lực từ 01/01/2026. Số hiệu tài khoản sản
   xuất không đổi, nhưng kế toán phải soát lại tên tài khoản trước khi đưa vào hệ thống.
2. **Chọn giá chuẩn hay giá thực tế trước khi thiết kế bảng.** Hai cách cần hai cấu trúc dữ liệu khác nhau; đổi sau là làm lại.
3. **Phần vượt mức bình thường không bao giờ nằm trong tồn kho.** Hỏng ngoài định mức và chi phí chung cố định khi chạy dưới
   công suất vào thẳng giá vốn trong kỳ; hệ thống phải tách được, nếu không giá trị tồn kho bị thổi phồng.

## Đọc gì trước

| Muốn biết | Đọc |
|---|---|
| Danh sách tính năng (đọc đầu tiên) | [`chuc-nang/01-yeu-cau-chuc-nang.md`](chuc-nang/01-yeu-cau-chuc-nang.md) |
| Sản phẩm: mã hàng, quy tắc, công thức, định mức / BOM | [`chuc-nang/11-san-pham.md`](chuc-nang/11-san-pham.md) |
| **Thiết kế cơ sở dữ liệu phần Sản phẩm** (mã, định mức, tính chất, mã theo nhà cung cấp, pháp lý), báo cáo và bộ lọc, nghiệm thu | [`san-pham/`](san-pham/README.md): [01 cơ sở dữ liệu](san-pham/01-co-so-du-lieu.md), [02 báo cáo và bộ lọc](san-pham/02-bao-cao-va-bo-loc.md), [03 nghiệm thu](san-pham/03-nghiem-thu-co-so-du-lieu.md); bản 1.0 chờ duyệt |
| Kho: nhập, xuất, tồn, kho tại NCC gia công, đối chiếu | [`chuc-nang/12-kho.md`](chuc-nang/12-kho.md) |
| Giá: giá vốn, bảng giá nơi gia công, duyệt giá, giá tính thuế | [`chuc-nang/13-gia-von.md`](chuc-nang/13-gia-von.md) |
| Yêu cầu sản xuất: Kinh doanh đặt hàng, duyệt, tự xem tiến độ | [`chuc-nang/21-yeu-cau-san-xuat.md`](chuc-nang/21-yeu-cau-san-xuat.md) |
| Đơn hàng sản xuất: lên đơn, tách đơn, bảy bộ phận duyệt, gửi nơi gia công, nhập kho nhiều lần, 18 trạng thái | [`chuc-nang/14-don-hang-gia-cong.md`](chuc-nang/14-don-hang-gia-cong.md) |
| Hướng dẫn sử dụng Yêu cầu sản xuất và Đơn hàng sản xuất | [`chuc-nang/22-huong-dan-yeu-cau-va-don-hang-san-xuat.md`](chuc-nang/22-huong-dan-yeu-cau-va-don-hang-san-xuat.md) |
| Sự cố sản xuất: tiếp nhận, nhóm lỗi, phương án, hàng lỗi, chi phí và bên chịu, bảng điểm nơi gia công | [`chuc-nang/15-su-co.md`](chuc-nang/15-su-co.md) |
| Giá nguyên vật liệu đọc định mức chung (công tắc, dải thông báo, cảnh báo 8 đến 10; duoc-CR-825) | [`chuc-nang/19-huong-dan-san-pham-man-hinh-p9.md`](chuc-nang/19-huong-dan-san-pham-man-hinh-p9.md) | Màn P9 của Sản phẩm: lập và sửa bản định mức, tra cứu định mức, tên pháp lý, nơi được phép, danh sách mã và Xuất Excel; bài Help Center: thẻ **Hướng dẫn sử dụng Sản phẩm: lập định mức, tên pháp lý và tra cứu** (`seed_help_san_pham_man_hinh_cr824.py`, duoc-CR-841) | Nháp 0.1 |
| [`chuc-nang/18-gia-nvl-doc-dinh-muc-chung.md`](chuc-nang/18-gia-nvl-doc-dinh-muc-chung.md) |
| Màn Định mức, Mã nhà cung cấp (trước là Duyệt mã nhà cung cấp), Lịch sử, ghi thời gian xem công thức (đúng như bài hướng dẫn) | [`chuc-nang/17-huong-dan-san-pham-dinh-muc-ma-nha-cung-cap.md`](chuc-nang/17-huong-dan-san-pham-dinh-muc-ma-nha-cung-cap.md) |
| Màn P9 của Sản phẩm: lập và sửa bản định mức, tra cứu (danh sách, Dùng trong sản phẩm, so hai bản, in phiếu, tính vật tư), tên pháp lý, nơi được phép, danh sách mã, ba nút Xuất Excel (duoc-CR-824, duoc-CR-841) | [`chuc-nang/19-huong-dan-san-pham-man-hinh-p9.md`](chuc-nang/19-huong-dan-san-pham-man-hinh-p9.md) |
| Trang mã sản phẩm nối với Kho: nhãn Tồn dùng được, Có lô sắp / đã hết hạn, Hạn dùng N ngày; cột Hạn dùng ở tab Tồn kho; nút Xem chi tiết ở Kho (duoc-CR-854) | [`chuc-nang/20-trang-ma-noi-kho.md`](chuc-nang/20-trang-ma-noi-kho.md) |
| Hợp đồng và giấy phép nơi gia công (đã làm, bao-CR-818): đánh dấu, gia hạn, màn hạn gộp, nhập Excel | [`chuc-nang/16-hop-dong-giay-phep-noi-gia-cong.md`](chuc-nang/16-hop-dong-giay-phep-noi-gia-cong.md) |
| Chạy tốt cỡ nào, ai được xem gì | [`chuc-nang/02-yeu-cau-phi-chuc-nang.md`](chuc-nang/02-yeu-cau-phi-chuc-nang.md) |
| Gọi API nào | [`tai-lieu-ky-thuat/api.md`](tai-lieu-ky-thuat/api.md) (chưa có đường nào) |
| Thiết kế, bảng dữ liệu, bẫy | phần Sản phẩm ở [`san-pham/01-co-so-du-lieu.md`](san-pham/01-co-so-du-lieu.md) (nháp, chờ duyệt); phần còn lại chưa có; ràng buộc thiết kế ở [`10`](nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md) §13.3 |
| Sheet nào lấy dữ liệu từ đâu, đi tới đâu | [`nghien-cuu/ban-do-tep/README.md`](nghien-cuu/ban-do-tep/README.md) |
| Khảo sát, câu hỏi chờ chốt | [`nghien-cuu/`](nghien-cuu/); câu cần chốt về hạch toán ở [`20`](nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md) §14, câu gửi phòng ở [`chuc-nang/cau-hoi/`](chuc-nang/cau-hoi/README.md) |
| Làm phần nào trước (lộ trình phase) | [`plans/261126-lo-trinh-san-xuat-gia-cong/plan.md`](plans/261126-lo-trinh-san-xuat-gia-cong/plan.md) |
| Kế hoạch đang làm / đã xong | [`plans/`](plans/); việc cũ ở [kế hoạch theo module](../../plans/00-ke-hoach-theo-module.md) §12 (SX1-x, SX2-x, SX3-x) |
| Kịch bản kiểm thử tay | chưa có |
| Hướng dẫn người dùng | Phần Sản phẩm (tab Định mức, Mã nhà cung cấp, Lịch sử thay đổi, màn Mã nhà cung cấp): thẻ **Hướng dẫn sử dụng Sản phẩm: định mức và mã nhà cung cấp** (`seed_help_san_pham_dinh_muc_ma_ncc_cr820.py`, duoc-CR-820), tài liệu song song [`chuc-nang/16`](chuc-nang/17-huong-dan-san-pham-dinh-muc-ma-nha-cung-cap.md); phần còn lại chưa có |

Đọc theo vai:

- **Người quyết:** đọc [`10`](nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md) mục 14; câu B1 quan trọng nhất (bản đầu chỉ quản lý số
  lượng hay làm cả giá thành). Đọc nhanh hiện trạng ở [`25`](nghien-cuu/25-tong-hop-tai-lieu-phong-san-xuat-0712.md).
- **Kế toán:** đọc [`10`](nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md) mục 5 đến 9, rồi trả lời nhóm C ở mục 14.
- **Đội phần mềm:** đọc [`10`](nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md) mục 13 (đã có gì, phải làm mới gì, ràng buộc không được
  phá) và [bản đồ tệp](nghien-cuu/ban-do-tep/README.md) (sheet và công thức đang dùng).

## Mục lục

| Tệp | Nội dung | Trạng thái |
|---|---|---|
| [`chuc-nang/01-yeu-cau-chuc-nang.md`](chuc-nang/01-yeu-cau-chuc-nang.md) | **Danh sách tính năng tổng** (SX-SP, SX-KHO), thứ tự làm, câu hỏi chặn | Nháp 0.3 (26/11/2026) |
| [`chuc-nang/02-yeu-cau-phi-chuc-nang.md`](chuc-nang/02-yeu-cau-phi-chuc-nang.md) | Yêu cầu phi chức năng PCN-SX-01..16 (phần lớn chưa có) | Nháp 0.2 |
| [`chuc-nang/04-danh-muc-bao-cao.md`](chuc-nang/04-danh-muc-bao-cao.md) | **Danh mục báo cáo** đang dùng trên Sheets (196 sheet báo cáo, dashboard, tổng hợp, bảng theo dõi, phiếu in) kèm bộ phận xem, nguồn số, màn ERP thay thế và giai đoạn; đếm theo loại và giai đoạn; danh sách chưa có màn, chưa rõ ai dùng | Nháp 0.1 (09/12/2026) |
| [`san-pham/`](san-pham/README.md) | **Thiết kế phần Sản phẩm**: cơ sở dữ liệu 16 bảng (mã, định mức chung nhiều tầng, tính chất, mã theo nhà cung cấp, pháp lý), 16 báo cáo và bộ lọc kèm chỉ mục, tài liệu nghiệm thu, dữ liệu mẫu | Bản 1.0 (10/12/2026), chờ duyệt |
| [`chuc-nang/11-san-pham.md`](chuc-nang/11-san-pham.md) | Sản phẩm: mã hàng, quy tắc mã, công thức BTP, định mức / BOM ba tầng, tiêu chí đánh giá; 54 tính năng SX-SP | Nháp 0.4 (07/12/2026, thêm tài liệu phòng 07/12) |
| [`chuc-nang/12-kho.md`](chuc-nang/12-kho.md) | Kho: loại kho, loại tồn, nhập / xuất / chuyển, xuất theo đơn và BĐM, đối chiếu NCC GC, báo cáo; 50 tính năng SX-KHO | Nháp 0.4 (07/12/2026, thêm tài liệu phòng 07/12) |
| [`chuc-nang/13-gia-von.md`](chuc-nang/13-gia-von.md) | Giá: bảng giá nơi gia công, biểu phí phối và đóng gói, nguồn giá, khảo sát và duyệt giá, giá BTP và TP, bảng giá Kinh doanh, phiếu duyệt giá ba mức, báo Kế toán; 34 tính năng SX-GV | Nháp 0.1 (07/12/2026) |
| [`chuc-nang/14-don-hang-gia-cong.md`](chuc-nang/14-don-hang-gia-cong.md) | **Đơn hàng sản xuất** theo ba vai và các bộ phận duyệt: lên đơn, tách đơn, duyệt, ngày mốc, nhập kho nhiều lần, trạng thái, đóng và hủy đơn; ví dụ số xuyên suốt; bảng 37 tính năng SX-DH cũ nay ở đâu | 1.3 (29/12/2026), theo màn đã làm |
| [`chuc-nang/21-yeu-cau-san-xuat.md`](chuc-nang/21-yeu-cau-san-xuat.md) | **Yêu cầu sản xuất**: Kinh doanh lập, gửi duyệt, hủy, xem tiến độ từng dòng và đơn liên kết | 0.5 (29/12/2026), theo màn đã làm |
| [`chuc-nang/22-huong-dan-yeu-cau-va-don-hang-san-xuat.md`](chuc-nang/22-huong-dan-yeu-cau-va-don-hang-san-xuat.md) | **Hướng dẫn sử dụng** hai phiếu trên, viết theo việc người dùng làm | 0.1 (29/12/2026), phần lời, chưa có ảnh |
| [`nghien-cuu/31-don-hang-gia-cong-ban-0-4.md`](nghien-cuu/31-don-hang-gia-cong-ban-0-4.md) | Bản lưu tài liệu 14 cũ (một đơn một mã hàng): cách làm hiện tại trên sheet, 37 tính năng SX-DH, câu hỏi gửi phòng, đối chiếu tệp chạy thật | Lưu để tra |
| [`chuc-nang/15-su-co.md`](chuc-nang/15-su-co.md) | Sự cố sản xuất: trong và sau sản xuất, phiếu sự cố, mã sự cố mẹ / con, danh mục nhóm và loại lỗi, yêu cầu bộ phận, phương án, hàng lỗi theo sự cố, yêu cầu xử lý lại, chi phí dự kiến và thực tế, bên chịu, cấn trừ, đóng sự cố, báo cáo và bảng điểm nơi gia công; 36 tính năng SX-SC, 20 câu hỏi | Nháp 0.1 (08/12/2026) |
| [`chuc-nang/18-gia-nvl-doc-dinh-muc-chung.md`](chuc-nang/18-gia-nvl-doc-dinh-muc-chung.md) | Giá NVL đọc định mức chung: công tắc, dải thông báo, cảnh báo 8 đến 10; khớp bài HDSD `seed_help_gia_nvl_dinh_muc_chung_cr825.py` | Bản 0.1 |
| [`chuc-nang/16-hop-dong-giay-phep-noi-gia-cong.md`](chuc-nang/16-hop-dong-giay-phep-noi-gia-cong.md) | Hợp đồng và giấy phép nơi gia công: ô Nơi gia công, hợp đồng gia công, giấy phép, màn Hạn giấy tờ nơi gia công, nhập Excel; khớp bài HDSD `seed_help_hop_dong_giay_phep_gia_cong_cr818.py` | Bản 1.0 |
| [`chuc-nang/20-trang-ma-noi-kho.md`](chuc-nang/20-trang-ma-noi-kho.md) | Trang mã nối với Kho: nhãn tồn và hạn ở đầu trang, cột Hạn dùng, nút Xem chi tiết ở Kho; luật tính, hợp đồng khóa dữ liệu với `GET /api/stock/balances`, lớp `chipsSuffix`, việc chưa làm; khớp mục 4 bài HDSD Danh sách Sản phẩm và Vật tư | Bản 0.1 |
| [`chuc-nang/cau-hoi/`](chuc-nang/cau-hoi/README.md) | Bộ ba tài liệu gửi phòng Sản xuất, tổng 145 câu: Kế hoạch gợi ý và cách làm việc (27 câu, đọc trước, nêu mục đích và bốn nguyên tắc), Sản phẩm (63 câu), Kho (55 câu). Hai tệp sau chia bảy nội dung (định nghĩa, cấu trúc dữ liệu, nơi ghi, quy trình, báo cáo, giá trị, nguyên tắc), dưới mỗi câu có cách team DX đang hiểu kèm nguồn và một dòng để phòng Sản xuất xác nhận, viết rõ thêm. Tệp `chuc-nang/90-phu-luc-cau-hoi-phong-san-xuat.md` giữ làm lối vào cho liên kết cũ. |
| [`plans/261126-lo-trinh-san-xuat-gia-cong/plan.md`](plans/261126-lo-trinh-san-xuat-gia-cong/plan.md) | Lộ trình phase (đã duyệt thứ tự 26/11/2026, giữ thứ tự 30/11/2026); cách chạy mỗi phase theo bảy bước, dữ liệu ban đầu và hai luồng song song, tác động lên phân hệ Thu mua; module Sản phẩm và Kho: chức năng, cách dùng, sheet thay thế, báo cáo | Đang làm |
| [`plans/261210-san-pham-p1-ma-don-vi-thuong-hieu-duoc-cr-809/plan.md`](plans/261210-san-pham-p1-ma-don-vi-thuong-hieu-duoc-cr-809/plan.md) | Kế hoạch lập trình P1 phần Sản phẩm (duoc-CR-809): cột mã, đơn vị, thương hiệu, cờ nhà cung cấp, sáu bộ mã, bộ đồng bộ `before_flush`, lọc loại mã ở đường đọc Thu mua, năm đường xóa; bảng bài kiểm theo dòng nghiệm thu; dự kiến gộp 18/12/2026 | Chờ duyệt |
| [`plans/261211-san-pham-p3-phap-ly-duoc-cr-812/plan.md`](plans/261211-san-pham-p3-phap-ly-duoc-cr-812/plan.md) | Kế hoạch lập trình P3 phần Sản phẩm (duoc-CR-812): năm bảng pháp lý nhiều với nhiều, khóa ngoài `legal_name_id`, hàm kiểm pháp lý chỉ cảnh báo, giấy sắp hết hạn, tệp đính kèm giấy tờ, khóa quyền `legal_name`; điều tự quyết, câu đã chốt, nợ sang P4, P6, P7, P9; đã sửa theo rà cổng 2 | Hiệu lực (anh Được duyệt 11/12/2026), chưa lập trình |
| [`plans/261212-san-pham-p4-dinh-muc-duoc-cr-814/plan.md`](plans/261212-san-pham-p4-dinh-muc-duoc-cr-814/plan.md) | Kế hoạch lập trình P4 phần Sản phẩm (duoc-CR-814): hai bảng định mức, vòng đời bản (bản thay, hiệu lực, mặc định), kiểm vòng lặp theo mã trong khóa tên, hàm chọn bản và hàm bung lượng (kèm số tầng, mã cha cho Kho), thẻ sản phẩm, tra ngược, khóa quyền `bom`; điều tự quyết, câu chờ chốt, nợ sang P6 đến P9 và Kho | Nháp 0.2 (12/12/2026), đã sửa theo rà cổng 2, chờ duyệt |
| [`plans/261212-san-pham-p5-ma-nha-cung-cap-duoc-cr-815/plan.md`](plans/261212-san-pham-p5-ma-nha-cung-cap-duoc-cr-815/plan.md) | Kế hoạch lập trình P5 phần Sản phẩm (duoc-CR-815): bảng cặp mã theo nhà cung cấp có duyệt, hai khóa duy nhất trên cột sinh cho luật một mặc định và đổi ngược không mơ hồ, hàm `resolve_supplier_item` (kèm hệ số, đơn vị bên họ) cho Kho K3, chặn xóa mã, nhà cung cấp, đơn vị và chặn đổi đơn vị tồn khi còn cặp; dùng khóa quyền có sẵn; điều tự quyết, câu chờ chốt, nợ sang P6, P7, P9 và Kho | Đã lập trình (12/12/2026, nhánh `feature-product`, chưa commit); đã sửa theo rà cổng 2 và rà mã (0 Chặn) |
| [`plans/261212-san-pham-p6-quyen-nhat-ky-duoc-cr-816/plan.md`](plans/261212-san-pham-p6-quyen-nhat-ky-duoc-cr-816/plan.md) | Kế hoạch lập trình P6 phần Sản phẩm (duoc-CR-816): bốn vai trò mẫu Sản xuất qua seed (không ghi đè phân quyền đã sửa), chính sách che nhật ký lúc đọc theo `bom.read` (thay che lúc ghi của P4) và che nhật ký cặp mã, đường lịch sử theo bản ghi (lõi B15), hành động *xem công thức*, in và xuất định mức, xuất tên pháp lý, nơi gia công được phép (B12 lõi, ô chọn rút gọn, thẻ), tách `legal_status` sang `legal_name.write`; điều tự quyết, câu chờ chốt, nợ sang P7, P9 và Kho | Nháp bản 0.2, đã sửa theo rà cổng 2, chờ duyệt (12/12/2026, nhánh `feature-product`) |
| [`plans/261212-san-pham-giao-dien-p4-p6-duoc-cr-817/plan.md`](plans/261212-san-pham-giao-dien-p4-p6-duoc-cr-817/plan.md) | Kế hoạch giao diện sớm cho P4 đến P6 phần Sản phẩm (duoc-CR-817): tab Định mức (xem bản, dòng, cảnh báo, lên hiệu lực, đặt mặc định, hết hiệu lực, bung lượng, xuất Excel), tab Mã nhà cung cấp (thêm, sửa, ngưng, mở lại, duyệt), màn Duyệt mã nhà cung cấp, tab Lịch sử thay đổi trên trang chi tiết mã ở frontend-v2; phần để P9, điều tự quyết, ca bấm tay; đã sửa theo rà cổng 2 | Đã duyệt 14/12/2026 (bản 0.2), chưa lập trình |
| [`plans/261214-thoi-luong-xem-cong-thuc-duoc-cr-818/plan.md`](plans/261214-thoi-luong-xem-cong-thuc-duoc-cr-818/plan.md) | Kế hoạch đo thời lượng xem công thức định mức (duoc-CR-818): bảng phiên xem mới gắn với dòng *Xem công thức* của P6, mở, nhịp 30 giây, đóng có chống gian (kẹp tổng dồn theo đồng hồ máy chủ, `seq`, khoảng cách 5 giây), ba con số (khoảng phiên máy chủ thấy, hiện trên màn, chủ động), phiên rỗng tính vào *không đo được*, số liệu theo bản và thời lượng trên lịch sử chỉ cho người duyệt định mức theo phạm vi duyệt, dòng thông báo cho người xem, công tắc riêng, giữ 500 ngày; số tham khảo không phải bằng chứng; câu chờ chốt | Nháp 0.2 (14/12/2026), đã sửa theo rà cổng 2, chờ duyệt |
| [`plans/261212-san-pham-giao-dien-p4-p6-duoc-cr-817/plan.md`](plans/261212-san-pham-giao-dien-p4-p6-duoc-cr-817/plan.md) | Kế hoạch giao diện sớm cho P4 đến P6 phần Sản phẩm (duoc-CR-817): tab Định mức (xem bản, dòng, cảnh báo, lên hiệu lực, đặt mặc định, hết hiệu lực, bung lượng, xuất Excel), tab Mã nhà cung cấp (thêm, sửa, ngưng, mở lại, duyệt), màn Duyệt mã nhà cung cấp, tab Lịch sử thay đổi trên trang chi tiết mã ở frontend-v2; phần để P9, điều tự quyết, ca bấm tay | Nháp 0.1 (12/12/2026), chờ duyệt |
| [`plans/261214-hop-dong-giay-phep-noi-gia-cong-bao-cr-818/plan.md`](plans/261214-hop-dong-giay-phep-noi-gia-cong-bao-cr-818/plan.md) | Kế hoạch hợp đồng và giấy phép nơi gia công (bao-CR-818, KH-5.1): đánh dấu hợp đồng gia công và nhắc trước 90 ngày, bảng giấy phép theo nhà cung cấp (gia hạn bằng giấy mới), màn hạn giấy tờ, chuông, hàm kiểm dùng chung chỉ cảnh báo; phòng tự nhập tay hoặc Excel sau khi xong, dev chạy bằng dữ liệu giả; bản phác sáu khung | Nháp 0.2 (14/12/2026), chờ rà cổng 2, chưa viết mã |
| [`plans/261209-luong-dau-cuoi-yeu-cau-san-xuat/plan.md`](plans/261209-luong-dau-cuoi-yeu-cau-san-xuat/plan.md) | Luồng đầu cuối từ yêu cầu sản xuất tới hàng về kho, hóa đơn, thanh toán: mười chặng; chức năng và cấu trúc tối thiểu của Sản phẩm, Kho, Yêu cầu sản xuất và điều phối (bước duyệt cấu hình, lệnh tự sinh), hóa đơn, công nợ, gợi ý định khoản; dữ liệu cần nạp; sáu đợt làm | Chờ duyệt |
| [`plans/261214-cong-cu-mcp-san-pham-duoc-cr-821/plan.md`](plans/261214-cong-cu-mcp-san-pham-duoc-cr-821/plan.md) | Kế hoạch công cụ MCP, Trợ lý web, bot cho phần Sản phẩm (duoc-CR-821): bốn công cụ đọc (định mức, bung lượng, đổi mã nhà cung cấp, pháp lý) theo quyền người hỏi, công thức chỉ chat riêng, dấu xem công thức theo kênh AI, hai nhóm cấu hình tắt mặc định, chặn ghi bảng định mức của bot quản trị, bài canh cửa AST (bản 0.2 sau rà cổng 2); không ghi, không tool *ai đã xem công thức* | Chờ duyệt |
| [`plans/261214-san-pham-p7-script-nap-duoc-cr-822/plan.md`](plans/261214-san-pham-p7-script-nap-duoc-cr-822/plan.md) | Kế hoạch P7 phần Sản phẩm (duoc-CR-822), bản 0.2 sau rà cổng 2: script nạp hai tệp *Quản lý nhãn mác*, *Pháp lý sản phẩm* qua service, chia ba đợt (P7a mã, tính chất, pháp lý làm ngay; P7b định mức nháp chờ phòng Sản xuất chốt nguồn; P7c cặp mã chờ tệp), giữ nhật ký từng đối tượng, chạy thử trên phiên chỉ đọc, kiểm đích trên kết nối thật, không đè sửa tay lúc ghi, báo cáo lệch 20 loại ra ngoài repo; 12 đến 14 ngày | Nháp, chờ duyệt |
| [`plans/261214-toc-do-api-san-pham-duoc-cr-823/bao-cao-do.md`](plans/261214-toc-do-api-san-pham-duoc-cr-823/bao-cao-do.md) | Đo tốc độ API, bộ lọc, tìm chữ, bộ nhớ đệm của phần Sản phẩm ở quy mô 30.000 và 60.000 mã trên MySQL thật (duoc-CR-823): p50, p95, số câu SQL, EXPLAIN, đo đồng thời 20 và 50 luồng; kèm [`de-xuat.md`](plans/261214-toc-do-api-san-pham-duoc-cr-823/de-xuat.md) xếp ưu tiên chỉ mục, viết lại truy vấn, bộ nhớ đệm, giao diện | Đã đo 14/12/2026, chờ duyệt đề xuất, chưa sửa mã |
| [`plans/261215-san-pham-p9-man-hinh-duoc-cr-824/plan.md`](plans/261215-san-pham-p9-man-hinh-duoc-cr-824/plan.md) | Kế hoạch P9 phần Sản phẩm (duoc-CR-824, bản 0.2 sau rà cổng 2): các màn còn lại; đợt 1a nền chung (danh sách mã đủ loại mã bằng tham số cố định, ô số dạng chuỗi, khung trang bản) và ba việc backend nhỏ (khóa lạc quan theo chữ ký dòng, tên trong API pháp lý và dòng định mức), 1b biểu mẫu định mức, 1c pháp lý (B10, B11, tab Pháp lý trên mã); đợt 2 tra cứu (B05, B06, B08, B04, B12), đợt 3 báo cáo và xuất (D1, B13, B15); miễn bản phác HTML theo lời anh Được, mốc duyệt bằng ảnh; khoảng 27 ngày giao diện |
| [`plans/261215-san-pham-p8-gia-nvl-duoc-cr-825/plan.md`](plans/261215-san-pham-p8-gia-nvl-duoc-cr-825/plan.md) | Kế hoạch P8 phần Sản phẩm (duoc-CR-825, bản 0.2 sau rà cổng 2): cụm Giá nguyên vật liệu đọc định mức chung `tab_bom` thay bảng định mức bao bì cũ, qua bản thứ hai của sáu hàm đọc (cùng kiểu trả về) và một công tắc cấu hình toàn cục mặc định tắt, đọc một lần mỗi lượt gọi, chặn bật khi còn mã bảng cũ chưa phủ; hai truy vấn con dùng chung (chọn bản tương đương `pick_boms`, chọn một dòng mỗi vai), hệ số lượng theo `qty_basis` qua `quantity_math.convert` (hỏng thì chi phí rỗng, không rơi về 1), chai do khách lo không làm rỗng chi phí, tên pháp lý chỉ cột chữ; không chép dữ liệu cũ; script đối chiếu B14 và so số từng sản phẩm; làm ngay với công tắc tắt, bật chờ P7b và người giữ cụm; khoảng 9 đến 10 ngày |
| [`nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md`](nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md) | Thuật ngữ, quan hệ với Tồn kho / Mua hàng / Bán hàng / Kế toán, quy trình chuẩn, hạch toán giá thành theo Thông tư 99/2025, dở dang, phân bổ chi phí chung, giá chuẩn / thực tế, hàng lỗi, gia công ngoài, đối chiếu mã ERP, 15 câu phải chốt | Tài liệu nghiên cứu (bản 1.0, 21/10/2026) |
| [`nghien-cuu/ban-do-tep/README.md`](nghien-cuu/ban-do-tep/README.md) | Bản đồ tệp Sheets của phòng (cây tệp → sheet → cột): mỗi sheet ghi nhận dữ liệu từ đâu, cấp cho đâu, căn cứ (công thức / hướng dẫn / chữ chú / đoán), cột nào nhập tay hay tính. Dựng lại bằng `backend/scripts/dung_mo_hinh_tep_san_xuat.py`; trang 31 tới 35 (tệp thật 08/12) thêm tay, chạy lại script sẽ xóa | 07/12/2026, thêm 09/12/2026 |
| [`nghien-cuu/26-ra-soat-lai-gia-san-pham-kho-0712.md`](nghien-cuu/26-ra-soat-lai-gia-san-pham-kho-0712.md) | Rà soát lại Giá, Sản phẩm, Kho sau khi thấy sót chi phí nhập khẩu (bốn bản rà soát cộng tệp 4. XUẤT NHẬP TỒN - VTBB): điểm nào đã sửa vào tài liệu nào, điểm nào còn ngỏ | 07/12/2026 |
| [`nghien-cuu/27-vong-1-lan-dau-va-lan-sua-1112.md`](nghien-cuu/27-vong-1-lan-dau-va-lan-sua-1112.md) | Vòng 1: câu trả lời lần đầu (05/12) và lần sửa 11–12/12 của 25 câu (Ms Mi), chia ba nhóm: đổi ý lệch thiết kế, nói rõ thêm, chỉ thêm ý. Các tài liệu bị ảnh hưởng đã nâng bản và có mục *Cập nhật theo trả lời sửa 11–12/12* ở đầu tệp | 14/12/2026 |
| [`nghien-cuu/29-tra-loi-vong-2-2412.md`](nghien-cuu/29-tra-loi-vong-2-2412.md) | Câu trả lời vòng 2 của phòng (71/71, xong 24/12/2026): chép nguyên văn theo 12 mục, kèm ô góp ý mục tiêu từng mục; 5.1, 5.2 chờ họp, 6.5 chưa chốt |
| [`nghien-cuu/30-doi-chieu-tra-loi-vong-2-voi-erp.md`](nghien-cuu/30-doi-chieu-tra-loi-vong-2-voi-erp.md) | Đối chiếu câu trả lời vòng 2 với ERP: 45 ý (8 khớp, 28 một phần, 3 ngược, 5 chưa có, 1 lệch ở tài liệu), tám ý chờ chủ dự án quyết, việc nhỏ làm được ngay, câu phải hỏi lại |
| [`nghien-cuu/28-cap-nhat-quy-trinh-va-chon-huong-1812.md`](nghien-cuu/28-cap-nhat-quy-trinh-va-chon-huong-1812.md) | Cập nhật của phòng đến 18/12: bộ Chọn hướng (chọn Hướng 2 từng chức năng con trên ERP, thứ tự mã hàng và định mức, kho vật tư bao bì, điều phối đơn hàng; đơn qua 7 bộ phận duyệt; đổi đầu mối từ 01/01/2027), quy trình riêng nơi gia công Mê Kông, phần mới trong sheet quy trình (quy tắc đặt 14 loại mã, dừng làm việc nơi gia công, đầu vào và kết quả của QLDL). Phần không có nhật ký ghi ngày 18/12 | 21/12/2026 |
| [`nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md`](nghien-cuu/22-ket-qua-phong-van-vong-1-san-pham-kho.md) | Kết quả phỏng vấn vòng 1 phần Sản phẩm và Kho: điều đã chốt, 12 mâu thuẫn, việc DX tự đọc, ảnh hưởng thiết kế; câu hỏi vòng 2 ở [`chuc-nang/cau-hoi/04-cau-hoi-vong-2.md`](chuc-nang/cau-hoi/04-cau-hoi-vong-2.md) | 05/12/2026 |
| [`nghien-cuu/24-doi-chieu-cau-hoi-vong-2-voi-tai-lieu-phong.md`](nghien-cuu/24-doi-chieu-cau-hoi-vong-2-voi-tai-lieu-phong.md) | Đối chiếu 50 câu vòng 2 (bản 3.3) với quy trình và sheet phòng đã có: câu nào đã có đáp án, đơn vị tính đang dùng, 25 chỗ khác vòng 1 | 07/12/2026 |
| [`nghien-cuu/25-tong-hop-tai-lieu-phong-san-xuat-0712.md`](nghien-cuu/25-tong-hop-tai-lieu-phong-san-xuat-0712.md) | Bản mới nhất phòng đưa ngày 07/12 (23 tệp): so với bộ 26/11, mẫu khai mã có ô chọn, quy tắc mã chứng từ, quy cách thùng, công thức tính lượng và giá, hao hụt, câu vòng 2 đã có trả lời một phần, 8 chỗ còn lệch | 07/12/2026 |
| [`nghien-cuu/21-so-quan-ly-nhan-mac-ida-group.md`](nghien-cuu/21-so-quan-ly-nhan-mac-ida-group.md) | Sổ Quản lý nhãn mác (dữ liệu thật): 11.150 mã hàng hóa, quy tắc đặt mã 31/03/2026, định mức bao bì thật 4.189 mã, kho nhãn | 26/11/2026 |
| [`du-lieu/09-quy-trinh-ban-giao-sheets/`](du-lieu/09-quy-trinh-ban-giao-sheets/) | 20 sheet của tệp quy trình bàn giao (mục lục, tiến độ, QT 1–20) xuất ra văn bản | dữ liệu gốc |
| [`du-lieu/hop-dong-giay-phep-gia-cong-demo.json`](du-lieu/hop-dong-giay-phep-gia-cong-demo.json) | Dữ liệu GIẢ của bao-CR-818: bốn nơi gia công, bảy hợp đồng, tám giấy phép đủ các ca hạn; ngày tính theo ngày chạy; chỉ dùng trên dev | 14/12/2026 |
| [`tai-lieu-ky-thuat/api.md`](tai-lieu-ky-thuat/api.md) | Bảng đường API (dựng tự động; chưa có mã backend) | Nháp |

## Liên quan tới đâu

| Nơi khác | Quan hệ |
|---|---|
| [`erp/README.md`](../README.md) | Bộ tài liệu nền ERP |
| [`mat-hang/tai-lieu-ky-thuat/mo-hinh-du-lieu-san-pham.md`](../mat-hang/tai-lieu-ky-thuat/mo-hinh-du-lieu-san-pham.md) | Luật của bảng sản phẩm; BOM phải tuân theo |
| [`nhap-khau/`](../nhap-khau/chuc-nang/10-danh-sach-tinh-nang.md) | Nguyên liệu nhập khẩu cho nhà máy |
| [`01-luong-chuan-mua-hang-kho-san-xuat.md`](../../plans/01-luong-chuan-mua-hang-kho-san-xuat.md) | Luồng chuẩn mua hàng, kho, sản xuất |

## Mã nguồn

- Backend: chưa có.
- Giao diện v2: `frontend-v2/src/modules/production/` hiện chỉ là khung menu Sản xuất chứa danh mục dùng chung.

## Lịch sử

| Phiên bản | Ngày | Thay đổi |
|---|---|---|
| 1.0 | 21/10/2026 | Tạo bộ tài liệu. Tài liệu tổng quan viết lại từ bản đại ca gửi: sửa tám chỗ, đổi căn cứ sang Thông tư 99, bổ sung các mục 6, 7, 8, 10, 13, 14 |
| 0.1 (khuôn mới) | 03/11/2026 | Sắp lại README theo khuôn `mau-readme-phan-he.md`, thêm hai tệp bắt buộc 01, 02 (bao-CR-712) |

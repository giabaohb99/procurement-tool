# KHO (KHO)

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 03/11/2026 |
| Người phụ trách | chủ dự án và các agent |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-712 (dựng bộ tài liệu bắt buộc) · CR-001 (thiết kế lại danh mục kho, theo [tdd-redesign-kho.md](tai-lieu-ky-thuat/tdd-redesign-kho.md)) |

## Phân hệ này là gì

Phân hệ Kho giữ danh mục kho, tồn theo cặp *pháp nhân, kho, mã hàng*, sổ phát sinh và điều chỉnh tồn tay. Người dùng là
thu mua, thủ kho, kế toán kho. Trên giao diện v2 các màn nằm ở `/inventory` (Tổng quan), `/inventory/stock` (Tồn kho),
`/inventory/warehouses` (Danh mục kho). Hiện tồn **chỉ tăng** qua nhận hàng trên Đơn mua hàng và điều chỉnh tay; chưa có
phiếu xuất, chuyển kho, kiểm kê. Phần lớn chức năng kho chuẩn mới ở mức nghiên cứu.

## Tới đâu rồi

Tài liệu cũ không ghi trạng thái lên prod. Độ phủ lấy từ [nghiên cứu kho lõi](nghien-cuu/00-nghien-cuu-kho-erpnext.md)
(soát `erp-v2` commit `601ec718`, 02/11/2026): **19 %** (7 / 36 chức năng so với ERPNext v16).

| Mảng | Trạng thái | Ghi chú |
|---|---|---|
| Danh mục kho, tồn, sổ phát sinh, điều chỉnh tay, tab Đơn hàng về kho | chưa ghi (có mã) | Đặc tả ở [thu mua 15](../thu-mua/chuc-nang/15-ton-kho-cong-no.md), [thu mua 16 mục Kho](../thu-mua/chuc-nang/16-danh-muc.md) |
| Danh mục kho có công ty sở hữu, loại kho | Chưa làm | [tdd-redesign-kho.md](tai-lieu-ky-thuat/tdd-redesign-kho.md) bản v0.1 chờ duyệt; việc KHO-1.4 |
| Sổ kho chỉ ghi thêm, phiếu kho, tồn theo kho + thương hiệu + mã, lô, giữ hàng cho đơn, khóa kỳ, đối chiếu với nơi gia công | Thiết kế bản 0.7 (11/12/2026, đã qua hai lượt rà độc lập; chủ dự án đã chốt), bộ tài liệu bảy tệp, chưa có mã | [01-co-so-du-lieu-so-kho.md](tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md): sổ riêng cho Sản xuất gia công, sổ cũ của Thu mua giữ nguyên |

## Đọc gì trước

| Muốn biết | Đọc |
|---|---|
| Làm được gì | [chuc-nang/01-yeu-cau-chuc-nang.md](chuc-nang/01-yeu-cau-chuc-nang.md) |
| Chạy tốt cỡ nào, ai được xem gì | [chuc-nang/02-yeu-cau-phi-chuc-nang.md](chuc-nang/02-yeu-cau-phi-chuc-nang.md) |
| Gọi API nào | [tai-lieu-ky-thuat/api.md](tai-lieu-ky-thuat/api.md) · nhóm `inventory`, `warehouse` trên `/docs` |
| Thiết kế, bảng dữ liệu, bẫy | [tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md](tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md) (sổ kho và phiếu kho cho Sản xuất gia công); [tai-lieu-ky-thuat/tdd-redesign-kho.md](tai-lieu-ky-thuat/tdd-redesign-kho.md); [nghiên cứu kho lõi mục 3.2, 3.3, 5](nghien-cuu/00-nghien-cuu-kho-erpnext.md) |
| So sánh, khảo sát, câu hỏi chờ chốt | [nghien-cuu/00-nghien-cuu-kho-erpnext.md](nghien-cuu/00-nghien-cuu-kho-erpnext.md) mục 4, 7; [nghien-cuu/10-nghiep-vu-kho.md](nghien-cuu/10-nghiep-vu-kho.md) |
| Kế hoạch đang làm / đã xong | [Kho cho Sản xuất gia công, đợt 1: kho vật tư bao bì](plans/261210-kho-san-xuat-dot-1-vat-tu-bao-bi/plan.md) (chờ duyệt); kế hoạch chung ở [doc/plans/12 Mức độ module kho, mặt hàng](../../plans/12-muc-do-module-kho-mat-hang-va-ke-hoach.md) và [doc/plans/01](../../plans/01-luong-chuan-mua-hang-kho-san-xuat.md) |
| Kịch bản kiểm thử tay | Chưa có |
| Hướng dẫn người dùng | [chuc-nang/09-huong-dan-su-dung-kho.md](chuc-nang/09-huong-dan-su-dung-kho.md) (bài Trung tâm trợ giúp, `seed_help_kho.py`) · [07 cho người mới](chuc-nang/07-hdsd-kho-cho-nguoi-moi.md) · [08 cách thực hiện tổng hợp](chuc-nang/08-cach-thuc-hien-tong-hop.md) |

## Bộ tài liệu để lập trình phần Kho cho Sản xuất gia công

Chia theo lớp, để xong tài liệu là lập trình, không phải hỏi lại từng bước. Cột cuối là tình trạng ngày 11/12/2026.

| Lớp | Trả lời câu hỏi | Tệp | Tình trạng |
|---|---|---|---|
| Từ ngữ | Mỗi từ nghĩa là gì, có ví dụ | [00](tai-lieu-ky-thuat/00-giai-thich-tu-ngu.md) | Có |
| Nghiệp vụ | Phòng đang làm gì, 55 chức năng kho | [Tài liệu chức năng Kho](../san-xuat/chuc-nang/12-kho.md) | Có (nguồn tra, không mở rộng) |
| Nghiệp vụ | Hệ thống khác cách phòng đang làm ở đâu | [01 mục 11](tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md) | Có; **chờ phòng đọc xác nhận** |
| Quyết định | Điều chủ dự án đã chốt, điều đã tự quyết | [01 mục 13](tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md) | Có |
| Dữ liệu | Bảng, cột, luật kiểm, cách tính tiền | [01](tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md) | Có, bản 0.7 |
| Dữ liệu | Dữ liệu nạp sẵn, mẫu tệp phòng phải đưa, kết quả ướm vào dữ liệu thật | [07 mục 1, 2, 7](tai-lieu-ky-thuat/07-du-lieu-ban-dau-va-trien-khai.md) | Có; **chờ bản mới của tệp sổ vật tư và việc điền đơn vị cho mã** |
| Báo cáo | 14 báo cáo, bộ lọc, chỉ mục | [02](tai-lieu-ky-thuat/02-bao-cao-va-bo-loc.md) | Có |
| Giấy tờ in | 18 mẫu in, từng ô lấy từ đâu | [04](tai-lieu-ky-thuat/04-giay-to-in.md) | Có cho năm mẫu của đợt 1 |
| Giao diện | Menu bốn nhóm, 11 màn theo bản phác 9 (mô hình kho ba cấp): ô số, lọc, cột lấy từ trường API nào, nút, quyền, câu báo, in ở đâu; **thao tác từng việc hằng ngày** theo kho con | [05](tai-lieu-ky-thuat/05-man-hinh.md) | Có |
| Phần mềm | Tệp mã, hàm chính, đường API, quyền, thứ tự làm, bài kiểm | [06](tai-lieu-ky-thuat/06-thiet-ke-phan-mem.md) | Có |
| Nghiệm thu | 112 tình huống: làm gì, phải thấy gì | [03](tai-lieu-ky-thuat/03-nghiem-thu.md) | Có |
| Triển khai | Thứ tự đưa lên dev, prod, quay lui, việc định kỳ | [07 mục 3 đến 5](tai-lieu-ky-thuat/07-du-lieu-ban-dau-va-trien-khai.md) | Có |
| Kế hoạch | Đợt 1 làm gì, xong khi nào | [Kế hoạch đợt 1](plans/261210-kho-san-xuat-dot-1-vat-tu-bao-bi/plan.md) | Có |
| Hướng dẫn sử dụng | Bài trợ giúp cho người dùng | (viết sau khi màn chạy trên dev) | Chưa tới lúc |

**Tài liệu đã đủ để lập trình đợt 1.** **Còn thiếu để chạy thật** (không chặn việc lập trình): phòng xác
nhận bảng *Khác với cách làm hiện tại*; danh mục kho và tồn ban đầu của kho thử; kế toán xác nhận các điểm hóa đơn ở mục 17 của tệp 01.

## Mục lục

| Tệp | Nội dung | Trạng thái |
|---|---|---|
| [chuc-nang/01-yeu-cau-chuc-nang.md](chuc-nang/01-yeu-cau-chuc-nang.md) | Danh sách chức năng CN-KHO-01..17 (đã có và dự kiến) | Nháp |
| [chuc-nang/02-yeu-cau-phi-chuc-nang.md](chuc-nang/02-yeu-cau-phi-chuc-nang.md) | Yêu cầu phi chức năng PCN-KHO-01..12 | Nháp |
| [chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md](chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md) | Thiết kế màn thủ kho nhận hàng theo ĐMH: thủ kho thấy theo kho được giao, ghi từng lần nhận vào kho thường hoặc kho lỗi, xem số lần nhận và kết quả kiểm; sổ kho và ĐMH đồng bộ hai chiều theo phần chênh, không lộ giá | Bản 0.6, nháp, chủ dự án đã chốt, chưa lập trình |
| [chuc-nang/08-cach-thuc-hien-tong-hop.md](chuc-nang/08-cach-thuc-hien-tong-hop.md) | Cách thực hiện tổng hợp: mọi quy trình từng bước (cài đặt ban đầu, việc hằng ngày, tra cứu, sửa sai, báo cáo cuối kỳ), ai làm, kết quả, lỗi hay gặp, bảng tra nhanh | Bản 0.1, nháp |
| [chuc-nang/07-hdsd-kho-cho-nguoi-moi.md](chuc-nang/07-hdsd-kho-cho-nguoi-moi.md) | Hướng dẫn cho người mới: phân hệ Kho để làm gì, các chữ trên màn, xem tồn, nhập, xuất, chuyển, Lỗi và Chờ hủy, báo cáo KB, danh mục kho, câu hay hỏi | Bản 0.1, nháp |
| [chuc-nang/04-gop-ton-thu-mua-vao-so-kho.md](chuc-nang/04-gop-ton-thu-mua-vao-so-kho.md) | Thiết kế gộp tồn theo thu mua vào sổ kho sản xuất: bật sổ cho mọi kho (kho thường và kho lỗi), tồn ban đầu lập từ tồn theo thu mua, một màn Tồn kho, chuyển các nơi đang đọc tồn cũ, quyền không mất; đổi mã kho viết liền, thêm Mã liên kết | Bản 0.3, nháp, chưa lập trình |
| [kiem-thu/261214-chay-thu-nghiep-vu-phieu-kho.md](kiem-thu/261214-chay-thu-nghiep-vu-phieu-kho.md) | Chạy thử nghiệp vụ phiếu kho trên máy local 14/12/2026: 14 kịch bản (nhập theo ĐMH, nhập khác, ghi nhận nội bộ, chuyển lỗi / hủy, xuất, chuyển hai kho vật lý, hủy phiếu, kiểm kê, trả nhà cung cấp, sửa giá ĐMH, vai thủ kho, đối chiếu), 14 lỗi, phiếu thử cần dọn | Bản 0.1, nháp |
| [kiem-thu/261215-chay-lai-nghiep-vu-kho.md](kiem-thu/261215-chay-lai-nghiep-vu-kho.md) | Chạy lại nghiệp vụ Kho trên máy local 15/12/2026: 14 kịch bản lần 1, sửa giá ĐMH giảm rồi tăng, thủ kho chỉ thấy kho mình, thương hiệu DEGO mặc định, hợp đồng và giấy phép gia công (bao-CR-818); 21 / 22 đạt, không lỗi chặn, tài khoản và phiếu thử cần dọn | Bản 0.1, nháp |
| [kiem-thu/261215-bam-thu-lon-phase-02.md](kiem-thu/261215-bam-thu-lon-phase-02.md) | Bấm thử lớn phase-02 trên máy local 15/12/2026 với ba người khác nhau: chuyển hai bước, nhận một phần và hao hụt, chuyển hủy, hủy phiếu và mẫu in, thủ kho không nhận hộ kho khác; đạt 11 / 11 (hai mục đổi người hủy, một mục sửa dữ liệu dựng), 10 lỗi đã sửa và soát lại | Bản 0.4, hiệu lực |
| [kiem-thu/261215-chay-thu-gia-kho-huong-b.md](kiem-thu/261215-chay-thu-gia-kho-huong-b.md) | Chạy thử trên màn giá kho theo ĐMH hướng B (D19) 15/12/2026: ĐMH PO00385 nhận 100, xuất 40, sửa giá 1.200 / 1.000 / 1 / 1.000, hàng nhập tay kho khác không đổi; 9 / 10 đạt, phần vào chi phí không hiện trên màn (G1), không lỗi chặn, phiếu thử cần dọn | Bản 1.0, hiệu lực |
| [kiem-thu/261221-danh-gia-bo-loc-kho.md](kiem-thu/261221-danh-gia-bo-loc-kho.md) | Đánh giá bộ lọc các màn danh sách Kho trên dev 21/12/2026 theo ba vai (thủ kho, kế toán kho, quản lý): bộ lọc từng màn, câu hỏi chưa trả lời được (hẹn giao, công ty ở KB03 / KB02, mã hàng ở Phiếu kho), tên lệch giữa các màn, năm việc nên có ngay | Bản 0.1, nháp |
| [kiem-thu/261221-soat-bao-cao-kho.md](kiem-thu/261221-soat-bao-cao-kho.md) | Soát lại 11 mẫu Báo cáo kho trên dev 21/12/2026 sau khi chủ dự án chê: lỗi chung (tràn ô tên kho, chữ giải thích, bảng bị ép), từng mẫu thiếu lọc gì, biểu đồ đề xuất (bỏ thác nước), Excel có khối đầu và dòng tổng; bốn cụm sửa; ảnh dev 1440 và 1024 ở `du-lieu/261221-soat-bao-cao-kho/` | Bản 0.1, hiệu lực |
| [kiem-thu/261221-ra-thiet-ke-lo-han-dung-so-seri.md](kiem-thu/261221-ra-thiet-ke-lo-han-dung-so-seri.md) | Rà độc lập thiết kế 08 Lô, hạn dùng và số seri so với mã nguồn trước khi lập trình: kết luận sửa rồi lập trình, lỗi chặn ở chỗ tách dòng theo hạn, màn Nhận hàng nhiều lô, khóa seri; nhận xét năm điểm tự quyết và Q1 đến Q3 | Bản 0.1, hiệu lực |
| [du-lieu/261221-lo-cum-d/](du-lieu/261221-lo-cum-d/) | Ảnh dev lô cụm D (1440 và 1024, dữ liệu DEMO): ô Lô dòng phiếu xuất (Còn N, Không lô), phiếu nhập gõ số lô mới (Tạo lô), KB05 hộp Chi tiết lô, hộp chọn lô khi lô có hạn (sắp hết hạn, đã hết hạn), cột Hạn dùng ở bảng tồn của ngăn |  |
| [du-lieu/261222-so-seri/](du-lieu/261222-so-seri/) | Ảnh dev cụm Số seri (dữ liệu DEMO), dùng cho mục 19 của tài liệu 09: hộp nhập seri lúc nhận, chọn seri trong kho, hộp xác nhận có cảnh báo, màn Số seri |  |
| [nghien-cuu/00-nghien-cuu-kho-erpnext.md](nghien-cuu/00-nghien-cuu-kho-erpnext.md) | Kho lõi ERPNext v16 so với ERP DEGO, đề xuất kiến trúc, kế hoạch ba nấc | Tài liệu nghiên cứu, chưa phải tài liệu yêu cầu |
| [nghien-cuu/10-nghiep-vu-kho.md](nghien-cuu/10-nghiep-vu-kho.md) | Giáo trình nghiệp vụ kho chuẩn | Tài liệu nghiên cứu, chưa phải tài liệu yêu cầu |
| [nghien-cuu/tham-khao-erpnext-odoo-chuc-nang-phu.md](nghien-cuu/tham-khao-erpnext-odoo-chuc-nang-phu.md) | 100 chức năng phụ và thao tác người dùng của ERPNext, Odoo 18 so với Kho sản xuất đợt 1; mức cần; 15 khoảng trống xếp theo lợi ích | Bản 0.1, tài liệu nghiên cứu |
| [tai-lieu-ky-thuat/00-giai-thich-tu-ngu.md](tai-lieu-ky-thuat/00-giai-thich-tu-ngu.md) | Giải thích từ ngữ của phần Kho và phần Sản phẩm bằng lời thường: một ví dụ kể kho làm việc thế nào, khoảng 70 từ kèm ví dụ, chữ viết tắt, việc thu hồi ruột từ hàng lỗi (phòng gọi là đổ thu) | Bản 0.4, nháp |
| [tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md](tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md) | Cơ sở dữ liệu sổ kho và phiếu kho: 14 bảng, quy tắc ghi sổ, luật kiểm, 12 báo cáo, cách sống cạnh sổ cũ của Thu mua, các phần K0 đến K5, bảng nào phục vụ chức năng nào, quy ước cho người lập trình, kết quả hai lượt rà | Bản 0.7, hiệu lực để lập trình |
| [tai-lieu-ky-thuat/02-bao-cao-va-bo-loc.md](tai-lieu-ky-thuat/02-bao-cao-va-bo-loc.md) | 13 báo cáo của phần Kho: ai dùng, lọc theo gì, cột gì, tính ra sao; các chỉ mục và bộ lọc nào dùng chỉ mục nào | Bản 0.1, nháp |
| [tai-lieu-ky-thuat/03-nghiem-thu.md](tai-lieu-ky-thuat/03-nghiem-thu.md) | Thế nào là xong đợt 1: 112 tình huống (làm gì, phải thấy gì), dùng cho bài kiểm tự động, agent rà và thử tay | Bản 0.1, nháp |
| [tai-lieu-ky-thuat/04-giay-to-in.md](tai-lieu-ky-thuat/04-giay-to-in.md) | 18 mẫu giấy tờ kho phòng đang in; năm mẫu của đợt 1 lấy từng ô từ cột nào; cách in trên hệ thống | Bản 0.1, nháp |
| [tai-lieu-ky-thuat/05-man-hinh.md](tai-lieu-ky-thuat/05-man-hinh.md) | Màn hình theo bản phác 9 và mô hình kho ba cấp: menu bốn nhóm, 11 màn (đợt 1, đợt 2), ô số, lọc, cột, nút, quyền, câu báo; giấy tờ in bấm ở đâu; thao tác hằng ngày; điểm bản phác còn lệch quyết định sau rà | Bản 0.3, hiệu lực để lập trình |
| [tai-lieu-ky-thuat/06-thiet-ke-phan-mem.md](tai-lieu-ky-thuat/06-thiet-ke-phan-mem.md) | Tệp mã, hàm chính, đường API, quyền và vai trò mẫu, chỗ phải khai thêm, mười một bước lập trình, bài kiểm, khi nào phải hỏi | Bản 0.1, nháp |
| [tai-lieu-ky-thuat/07-du-lieu-ban-dau-va-trien-khai.md](tai-lieu-ky-thuat/07-du-lieu-ban-dau-va-trien-khai.md) | 38 loại nhập xuất nạp sẵn, ba mẫu tệp phòng phải đưa, thứ tự đưa vào dùng, quay lui, kết quả đối chiếu với dữ liệu thật | Bản 0.4, nháp |
| [tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md](tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md) | Lô, hạn dùng và số seri: người dùng gõ lô ở đâu, xuất gợi ý lô hết hạn trước, mọi mã có ô lô, hạn dùng, seri tùy chọn, chưa ràng buộc (chủ dự án chốt 21/12); máy tự lấy lô hạn gần nhất khi xuất (luật tạm); nhận hàng ĐMH nhiều lô; sổ seri tra đang ở đâu, đã xuất cho ai; luật, dữ liệu, API, quyền, chỗ đụng, bài kiểm viết trước | Bản 0.4, hiệu lực để lập trình |
| [tai-lieu-ky-thuat/api.md](tai-lieu-ky-thuat/api.md) | Bảng đường API dựng tự động từ mã | Nháp |
| [plans/261210-kho-san-xuat-dot-1-vat-tu-bao-bi/](plans/261210-kho-san-xuat-dot-1-vat-tu-bao-bi/plan.md) | Kế hoạch đợt 1 của Kho cho Sản xuất gia công: thay sổ xuất nhập tồn vật tư bao bì; chín bước, điều kiện xong, dữ liệu cần phòng đưa; làm song song với phần Sản phẩm | Bản 0.2, chờ duyệt |
| [plans/261216-nhap-tu-xep-kho-con-va-bao-cao/](plans/261216-nhap-tu-xep-kho-con-va-bao-cao/plan.md) | Nhập kho chỉ chọn kho vật lý, máy tự xếp từng dòng vào kho con theo phân loại sản phẩm (tách phiếu khi xác nhận, chặn nhập thẳng vào Hủy); báo cáo Cần đặt thêm, Hủy với kế toán, mã Misa; kèm bản phác | Bản 0.1, chủ dự án duyệt 16/12, đang làm |
| [plans/261216-rut-gon-kho-con-theo-loai-ma/](plans/261216-rut-gon-kho-con-theo-loai-ma/plan.md) | Rút gọn kho con: mỗi kho vật lý một ngăn Dùng được ẩn, màn và báo cáo gom theo Loại mã, Phân loại của mã hàng; kho con thật chỉ còn Lỗi, Hủy, Giữ hộ; mã Misa ở kho vật lý; script gộp ngăn Dùng được local / dev và script điền Loại mã | Bản 0.2 (sửa theo rà độc lập), nháp, đang làm |
| [plans/261219-o-chon-kho-theo-kho-vat-ly/](plans/261219-o-chon-kho-theo-kho-vat-ly/plan.md) | Phiếu kho chọn kho vật lý (chia nhóm theo loại kho có màu); một phiếu một ngăn, loại nhập xuất quyết định ngăn đi và ngăn đến (theo cách SAP, Odoo); màn Loại nhập xuất sửa ngăn; kèm bản phác | Bản 0.3, xong 19/12/2026 (ý còn giá trị đã rút sang 01, 06 HDSD, thiết kế phần mềm mục 11) |
| [plans/261221-len-prod-kho-cr810/](plans/261221-len-prod-kho-cr810/plan.md) | Kế hoạch đưa phần Kho lên prod: không tách riêng được (migration đan xen Sản phẩm) nên đưa nguyên erp-v2; lần A mã + 24 migration (kho chưa bật sổ), lần B dữ liệu từng script có chạy khô; công tắc, sao lưu, quay lui, kịch bản thử, chín chỗ chưa chắc | Bản 0.1, nháp, chưa làm, chờ chủ dự án duyệt |
| [plans/261221-lo-han-dung-so-seri/](plans/261221-lo-han-dung-so-seri/plan.md) | Kế hoạch lô, hạn dùng và số seri: một đợt hai cụm việc (lô, seri), 13 bước, thứ tự và tệp chung | Bản 0.4, đang làm |
| [plans/261223-quy-doi-don-vi-tinh/](plans/261223-quy-doi-don-vi-tinh/plan.md) | Quy đổi đơn vị khi nhận hàng: thủ kho chọn quy cách (1 Thùng = 24 Chai), máy tự nhân, số ra sửa được; máy nhớ quy cách riêng theo từng nhà cung cấp; kèm lỗi Kho hiểu nhầm đơn vị vận chuyển (Kiện, Chuyến) | Bản 0.5, đã duyệt, đang làm |
| [plans/261223-dong-bo-du-lieu-kho/](plans/261223-dong-bo-du-lieu-kho/plan.md) | Bản phác màn đồng bộ dữ liệu kho: nạp tồn đầu từ tệp, lấy lần nhận của đơn mua sau ngày chốt; số tồn cũ trên prod không chuyển sang | Bản 0.1, gác 23/12/2026 (chưa làm) |
| [plans/261225-quan-theo-lo/](plans/261225-quan-theo-lo/plan.md) | Quản theo lô: lô có ba trạng thái Chờ kiểm, Dùng được, Lỗi; nút Chuyển lô sang Lỗi; máy né lô chưa dùng được; nhắc thiếu lô theo mã; lọc Số lô. Có bảng đổi gì so với quyết định 16/12, 21/12 | Bản 0.3, [đã rà](plans/261225-quan-theo-lo/bien-ban-ra.md), có [phiếu kiểm tay](plans/261225-quan-theo-lo/phieu-kiem.md). Đợt 1 giao theo [hợp đồng](plans/261225-quan-theo-lo/hop-dong-dot-1.md); đợt 2, 3 chờ chủ dự án quyết mục 2.1 tài liệu 30 |
| [kiem-thu/261221-ra-thiet-ke-lo-han-dung-so-seri.md](kiem-thu/261221-ra-thiet-ke-lo-han-dung-so-seri.md) | Rà độc lập thiết kế 08 Lô, hạn dùng và số seri so với mã nguồn trước khi lập trình: kết luận sửa rồi lập trình, lỗi chặn ở chỗ tách dòng theo hạn, màn Nhận hàng nhiều lô, khóa seri; nhận xét năm điểm tự quyết và Q1 đến Q3 | Bản 0.1, hiệu lực |
| [tai-lieu-ky-thuat/tdd-redesign-kho.md](tai-lieu-ky-thuat/tdd-redesign-kho.md) | Thiết kế lại danh mục kho: công ty sở hữu, phân loại kho | Bản nháp v0.1; phần cột của danh mục kho đã gộp vào mục 4.1 của tệp 01 |

## Mã nguồn

- Backend: `backend/app/modules/inventory/` (tồn, sổ phát sinh, điều chỉnh); danh mục kho ở
  `backend/app/modules/catalog/model.py` (`Warehouse`, dựng bằng `make_crud_router`); phiếu nhập ngầm ở
  `backend/app/modules/goods_receipt/`.
- Giao diện v2: `frontend-v2/src/modules/inventory/`.
- Luật cho người viết mã: chưa có luật riêng; khi thêm entity quyền mới dùng skill `them-entity-moi`.

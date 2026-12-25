# YÊU CẦU CHỨC NĂNG — KHO

| | |
|---|---|
| Bản | 0.7 (25/12/2026: câu *Không đủ tồn* khuôn mới ở CN-KHO-23, đơn ghi kho vật lý ở CN-KHO-25). 0.6 (cập nhật theo `erp-v2` ngày 25/12/2026: thêm CN-KHO-33 Quét mã; bổ sung CN-KHO-11, 14, 27, 29, 31, 32). 0.5 (cập nhật theo dev `erp-v2` 3ee449b55: CN-KHO-31 qua sáu lượt kiểm trên dev, CN-KHO-32 đã lên dev đủ máy chủ và màn). 0.4 (cập nhật cột Trạng thái theo dev `erp-v2` 19af4a18b; CN-KHO-28 có đủ hai đợt; thêm CN-KHO-30, 31, 32; ghi ba việc chủ dự án gác). 0.3: cập nhật theo dev 72aa8ba1a; thêm CN-KHO-28, 29. 0.2: thêm CN-KHO-20..27 theo bản dev c65473e1a |
| Ngày | 25/12/2026 |
| Người phụ trách | chủ dự án và các agent |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-712 · CR-001 (thiết kế lại danh mục kho) · bao-CR-810 (kho sản xuất) |

Tệp này là **mục lục chức năng**. Chức năng đã có mã (CN-KHO-01..07) đang được đặc tả trong tài liệu thu mua
[15 Tồn kho và Công nợ](../../thu-mua/chuc-nang/15-ton-kho-cong-no.md) và [16 Danh mục mục Kho](../../thu-mua/chuc-nang/16-danh-muc.md);
dòng dưới chỉ tóm tắt và trỏ về đó. Chức năng CN-KHO-08..17 rút từ tài liệu **nghiên cứu**
[00 Kho lõi](../nghien-cuu/00-nghien-cuu-kho-erpnext.md) mục 6 (mã việc KHO-x.y) và [TDD thiết kế lại kho](../tai-lieu-ky-thuat/tdd-redesign-kho.md);
phần lớn đã làm trong bao-CR-810.

**Cách đọc cột Trạng thái** (đối chiếu ngày 24/12/2026 với bản đang chạy trên dev, `erp-v2` commit `19af4a18b`, chưa lên
prod; bằng chứng là màn trong menu Kho và bài [HDSD Kho](09-huong-dan-su-dung-kho.md), ghi *HDSD 09 mục n*):
*Có* = dùng được trên dev; *Một phần* = có nền, thiếu phần ghi sau dấu gạch; *Đang làm* = đang lập trình; *Chưa* = chưa có
mã; *Gỡ ở v2* = chỉ còn ở giao diện cũ `frontend/`. *Có (ngày)* ở CN-KHO-18..30 là ngày có mã trên `erp-v2`. Việc chủ dự án đã
**gác** (chưa làm, không tính là đang làm) ghi ở cuối dòng chức năng có liên quan và ở mục 2.1.

## 1. Người dùng và vai trò

| Vai trò (mã vai trò) | Làm gì trong phân hệ |
|---|---|
| Người xem tồn (quyền `inventory.read`; mã vai trò: chưa ghi) | Xem tồn, sổ phát sinh theo phạm vi công ty |
| Người điều chỉnh (quyền `inventory.write`) | Điều chỉnh tồn tay qua popup |
| Nhân sự thu mua | Nhận hàng trên ĐMH, việc này tự ghi tồn |
| Thủ kho, trưởng kho, kế toán kho (đề xuất, chưa có vai trò) | Lập, duyệt phiếu kho, khóa sổ — [nghiên cứu kho lõi mục 5.7](../nghien-cuu/00-nghien-cuu-kho-erpnext.md) |

## 2. Danh sách chức năng

| Mã | Chức năng | Ai dùng | Màn / nơi dùng | Trạng thái | CR |
|---|---|---|---|---|---|
| CN-KHO-01 | Danh mục kho: mã, tên, địa chỉ, đang dùng; nhập, xuất CSV — [thu mua 16 mục Kho](../../thu-mua/chuc-nang/16-danh-muc.md) | Thu mua, quản trị | Kho ▸ Danh mục kho `/inventory/warehouses` | Một phần — màn v2 có mã, tên, địa chỉ, đang dùng, mã kho Misa (HDSD 09 mục 15); chưa có nhập, xuất CSV ở v2 | bao-CR-810 |
| CN-KHO-02 | Tồn kho theo công ty, kho, mã hàng: số lượng, đơn giá bình quân, giá trị — [thu mua 15 mục A](../../thu-mua/chuc-nang/15-ton-kho-cong-no.md) | Người xem tồn | `/inventory/stock` (chỉ còn ở v1 `frontend/`; v2 chuyển sang màn 8 `/inventory/lookup`) | Gỡ ở v2 21/12/2026 | bao-CR-810 |
| CN-KHO-03 | Điều chỉnh tồn tay (tăng hoặc giảm, có lý do) — [thu mua 15 mục B](../../thu-mua/chuc-nang/15-ton-kho-cong-no.md) | Người điều chỉnh | Popup trên màn Tồn kho (chỉ còn ở v1 `frontend/`) | Gỡ ở v2 21/12/2026 | bao-CR-810 |
| CN-KHO-04 | Ghi tồn tự động khi nhận hàng trên ĐMH, xóa khi lần giao bị xóa — [thu mua 15 mục C](../../thu-mua/chuc-nang/15-ton-kho-cong-no.md) | Hệ thống | Kho ▸ Nhận hàng theo ĐMH `/inventory/receiving` | Có — lần nhận ghi phiếu nhập vào sổ kho; hủy lần nhận thì phiếu nhập bị hủy theo (HDSD 09 mục 2, 3) | bao-CR-810 |
| CN-KHO-05 | Sổ phát sinh nhập, điều chỉnh (lọc kho, mã hàng, công ty) — [nghiên cứu kho lõi mục 3.1](../nghien-cuu/00-nghien-cuu-kho-erpnext.md) | Người xem tồn | Kho ▸ Sổ giao dịch `/inventory/ledger`; báo cáo KB02 | Có — mọi loại phiếu (nhập, xuất, chuyển, điều chỉnh), lọc kho, mã hàng, công ty (HDSD 09 mục 12, 13) | bao-CR-810 |
| CN-KHO-06 | Tab *Đơn hàng về kho* trên chi tiết kho: dòng ĐMH sắp về, đã nhận về kho này — [thu mua 15 mục F](../../thu-mua/chuc-nang/15-ton-kho-cong-no.md) | Thủ kho, điều phối | Màn một kho `/inventory/warehouses/:id` | Một phần — v2 thay bằng cột *ĐMH đang về* và ô *Phiếu chuyển đang tới kho này* (HDSD 09 mục 11); chưa có bảng dòng ĐMH đã nhận theo từng kho (xem ở KB12) | bao-CR-810 |
| CN-KHO-07 | Tổng quan kho: tổng giá trị tồn, biểu đồ giá trị theo kho, tám mã tồn thấp nhất kèm nút tạo YCMH — [nghiên cứu kho lõi mục 3.1](../nghien-cuu/00-nghien-cuu-kho-erpnext.md) | Quản lý | `/inventory` (chỉ còn ở v1 `frontend/`; v2 vào gốc Kho là đáp xuống màn đầu tiên xem được) | Gỡ ở v2 21/12/2026 | bao-CR-810 |
| CN-KHO-08 | Danh mục kho có công ty sở hữu, loại kho (nội bộ, đối tác), cây kho (KHO-1.4, 1.5) — [TDD](../tai-lieu-ky-thuat/tdd-redesign-kho.md) | Quản trị | `/inventory/warehouses` | Có — kho vật lý, ngăn, Kho tổng; loại địa điểm, công ty, nhà cung cấp gia công (HDSD 09 mục 15) | bao-CR-810 · CR-001 |
| CN-KHO-09 | Vá nấc 1: ràng buộc duy nhất cho bảng tồn, điều chỉnh tay bắt lý do và chặn tồn âm, kiểm mã kho có trong danh mục, nhật ký sửa số nhận (KHO-1.1..1.3, 1.6) | Hệ thống | Phiếu kho; Nhận hàng theo ĐMH | Có — khóa duy nhất của dòng tồn, phiếu điều chỉnh bắt chọn loại nhập xuất, chặn không đủ tồn (CN-KHO-23), kho chọn từ danh mục, nhật ký từng lần giao (CN-KHO-25) | bao-CR-810 |
| CN-KHO-10 | Sổ kho chỉ ghi thêm, ngày ghi sổ, bình quân di động tại thời điểm ghi, khóa sổ, cài đặt kho (KHO-2.2..2.4) — [mục 5.4, 5.5](../nghien-cuu/00-nghien-cuu-kho-erpnext.md) | Kế toán kho | Phiếu kho; Quản trị ▸ Cấu hình hệ thống | Một phần — sổ chỉ ghi thêm (hủy bằng phiếu đảo), ngày phiếu, giá bình quân lúc xác nhận; bảng tháng đã chốt và luật chặn ghi có; màn chốt sổ tháng chủ dự án đã **gác** (HDSD 09 mục 14) | bao-CR-810 |
| CN-KHO-11 | Phiếu kho chung *Nháp → Đã ghi sổ → Đã hủy*: nhập khác, xuất (KHO-2.5..2.7) — [mục 5.3, 5.6](../nghien-cuu/00-nghien-cuu-kho-erpnext.md) | Thủ kho, trưởng kho | Kho ▸ Phiếu kho `/inventory/docs` | Có — Nháp, Đã xác nhận, Đã hủy; phiếu nhập, xuất, chuyển, điều chỉnh (HDSD 09 mục 4, 6, 10); 25/12/2026 thêm ô Ngày hóa đơn, nút lọc *Chưa có số hóa đơn*, sửa số và ngày hóa đơn trên phiếu nhập máy sinh theo ĐMH; xuất bán thiếu đơn giá bán chỉ cảnh báo | bao-CR-810 |
| CN-KHO-12 | Chuyển kho một bước và hai bước qua kho đang chuyển (KHO-2.8) | Thủ kho | Phiếu kho `/inventory/docs/:id` | Có — chuyển ngăn trong cùng kho một bước; chuyển giữa hai kho qua kho Đang vận chuyển (HDSD 09 mục 7, 8) | bao-CR-810 |
| CN-KHO-13 | Kiểm kê (đếm mù, duyệt theo hạn mức) và số dư đầu kỳ (KHO-2.9, 2.12). Bản nhẹ trên phiếu điều chỉnh: lấy tồn sổ của kho, gõ số đếm, máy tính chênh, công tắc ẩn tồn sổ — [thiết kế 06 mục 9](../tai-lieu-ky-thuat/06-thiet-ke-phan-mem.md#9-kiểm-kê-bản-nhẹ-trên-phiếu-điều-chỉnh) | Thủ kho, hội đồng kiểm kê | Phiếu kho (M2) | Một phần — bản nhẹ có (Lấy tồn sổ của kho, Số đếm, Ẩn tồn sổ; HDSD 09 mục 10); số dư đầu nạp bằng script, chưa có màn; chưa duyệt theo hạn mức, chưa có mẫu in phiếu đếm | bao-CR-810 |
| CN-KHO-14 | Báo cáo số dư kho theo kỳ và sổ kho chi tiết, xuất Excel (KHO-2.13) | Kế toán kho, quản lý | Kho ▸ Báo cáo kho `/inventory/reports` | Có — KB03 Xuất nhập tồn theo kỳ, KB02 Sổ giao dịch, nút Xuất Excel (HDSD 09 mục 13, 14); 25/12/2026 nhờ Trợ lý xuất Excel năm báo cáo KB03, KB05, KB06, KB08, KB16 (HDSD 09 mục 21) | bao-CR-810 |
| CN-KHO-15 | Tồn dự kiến (đang đặt, đang yêu cầu) và mức đặt hàng lại tự sinh YCMH nháp (KHO-2.14, 2.15) | Thu mua | Màn tồn; báo cáo KB06 | Một phần — cột Đang tới, ĐMH đang về, Mức tối thiểu và KB06 Cần đặt thêm có; mức chỉ nạp từ tệp (ô sửa trên màn chủ dự án đã **gác**), chưa tự sinh YCMH nháp (HDSD 09 mục 15) | bao-CR-810 |
| CN-KHO-16 | Chi phí thu mua vào giá kho bằng phiếu điều chỉnh giá trị (KHO-2.17) | Kế toán kho | Phiếu kho | Một phần — loại *Điều chỉnh giá trị* có, máy tự lập khi giá ĐMH đổi; chưa có ô nhập chi phí thu mua trên màn phiếu | bao-CR-810 |
| CN-KHO-17 | Nấc 3: bảng kê nhập xuất theo mẫu MISA, đóng kỳ kho, tuổi tồn, xuất cho sản xuất, giữ chỗ, gửi gia công (KHO-3.1..3.8) | Kế toán kho, sản xuất | Nhiều màn | Một phần — có KB14 Bảng kê gửi kế toán, KB07 Tuổi tồn, KB08 Tồn tại nơi gia công, loại *Xuất sản xuất theo đơn*; chưa có đóng kỳ, giữ chỗ, xuất theo định mức | bao-CR-810 |
| CN-KHO-18 | Khung chung của phiếu kho sản xuất: tệp đính kèm ở đầu phiếu và từng dòng, bình luận gọi tên người, nhật ký thao tác — [tham khảo ERPNext, Odoo nhóm C](../nghien-cuu/tham-khao-erpnext-odoo-chuc-nang-phu.md) | Mọi người mở được phiếu | `/inventory/docs/:id` | Có (12/12/2026) | bao-CR-810 |
| CN-KHO-19 | Chuông thông báo phiếu kho sản xuất (kèm Web Push, không có giá): phiếu nháp do người không tự xác nhận được lập thì báo người có quyền xác nhận cùng công ty, một lần (không có ai ngoài quản trị thì báo quản trị hệ thống); phiếu được người khác xác nhận thì báo người lập; phiếu bị hủy thì báo người lập và người xác nhận phiếu gốc; không báo chính người thao tác, tài khoản đã khóa, nhân sự đã nghỉ — [thiết kế 06 mục 1](../tai-lieu-ky-thuat/06-thiet-ke-phan-mem.md#1-mã-đặt-ở-đâu) | Thủ kho, người xác nhận phiếu | Chuông trên thanh trên cùng, mở `/inventory/docs/:id` | Có (12/12/2026) | bao-CR-810 |
| CN-KHO-20 | Phiếu xuất, chuyển, điều chỉnh chọn **kho vật lý**; loại nhập xuất quyết định ngăn đi, ngăn đến; ô *Lấy từ* / *Đưa vào*; một phiếu một ngăn — [plan 261219](../plans/261219-o-chon-kho-theo-kho-vat-ly/plan.md) | Người lập phiếu, thủ kho | `/inventory/docs/:id` | Có (19/12/2026) | bao-CR-810 |
| CN-KHO-21 | Màn **Loại nhập xuất**: xem 38 loại, sửa ngăn đi / ngăn đến; 19 loại máy gọi đích danh bị khóa đổi ngăn | Quản trị kho | `/inventory/reasons` (nhóm Thiết lập) | Có (19/12/2026) | bao-CR-810 |
| CN-KHO-22 | Hộp chi tiết dòng phiếu kho đủ mọi cột của bảng dòng; ô *Tình trạng* / *Tình trạng nhận* chỉ xem ở phiếu xuất, chuyển, điều chỉnh | Người lập phiếu | Bảng dòng `/inventory/docs/:id` | Có (19/12/2026) | bao-CR-810 |
| CN-KHO-23 | Tồn tính riêng từng công ty: câu *Không đủ tồn* nêu công ty của phiếu và gợi ý công ty khác đang có hàng ở cùng kho; chi tiết mã tách dòng theo công ty | Người lập, người xác nhận phiếu | Phiếu kho; `/inventory/items/:code` | Có (19/12/2026) | bao-CR-810 |
| CN-KHO-24 | Duyệt phiếu kho một lần bấm: nút *Duyệt* duyệt ngay, không mở hộp; *Từ chối* vẫn mở hộp ghi lý do | Người duyệt | `/inventory/docs/:id` | Có (19/12/2026) | bao-CR-810 |
| CN-KHO-25 | Nhận hàng theo ĐMH: nút *Sửa số nhận* ở *Các lần nhận*, nút *Ghi vào sổ kho* cho lần giao *Lệch*, bấm số phiếu mở phiếu kho, *Nhật ký* từng lần giao — [03 thủ kho nhận hàng](03-thu-kho-nhan-hang-theo-dmh.md) | Thủ kho | Chi tiết ĐMH ở màn Nhận hàng | Có (19/12/2026) | bao-CR-810 |
| CN-KHO-26 | Biểu đồ **Hàng vào ra** ở chi tiết mã: nhập, xuất, tồn cuối theo tuần hoặc tháng | Người xem tồn | `/inventory/items/:code` | Có (19/12/2026) | bao-CR-810 |
| CN-KHO-27 | **Báo cáo kho tổng quan** (năm ô số, có *Lô sắp hết hạn* từ 25/12/2026; ba biểu đồ) làm màn mặc định; ô chọn mẫu báo cáo có tìm, chia nhóm, ghim; bấm mã hàng, tên kho trong báo cáo mở màn tương ứng | Quản lý, kế toán kho | Màn Báo cáo kho | Có (19/12/2026) | bao-CR-810 |
| CN-KHO-28 | Quy đổi đơn vị giữa đơn mua, nhận hàng và tồn: đợt 1 nhập theo đơn vị khác, Kg và Gram tự đổi; đợt 2 thủ kho chọn quy cách lúc nhận, máy tự nhân — [plan 261223](../plans/261223-quy-doi-don-vi-tinh/plan.md) | Thủ kho, người lập phiếu | Nhận hàng theo ĐMH; dòng phiếu kho | Có (23/12/2026) — đợt 1 (HDSD 09 mục 5) và đợt 2: nút *Nhập theo quy cách* lúc nhận, sửa số nhận theo quy cách, ô Quy cách trên dòng phiếu (HDSD 09 mục 2, 3, 5); đọc đơn vị tồn theo id ở CN-KHO-32 | bao-CR-810 |
| CN-KHO-29 | Lô, hạn dùng, số seri: ô Lô trên dòng phiếu, hộp Chi tiết lô, ghi seri lúc nhận, chọn lúc xuất, tra seri qua ô tìm Tồn kho và khối Số seri ở chi tiết mã; mã thùng cho seri chai — [plan 261221](../plans/261221-lo-han-dung-so-seri/plan.md) | Thủ kho, người xem tồn | `/inventory/docs/:id`; `/inventory/lookup`; `/inventory/items/:code?serial=` | Một phần — lô, hạn dùng, seri cơ bản có (HDSD 09 mục 18, 19); 25/12/2026 thêm ô lọc Số lô ở KB02, KB05 và nút xem mọi phiếu của một lô ([plan quản theo lô](../plans/261225-quan-theo-lo/plan.md) đợt 1; đợt 2, 3 chờ chủ dự án); màn Số seri chủ dự án bỏ khỏi menu 24/12/2026, đã gỡ (đường cũ chuyển sang chi tiết mã hoặc Tồn kho); thiếu mã thùng cho seri chai, chờ phòng Sản xuất trả lời câu 9.6 đến 9.8 | bao-CR-810 |
| CN-KHO-30 | Tìm theo số seri ở ô tìm Tồn kho và Kho tổng (gõ hoặc quét máy đọc mã): số trùng đúng mở chi tiết mã theo thương hiệu, ô Seri điền sẵn; các chỗ seri ở chi tiết mã — [plan 261223 quét seri](../plans/261223-quet-seri-tim-ton/plan.md) | Thủ kho, người xem tồn | Tồn kho `/inventory/lookup`; `/inventory/items/:code?serial=` | Có (23/12/2026) — HDSD 09 mục 11, 12, 19 | bao-CR-810 |
| CN-KHO-31 | Công cụ AI Kho cho Trợ lý web, bot và cổng MCP: tra seri, chi tiết một mã, soạn phiếu kho Nháp, xác nhận phiếu Nháp, duyệt phiếu kho — [plan 261223 công cụ AI Kho](../plans/261223-cong-cu-ai-kho/plan.md) | Thủ kho, người lập, người xác nhận, người duyệt | Trợ lý web; cổng MCP (nhóm *Kho*, *Kho ghi*, tắt mặc định) | Có (24/12/2026) — năm công cụ trên máy chủ và hai thẻ *Lập phiếu nháp*, *Xác nhận vào sổ* trên Trợ lý web, mỗi thẻ dùng một lần; qua sáu lượt kiểm trên dev (`doc/erp/kho/kiem-thu/261224-ket-qua-kiem-luot-6.md`); HDSD 09 mục 21. Hai việc từng để sau đã làm 25/12/2026: thẻ của câu trả lời cuối còn lại sau khi tải lại trang (ec05b730f), mỗi bản nháp qua cổng MCP chỉ tạo một phiếu (369889ab8). Ghi lần nhận theo ĐMH qua Trợ lý mới dùng được ở ChatGPT, Claude nối cổng MCP, Trợ lý web chưa có nút ghi | bao-CR-810 |
| CN-KHO-32 | Kho đọc đơn vị tồn theo id (`stock_unit_id`) thay chữ đơn vị; màn *Mã chưa có đơn vị* gợi ý đơn vị theo các lần mua — [plan 261224 đơn vị theo id](../plans/261224-don-vi-ton-theo-id/plan.md), [plan 261224 gợi ý đơn vị](../plans/261224-goi-y-don-vi-theo-dmh/plan.md) | Quản trị kho, người lập phiếu | Mọi phiếu kho; màn Mã chưa có đơn vị | Có (24/12/2026) — phiếu kho đọc đơn vị tồn theo id (Agent 5, 0fe85b6fa); màn *Mã chưa có đơn vị* có máy chủ (a40bb0e17) và giao diện, đã lên dev; HDSD 09 mục 20. 25/12/2026: lúc nhận hàng máy chỉ tự điền đơn vị khi màn này chọn sẵn đúng một đơn vị; ghi đơn vị xong máy tự đưa phần nhận đang chờ vào sổ kho và báo kết quả | bao-CR-810 |
| CN-KHO-33 | Màn **Quét mã**: quét QR, mã vạch, số seri bằng máy ảnh điện thoại hoặc máy quét, hiện tồn, lô, nhập xuất gần nhất và mở được phiếu; chỉ xem, chưa ghi số đếm kiểm kê | Thủ kho, người xem tồn | Kho ▸ Quét mã | Có (25/12/2026) — HDSD 09 mục 11 | duoc-CR-906 |

Tổng: 33 chức năng; 22 *Có*, 8 *Một phần*, 0 *Đang làm*, 0 *Chưa*, 3 *Gỡ ở v2* (CN-KHO-02, 03, 07). Màn Số seri bỏ khỏi menu 24/12/2026 (ghi ở CN-KHO-29); ba việc gác ở mục 2.1.

### 2.1 Việc chủ dự án đã gác

Ba việc dưới đây chủ dự án đã gác (chưa làm, chưa xếp lịch); không phải lỗi, không tính vào *Đang làm*.

| Việc | Thuộc | Hiện trạng thay thế |
|---|---|---|
| Ô sửa mức tối thiểu trên màn | CN-KHO-15 | Mức tối thiểu nạp từ tệp (HDSD 09 mục 15) |
| Màn chốt sổ tháng | CN-KHO-10 | Bảng tháng đã chốt và luật chặn ghi vào tháng đã chốt đã có; chưa có cách chốt trên màn |
| Màn đồng bộ dữ liệu kho ([plan 261223](../plans/261223-dong-bo-du-lieu-kho/plan.md), gác 23/12/2026) | CN-KHO-13, SX-KHO-38 | Tồn đầu nạp bằng script (lần B của [plan lên prod](../plans/261221-len-prod-kho-cr810/plan.md)) |

Phiếu xuất theo mục đích và giao hàng có tài liệu riêng ở phân hệ [Xuất hàng](../../xuat-hang/chuc-nang/01-yeu-cau-chuc-nang.md);
phiếu nhập do thủ kho lập ở [Nhận hàng](../../nhan-hang/chuc-nang/01-yeu-cau-chuc-nang.md); lô và hạn dùng ở
[Lô, serial](../../lo-serial/chuc-nang/01-yeu-cau-chuc-nang.md).

## 3. Chi tiết từng chức năng

### CN-KHO-02 — Tồn kho

> **Gỡ ở giao diện v2 ngày 21/12/2026 (bao-CR-810).** Chủ dự án chốt bỏ hai màn tồn theo Thu mua (CN-KHO-02 kèm popup
> CN-KHO-03, và Tổng quan CN-KHO-07) ở v2: tồn sẽ nạp lại vào sổ kho mới từ lịch sử nhập kho. Đường `/inventory/stock`
> của v2 chuyển sang màn 8 Tồn kho (`/inventory/lookup`, giữ ô tìm `q`); người chỉ có `inventory.read` không còn vào
> được phân hệ Kho ở v2. API `/api/inventory` và màn v1 (`frontend/`) giữ nguyên tới khi tắt v1. Mô tả dưới đây là màn cũ.

- **Mục đích:** biết từng kho của từng pháp nhân đang có bao nhiêu, giá trị bao nhiêu.
- **Luồng chính:** mở `/inventory/stock`, lọc theo kho, mã, nhóm hàng, còn hàng, hết hàng, tồn âm.
- **Luật nghiệp vụ:** mỗi lần có phát sinh, hệ thống cộng lại toàn bộ sổ của cặp *công ty, kho, mã*: `qty = Σ qty`, `value = Σ qty × đơn giá`, `avg_cost = value / qty` — [thu mua 15 mục D](../../thu-mua/chuc-nang/15-ton-kho-cong-no.md), [nghiên cứu mục 3.2](../nghien-cuu/00-nghien-cuu-kho-erpnext.md).
- **Dữ liệu:** `tab_inventory` (`company_id`, `warehouse_code`, `product_code`, `product_name`, `unit`, `qty`, `avg_cost`, `value`).
- **Quyền:** `inventory.read`; phạm vi chỉ chiều công ty.
- **Ngoại lệ / lỗi người dùng gặp:** chưa ghi.
- **Liên quan:** CN-KHO-03, CN-KHO-04; tab Tồn kho của Báo cáo mua hàng; thẻ tồn ở trang chủ.

### CN-KHO-03 — Điều chỉnh tồn tay

- **Mục đích:** sửa chênh lệch tồn khi chưa có phiếu kho.
- **Luồng chính:** bấm *Điều chỉnh tồn*, chọn công ty, kho, sản phẩm, số lượng tăng hoặc giảm, lý do → hệ thống thêm dòng sổ `ref_type = adjust` và tính lại tồn.
- **Luật nghiệp vụ:** đơn giá lấy theo người gọi nếu có, không thì lấy `avg_cost` hiện tại; không kiểm tồn âm, không có người duyệt — [thu mua 15 mục B, D](../../thu-mua/chuc-nang/15-ton-kho-cong-no.md).
- **Dữ liệu:** `company_id`, `warehouse_code`, `product_code`, `qty`, `note`.
- **Quyền:** `inventory.write`; `_writable_company` chặn ghi sang pháp nhân ngoài phạm vi.
- **Ngoại lệ / lỗi người dùng gặp:** chưa ghi.
- **Liên quan:** CN-KHO-09 (đề xuất bắt lý do, chặn tồn âm).

### CN-KHO-04 — Ghi tồn tự động khi nhận hàng

- **Mục đích:** tồn tăng ngay khi thu mua ghi số nhận trên lần giao của ĐMH.
- **Luồng chính:** lưu ĐMH có lần giao `received_qty > 0` → `apply_delivery` tạo hoặc ghi đè dòng sổ `ref_type = gr` theo `delivery_id` → tính lại tồn; đổi kho thì tính lại cả cặp cũ; lần giao về 0 hoặc bị xóa thì `remove_delivery` xóa dòng sổ.
- **Luật nghiệp vụ:** giá = đơn giá ĐMH × tỷ giá dòng — [thu mua 15 mục C](../../thu-mua/chuc-nang/15-ton-kho-cong-no.md), [nghiên cứu mục 3.2](../nghien-cuu/00-nghien-cuu-kho-erpnext.md).
- **Dữ liệu:** `tab_inventory_move`.
- **Quyền:** không cần quyền riêng, chạy trong dịch vụ ĐMH.
- **Ngoại lệ / lỗi người dùng gặp:** chưa ghi.
- **Liên quan:** [thu mua CN-TM-10](../../thu-mua/chuc-nang/01-yeu-cau-chuc-nang.md); đề xuất thay bằng phiếu nhập của thủ kho ở phân hệ Nhận hàng.

### CN-KHO-11 — Phiếu kho chung (dự kiến, nguồn nghiên cứu)

- **Mục đích:** mọi thay đổi tồn đi qua chứng từ có trạng thái, có người lập, người duyệt, thay cho điều chỉnh tay.
- **Luồng chính (đề xuất):** lập phiếu *Nháp* → (chờ duyệt nếu vượt hạn mức) → *Đã ghi sổ* → hủy bằng dòng đảo.
- **Luật nghiệp vụ (đề xuất):** bốn phiếu của nấc 2 (nhập khác, xuất, chuyển kho, kiểm kê) ở [mục 5.6](../nghien-cuu/00-nghien-cuu-kho-erpnext.md); luật khóa sổ, ghi lùi, tồn âm ở mục 5.5.
- **Dữ liệu (đề xuất):** `tab_stock_voucher` và dòng, `tab_stock_ledger` — mục 5.2.
- **Quyền (đề xuất):** entity mới `stock_voucher`, `stock_setting`, `inventory_value`; phạm vi theo kho — mục 5.7.
- **Ngoại lệ / lỗi người dùng gặp:** chưa có.
- **Liên quan:** CN-KHO-10, phân hệ Xuất hàng (XG1), Nhận hàng (N2.3).

### CN-KHO-20 — Chọn kho vật lý, loại nhập xuất quyết định ngăn

- **Mục đích:** người lập phiếu chỉ trả lời hai câu: hàng ở **kho nào** và **làm việc gì**. Máy tự biết lấy hàng ở ngăn nào
  (Dùng được, Chờ kiểm, Lỗi, Chờ hủy) và đưa vào ngăn nào. Không còn chọn được tổ hợp vô lý như *Xuất bán* từ ngăn *Chờ hủy*.
- **Luồng chính:** chọn **Loại nhập xuất** → ô **Kho** (phiếu chuyển là **Kho giao**) chỉ liệt kê kho vật lý, chia nhóm có màu
  theo loại kho: *Nhà máy*, *Nơi gia công*, *Thương mại*, *Kho cảng*, *Chưa phân loại*, cuối cùng *Kho chưa xếp ba cấp*. Ô **Lấy
  từ** hiện ngăn đi: loại đã gắn ngăn thì chỉ xem; loại để trống thì chọn trong các ngăn kho đó đang có. Loại chuyển trong một kho
  ẩn ô **Kho đến**, hiện ô chỉ xem **Đưa vào**.
- **Ví dụ:** trả nhà cung cấp 50 chai lỗi và 100 chai còn tốt ở cùng một kho: lập hai phiếu *Xuất trả nhà cung cấp*, phiếu 1
  Lấy từ = *Lỗi* (50 chai), phiếu 2 Lấy từ = *Dùng được* (100 chai). Phiếu *Xuất sản xuất* thì ô Lấy từ là chỉ xem *Dùng được*.
- **Luật nghiệp vụ:**
  - Bảng ngăn mặc định (migration `stock825`, chỉ điền khi cột còn trống):

    | Loại nhập xuất | Ngăn đi | Ngăn đến |
    |---|---|---|
    | Xuất sản xuất, cho tặng, mẫu thử, đưa vào chi phí, bán nội bộ, bán cho nơi gia công, xuất đi phối | Dùng được | (ra khỏi kho) |
    | Xuất xử lý hàng lỗi | Lỗi | (ra khỏi kho) |
    | Xuất hủy | Chờ hủy | (ra khỏi kho) |
    | Kiểm đạt | Chờ kiểm | Dùng được |
    | Phát hiện lỗi | Dùng được | Lỗi |
    | Xử lý xong | Lỗi | Dùng được |
    | Chuyển chờ hủy | người lập chọn | Chờ hủy |
    | Xuất trả nhà cung cấp, xuất hao hụt, xuất khác, chuyển kho, chuyển thương hiệu, đổi lô, điều chỉnh | người lập chọn | (ra, hoặc kho đến người lập chọn) |
    | Nhập | (vào từ ngoài) | theo tình trạng từng dòng |

  - Ô Lấy từ không có ngăn Giữ hộ (trả hàng giữ hộ cần ô chủ hàng ở dòng, để đợt sau); ngăn Chờ hủy chỉ chọn được ở phiếu điều
    chỉnh (kiểm kê ngăn Chờ hủy).
  - Kho chưa có ngăn cần dùng thì báo ngay dưới ô: *Kho X chưa có ngăn Lỗi; thêm ở Danh mục kho.*
  - Máy chủ đặt ngăn lúc lưu (`doc_service.apply_reason_bins`, chạy trước bước chia hai bước), nên sổ, xác nhận, hủy, in, kiểm kê
    không đổi. Phiếu máy sinh, phiếu nhận hàng, ghi nhận nội bộ, chuyển hủy lập sẵn ngăn thì giữ ngăn.
  - Phiếu lưu ở ngăn khác ngăn đi của loại (phiếu nháp cũ, gọi thẳng API): **luật 40** cảnh báo, không chặn.
  - Phiếu nhập giữ cách cũ: tình trạng Dùng được / Lỗi ở từng dòng, máy xếp ngăn và tự tách phiếu.
- **Quyền:** như phiếu kho; thủ kho chỉ thấy kho mình ở ô Kho / Kho giao (luật L11), ô Kho đến vẫn đủ kho vật lý khác.
- **Liên quan:** CN-KHO-21 (sửa bảng ngăn), CN-KHO-22 (ô Tình trạng chỉ xem); hợp đồng ở [api.md](../tai-lieu-ky-thuat/api.md).

### CN-KHO-21 — Màn Loại nhập xuất

- **Mục đích:** quản trị kho xem và sửa *mỗi loại lấy hàng ở ngăn nào, đưa vào ngăn nào*, không phải sửa mã.
- **Luồng chính:** menu *Loại nhập xuất* (nhóm Thiết lập, cạnh Danh mục kho). Thanh lọc: ô tìm mã / tên (gõ không dấu được),
  *Loại phiếu*, *Trạng thái* (Đang dùng nền xanh lá, Ngừng dùng nền xám), *Đổi ngăn* (Hệ thống / Sửa được). Bấm dòng mở hộp chi
  tiết đủ cột; không có cột Thao tác.
- **Luật nghiệp vụ:**
  - Loại phiếu nhập không có ngăn đi; chỉ loại phiếu chuyển mới có ngăn đến; ngăn đi và ngăn đến không được trùng.
  - 19 loại máy gọi đích danh trong mã (ví dụ *Nhập mua*, *Xuất hủy*, *Chuyển chờ hủy*, *Kiểm đạt*) mang nhãn **Hệ thống**, hộp
    chi tiết chỉ xem kèm câu *Loại hệ thống, không đổi ngăn ở đây; cần đổi thì báo quản trị hệ thống.* Danh sách khóa ở
    `reason_seed.BIN_LOCKED_REASONS`.
  - Đổi ngăn chỉ áp cho phiếu lưu sau, phiếu đã lưu giữ ngăn cũ.
  - Màn chưa có nút thêm loại mới.
- **Quyền:** xem cần `warehouse.read`; sửa hai ô ngăn cần `warehouse.write`. Mỗi lần sửa ghi nhật ký `stock_reason/update`.

### CN-KHO-22 — Hộp chi tiết dòng đủ cột, Tình trạng chỉ xem

- **Mục đích:** bảng dòng ngoài được ít cột cho gọn, hộp chi tiết dòng phải có đủ.
- **Luật nghiệp vụ:**
  - Hộp có mọi cột của bảng dòng: Tồn trước / Tồn sau (chưa tính thì ghi *Chưa tính*), Số theo đơn vị giao dịch, Hệ số, Giá một
    đơn vị giao dịch, Số thùng, Quy cách thùng. Dấu (?) có ví dụ số, ví dụ *2 thùng, hệ số 24 → 48 chai*.
  - Phiếu xuất, chuyển, điều chỉnh: ô **Tình trạng** chỉ xem, dòng mới ghi *Theo ô Lấy từ*, dòng đã lưu ghi tình trạng máy đặt.
    Phiếu chuyển thêm ô **Tình trạng nhận** chỉ xem, dòng mới ghi *Theo ngăn đến*. Phiếu nhập giữ ô chọn như cũ.

### CN-KHO-23 — Tồn tính riêng từng công ty

- **Mục đích:** một kho chứa hàng của nhiều công ty; mỗi công ty có tồn riêng. Người lập phiếu cần biết vì sao báo thiếu dù
  kho đang có hàng.
- **Ví dụ:** phiếu của công ty A xuất 8 chai, công ty A còn 5, công ty B có 240 cùng kho. Máy báo *Không đủ tồn: mã ..., kho
  ..., của Công ty A: tồn 5, cần 8; kho còn 240 của công ty khác (Công ty B), tồn tính riêng từng công ty*.
- **Luật nghiệp vụ:** con số của công ty kia chỉ hiện khi người bấm được xem tồn đúng công ty đó ở kho đó; không thì chỉ ghi
  *kho còn hàng của công ty khác (Công ty B)*. Màn chi tiết mã tách dòng ngăn theo công ty (cột *Công ty*); ô *Vào gần nhất* cũng theo công ty.

### CN-KHO-24 — Duyệt phiếu kho một lần bấm

- Bấm **Duyệt** là duyệt luôn, báo *Đã duyệt*, chặn bấm đúp. **Từ chối** vẫn mở hộp bắt ghi lý do. Hộp duyệt dùng chung của các
  phân hệ khác không đổi.

### CN-KHO-25 — Sửa số nhận và Ghi vào sổ kho ở nhận hàng theo ĐMH

- **Sửa số nhận:** ở bảng *Các lần nhận*, nhập số mới và lý do. Máy hủy phiếu nhập cũ rồi ghi lần nhận mới cùng lần giao, kho,
  ngày, hệ số; lý do vào nhật ký lần giao. Ví dụ ghi nhầm 120 thay vì 102: sửa thành 102, phiếu cũ thành *Đã hủy*, phiếu mới ghi
  102. Vượt hay thiếu kế hoạch chỉ cảnh báo. Hiện cùng điều kiện với nút *Hủy lần nhận*.
- **Ghi vào sổ kho:** lần giao có nhãn *Lệch* là ĐMH đã ghi nhận mà sổ kho chưa có (thường là số Thu mua ghi trước khi có sổ kho).
  Nút điền sẵn phần lệch, sửa được nhưng không vượt. Ví dụ ĐMH nhận 300, sổ kho có 250: nút ghi *Ghi vào sổ kho 50*. Máy sinh
  phiếu nhập *Từ ĐMH*, không cộng ngược vào ĐMH. Rê chuột lên nhãn *Lệch* thấy lệch bao nhiêu, vì sao, làm gì.
- **Đơn ghi kho vật lý:** số nhận Thu mua gõ trên đơn vào ngăn Dùng được của kho đó. Kho chưa có ngăn này, hoặc lần giao ghi Kho tổng,
  thì phần đó nằm chờ kèm câu chỉ cách gỡ.
- Bấm số phiếu ở *Các lần nhận* mở thẳng phiếu kho (cần `stock_doc.read`). Nút **Nhật ký** của từng lần giao cho biết ai ghi nhận,
  hủy, sửa kết quả kiểm, sửa số nhận, lúc nào.

### CN-KHO-26 — Biểu đồ Hàng vào ra ở chi tiết mã

- Khối **Hàng vào ra**: nhập (cột lên), xuất (cột xuống), tồn cuối theo tuần hoặc tháng; chọn *90 ngày* (mặc định), *Quý này*,
  *6 tháng*, *Năm nay*, *Tự chọn*. Chuyển nội bộ không tính; phiếu hủy trừ đúng chiều phiếu gốc. Bấm một cột mở *Sổ giao dịch*
  lọc sẵn kỳ đó.

### CN-KHO-27 — Báo cáo kho tổng quan và ô chọn mẫu

- Màn Báo cáo kho mở sẵn **tổng quan**: bốn ô số (*Mã đang tồn*, *Cần đặt thêm*, *Lỗi và chờ hủy*, *Phiếu 90 ngày*) và ba biểu đồ
  (*Tồn theo kho vật lý*, *Nhập xuất 90 ngày*, *Hàng lỗi và chờ hủy*). Không có quyền `stock_value.read` thì hiện số mã thay số tiền.
- Ô **Chọn mẫu báo cáo** tìm không dấu, chia nhóm, ghim mẫu hay dùng theo tài khoản. Màn từng báo cáo có khối *Tóm tắt*; bấm hình
  là lọc bảng.
- Trong mọi báo cáo kho: bấm mã hàng mở chi tiết mã; bấm tên kho mở màn kho vật lý (dòng chưa có id kho thì in chữ thường).

## 4. Luồng trạng thái chứng từ

Hiện chưa có chứng từ kho; phiếu nhập ngầm `tab_goods_receipt` không có trạng thái. Đề xuất ở nghiên cứu mục 5.3:

```
Nháp → (Chờ duyệt) → Đã ghi sổ → Đã hủy → Sửa đổi
```

## 5. Câu hỏi còn mở

Chín câu Q1..Q9 ở [nghiên cứu kho lõi mục 7](../nghien-cuu/00-nghien-cuu-kho-erpnext.md) (phương pháp tính giá xuất, ngày cắt
chuyển sổ, có cho tồn âm, kho dùng chung nhiều pháp nhân, thủ kho từng kho, đơn giá số dư đầu kỳ, hạn mức duyệt, lô và hạn
dùng, ưu tiên kho hay công nợ). Không chép lại ở đây.

| # | Câu hỏi | Ai trả lời | Hạn |
|---|---|---|---|
| 1 | Duyệt TDD thiết kế lại danh mục kho bản v0.1 (CR-001) hay thay bằng việc KHO-1.4 của nghiên cứu | Agent 1 | chưa có |
| 2 | Q1..Q9 của nghiên cứu kho lõi | Đại ca, kế toán, trưởng kho | chưa có |

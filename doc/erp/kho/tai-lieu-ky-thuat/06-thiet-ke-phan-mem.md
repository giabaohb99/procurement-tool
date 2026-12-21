# 06. Thiết kế phần mềm của phần Kho, đợt 1

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 11/12/2026 | NSU209 (A1 Điều phối) | Nháp | bao-CR-810 |

Tệp này trả lời câu hỏi của **người lập trình**: mã đặt ở đâu, gồm những tệp nào, hàm chính nào, đường API nào, quyền gì, làm theo
thứ tự nào, bài kiểm nào ứng với tình huống nghiệm thu nào. Bảng và luật ở [01](01-co-so-du-lieu-so-kho.md), màn ở
[05](05-man-hinh.md), nghiệm thu ở [03](03-nghiem-thu.md).

## Mục lục

1. [Mã đặt ở đâu](#1-mã-đặt-ở-đâu)
2. [Các hàm chính của máy chủ](#2-các-hàm-chính-của-máy-chủ)
3. [Đường API](#3-đường-api)
4. [Quyền và vai trò mẫu](#4-quyền-và-vai-trò-mẫu)
5. [Những chỗ phải khai thêm ở phần dùng chung](#5-những-chỗ-phải-khai-thêm-ở-phần-dùng-chung)
6. [Thứ tự lập trình](#6-thứ-tự-lập-trình)
7. [Bài kiểm](#7-bài-kiểm)
8. [Khi gặp điểm tài liệu chưa nói](#8-khi-gặp-điểm-tài-liệu-chưa-nói)
9. [Kiểm kê bản nhẹ trên phiếu điều chỉnh](#9-kiểm-kê-bản-nhẹ-trên-phiếu-điều-chỉnh)
10. [Thủ kho nhận hàng theo ĐMH, đồng bộ hai chiều](#10-thủ-kho-nhận-hàng-theo-đmh-đồng-bộ-hai-chiều)
11. [Loại nhập xuất quyết định ngăn](#11-loại-nhập-xuất-quyết-định-ngăn)

## 1. Mã đặt ở đâu

Theo khuôn chung của repo: mỗi phân hệ một thư mục, tệp `model`, `schema`, `service`, `controller`.

| Chỗ | Tệp | Việc |
|---|---|---|
| `backend/app/modules/stock/` | `model.py` | 9 bảng mới của đợt 1 (bảng 2 đến 9 và 14 của thiết kế) |
| | `schema.py` | Dữ liệu vào, ra; mọi cột chữ có giới hạn độ dài |
| | `posting_service.py` | **Hàm xác nhận phiếu** và phiếu hủy. Tệp duy nhất được ghi vào sổ kho và bảng tồn |
| | `doc_service.py` | Tạo, sửa, xóa phiếu nháp; lập phiếu từ đơn mua hàng; lập phiếu nhập bên mua; lập phiếu nhận hàng đi đường |
| | `rules.py` | 27 luật kiểm của mục 7 thiết kế, mỗi luật một hàm, trả *chặn* hoặc *cảnh báo* kèm câu báo |
| | `report_service.py` | Truy vấn của các báo cáo KB01 đến KB08, KB12 đến KB14 |
| | `period_service.py` | Chốt và mở lại sổ tháng |
| | `print_service.py` | Dựng dữ liệu cho trang in, chọn mẫu, che giá |
| | `print_signature_cells.py` | Ô ký của bản in: người lập, người bấm xác nhận / nhận hàng, người duyệt theo vai trong phiên duyệt mới nhất (chỉ đọc) |
| | `product_guard.py` | Luật 20: chặn đổi đơn vị, cờ quản tồn của mã đã có dòng sổ (gắn vào sự kiện lưu của bảng sản phẩm) |
| | `scope_guard.py` | Cổng phạm vi của một phiếu (`is_doc_in_scope`): dùng chung cho đường API và chuông, gồm luật người chỉ có phạm vi *Của mình* phải đúng công ty của mình |
| | `notify_service.py` | Chuông và Web Push của phiếu kho: chờ xác nhận (người lập không tự xác nhận được theo đúng điều kiện nút Xác nhận, báo người có ô Duyệt `stock_doc` phạm vi Phòng ban / Công ty / Tất cả, không phải quản trị, phạm vi phủ phiếu; không ai thì báo quản trị hệ thống; một lần lúc lập hoặc sao chép), đã xác nhận (báo người lập), đã hủy (báo người lập và người xác nhận phiếu gốc). Gọi sau khi phiếu đã commit; lỗi chỉ ghi log. Nội dung không có giá |
| | `controller.py`, `report_controller.py` | Đường API. `report_controller.py` có sẵn danh sách loại nhập xuất và tồn kho hiện tại (KB01, màn M4) từ 11/12/2026; các báo cáo khác ở L7 |
| `backend/app/core/` | `stock_codes.py` | Các bộ mã của Kho, đăng ký vào danh mục bộ mã |
| | `product_codes.py` | Chỉ bộ mã tình trạng hàng `StockCondition`; tệp này phần Sản phẩm (duoc-CR-809) thêm năm bộ mã của mình vào sau |
| `backend/app/modules/product/` | Sửa `model.py` | Thêm lớp `ProductBrand` đúng cột của kế hoạch duoc-CR-809, thêm `default_company_id` |
| `backend/app/modules/catalog/` | Sửa `model.py`, `schema.py`, `controller.py` | 10 cột mới của danh mục kho |
| | `reason_seed.py` | 38 loại nhập xuất nạp sẵn và hàm `ensure_stock_reasons` (chỉ chèn thêm); hai bản seed gọi mỗi lần khởi động |
| | `references.py` | Khai các bảng kho mới vào sổ chặn xóa của kho, công ty, đơn vị tính |
| | `product_fill.py` | Bù danh mục sản phẩm trước khi nạp tồn: điền đơn vị cho mã đang trống, khai mã còn thiếu |
| `backend/app/modules/catalog/` | `warehouse_rules.py` | Luật danh mục kho: kho tổng, vòng lặp, cờ sổ mới, ngưng dùng; hàm lấy mọi kho con; hàm *kho chọn được khi mua hàng* |
| `backend/migrations/versions/` | `stock810_kho_san_xuat_dot_1.py` | Tạo bảng, thêm cột; chạy lại được (kiểm tồn tại trước khi tạo). Không nạp dữ liệu |
| `backend/scripts/` | `fill_stock_item_master.py` | Đọc tệp sổ vật tư của phòng, bù đơn vị và mã thiếu vào danh mục sản phẩm; mặc định chạy thử |
| | `import_stock_opening.py` | Đọc sheet DATA MỚI và TỒN KHO của tệp sổ vật tư bao bì, bù danh mục kho (`--prepare`), tạo phiếu nháp *Nhập tồn ban đầu*; mặc định chạy thử. Lõi ở `modules/stock/opening_import.py` (**có từ 11/12/2026**; mẫu B của tệp 07 đọc thêm khi phòng gửi tệp theo mẫu) |
| | `check_stock_balance.py` | So bảng tồn với tổng của sổ kho |
| `frontend-v2/src/modules/inventory/` | `pages/`, `components/`, `api/`, `hooks/`, `types/` cho các màn M1 đến M11 và trang in | Phân hệ Kho sẵn có, thêm nhóm *Kho sản xuất* |
| `test/backend/` | `test_kho_*.py` | Bài kiểm (mục 7) |

## 2. Các hàm chính của máy chủ

| Hàm | Ở tệp | Vào | Ra | Ghi chú |
|---|---|---|---|---|
| `post_stock_doc` | `posting_service.py` | id phiếu nháp, người làm, cờ *đã đọc cảnh báo* | Phiếu đã xác nhận, hoặc danh sách lỗi chặn và cảnh báo | Đúng bảy bước ở mục 6.1 của thiết kế. Không có đường nào khác ghi sổ |
| `preview_stock_doc` | `posting_service.py` | id phiếu nháp | Tồn trước, tồn sau từng dòng; lỗi chặn; cảnh báo | Chạy cùng phép tính với hàm trên nhưng không ghi gì |
| `cancel_stock_doc` | `posting_service.py` | id phiếu đã xác nhận, lý do, ngày | Phiếu hủy đã xác nhận | Mục 6.4 |
| `compute_line_amount` | `posting_service.py` | Dòng tồn hiện có, dòng phiếu | Số tiền của dòng sổ | Mọi trường hợp của mục 6.2; tính bằng số thập phân |
| `check_doc_rules` | `rules.py` | Phiếu | Danh sách (luật, mức, câu báo) | Dùng chung cho xem trước và xác nhận |
| `build_receipt_from_purchase_order` | `doc_service.py` | id đơn mua hàng, các lần giao được chọn, thương hiệu | Phiếu nhập nháp | Giá = đơn giá dòng đơn nhân tỷ giá |
| `build_internal_receipt` | `doc_service.py` | id phiếu xuất bán nội bộ | Phiếu nhập mua nội bộ nháp | Số lượng, giá lấy từ phiếu xuất |
| `build_transit_receipt` | `doc_service.py` | id phiếu gửi vào kho trung chuyển | Phiếu chuyển nháp sang kho sẽ tới | Điền phần chưa nhận |
| `get_stock_as_of` | `report_service.py` | Dòng tồn, ngày | Số tồn tại ngày đó | Cộng sổ theo ngày của phiếu |
| `get_available_stock` | `report_service.py` | Công ty, kho, mã, thương hiệu | Tồn dùng được | Đợt 2 trừ thêm phần đang giữ; nơi khác gọi hàm này, không tự tính |
| `resolve_stock_unit` | `doc_service.py` | Mã | Đơn vị tồn | Trước khi phần Sản phẩm xong P1: tra danh mục đơn vị theo cột chữ đơn vị của mã. Sau P1: đọc cột đơn vị tồn. **Chỉ sửa một hàm này** |
| `close_period`, `reopen_period` | `period_service.py` | Kho, tháng | | Luật *lần lượt* ở mục 4.8 |
| `next_doc_no` | `posting_service.py` | Công ty, loại phiếu, năm | Số chính thức | Khóa dòng đếm rồi tăng |
| `post_auto_docs` | `posting_service.py` | Chứng từ gốc, danh sách phiếu cần sinh, người thao tác | Số các phiếu đã sinh, hoặc danh sách thiếu hàng | Cho phần đơn gia công gọi (đợt 2): lập, kiểm, xác nhận phiếu `is_auto` **trong giao dịch của bên gọi**; không tự commit. Viết sẵn ở đợt 1 cùng hàm xác nhận, có bài kiểm, chưa nơi nào gọi |

## 3. Đường API

Mọi đường trả phong bì chung của ERP; có câu mô tả tiếng Việt để hiện ở trang tài liệu API của dev.

| Phương thức, đường | Việc | Quyền |
|---|---|---|
| `GET /api/stock/docs` | Danh sách phiếu (M1) | `stock_doc.read` |
| `GET /api/stock/docs/{id}` | Một phiếu, kèm dòng, dòng sổ, phiếu hủy | `stock_doc.read` |
| `POST /api/stock/docs` | Tạo phiếu nháp | `stock_doc.create` |
| `PATCH /api/stock/docs/{id}` | Sửa phiếu nháp; phiếu đã xác nhận chỉ nhận các ô được phép | `stock_doc.write` |
| `DELETE /api/stock/docs/{id}` | Xóa phiếu nháp | `stock_doc.delete` |
| `POST /api/stock/docs/{id}/preview` | Xem trước tồn trước, tồn sau, lỗi, cảnh báo | `stock_doc.read` |
| `POST /api/stock/docs/{id}/confirm` | Xác nhận phiếu | `stock_doc.approve` |
| `POST /api/stock/docs/{id}/cancel` | Hủy phiếu (lập phiếu hủy) | `stock_doc.cancel` |
| `POST /api/stock/docs/{id}/count-lines` | Lấy tồn sổ của kho vào phiếu điều chỉnh nháp (kiểm kê bản nhẹ, mục 9) | `stock_doc.write` và `stock.read` |
| `GET /api/stock/docs/{id}/print` | Dữ liệu trang in | `stock_doc.print` |
| `GET /api/stock/purchase-orders/{id}/deliveries` | Các lần giao đã nhận, chưa nhập kho đủ (M3) | `stock_doc.create` |
| `POST /api/stock/docs/from-purchase-order` | Lập phiếu nhập nháp từ đơn mua hàng | `stock_doc.create` |
| `POST /api/stock/docs/{id}/internal-receipt` | Lập phiếu nhập bên mua | `stock_doc.create` |
| `POST /api/stock/docs/{id}/transit-receipt` | Lập phiếu nhận hàng đi đường | `stock_doc.create` |
| `GET /api/stock/balances` (+ `/export`) | Tồn kho hiện tại, KB01 | `stock.read` (xuất: `stock.export`) |
| `GET /api/stock/ledger` (+ `/export`) | Sổ giao dịch, KB02 | `stock.read` |
| `GET /api/stock/reports/{mã}` (+ `/export`) | KB03, KB05 đến KB08, KB12 đến KB14 | `stock.read` |
| `GET, POST, PATCH /api/stock/reasons` | Loại nhập xuất | Xem: `stock.read`; sửa: `stock.write` |
| `GET, POST, PATCH, DELETE /api/stock/levels` (+ nhập Excel) | Mức tồn tối thiểu | Xem: `stock.read`; sửa: `stock.write` |
| `GET, POST, PATCH /api/stock/lots` | Lô | Xem: `stock.read`; sửa: `stock.write` |
| `GET /api/stock/periods` | Lưới kho × tháng | `stock.read` |
| `POST /api/stock/periods/close`, `/reopen` | Chốt, mở lại sổ tháng | `stock.approve` |
| `GET, POST, PATCH /api/warehouses` (sẵn có) | Danh mục kho, thêm cột | Như hiện nay |

Cột tiền chỉ có trong kết quả khi người gọi có `stock_value.read`. Lấy một phiếu theo id phải đi qua hàm lấy có phạm vi, không lấy
thẳng theo id.

## 4. Quyền và vai trò mẫu

Bốn khóa quyền mới ở đợt 1 (đối chiếu, kiểm kê thêm khóa thứ năm ở đợt 3):

| Khóa | Hành động dùng | Phạm vi dữ liệu |
|---|---|---|
| `stock_doc` Phiếu kho | xem, tạo, sửa, xóa, **duyệt** (= xác nhận), **hủy**, in, xuất | Công ty; người lập |
| `stock` Tồn và sổ kho | xem, xuất, **sửa** (= danh mục loại nhập xuất, mức tối thiểu, lô), **duyệt** (= chốt và mở lại sổ tháng) | Công ty |
| `stock_value` Giá trị kho | xem | Công ty |
| `warehouse` Danh mục kho (sẵn có) | Như hiện nay | Mở cho mọi người |

Vai trò mẫu (nạp ở local và dev; prod tick tay theo luật seed của repo):

| Vai trò | `stock_doc` | `stock` | `stock_value` |
|---|---|---|---|
| Điều phối kho | xem, tạo, sửa, xóa, in, xuất | xem, xuất, sửa | |
| Quản lý sản xuất | Như trên, thêm duyệt, hủy | xem, xuất, sửa, duyệt | xem |
| Kế toán kho | xem, in, xuất | xem, xuất | xem |
| Xem tồn (Kinh doanh, Thu mua) | | xem | |

Luật 21 (người xác nhận khác người lập ở phiếu điều chỉnh, xuất hủy, hủy phiếu, mở lại tháng) bật bằng một ô cấu hình hệ thống,
mặc định bật.

## 5. Những chỗ phải khai thêm ở phần dùng chung

Thiếu một chỗ là bài kiểm canh của repo đỏ. Làm theo quy trình thêm khóa quyền của repo.

| Việc | Chỗ |
|---|---|
| Ba khóa quyền mới: danh sách khóa, nhãn, nhóm | `core/permissions.py` |
| Phạm vi dữ liệu của ba khóa | `core/scoping.py` |
| Nối khóa quyền với model | `core/entity_models.py` |
| Vai trò mẫu | `app/seed.py` |
| Danh mục hành động (xác nhận, hủy, chốt sổ tháng, mở lại) | `core/action_catalog.py` |
| Kiểu và nhóm quyền ở giao diện v2 | `permission-types.ts`, `permission-groups.ts` |
| Model mới cho migration | `core/all_models.py` |
| Bộ mã và bản TypeScript | `core/stock_codes.py`, `core/product_codes.py`, `core/code_sets.py`, chạy `scripts/gen_status_ts.py` |
| Tệp đính kèm loại `stock_doc` (đầu phiếu) và `stock_doc_line` (từng dòng) (**xong 12/12/2026**) | `core/file_registry.py`, `core/attachment_scope.py`; xóa phiếu nháp gỡ tệp ở `doc_service.delete_doc` |
| Bình luận trên phiếu kho (**xong 12/12/2026**) | `core/comment_registry.py` |
| Trang in | `frontend-v2/src/app/router/print-route-access.ts` |
| Menu và đường dẫn của nhóm Kho sản xuất | `frontend-v2/src/app/router/module-registry.ts` và tệp đường dẫn của phân hệ Kho |
| Mười cột mới của kho | Ba schema, danh sách cột lọc và cột CSV của kho; sổ đăng ký xuất tệp; đường nhập danh mục kho; cấu hình màn kho ở giao diện v2 |
| Bộ đếm tham chiếu khi xóa kho, đơn vị, phân loại, công ty, sản phẩm, nhà cung cấp | `catalog/references.py`, `company/references.py`, `product/service.py`, `supplier/service.py` |
| Gộp công ty trùng | `company/merge_service.py` (danh sách bảng và cách cộng dồn bảng tồn) |
| Ô chọn kho của yêu cầu mua hàng, đơn mua hàng, công cụ trợ lý AI ẩn kho trung chuyển và kho tổng | `purchase_request/warehouse_ref.py`, công cụ sửa đơn của trợ lý |
| Tổng giá trị tồn của sổ cũ loại kho đã bật sổ mới | `dashboard/controller.py`, `report/controller.py` |
| Màn tồn của Thu mua ghi chú *xem ở sổ kho sản xuất* | `inventory/controller.py`, màn tồn cũ ở giao diện v2 |
| Tài liệu bắt buộc của phân hệ | `doc/erp/kho/chuc-nang/01`, `02`; `tai-lieu-ky-thuat/api.md` dựng lại bằng script |

## 6. Thứ tự lập trình

Mỗi bước một CR, một commit, gộp khi bài kiểm của bước đó xanh.

| Bước | Nội dung | Xong khi (tình huống nghiệm thu) |
|---|---|---|
| L1 (**xong 11/12/2026**, trừ màn danh mục kho) | Bộ mã; model; migration (9 bảng, bảng thương hiệu, 10 cột của kho, nạp loại nhập xuất); danh mục kho có cây kho tổng; script điền đơn vị cho mã đang trống và khai mã còn thiếu ([07 mục 7](07-du-lieu-ban-dau-va-trien-khai.md)) | NT-01 đến NT-09, NT-90, NT-91 |
| L2 (**xong 11/12/2026**) | Phiếu nháp: tạo, sửa, xóa, danh sách; quyền và phạm vi | NT-10, NT-80, NT-82 |
| L3 (**xong 11/12/2026**, xem ghi chú dưới bảng) | **Hàm xác nhận phiếu**, xem trước, 27 luật, số phiếu chính thức; phiếu nhập và xuất | NT-11, NT-13 đến NT-24, NT-40 đến NT-57, NT-92 đến NT-96, NT-101, NT-102, NT-106 |
| L4 | Phiếu chuyển, kho trung chuyển theo chuyến, phiếu điều chỉnh, phiếu hủy | NT-25 đến NT-39, NT-97 đến NT-100, NT-105 |
| L5 | Lập phiếu từ đơn mua hàng; cặp phiếu bán nội bộ | NT-12, NT-77, NT-78, NT-103, NT-104 |
| L6 | Lô, chốt sổ tháng, mức tối thiểu | NT-58 đến NT-66 |
| L7 (**phần máy chủ xong 11/12/2026**; KB04 thuộc L6, giao diện ở L10) | Báo cáo KB01 đến KB08, KB12 đến KB14; che giá | NT-67 đến NT-79, NT-81, NT-107 đến NT-109 |
| L8 | Trang in năm mẫu | NT-110 đến NT-112 |
| L9 | Các chỗ sống cạnh sổ cũ; nhật ký; script tồn ban đầu và script so bảng tồn với sổ | NT-18, NT-83 đến NT-85 |
| L10 | Giao diện M1 đến M11 (làm song song từ L2, mỗi màn theo sau đường API của nó) | Thử tay theo kế hoạch |
| L11 | Bài kiểm nhiều người cùng lúc trên MySQL | NT-86 đến NT-89 |

Ghi chú bước L3: hàm xác nhận phiếu, xem trước, hủy phiếu (mục 6.4), số chính thức, luật 2 đến 5, 7 đến 14, 18, 19, 21, 24 đến
26 đã có; hủy phiếu và phiếu chuyển, điều chỉnh làm luôn ở bước này vì dùng chung hàm. Chưa có, thêm ở bước của nó: luật 6 nửa
*mã theo lô phải có lô* và luật 20, 27 (chờ cột của phần Sản phẩm), luật 15 đến 17 (K2), luật 22 (L5), luật 23 (L4). Đã chạy chuỗi
ví dụ số mục 6.3 trên MySQL ở máy lập trình: đạt. Bẫy đã gặp: MySQL không nhận `LOCK IN SHARE MODE OF <bảng>` (SQLAlchemy sinh
khi khóa đọc có `of=`), SQLite của bộ kiểm không bắt được; khóa đọc không dùng `of=`.

**Lượt rà độc lập 11/12/2026** (hai agent không biết kết luận của người viết; biên bản ở sổ nhật ký, mục bao-CR-810): 3 lỗi chặn,
khoảng 15 lỗi nên sửa, đã sửa hết trừ các điểm ghi dưới; bài kiểm phá của người rà nằm ở `test_kho_ra_soat_tinh_tien.py`,
`test_kho_ra_soat_tich_hop.py`. Còn lại, chuyển sang bước sau:

- Luật 4 nửa *mã phải có quản tồn* và luật 5 nửa *đơn vị số nguyên không có số lẻ*: chờ cột `is_stock_item`, `must_be_whole` của
  phần Sản phẩm. Luật 26 nửa *xuất hủy chưa đính kèm biên bản*: tệp đính kèm loại `stock_doc` đã có (12/12/2026), còn nối luật vào hàm xác nhận.
- Ô chọn kho của yêu cầu mua hàng, đơn mua hàng, công cụ trợ lý AI chưa ẩn kho tổng, kho trung chuyển (NT-06): hàm
  `is_purchasing_warehouse` đã có, nối ở L9. Gộp công ty trùng hiện dừng an toàn khi đụng bảng tồn, cộng dồn ở L9.
- Hủy phiếu có vài lệnh đọc thường trước khi khóa dòng tồn (lấy số tạm, đọc dòng phiếu gốc). Các lệnh đọc quyết định số
  (dòng tồn, sổ kho theo ngày) đều là đọc có khóa nên thấy số mới nhất; chỉ luật tháng đã chốt đọc theo ảnh chụp. Kiểm lại ở
  bài kiểm nhiều người cùng lúc (L11).

**Đo tốc độ ngày 11/12/2026** (MySQL ở máy lập trình, khối lượng cỡ ba năm: 5.000 phiếu, 15.000 dòng sổ, 12.766 dòng tồn, mười kho;
số giữa của năm lần, gồm cả phân quyền và dựng dữ liệu trả về). Script đo ở ngoài repo, tự dọn dữ liệu thử.

| Đường API | Thời gian |
|---|---|
| Danh sách phiếu (trang đầu; lọc kho + ngày + loại; tìm số hóa đơn; trang 100) | 41 đến 49 ms |
| Một phiếu | 35 ms |
| Tồn kho (trang đầu; kho tổng gộp mười kho con; tìm tên hàng) | 47 đến 57 ms |
| Loại nhập xuất, danh mục kho | 30 ms |
| Tạo phiếu nháp 9 dòng | 128 ms |
| Kiểm tồn (xem trước) phiếu ghi lùi 30 ngày trên sổ ba năm | 59 ms |
| Xác nhận phiếu 9 dòng | 170 đến 200 ms (88 câu SQL) |

Bẫy đã gặp khi đo: bộ ghi lịch sử thay đổi chép mọi cột của sổ kho và bảng tồn, mỗi lần xác nhận phiếu 9 dòng ghi 67 dòng lịch sử
(162 câu SQL). Ba bảng do máy ghi (`tab_stock_ledger`, `tab_stock_balance`, `tab_stock_doc_seq`) đã khai vào `NO_LOG_TABLES` của
`core/logging_policy.py`; phiếu và dòng phiếu vẫn ghi lịch sử. Đo trong một giao dịch mở rồi lùi lại thì xác nhận phiếu treo 50 giây
(bộ ghi lịch sử chạy trên kết nối riêng chờ dòng nhật ký chưa commit): đó là lỗi của cách đo, đo lại với commit thật thì hết.
Gói mã màn lớn nhất (một phiếu) 37 kB, nén 10 kB. Báo cáo KB02 trở đi (M5, M6) đo cùng khối lượng này khi làm ở L7.

**Báo cáo bước L7** (11/12/2026): chín báo cáo KB02, KB03, KB05 đến KB08, KB12 đến KB14 ở `report_service.py`, mỗi báo cáo là một
khai báo gồm ô lọc, cột và hàm dựng; ba đường API chung `/api/stock/reports...`. Chạy trên dữ liệu tồn ban đầu ở máy lập trình: cả
chín trả về 30 đến 57 ms, tệp xuất mở được. KB12 chỉ xét lần giao nhận từ ngày phiếu tồn ban đầu đã xác nhận của kho (hàng nhận
trước đó đã nằm trong tồn ban đầu); kho chưa có phiếu tồn ban đầu thì chưa xét. Bẫy: ngày nhận của lần giao (`received_date`) là
chuỗi `YYYY-MM-DD` chứ không phải cột ngày, so bằng chuỗi ISO. Báo cáo cần dữ liệu của bước sau: KB04 (chốt sổ, L6), KB09 đến KB11
(giữ hàng, hao hụt theo chính sách, đối chiếu kiểm kê) làm sau.

**Đổi khuôn số phiếu (11/12/2026, chủ dự án chốt cho gọn):** số phiếu là tiền tố loại phiếu + id năm chữ số (`PN00031`,
`PX00032`), cấp lúc tạo bằng `doc_service.assign_doc_code`, lúc xác nhận chép sang `doc_no`. Bỏ số tạm theo tháng và dãy số chính
thức liên tục theo công ty, loại phiếu, năm; bảng `tab_stock_doc_seq` để lại, không dùng. Hệ quả: số giữa các loại phiếu không liên
tục (PN00031 rồi PX00032), phiếu nháp bị xóa để lại chỗ trống. Phiếu đã có ở máy lập trình đã đổi số bằng script ngoài repo.

## 7. Bài kiểm

| Tệp | Kiểm gì | Chạy trên |
|---|---|---|
| `test/backend/test_kho_danh_muc.py` | Nhóm A, B | SQLite |
| `test/backend/test_kho_bao_cao.py` | Chín báo cáo L7: số tính tay, ô lọc bắt buộc, che giá theo công ty, phạm vi, xếp, xuất Excel | SQLite |
| `test/backend/test_kho_gia_va_ton_am.py` | Chuỗi ví dụ số mục 6.3, chi phí kèm lần nhập, ghi lùi, số chính thức | SQLite |
| `test/backend/test_kho_phieu_nhap_xuat.py` | Luật chặn và cảnh báo, phiếu nhập, xuất, điều chỉnh, hủy, ba đường API xác nhận | SQLite |
| `test/backend/kho_factory.py` | Khung dựng dữ liệu dùng chung của các bài kiểm Kho | |
| `test/backend/test_kho_phieu_nhap.py` | Phiếu nháp, quyền từng hành động, phạm vi theo công ty và người lập (NT-10, NT-80, NT-82) | SQLite |
| `test/backend/test_kho_phieu_nhap_xuat.py` | Nhóm C, D | SQLite |
| `test/backend/test_kho_phieu_chuyen_dieu_chinh_huy.py` | Nhóm E, F | SQLite |
| `test/backend/test_kho_gia_va_ton_am.py` | Nhóm G, đúng các số ở mục 6.3 của thiết kế | SQLite |
| `test/backend/test_kho_lo_chot_so_muc_ton.py` | Nhóm H | SQLite |
| `test/backend/test_kho_so_phieu_noi_bo.py` | Nhóm I | SQLite |
| `test/backend/test_kho_bao_cao.py` | Nhóm K | SQLite |
| `test/backend/test_kho_in_va_quyen.py` | Nhóm L, M, N | SQLite |
| `test/backend/test_kho_kiem_ke_nhe.py` | Nhóm Q: kiểm kê bản nhẹ (mục 9) | SQLite |
| `test/backend/test_kho_thong_bao.py` | Chuông phiếu kho: đúng người nhận, không báo chính mình, khác công ty không nhận, quản trị chỉ nhận khi không có người duyệt thường, tài khoản khóa / nhân sự nghỉ / mất quyền đọc không nhận, hủy báo đúng người, chuông lỗi không lùi phiếu | SQLite |
| `backend/scripts/thu_kho_dong_thoi.py` | Nhóm P | MySQL dev (SQLite bỏ qua khóa dòng) |
| `frontend-v2/src/modules/inventory/**/*.test.tsx` | Màn: nút hiện đúng theo trạng thái và quyền; ô tồn sau tô đỏ khi vượt | Vitest |

Bộ kiểm SQLite **không lùi được savepoint đã nhả**: mã của Kho không dùng `begin_nested`; cần lùi thì lùi cả giao dịch.
Bài kiểm của Kho dùng fixture bật khóa ngoài của SQLite. Tên bài kiểm ghi kèm mã tình huống (`test_nt47_xuat_802`), để soát đủ 122.

## 8. Khi gặp điểm tài liệu chưa nói

Để không phải dừng hỏi ở mỗi bước:

| Loại điểm | Cách làm |
|---|---|
| Chi tiết màn, tên ô, câu chữ, thứ tự cột, cách bố trí | Người lập trình **tự quyết** theo màn tương tự của Thu mua; ghi một dòng vào mục *điểm tự quyết khi lập trình* cuối tệp 05 |
| Trường hợp biên của một luật mà tài liệu chưa nêu | Chọn cách **an toàn cho số liệu** (chặn hoặc cảnh báo, không tự sửa số); ghi vào mục 16 của tệp 01 và thêm một tình huống vào tệp 03 |
| Thêm cột chỉ để hiện hoặc để in, không nằm trong dòng tồn, không tham gia tính tiền | Tự thêm, ghi vào tệp 01 |
| **Phải hỏi chủ dự án**: đổi các thông tin tách dòng tồn; đổi cách tính tiền ở mục 6.2; đổi điều đã chốt ở mục 13 của tệp 01; đụng dữ liệu hoặc hành vi của Thu mua đang chạy; mọi việc trên prod | Dừng, hỏi một lần kèm phương án và đề xuất |

## 9. Kiểm kê bản nhẹ trên phiếu điều chỉnh

Chủ dự án duyệt 12/12/2026 (bao-CR-810). Cuối tháng phòng đếm kho; trước đây phiếu điều chỉnh bắt gõ **số chênh**, người đếm phải
tự trừ tay. Bản nhẹ làm giống *Stock Reconciliation* của ERPNext (A7, E6 ở `../nghien-cuu/tham-khao-erpnext-odoo-chuc-nang-phu.md`),
**không thêm bảng**: phiếu kiểm kê đủ (bảng `tab_stock_recon`) vẫn ở đợt 3.

**Dữ liệu.** Hai cột mới của `tab_stock_doc_line` (migration `stock813_kiem_ke_nhe.py`), chỉ dùng ở phiếu điều chỉnh:

| Cột | Nghĩa |
|---|---|
| `book_qty` DECIMAL(18,3) NULL | **Tồn sổ** của dòng tồn tại ngày của phiếu. Khác `NULL` nghĩa là dòng này là **dòng đếm**. Máy tính lại mỗi lần lưu nháp và chốt lúc xác nhận; phiếu đã xác nhận giữ đúng số đã dùng |
| `counted_qty` DECIMAL(18,3) NULL | **Số đếm**. `NULL` là chưa đếm (chặn xác nhận); 0 là đếm được không cái nào |

Dòng đếm có `qty = counted_qty - book_qty`; dòng gõ chênh tay kiểu cũ để trống cả hai cột và chạy như cũ. Chọn **lưu** `book_qty`
thay vì tính lúc đọc phiếu: một cột vừa đánh dấu dòng đếm (dòng vừa lấy từ sổ chưa có số đếm vẫn phải nhận ra được), vừa giữ số
sổ đã dùng của phiếu đã xác nhận (tính lại lúc đọc thì sai sau khi có phiếu ghi lùi).

**Tồn sổ tại ngày D** của một dòng tồn = tồn hiện tại trừ tổng `qty` các dòng sổ của dòng tồn đó có **ngày của phiếu sau D**
(tồn cuối ngày D; dòng sổ cùng ngày D tính vào sổ). Phần trừ đọc bằng **một** truy vấn `count_service.sum_ledger_after` (theo
công ty, kho, `product_id IN` các mã cần, ngày sau D) chứ không một truy vấn mỗi dòng. `count_service.get_book_qty` (hai truy
vấn, không khóa) dùng cho lấy tồn (cả kho) và lưu nháp (chỉ các mã của dòng đếm); lúc xác nhận `posting_service._count_diffs`
gọi cùng hàm đó với khóa đọc.

**Luồng.**

1. Phiếu điều chỉnh nháp **đã lưu** có nút *Lấy tồn sổ của kho* (`POST /api/stock/docs/{id}/count-lines`, `count_service.fill_count_lines`):
   mỗi dòng tồn của công ty + kho của phiếu có tồn sổ ngày của phiếu lớn hơn 0 thêm một dòng đếm (mã, thương hiệu, tình trạng, lô,
   chủ hàng; số đếm trống), xếp theo mã. Dòng tồn đã có dòng trên phiếu (dòng đếm hay dòng gõ tay) thì bỏ qua, nên bấm hai lần
   không thêm trùng. Vượt trần 2.000 dòng của phiếu thì chặn. Quyền `stock_doc.write` trong phạm vi cộng `stock.read` (đường này
   đọc tồn của cả kho; thiếu thì 403, giao diện ẩn nút); phiếu không phải điều chỉnh,
   không còn nháp, phiếu sinh ngầm: 400. Kết quả chỉ có số lượng, giá vẫn che như mọi phiếu điều chỉnh.
2. Người dùng gõ số đếm từng dòng. Mỗi lần lưu (`doc_service.create_doc` / `update_doc`, kể cả chỉ đổi ngày, kho, công ty),
   `count_service.refresh_count_lines` tính lại tồn sổ và chênh của mọi dòng đếm. Dòng mới gửi `counted_qty` là dòng đếm; gửi
   `is_count_line: false` là đổi về dòng gõ tay; dòng đang có không gửi cờ thì giữ loại cũ. Số đếm âm bị chặn ở dữ liệu vào (422).
   Số đếm, cờ dòng đếm trên phiếu loại khác: 400. Dòng đếm không mang số tiền người lập gõ.
3. **Xác nhận** (`_post_once`): sau khi khóa các dòng tồn (thêm cả khóa của dòng đếm), tính lại tồn sổ và chênh **dưới khóa** rồi
   ghi vào dòng phiếu, rồi mới dựng các lần đổi tồn. Giữa lúc lưu nháp và lúc xác nhận có phiếu khác ghi vào thì chênh theo sổ lúc
   xác nhận (sổ 100, lưu đếm 95 là chênh -5; người khác xuất 20; xác nhận ra chênh +15, tồn sau đúng 95). Phiếu bị chặn thì giao
   dịch lùi, dòng phiếu giữ số của lần lưu.
   **Luật 31 (cảnh báo):** tồn sổ tính lại khác tồn sổ đã lưu, tức có phát sinh tới ngày D (cùng ngày hoặc ghi lùi) được ghi
   **sau lần lưu gần nhất** của phiếu đếm. Số đếm hút cả phát sinh đó vào chênh: đúng nếu người đếm đếm sau phát sinh, sai nếu
   đếm trước (xuất 20 sau khi đã đếm 95 thì hàng thật còn 75). Máy không biết người đếm lúc nào nên cảnh báo, nêu số dòng, mã,
   **tồn sổ lúc lưu và tồn sổ nay, chênh sẽ ghi và chênh lúc lưu** (*tồn sổ lúc lưu 100, nay 80; xác nhận sẽ ghi chênh +15 (lúc
   lưu -5)*), gợi ý lưu lại phiếu để lấy lại tồn sổ rồi soát số đếm; bấm đã đọc thì xác nhận theo sổ mới. Nêu số vì người xác
   nhận luôn khác người đếm (luật 21) và màn còn ghi số của lần lưu: chạy thử demo 21/12 (N19) câu báo chung làm chênh -2 thành
   +298 mà người xác nhận không thấy. Giữ cách tính lại thay vì chặn: phiếu ghi trễ (hàng đã xuất trước lúc đếm, nhập máy sau)
   thì tính lại mới đúng. Lưu lại phiếu thì tồn sổ đã lưu
   khớp sổ và cảnh báo hết. So sánh bằng **số** chứ không bằng giờ ghi (`posted_at` theo giờ máy ứng dụng, `updated_at` theo giờ
   máy cơ sở dữ liệu và bị đổi ngay lúc giành phiếu), nên phát sinh vào ra bù trừ nhau bằng 0 thì không cảnh báo, vì kết quả
   đúng dù đếm trước hay sau. Xem trước cũng hiện cảnh báo này.
4. Dòng đếm chênh 0 không sinh lần đổi tồn, không sinh dòng sổ, không chặn phiếu; thành tiền ghi 0. Xem trước tính chênh trong
   bộ nhớ theo sổ mới nhất, không ghi gì.
5. **Luật mới**: 29 *dòng đếm chưa nhập số đếm* (chặn, câu báo ghi số dòng và mã); 30 *một dòng tồn có dòng đếm thì không có thêm
   dòng nào khác cùng dòng tồn* (chặn: hai dòng cùng tính chênh theo một tồn sổ là cộng trừ hai lần); 31 *tồn sổ đổi sau lần lưu*
   (cảnh báo, bước 3). Tháng đã chốt sổ thì luật 8 chặn như mọi phiếu, dòng phiếu giữ số của lần lưu. Luật 7 (tồn không âm) và
   luật 19 (ghi lùi: số dư mỗi ngày sau ngày của phiếu không âm, cảnh báo ghi lùi) giữ nguyên, áp lên số chênh đã tính.
6. **Giá trị của phần tăng** khi đếm dư: đúng cách dòng điều chỉnh tăng đang tính ở `_simulate`: có đơn giá trên dòng thì theo
   đơn giá; không có thì theo giá bình quân hiện có của dòng tồn; dòng tồn chưa từng có hàng thì giá trị 0 kèm cảnh báo luật 13.
   Phần giảm theo giá bình quân hiện có như mọi dòng xuất.
7. Phiếu hủy của phiếu kiểm kê là phiếu hủy thường (dòng hủy không mang `book_qty`); sao chép phiếu giữ dòng đếm nhưng **để
   trống số đếm** (số đếm là của lần đếm cũ), tồn sổ tính lại theo ngày của phiếu mới.

**Giao diện** (`stock-doc-detail-page.tsx`, `stock-doc-line-fields.tsx`): phiếu có dòng đếm thì bảng dòng thêm cột *Tồn sổ*, *Số
đếm*; cột *Số chênh* của dòng đếm do máy tính, không gõ được. Ô số đếm phân biệt ô trống (chưa đếm) với 0, ghi ngay khi gõ (không
đợi rời ô, nên bấm Lưu ngay hay ô bị gỡ đều không mất số), Enter không gửi biểu mẫu. Dòng thêm tay trên phiếu đang kiểm kê (hàng
có mà sổ không có) cũng là dòng đếm. Công tắc **Ẩn tồn sổ** (đếm mù, E6) giấu cột tồn sổ, số chênh của dòng đếm, tồn trước, tồn
sau ở bảng và hộp chi tiết dòng; chỉ là cách bày trên màn, máy chủ vẫn trả đủ, câu báo lỗi chặn khi xác nhận vẫn có thể nêu số
tồn. **Trang in phiếu đếm** (mẫu in giấu tồn sổ để người đếm ghi tay) làm cùng bước L8.

**Chưa làm, để đợt 3:** phiếu kiểm kê riêng theo đợt, chia người đếm, đếm bằng điện thoại (E3), chốt số đếm nhiều lần.

## 10. Thủ kho nhận hàng theo ĐMH, đồng bộ hai chiều

Phần máy chủ của [chức năng 03](../chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md) (bao-CR-810, 12/12/2026). Bảng, cột ở mục 4.14 tệp
01 (migration `stock814_thu_kho_nhan_hang.py`); hợp đồng đường API ở `doc/erp/nhan-hang/tai-lieu-ky-thuat/api.md` (màn thủ kho) và
`api.md` của Kho (ô chọn *Theo ĐMH*, gán thủ kho).

| Tệp | Việc |
|---|---|
| `app/core/stock_codes.py` | Thêm sáu bộ mã: `DeliverySource`, `PoSyncMode`, `ReceiptDeltaDirection`, `ReceiptDeltaCause`, `ReceiptDeltaState`, `ReceiptState` (máy tính, không lưu) |
| `catalog/model.py`, `schema.py` | Cột `is_defect`, `alias` của kho; lớp `WarehouseKeeper` |
| `catalog/warehouse_rules.py` | `get_keeper_scopes`, `get_keeper_warehouse_ids` (kho được gán, kho con, kho lỗi cùng kho tổng; lọc công ty), `before_delete_warehouse` |
| `catalog/keeper_controller.py` | Ba đường gán thủ kho dưới `/api/warehouses/{id}/keepers` (quyền `role.read` / `role.write`); `GET /api/warehouses/mine` kho của thủ kho cho ô chọn phiếu kho (`stock_doc.read`, router này đăng ký trước danh mục kho chung) |
| `goods_receipt/receiving_service.py` | Ai thấy đơn nào (kho được giao HỢP phạm vi `goods_receipt`), danh sách, ô lọc, ghi lần nhận bốn bước (khóa đơn, lập phiếu nháp mã 2, xác nhận, đồng bộ), kho chưa bật sổ cộng thẳng vào lần giao, hủy lần nhận, sửa / xóa lần giao, thử ghi lại sổ kho, bỏ qua phần chờ |
| `goods_receipt/receiving_serializer.py`, `receiving_schema.py`, `receiving_controller.py` | Dữ liệu ra bằng danh sách trắng (không giá), dữ liệu vào có trần độ dài, chín đường `/api/goods-receipt/...` |
| `stock/receipt_delta.py` | Chụp số nhận của ĐMH trước khi sửa (`snapshot`) và ghi phần chênh chờ sang sổ kho (`capture`) |
| `stock/po_receipt_sync.py` | Hai chiều: phiếu kho mã 1, 2 cộng trừ ĐMH ngay lúc xác nhận / hủy; phần chênh của ĐMH sinh phiếu mã 3 (`sync_po`); tóm tắt ba số đối chiếu từng lần giao (`summarize_deliveries`); hệ số đơn vị lần trước |
| `stock/po_lines_controller.py` | Ô chọn *Theo ĐMH* của phiếu kho và *Lần nhận mới* |
| `stock/scope_guard.py` | Thêm `is_company_in_scope` (một công ty có nằm trong phạm vi một hành động của `stock_doc` không) |
| `stock/posting_service.py`, `rules.py`, `doc_service.py`, `controller.py` | Phiếu mã 1, 2 cộng trừ ĐMH trong cùng giao dịch xác nhận / hủy; luật 12, 24, 26 cũ chỉ giữ cho phiếu mã 0 |
| `purchase_order/edit_service.py`, `delivery_service.py`, `controller.py`, `serializer.py` | Lưu ĐMH khóa đơn, chụp và ghi phần chênh, đồng bộ sau commit; số gốc `base` của ba ô nhận hàng; chặn xóa lần giao còn phiếu kho; ĐMH trả `stock_sync` và `created_source` của lần giao |
| `import_tool/po_import.py`, `service.py` | Nhập liệu và hoàn tác lô nhập ĐMH cũng ghi phần chênh; hoàn tác bị chặn khi lần giao đã có phiếu kho mã 1, 2 |
| `app/seed.py` | Vai trò mẫu `warehouse_receiver` chỉ ở seed local (không ở `STD_ROLES`, không ở `seed_prod`) |

Bài kiểm: `test/backend/test_nhan_hang_*_cr810.py`, `test_dong_bo_*_cr810.py`, `test_gan_thu_kho_cr810.py`,
`test_noi_goi_dong_bo_so_kho_cr810.py` (canh mọi chỗ ghi số nhận của ĐMH đều gọi chụp phần chênh).

## 11. Loại nhập xuất quyết định ngăn

Rút từ [plan 261219](../plans/261219-o-chon-kho-theo-kho-vat-ly/plan.md) (xong 19/12/2026). Chức năng cho người dùng ở
[01 CN-KHO-20, 21](../chuc-nang/01-yeu-cau-chuc-nang.md), hợp đồng API ở [api.md](api.md).

| Tệp | Việc |
|---|---|
| `stock/model.py`, migration `stock825` | `tab_stock_reason.from_sub_kind`, `to_sub_kind` (SMALLINT, NULL = người lập chọn / ra khỏi kho / vào từ ngoài) |
| `stock/reason_seed.py` | `REASON_SUB_KINDS` (ngăn của loại mới khi seed chèn), `BIN_LOCKED_REASONS` (19 loại khóa đổi ngăn) |
| `stock/warehouse_tree.py` | `resolve_doc_bin(db, site_id, sub_kind)`: ngăn đúng loại của một kho vật lý |
| `stock/doc_service.py` | `apply_reason_bins`: đặt `warehouse_id` = ngăn đi, `to_warehouse_id` / `dest_warehouse_id` theo ngăn đến |
| `stock/rules.py` | Luật 40: ngăn đã lưu lệch ngăn đi của loại thì cảnh báo, không chặn |
| `stock/report_controller.py` | `GET /api/stock/reasons` trả hai cột và `bins_locked`; `PATCH /api/stock/reasons/{id}` sửa hai cột |
| `frontend-v2/.../utils/doc-bin.ts` | Ô Kho chia nhóm theo loại kho, ô Lấy từ, phân biệt chuyển trong một kho |

Luật cho người viết mã:

1. **Seed không cập nhật loại đã có.** `ensure_stock_reasons` chỉ chèn mã mới. Đổi ngăn mặc định của loại cũ thì viết migration
   chỉ sửa dòng đang NULL (quản trị đã sửa thì giữ); không dựa vào seed.
2. **Suy ngăn chạy TRƯỚC `route_via_transit`.** Chạy sau thì phiếu chuyển cùng kho bị chặn, Kho cảng rơi sang hai bước, luật 33
   mất tác dụng.
3. **Không ghi đè ngăn đã đặt sẵn.** Chỉ suy khi phiếu nháp, không `is_auto`, không lập từ lần nhận hàng, và ô Kho gửi lên là kho
   vật lý, hoặc loại nhập xuất vừa đổi, hoặc có `source_sub_kind`. Phiếu máy sinh, ghi nhận nội bộ, chuyển hủy, nhận hàng giữ ngăn.
   Lúc tạo phiếu, `reason_id` không tính là *vừa đổi*.
4. **Giữ ngăn đang lưu** khi cùng kho vật lý và cùng loại ngăn: kho có hai ngăn cùng loại thì không nhảy về ngăn đầu.
5. **Loại có ngăn đến:** kho đến GỬI LÊN trống hoặc cùng kho vật lý là chuyển trong một kho; kho đến cũ đang lưu không tính.
6. **Mã loại gọi đích danh trong `app/` phải nằm trong `BIN_LOCKED_REASONS`.** Bài canh
   `test/backend/test_ngan_loai_nhap_xuat_sua_cr810.py` dò chuỗi mã loại; thêm chỗ gọi mới mà quên khai là đỏ. Không dùng
   `is_system` để khóa (cả 38 loại nạp sẵn đều mang cờ).
7. **Phiếu vẫn lưu ngăn**, không lưu kho vật lý: sổ, xác nhận, hủy, in, kiểm kê, đồng bộ ĐMH không đổi khi sửa phần chọn kho.

Bài kiểm: `test/backend/test_ngan_theo_loai_nhap_xuat_cr810.py`, `test_ngan_loai_nhap_xuat_sua_cr810.py`;
`frontend-v2/src/modules/inventory/utils/doc-bin.test.ts`.

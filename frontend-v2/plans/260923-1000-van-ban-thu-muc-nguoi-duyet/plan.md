# Văn bản: người duyệt dự kiến · văn bản trong sổ · cây thư mục · tìm toàn văn

Yêu cầu 23/09/2026:
1. Màn **tạo văn bản** cho thấy **ai sẽ duyệt** (trước khi gửi duyệt).
2. **Sổ văn bản**: bấm sổ → danh sách văn bản trong sổ → bấm vào chi tiết văn bản.
3. Trang **Quản lý cây thư mục** — làm kỹ, phục vụ **tìm kiếm**.
4. Lúc tạo văn bản **chọn thư mục lưu**.
5. Nút **«Tạo, không soạn thảo»**: tạo xong mở tệp đính kèm — 1 tệp thì xem luôn; nhiều tệp thì danh sách, bấm vào xem tệp với **cây danh sách tệp bên phải**.

## Chốt (đại ca, 23/09/2026)

| # | Câu hỏi | Chốt |
|---|---|---|
| 1 | Một văn bản ở nhiều thư mục? | **Có** — bảng nối nhiều-nhiều, một thư mục **chính** để hiện đường dẫn |
| 2 | Thư mục có quyền riêng? | **Có** — ACL trên thư mục, kế thừa xuống nhánh con, *cấm* thắng *cho* |
| 3 | Một cây hay nhiều cây? | **Một cây chung.** Tầng gốc = mỗi pháp nhân một thư mục. Người dùng **được phân quyền văn bản ở pháp nhân nào thì thấy cây của pháp nhân đó** |
| 4 | Thư mục mặc định? | **Có.** Loại văn bản khai được thư mục mặc định; văn bản **không nằm trong thư mục nào** tự vào **thư mục mang tên pháp nhân** của nó — không có văn bản «mồ côi» |
| 5 | Mở `/api/documents` cho thành viên sổ thiếu `document.read`? | **Không** |
| 6 | Tìm theo nội dung? | **Có** — tìm toàn văn trên siêu dữ liệu + nội dung soạn thảo + tệp đính kèm |

## Hiện trạng (đã dò)

| Mảng | Có sẵn | Thiếu |
|---|---|---|
| Người duyệt | `flow_service.pick_flow` + `approver_resolver.resolve` chạy được không cần phiên duyệt; trợ lý AI đã gọi kiểu đó (`assistant/tools/document_tool.py:87-200`) | API xem trước; màn tạo không hiện gì |
| Sổ | `tab_document.book_id/book_seq_no/book_year`; `GET /api/documents?book_id=` chạy | Trang chi tiết sổ không có bảng văn bản (bị gỡ 25/08, CR-175); API chỉ sắp `id desc` |
| Thư mục | Mẫu cây `parent_id` ở help-center, `work_group`; `@dnd-kit`; ACL văn bản `tab_document_access` (4 kiểu chủ thể, cho/cấm) | Mọi thứ |
| Tìm kiếm | `q` = LIKE 6 cột; `python-docx`, `openpyxl`, Celery có sẵn | FULLTEXT, gập dấu, trích chữ từ PDF (`pypdf` chưa cài), đoạn trích |

## Phase

| # | Việc | Phụ thuộc | Trạng thái |
|---|---|---|---|
| [01](phase-01-nguoi-duyet-du-kien.md) | API xem trước luồng duyệt + thẻ «Người duyệt dự kiến» | — | ☐ |
| [02](phase-02-van-ban-trong-so.md) | Tab văn bản trong sổ + sắp theo số trong sổ | — | ☐ |
| [03](phase-03-backend-cay-thu-muc.md) | Bảng thư mục + bảng nối nhiều-nhiều + thư mục pháp nhân + mặc định + nạp dữ liệu cũ | — | ✅ |
| [04](phase-04-phan-quyen-thu-muc.md) | ACL thư mục + luật thấy cây theo pháp nhân | 03 | ✅ |
| [05](phase-05-man-quan-ly-cay-thu-muc.md) | Trang `/document/folders`: cây, nội dung, phân quyền, kéo thả | 03, 04 | ✅ |
| [06](phase-06-chon-thu-muc-khi-tao-va-loc.md) | Chọn thư mục ở màn tạo/chi tiết, thư mục mặc định theo loại, cột + lọc ở danh sách | 03, 04 | ✅ |
| [07](phase-07-tim-kiem-toan-van.md) | Chỉ mục toàn văn + trích chữ tệp + API tìm + giao diện tìm | 03 (lọc theo thư mục) | ✅ |
| [09](phase-09-tao-khong-soan-thao-va-xem-tep.md) | Nút «Tạo, không soạn thảo» + tab Tệp: 1 tệp xem thẳng, nhiều tệp → danh sách → xem + cây tệp bên phải | (dùng `shared/tree`) | ☐ |
| [08](phase-08-kiem-thu-va-tai-lieu.md) | Kiểm thử, change-log, nhật ký task, HDSD | 01–07, 09 | ☐ |

Thứ tự: 01 · 02 · 03 · 09 song song → 04 → 05 · 06 · 07 song song → 08. (09 làm trước 05 thì 09 dựng `shared/tree`.)

## Luật phải giữ

- **Quyền thư mục KHÔNG mở quyền văn bản.** Thấy thư mục chưa chắc đọc được văn bản trong đó: danh sách/số đếm/kết quả tìm vẫn lọc bằng `visible_condition` của văn bản (độ mật, ACL văn bản giữ nguyên hiệu lực).
- Xem trước luồng duyệt **chỉ đọc**, nói rõ là *dự kiến*.
- Đường dẫn vật hóa `path` và bảng nối **chỉ do `folder_service`/`folder_link_service` ghi**.
- Mọi văn bản luôn có ≥ 1 thư mục; gỡ thư mục cuối cùng = quay về thư mục pháp nhân.
- Chỉ mục toàn văn là **dữ liệu dẫn xuất**: xóa đi dựng lại được bằng script, không bao giờ là nguồn sự thật.
- Migration autogenerate phải **gọt tay** (repo trôi ~650 dòng). Head hiện tại `05a62d38a47a`.
- Chỉ chạy test thư mục vừa sửa; không `npm run check` full.

## Chốt thêm (đại ca, 23/09/2026)

- **Quyền thư mục KHÔNG cho đọc văn bản** — giữ luật ở trên.
- **Phòng ca «thấy một phần»**: thư mục có 5 văn bản mà người dùng chỉ đọc được 1–2 cái → mọi chỗ (cây, số đếm, bảng, tìm kiếm, thao tác hàng loạt, xóa/chuyển thư mục, tab Tệp) phải đúng với phần họ thấy và **không để lộ phần còn lại**. Bộ luật ở phase 04 §«Thấy một phần»; bài kiểm ở phase 08.
- **Tạm TẮT hạn xem tệp**, cho xem thoải mái — công tắc ở Cấu hình hệ thống (mặc định tắt), giữ nguyên ngày đã khai (phase 09).
- **Không OCR** PDF scan ở đợt này — tệp scan không có lớp chữ thì tìm toàn văn không trúng nội dung tệp, chỉ trúng siêu dữ liệu.

Không còn câu hỏi treo.

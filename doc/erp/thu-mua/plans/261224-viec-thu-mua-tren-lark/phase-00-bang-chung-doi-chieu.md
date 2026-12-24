# Phase 00: Bằng chứng đối chiếu

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1 | 24/12/2026 | NSU231 | Hiệu lực | Ghi theo từng việc |

Mọi kết luận chỉ xác nhận qua mã và sổ thay đổi. Chưa mở trình duyệt, chưa xem dữ liệu hay phân quyền trên dev, prod.

Viết tắt đường dẫn: `BE` = `backend/app`, `V1` = `frontend/src`, `V2P` = `frontend-v2/src/modules/procurement`.

| Việc | Bằng chứng |
|---|---|
| A | `BE/modules/user/model.py:89` chỉ có ba chiều công ty, phòng ban, nhân sự. `BE/core/scoping.py:926` và `:1131` không xét phân loại. Phân công theo phân loại (`category_assignee/model.py`) là chọn NSTM, không phải người duyệt |
| B | Không có CR nào cho nút xuất ra Drive. Xuất tập trung có sẵn (`BE/modules/export_log/`, CR-186). Bot đã nối Google từng người và tải tệp lên được: `BE/modules/agent_hub/google_link.py:59-63`, `:304` |
| C v1 | `V1/pages/PurchaseOrderDetail.tsx:462` dựng câu lỗi, `:1216-1227` bấm nút thì hiện bóng (CR-073, CR-125) |
| C v2 | `V2P/utils/required-fields.ts:207`, trang gọi ở `V2P/pages/purchase-order-detail-page.tsx:585-588` và `:699-704`. Máy chủ chặn lần nữa: `BE/modules/purchase_order/controller.py:354` |
| D v1 | `V1/pages/PurchaseOrderDetail.tsx:1541-1543`: dòng khóa sửa dùng `CopyText` (CR-108). Lúc đang sửa là ô chọn, không có nút chép |
| D v2 | `V2P/components/purchase-order-items-table.tsx:480-482` có nút chép cả lúc xem lẫn sửa; hộp chi tiết dòng `purchase-order-line-dialog.tsx:227-228` (CR-105). Thẻ điện thoại `purchase-order-item-card.tsx:85` là chữ, không có nút |
| E | Cột trưởng bộ phận đã có: `BE/modules/import_tool/catalog_import.py:284`. Cột phòng cấp trên còn ở `:283`. Cờ xóa đã có nhưng là `__/empty_value/__` (`:58`, xử lý `:642`), không phải `_EMPTY_VALUE_` (CR-186) |
| E, lỗi thêm | Ô trống hoặc mã lạ ở cột tham chiếu trả 0 (`:510-519`) rồi ghi đè (`:679-681`): file để trống trưởng bộ phận là **xóa** trưởng bộ phận đang có. Nhập Excel cũng không cập nhật `DepartmentCompany`, trong khi sửa trên màn có (`BE/modules/department/service.py:215`, `:229`) |
| E v1 | `V1/config/cruds.tsx:745` đã tắt nhập; đường CSV trả 410 (`BE/modules/department/controller.py`, duoc-CR-628) |
| F | Màn nhật ký hệ thống (bao-CR-407), nghiệp vụ, phiên, đồng bộ, việc chạy ngầm: `frontend-v2/src/modules/system/routes.tsx:97-143`. Bot đo CPU, RAM, đĩa, container: `BE/modules/agent_hub/ops_runner.py:266-277`; việc kiểm sức khỏe mỗi phút: `agent_hub/tasks.py:743`. Không thấy màn VPS trong ERP |
| G, tạo phiếu | Không xem được danh sách nhân viên thì điền theo tài khoản: `V1/pages/PurchaseRequestDetail.tsx:229-241` (bao-CR-376), `SurveyRequestDetail.tsx:194-204`; v2 `purchase-request-detail-page.tsx:1560`, `survey-request-detail-page.tsx:1211` |
| G, bộ lọc | `V1/components/FilterBar.tsx:79-83` và `SearchSelect.tsx:25` không tự gán (bao-CR-388, bao-CR-658). v2 mặc định *Tất cả NSTM*: `purchase-request-list-page.tsx:536-543`. Danh sách của người phạm vi *Của mình* có thể chỉ có họ, nhưng bỏ lọc được |
| H1 | Bảng danh sách không có cột này: `V1/config/cruds.tsx:536-547`, `V2P/pages/purchase-request-list-page.tsx:340-419`. Trong chi tiết chỉ phía thu mua thấy: `V1/pages/PurchaseRequestDetail.tsx:335`, `V2P/components/purchase-request-items-table.tsx:291-302` |
| H2 | `V1/config/conditional-filters.ts:87-89`; `V2P/config/procurement-filter-fields.ts:154-165`; máy chủ `BE/modules/purchase_progress/controller.py:125` (CR-080). Người thiếu quyền xem nhà cung cấp không thấy ô lọc, đúng thiết kế |
| H3 | `frontend-v2/src/app/search/module-search-index.ts` chỉ lập danh mục phân hệ và màn (duoc-CR-781). Trang danh sách từng loại đã có ô tìm riêng |
| H4 v1 | `V1/api/client.ts:58-60` tự hiện bóng cho POST, PATCH; `V1/pages/PaymentRequestDetail.tsx:440`, `:451`, `:473` hiện thêm lần nữa |
| H4 v2 | `frontend-v2/src/core/api/http-client.ts:91-94` là nơi duy nhất hiện lỗi; `payment-request-detail-page.tsx:873-882` không lặp. Lưu được mà gửi hỏng thì có một bóng thành công và một bóng lỗi |
| H4, luật | Nháp được trống hóa đơn, gửi duyệt mới chặn, trừ phiếu trả trước: `BE/modules/payment_request/service.py:589-615` |
| I | v1 có PWA (`frontend/vite.config.ts:8`). v2 không có manifest hay service worker: `frontend-v2/index.html`, `docker/nginx.erp.prod.conf:2`. Đã có nhiều CR khổ điện thoại, vd duoc-CR-380, 381, 382, 722, 856, 858 |
| J | [Luồng chuẩn](../../../../plans/01-luong-chuan-mua-hang-kho-san-xuat.md), [Thu mua thay đổi khi có Kho](../261130-thu-mua-thay-doi-khi-co-kho-va-san-xuat/plan.md), [Luồng đầu cuối](../../../san-xuat/plans/261209-luong-dau-cuoi-yeu-cau-san-xuat/plan.md) |

## Kịch bản thử để đóng C, D, G, H1, H2

1. ĐMH nháp chưa có nhà cung cấp, bấm **Gửi duyệt**: đúng một bóng lỗi, đơn vẫn Nháp.
2. ĐMH nháp và đã duyệt: chép mã có cả chữ O và số 0, dán ra đúng từng ký tự.
3. Tài khoản chỉ có vai trò nhân sự, lần lượt tắt và bật xem Nhân viên phạm vi *Của mình*: tạo YCMH, YCBG đều có tên mình; ô lọc NSTM trống, chọn rồi xóa lọc được.
4. TĐMH: lọc theo mã và tên nhà cung cấp, đếm khớp; tài khoản thiếu quyền không thấy ô lọc.

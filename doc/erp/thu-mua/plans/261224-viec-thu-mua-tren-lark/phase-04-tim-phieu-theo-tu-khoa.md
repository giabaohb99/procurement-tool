# Phase 04: Tìm phiếu từ Trang chủ (việc H3)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1 | 24/12/2026 | NSU231 | Nháp | Cấp khi làm |

**Ưu tiên:** P2. **Công sức:** vừa. **Chặn bởi:** không. Chỉ làm ở v2.

## Phạm vi nhỏ nhất

Mở rộng hộp tìm có sẵn (Ctrl K), không dựng ô thứ hai. Đặt nút mở hộp ở trang chọn phân hệ (đã có) và Tổng quan Thu mua. Tìm năm loại: YCBG, phiếu khảo sát, YCMH, ĐMH, YCTT. Khớp mã phiếu, người yêu cầu, mã và tên hàng ở dòng; nhà cung cấp chỉ khi có quyền.

## Luồng và API

Gõ từ 2 ký tự → chờ 300 ms → `GET /api/dashboard/document-search?q=` → tối đa 5 kết quả mỗi loại → bấm mở phiếu.

- Mỗi loại kiểm `read` rồi áp phạm vi. Thiếu quyền thì bỏ nhóm, không báo có phiếu bị ẩn. YCBG phải dùng `_scope_with_named_head`.
- Thiếu `supplier.read`: không tìm theo, không trả tên hay mã nhà cung cấp, vì chỉ số kết quả cũng làm lộ.
- Trả `entity`, `id`, `code`, dòng phụ, trạng thái. Không trả tiền. Giao diện dựng đường dẫn bằng `appRoutes`.
- `q` tối đa 100 ký tự; vô hiệu `%` và `_`; mã khớp đứng trước, sau đó mới nhất, khóa phụ `id`.
- Mỗi loại một câu truy vấn, dùng EXISTS cho dòng hàng, không nạp từng phiếu.

## Các bước và tệp

1. Tạo `backend/app/modules/dashboard/document_search_service.py`; thêm đường API ở `dashboard/controller.py`.
2. Tạo API và hook tìm ở `frontend-v2/src/app/search/`; khóa truy vấn đặt cùng chỗ để không đụng `query-keys.ts` đang có người sửa.
3. Thêm nhóm **Phiếu** vào `app/components/module-search/module-search-dialog.tsx`: đang tìm, trống, lỗi có nút thử lại; kết quả cũ không đè từ khóa mới. Lỗi API không chặn tìm màn.
4. Đặt nút ở `procurement/pages/procurement-dashboard-page.tsx`, đổi câu gợi ý ở `module-search-trigger.tsx`.

## Kiểm

- [ ] `test/backend/test_tim_phieu_trang_chu_<mã CR>.py`: từng loại, phạm vi, phiếu xóa mềm, YCBG chọn đích danh, giấu nhà cung cấp, YCTT nghỉ phép nhạy cảm.
- [ ] Ký tự `%`, từ khóa ngắn, quá dài; số truy vấn cố định khi thêm phiếu.
- [ ] vitest `src/app` và `src/modules/procurement`: trễ gõ, bàn phím, lỗi mạng, hai câu trả lời về lệch thứ tự.
- [ ] Đo trên dữ liệu bản sao: mục tiêu dưới 500 ms ở máy chủ. Vượt thì xem kế hoạch truy vấn trước khi nghĩ tới chỉ mục mới.

## Rủi ro và lùi

Lộ phiếu ngoài phạm vi: vừa x cao; chặn bằng cùng hàm phạm vi với danh sách và bài kiểm từng loại. Tìm giữa chuỗi chậm khi dữ liệu lớn: vừa x vừa; có ngưỡng 2 ký tự, giới hạn 5. Lùi: hoàn giao diện trước, rồi API. Không có migration.

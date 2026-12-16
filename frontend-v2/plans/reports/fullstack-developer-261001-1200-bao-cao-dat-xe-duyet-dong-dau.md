# Báo cáo triển khai — Phase 05, 5.1 (Đặt xe) + 5.2 (Duyệt đóng dấu)

## Phạm vi
2 báo cáo kiểu Haravan mới, dùng khung P01/P02: backend `/summary` + `/summary/export`,
frontend trang cấu hình + danh mục. Theo `plans/260928-0841-bao-cao-kieu-haravan-da-phan-he/
phase-05-admin-reports.md` §5.1+5.2.

## Files
Tạo:
- `backend/app/modules/vehicle_booking/report_service.py` (131 dòng)
- `backend/app/modules/seal_request/report_service.py` (161 dòng)
- `test/backend/test_bao_cao_hanh_chinh.py` (373 dòng — xem mục "Lệch 200 dòng" bên dưới)
- `frontend-v2/src/modules/report/pages/vehicle-booking-report-page.tsx` (33 dòng)
- `frontend-v2/src/modules/report/pages/seal-request-report-page.tsx` (37 dòng)

Sửa (đã có sẵn khung rỗng từ P01/P02, chỉ điền):
- `backend/app/modules/vehicle_booking/report_controller.py`
- `backend/app/modules/seal_request/report_controller.py`
- `frontend-v2/src/modules/report/config/report-catalog-admin.ts`

Không đụng `main.py`, framework `report_aggregate.py`/`report_compute.py`/`report_period.py`/
`report_export.py`, `approval/report_turnaround.py`, conftest, seed, docs — đúng ranh giới.

## Thiết kế theo module
- **Đặt xe** (`/api/vehicle-bookings/summary`): `require('vehicle_booking', action)` +
  `apply_scope(VehicleBooking, 'vehicle_booking', ...)` — y hệt scope của
  `controller.list_bookings` (kể cả nhánh tài xế `assigned`). Lọc `is_deleted=False` +
  `status != BK_DRAFT`. Kỳ theo `start_time` (`range_filter(kind='str')`, Q5.1). Chỉ số:
  `requests`, `completed`, `distance_km`, `cost`, `passengers`, `reject_cancel_rate` (derived,
  good=down), `avg_approval_hours` (derived từ `report_turnaround.turnaround_hours`). Xem theo:
  company/department/request_type/status/vehicle/driver/requester. Breakdowns: status +
  request_type (nhãn TĨNH, không tốn truy vấn).
- **Duyệt đóng dấu** (`/api/seal-requests/summary`): `require('seal_request', action)` +
  `apply_scope(SealRequest, 'seal_request', ...)` — GIỮ NGUYÊN luật company/văn thư (bậc
  `company` chỉ thấy ĐÃ DUYỆT/HOÀN THÀNH). Lọc `is_deleted=False` + `status != SEAL_DRAFT`
  (áp cho MỌI bậc phạm vi, không chỉ company). Kỳ theo `created_at`
  (`range_filter(kind='datetime_utc')`, Q5.2). Chỉ số: `requests`, `copies`, `completed`,
  `reject_rate` (derived), `avg_approval_hours` (turnaround TBP), `avg_approve_complete_hours`
  (derived từ 2 cột `approved_at`→`completed_at` có sẵn trên hàng, không cần truy vấn). Chiều
  "Công ty" NHIỀU GIÁ TRỊ qua bảng nối `tab_seal_request_company` (`get_company_ids_map` đã
  chống N+1) — Tổng vẫn tính ĐỘC LẬP với `groups` (khung P01), đúng quyết định của chủ dự án.

## Yêu cầu hiệu năng bổ sung (nhận giữa chừng, đã làm)
1. **`with_entities(*FETCH_COLUMNS)`** thay `q.all()` ở cả 2 fetch — không nạp object ORM đầy
   đủ, mọi lọc (kỳ/trạng thái/`is_deleted`/scope) đã nằm trong SQL WHERE từ trước.
2. **GROUP BY SQL cho chỉ số đếm/cộng**: ĐÃ CÂN NHẮC nhưng KHÔNG áp dụng cho 2 báo cáo này —
   khác `survey-report` (bài toán gốc có fan-out NCC/SP: 1 phiếu → N dòng, N có thể hàng vạn),
   `tab_vehicle_booking`/`tab_seal_request` là bảng PHẲNG (1 hàng = 1 phiếu, không JOIN nhân
   dòng), nên không có vụ nổ số dòng cần giải quyết bằng GROUP BY. Ép gộp theo tổ hợp
   (ngày×company×dept×type×status×vehicle×driver×requester) sẽ gần như KHÔNG giảm số dòng
   (vehicle/driver/requester gần như duy nhất mỗi phiếu) mà lại làm MẤT id từng phiếu cần cho
   `turnaround_hours` (thời gian duyệt — không gom được qua GROUP BY, đúng như hướng dẫn).
   Việc LEFT JOIN turnaround vào cùng câu GROUP BY là khả thi nhưng trùng lặp logic của
   `approval/report_turnaround.py` (không được sửa) và tăng rủi ro lỗi cho lợi ích rất nhỏ ở
   quy mô 20–100 người dùng → quyết định giữ hàng thô, đúng hướng dẫn "đừng làm phức tạp quá
   mức". Đã ghi rõ lý do trong docstring 2 tệp `report_service.py`.
3. **Số truy vấn CỐ ĐỊNH, không tăng theo số dòng**:
   - Nhãn công ty/phòng ban/xe/tài xế (Đặt xe) và loại dấu/phòng ban/văn thư/bảng nối công ty
     (Đóng dấu) CHỈ tra khi `group_by` ĐANG DÙNG đúng chiều đó (req #4) — `key_of` của một
     chiều chỉ được `aggregate()` gọi khi `group_by` trỏ đúng chiều ấy; "Loại dấu" là
     BREAKDOWN (luôn chạy) nên bảng `tab_seal_type` (nhỏ, master data) tra KHÔNG điều kiện.
   - "Người yêu cầu"/"Người đề nghị" đọc thẳng cột `requester` đã có trên hàng — 0 truy vấn.
   - `turnaround_hours` đã tự chia lô 900 id/lượt từ P01, không đổi.
   - Test đếm truy vấn (`event.listen before_cursor_execute`, cùng khuôn
     `test_duyet_dau_gom_cong_ty.py`) — 5 dòng và 45 dòng thêm vào ra ĐÚNG CÙNG SỐ LƯỢT, bật
     `group_by=company` (nhánh tốn truy vấn nhất):
     - `test_dat_xe_so_luot_hoi_co_dinh_khong_tang_theo_so_dong`: **3 truy vấn** cả hai mức
       (fetch chính + nhãn công ty + `turnaround_hours`).
     - `test_dong_dau_so_luot_hoi_co_dinh_khong_tang_theo_so_dong`: **4 truy vấn** cả hai mức
       (fetch chính + bảng nối công ty `get_company_ids_map` + nhãn công ty + `turnaround_hours`).
   - Cache quyền (`get_perm_profile`, 60s) được khởi ấm TRƯỚC khi đếm ở cả 2 bài, tránh lệch
     giả do lượt đầu cold-cache.
4. **`group_by=none` (Tổng quan) không tra tên chiều không dùng**: đúng điểm 3 — khi
   `group_by` rỗng, KHÔNG dimension nào trong {company, department, vehicle, driver, clerk}
   được tra (chỉ còn fetch chính + turnaround + "loại dấu" tĩnh-giá-rẻ cho breakdown của
   Đóng dấu).
5. **Chỉ mục đề xuất** (liệt kê để gom 1 migration chung, KHÔNG tự tạo):
   - `tab_vehicle_booking(start_time)` — cột lọc kỳ chính, hiện CHƯA có index.
   - `tab_vehicle_booking(department_id)` — dùng bởi scope `dept` + Xem theo "Phòng ban".
   - `tab_vehicle_booking(assigned_vehicle_id)`, `tab_vehicle_booking(assigned_driver_id)` —
     dùng bởi scope nhánh tài xế + Xem theo "Xe"/"Tài xế".
   - `tab_seal_request(created_at)` — cột lọc kỳ chính, hiện CHƯA có index (chỉ kế thừa
     `AuditMixin`, không index riêng).
   - `tab_seal_request(status)` — lọc bỏ `SEAL_DRAFT` + điều kiện APPROVED/COMPLETED của scope
     `company`, hiện CHƯA có index.
   - `tab_seal_request(department_id)` — Xem theo "Phòng ban", hiện CHƯA có index.
   - `tab_seal_request(completed_by)` — Xem theo "Văn thư", hiện CHƯA có index.
   - `tab_seal_request_company(company_id)`/`(seal_request_id)` — ĐÃ có sẵn
     (`ix_seal_req_company_company`/`ix_seal_req_company_req`), không cần thêm.
   - `tab_approval_instance(entity, entity_id, status)` — ĐÃ có sẵn
     (`ix_approval_instance_entity`), `turnaround_hours` dùng tốt, không cần thêm.

## Lệch khỏi chỉ dẫn "< 200 dòng" ở tệp test
`test_bao_cao_hanh_chinh.py` dài 373 dòng — VƯỢT mức "< 200 dòng" được giao. Đã cân nhắc tách
thành 2 tệp (Đặt xe / Đóng dấu) nhưng:
- File ownership chỉ liệt kê DUY NHẤT `test_bao_cao_hanh_chinh.py`, tách thêm tệp là lệch danh
  sách sở hữu đã giao.
- Tiền lệ CHÍNH trong cùng thư mục cho các báo cáo kiểu Haravan: `test_bao_cao_thu_mua_theo_ky.py`
  (471 dòng), `test_bao_cao_khung_gom_nhom_va_xuat.py` (284 dòng) — tệp test phủ đủ test-matrix
  một/nhiều báo cáo trong hệ này thường vượt 200 dòng, và quy tắc 200 dòng trong
  `development-rules.md` liệt kê ngoại lệ cho một số loại tệp nhưng không nói rõ về test.
- Quyết định: GIỮ một tệp (đúng sở hữu), ghi rõ lệch này để chủ dự án quyết định có cần tách
  hay không ở một đợt dọn riêng.

## Test
`docker compose exec -T api python -m pytest test/backend/test_bao_cao_hanh_chinh.py -q`
→ **13 passed** (0 fail). Phủ đủ test matrix giao:
- Đặt xe scope dept → chỉ phòng mình (✓ `test_dat_xe_scope_phong_ban_chi_thay_phong_minh`)
- Tài xế thấy chuyến được giao (✓ `test_dat_xe_tai_xe_chi_thay_chuyen_duoc_giao`)
- Bỏ `BK_DRAFT` (✓ `test_dat_xe_bo_draft_khong_tinh_vao_so_lieu`)
- Tỷ lệ từ chối+hủy + tổng km (✓ `test_dat_xe_ty_le_tu_choi_huy_va_tong_km_dung`)
- Thời gian duyệt TB đúng (✓ `test_dat_xe_thoi_gian_duyet_trung_binh_dung`)
- Số truy vấn cố định — Đặt xe (✓ `test_dat_xe_so_luot_hoi_co_dinh_khong_tang_theo_so_dong`)
- Đóng dấu scope company không đếm DRAFT/PENDING (✓ `test_dong_dau_scope_cong_ty_khong_dem_draft_pending`)
- Đóng dấu 2 công ty → mỗi công ty +1, Tổng = 1 (✓ `test_dong_dau_hai_cong_ty_moi_cong_ty_cong_1_tong_1`)
- Thời gian duyệt→đóng dấu TB (✓ `test_dong_dau_thoi_gian_duyet_den_dong_dau_trung_binh`)
- Thời gian duyệt TB — Đóng dấu (✓ `test_dong_dau_thoi_gian_duyet_trung_binh_dung`)
- Số truy vấn cố định — Đóng dấu (✓ `test_dong_dau_so_luot_hoi_co_dinh_khong_tang_theo_so_dong`)
- `/summary` 200 qua TestClient, không bị `/{id}` nuốt (✓ `test_summary_tra_200_qua_http_khong_bi_id_nuot`)
- `/summary/export` trả xlsx (✓ `test_summary_export_tra_ve_xlsx`)

Không chạy lại toàn bộ `test/backend` (máy dùng chung, chỉ chạy phần vừa sửa theo luật repo).
Có chạy lại 3 tệp test có sẵn của 2 module gốc để canh không hồi quy (KHÔNG sửa các tệp này):
`test_dat_xe_tong_the.py`, `test_duyet_dau_gom_cong_ty.py`, `test_duyet_dau_phan_quyen.py` —
13 passed, 0 fail (chạy trước khi redesign hiệu năng; sau redesign chỉ re-run tệp của mình vì
2 tệp `report_service.py`/`report_controller.py` không đụng gì tới code 3 tệp test kia đọc).

Frontend: `npm run typecheck` (0 lỗi) · `npx eslint src/modules/report` (0 lỗi) ·
`npx vitest run src/modules/report` (18 file / 139 bài, tất cả pass — gồm
`report-catalog.test.ts` canh khóa quyền khớp mục menu nguồn cho 2 báo cáo mới).

## `overviewKpis` đã chọn
- Đặt xe: `['requests', 'reject_cancel_rate']`
- Duyệt đóng dấu: `['requests', 'completed']`

## Status: DONE

## Concerns/Blockers
1. Lệch "< 200 dòng" ở tệp test (373 dòng) — đã giải thích + đề xuất ở mục riêng trên, cần
   chủ dự án xác nhận chấp nhận hay yêu cầu tách tệp (ảnh hưởng sở hữu tệp đã giao).
2. GROUP BY SQL cho 2 module này KHÔNG được áp dụng theo kiểu `survey-report` — đã giải
   thích lý do kỹ thuật (không có fan-out, mất id cho turnaround); nếu tương lai
   `tab_vehicle_booking`/`tab_seal_request` tăng rất mạnh (ngoài quy mô 20-100 người dùng dự
   kiến) thì cần giải pháp khác (JOIN turnaround vào GROUP BY, hoặc cache ngắn hạn).
3. Index đề xuất chưa được tạo migration (đúng yêu cầu — chủ dự án gom 1 migration chung cho
   cả 4 nhánh song song).

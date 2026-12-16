# Đối chiếu phân hệ Nhân sự: tài liệu và mã nguồn (01/10/2026)

Chỉ đọc và grep, không sửa mã, không chạy test. Nhánh `erp-v2`, HEAD `7f2eaca3`.
Nguồn kế hoạch: `doc/erp/hrm/01-ho-so-nhan-su.md` (bản 1.3), `doc/erp/tham-khao-hrm/10-de-xuat-ap-dung.md`
(lưu ý: thư mục nằm ở `doc/erp/tham-khao-hrm/`, không phải `doc/tham-khao-hrm/`), `doc/erp/10-lo-trinh-phat-trien-hrm.md` §6.2,
`doc/tai-lieu-chuc-nang/17-nghi-phep.md`, `18-dat-phong-hop.md`, CLAUDE.md gốc, `doc/tai-lieu-ky-thuat/nhat-ky-task.md`.

---

## 1. ĐÃ LÀM (có bằng chứng trong mã)

### 1a. Hồ sơ nhân sự (`01-ho-so-nhan-su.md`)

| Mục | Mô tả | Bằng chứng | CR / ngày |
|---|---|---|---|
| K1 | 30 cột + `extra_fields` + 2 bảng con (người báo tin, hộ gia đình) | `employee/model.py`, `employee/contact_model.py`, migration `a3f8e9d62714`; `relation` thành SMALLINT ở `b7c1d4e90a52` | duoc-CR-314, -318 · 08/09 |
| K2 (đã đổi) | Hai bảng con không thành entity, chặn bằng hai lớp của hồ sơ cha | `employee/controller.py` `_employee_in_scope` + `_block_sensitive` | 08/09 |
| K4 | Seed `employee_sensitive` + vai trò `hr_profile`; khóa nằm trong `_SYS_ENTITIES` | `seed.py:227,290-292`; `core/permissions.py:79`; `scoping.py:231` (PUBLIC); `seed_prod.py` import từ `seed` | 08/09 |
| V1-4 / §5.2 | Che 15 trường nhạy cảm ở tầng serializer, ngoại lệ `self`, che cả ở cửa GHI | `employee/sensitive.py` (`SENSITIVE_FIELDS`, `can_read_sensitive`, `mask`, `mask_many`); `controller.py` `_masked` | 08/09 |
| K5 | Cảnh báo hồ sơ thiếu quản lý trực tiếp | `config/employee-columns.tsx:90-99` («Chưa gán»); `components/profile-gaps-card.tsx:66` | duoc-CR-315 |
| C1 | Danh sách: 3 cột mới + lọc hình thức / cấp bậc / quản lý / pháp nhân / chức vụ (`position_id`) | `pages/employee-list-page.tsx`, `config/hr-filter-fields.ts`, `employee/service.py` `FILTERABLE` | duoc-CR-315, -320 |
| C2 | Form tạo nhanh: mã, họ tên, pháp nhân, phòng ban, chức vụ, ngày vào làm, giới tính, ngày sinh, SĐT, email (+ tình trạng) | `components/employee-form-dialog.tsx` | duoc-CR-315 |
| C3 | Chi tiết 5 tab: Chung · Liên hệ & Ngân hàng · Giấy tờ & BHXH · Quỹ phép · Tài khoản; tab nhớ ở `?tab=` | `pages/employee-detail-page.tsx:265-368`, `components/employee-tab-{general,contact,documents,leave}.tsx` | duoc-CR-315; email dời sang tab Chung ở bao-CR-472 |
| C4 | Tải 2 ảnh CCCD lên (lưu ngay, không qua form) | `POST /employees/{eid}/id-image/{side}` (`controller.py:529`); `components/employee-id-card-uploader.tsx` | 08/09 |
| Chốt chống mất dữ liệu | `pickWritableProfile` + `SensitiveFieldsNotice` | `schemas/employee-schema.ts`, `components/employee-form-fields.tsx` | duoc-CR-315 |
| Rà cực đoan | Giới hạn chiều dài / ngày / JSON / số dòng bảng con; chặn vòng quản lý, chạm trần là chặn | `employee/field_limits.py`, `service.py` `block_manager_cycle` | duoc-CR-316, -317 |
| Danh mục Chức vụ | `tab_job_position`, khóa `job_position`, tab «Người đang giữ», nhãn đồng bộ qua `sync_label` / `propagate_rename` | `employee/position_*.py`, `pages/job-position-*-page.tsx`, `components/job-position-holders-panel.tsx` | duoc-CR-320…322, -344…350, -426 |
| C6 (một phần) | Nhân viên tự sửa SĐT, 2 địa chỉ, người báo tin ở `/me`, áp ngay | `controller.py` `update_my_contact`, `list_my_contacts`, `set_my_contacts`; `employee/self_contact_service.py`; `app/components/profile/profile-contact-card.tsx` | bao-CR-508 · 28/09 (sổ vẫn ghi `dang-lam`: chưa bấm thử trên trình duyệt) |
| C7 (thực chất) | CSV và XLSX chỉ xuất 7–8 cột thường (mã, tên, email, SĐT, phòng ban, công ty, chức vụ, trạng thái), không có cột nhạy cảm; có `apply_scope` | `controller.py:581-650` | Đ-13b |
| Kiêm nhiệm | Một nhân sự thuộc nhiều phòng ban (`tab_employee_department`) | `employee/department_model.py`, `department_service.py`, `components/employee-department-card.tsx`, `PUT /employees/{eid}/departments` | CR-167 · 25/08 |
| U1 | Thẻ tài khoản: có hay chưa, email, vai trò, «Đã khóa», công tắc nhận email; kèm thẻ phiên đăng nhập / lịch sử 90 ngày | `components/employee-account-card.tsx`; `LoginSessionUserCard` trong `employee-detail-page.tsx:362` | bao-CR-395 |
| U2 (theo cách khác) | Nút «Tạo tài khoản đăng nhập» = HR đặt mật khẩu, hệ tự tạo `tab_user` (vai trò mặc định «Nhân sự») | `controller.py:295` `set_password` → `user_service.provision_user` | CR-022, CR-037, bao-CR-405 |
| U3 (một phần) | Chuyển sang «Nghỉ việc» hoặc tắt `is_active` thì tự khóa tài khoản, đá phiên, thu quyền bot | `employee/service.py` `has_left_company`, `lock_linked_users`, `_revoke_bot_access` | bao-CR-400, ai-CR-053 |
| U4 | Đổi email hồ sơ thì đồng bộ sang email đăng nhập | `employee/service.py` `_sync_user_email_from_employee` | có sẵn |
| U5 | Mỗi nhân viên một tài khoản (chặn ở tầng ứng dụng) | `user/service.py:172` «Nhân viên này đã có tài khoản» | có sẵn |
| Chữ ký / ảnh đại diện | Tải lên / gỡ chữ ký trên hồ sơ | `controller.py:148-225`, `components/employee-signature-card.tsx` | bao-CR-398 |
| Tổng quan Nhân sự | Trang tổng quan + thẻ «Hồ sơ còn thiếu», độ phủ tài khoản, bậc thâm niên | `pages/hr-dashboard-page.tsx`, `profile-gaps-card.tsx`, `account-coverage-card.tsx`, `seniority-tier-card.tsx` | duoc-CR-430 |

### 1b. Lộ trình (`10-de-xuat-ap-dung.md`)

| Mã | Mô tả | Bằng chứng |
|---|---|---|
| V0-1 / S1 | `SCOPE_FIELDS` khai đủ, thiếu khai thì chặn | `core/scoping.py`; B-07 / CR-131 (test 44→nay hơn 69 entity) |
| V0-2 / S2 (phần lớn) | Có action `export`; XLSX nhân sự gác `employee.export` | `controller.py:622`. CSV vẫn gác `read` (xem mục 2) |
| V0-3 / S6 | Bộ máy duyệt dùng chung (luồng bằng dữ liệu, 7 loại người duyệt) | `approval/flow_model.py:40-54`, `approver_resolver.py` |
| V1-1 | Phòng ban có cấp cha–con (`parent`), pháp nhân, hình thức NV, cấp bậc; phòng ban dùng chung nhiều pháp nhân | `department/model.py:21`, `department-form-dialog.tsx:205`, `employee/constants.py` |
| V1-2 | Hồ sơ khoảng 30 trường, tạo mới chỉ hỏi khoảng 10 | xem 1a |
| V1-3 (dữ liệu) | `manager_id` + chống vòng + gỡ về 0 khi xóa hồ sơ | `employee/model.py:88`, `service.py:132` |
| V1-4 | Phân quyền theo trường cho nhóm nhạy cảm | xem 1a |
| V1-6 | Cấu hình loại nghỉ (danh mục + bậc thâm niên) | `leave/catalog_model.py`, `config/leave-type-crud.tsx`, `pages/leave-type-*-page.tsx` |
| V1-7 | Đơn nghỉ phép + quỹ phép năm (nhiều loại nghỉ / đơn, giữ chỗ `pending_days`, kết sổ cuối năm, lịch nghỉ, 3 tab duyệt, bàn giao, đính kèm, in) | `backend/app/modules/leave/*` (request/balance/carryover/workday/approval_bridge), `frontend-v2/src/modules/hr/pages/leave-*` | CR-259, -260, duoc-CR-302…304, -323, -429; bao-CR-505, -506 |

### 1c. Nghỉ phép, đặt phòng họp, báo cáo

| Mục | Bằng chứng | CR |
|---|---|---|
| 5 màn nghỉ phép (Đơn · Lịch nghỉ · Quỹ phép · Loại nghỉ · Ngày lễ) | `routes.tsx:83-131` | CR-259 |
| Bàn giao công việc trên form (một ô chọn người) | `components/leave-handover-editor.tsx`, dùng ở `leave-request-form.tsx:311-315` | CR-259 |
| Đính kèm tệp + in ảnh sau tờ đơn | `hr/components/leave-attachments-card.tsx`, `pages/leave-request-print-page.tsx`, `core/attachment_scope.py` `_ensure_leave_request` | bao-CR-505 (sổ vẫn ghi `dang-lam`, chưa bấm thử trên trình duyệt) |
| In đơn lúc chờ duyệt | `pages/leave-request-detail-page.tsx` | bao-CR-506 |
| Đặt phòng họp (lịch dạng lưới, kéo thả, phiếu, danh mục phòng, duyệt, chặn trùng) | `backend/app/modules/meeting_room/*`, `hr/pages/room-*`, `meeting-room-*` | duoc-CR-279 · 04/09 |
| Báo cáo «Biến động nhân sự», «Tình hình nghỉ phép», «Quỹ phép năm» (đúng quyền + phạm vi, xuất Excel) | `employee/report_controller.py` (`/api/employees/summary`), `leave/report_controller.py`, `leave/balance_report_controller.py`; `report/pages/hr-headcount-report-page.tsx`, `leave-usage-report-page.tsx`, `leave-balance-report-page.tsx` | duoc-CR-548 · 01/10 (sổ ghi: chưa lên dev) |

---

## 2. CÒN PENDING / LÀM DỞ

| Mục | Mô tả | Tình trạng | Ưu tiên gợi ý |
|---|---|---|---|
| **K3** `APPROVER_DIRECT_MANAGER` | Người duyệt = quản lý trực tiếp, chưa gán thì lùi về trưởng bộ phận | **Chưa bắt đầu.** `flow_model.py` chỉ có mã 1–7, không có loại này; `approver_resolver.resolve` không đọc `Employee.manager_id` (chỉ đọc `Department.manager_id`). `manager_id` hiện là dữ liệu chết với bộ máy duyệt | **Cao**: giao diện đang hứa sai (mục 4) |
| **U3 / V0-4 / S3** | Màn kiểm tra trước khi khóa tài khoản: người này đang giữ bước duyệt / chứng từ chờ duyệt nào | **Làm dở.** Đã tự khóa khi nghỉ việc (bao-CR-400), có `PATCH /approval/tasks/{id}/reassign` cho từng việc. **Thiếu** màn liệt kê việc treo trước khi khóa. `_only_active_employees` bỏ người đã nghỉ khỏi việc MỚI, nhưng việc ĐANG treo thì vẫn nằm đó | Cao |
| **U2** (đúng như đặc tả) | Mật khẩu tạm sinh ngẫu nhiên, hiện một lần, bắt đổi ở lần đăng nhập đầu; không gán vai trò | **Lệch đặc tả.** HR tự gõ mật khẩu; hệ gán vai trò mặc định «Nhân sự» (CR-037); không thấy cờ bắt đổi mật khẩu (`must_change`…) | Trung bình. Cần chốt lại nên giữ cách hiện tại hay làm theo đặc tả |
| **C5** In «Phiếu thông tin nhân viên» BM00../QT01/NS | Bản in theo khuôn công ty | **Chưa bắt đầu.** Không có route hay trang in nào cho nhân sự; «QT01» chỉ xuất hiện trong chú thích `contact_model.py` | Trung bình (Đợt 4) |
| **C6** tự khai đầy đủ + HR duyệt | Nhân viên tự điền thông tin cá nhân, Nhân sự duyệt | **Làm dở.** Mới mở nhóm LIÊN HỆ, áp ngay, không duyệt (bao-CR-508). Các nhóm cá nhân / giấy tờ / ngân hàng chưa có luồng tự khai | Thấp–TB (giai đoạn 2) |
| **C7** cơ chế che khi xuất | Che cột nhạy cảm nếu sau này thêm cột vào bộ xuất | **Chưa cần, chưa làm.** Bộ cột xuất hiện không có trường nhạy cảm, nhưng chưa có cơ chế che, thêm cột là lộ | Thấp, làm ngay khi đụng `headers_map` / `cols` |
| V0-2 phần còn lại | CSV nhân sự vẫn gác `employee.read` thay vì `export` («sẽ chuẩn hoá ở Pha C») | Làm dở | Trung bình (ai đọc được thì kéo được cả bảng CSV) |
| `extra_fields` | Ô JSON tùy biến | Backend có, **không có ô nhập** ở frontend-v2 (chỉ có trong `types/employee.ts`) | Thấp |
| **V1-5** Hợp đồng lao động + cảnh báo hết hạn | Có tab HĐLĐ trên hồ sơ | **Chưa bắt đầu.** `modules/contract` là hợp đồng NCC/khách hàng, không phải HĐLĐ | **Cao** trong lộ trình (rủi ro pháp lý, «Bậc 2») |
| **V1-8** Quyết định điều chuyển / bổ nhiệm (một phiếu nhiều người, hiệu lực từng dòng) + tab Lịch sử điều chuyển | | **Chưa bắt đầu** (kiêm nhiệm đã có riêng qua CR-167, nhưng không có phiếu quyết định / lịch sử) | Trung bình |
| V2-1 Onboarding / Offboarding | | Chưa bắt đầu | Thấp |
| V2-2 Quyết định thôi việc + bàn giao | | Chưa bắt đầu (phụ thuộc V0-4) | Thấp |
| V2-3 Tài sản | | Chưa bắt đầu (grep `asset` không ra) | Thấp |
| V2-4 Chấm công (ca, phân ca, bảng công, bổ sung công, tăng ca) | | Chưa bắt đầu (grep attendance/timesheet/cham_cong không ra). Còn chờ quyết định C2 | Chờ quyết định |
| V2-5 Các quyết định nhân sự khác | | Chưa bắt đầu | Thấp |
| V2-6 Sơ đồ tổ chức vẽ từ dữ liệu | | Chưa bắt đầu (dữ liệu nền đã đủ: `Department.parent`, `Employee.manager_id`) | Trung bình, rẻ |
| V3-1 Lương / PAY phiếu lương điện tử | | **Chưa bắt đầu.** `backend/app/modules/payroll/` chỉ còn `__pycache__` (git không theo dõi tệp nào, không có commit nào) | Theo lộ trình: vòng 3 |
| V3-2…V3-4 Đánh giá, Tuyển dụng, Bảo hiểm | | Chưa bắt đầu | Vòng 3 |
| Nghỉ phép: `require_attachment` | Công tắc «Bắt buộc đính kèm» của loại nghỉ | **Hiện trên form nhưng không chạy.** `leave-type-crud.tsx:334` có công tắc; `leave/request_service.py` không kiểm cờ này lúc gửi duyệt | Trung bình (mục 4) |
| Nghỉ phép: điều kiện rẽ nhánh chỉ thấy loại CHÍNH | | Hạn chế đã biết, còn nguyên (`approval_bridge.py:53-63`) | Thấp |
| Nghỉ phép: báo cáo đối chiếu trước/sau kết sổ | | Chưa có (chỉ có câu đếm dòng) | Thấp |
| Nghỉ phép: dấu «Quá hạn», «Bấm thay ‹tên›» trên bảng | | Cố ý bỏ (duoc-CR-323); cờ backend vẫn gửi | Không cần |
| Đặt phòng họp (§7 «cố ý chưa làm») | Đặt lặp hằng tuần, đặt thiết bị, xác nhận tham dự, xem cả tuần, kéo sang ngày khác | Chưa bắt đầu | Thấp (đặt lặp là cái đáng làm nhất) |
| NFR-02 2FA cho vai trò nhân sự / quản trị | Lộ trình `10-lo-trinh` ghi «phải bổ sung trước khi Nhân sự có dữ liệu thật» | Chưa thấy mã TOTP / 2FA (chưa xác minh kỹ) | **Cao** nếu giữ cam kết đó |
| Lập chỉ mục RAG bài HDSD «Chức vụ & Hồ sơ nhân sự», đưa bài lên dev/prod | §7.7 ghi là việc còn treo | Chưa xác minh | Thấp |

---

## 3. CHỖ TÀI LIỆU LỆCH MÃ NGUỒN (cần cập nhật tài liệu)

1. **`01-ho-so-nhan-su.md` header + §7**: ghi «Đợt 1 + Đợt 2 xong», Đợt 3 chưa đánh dấu gì. Thực tế Đợt 3 đã xong **một phần**: U1 (thẻ tài khoản + phiên), U3 tự khóa khi nghỉ việc (bao-CR-400), U4, U5; U2 làm theo cách khác. K3 thì chưa. Nên thêm §7.10 ghi rõ phần nào có, phần nào chưa.
2. **§4 «Không lấy: phòng ban kiêm nhiệm, để dành cho V1-8»**: kiêm nhiệm đã làm từ CR-167 (25/08, **trước** bản 1.0 của tài liệu) qua `tab_employee_department`. Tài liệu nói chưa có, mã đã có.
3. **§6 U2 «KHÔNG gán vai trò»**: mã gán vai trò mặc định «Nhân sự» khi tạo tài khoản (CR-037, `set_password`). Một trong hai phải đổi.
4. **§6 U2 «mật khẩu tạm ngẫu nhiên, bắt đổi lần đầu»**: chưa có. Mã đang để HR đặt mật khẩu.
5. **Hint ô «Quản lý trực tiếp»** (`employee-tab-general.tsx:333`: «Người ký duyệt đơn từ của nhân viên này. Bỏ trống thì đơn chuyển cho trưởng bộ phận») và §7.5 mô tả như đã chạy. Thực tế K3 chưa làm: nhân viên đã có quản lý thì đơn **vẫn** đi trưởng bộ phận.
6. **`17-nghi-phep.md` §10 «Những thứ CHƯA có»** đã cũ:
   - «Đính kèm trên đơn»: tệp đính kèm **đã có** (bao-CR-505). Nhưng cờ `require_attachment` vẫn chưa nối vào lúc gửi duyệt, nên ghi lại cho đúng.
   - «Danh sách bàn giao, form v2 chưa dựng ô nhập»: **đã có** `LeaveHandoverEditor` trong form.
   - «Báo cáo / thống kê nghỉ phép, chưa dựng màn riêng»: **đã có** hai báo cáo «Tình hình nghỉ phép» và «Quỹ phép năm» (duoc-CR-548).
   - Header bản 1.3 (08/09) chưa ghi CR-505/506/548. §7.2 ghi «nút In đơn của đơn đã duyệt», nhưng bao-CR-506 đã mở in cho cả Nháp / Chờ duyệt / Trả về.
7. **CLAUDE.md gốc, mục «HỒ SƠ NHÂN SỰ»**: ghi «Đợt 1/4… chưa có màn hình nào ở frontend-v2 (đó là Đợt 2)». Câu này đã hết hạn: ngay bên dưới đã có đoạn Đợt 2 (CR-315). Câu mở đầu cần sửa.
8. **`10-de-xuat-ap-dung.md` / `10-lo-trinh-phat-trien-hrm.md`**: không có cột trạng thái. V0-1, V0-3, V1-1…V1-4, V1-6, V1-7 đã xong nhưng tài liệu không phản ánh. Nên thêm bảng trạng thái hoặc trỏ sang tài liệu này.
9. **`01-ho-so-nhan-su.md` nguồn đối chiếu** trỏ `../tham-khao-hrm/` (đúng, vì thư mục ở `doc/erp/tham-khao-hrm/`). Riêng prompt / tài liệu khác nhắc `doc/tham-khao-hrm/` là sai đường dẫn.
10. Sổ `nhat-ky-task.md`: bao-CR-505 và bao-CR-508 vẫn `status: dang-lam`. Mã đã commit và lên dev từ 28/09; chỉ còn thiếu bước bấm thử trên trình duyệt. Cần chốt lại hoặc ghi rõ việc con «bấm thử».

---

## 4. Rủi ro / lỗ hổng thấy khi đọc

1. **Giao diện hứa một luồng duyệt không tồn tại (K3).** HR gán «Quản lý trực tiếp» và tin đơn sẽ đến người đó, nhưng `approver_resolver` không đọc `Employee.manager_id`. Đơn vẫn đi trưởng bộ phận và không có gì báo. Đúng loại lỗi «chạy sai đường một cách im lặng» mà chính §2 cảnh báo.
2. **Cờ «Bắt buộc đính kèm» của loại nghỉ là cờ chết.** Người quản trị bật lên cho «Nghỉ ốm», nhân viên vẫn gửi đơn không có giấy khám bệnh mà không bị chặn. Cùng họ với lỗi «lời hứa chưa từng chạy» đã ghi ở §7.7.
3. **Nhật ký hệ thống chưa che giá trị nhạy cảm của hồ sơ.** `core/logging_policy.py` chỉ che theo tên khóa mật khẩu / token (`SENSITIVE_BODY_KEYS`, `SENSITIVE_COLUMNS`, `SENSITIVE_KEY_MARKERS`).
   - `tab_request_log.request_body` của `PATCH /api/employees/{id}` lưu nguyên văn `bank_account_no`, `id_number`, `tax_code`… Ai có `audit.read`, hoặc **`setting.read` / `setting.write`** (luật lùi trong `system_log/controller.py` `_can_read_logs`), đều đọc được.
   - `tab_change_log` lưu giá trị trước/sau của các cột đó; ai có `change_log.read` đọc được.
   - Cả hai đường **không qua `employee_sensitive`**. Đường `/api/audit-logs` (dòng thời gian trên hồ sơ) thì an toàn: chỉ trả tên ô đổi, không trả giá trị.
   - Mức độ: trung bình (người đọc thường là quản trị), nhưng phá vỡ nguyên tắc «một luật che cho API, CSV, AI» của §5.2. Gợi ý: thêm 15 tên cột của `employee.sensitive.SENSITIVE_FIELDS` vào bộ che của `logging_policy` (cả body lẫn column). Chưa xác minh `build_detail` có lọc thêm gì không.
4. **Người nghỉ việc vẫn giữ việc duyệt đang treo.** Tài khoản bị khóa ngay, nhưng không có màn liệt kê / chuyển việc treo (V0-4). Phiếu kẹt cho tới khi có người tự đi `reassign` từng việc.
5. **CSV nhân sự gác bằng `read`, không bằng `export`** → ai xem được danh sách thì tải được cả bảng (trong phạm vi). Hiện chưa có cột nhạy cảm nên rủi ro thấp, nhưng trái QĐ-I4 / V0-2.
6. **U5 chỉ chặn ở tầng ứng dụng** (`tab_user.employee_id` có index, không unique). Hai lượt tạo đồng thời có thể ra hai tài khoản cho một nhân viên. Rủi ro thấp.
7. **Đặt lại mật khẩu**: chú thích trong `_block_set_password_out_of_scope` tự nêu lỗ còn mở. Ai có `employee.write` phạm vi «tất cả» đặt được mật khẩu của người mang quyền cao hơn (luật L2 chưa gắn), rồi đăng nhập bằng tài khoản đó. Là câu hỏi chính sách còn treo.
8. 2FA cho vai trò nhân sự / quản trị (NFR-02) chưa thấy, trong khi CCCD và ngân hàng đã nằm trong DB.

---

## 5. Câu hỏi chưa giải quyết

1. K3: làm ngay (thêm `APPROVER_DIRECT_MANAGER = 8` + nhánh suy), hay sửa hint giao diện cho đúng hiện trạng trong lúc chờ?
2. U2: giữ cách «HR đặt mật khẩu + vai trò mặc định Nhân sự», hay chuyển sang «mật khẩu tạm ngẫu nhiên + bắt đổi lần đầu + không vai trò» như đặc tả?
3. Có che 15 trường nhạy cảm trong nhật ký hệ thống (request body + change log) không, hay coi đó là quyền của quản trị?
4. Thứ tự tiếp theo của phân hệ: HĐLĐ (V1-5) trước, hay in phiếu C5 / màn kiểm tra V0-4 trước?
5. Chấm công (C2) và lương: đã có quyết định của lãnh đạo chưa? Trong mã chưa có dấu vết nào.
6. bao-CR-505 / bao-CR-508: đã bấm thử trên dev chưa, để đóng `dang-lam`?
7. 2FA (NFR-02): còn là điều kiện trước khi nhập dữ liệu nhân sự thật lên prod không? (Chưa xác minh kỹ phần xác thực.)

**Status:** DONE_WITH_CONCERNS
**Summary:** Hồ sơ nhân sự Đợt 1–2, Chức vụ, Kiêm nhiệm, Nghỉ phép, Đặt phòng họp và 3 báo cáo Nhân sự đã có trong mã. Đợt 3 chỉ xong một phần (thiếu K3, V0-4; U2 lệch đặc tả). Đợt 4 C5 chưa làm. Toàn bộ V1-5, V1-8, V2-x, V3-x (HĐLĐ, điều chuyển, sơ đồ tổ chức, chấm công, lương) chưa bắt đầu.
**Concerns:** Hint «Quản lý trực tiếp» và cờ «Bắt buộc đính kèm» hứa hành vi không chạy; nhật ký hệ thống lưu nguyên văn trường nhạy cảm, đọc được mà không cần `employee_sensitive`.

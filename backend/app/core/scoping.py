"""Lọc dữ liệu theo phạm vi — Lớp B (mô hình GRANT).

Mỗi vai trò của user là 1 grant: có quyền hành động + phạm vi riêng
(cấp bậc own/dept/company/all theo vai trò + chọn cụ thể công ty/phòng ban/nhân sự + loại trừ).
`apply_scope` = HỢP (OR) điều kiện của mọi grant có quyền `action` trên entity.

**B-07 — thiếu khai là CHẶN, không phải bỏ qua.** Trước đợt này `_role_scope_cond` trả `None`
cho entity vắng mặt trong `SCOPE_FIELDS`, mà `None` nghĩa là *thấy tất*. Mới khai 12/39 entity
nên 27 entity còn lại im lặng không lọc gì. Nay `SCOPE_FIELDS` phải khai **đủ mọi entity** — loại
nào cố ý không lọc thì khai thẳng là `PUBLIC`, kèm lý do — và entity lạ thì trả `false()`.
`test/backend/test_pham_vi_khai_du_b07.py` chốt con số ENTITIES == SCOPE_FIELDS, nên thêm entity mới vào
`core/permissions.ENTITIES` mà quên khai ở đây là **test đỏ**, không phải lỗ hổng lặng lẽ.
"""
import logging

from sqlalchemy import and_, exists, false, func, or_, select
from sqlalchemy.sql.elements import False_

from app.core.auth import get_perm_profile  # noqa: F401  (re-export tiện dùng)
from app.core.bom_content import CONTENT_ENTITIES
from app.core.item_role_limit import build_item_role_condition

log = logging.getLogger("app.scoping")


class _Public(dict):
    """Nhãn 'entity này CỐ Ý không lọc phạm vi' — khác hẳn với 'quên khai'.

    Kế thừa `dict` rỗng để mọi chỗ đang gọi `f.get("company")` chạy nguyên như cũ;
    phần phân biệt nằm ở `entity in SCOPE_FIELDS` chứ không ở giá trị.
    """


PUBLIC = _Public()

# Entity → tên cột theo từng chiều. Thiếu chiều nào = không lọc theo chiều đó.
#
# CR-086 — chiều phòng ban: `dept_id` là NGUỒN SỰ THẬT. `dept_name` chỉ còn là ĐƯỜNG LÙI cho
# phiếu cũ chưa điền lùi được id (`department_id = 0`), xem `_dept_match`. Entity nào khai cả
# hai thì bỏ `dept_name` đi là xong phần lùi — làm cùng lúc với việc xóa cột text (N-008).
#
# bao-CR-414 — chiều `handler_dept`: cột "phòng được nhờ xử lý" (`handler_dept_id`, 0 = chưa
# nhờ). Khai chiều này thì `_dept_match` coi phiếu thuộc phòng mình khi phòng lập phiếu HOẶC
# phòng được nhờ là phòng mình — cùng một chỗ, nên bậc `dept`, ô "Phòng ban được xem" và bậc
# `dept_proc` đều tự thấy phiếu được nhờ.
#  Entity có phạm vi *của mình* tính theo kho được giao làm thủ kho (bao-CR-810 cụm b, `catalog.warehouse_rules.keeper_scope_cond`).
KEEPER_SCOPED_ENTITIES = frozenset({"stock", "stock_doc"})

SCOPE_FIELDS = {
    "purchase_request": {"company": "company_id", "dept_id": "department_id",
                         "dept_name": "department", "handler_dept": "handler_dept_id",
                         "owner": "created_by"},
    "survey_request":   {"company": "company_id", "dept_id": "department_id",
                         "dept_name": "department", "handler_dept": "handler_dept_id",
                         "owner": "created_by"},
    "purchase_order":   {"company": "company_id", "dept_id": "department_id",
                         "dept_name": "department", "handler_dept": "handler_dept_id",
                         "owner": "created_by"},
    # bao-CR-414 GĐ4: công nợ + YCTT mang cột phòng ẩn (`department_id` = phòng xử lý đơn
    # lúc nợ sinh ra). Khai `dept_id` là đủ để `dept_proc` / `dept` / loại trừ phòng lọc được;
    # nợ cũ department_id = 0 nên người có bậc phòng KHÔNG thấy nợ cũ — cố ý, không backfill.
    "payable":          {"company": "company_id", "dept_id": "department_id", "owner": "created_by"},
    # Hợp đồng: neo theo PHÁP NHÂN ĐỨNG TÊN (`company_id`). Trước đây entity này không có
    # trong bảng nên `_role_scope_cond` trả None — ai có `contract.read` là đọc hợp đồng của
    # MỌI công ty, kể cả khi phạm vi vai trò đặt là `company`/`own`. KHÔNG có chiều phòng ban:
    # hợp đồng thuộc pháp nhân chứ không thuộc phòng nào.
    "contract":         {"company": "company_id", "owner": "created_by"},
    "payment_request":  {"company": "company_id", "dept_id": "department_id", "owner": "created_by"},
    "inventory":        {"company": "company_id"},
    "survey":           {"owner": "created_by"},
    "employee":         {"company": "company_id", "dept_id": "department_id", "self": "id"},
    "ticket":           {"company": "company_id", "owner": "created_by"},
    # Sổ văn bản: chỉ lọc theo pháp nhân sở hữu sổ. KHÔNG có chiều phòng ban —
    # quyền xem sổ cấp cho người đích danh qua tab_document_book_member.
    "document_book":    {"company": "company_id", "owner": "created_by"},
    # Văn bản: lọc theo pháp nhân BAN HÀNH + phòng chủ trì. `owner` là tài khoản
    # người tạo, không phải `owner_employee_id` (người chịu trách nhiệm nội dung)
    # — hai thứ khác nhau, người tạo hộ vẫn phải thấy phiếu mình vừa nhập.
    "document":         {"company": "company_id", "dept_id": "department_id",
                         "owner": "created_by"},
    #  Cây thư mục (phase 03, duoc-CR-475) — PUBLIC ở ĐÂY là cố ý và TẠM THỜI.
    #  `apply_scope`/`get_scoped` không được gọi trên `DocFolder` ở tầng
    #  `folder_controller.py` (nó không có cột `company_id` filter kiểu
    #  một-cột thông thường — mọi thư mục con kế thừa pháp nhân từ thư mục gốc
    #  qua CÂY, không phải qua một điều kiện SQL đơn). Lọc "thấy nhánh pháp
    #  nhân nào" + ACL từng thư mục nằm ở
    #  `doc_catalog/folder_tree_service._visible_folder_ids` — phase 04 sẽ thay
    #  thân hàm đó, KHÔNG sửa dòng PUBLIC này.
    "doc_folder":       PUBLIC,

    # ------------------------------------------------------------------ B-07
    # Từ đây xuống là 27 entity trước kia KHÔNG có mặt trong bảng này. Vắng mặt
    # không phải "không cần lọc" — nó là *thấy tất*, vì `_role_scope_cond` trả
    # `None`. Nay mỗi entity phải nằm ở đúng một trong hai nhóm dưới.

    # --- Nhóm 1: CÓ chiều thật, nay lọc thật ---
    # Pháp nhân: chiều của chính nó là `id`, không phải `company_id`.
    "company":          {"company": "id"},
    # Phòng ban: neo theo pháp nhân chủ quản. CẨN THẬN — `tab_department_company`
    # cho phép một phòng phục vụ nhiều pháp nhân, nên `company_id` ở đây chỉ là
    # pháp nhân CHÍNH. Ai cần "thấy phòng của mọi pháp nhân mình phục vụ" thì
    # dùng phần chọn đích danh (`_dept_include_cond`), đừng nới lỏng dòng này.
    "department":       {"company": "company_id", "owner": "created_by"},
    # Tài khoản: `tab_user` KHÔNG có `company_id` — chiều pháp nhân nằm ở nhân sự
    # gắn kèm. Chỉ khai `self` để `own` nghĩa là "tài khoản của chính tôi";
    # `dept`/`company` sẽ rơi xuống chặn, đúng ý: người xem hẹp không duyệt danh
    # sách tài khoản toàn hệ.
    "user":             {"self": "employee_id"},
    "approval_flow":    {"company": "company_id", "owner": "created_by"},
    "goods_receipt":    {"company": "company_id", "owner": "created_by"},
    "seal_request":     {"company": "company_id", "dept_id": "department_id",
                         "owner": "created_by"},
    #  duoc-CR-681: `company_alt` = cột pháp nhân THỨ HAI — phiếu chọn công ty khác công ty người tạo thì
    #  người phạm vi "Công ty" ở cả hai bên đều thấy (bậc Công ty + ô "chọn công ty" khớp một trong hai).
    "vehicle_booking":  {"company": "company_id", "company_alt": "requester_company_id",
                         "dept_id": "department_id", "owner": "created_by"},

    # --- Nhóm 2: CỐ Ý công khai (xem `PUBLIC`) ---
    # 2a. Dữ liệu gốc dùng chung MỌI pháp nhân. Sản phẩm và nhà cung cấp là chỗ
    # các phân hệ nối vào nhau bằng CHUỖI `product_code` / mã NCC (xem
    # `mo-hinh-du-lieu-san-pham.md`). Lọc chúng theo pháp nhân là cắt đứt chính
    # mối nối đó: đơn của công ty A trỏ vào mã sản phẩm do công ty B nhập.
    # Muốn giấu NCC thì tắt bằng QUYỀN `supplier.read`, không phải bằng phạm vi.
    #  duoc-CR-934: giới hạn theo loại hàng của từng người áp riêng ở `core/item_role_limit.py`, không phải bằng cột ở đây.
    "product":          PUBLIC,
    "supplier":         PUBLIC,
    # Dữ liệu thị trường BÊN NGOÀI (tờ khai hải quan GTT02, bao-CR-470): không thuộc
    # pháp nhân hay phòng ban nào của mình, ai được tick `customs_price.read` thì
    # thấy TOÀN BỘ (đại ca chốt 23/09/2026). Giấu thì tắt bằng quyền, không bằng phạm vi.
    "customs_price":    PUBLIC,
    #  Danh mục hóa chất theo văn bản — dữ liệu pháp lý chung, không thuộc pháp nhân nào.
    "customs_regulation": PUBLIC,
    #  Danh mục thuốc BVTV (duoc-CR-490) — dữ liệu tham khảo bên ngoài, cùng lý do.
    "customs_pesticide": PUBLIC,
    # 2b. Danh mục KHÔNG có chiều pháp nhân trong bảng. Đây là khoảng trống của
    # mô hình dữ liệu chứ không phải của tệp này — ngày nào thêm `company_id`
    # vào bảng nào thì đổi luôn dòng tương ứng ở đây.
    "warehouse":        PUBLIC,
    "unit":             PUBLIC,
    "item_group":       PUBLIC,
    "brand":            PUBLIC,
    #  Bốn danh mục nền của Văn thư: dùng chung cho mọi pháp nhân, không có cột
    #  nào để lọc. Tách khóa ra bốn cái là để phân quyền THEO MÀN HÌNH (CR-157),
    #  không đổi gì về phạm vi dữ liệu.
    "doc_type":         PUBLIC,
    "doc_template":     PUBLIC,
    "doc_numbering_rule": PUBLIC,
    "doc_link_rule":    PUBLIC,
    "security_level":   PUBLIC,
    "external_party":   PUBLIC,
    "seal_type":        PUBLIC,
    "vehicle":          PUBLIC,
    "driver":           PUBLIC,
    "help_article":     PUBLIC,
    "category_assignee": PUBLIC,
    "role":             PUBLIC,
    "setting":          PUBLIC,
    #  Danh mục quản trị, cố ý KHÔNG lọc theo `company_id` dù bảng có cột đó:
    #  cột ấy là bộ LỌC HIỂN THỊ lúc chọn hộp thư, còn chốt "ai gửi được danh
    #  nghĩa địa chỉ này" nằm ở bảng thành viên `tab_mailbox_member`.
    "mailbox":          PUBLIC,
    # 2c. Quyền HÀNH ĐỘNG, không có bảng nào để lọc. `report`/`backup` là ô tick
    # trong ma trận phân quyền; `payment`/`import` thì đến model cũng không có
    # (không một chỗ nào gọi `require("payment", ...)`) — khai ra đây để bài
    # kiểm ENTITIES == SCOPE_FIELDS khỏi phải chừa ngoại lệ, và để ai xóa chúng khỏi `ENTITIES`
    # thì thấy luôn là xóa được.
    "report":           PUBLIC,
    "backup":           PUBLIC,
    "import":           PUBLIC,
    "payment":          PUBLIC,
    # `assistant` là cổng require() thuần (chỉ ban lãnh đạo), không có bảng nào
    # để lọc theo dòng — dữ liệu bot đọc đã đi qua apply_scope của từng tool.
    "assistant":        PUBLIC,
    # Diễn đàn: ai thấy bài nào KHÔNG đi theo phạm vi RBAC mà theo luật audience
    # riêng (phòng ban / pháp nhân / public đóng băng trên từng bài — QĐ-D3),
    # viết thẳng trong WHERE của API feed. Entity này chỉ gác cổng kiểm duyệt
    # của `forum_admin` bằng require(), nên khai PUBLIC.
    "forum_post":       PUBLIC,
    # F13a: cùng lý do — box đợt đầu toàn PUBLIC (QĐ-D7a), ai thấy gì do luật
    # audience của API diễn đàn, entity chỉ gác CRUD cấu trúc của `forum_admin`.
    "forum_board":      PUBLIC,
    # Công việc (CR-216): phạm vi thật là "theo TƯ CÁCH THÀNH VIÊN của list",
    # không diễn đạt được bằng cột phòng ban/pháp nhân của khuôn `apply_scope`.
    # Khai PUBLIC ở đây là CÓ CHỦ Ý, kèm một nghĩa vụ bắt buộc:
    #
    #   ⚠️ MỌI query của `app/modules/work/` PHẢI tự lọc qua `visible_list_ids(...)`.
    #   Khai PUBLIC mà quên lọc là lộ sạch việc của cả công ty — đọc
    #   `doc/erp/cong-viec/tai-lieu-ky-thuat/04-phan-quyen.md` §2 trước khi viết endpoint đầu tiên.
    "work_task":        PUBLIC,

    # --- Nghỉ phép (CR-259) ---
    #  Đơn nghỉ khai CẢ `owner` LẪN `self`, và đó là điểm khác mọi entity phía
    #  trên. Lý do: một tờ đơn có HAI người dính tới nó — người NGHỈ
    #  (`employee_id`) và người LẬP (`created_by`, hành chính lập hộ là việc có
    #  thật). Chỉ khai `owner` thì người nghỉ ở phạm vi `own` không thấy đơn của
    #  chính mình; chỉ khai `self` thì người lập hộ nộp xong mất dấu tờ đơn.
    #  Nhánh `own` ở `_role_scope_cond` HỢP cả hai — xem ghi chú tại đó.
    "leave_request":    {"company": "company_id", "dept_id": "department_id",
                         "owner": "created_by", "self": "employee_id"},
    #  Phiếu nghỉ bù: cùng khuôn đơn nghỉ — người nghỉ (`employee_id`) và người lập (`created_by`).
    "leave_comp_request": {"company": "company_id", "dept_id": "department_id",
                           "owner": "created_by", "self": "employee_id"},
    #  Phiếu thanh toán nghỉ phép (duoc-CR-719): cùng khuôn — người nhận tiền (`employee_id`) và người lập (`created_by`).
    "leave_encashment": {"company": "company_id", "dept_id": "department_id",
                         "owner": "created_by", "self": "employee_id"},
    #  Quỹ phép KHÔNG có `owner`: `created_by` là người Nhân sự bấm nút cấp phát,
    #  lấy đó làm "của mình" thì nhân viên xem quỹ của chính họ lại không ra dòng
    #  nào. Chỉ `self` — `own` nghĩa là "quỹ của tôi".
    #  duoc-CR-757 (Q2): bảng quỹ phép không có cột phòng ban, nên bậc `dept` từng chỉ ràng công ty = cả công ty.
    #  `dept_via_employee` nối qua nhân sự: bậc `dept` (và ô "Phòng ban được xem" / loại trừ phòng) chỉ trúng người
    #  giữ quỹ có PHÒNG CHÍNH (`tab_employee.department_id`) nằm trong `dept_ids` của NGƯỜI XEM — danh sách đó đã gồm cả
    #  phòng kiêm nhiệm CỦA NGƯỜI XEM. Người phòng khác kiêm nhiệm vào phòng của mình thì KHÔNG hiện (cùng luật với
    #  `employee` khi không bật `include_concurrent`). Công ty ràng theo công ty hiện tại của nhân sự — xem
    #  `_dept_via_employee_cond`.
    #  ⚠️ Giới hạn đã biết (G3): bậc `company` vẫn ràng cột `company_id` của DÒNG quỹ (ảnh chụp lúc cấp), nên dòng quỹ
    #  cũ `company_id = 0` / lệch công ty hiện tại không hiện ở bậc công ty. Ngoài phạm vi CR-757; bậc `dept` đã tránh
    #  bằng cách ràng công ty hiện tại của nhân sự.
    "leave_balance":    {"company": "company_id", "self": "employee_id", "dept_via_employee": "employee_id"},
    #  Loại nghỉ: danh mục luật dùng chung MỌI pháp nhân, bảng không có cột nào
    #  để lọc. Ai được SỬA thì gác bằng quyền `leave_type.write`, không phải
    #  bằng phạm vi.
    "leave_type":       PUBLIC,
    #  Lịch lễ: bảng CÓ `company_id` nhưng cố ý không lọc theo nó — `0` ở đây
    #  nghĩa là "áp cho mọi pháp nhân", mà `company_id == <của tôi>` thì cắt mất
    #  đúng những dòng dùng chung ấy. Lọc đúng nằm ở `workday_service` (gộp dòng
    #  của pháp nhân mình VỚI dòng dùng chung), không diễn đạt được bằng khuôn
    #  một-cột của `apply_scope`.
    "holiday":          PUBLIC,
    #  Lịch làm việc: danh mục cấu hình lịch dùng chung; dòng gán trỏ đích ĐA HÌNH
    #  (cấp + id) nên khuôn một-cột của apply_scope không diễn đạt được; ai SỬA gác
    #  bằng work_schedule.write.
    "work_schedule":    PUBLIC,
    #  Lịch làm việc RIÊNG của nhân sự (duoc-CR-757 lượt 2): khóa này được kiểm trên HỒ SƠ NHÂN SỰ ĐÍCH của dòng gán, vì
    #  bảng gán lịch có đích đa hình (cấp + id) không lọc được bằng khuôn một-cột. ⚠️ Nên điều kiện phạm vi áp lên
    #  truy vấn `Employee` (`get_scoped(db, Employee, "work_schedule_personal", target_id, ...)`), KHÔNG áp lên bảng
    #  `tab_work_schedule_assignment` — ba cột dưới là cột của `tab_employee`, giống hệt khuôn khóa `employee`.
    #  Ô "Phòng ban được xem" của khóa này không mở xuyên công ty: xem `INCLUDE_DEPT_SAME_COMPANY`.
    "work_schedule_personal": {"company": "company_id", "dept_id": "department_id", "self": "id"},

    #  HỢP ĐỒNG LAO ĐỘNG (05/10/2026). `company_id` / `department_id` là SNAPSHOT lúc lập
    #  (HĐ thuộc phòng lúc ký); `self` = chính chủ HĐ (`employee_id`).
    #  ⚠️ CỐ Ý KHÔNG khai `owner` (`created_by`): dòng MỚI luôn mang `created_by = người lập`, nên
    #  phạm vi `own` kiểu owner sẽ cho MỌI người có quyền create lập HĐ cho nhân sự của BẤT KỲ pháp
    #  nhân nào (lộ CCCD / STK qua tệp .docx). Không có `owner` thì `own` rơi vào nhánh `self`:
    #  chỉ thấy HĐ của CHÍNH MÌNH (`employee_id == hồ sơ của tôi`; chưa gắn hồ sơ thì chặn hết);
    #  lập HĐ cho chính mình bị `service.create` từ chối riêng (403).
    "labor_contract":   {"company": "company_id", "dept_id": "department_id", "self": "employee_id"},
    #  Mẫu thuộc một pháp nhân, không có chiều phòng ban và KHÔNG khai `owner` (cùng lẽ trên: người
    #  tải mẫu lên pháp nhân nào cũng là `created_by` của dòng mới). Không `owner`, không `self` thì
    #  `own` rơi về `company` (nhánh `scope = "company"` ở `_role_scope_cond`): chỉ mẫu của pháp
    #  nhân MÌNH; chưa gắn pháp nhân thì chặn hết — không có đường nào thành "thấy tất cả".
    "labor_contract_template": {"company": "company_id"},

    # --- Đặt phòng họp (duoc-CR-279) ---
    #  Phiếu đặt khai CẢ `owner` LẪN `self`, cùng lẽ với đơn nghỉ phép: một phiếu
    #  có hai người dính tới nó — người ĐẶT (`requester_employee_id`, chủ trì) và
    #  người LẬP (`created_by`, thư ký đặt hộ). Chỉ khai một vế thì vế kia mất
    #  dấu phiếu ở phạm vi `own`.
    "room_booking":     {"company": "company_id", "dept_id": "department_id",
                         "owner": "created_by", "self": "requester_employee_id"},
    #  Danh mục phòng: bảng CÓ `company_id` nhưng cố ý không lọc theo nó — `0`
    #  nghĩa là "phòng dùng chung mọi pháp nhân", mà lọc `company_id == <của
    #  tôi>` thì cắt mất đúng những phòng dùng chung ấy. Lọc đúng nằm ở
    #  `service.list_availability` (gộp phòng của pháp nhân mình VỚI phòng dùng
    #  chung), không diễn đạt được bằng khuôn một-cột của `apply_scope`. Ai được
    #  SỬA thì gác bằng quyền `meeting_room.write`, không phải bằng phạm vi.
    "meeting_room":     PUBLIC,

    # --- Hồ sơ nhân sự mở rộng (08/09/2026) ---
    #  Cổng `require()` thuần: nó trả lời "được xem NỘI DUNG nhạy cảm hay
    #  không", còn "được xem HỒ SƠ NÀO" thì khóa `employee` phía trên đã trả lời
    #  rồi. Hai câu hỏi khác nhau, và cả hai đều phải qua — trưởng phòng có
    #  `employee.read` phạm vi *dept* mà thêm khóa này thì đọc được CCCD của
    #  phòng mình, không phải của cả công ty.
    #
    #  ⚠️ PUBLIC ở đây KHÔNG có nghĩa là dữ liệu công khai. Nghĩa là entity này
    #  không có bảng riêng để `apply_scope` lọc. Che nội dung nằm ở
    #  `modules/employee/sensitive.py`, và ai xóa dòng này thì đọc đó trước.
    "employee_sensitive": PUBLIC,

    #  Danh mục CHỨC VỤ (duoc-CR-320). Bảng CÓ `department_id` nhưng cố ý không
    #  lọc theo nó — `0` nghĩa là "chức vụ dùng chung mọi phòng ban", nên lọc
    #  `department_id == <phòng tôi>` cắt mất đúng những dòng dùng chung ấy
    #  (cùng bẫy đã ghi ở `meeting_room`). Danh mục này ai đọc cũng được, vì
    #  thiếu nó thì ô chọn chức vụ trên hồ sơ rỗng; ai được SỬA thì gác bằng
    #  `job_position.write`.
    "job_position":     PUBLIC,

    #  Danh mục LOẠI HỒ SƠ (16/09/2026). Không có chiều pháp nhân / phòng ban
    #  nào — một loại giấy tờ là một loại giấy tờ với cả công ty. Ai đọc cũng
    #  được, vì thiếu nó thì ô chọn loại trên màn hồ sơ rỗng sạch và người dùng
    #  đọc ra "công ty chưa khai loại nào" trong khi thứ họ gặp là 403 bị nuốt;
    #  ai được SỬA thì gác bằng `dossier_type.write`.
    "dossier_type":     PUBLIC,

    #  HỒ SƠ (16/09/2026) — **cột thật, KHÔNG PUBLIC**. Đây là chỗ khác căn bản
    #  với danh mục loại ngay trên: một loại giấy tờ là chuyện chung cả công ty,
    #  còn một bộ hồ sơ thì thuộc về một pháp nhân, một phòng và một người.
    #
    #  Khai cả `owner` LẪN `self` (khuôn của `leave_request`, CR-259): một bộ hồ
    #  sơ có HAI người dính tới nó — người LẬP (`created_by`, hành chính nhập
    #  hộ) và người PHỤ TRÁCH theo dõi (`owner_employee_id`). Cả hai đều phải
    #  thấy nó ở phạm vi "của mình", nếu không thì người được giao theo dõi hồ
    #  sơ lại không mở được chính hồ sơ ấy. Nhánh `own` của `_role_scope_cond`
    #  đã HỢP hai cột và tự chặn khi `employee_id = 0` — thiếu chốt đó thì
    #  `owner_employee_id == 0` trúng mọi hồ sơ CHƯA GẮN người phụ trách, tức là
    #  mở rộng phạm vi thay vì thu hẹp.
    "dossier":          {"company": "company_id", "dept_id": "department_id",
                         "owner": "created_by", "self": "owner_employee_id"},

    #  duoc-CR-784 — Giá bao bì: phạm vi theo PHÁP NHÂN, đo trên cột `company_id` của SỔ GIÁ (`ProductPriceLedger`) vì đó là
    #  bảng duy nhất mang giá vốn theo giao dịch. Định mức bao bì / báo giá / ngưỡng là danh mục dùng chung, không có
    #  cột pháp nhân — các đường CRUD của chúng gác bằng quyền hành động (`make_crud_router(scoped=False)`). Giá cũ /
    #  mới / min / max chỉ tính trên các dòng sổ giá người xem được thấy. Người xem toàn công ty để scope `all`.
    #  bao-CR-792 (27/11/2026): khóa `packaging_cost` tách thành mỗi màn một khóa. Năm khóa có GIÁ đo trên sổ giá như cũ
    #  (Báo giá VTBB đi cùng `packaging_price_list`, vẫn `scoped=False`). Ô chọn mã dùng chung nhiều màn lấy HỢP phạm vi
    #  của năm khóa này (`packaging_cost/last_prices_controller.shared_view_scope`).
    "packaging_impact":          {"company": "company_id"},
    "packaging_product_summary": {"company": "company_id"},
    "packaging_price_list":      {"company": "company_id"},
    "packaging_last_price":      {"company": "company_id"},
    "packaging_history":         {"company": "company_id"},
    #  Định mức bao bì: danh mục dùng chung MỌI pháp nhân, bảng `tab_packaging_bom` không có cột pháp nhân và màn này
    #  không hiện giá — không có gì để lọc theo dòng (trước bao-CR-792 CRUD của nó đã chạy `scoped=False`). Ai được XEM /
    #  SỬA gác bằng quyền hành động `packaging_bom.*`. KHÔNG đo trên sổ giá: khóa này trùng tên entity nhật ký
    #  `packaging_bom`, khai model sổ giá cho nó là `audit/controller._guard` đem id định mức đi soi trên bảng sổ giá.
    "packaging_bom":             PUBLIC,
    #  bao-CR-800: giá nguyên liệu (nhóm NL) đo phạm vi pháp nhân trên sổ giá như các khóa có giá ở trên.
    "packaging_material_price":  {"company": "company_id"},

    # --- Điểm cà phê × POS365 (doc/erp/diem-ca-phe/tai-lieu-ky-thuat/04-phan-quyen.md) ---
    #  Sổ điểm và thành viên khai `self` theo `employee_id` — "nhân viên chỉ thấy
    #  sổ của mình" là một phép áp scope, không phải một câu hứa (nghiệm thu 4 của
    #  `09` §11). KHÔNG khai `owner`: `created_by` của dòng sổ là người/task GHI hộ
    #  (0 = tự động), lấy đó làm "của mình" thì mọi dòng task tự ghi thành ví chung.
    "coffee_policy":    {"company": "company_id"},
    "coffee_member":    {"company": "company_id", "self": "employee_id"},
    "coffee_ledger":    {"company": "company_id", "self": "employee_id"},
    #  Đơn POS365 là dữ liệu vận hành/đối soát — lọc theo pháp nhân của quán;
    #  người thường không có grant nên không thấy gì (đúng ý).
    "pos_order":        {"company": "company_id"},

    # --- Phiên đăng nhập (bao-CR-395 / CR-312 P3b) ---
    #  Bảng `tab_login_session` chỉ có `user_id` — không cột công ty/phòng ban, và
    #  cố ý không nối sang nhân sự để lọc: một phiên thuộc về TÀI KHOẢN, không thuộc
    #  về phòng. Nên chỉ hai mức có nghĩa: `all` (quản trị / Nhân sự) và `own`
    #  (thiết bị của tôi). `dept` rơi về `own` theo nhánh chung của `_role_scope_cond`,
    #  `company` không có cột thì bị chặn — đúng ý, đừng khai thêm chiều cho có.
    "login_session":    {"owner": "user_id"},

    # --- Nhật ký hệ thống (bao-CR-407 / CR-312 P5) ---
    #  PUBLIC, và đó là một quyết định chứ không phải chỗ khai cho đủ. Nhật ký là
    #  thứ dùng để ĐI TRA SỰ CỐ: cắt nó theo phòng ban của người tra thì cú gọi
    #  cần nhìn nhất — lượt 403 của người ngoài phạm vi, lượt script chạy dưới
    #  `user_id = 0` — biến mất đúng lúc cần. Chốt là ở cửa: hai khóa này CHỈ cấp
    #  cho quản trị, còn ai muốn xem dòng thời gian của phiếu mình thì đi bằng
    #  `read` của phiếu đó và đã bị `apply_scope` lọc sẵn ở đó rồi.
    "audit":            PUBLIC,
    "change_log":       PUBLIC,

    # --- Sổ đồng bộ với hệ ngoài (P0 đặt xe) ---
    #  PUBLIC cùng một lý do với nhật ký hệ thống, và còn dứt khoát hơn: một dòng
    #  sổ đồng bộ nói về BẢN GHI CỦA BÊN KIA (`legacy_id`), lúc nó hỏng thì phía
    #  ERP thường CHƯA có bản ghi nào để mà xét công ty/phòng ban. Cắt theo phạm vi
    #  ở đây nghĩa là đúng những dòng lỗi nặng nhất thì không ai nhìn thấy.
    #  Chốt là ở cửa: khóa `sync_log` chỉ cấp cho quản trị hệ thống.
    "sync_log":         PUBLIC,
    "purchase_cost_type": PUBLIC,   # bao-CR-453 — danh mục dùng chung, không có chủ
    #  ai-CR-036: việc của bot không thuộc người, phòng hay pháp nhân nào — gác bằng khóa quyền.
    "agent_task":       PUBLIC,
    #  ai-CR-123: nhóm chat của bot không thuộc pháp nhân / phòng nào; người thường xem nhóm mình là thành viên (lọc ở
    #  `agent_hub/groups.can_read`), khóa `agent_group.read` mở MỌI nhóm cho người quản lý bot AI.
    "agent_group":      PUBLIC,
    #  ai-CR-132: chỉ là cờ "nhận bản sao tin vận hành" — không có dữ liệu để lọc.
    "agent_ops":        PUBLIC,
    #  bao-CR-621: BỘ skill thuộc pháp nhân + phòng CHỦ QUẢN — trưởng phòng (dept) soạn bộ của phòng mình.
    "ai_skill":         {"company": "company_id", "dept_id": "owner_department_id", "owner": "created_by"},
    #  ai-CR-212: phát / thu hồi khóa AI hộ — lọc trên HỒ SƠ NHÂN SỰ của chủ khóa (như `employee`).
    "ai_mcp_key_admin": {"company": "company_id", "dept_id": "department_id", "self": "id"},

    # --- Kế toán › Phân quyền kết nối (duoc-CR-805 P2) — bản gương VPN của webvpn ---
    #  Quyền / thiết bị / phiên (cả phiên app, cùng khóa `vpn_session`) lọc theo NHÂN SỰ ERP của người dùng webvpn, khuôn
    #  quỹ phép: `company_id` + `employee_id` là ẢNH CHỤP từ `tab_vpn_remote_user` mỗi lượt đồng bộ; bậc `dept` nối qua
    #  `tab_employee` lấy phòng HIỆN TẠI. Người webvpn chưa khớp nhân sự ERP (`employee_id = 0`) chỉ phạm vi `all` thấy.
    "vpn_access":       {"company": "company_id", "self": "employee_id", "dept_via_employee": "employee_id"},
    "vpn_device":       {"company": "company_id", "self": "employee_id", "dept_via_employee": "employee_id"},
    "vpn_session":      {"company": "company_id", "self": "employee_id", "dept_via_employee": "employee_id"},
    #  Máy chủ PUBLIC có chủ ý: một máy chủ dùng chung NHIỀU pháp nhân / phòng ban (qua `tab_vpn_link` kind 2), không có
    #  một cột nào để lọc. Chốt ở cửa: khóa `vpn_server` chỉ cấp cho kế toán trưởng / quản trị (nằm trong
    #  `_SYS_ENTITIES`); người chỉ có `vpn_access` thấy máy chủ qua cột của ma trận quyền, không qua khóa này.
    "vpn_server":       PUBLIC,
    # --- Kho cho Sản xuất gia công (bao-CR-810) ---
    #  Phiếu kho lọc theo pháp nhân đứng tên phiếu và người lập. Tồn, sổ kho và quyền xem tiền đo trên dòng tồn, theo
    #  pháp nhân sở hữu hàng. Danh mục kho vẫn PUBLIC (kho của nơi gia công không có pháp nhân).
    "stock_doc":        {"company": "company_id", "owner": "created_by"},
    "stock":            {"company": "company_id"},
    "stock_value":      {"company": "company_id"},
    #  phase-02 mục 11.5: quyền hủy phiếu chuyển hủy đo trên PHIẾU KHO theo pháp nhân đứng tên phiếu. Không có cột người lập:
    #  phạm vi *của mình* không có nghĩa, chỉ dùng công ty / tất cả.
    "stock_scrap":      {"company": "company_id"},
    #  duoc-CR-812: pháp lý sản phẩm — dữ liệu gốc dùng chung mọi pháp nhân (tên pháp lý gắn mã, mà mã là PUBLIC); giấu thì
    #  tắt bằng QUYỀN `legal_name.read` (chỉ `admin` có sẵn), không bằng phạm vi.
    "legal_name":       PUBLIC,
    "allowed_processor": PUBLIC,      # duoc-CR-939: cùng dữ liệu gốc với pháp lý, giấu bằng quyền
    #  duoc-CR-933: mỗi loại nội dung của định mức một khóa, lọc theo NGƯỜI LẬP bản. Định mức không có pháp nhân hay phòng ban nên chỉ
    #  còn ba mức: của tôi, của người được chọn (ô Nhân sự ở phạm vi tài khoản), tất cả.
    **{entity: {"owner": "created_by"} for entity in CONTENT_ENTITIES},
    #  duoc-CR-927: khóa của từng tab trang sản phẩm. Mã và định mức là dữ liệu gốc dùng chung nên cũng không lọc dòng.
    "bom_where_used":   PUBLIC,
    "product_purchase_history": PUBLIC,
    "product_history":  PUBLIC,
    "product_supplier_code": PUBLIC,
    "product_file":     PUBLIC,
    #  bao-CR-818: giấy phép của nơi gia công — hồ sơ của nhà cung cấp, mà nhà cung cấp là PUBLIC; không có pháp nhân để lọc dòng.
    #  Giấu bằng QUYỀN `supplier_license.read`.
    "supplier_license": PUBLIC,
    #  Yêu cầu và Đơn hàng sản xuất (hop-dong-api.md mục 3.2). Yêu cầu lọc như Yêu cầu mua hàng: công ty, phòng của người lập,
    #  người lập. Đơn lọc theo công ty của đơn và người lập. Đơn giá đo trên đơn, theo công ty (như `stock_value`).
    "production_request": {"company": "company_id", "dept_id": "department_id", "owner": "created_by"},
    "production_order":   {"company": "company_id", "owner": "created_by"},
    "production_price":   {"company": "company_id"},
}

#  duoc-CR-757 (N1): entity mà ô "Phòng ban được xem" phải AND thêm công ty HIỆN TẠI của người xem, vì id phòng có thể dùng
#  chung nhiều công ty (`tab_department.company_id = 0`). Để ngoài `SCOPE_FIELDS` vì bài canh BB-2 đòi mọi giá trị ở đó là
#  TÊN CỘT. (Entity khai `dept_via_employee` tự ràng công ty trong truy vấn con, không cần khai ở đây.)
INCLUDE_DEPT_SAME_COMPANY = frozenset({"work_schedule_personal"})


def _central_dept_expr():
    """Id phòng thu mua mặc định (bao-CR-524) dạng biểu thức SQL; danh mục chưa có mã đã cấu hình
    thì ra `-1` (không id nào khớp) chứ không ra NULL — NULL lọt vào `NOT (...)` của ô loại trừ là
    mất trắng mọi phiếu `handler_dept_id = 0`."""
    from app.core.central_purchasing import central_dept_id_subquery
    return func.coalesce(central_dept_id_subquery(), -1)


def _dept_match(model, f, dept_ids, dept_names, central_handler: bool = False, employee_company_ids=None):
    """Điều kiện "phiếu thuộc một trong các phòng này" — CR-086.

    Khớp bằng ID. Chỉ những phiếu KHÔNG điền lùi được id (`department_id = 0`, phòng đã đổi
    tên hoặc dữ liệu nhập tay) mới rơi về so tên, nên tên không bao giờ đè lên id. Xóa nhánh
    tên khi bỏ cột text (N-008). None = không có gì để so.

    bao-CR-524 — phòng thu mua mặc định (`PBA017` "Sản xuất -Thu mua") nay là phòng THẬT, và mọi
    phiếu không nhờ phòng nào mang `handler_dept_id` = id phòng đó. Nhánh "phiếu được nhờ" vì thế
    tách hai đường:
      · `central_handler=True` (chỉ bậc `dept_proc` — quản lý thu mua CỦA PHÒNG): phiếu thu mua
        mặc định xử lý cũng là việc của phòng đó, kể cả phiếu cũ còn `0`. Người `dept_proc` của
        phòng thu mua mặc định vì thế thấy phiếu thu mua chung — khách chốt, đúng ý.
      · còn lại (bậc `dept`, ô "Phòng ban được xem"): phòng thu mua mặc định KHÔNG được tính là
        "phòng được nhờ". Không có chốt này thì trưởng phòng "Sản xuất -Thu mua" (bậc `dept`)
        thấy — và duyệt bước 1 được — phiếu của MỌI phòng trong công ty.
    """
    col_id, col_name = f.get("dept_id"), f.get("dept_name")
    cs = []
    if col_id and dept_ids:
        cs.append(getattr(model, col_id).in_(list(dept_ids)))
    if col_name and dept_names:
        legacy = getattr(model, col_name).in_(list(dept_names))
        cs.append(and_(getattr(model, col_id) == 0, legacy) if col_id else legacy)
    # bao-CR-414: phiếu ĐƯỢC NHỜ cho phòng mình cũng là "phiếu thuộc phòng mình".
    col_handler = f.get("handler_dept")
    if col_handler and dept_ids:
        handler = getattr(model, col_handler)
        ids = list(dept_ids)
        central = _central_dept_expr()
        if central_handler:
            cs.append(handler.in_(ids))
            cs.append(and_(handler == 0, central.in_(ids)))   # "0" cũ = phòng thu mua mặc định
        else:
            cs.append(and_(handler.in_(ids), handler != central))
    via_employee = _dept_via_employee_cond(model, f, dept_ids, employee_company_ids)
    if via_employee is not None:
        cs.append(via_employee)
    if not cs:
        return None
    return or_(*cs) if len(cs) > 1 else cs[0]


def _dept_via_employee_cond(model, f, dept_ids, company_ids=None):
    """Điều kiện "dòng thuộc nhân sự có phòng ban nằm trong các phòng này" cho entity KHÔNG có cột phòng (duoc-CR-757).

    `f["dept_via_employee"]` = tên cột trỏ `tab_employee.id` (vd `employee_id` của quỹ phép). Phòng của nhân sự lấy từ
    HỒ SƠ HIỆN TẠI (`tab_employee.department_id`, chưa có lịch sử điều chuyển) — đúng cách báo cáo Quỹ phép nhóm theo phòng.
    Truy vấn con dùng BÍ DANH của `Employee`: truy vấn ngoài cũng có thể đang đọc `tab_employee` (công cụ trợ lý, danh
    sách ứng viên phân bổ) và SQLAlchemy sẽ tự "tương quan" mất bảng trong truy vấn con. Một câu SQL, không thêm truy vấn.

    `company_ids` (chỉ bậc `dept` truyền): thêm `tab_employee.company_id IN company_ids` NGAY TRONG truy vấn con — ràng
    công ty HIỆN TẠI của nhân sự chứ không phải cột công ty của dòng. Cột đó của quỹ phép chỉ là ảnh chụp lúc cấp quỹ
    (local: phần lớn dòng `company_id = 0` hoặc lệch công ty hiện tại), nên ràng nó làm mất quỹ của chính người phòng mình.
    Ràng ở đây còn cần vì id phòng có thể dùng chung nhiều công ty (`tab_department.company_id = 0`): chỉ so phòng là
    lọt người phòng cùng id ở công ty khác.
    None = entity không khai chiều này hoặc không có phòng nào để so (nơi gọi tự coi là chặn ở bậc `dept`).
    """
    col = f.get("dept_via_employee")
    if not col or not dept_ids:
        return None
    from sqlalchemy.orm import aliased

    from app.modules.employee.model import Employee
    emp = aliased(Employee)
    sub = select(emp.id).where(emp.department_id.in_(list(dept_ids)))
    if company_ids:
        sub = sub.where(emp.company_id.in_(list(company_ids)))
    return getattr(model, col).in_(sub)


def _handler_match(model, f, dept_ids):
    """Chỉ vế "phòng đang XỬ LÝ phiếu là phòng mình" của `_dept_match(central_handler=True)` — bao-CR-736.
    Phiếu cũ `handler_dept_id = 0` tính là của phòng thu mua mặc định. None = không có gì để so."""
    col = f.get("handler_dept")
    if not col or not dept_ids:
        return None
    handler = getattr(model, col)
    ids = list(dept_ids)
    return or_(handler.in_(ids), and_(handler == 0, _central_dept_expr().in_(ids)))


def _own_companies(profile: dict) -> list[int]:
    """Công ty TÍNH NHƯ của người này ở bậc `company` / `dept`: công ty chính + công ty kiêm nhiệm (loại Công ty).

    duoc-CR-756: `concurrent_companies` do `core/auth.get_perm_profile` dựng từ dòng hiệu lực + bật công tắc phạm vi
    quyền của CHÍNH người này nên danh sách không phình ngoài những công ty họ được giao. Hồ sơ quyền cũ trong cache
    chưa có khóa → chỉ công ty chính. Rỗng = chưa gắn pháp nhân và không kiêm nhiệm công ty nào.
    """
    out: list[int] = []
    for c in [profile.get("company_id"), *(profile.get("concurrent_companies") or [])]:
        if c and int(c) not in out:
            out.append(int(c))
    return out


def _company_in_cond(model, f, company_ids: list[int]):
    """Điều kiện "phiếu thuộc MỘT TRONG các công ty này" của một entity — khuôn dùng chung của bậc `dept` và `company`.

    Cột chính `company` + (nếu có) cột thứ hai `company_alt` (duoc-CR-681: phòng của phiếu đặt xe là phòng NGƯỜI
    TẠO, thuộc công ty người tạo — phiếu chọn công ty khác vẫn phải hiện với người cùng phòng). Một công ty thì giữ
    `==` (SQL của người không kiêm nhiệm không đổi), nhiều công ty mới dùng `IN`. None = entity không có cột công ty.
    """
    if not f.get("company") or not company_ids:
        return None

    def _match(column):
        return column == company_ids[0] if len(company_ids) == 1 else column.in_(company_ids)

    cond = _match(getattr(model, f["company"]))
    if f.get("company_alt"):
        cond = or_(cond, _match(getattr(model, f["company_alt"])))
    return cond


def approves_only_in_dept_proc(profile: dict, entity: str) -> bool:
    """Người này duyệt/điều phối `entity` CHỈ bằng bậc `dept_proc` (phòng tự mua) — bao-CR-414.

    Dùng để quyết định tự gán theo nhóm hàng có được RƠI VỀ bộ của phòng thu mua mặc định (bộ
    `category_assignee` của phòng PBA017, gồm cả dòng `0` cũ — bao-CR-524) hay không: quản lý thu mua của phòng chỉ dùng bộ riêng của phòng mình,
    rơi về bộ chung là đẩy việc của phòng nhà máy sang tay thu mua chung. Có thêm một grant
    `proc`/`all` có `approve` thì tra cả bộ chung như cũ.
    """
    seen_dept_proc = False
    for grant in profile.get("grants", []):
        perms = grant["perms"].get(entity)
        if not perms or not perms.get("approve"):
            continue
        if perms.get("scope", "all") == "dept_proc":
            seen_dept_proc = True
        else:
            return False
    return seen_dept_proc


def holds_handling_dept(profile: dict, entity: str, ticket, central_id: int = 0) -> bool:
    """Người này có đang là quản lý thu mua của PHÒNG ĐANG XỬ LÝ phiếu không — bao-CR-414 GĐ5.

    Dùng cho nút "Chuyển phòng xử lý" / "Trả về thu mua": chỉ phòng đang cầm phiếu (hoặc
    người có phạm vi toàn hệ) mới được đẩy đi. Grant `approve` bậc `proc`/`all` = toàn hệ;
    bậc `dept_proc` = phải trùng phòng đang xử lý (`handler_dept_id`).
    Bậc `dept` (trưởng phòng duyệt bước 1) và grant không có `approve` KHÔNG tính.
    `central_id` (bao-CR-524) = id phòng thu mua mặc định, để phiếu cũ còn `0` tính cho phòng đó.
    """
    from app.modules.category_assignee.service import handling_dept_of
    dept_ids = set(int(x) for x in (profile.get("dept_ids") or []) if x)
    current = int(handling_dept_of(ticket, central_id) or 0)
    for grant in profile.get("grants", []):
        perms = grant["perms"].get(entity)
        if not perms or not perms.get("approve"):
            continue
        scope = perms.get("scope", "all")
        if scope in ("proc", "all"):
            return True
        if scope == "dept_proc" and current and current in dept_ids:
            return True
    return False


def _emp_match(model, col_id: str, col_name: str, emp_id: int, emp_name: str):
    """Điều kiện "ô nhân sự này là mình" — CR-087, cùng khuôn với `_dept_match`.

    `tab_employee.full_name` KHÔNG duy nhất nên khớp bằng tên là cho người trùng tên thấy
    việc của nhau. Khớp bằng id; chỉ dòng chưa điền lùi được (`<col_id> = 0`) mới rơi về so
    tên. Xóa nhánh tên khi bỏ cột chuỗi (N-008). None = không có gì để so.
    """
    cs = []
    if emp_id:
        cs.append(getattr(model, col_id) == emp_id)
    if emp_name:
        cs.append(and_(getattr(model, col_id) == 0, getattr(model, col_name) == emp_name))
    if not cs:
        return None
    return or_(*cs) if len(cs) > 1 else cs[0]


def _proc_status_cond(model, statuses: list[str]):
    """Nhánh "nhặt việc" của bậc `proc` / `dept_proc`: phiếu ở các trạng thái sau duyệt.

    bao-CR-434 ĐẢO P1-1 (kế hoạch 12, CR-164): trước đây nhánh này AND thêm pháp nhân của
    người xem khi hồ sơ nhân sự đã gắn `company_id`. Đại ca chốt 21/09/2026: pháp nhân trên
    hồ sơ chỉ là chuyện pháp lý — phòng nhà máy (Dego Organic) mua cho nhiều công ty và ghi
    hóa đơn về công ty khác mình, nên điền ô Pháp nhân cho một người là họ MẤT phiếu của các
    công ty còn lại mà không ai được báo. Từ nay hồ sơ KHÔNG tự thu hẹp gì cả; muốn nhốt một
    tài khoản vào một pháp nhân thì khai tận tay ở ô "Chỉ trong công ty" của hộp thoại Phạm
    vi (`_explicit_cond`, chiều `company`) — giới hạn nào cũng phải là thứ quản trị nhìn thấy.
    """
    return getattr(model, "status").in_(statuses)


def _chan(entity, scope, user, reason):
    """Phạm vi hẹp nhưng không dựng nổi điều kiện → CHẶN, và nói ra vì sao — B-07.

    Trước đợt này mọi nhánh kiểu này đều lặng lẽ `return None`, mà `None` là *thấy tất*:
    phạm vi đặt hẹp bao nhiêu cũng vô nghĩa và không có một dòng log nào để biết. Dòng
    WARNING dưới đây chính là thứ để đi gom danh sách người bị ảnh hưởng — đừng bỏ nó khi
    dọn log, và khi thấy nó nổi lên thì việc phải làm gần như luôn là **sửa dữ liệu**
    (gắn pháp nhân/phòng ban cho nhân sự), không phải nới lại điều kiện ở đây.
    """
    log.warning("scope chan: entity=%s scope=%s user=%s — %s",
                entity, scope, getattr(user, "id", None), reason)
    return false()


def _role_scope_cond(model, entity, scope, user, profile, perms=None):
    """Điều kiện theo cấp bậc vai trò (own/dept/company/all). None = 'all' (không giới hạn).

    `perms` = bộ quyền của CHÍNH grant đang xét ({action: bool, scope}). Cần cho Duyệt
    dấu để tách Văn thư (grant company CÓ `write` → đóng dấu) khỏi Giám đốc (grant
    company CHỈ `read` → xem phiếu đã duyệt). Đọc `perms_union` toàn cục là sai: ai
    cũng có `write` phạm vi own (vai trò nền `employee`) nên Giám đốc bị nhận nhầm."""
    if scope == "all":
        return None
    # B-07: KHÔNG khai = CHẶN. Trước đây nhánh này trả `None` nên 27 entity vắng mặt trong
    # `SCOPE_FIELDS` được xem thoải mái bất kể phạm vi vai trò. Entity cố ý không lọc thì
    # phải khai thẳng là `PUBLIC` ở trên; rơi vào đây nghĩa là ai đó vừa thêm entity mới
    # vào `core/permissions.ENTITIES` mà quên khai (bài kiểm ENTITIES == SCOPE_FIELDS sẽ đỏ).
    if entity not in SCOPE_FIELDS:
        log.error("scope thieu khai: entity=%s chua co trong SCOPE_FIELDS — dang chan het", entity)
        return false()
    f = SCOPE_FIELDS[entity]
    if isinstance(f, _Public):
        return None
    company_id = profile.get("company_id") or 0
    #  KIÊM NHIỆM (CR-167) — người này có thể có chân ở NHIỀU phòng, phạm vi bậc
    #  "phòng ban" phải mở đủ cả. Lùi về phòng chính khi hồ sơ quyền chưa có
    #  danh sách (bản cache cũ còn sống trong 60 giây sau khi nâng cấp).
    dept_ids = [x for x in (profile.get("dept_ids") or []) if x] \
        or ([profile["dept_id"]] if profile.get("dept_id") else [])
    dept_names = [x for x in (profile.get("dept_names") or []) if x] \
        or ([profile["dept_name"]] if profile.get("dept_name") else [])
    #  KIÊM NHIỆM (duoc-CR-756) — hai loại dòng ĐỘC LẬP: phòng của công ty hiện tại đã nằm trong `dept_ids`; công ty
    #  kiêm nhiệm (`concurrent_companies`) chỉ được cộng ở bậc `dept` và `company` (xem `_own_companies`). `dept_proc`
    #  (và handler ĐMH) vốn KHÔNG ràng công ty (bao-CR-434) nên không cộng gì; `own` / `all` giữ nguyên.
    own_fallback = False   # `own` của entity không có cột chủ rơi về `company` — nhánh đó CHỈ dùng công ty chính

    # "Được giao": của mình HOẶC được phân bổ cho mình (áp cho PYC)
    # bao-CR-414 — "dept_proc" = đúng nhánh `proc` NHƯNG AND thêm "phiếu thuộc phòng mình"
    # (phòng lập phiếu hoặc phòng được nhờ, xem `_dept_match`). Người chưa gắn phòng thì CHẶN,
    # cùng luật với bậc `dept`.
    if scope in ("assigned", "proc", "dept_proc"):
        in_dept_proc = scope == "dept_proc"
        is_proc = scope in ("proc", "dept_proc")

        def _narrow_to_dept(cond):
            if not in_dept_proc:
                return cond
            dm = _dept_match(model, f, dept_ids, dept_names, central_handler=True)
            if dm is None:
                return _chan(entity, scope, user, "bac dept_proc nhung nhan su chua gan phong ban")
            return and_(cond, dm)

        if entity == "purchase_request":
            from app.modules.purchase_request.model import (STATUS_AFTER_APPROVE,
                                                            PurchaseRequestItem)
            conds = [model.created_by == user.id]
            if profile.get("employee_id"):
                conds.append(model.requester_id == profile["employee_id"])   # phiếu mình là người yêu cầu
            # "proc" (NV/Admin thu mua): thấy thêm MỌI phiếu đã duyệt để nhặt việc + phân bổ.
            # CR-034: gồm cả 'approved' (TP duyệt xong, ĐANG CHỜ ĐIỀU PHỐI) — thiếu trạng thái này
            # thì chính người phải điều phối lại không nhìn thấy phiếu.
            # Nhánh này CỐ Ý không lọc pháp nhân (bao-CR-434 đảo P1-1, xem `_proc_status_cond`):
            # nhà máy mua cho nhiều công ty; nhốt theo pháp nhân là việc của ô "Chỉ trong
            # công ty", không phải của hồ sơ nhân sự.
            # bao-CR-371: phải là CẢ vòng đời sau duyệt, không chỉ 2 mốc đầu. Liệt kê tay
            # ["approved","dispatched"] nghĩa là phiếu vừa chạy sang 'processing' là BIẾN MẤT
            # khỏi mắt chính người thu mua đang xử lý nó (mở link ra thì "Không tìm thấy"),
            # trừ khi tình cờ họ là người tạo / người yêu cầu / người được gán.
            if is_proc:
                conds.append(_proc_status_cond(model, list(STATUS_AFTER_APPROVE)))
            if profile.get("employee_id"):
                conds.append(model.assignee_id == profile["employee_id"])
            if profile.get("emp_code"):
                sub = select(PurchaseRequestItem.pr_id).where(PurchaseRequestItem.assignee == profile["emp_code"])
                conds.append(model.id.in_(sub))
            return _narrow_to_dept(or_(*conds))
        if entity == "survey_request":
            from app.modules.survey_request.model import SurveyRequestLine
            conds = [model.created_by == user.id]   # phiếu MÌNH tạo → thấy mọi trạng thái
            # "Việc thu mua của tôi" CHỈ áp cho phiếu ĐÃ DUYỆT (bỏ nháp/chờ duyệt/từ chối).
            # NSTM chỉ thấy phiếu khi CÓ DÒNG gán mã mình — việc khảo sát nằm ở DÒNG.
            # (Bỏ điều kiện theo `assignee_id` đầu phiếu: trường đó chỉ ghi 1 lần lúc duyệt và
            #  không đồng bộ khi đổi NSTM dòng → người cũ vẫn thấy phiếu không còn phần việc nào.)
            emp_id = profile.get("employee_id") or 0
            if emp_id:
                conds.append(model.requester_id == emp_id)   # phiếu mình là người yêu cầu → thấy mọi trạng thái
            if profile.get("emp_code"):
                code_sub = (select(SurveyRequestLine.survey_request_id)
                            .where(SurveyRequestLine.assignee == profile["emp_code"]))
                conds.append(and_(model.status.notin_(["draft", "submitted", "rejected"]),
                                  model.id.in_(code_sub)))
            if in_dept_proc:
                # bao-CR-414: quản lý thu mua CỦA PHÒNG phải thấy mọi YCBG của phòng mình từ lúc
                # gửi duyệt trở đi để duyệt + gán NSTM (bậc `proc` giữ nguyên: chỉ dòng gán mình,
                # vì thu mua chung có `pur_manager` bậc `all` lo phần duyệt). AND phòng ở dưới
                # khoanh lại đúng phòng mình.
                conds.append(model.status != "draft")
            return _narrow_to_dept(or_(*conds))
        if entity == "purchase_order":
            # ĐMH: thấy đơn MÌNH tạo HOẶC đơn có NSPT phụ trách = mình.
            # CR-087: khớp bằng `nspt_id`; tên chỉ còn là đường lùi cho đơn cũ (`nspt_id = 0`).
            conds = [model.created_by == user.id]
            if in_dept_proc:
                # bao-CR-736 (người chủ chốt 06/11): người mua của phòng tự mua (nhà máy) chỉ "nhặt"
                # đơn do CHÍNH PHÒNG MÌNH XỬ LÝ. Đơn phòng mình YÊU CẦU nhưng phòng thu mua chung xử lý
                # (vd PO00890: YCMH của Dego Organic, SX - Thu mua mua) KHÔNG còn hiện, trừ khi mình lập
                # đơn hoặc là NSPT. Trước đây nhánh này AND với `_dept_match` nên vế "phòng lập phiếu"
                # lọt cả đơn của thu mua chung. Người yêu cầu xem tiến độ ở YCMH của mình (không đổi).
                hm = _handler_match(model, f, dept_ids)
                if hm is None:
                    return _chan(entity, scope, user, "bac dept_proc nhung nhan su chua gan phong ban")
                from app.modules.purchase_order.model import STATUS_AFTER_APPROVE as PO_AFTER_APPROVE
                ec = _emp_match(model, "nspt_id", "nspt",
                                profile.get("employee_id") or 0, profile.get("emp_name") or "")
                if ec is not None:
                    conds.append(ec)
                return or_(*conds, and_(_proc_status_cond(model, list(PO_AFTER_APPROVE)), hm))
            if is_proc:
                # bao-CR-371: cùng lỗi với YCMH — nhận hàng xong (`partial`/`received`/
                # `completed`) thì đơn không được biến mất khỏi mắt người thu mua đang theo nó.
                from app.modules.purchase_order.model import STATUS_AFTER_APPROVE as PO_AFTER_APPROVE
                conds.append(_proc_status_cond(model, list(PO_AFTER_APPROVE)))
            ec = _emp_match(model, "nspt_id", "nspt",
                            profile.get("employee_id") or 0, profile.get("emp_name") or "")
            if ec is not None:
                conds.append(ec)
            return _narrow_to_dept(or_(*conds))
        if entity == "vehicle_booking":
            # Tài xế thấy phiếu ĐƯỢC PHÂN cho mình (nối qua Driver.user_id) + phiếu mình
            # tạo. Nhờ vậy nút Chấp nhận/Bắt đầu/Hoàn tất mới tới được đúng tài xế.
            from app.modules.vehicle_booking.model import Driver
            conds = [model.created_by == user.id]
            drv_sub = select(Driver.id).where(Driver.user_id == user.id)
            conds.append(model.assigned_driver_id.in_(drv_sub))
            # bao-CR-446: trước đây nhánh này `return` thẳng, bỏ qua `_narrow_to_dept`, nên
            # với đặt xe `dept_proc` == `assigned` (không khoanh phòng, không chặn người chưa
            # gắn phòng) — lệch với luật chung của bậc này ghi ở đầu khối. Nay đi qua cùng
            # một cửa với ba chứng từ thu mua: `assigned`/`proc` giữ nguyên, `dept_proc`
            # AND thêm "phiếu thuộc phòng mình".
            return _narrow_to_dept(or_(*conds))
        if in_dept_proc:
            # bao-CR-414: entity không phải chứng từ thu mua → `dept_proc` rơi về bậc `dept`
            # (thấy trong phòng mình), không rơi về `own` như `assigned`/`proc`.
            #  duoc-CR-757 (G1): entity `dept_via_employee` ràng thêm công ty HIỆN TẠI của nhân sự, như bậc `dept`.
            dm = _dept_match(model, f, dept_ids, dept_names,
                             employee_company_ids=_own_companies(profile) if company_id else None)
            if dm is None:
                return _chan(entity, scope, user, "bac dept_proc nhung nhan su chua gan phong ban")
            return dm
        scope = "own"   # entity khác chưa có phân bổ → coi như của mình

    if scope == "own" and entity in KEEPER_SCOPED_ENTITIES:
        #  bao-CR-810 cụm b (D13 / G5, A1 chốt 14/12/2026): tồn kho *của mình* = tồn ở kho được giao làm thủ kho; phiếu kho
        #  *của mình* = phiếu mình lập HỢP phiếu có kho đi hoặc kho đến là kho mình. Chưa được giao kho thì tồn rỗng, phiếu chỉ
        #  còn phiếu mình lập; KHÔNG lùi về phạm vi công ty.
        from app.modules.catalog.warehouse_rules import keeper_scope_cond  # nhập trong hàm: tránh vòng nhập

        from sqlalchemy import inspect as sa_inspect

        #  Tài khoản là bản ghi ORM còn gắn phiên: đọc id kho mình một lần. Đối tượng không ánh xạ (tài khoản giả của trợ lý,
        #  SimpleNamespace) hoặc đã tách phiên: lùi về câu đệ quy, không ném lỗi (bản rà cụm b lượt 4 N1).
        state = sa_inspect(user, raiseerr=False)
        session = state.session if state is not None else None
        return keeper_scope_cond(model, user.id, include_created=entity == "stock_doc", db=session)
    if scope == "own":
        if f.get("owner"):
            cond = getattr(model, f["owner"]) == user.id
            # Người YÊU CẦU cũng thấy phiếu của mình dù người khác (admin) tạo giùm
            rid = profile.get("employee_id") or 0
            if rid and hasattr(model, "requester_id"):
                cond = or_(cond, model.requester_id == rid)
            #  CR-259 — entity khai CẢ `owner` LẪN `self`: chứng từ có hai người
            #  dính tới nó, người LẬP và người CHỊU (đơn nghỉ phép: `created_by`
            #  và `employee_id`). Cả hai đều phải thấy nó ở phạm vi "của mình".
            #  Cùng ý với nhánh `requester_id` ngay trên, chỉ khác là tên cột do
            #  `SCOPE_FIELDS` khai chứ không đoán bằng `hasattr`.
            #  ⚠️ Chặn `rid = 0`: `employee_id == 0` sẽ trúng mọi dòng chưa gắn
            #  nhân sự, tức là mở rộng phạm vi thay vì thu hẹp.
            if rid and f.get("self"):
                cond = or_(cond, getattr(model, f["self"]) == rid)
            return cond
        if f.get("self"):   # entity không có owner (vd. employee) → chỉ chính mình
            #  ⚠️ CÙNG CHỐT `rid` với nhánh có `owner` ngay trên — B11/#21. Nhánh
            #  này trước đây so thẳng `== (employee_id or 0)`, nên tài khoản CHƯA
            #  GẮN hồ sơ nhân sự nhận điều kiện `<cột self> == 0`, mà `0` là đúng
            #  giá trị của MỌI dòng chưa gắn nhân sự: đặt phạm vi `own` trên
            #  `user` là thấy hết tài khoản chưa gắn nhân sự của cả hệ. Thiếu dữ
            #  liệu thì CHẶN, đúng tinh thần B-07 (và có một dòng log để đi tìm
            #  người phải gắn hồ sơ), chứ không nới ra.
            rid = profile.get("employee_id") or 0
            if not rid:
                return _chan(entity, scope, user, "tai khoan chua gan ho so nhan su")
            return getattr(model, f["self"]) == rid
        scope = "company"
        own_fallback = True   # vẫn là "của mình" — không cộng công ty kiêm nhiệm

    if scope == "dept":
        cs = []
        #  duoc-CR-756: công ty IN (chính, *kiêm nhiệm) AND phòng IN dept_ids. Chưa gắn pháp nhân chính thì không
        #  ràng công ty (như cũ) — công ty kiêm nhiệm không tự ràng thay.
        #  Entity khai `dept_via_employee` (quỹ phép): công ty KHÔNG ràng trên cột của dòng (ảnh chụp lúc cấp, hay lệch / bằng 0)
        #  mà ràng trên công ty hiện tại của nhân sự, trong `_dept_via_employee_cond`.
        via_employee = bool(f.get("dept_via_employee"))
        if f.get("company") and company_id and not via_employee:
            cs.append(_company_in_cond(model, f, _own_companies(profile)))
        if f.get("dept_id") or f.get("dept_name") or via_employee:
            dc = _dept_match(model, f, dept_ids, dept_names,
                             employee_company_ids=_own_companies(profile) if company_id else None)
            # Người dùng chưa gắn phòng nào → không có gì để so → không thấy gì. (Luật cũ so
            # `department == ""` nên cũng gần như không ra phiếu nào; ở đây nói thẳng ra.)
            cs.append(dc if dc is not None else false())
        elif f.get("owner"):
            cs.append(getattr(model, f["owner"]) == user.id)
        if not cs:
            return _chan(entity, scope, user, "entity khong co chieu phong ban lan chu so huu")
        return and_(*cs)

    if scope == "company":
        #  duoc-CR-756: công ty TÍNH NHƯ của người này = công ty chính + công ty kiêm nhiệm (loại Công ty); riêng nhánh
        #  `own` rơi về đây chỉ lấy công ty chính. Chưa gắn pháp nhân mà có công ty kiêm nhiệm thì dùng danh sách
        #  kiêm nhiệm (không chặn); không có gì cả thì chặn như cũ.
        companies = [company_id] if own_fallback and company_id else ([] if own_fallback else _own_companies(profile))
        #  DUYỆT DẤU — Văn thư / Giám đốc: MỘT phiếu gắn NHIỀU công ty (bảng nối
        #  `tab_seal_request_company`), nên lọc theo BẢNG NỐI chứ không theo cột
        #  `company_id` (công ty chính) — Văn thư của BẤT KỲ công ty nào trong danh
        #  sách đều thấy phiếu. Và chỉ thấy phiếu ĐÃ QUA TBP (Đã duyệt / Hoàn thành);
        #  phiếu nháp/chờ duyệt KHÔNG hiện. Subquery chạy được cả MySQL lẫn SQLite.
        #  `own`/`dept` KHÔNG chặn ở đây — nhánh chung phía trên đã đúng: `own` =
        #  người tạo ∨ người yêu cầu; `dept` = cùng công ty chính ∧ cùng phòng.
        if entity == "seal_request":
            from app.modules.seal_request.model import (SEAL_APPROVED, SEAL_COMPLETED,
                                                        SealRequestCompany as _SRC)
            approved = model.status.in_([SEAL_APPROVED, SEAL_COMPLETED])
            #  VĂN THƯ (có quyền `write`) — lọc theo BẢNG PHÂN CÔNG `tab_seal_clerk`,
            #  KHÔNG theo `company_id` hồ sơ: chỉ thấy phiếu MỘT công ty của công ty
            #  mình phụ trách; phiếu ĐA công ty chỉ về VĂN THƯ TỔNG (`is_head`).
            #  Chỉ dùng điều kiện SQL (không cần `db`) nên chạy cả MySQL lẫn SQLite.
            #  Văn thư = grant NÀY (phạm vi company) có `write`; Giám đốc = chỉ `read`.
            has_write = bool(perms and perms.get("write"))
            if has_write:
                from app.modules.seal_clerk.model import CLERK_ACTIVE, SealClerk
                emp_id = profile.get("employee_id") or 0
                if not emp_id:
                    return _chan(entity, scope, user, "van thu chua gan ho so nhan su")
                single = (select(_SRC.seal_request_id)
                          .group_by(_SRC.seal_request_id).having(func.count() == 1))
                #  Chỉ dòng phân công ĐANG HOẠT ĐỘNG mới nhận phiếu — Tạm dừng thì bỏ qua.
                my_companies = select(SealClerk.company_id).where(
                    SealClerk.employee_id == emp_id, SealClerk.is_head.is_(False),
                    SealClerk.company_id != 0, SealClerk.status == CLERK_ACTIVE)
                mine = select(_SRC.seal_request_id).where(_SRC.company_id.in_(my_companies))
                cond = and_(model.id.in_(single), model.id.in_(mine))
                multi = (select(_SRC.seal_request_id)
                         .group_by(_SRC.seal_request_id).having(func.count() > 1))
                head = select(SealClerk.id).where(
                    SealClerk.employee_id == emp_id, SealClerk.is_head.is_(True),
                    SealClerk.status == CLERK_ACTIVE)
                cond = or_(cond, and_(model.id.in_(multi), exists(head)))
                return and_(cond, approved)
            #  GIÁM ĐỐC (chỉ `read` phạm vi công ty) — giữ nguyên: thấy mọi phiếu đã
            #  duyệt có công ty MÌNH (hồ sơ) trong bảng nối, để giám sát toàn công ty.
            if not companies:
                return _chan(entity, scope, user, "nguoi dung chua gan phap nhan (company_id=0)")
            sub = select(_SRC.seal_request_id).where(_SRC.company_id.in_(companies))
            return and_(model.id.in_(sub), approved)
        if not f.get("company"):
            # Entity không có cột pháp nhân (vd. `survey`, `user`). Không có gì để lọc mà vẫn
            # trả None thì "company" hóa ra rộng bằng "all" — đúng lỗ N-14.
            return _chan(entity, scope, user, "entity khong co cot phap nhan")
        if not companies:
            # NGƯỜI DÙNG CHƯA GẮN PHÁP NHÂN. Cùng luật với nhánh `dept` ở trên (chưa gắn
            # phòng → không thấy gì): thiếu dữ liệu thì chặn, chứ mở toang là nguy hiểm hơn.
            # ⚠️ Trước khi đưa lên môi trường thật phải gắn `company_id` cho nhân sự — xem
            # phần B-07 trong `doc/erp/nen-tang/tai-lieu-ky-thuat/15-do-be-tong-nen-v2.md`, đã đếm sẵn số người dính.
            return _chan(entity, scope, user, "nguoi dung chua gan phap nhan (company_id=0)")
        return _company_in_cond(model, f, companies)

    return _chan(entity, scope, user, "pham vi la khong hieu duoc")


def _parse_int_values(entity, dim, box, values):
    """Lọc lấy giá trị SỐ trong một ô phạm vi, kêu lên khi gặp rác — B11/#34.

    `auth.py` CỐ Ý giữ nguyên chuỗi khi giá trị `dim=company` không phải số
    (`int(s.value) if (s.value or "").isdigit() else s.value`), nên một dòng
    `tab_user_scope` hỏng — gõ tay vào DB, nhập nhầm, hay dữ liệu di trú cũ — đi
    thẳng xuống đây. `int(v)` trần thì `ValueError` bay lên tận controller ⇒
    **500 ở MỌI màn danh sách** của riêng người đó, và họ không tự gỡ được vì
    màn nào cũng chết. Bỏ qua giá trị rác là cách duy nhất còn chừa đường vào để
    sửa dữ liệu; dòng WARNING (cùng khuôn `_chan`) là chỗ để đi tìm nó.
    """
    good, bad = [], []
    for v in values:
        try:
            good.append(int(v))
        except (TypeError, ValueError):
            bad.append(v)
    if bad:
        log.warning("scope gia tri khong phai so: entity=%s dim=%s o=%s — bo qua %r",
                    entity, dim, box, bad)
    return good


def _explicit_cond(model, entity, scopeconf, profile=None):
    """Điều kiện THU HẸP: include công ty/nhân sự + MỌI loại trừ (AND).
    Riêng 'Phòng ban được xem' (department include) = CỘNG THÊM → xử lý ở apply_scope.

    Chứng từ thu mua (có cột `handler_dept_id`) loại trừ theo PHÒNG XỬ LÝ — bao-CR-480, xem
    chú thích bên dưới. `profile` giữ trong chữ ký cho tương thích, nhánh hiện tại không cần."""
    f = SCOPE_FIELDS.get(entity) or {}
    cs = []
    for dim, col in (("company", f.get("company")), ("employee", f.get("owner"))):
        if not col:
            continue
        column = getattr(model, col)
        raw_inc = (scopeconf.get("inc") or {}).get(dim) or []
        raw_exc = (scopeconf.get("exc") or {}).get(dim) or []
        inc = _parse_int_values(entity, dim, "chon", raw_inc)
        exc = _parse_int_values(entity, dim, "loai tru", raw_exc)
        #  "Loại trừ công ty" CHỈ so cột chính (`company_id` = công ty chọn trên phiếu đặt xe), cố ý không so
        #  `company_alt`: loại trừ là thu hẹp, so cả hai cột là giấu luôn phiếu người công ty bị loại đặt hộ
        #  công ty được xem.
        if inc:
            #  duoc-CR-681: "chọn công ty" khớp cả cột pháp nhân thứ hai (vd công ty người tạo phiếu đặt xe).
            alt = getattr(model, f["company_alt"]) if dim == "company" and f.get("company_alt") else None
            cs.append(column.in_(inc) if alt is None else or_(column.in_(inc), alt.in_(inc)))
        elif raw_inc:
            #  Ô CHỌN có giá trị nhưng KHÔNG giá trị nào dùng được. Bỏ qua ô này
            #  là phạm vi NỞ ra đúng bằng bậc vai trò — ngược hẳn ý người khai.
            #  Chặn, cùng luật với `_chan`. (Ô LOẠI TRỪ toàn rác thì bỏ qua là
            #  đúng: cột số không bao giờ khớp một chuỗi rác, giữ hay bỏ đều
            #  không loại được dòng nào.)
            cs.append(false())
        if exc:
            cs.append(~column.in_(exc))
    # Phòng ban: include là CỘNG THÊM (xem `_dept_include_cond`), ở đây chỉ còn loại trừ.
    exc_ids = (scopeconf.get("exc") or {}).get("department") or []
    exc_names = (scopeconf.get("exc") or {}).get("department_name") or []
    if f.get("handler_dept"):
        # bao-CR-480 (đại ca chốt 24/09/2026): với chứng từ thu mua, "Loại trừ phòng ban"
        # so cột PHÒNG XỬ LÝ (`handler_dept_id`), không so phòng lập phiếu nữa. Bộ thu
        # mua chung trừ nhà máy vì thế: KHÔNG thấy phiếu nhà máy đang tự mua (kể cả phiếu
        # phòng khác nhờ nhà máy mua), nhưng THẤY phiếu nhà máy xin mà thu mua chung mua
        # (`handler_dept_id` = phòng thu mua mặc định, `0` cũ cũng vậy — bao-CR-524) — tức
        # thấy đúng việc của mình. Trước
        # đó loại trừ theo phòng lập nên quản lý thu mua chung không thấy đơn nhân viên
        # mình đang mua cho nhà máy, còn đơn nhà máy mua hộ phòng khác thì lại thấy.
        # Không có nhánh tên phòng: cột phòng xử lý luôn là id.
        exc = _parse_int_values(entity, "department", "loai tru", exc_ids)
        if exc:
            handler = getattr(model, f["handler_dept"])
            # bao-CR-524: loại trừ phòng thu mua mặc định thì loại cả phiếu cũ còn `0`.
            cs.append(~or_(handler.in_(exc), and_(handler == 0, _central_dept_expr().in_(exc))))
    else:
        dc = _dept_match(model, f, exc_ids, exc_names)
        if dc is not None:
            cs.append(~dc)
    return and_(*cs) if cs else None


def _dept_include_cond(model, entity, scopeconf, profile=None):
    """'Phòng ban được xem' → điều kiện CỘNG THÊM (OR với phạm vi vai trò). None = không chọn phòng nào.

    `department` = danh sách ID, `department_name` = tên tương ứng (chỉ để lùi cho phiếu cũ).
    Hai khóa này do `core/auth.py` dựng sẵn khi đọc `tab_user_scope`.

    duoc-CR-757 (N1): id phòng có thể dùng chung nhiều công ty (`tab_department.company_id = 0`), nên với hai loại entity
    ô này KHÔNG được mở xuyên công ty — ràng thêm công ty HIỆN TẠI của người xem (`_own_companies`):
      * entity khai `dept_via_employee` (quỹ phép): ràng `tab_employee.company_id` trong truy vấn con;
      * entity trong `INCLUDE_DEPT_SAME_COMPANY` (`work_schedule_personal`, đo trên hồ sơ nhân sự): AND cột công ty của
        chính entity đó.
    Người chưa gắn pháp nhân thì không có công ty nào để ràng (như nhánh `dept`). Entity khác giữ nguyên.
    """
    f = SCOPE_FIELDS.get(entity) or {}
    inc = (scopeconf.get("inc") or {})
    companies = _own_companies(profile) if profile and profile.get("company_id") else None
    cond = _dept_match(model, f, inc.get("department") or [], inc.get("department_name") or [],
                       employee_company_ids=companies)
    if cond is not None and companies and entity in INCLUDE_DEPT_SAME_COMPANY:
        cond = and_(cond, _company_in_cond(model, f, companies))
    return cond


def has_global_scope(profile: dict, entity: str, action: str) -> bool:
    """Người này có grant `action` trên `entity` với phạm vi **tất cả** không?

    Khác `scope_condition(...) is None` ở chỗ: hàm kia cần một `model` để dựng
    điều kiện SQL, mà có những thứ phải phân biệt "quản trị toàn hệ" hay không
    NHƯNG không gắn với bảng nào — điển hình là quyền **lập ủy quyền hộ người
    khác** và **bàn giao việc duyệt của người khác**.

    Dùng nó để mở ngoại lệ, đừng dùng để cấp quyền: nó chỉ trả lời "người này có
    phải quản trị toàn hệ trên khóa đó không", còn hành động có được phép hay
    không vẫn do `require(...)` gác ở tầng controller.
    """
    for grant in profile.get("grants", []):
        perms = grant["perms"].get(entity)
        if perms and perms.get(action) and perms.get("scope", "all") == "all":
            return True
    return False


def scope_condition(model, entity: str, user, profile: dict, action: str = "read", *,
                    include_concurrent: bool = False):
    """ĐIỀU KIỆN phạm vi (chưa gắn vào query nào) = HỢP các grant có `action` + chốt riêng của từng entity.

    Chốt riêng hiện có một: YCTT thanh toán nghỉ phép (duoc-CR-719, D1a) — số tiền ÷ số ngày = lương ngày nên
    phiếu đó chỉ thấy khi người xem CÒN có `leave_encashment.read` phủ phiếu nguồn. Gắn ở ĐÂY (một chỗ) vì
    `apply_scope`, `get_scoped` và danh sách người duyệt đều đi qua hàm này; chốt được AND vào kể cả khi phạm vi
    YCTT là "thấy tất cả" (`None`).

    `include_concurrent` (duoc-CR-755, Q1; chỗ ngồi theo hai loại dòng ở duoc-CR-756) — MẶC ĐỊNH TẮT, và chỉ có tác dụng
    khi `entity == "employee"` VÀ `action == "read"`: mở thêm HỒ SƠ của người có dòng kiêm nhiệm còn hiệu lực + bật
    công tắc mà "chỗ ngồi" của dòng nằm trong phạm vi người xem phủ (`concurrent_row_visible_condition`). Chỉ bật ở các đường ĐỌC hồ sơ một người; báo cáo, sơ đồ, xuất tệp, ghi giữ TẮT —
    bật mặc định là mọi báo cáo quân số tự kéo người công ty khác vào màn của phòng này (sai luật không đếm trùng).
    """
    cond = _grant_scope_condition(model, entity, user, profile, action)
    if include_concurrent and entity == "employee" and action == "read":
        cond = _or_concurrent_exists(model, cond, user, profile)
    if entity == "payment_request":
        from app.modules.payment_request.hr_payout_guard import payout_visibility_cond  # nhập trong hàm: tránh vòng nhập
        guard = payout_visibility_cond(model, user, profile)
        if guard is not None:
            return guard if cond is None else and_(cond, guard)
    return cond


def _employee_seat(company_col, department_col, employee_col):
    """Chỗ ngồi giả lập: lớp chỉ mang ba thuộc tính cột mà `SCOPE_FIELDS["employee"]` đọc (`company_id`,
    `department_id`, `id` — `id` ở đây là NHÂN SỰ nên trỏ cột nhân sự của dòng kiêm nhiệm).

    Nhờ đó MỌI luật bậc (dept / dept_proc / company / all, ô "Phòng ban được xem", loại trừ công ty) của phạm vi
    `employee` áp lên một cặp (công ty, phòng) bất kỳ mà không chép một dòng luật nào. Dựng mỗi lần gọi (lớp nhỏ, không
    tốn gì) vì cột có thể thuộc bí danh khác nhau.
    """
    return type("_EmployeeSeat", (), {"company_id": company_col, "department_id": department_col, "id": employee_col})


def concurrent_row_visible_condition(R, person_department_col, user, profile: dict, action: str = "read"):
    """Điều kiện SQL TRÊN dòng kiêm nhiệm `R` (lớp hoặc bí danh `EmployeeConcurrent`): người xem có phủ "chỗ ngồi" của
    dòng không (duoc-CR-756, thay `concurrent_row_scope_condition` cặp tự do của CR-755).

    = phạm vi `employee` của người xem áp lên chỗ ngồi của dòng:
      * `R.kind == 1` (Phòng ban): chỗ ngồi là (`R.department_id`, `R.company_id` = công ty chính lúc ghi);
      * `R.kind == 2` (Công ty B): chỗ ngồi là (phòng CHÍNH của người đó, B) HOẶC (mỗi phòng loại 1 hiệu lực + bật của
        chính người đó, B) — người kiêm nhiệm cả công ty B ngồi ở mọi phòng của họ, ở B.
    `person_department_col` = cột phòng chính của người đó ở câu hỏi bên ngoài (`Employee.department_id`).

    `None` = thấy tất cả; `false()` = không phủ gì. KHÔNG xét hiệu lực / công tắc của `R` — bên gọi tự AND
    `effective_filter` + `counts_scope` khi cần. Gọi `_grant_scope_condition` chứ không `scope_condition` để không
    đệ quy vào nhánh `include_concurrent`. Vẫn MỘT câu SQL (subquery tương quan), không thêm truy vấn.
    """
    from sqlalchemy.orm import aliased

    from app.core.hr_concurrent_codes import ConcurrentKind
    from app.modules.employee.concurrent_model import EmployeeConcurrent as EC

    own_seat_cond = _grant_scope_condition(_employee_seat(R.company_id, R.department_id, R.employee_id),
                                           "employee", user, profile, action)
    if own_seat_cond is None:
        return None   # bậc "thấy tất cả" không phụ thuộc chỗ ngồi
    if isinstance(own_seat_cond, False_):
        return own_seat_cond   # không grant nào cấp quyền này → không phủ chỗ ngồi nào

    #  Loại 2: phòng chính, hoặc một phòng loại 1 (hiệu lực + bật) của cùng người — bí danh D, ở công ty B.
    D = aliased(EC)
    primary_cond = _grant_scope_condition(_employee_seat(R.company_id, person_department_col, R.employee_id),
                                          "employee", user, profile, action)
    extra_cond = _grant_scope_condition(_employee_seat(R.company_id, D.department_id, R.employee_id),
                                        "employee", user, profile, action)
    via_dept_rows = exists().where(D.employee_id == R.employee_id, D.kind == ConcurrentKind.DEPARTMENT,
                                   D.counts_scope.is_(True), _effective_on(D), extra_cond)
    return or_(and_(R.kind == ConcurrentKind.DEPARTMENT, own_seat_cond),
               and_(R.kind == ConcurrentKind.COMPANY, or_(primary_cond, via_dept_rows)))


def _effective_on(alias):
    """`concurrent_service.effective_filter(hôm nay)` viết lại cho BÍ DANH `alias` của `EmployeeConcurrent` — MỘT định
    nghĩa "còn hiệu lực" cho hồ sơ quyền, danh sách và nhánh Q1 (không chép điều kiện ngày sang đây)."""
    from sqlalchemy import inspect
    from sqlalchemy.sql.util import ClauseAdapter

    from app.core.vn_time import vn_today
    from app.modules.employee.concurrent_service import effective_filter

    return ClauseAdapter(inspect(alias).selectable).traverse(effective_filter(vn_today()))


def _or_concurrent_exists(model, cond, user, profile: dict):
    """`cond OR EXISTS(dòng kiêm nhiệm hiệu lực + bật công tắc của hồ sơ này, ở chỗ ngồi người xem phủ)` — Q1, chỉ ĐỌC.

    Một subquery tương quan nằm trong cùng câu SQL: không N+1, không thêm truy vấn lúc dựng. `cond is None` (thấy
    tất) giữ nguyên; không phủ chỗ ngồi nào (`false()`) thì bỏ nhánh. Luật chỗ ngồi: `concurrent_row_visible_condition`.
    """
    if cond is None:
        return None
    from sqlalchemy.orm import aliased

    from app.modules.employee.concurrent_model import EmployeeConcurrent as EC

    R = aliased(EC)
    seat_cond = concurrent_row_visible_condition(R, model.department_id, user, profile, "read")
    if seat_cond is None or isinstance(seat_cond, False_):
        return cond   # không phủ chỗ ngồi nào (hoặc không xảy ra: thấy tất mà cond lại hẹp) → không mở thêm gì
    row_exists = exists().where(R.employee_id == model.id, _effective_on(R), R.counts_scope.is_(True), seat_cond)
    return or_(cond, row_exists)


def _grant_scope_condition(model, entity: str, user, profile: dict, action: str = "read"):
    """ĐIỀU KIỆN phạm vi (chưa gắn vào query nào) = HỢP các grant có `action`.

    Ba giá trị trả về, phân biệt rõ:
      * `None` — thấy TẤT CẢ, không lọc gì;
      * `false()` — không grant nào cấp quyền này, không thấy gì;
      * điều kiện — phạm vi thật.

    Tách khỏi `apply_scope` để chỗ nào cần **OR thêm** một nguồn quyền khác còn
    ghép được. Chỗ đang cần: văn bản được chia sẻ đích danh cho một người — văn
    bản đó nằm NGOÀI phạm vi vai trò của họ, mà `apply_scope` thì chỉ biết thu
    hẹp, không biết mở thêm.
    """
    conds = []
    for g in profile.get("grants", []):
        p = g["perms"].get(entity)
        if not p or not p.get(action):
            continue
        scopeconf = g.get("scope") or {}
        rc = _role_scope_cond(model, entity, p.get("scope", "all"), user, profile, perms=p)
        # 'Phòng ban được xem' = CỘNG THÊM vào phạm vi vai trò.
        # rc None (scope=all) → đã thấy hết, bỏ qua để không thu hẹp nhầm.
        dept_add = _dept_include_cond(model, entity, scopeconf, profile)
        base = or_(rc, dept_add) if (rc is not None and dept_add is not None) else rc
        ec = _explicit_cond(model, entity, scopeconf, profile)   # thu hẹp: company include + mọi loại trừ
        sc = _source_limit_cond(model, entity, g)                # vai giới hạn theo nguồn (plan Sản xuất điều 52)
        ic = build_item_role_condition(model, entity, g)         # chỉ một số loại hàng (duoc-CR-934)
        parts = [c for c in (base, ec, sc, ic) if c is not None]
        if not parts:
            return None           # grant này thấy tất cả → không lọc
        conds.append(and_(*parts))
    if not conds:
        return false()            # không grant nào cấp quyền này → không thấy gì
    if entity == "department" and action == "read":
        #  bao-CR-659: phòng DÙNG CHUNG (công ty chính = 0, 26/27 phòng trên prod) phục vụ cả
        #  tập đoàn. Thu hẹp theo công ty mà làm rơi chúng thì ô chọn phòng gần như rỗng — sự
        #  cố 23/10 ô Bộ phận thumua tự dính phòng AGC. Chỉ nới khi XEM; sửa / xóa phòng chung
        #  vẫn theo công ty chính như cũ.
        return or_(*conds, model.company_id == 0)
    return or_(*conds)


def _source_limit_cond(model, entity: str, grant: dict):
    """Điều kiện nguồn của grant có cờ `source_limit` trên vai (plan Sản xuất điều 55), `None` nếu không giới hạn."""
    from app.core.permissions import SOURCE_LIMITED_ENTITIES

    sources = grant.get("source_limit") if entity in SOURCE_LIMITED_ENTITIES else None
    col = getattr(model, "source_type", None)
    if not sources or col is None:
        return None
    return col.in_(sources)


def allowed_sources(profile: dict, entity: str, action: str) -> set[str] | None:
    """Các nguồn người dùng được làm `action` trên `entity`: `None` là không giới hạn (có ít nhất một grant không giới hạn
    nguồn), tập rỗng là không grant nào cấp. Dùng cho đường không đi qua phạm vi dòng (lập mới, ghi nhận đã chi)."""
    from app.core.permissions import SOURCE_LIMITED_ENTITIES

    out: set[str] = set()
    for g in profile.get("grants", []):
        p = g["perms"].get(entity)
        if not p or not p.get(action):
            continue
        sources = g.get("source_limit") if entity in SOURCE_LIMITED_ENTITIES else None
        if not sources:
            return None
        out.update(sources)
    return out


def not_deleted_cond(model):
    """Điều kiện "chưa xóa mềm" của model, hoặc `None` nếu model không có cột `is_deleted`.

    ai-CR-170: một chỗ chung cho mọi model gắn `SoftDeleteMixin` (và các model đã có sẵn
    cột `is_deleted` từ trước: YCMH, nghỉ phép, đặt phòng, duyệt dấu, đặt xe). Chỗ đọc
    thẳng không qua `apply_scope` thì gọi hàm này thay vì gõ tay `Model.is_deleted == False`.
    """
    col = getattr(model, "is_deleted", None)
    if col is None:
        return None
    return col == False  # noqa: E712 — SQLAlchemy cần so sánh ==, không dùng `is False`


def exclude_deleted(query, model):
    """Gắn điều kiện "chưa xóa mềm" vào query nếu model có cột `is_deleted`; không thì trả nguyên."""
    cond = not_deleted_cond(model)
    return query if cond is None else query.filter(cond)


def apply_scope(query, model, entity: str, user, profile: dict, action: str = "read", *,
                include_concurrent: bool = False):
    """Lọc query theo HỢP các grant có quyền `action` trên entity.

    ai-CR-170: model có cột `is_deleted` thì TỰ loại phiếu đã xóa mềm — kể cả khi phạm vi là
    "thấy tất" (`cond is None`). Phiếu đã xóa chỉ còn đọc được bằng truy vấn thẳng, cố ý
    (vd dọn dữ liệu, giữ mã không tái dùng).
    """
    query = exclude_deleted(query, model)
    cond = scope_condition(model, entity, user, profile, action, include_concurrent=include_concurrent)
    return query if cond is None else query.filter(cond)


def get_scoped(db, model, entity: str, oid: int, user, profile: dict, action: str = "read", *,
               include_concurrent: bool = False):
    """Lấy MỘT bản ghi, chỉ khi nó nằm trong phạm vi — trả `None` nếu không.

    Sinh ra cho các endpoint lấy/sửa/xóa một dòng: `db.get(Model, oid)` đi thẳng vào khóa
    chính nên bỏ qua sạch phần lọc phạm vi — danh sách giấu đúng, nhưng gõ thẳng id vào URL
    là ra. Nơi gọi cứ trả **404 "Không tìm thấy"** như với id không tồn tại: người ngoài
    phạm vi không cần biết bản ghi đó có thật hay không, và cũng không phải thêm mã lỗi mới.

    ai-CR-170: bản ghi đã xóa mềm (`is_deleted`) cũng trả `None` — cùng một cửa với
    `apply_scope`, để màn chi tiết không mở được thứ danh sách đã giấu.
    """
    cond = scope_condition(model, entity, user, profile, action, include_concurrent=include_concurrent)
    deleted = not_deleted_cond(model)
    if cond is None and deleted is None:
        return db.get(model, oid)
    parts = [c for c in (cond, deleted) if c is not None]
    return db.query(model).filter(model.id == oid, *parts).first()

"""Tạo bảng + seed dữ liệu khởi tạo (idempotent). Chạy: python -m app.seed

NGUYÊN TẮC: seed chạy TỰ ĐỘNG mỗi lần api khởi động (start.prod.sh / start.sh) nên nó chỉ được
THÊM dữ liệu còn thiếu, TUYỆT ĐỐI không ghi đè dữ liệu người dùng đã sửa (phân quyền vai trò,
danh mục, NCC...). Mọi khối ghi đè phải đặt sau cờ FORCE_SYNC (biến .env SEED_FORCE_SYNC).
"""
import json
import logging
import os

from app.core.auth import hash_password
from app.core.base_model import Base
from app.core.bom_content import CONTENT_ENTITIES, EXTRA_ENTITIES
from app.core.config import settings
from app.core.database import SessionLocal, engine
from app.core.permissions import ACTIONS, ENTITIES
from app.core.product_codes import ItemRole

# Import tất cả model để metadata biết các bảng
from app.modules.attachment.model import FileLink, StoredFile  # noqa: F401
from app.modules.audit.model import AuditLog  # noqa: F401
from app.modules.catalog.model import (Brand, ItemGroup,  # noqa: F401
                                       Unit, Warehouse)
from app.modules.company.model import Company
from app.modules.department.model import Department, DepartmentCompany
from app.modules.doc_catalog.book_model import DocumentBook
from app.modules.doc_catalog.model import DocType, ExternalParty
from app.modules.doc_catalog.security_level_model import SecurityLevel
from app.modules.employee.model import Employee
from app.modules.product.model import Product
from app.modules.purchase_request.model import (PurchaseRequest,  # noqa: F401
                                                PurchaseRequestItem)
from app.modules.purchase_order.model import (PurchaseOrder,  # noqa: F401
                                              POItem, PODelivery)
from app.modules.goods_receipt.model import GoodsReceipt  # noqa: F401
from app.modules.inventory.model import Inventory, InventoryMove  # noqa: F401
from app.modules.payable.model import Payable  # noqa: F401
from app.modules.payment_request.model import (PaymentRequest,  # noqa: F401
                                               PaymentRequestLine)
from app.modules.role.model import Permission, Role
from app.modules.supplier.model import Supplier
from app.modules.survey.model import (Survey, SurveyProductLine,  # noqa: F401
                                      SurveySupplierLine)
from app.modules.user.model import User, UserRole
from app.seed_data.document_phase1 import (ALL_DOC_TYPES, DOC_TYPE_LINK_RULES,
                                          SECURITY_LEVELS,
                                           DEPARTMENT_DOCUMENT_CONFIG,
                                           DOCUMENT_COMPANIES)
from app.modules.notification.model import Notification, EmailLog  # noqa: F401
from app.modules.report_access.seed_defaults import ensure_report_access_defaults
from app.modules.labor_contract.variable_seed import ensure_system_variables
from app.modules.production.dept_seed import ensure_production_depts
from app.modules.stock.reason_seed import ensure_stock_reasons


# Seed chạy MỖI LẦN api khởi động (start.prod.sh: alembic upgrade -> python -m app.seed -> uvicorn).
# Vì vậy seed CHỈ ĐƯỢC THÊM dữ liệu còn thiếu; mọi khối GHI ĐÈ dữ liệu đã có (ma trận quyền vai trò
# chuẩn, scope, hình thức thanh toán NCC) phải nằm sau cờ này, nếu không mỗi lần deploy sẽ xóa sạch
# phần admin chỉnh tay trên màn "Phân quyền".
# Bật 1 lần khi cố ý áp lại chuẩn: SEED_FORCE_SYNC=true trong .env -> restart api -> trả về false.
FORCE_SYNC = bool(getattr(settings, "SEED_FORCE_SYNC", False))


SAMPLE_COMPANIES = [
    ("DEGO", "CÔNG TY TNHH DEGO HOLDING", "1801722464"),
    ("IDA", "CÔNG TY TNHH XUẤT NHẬP KHẨU IDA GLOBAL", "0314562909"),
    ("ABA", "CÔNG TY TNHH SẢN XUẤT HÓA CHẤT ABA", "0316342296"),
]

SAMPLE_SUPPLIERS = [
    ("Cẩm Hùng", "CÔNG TY TNHH SẢN XUẤT THƯƠNG MẠI BAO BÌ CẨM HÙNG", "1801778241", "goods", "Công nợ 30 ngày", 0.08),
    ("Đông Tây", "CÔNG TY TNHH SẢN XUẤT BAO BÌ ĐÔNG TÂY", "0316254811", "goods", "Công nợ 30 ngày", 0.08),
    ("Mộc Ấn", "CÔNG TY TNHH QUẢNG CÁO MỘC ẤN", "0312214688", "goods", "Công nợ 30 ngày", 0.10),
    ("Mekong Logistics", "Mekong Logistics", "", "transport", "Công nợ 30 ngày", 0.08),
    ("Sang Giàu", "Vận chuyển Sang Giàu", "", "transport", "Công nợ 30 ngày", 0.0),
]

# Phòng ban mẫu (mã theo quy ước generate_code prefix "PBA": PBA001, PBA002…).
# Trưởng bộ phận để trống — gán trên UI vì phụ thuộc danh sách nhân sự thật.
SAMPLE_DEPARTMENTS = [
    ("PBA001", "Phòng Thu mua"),
    ("PBA002", "Phòng Kế toán"),
    ("PBA003", "Phòng Kinh doanh"),
    ("PBA004", "Phòng Kho vận"),
    ("PBA005", "Phòng Sản xuất"),
    ("PBA006", "Phòng Marketing"),
    ("PBA007", "Phòng Nhân sự - Hành chính"),
    ("PBA008", "Phòng Công nghệ thông tin"),
    ("PBA009", "Ban Giám đốc"),
]

# Phân công NSTM phụ trách theo phân loại VTBB — dữ liệu MẪU để thử màn
# /category-assignees (chỉ nạp khi bảng còn rỗng, xem seed_category_assignees).
# Tham chiếu bằng TÊN phân loại + MÃ nhân sự vì id khác nhau giữa các môi trường.
# Dự phòng để "" = phân loại đó chỉ có NSTM chính (chủ ý, để test cả 2 trường hợp).
SAMPLE_CATEGORY_ASSIGNEES = [
    # Nhóm chai / nắp / can — NSTM chính là nhân viên thu mua
    ("Chai Pet", "DEMO_PURCHASER", "DEMO_MANAGER_PURCHASE"),
    ("Chai Hdpe", "DEMO_PURCHASER", "DEMO_MANAGER_PURCHASE"),
    ("Chai Nhôm", "DEMO_PURCHASER", ""),
    ("Nắp Pet", "DEMO_PURCHASER", "DEMO_MANAGER_PURCHASE"),
    ("Nắp Hdpe", "DEMO_PURCHASER", ""),
    # Nhóm nhãn / tem — trưởng phòng thu mua ôm chính, nhân viên dự phòng
    ("Nhãn giấy", "DEMO_MANAGER_PURCHASE", "DEMO_PURCHASER"),
    ("Nhãn Decal", "DEMO_MANAGER_PURCHASE", "DEMO_PURCHASER"),
    ("Tem chống hàng giả", "DEMO_MANAGER_PURCHASE", ""),
    # Nhóm thùng / hộp carton
    ("Thùng carton 3 lớp", "DEMO_PURCHASER", "DEMO_MANAGER_PURCHASE"),
    ("Thùng carton 5 lớp", "DEMO_PURCHASER", "DEMO_MANAGER_PURCHASE"),
    ("Hộp carton 3 lớp", "DEMO_MANAGER_PURCHASE", ""),
    # Nhóm túi / màng / băng keo
    ("Túi PE (Túi nilong)", "DEMO_PURCHASER", "DEMO_MANAGER_PURCHASE"),
    ("Màng PE cuộn", "DEMO_PURCHASER", ""),
    ("Băng keo trong", "DEMO_MANAGER_PURCHASE", "DEMO_PURCHASER"),
    ("Vận chuyển", "DEMO_MANAGER_PURCHASE", ""),
]

SAMPLE_PRODUCTS = [
    ("THI0002", "Thùng IDA Chai Pet Vuông 35 450ml-500ml - Xanh lá", "Thùng", "Cái"),
    ("THC0003", "Thùng DC Chai Pet Vuông 35 450ml-500ml - Trắng viền đen", "Thùng", "Cái"),
    ("THC0004", "Thùng DC Chai Pet Tròn 43 450ml-500ml - Trắng", "Thùng", "Cái"),
    ("NL0001", "Nguyên liệu Vi lượng AV4", "Nguyên liệu", "Kg"),
]


def seed_demo_accounts(db, company_id):
    from app.modules.role.model import Role, Permission
    from app.modules.user.model import User, UserRole
    from app.modules.employee.model import Employee
    from app.core.auth import hash_password
    
    # Mapping tài khoản demo với vai trò chuẩn trong STD_ROLES
    demo_role_map = {
        "staff": "employee",                # DEMO_STAFF / staff@demo.com -> Nhân sự (chỉ tạo YCMH, KHÔNG xem ĐMH hay Báo cáo)
        "manager": "dept_head",              # DEMO_MANAGER / manager@demo.com -> Trưởng phòng (duyệt YCMH/YCBG)
        "purchaser": "pur_staff",            # DEMO_PURCHASER / purchaser@demo.com -> Nhân viên thu mua
        "manager_purchase": "pur_manager",  # DEMO_MANAGER_PURCHASE / manager_purchase@demo.com -> Quản lý thu mua
    }

    from app.core.auth import perm_cache_clear

    for code, role_code in demo_role_map.items():
        role = db.query(Role).filter(Role.code == role_code).first()
        if not role:
            continue

        emp_code = f"DEMO_{code.upper()}"
        emp = db.query(Employee).filter(Employee.code == emp_code).first()
        if not emp:
            emp = Employee(code=emp_code, full_name=role.name, company_id=company_id, position=role.name, is_active=True)
            db.add(emp)
            db.commit()
            db.refresh(emp)

        # Cập nhật tất cả tài khoản User liên kết với Employee demo này (cả dạng email staff@demo.com và DEMO_STAFF)
        users = db.query(User).filter((User.employee_id == emp.id) | (User.email == email) | (User.email == emp_code)).all() if (email := f"{code}@demo.com") else []
        for u in users:
            u.password_hash = hash_password("demo123")
            u.is_active = True
            db.commit()
            db.query(UserRole).filter(UserRole.user_id == u.id).delete()
            db.add(UserRole(user_id=u.id, role_id=role.id))
            db.commit()
            perm_cache_clear(u.id)

    # Đồng bộ mật khẩu các tài khoản test chuẩn (TESTREQ, DEMONV, DEMOTP, DEMOQL, DEMOAD, DEMOTP2, DEMOTP3)
    test_codes = ["TESTREQ", "DEMONV", "DEMOTP", "DEMOQL", "DEMOAD", "DEMOTP2", "DEMOTP3"]
    for tcode in test_codes:
        temp = db.query(Employee).filter(Employee.code == tcode).first()
        if temp:
            tuser = (db.query(User).filter(User.employee_id == temp.id).first()
                     or db.query(User).filter(User.email == tcode).first())
            if tuser:
                tuser.password_hash = hash_password(tcode)
                tuser.is_active = True
                db.commit()


# Vai trò chuẩn theo phân quyền DEGO. Mỗi entity: (danh sách hành động, phạm vi).
# Phạm vi: own | dept | company | all. Xem doc/Thiet_Ke_Phan_Quyen.md.
# employee KHÔNG nằm ở đây: danh sách nhân sự phải giới hạn theo phạm vi từng vai trò
# (phòng ban của mình) — cấu hình riêng bên dưới.
_CATALOG_READ = {e: (["read"], "all") for e in
                 ["supplier", "product", "warehouse", "unit", "item_group", "department", "company"]}

# "Cụm danh mục" — Admin thu mua được toàn quyền thêm/sửa/xóa
_CATALOG_CRUD = {e: (["read", "create", "write", "delete"], "all") for e in
                 ["supplier", "product", "warehouse", "unit", "item_group",
                  "brand", "company", "category_assignee", "purchase_cost_type"]}

# CR-117 — HỢP ĐỒNG KHÔNG phải danh mục dùng chung như ĐVT hay Kho: mỗi hợp đồng đứng tên
# MỘT pháp nhân (`company_id`), nên phạm vi mặc định là 'company' chứ không phải 'all'.
# Chỉ `pur_manager` và `admin` giữ 'all' (xem cả tập đoàn).
# ⚠️ Dòng này chỉ áp cho CÀI MỚI. Môi trường đang chạy giữ nguyên phân quyền trên DB
# (D-018) — muốn áp lại phải đặt SEED_FORCE_SYNC=true một lần, hoặc sửa tay ở màn Phân quyền.
_CONTRACT_READ = {"contract": (["read"], "company")}
_CONTRACT_CRUD = {"contract": (["read", "create", "write", "delete"], "company")}

# Quản lý thu mua = toàn quyền như quản trị NGHIỆP VỤ: mọi entity TRỪ quản trị hệ thống
# (user/role/setting) — full 8 hành động, phạm vi 'all'.
_ALL_ACTIONS = ["read", "create", "write", "delete", "approve", "cancel", "print", "export", "import"]
# help_article nằm ở đây để nghiệp vụ thu mua KHÔNG tự động sửa được tài liệu HDSD —
# quyền này chỉ cấp cho admin hệ thống và vai trò 'help_admin'.
# `mailbox` cũng ở đây (26/08/2026): bảng hộp thư giữ MẬT KHẨU ỨNG DỤNG của các
# địa chỉ gửi thật, và ai sửa được nó thì cấp được cho mình quyền gửi thư danh
# nghĩa cả một phòng ban. Đó là việc của quản trị hệ thống, không phải của nghiệp
# vụ thu mua — mà `_PUR_MANAGER_PERMS` dưới đây cấp TẤT CẢ những gì không nằm
# trong tập này.
# `forum_post` cũng ở đây (27/08/2026): kiểm duyệt bài diễn đàn là việc của vai
# trò `forum_admin`, không phải của nghiệp vụ thu mua — cùng lý do với help_article.
# Bốn khóa Nghỉ phép cũng ở đây (03/09/2026, CR-259): nghỉ phép là việc của
# phòng NHÂN SỰ, không phải của nghiệp vụ thu mua. Để chúng lọt vào tập này thì
# Quản lý thu mua tự cấp cho mình thêm ngày phép được (`leave_balance` mở cột
# điều chỉnh tay) và đọc được lý do nghỉ của cả công ty. Vòng `setdefault` phía
# dưới vẫn cấp cho vai trò này quyền nộp đơn của chính mình — đúng phần cần.
#  Bốn khóa Điểm cà phê cũng ở đây (08/09/2026): phúc lợi là việc của Nhân sự /
#  quản trị quán, không phải của nghiệp vụ thu mua. Lọt vào _PUR_MANAGER_PERMS là
#  Quản lý thu mua tự cộng điểm cho mình được (`coffee_ledger.write` mở điều chỉnh
#  tay) — đúng cái mà PS12 bắt tách quyền.
_SYS_ENTITIES = {"user", "role", "setting", "backup", "help_article", "mailbox",
                 #  bao-CR-470: KHÔNG tự cấp cho Quản lý thu mua — `write` là quyền nạp
                 #  và thay dữ liệu hải quan, `delete` là hoàn tác cả lô. Đại ca tick tay.
                 "customs_price", "customs_regulation",
                 #  duoc-CR-490: sửa / nạp lại danh mục thuốc BVTV — cùng lý do, đại ca tick tay.
                 "customs_pesticide",
                 "forum_post", "forum_board",
                 "leave_request", "leave_balance", "leave_type", "holiday", "leave_comp_request",
                 "leave_encashment",   # duoc-CR-719: duyệt = trừ quỹ + sinh YCTT, Quản lý thu mua không tự có
                 #  Lịch làm việc: sửa lịch đổi cách tính ngày phép cả công ty —
                 #  Quản lý thu mua không tự có (chỉ `read` đại trà + hr_leave/hr_profile sửa).
                 "work_schedule",
                 #  duoc-CR-757: gán lịch RIÊNG cho nhân sự trong phạm vi — chỉ Trưởng phòng (`dept_head`, khai tay dưới).
                 #  Quản lý thu mua không tự có: nó đổi cách tính ngày nghỉ phép của người khác.
                 "work_schedule_personal",
                 #  ⚠️ HĐLĐ có LƯƠNG + mẫu HĐ: không để Quản lý thu mua tự có (xem `employee_sensitive`).
                 "labor_contract", "labor_contract_template",
                 #  ⚠️ Nhóm trường nhạy cảm của hồ sơ nhân sự (08/09/2026). Phải
                 #  nằm trong tập loại-trừ này, không thì vòng `_PUR_MANAGER_PERMS`
                 #  quét cả `ENTITIES` và Quản lý thu mua tự nhiên đọc được số
                 #  CCCD + tài khoản ngân hàng của toàn công ty — thứ chẳng liên
                 #  quan gì tới nghiệp vụ mua hàng. Cùng lý do đã loại
                 #  `leave_balance` ra khỏi đây.
                 "employee_sensitive",
                 "coffee_policy", "coffee_member", "coffee_ledger", "pos_order",
                 #  Phiên đăng nhập (bao-CR-395): đá phiên / bắt đăng nhập lại là
                 #  việc của quản trị hệ thống + Nhân sự, không phải của thu mua.
                 "login_session",
                 #  Nhật ký hệ thống (bao-CR-407): tra toàn hệ ai làm gì, và nhất
                 #  là `change_log` — giá trị TRƯỚC/SAU của mọi ô. Lọt vào
                 #  _PUR_MANAGER_PERMS là Quản lý thu mua đọc được giá cũ, thân
                 #  yêu cầu và tên nhà cung cấp của mọi phân hệ khác.
                 #  Danh mục Loại hồ sơ (16/09/2026): phân loại giấy tờ pháp lý
                 #  của công ty, chẳng liên quan gì tới nghiệp vụ mua hàng. Lọt
                 #  vào _PUR_MANAGER_PERMS là Quản lý thu mua tự nhiên xóa được
                 #  loại hồ sơ của phòng Hành chính. Vòng `setdefault` phía dưới
                 #  vẫn cấp `read` cho họ như mọi vai trò khác.
                 "dossier_type",
                 #  Sổ đồng bộ với hệ ngoài (P0 đặt xe): `write` là nút "Chạy
                 #  lại", tức bấm một phát là ERP gọi ngược sang app cũ / POS365.
                 #  Việc của quản trị hệ thống, không phải của thu mua.
                 "sync_log",
                 #  Hồ sơ (16/09/2026): giấy phép con, hợp đồng nguyên tắc,
                 #  chứng nhận kiểm định của công ty — giấy tờ pháp lý của phòng
                 #  Hành chính, không phải nghiệp vụ mua hàng. Lọt vào
                 #  _PUR_MANAGER_PERMS là Quản lý thu mua đọc (và XÓA) được toàn
                 #  bộ hồ sơ pháp lý của mọi pháp nhân, kèm bản scan đính kèm.
                 #  Ai cần thì gán thêm vai trò `dossier_admin`.
                 "dossier",
                 "audit", "change_log",
                 #  Việc của bot Agent Hub (ai-CR-036): sổ việc + chi phí model của
                 #  bot sửa mã — việc của quản trị hệ thống.
                 "agent_task",
                 #  ai-CR-123: quản lý nhóm chat của bot — đọc được NỘI DUNG mọi nhóm, đại ca tick tay.
                 "agent_group",
                 #  ai-CR-132: nhận tin vận hành của bot — đại ca tick tay cho người phụ trách kỹ thuật.
                 "agent_ops",
                 #  bao-CR-621: Kho skill AI — soạn cẩm nang cho AI của cả công ty, gán vai trò riêng.
                 "ai_skill",
                 #  ai-CR-212: phát / thu hồi khóa kết nối AI hộ nhân sự.
                 "ai_mcp_key_admin",
                 #  Thư mục văn bản (rà soát 23/09/2026, code-reviewer C2):
                 #  `doc_folder.write` scope "all" nghĩa là QUẢN LÝ (bỏ qua cả
                 #  ACL cấm — bước 4 của `folder_access_service.effective_levels`)
                 #  trên MỌI thư mục của MỌI pháp nhân. Lọt vào _PUR_MANAGER_PERMS
                 #  là Quản lý thu mua tự nhiên có quyền đó ngoài ý muốn, giống
                 #  hệt bài học `employee_sensitive`. Vai trò cần quản trị thư mục
                 #  khai tay bên dưới với scope "company", không "all".
                 "doc_folder",
                 #  duoc-CR-805: Kế toán › Phân quyền kết nối — ai được nối VPN vào máy chủ kế toán, ngắt phiên,
                 #  sửa máy chủ. Việc của kế toán trưởng / quản trị, Quản lý thu mua không tự có; tick tay.
                 "vpn_access", "vpn_server", "vpn_device", "vpn_session",
                 #  duoc-CR-812: Pháp lý sản phẩm (hồ sơ, bản quét giấy tờ, bên thuê tên) — Quản lý thu mua không tự nhận;
                 #  `admin` có đủ nhờ `ensure_admin_role`, người phòng Pháp lý do anh Được tick tay ở màn Phân quyền.
                 "legal_name", "allowed_processor",
                 #  duoc-CR-814: Định mức sản phẩm (công thức phối mọi tầng) — Quản lý thu mua không tự nhận; `admin` đủ nhờ
                 #  `ensure_admin_role`, người phòng Sản xuất do anh Được tick tay ở màn Phân quyền tới khi P6 làm vai trò mẫu.
                 *CONTENT_ENTITIES, "bom_where_used",
                 #  bao-CR-818: giấy phép nơi gia công + đánh dấu hợp đồng gia công — việc phòng Sản xuất; Quản lý thu mua
                 #  không tự nhận. Vai trò mẫu `stock_coordinator` / `stock_manager` có sẵn, người khác tick tay.
                 "supplier_license",
                 #  bao-CR-810 phase-02 mục 11.5 (chủ dự án chốt 15/12/2026): hủy phiếu đã đưa hàng vào kho con Hủy là đưa hàng
                 #  chờ tiêu hủy trở lại dùng — chỉ quản lý kho. Lọt vào _PUR_MANAGER_PERMS là Quản lý thu mua tự hủy được
                 #  phiếu chuyển hủy toàn hệ (bản rà lượt 2 N-d). Vai `stock_manager` có sẵn, người khác tick tay.
                 "stock_scrap",
                 #  Yêu cầu và Đơn hàng sản xuất: việc của Kinh doanh và phòng Sản xuất, Quản lý thu mua không tự nhận. Vai trò
                 #  mẫu `mfg_*` bên dưới; `admin` đủ nhờ `ensure_admin_role`.
                 "production_request", "production_order", "production_price"}
_PUR_MANAGER_PERMS = {e: (_ALL_ACTIONS, "all") for e in ENTITIES if e not in _SYS_ENTITIES}

STD_ROLES = {
    "employee": {"name": "Nhân sự", "perms": {
        # chỉ các danh mục cần cho form tạo yêu cầu (không có Hợp đồng/NCC)
        "product": (["read"], "all"), "unit": (["read"], "all"),
        "item_group": (["read"], "all"), "warehouse": (["read"], "all"),
        "department": (["read"], "all"), "company": (["read"], "all"),
        # CR-068: KHÔNG cấp 'export' (xuất Excel) cho nhân sự yêu cầu thường — khách chốt: ai được
        # xuất báo cáo thì gán thêm một vai trò riêng tự tạo, tick ô "Xuất" ở màn Phân quyền.
        "purchase_request": (["read", "create"], "own"),
        "survey_request": (["read", "create", "write"], "own"),
        "ticket": (["read", "create", "write"], "own"),
    }},
    #  Vai trò MẪU cho phòng Nhân sự — người giữ HỒ SƠ nhân viên. Không gán tự
    #  động cho ai; gán ở màn *Nhân sự ▸ Phân quyền tài khoản*.
    #
    #  ⚠️ Đây là vai trò DUY NHẤT (ngoài admin) được seed kèm `employee_sensitive`.
    #  Cho vai trò này là cho quyền đọc số CCCD, địa chỉ nhà và tài khoản ngân
    #  hàng của mọi nhân viên — đúng phần việc của Nhân sự khi làm hợp đồng và
    #  bảng lương, nhưng không phải phần việc của bất kỳ ai khác.
    #
    #  Tách khỏi `hr_leave` (quản lý nghỉ phép) vì hai việc do hai người khác
    #  nhau làm ở phần lớn công ty: người cấp quỹ phép không nhất thiết được xem
    #  CCCD, và người giữ hồ sơ không nhất thiết được tặng ngày phép.
    "hr_profile": {"name": "Nhân sự — Hồ sơ nhân viên", "perms": {
        "employee": (["read", "create", "write", "delete", "export"], "all"),
        "employee_sensitive": (["read"], "all"),
        "department": (["read"], "all"),
        "company": (["read"], "all"),
        #  Danh mục Chức vụ — người giữ hồ sơ cũng là người thêm chức danh mới
        #  (duoc-CR-320). Vòng `setdefault` phía dưới chỉ cấp `read` cho mọi vai
        #  trò; quyền SỬA khai đích danh ở đây.
        "job_position": (["read", "create", "write", "delete"], "all"),
        #  Lịch làm việc (05/10/2026, đại ca chốt): Nhân sự giữ hồ sơ cũng được sửa lịch.
        "work_schedule": (["read", "create", "write", "delete"], "all"),
        #  Hợp đồng lao động (có lương) + mẫu hợp đồng: chỉ vai trò này (ngoài admin).
        "labor_contract": (["read", "create", "write", "delete", "print"], "all"),
        "labor_contract_template": (["read", "create", "write", "delete"], "all"),
        #  duoc-CR-629: danh sách Văn bản + tải tệp đòi `document.read` ở lớp 1. Phạm vi `own` (=
        #  người tạo) KHÔNG mở thêm văn bản thường nào; bản lưu trữ HĐLĐ mở bằng nhánh riêng theo
        #  `labor_contract.read` (document/labor_contract_archive_access.py).
        #  duoc-CR-640: bản lưu trữ HĐLĐ SỬA được bởi người có `labor_contract.write` — lớp 1 của sửa / tải tệp đòi
        #  thêm `document.write`; phạm vi `own` (= người tạo) vẫn KHÔNG mở thêm văn bản thường nào.
        "document": (["read", "write"], "own"),
        #  Tab "Tài khoản & thiết bị" trong hồ sơ (bao-CR-395): Nhân sự XEM phiên
        #  đang mở + lịch sử đăng nhập 90 ngày của mọi người. KHÔNG cấp `delete`
        #  (đá phiên là của admin); nút "Khóa tài khoản + đăng xuất mọi thiết bị"
        #  đi qua `user.write`, khóa xong thì hook tự thu hồi phiên.
        "login_session": (["read"], "all"),
    }},
    "dept_head": {"name": "Trưởng phòng (duyệt PYC)", "perms": {
        **_CATALOG_READ, **_CONTRACT_READ,
        "employee": (["read"], "dept"),
        "purchase_request": (["read", "approve", "export"], "dept"),
        "survey_request": (["read", "approve", "export"], "dept"),
        #  TBP là người DUYỆT DẤU cổng 1 cho phòng mình (như PYC/khảo sát): cấp approve
        #  seal_request cho vai trò trưởng phòng SẴN CÓ thay vì vai trò riêng `seal_approver`
        #  (đúng "quyết định C" ghi ở STD_ROLES seal). CHỈ read+approve — tạo/sửa phiếu
        #  CỦA MÌNH đã có qua vai trò nền `employee`; không cấp write để TBP KHÔNG đóng
        #  dấu được phiếu phòng. Khai TRƯỚC vòng setdefault nên không bị đè về own.
        "seal_request": (["read", "approve"], "dept"),
        "ticket": (["read", "create", "write"], "own"),
        "report": (["read"], "dept"),
    }},
    "company_head": {"name": "Quản lý công ty", "perms": {
        **_CATALOG_READ, **_CONTRACT_READ,
        "employee": (["read"], "company"),
        "purchase_request": (["read", "export"], "company"),
        "purchase_order": (["read", "export"], "company"),
        #  Giám đốc duyệt dấu: XEM yêu cầu đóng dấu ĐÃ DUYỆT của công ty mình (nhánh
        #  company của scoping đã tự lọc còn Đã duyệt/Hoàn thành). CHỈ read — không
        #  duyệt, không đóng dấu. (Vai trò riêng `seal_director` vẫn giữ để gán lẻ.)
        "seal_request": (["read"], "company"),
        "ticket": (["read", "create", "write"], "own"),
        "report": (["read"], "company"),
        "assistant": (["read"], "all"),   # Trợ lý AI — vai trò lãnh đạo
    }},
    "pur_staff": {"name": "Nhân viên thu mua", "perms": {
        **_CATALOG_READ, **_CONTRACT_READ,
        "employee": (["read"], "dept"),
        "purchase_request": (["read", "create", "write", "export"], "assigned"),
        "survey_request": (["read", "write", "export"], "proc"),
        "ticket": (["read", "create", "write"], "own"),
        "survey": (["read", "create", "write"], "all"),
        # bao-CR-453 — danh mục Loại chi phí thu mua: đọc + thêm + sửa, KHÔNG xóa. Phải có
        # quyền ghi thì mục menu mới hiện (mục này gác bằng `manage`, chỉ `read` là menu ẩn);
        # xóa để lại cho quản lý vì dòng đã dùng trong đơn thì xóa là mất nhãn chi phí cũ.
        "purchase_cost_type": (["read", "create", "write"], "all"),
        #  bao-CR-804: thêm "cancel" — chỉ hủy được đơn CHƯA ĐẶT HÀNG (chặn ở `purchase_order/controller.cancel_po`).
        "purchase_order": (["read", "create", "write", "delete", "cancel", "print", "export"], "assigned"),   # chỉ đơn mình tạo/NSPT là mình; xóa được đơn NHÁP của mình
        "inventory": (["read"], "company"),
        "payable": (["read"], "company"),
        "payment_request": (["read", "create", "write", "print", "export"], "company"),   # bao-CR-525
        "report": (["read"], "company"),
    }},
    # Quản lý thu mua: toàn quyền nghiệp vụ (như admin, trừ quản trị hệ thống user/role/setting)
    "pur_manager": {"name": "Quản lý thu mua", "perms": _PUR_MANAGER_PERMS},
    # bao-CR-414 — Quản lý thu mua CỦA MỘT PHÒNG tự mua hàng (nhà máy). Y như quản lý thu mua
    # trên ba chứng từ, NHƯNG phạm vi `dept_proc` = chỉ phiếu đã duyệt mà phòng lập phiếu hoặc
    # phòng được nhờ là phòng mình. Nhân viên thu mua của phòng dùng lại `pur_staff`.
    "pur_dept_manager": {"name": "Quản lý thu mua phòng", "perms": {
        **_CATALOG_READ, **_CONTRACT_READ,
        "employee": (["read"], "dept"),
        "purchase_request": (_ALL_ACTIONS, "dept_proc"),
        "survey_request": (_ALL_ACTIONS, "dept_proc"),
        "purchase_order": (_ALL_ACTIONS, "dept_proc"),
        # bao-CR-453 — như `pur_staff`: đọc + thêm + sửa danh mục Loại chi phí thu mua, không xóa.
        "purchase_cost_type": (["read", "create", "write"], "all"),
        "ticket": (["read", "create", "write"], "own"),
        "survey": (["read", "create", "write", "approve"], "all"),
        "inventory": (["read"], "company"),
        "payable": (["read"], "company"),
        "payment_request": (["read", "create", "write", "print", "export"], "company"),   # bao-CR-525
        "report": (["read"], "dept"),
    }},
    # bao-CR-526 — NHÂN VIÊN thu mua CỦA MỘT PHÒNG, đi cặp với `pur_dept_manager` thành bộ "thu mua
    # theo phòng" (đại ca chốt 30/09/2026: tạo sẵn, CHƯA gán cho ai — chờ danh sách nhân sự + phòng
    # phụ trách rồi các anh chị tự gán). Cùng hành động với `pur_staff`, chỉ khác phạm vi ba chứng
    # từ: `dept_proc` = mọi phiếu đã duyệt mà phòng lập hoặc phòng được nhờ xử lý là phòng mình
    # (`pur_staff` chỉ thấy phiếu được GIAO). Bộ "Quản lý thu mua" cũ giữ nguyên, tách phần nhà máy
    # bằng ô "Loại trừ phòng ban" khi gán.
    "pur_dept_staff": {"name": "Nhân viên thu mua phòng", "perms": {
        **_CATALOG_READ, **_CONTRACT_READ,
        "employee": (["read"], "dept"),
        "purchase_request": (["read", "create", "write", "export"], "dept_proc"),
        "survey_request": (["read", "write", "export"], "dept_proc"),
        "ticket": (["read", "create", "write"], "own"),
        "survey": (["read", "create", "write"], "all"),
        "purchase_cost_type": (["read", "create", "write"], "all"),
        "purchase_order": (["read", "create", "write", "delete", "cancel", "print", "export"], "dept_proc"),   # bao-CR-804: hủy đơn chưa đặt hàng
        "inventory": (["read"], "company"),
        "payable": (["read"], "company"),
        "payment_request": (["read", "create", "write", "print", "export"], "company"),   # như pur_staff (bao-CR-525)
        "report": (["read"], "dept"),
    }},
    # bao-CR-545 — ADMIN thu mua CỦA MỘT PHÒNG, cùng bộ "thu mua theo phòng" với `pur_dept_staff` +
    # `pur_dept_manager` (đại ca 01/10/2026: bộ chung có Nhân viên · Admin · Quản lý thì bộ theo phòng
    # cũng đủ ba). Chép quyền `pur_admin`, chỉ đổi phạm vi ba chứng từ sang `dept_proc` (phiếu đã duyệt
    # của phòng mình hoặc phòng được nhờ xử lý); công nợ · YCTT · báo cáo theo khuôn hai vai trò theo
    # phòng kia (company / company / dept) thay cho `all` của Admin thu mua chung.
    "pur_dept_admin": {"name": "Admin thu mua phòng", "perms": {
        **_CATALOG_CRUD, **_CONTRACT_CRUD,
        "department": (["read"], "all"),
        "employee": (["read"], "dept"),
        "purchase_request": (["read", "approve", "export"], "dept_proc"),   # approve = duyệt điều phối (CR-034)
        "survey_request": (["read", "export"], "dept_proc"),
        "ticket": (["read", "create", "write"], "own"),
        "purchase_order": (["read", "print", "export"], "dept_proc"),
        "survey": (["read", "create", "write", "delete", "approve"], "all"),
        "purchase_cost_type": (["read", "create", "write"], "all"),
        "goods_receipt": (["read"], "company"),
        "inventory": (["read"], "company"),
        "payable": (["read", "export"], "company"),
        "payment_request": (["read", "export"], "company"),
        "report": (["read", "export"], "dept"),
    }},
    # Admin thu mua: CRUD toàn bộ danh mục; nghiệp vụ CHỈ ĐỌC.
    # PYC/YCKS phạm vi 'proc' (chỉ thấy chứng từ đã duyệt); ĐMH phạm vi 'all'
    # (thấy + IN MỌI đơn của phòng kể cả nháp/chờ duyệt — KHÔNG duyệt).
    "pur_admin": {"name": "Admin thu mua", "perms": {
        **_CATALOG_CRUD, **_CONTRACT_CRUD,
        "department": (["read"], "all"),
        "employee": (["read"], "all"),
        # CR-034: 'approve' ở đây KHÔNG phải duyệt thay trưởng phòng (phạm vi 'proc' không thấy
        # phiếu Chờ duyệt) — nó mở nút DUYỆT ĐIỀU PHỐI + phân bổ NSTM cho Admin thu mua.
        # Dòng này chỉ áp cho cài mới; môi trường đang chạy được vá bằng migration d2e6f4b81a37
        # (D-018: seed không ghi đè phân quyền trên DB thật).
        "purchase_request": (["read", "approve", "export"], "proc"),
        "survey_request": (["read", "export"], "proc"),
        "ticket": (["read", "create", "write"], "own"),
        "purchase_order": (["read", "print", "export"], "all"),
        "survey": (["read", "create", "write", "delete", "approve"], "all"),   # Admin TM thao tác được phiếu khảo sát
        "import": (["read", "create", "delete"], "all"),   # nạp data cũ + hoàn tác
        "goods_receipt": (["read"], "all"),
        "inventory": (["read"], "all"),
        "payable": (["read", "export"], "all"),   # ticket #16: xuất Excel màn Công nợ
        "payment_request": (["read", "export"], "all"),   # bao-CR-525: cả cụm thu mua được xuất Excel YCTT
        "report": (["read", "export"], "all"),
    }},
    # Quản trị Trung tâm Hướng dẫn sử dụng (app help-center chạy riêng, cổng 8082).
    # CHỈ có quyền trên tài liệu HDSD — không đụng tới nghiệp vụ / cấu hình hệ thống.
    "help_admin": {"name": "Quản trị Hướng dẫn sử dụng", "perms": {
        "help_article": (["read", "create", "write", "delete"], "all"),
    }},
    # Nhóm Hỗ trợ: xử lý tập trung MỌI phiếu hỗ trợ (đọc/trả lời/đổi trạng thái/đóng), phạm vi all.
    "support": {"name": "Nhân viên hỗ trợ", "perms": {
        "ticket": (["read", "create", "write", "delete"], "all"),
    }},
    # Quản trị Diễn đàn nội bộ (QĐ-D1): ẩn/xóa/khôi phục bài người khác — bắt buộc
    # kèm lý do + thông báo tác giả (luật nằm ở service, F5). Người dùng thường
    # KHÔNG cần vai trò nào: đăng/đọc bài đi theo luật audience của API diễn đàn.
    "forum_admin": {"name": "Quản trị Diễn đàn", "perms": {
        "forum_post": (["read", "write", "delete"], "all"),
        # F13a: dựng/sửa/ẩn/xóa nhóm-box chuyên mục kiểu VOZ (QĐ-D7)
        "forum_board": (["read", "create", "write", "delete"], "all"),
    }},
    # ── Hai vai trò MẪU cho phân hệ Văn bản (24/08/2026) ─────────────────────
    #
    # Chúng trả lời đúng hai câu hay bị hỏi nhất: "nhân viên chỉ được XEM văn
    # bản" và "được SỬA nhưng không được XÓA". Khai sẵn ở đây để mọi môi trường
    # có mẫu bấm-là-dùng, thay vì mỗi người tự tick lại 8 ô từ đầu và mỗi nơi
    # tick một kiểu. Không tài khoản nào bị gán tự động — việc gán làm ở màn
    # *Nhân sự ▸ Phân quyền tài khoản ▸ tab Người dùng*.
    #
    # ⚠️ MẤY entity đọc kèm không phải thừa: thiếu chúng thì form Tạo/Sửa văn bản
    # rỗng sạch mọi ô bắt buộc (loại · pháp nhân · phòng · người chịu trách
    # nhiệm) và không lưu nổi — đã bị đúng lỗi đó với vai trò `vanthu_cty`.
    #
    # `security_level` là cái dễ quên nhất vì ô của nó nằm tận BƯỚC 3: thiếu nó
    # thì `/api/security-levels` trả 403, ô "Mức mật" rỗng danh sách, và form
    # gửi lên `secrecy_level = 0` → `422` báo lỗi ở một ô người dùng chưa hề mở
    # tới (dựng lại được 24/08/2026 với tài khoản DEMOTP).
    "vanban_xem": {"name": "Văn bản — chỉ xem", "perms": {
        #  ĐÚNG một hành động. Không `print`, không `export`: "không thao tác gì"
        #  thì cũng không mang văn bản ra ngoài được.
        "document": (["read"], "company"),
        "doc_type": (["read"], "all"),
        "document_book": (["read"], "all"),
        "security_level": (["read"], "all"),
        "company": (["read"], "all"),
        "department": (["read"], "all"),
        "employee": (["read"], "all"),
        #  Cây thư mục (phase 03, duoc-CR-475) — chỉ xem, không tạo/sửa/xóa
        #  thư mục. Vòng `setdefault` phía dưới cũng cấp dòng này, khai tay ở
        #  đây để đọc rõ ràng ngay tại vai trò.
        "doc_folder": (["read"], "all"),
    }},
    "vanban_sua": {"name": "Văn bản — soạn & sửa (không xóa, không duyệt)", "perms": {
        #  Cố ý KHÔNG có `delete`, `approve`, `cancel`: soạn được, sửa được, gửi
        #  duyệt được (gửi duyệt tính là `write`), nhưng không tự duyệt bài của
        #  mình, không xóa, không bãi bỏ văn bản đã ban hành.
        "document": (["read", "create", "write", "print", "export"], "company"),
        "doc_type": (["read"], "all"),
        #  Người SOẠN phải đọc được thư viện mẫu — ô "Dùng mẫu" ở bước 1 của màn
        #  Tạo văn bản gọi `/api/document-templates`. Từ CR-157 nó có khóa riêng
        #  (`doc_template`) nên không còn đi kèm `doc_type` nữa; thiếu dòng này
        #  là ô mẫu rỗng và người soạn ăn toast 403 ngay lúc mở màn.
        "doc_template": (["read"], "all"),
        "document_book": (["read"], "all"),
        "security_level": (["read"], "all"),
        "company": (["read"], "all"),
        "department": (["read"], "all"),
        "employee": (["read"], "all"),
        #  Cây thư mục (phase 03, duoc-CR-475) — người soạn/sửa văn bản LÀ
        #  người tổ chức cây thư mục của phòng mình: tạo, đổi tên, chuyển, xóa
        #  thư mục thường. Không cấp cho `vanban_xem` (chỉ xem).
        #  ⚠️ Scope "company" (SỬA 23/09/2026, code-reviewer C2) — KHÔNG "all":
        #  `write` trên `doc_folder` không chỉ là CRUD thư mục, nó còn tự động
        #  cấp mức QUẢN LÝ (bỏ qua ACL cấm) trên mọi thư mục mà quyền này "với
        #  tới" (`folder_access_service.company_reach` + bước 4). Scope "all"
        #  từng cho người soạn văn bản của Cty A quản trị luôn thư mục riêng
        #  tư của Cty B — vượt cả phạm vi đọc văn bản ("company") của chính
        #  vai trò này.
        "doc_folder": (["read", "create", "write", "delete"], "company"),
    }},
    # ── Ba vai trò cho phân hệ ĐẶT XE (03/09/2026) ───────────────────────────
    #
    # Gán ở màn Nhân sự ▸ Phân quyền tài khoản ▸ tab Người dùng. Điều phối viên &
    # Quản lý điều phối cùng bộ quyền trên phiếu đặt xe (xem · duyệt=approve ·
    # trả về=write · hủy=cancel), phạm vi 'all' vì điều phối chung mọi công ty.
    # Tách tên hai vai trò để luồng duyệt (/approval/flows) cắm node theo vai trò.
    "booking_dispatcher": {"name": "Điều phối viên (Đặt xe)", "perms": {
        #  duoc-CR-675: xuất Excel phiếu / xe / tài xế nay đòi `export` — cấp kèm để ai đang xuất được vẫn xuất được.
        "vehicle_booking": (["read", "approve", "cancel", "write", "export"], "all"),
        "vehicle": (["read", "export"], "all"),
        "driver": (["read", "export"], "all"),
    }},
    "booking_manager": {"name": "Quản lý điều phối (Đặt xe)", "perms": {
        "vehicle_booking": (["read", "approve", "cancel", "write", "export"], "all"),
        # Quản lý còn quản được danh mục Xe/Tài xế (+ xuất dữ liệu).
        "vehicle": (["read", "create", "write", "delete", "export", "import"], "all"),
        "driver": (["read", "create", "write", "delete", "export", "import"], "all"),
    }},
    # Tài xế: xem + cập nhật CHUYẾN CỦA MÌNH (nhận / bắt đầu / hoàn thành / xin
    # điều phối lại — đều tính là `write`). Phạm vi 'assigned' = phiếu mình tạo +
    # phiếu ĐƯỢC PHÂN cho mình (nối qua Driver.user_id, xem scoping.py) — nhờ vậy
    # nút của tài xế mới tới đúng người được phân, không phải chỉ phiếu tự tạo.
    "booking_driver": {"name": "Tài xế (Đặt xe)", "perms": {
        "vehicle_booking": (["read", "write", "export"], "assigned"),   # duoc-CR-675: "Chuyến của tôi" xuất Excel
        "vehicle": (["read", "export"], "all"),
        "driver": (["read", "export"], "all"),
    }},
    #  Người ĐẶT XE thường: chỉ tạo & xem/sửa PHIẾU CỦA MÌNH (`own`) — không điều
    #  phối, không lái. Cấp cho ai cần đặt xe mà không thuộc tổ điều phối/tài xế.
    "booking_requester": {"name": "Người đặt xe", "perms": {
        "vehicle_booking": (["read", "create", "write", "export"], "own"),   # duoc-CR-675
    }},
    # --- Duyệt dấu (Yêu cầu đóng dấu) ---
    # Văn thư: tiếp nhận phiếu ĐÃ DUYỆT của CÔNG TY MÌNH rồi đóng dấu ngoài thực tế
    # và bấm Hoàn thành (tính là `write`). Phạm vi 'company' = lọc theo company_id
    # (công ty của con dấu) — mỗi văn thư chỉ thấy phiếu con dấu công ty mình.
    "seal_clerk": {"name": "Văn thư (Duyệt dấu)", "perms": {
        "seal_request": (["read", "write"], "company"),
        "seal_type": (["read"], "all"),
    }},
    # Trưởng bộ phận duyệt dấu (cổng 1): Duyệt / Yêu cầu chỉnh sửa / Từ chối phiếu
    # phòng mình. Phạm vi 'dept'. (Thực tế có thể cấp `seal_request:approve` cho vai
    # trò trưởng bộ phận sẵn có thay vì vai trò riêng — xem quyết định C ở kế hoạch.)
    "seal_approver": {"name": "Trưởng bộ phận duyệt dấu", "perms": {
        "seal_request": (["read", "approve"], "dept"),
    }},
    # Quản trị con dấu: quản danh mục Loại con dấu + xem mọi phiếu.
    "seal_admin": {"name": "Quản trị con dấu (Duyệt dấu)", "perms": {
        "seal_request": (["read", "export"], "all"),
        "seal_type": (["read", "create", "write", "delete", "export", "import"], "all"),
    }},
    # Giám đốc duyệt dấu: CHỈ NHẬN THÔNG BÁO + xem phiếu ĐÃ DUYỆT của công ty mình
    # (phạm vi company đã lọc thêm trạng thái đã-duyệt ở core/scoping.py). Không phê duyệt.
    "seal_director": {"name": "Giám đốc duyệt dấu (Duyệt dấu)", "perms": {
        "seal_request": (["read"], "company"),
    }},
    #  Pháp lý kiểm tra dấu (bao-CR-584) — bước "Pháp lý kiểm tra" của luồng duyệt dấu,
    #  tương ứng vai trò "Legal" bên app cũ (một người làm cả 971 lượt kiểm). Khai
    #  bước theo VAI TRÒ chứ không theo người cụ thể: đổi người thì gán vai trò, luồng
    #  giữ nguyên. Xem mọi phiếu để tra lại hồ sơ đã kiểm; phiếu đang chờ mình kiểm
    #  thì mở được nhờ luật "đang được giao duyệt" (`approval/pending_reader.py`).
    "seal_legal": {"name": "Pháp lý kiểm tra dấu (Duyệt dấu)", "perms": {
        "seal_request": (["read"], "all"),
        "seal_type": (["read"], "all"),
    }},
    #  Phân hệ Hồ sơ (16/09/2026). Vai trò mẫu để giao cho Hành chính mà không
    #  phải cấp quyền quản trị hệ thống; `admin` vẫn tự có đủ (vòng cấp quyền
    #  cuối `seed.py` quét `ENTITIES`).
    #
    #  ⚠️ Phạm vi `all` trên `dossier` là CỐ Ý cho vai trò QUẢN TRỊ này — người
    #  giữ kho hồ sơ công ty phải thấy hết. Vai trò cho hành chính TỪNG PHÒNG
    #  thì tự tạo trên màn Phân quyền với phạm vi `dept`, đừng nới dòng này.
    "dossier_admin": {"name": "Hồ sơ — Quản trị danh mục", "perms": {
        "dossier_type": (["read", "create", "write", "delete", "export", "import"], "all"),
        "dossier": (["read", "create", "write", "delete", "export"], "all"),
    }},
}


#  Phân hệ Công việc (CR-216) là CÔNG CỤ TOÀN DÂN — Q1 chốt "ai cũng tạo được
#  task list", giống Diễn đàn. Nên thay vì chép một dòng vào mười vai trò, cấp
#  một lượt ở đây: `setdefault` nên vai trò nào đã khai riêng thì giữ nguyên.
#
#  Phạm vi để 'all' KHÔNG có nghĩa "thấy mọi việc": entity này khai `PUBLIC` ở
#  `SCOPE_FIELDS`, ai thấy list nào do bảng thành viên quyết (04-phan-quyen §2).
#  Bốn hành động, không có `approve`/`cancel`/`print`/`export` — bản đầu không dùng.
for _role_info in STD_ROLES.values():
    _role_info["perms"].setdefault(
        "work_task", (["read", "create", "write", "delete"], "all")
    )


#  ── Nghỉ phép (CR-259) ──────────────────────────────────────────────────────
#  Cùng lý lẽ với Công việc ở trên: **ai cũng phải nộp được đơn nghỉ**, nên cấp
#  một lượt cho mọi vai trò thay vì chép mười dòng. Nhưng KHÁC ở phạm vi —
#  `own`, không phải `all`: `leave_request` có chiều lọc thật (`SCOPE_FIELDS`),
#  để `all` là mỗi nhân viên đọc được đơn nghỉ của cả công ty, kèm lý do nghỉ.
#
#  Ba khóa còn lại (`leave_balance` · `leave_type` · `holiday`) CỐ Ý không cấp
#  đại trà — trừ quyền xem quỹ CỦA CHÍNH MÌNH, vì thiếu nó thì ràng buộc §6.1
#  (số phép còn lại hiện ngay trên form) không chạy được cho người thường.
for _role_info in STD_ROLES.values():
    _role_info["perms"].setdefault(
        "leave_request", (["read", "create", "write", "delete"], "own"))
    _role_info["perms"].setdefault(
        "leave_comp_request", (["read", "create", "write", "delete"], "own"))
    #  duoc-CR-719 (D3a): ai cũng lập được phiếu thanh toán phép CỦA MÌNH; duyệt chỉ `hr_leave`.
    _role_info["perms"].setdefault(
        "leave_encashment", (["read", "create", "write", "delete"], "own"))
    _role_info["perms"].setdefault("leave_balance", (["read"], "own"))
    #  Đọc danh mục loại nghỉ + lịch lễ: cần để form dựng được ô chọn và tính
    #  được số ngày. Chỉ `read` — sửa luật là việc của vai trò `hr_leave` dưới.
    _role_info["perms"].setdefault("leave_type", (["read"], "all"))
    _role_info["perms"].setdefault("holiday", (["read"], "all"))
    #  Lịch làm việc: mọi vai trò đọc được (form nghỉ cần); sửa chỉ hr_leave/hr_profile.
    _role_info["perms"].setdefault("work_schedule", (["read"], "all"))

#  ── Đặt phòng họp (07/09/2026) ──────────────────────────────────────────────
#  Cùng lý lẽ: **ai cũng phải đặt được phòng họp**. Trước hôm nay hai khóa này
#  chỉ có ở vai trò `admin` (và `pur_manager` nhờ vét cạn `_PUR_MANAGER_PERMS`),
#  nên mọi người khác mở menu *Đặt phòng họp* ra là ăn 403.
#
#  `room_booking` phạm vi `own` — phiếu mình đặt. `meeting_room` chỉ `read`:
#  danh mục phòng khai bằng quyền riêng, và nó là `PUBLIC` trong `SCOPE_FIELDS`
#  nên phạm vi ở đây không lọc gì (xem ghi chú ở `scoping.py`).
for _role_info in STD_ROLES.values():
    _role_info["perms"].setdefault(
        "room_booking", (["read", "create", "write", "delete", "cancel"], "own"))
    _role_info["perms"].setdefault("meeting_room", (["read"], "all"))
    #  ⚠️ Danh mục Chức vụ phải ĐỌC được với MỌI vai trò (duoc-CR-320): nó là
    #  nguồn của ô chọn "Vị trí / Chức vụ" trên hồ sơ nhân sự. Thiếu `read` thì
    #  ô chọn đó rỗng sạch và người dùng đọc ra "công ty chưa khai chức vụ nào",
    #  trong khi thứ họ gặp là một lỗi 403 bị nuốt. Chỉ `read` — thêm bớt chức
    #  vụ là việc của `hr_profile`.
    _role_info["perms"].setdefault("job_position", (["read"], "all"))

#  ── Duyệt dấu (mở cho toàn nhân sự) ─────────────────────────────────────────
#  Cùng lý lẽ Công việc / Nghỉ phép / Đặt phòng: **ai cũng phải trình được yêu cầu
#  đóng dấu**. Phạm vi `own` (không phải `all`) — `seal_request` có chiều lọc thật
#  (`SCOPE_FIELDS`), để `all` là mỗi người đọc phiếu đóng dấu của cả công ty.
#  KHÔNG cấp `approve`/`write`-đóng-dấu ở đây: duyệt là của TBP (`seal_approver`),
#  đóng dấu là của Văn thư (`seal_clerk`). `setdefault` nên KHÔNG đè các vai trò
#  seal đã khai. `seal_type read` để form dựng được ô "Loại con dấu".
for _role_info in STD_ROLES.values():
    _role_info["perms"].setdefault("seal_request", (["read", "create", "write"], "own"))
    _role_info["perms"].setdefault("seal_type", (["read"], "all"))

#  Trưởng phòng duyệt đơn của phòng mình. Đặt SAU vòng `setdefault` ở trên nên
#  phải gán ĐÈ, không `setdefault` — dòng `own` đã nằm sẵn ở đó rồi.
#
#  ⚠️ `approve` mà để phạm vi `own` là **vô nghĩa**: người duyệt chỉ với tới đơn
#  của chính mình, tức là bấm được đúng đơn họ không được phép tự duyệt (I08).
#  Cặp (hành động, phạm vi) phải đi cùng nhau — đã dính đúng lỗi này trên DB
#  đang chạy, `dept_head` có `approve` nhưng phạm vi `own` nên trưởng phòng mở
#  màn Nghỉ phép ra không thấy đơn nào của nhân viên.
STD_ROLES["dept_head"]["perms"]["leave_request"] = (
    ["read", "create", "write", "delete", "approve", "export"], "dept")
STD_ROLES["dept_head"]["perms"]["leave_comp_request"] = (
    ["read", "create", "write", "delete", "approve", "export"], "dept")
STD_ROLES["dept_head"]["perms"]["leave_encashment"] = (["read", "export"], "dept")
#  duoc-CR-757 (Q2): bậc `dept` của `leave_balance` nay chỉ trúng người có phòng ban (chính hoặc kiêm nhiệm) là phòng
#  của Trưởng phòng — trước đó là cả công ty (bảng quỹ không có cột phòng, xem `scoping.SCOPE_FIELDS`).
STD_ROLES["dept_head"]["perms"]["leave_balance"] = (["read"], "dept")
#  duoc-CR-757 (Q1): Trưởng phòng gán lịch làm việc RIÊNG (cấp Nhân sự) cho người phòng mình. Chỉ chọn mẫu HR tạo sẵn,
#  không gán cho chính mình, không đụng mẫu / cấp phòng ban / pháp nhân / toàn hệ thống (chốt ở `assignment_access`).
STD_ROLES["dept_head"]["perms"]["work_schedule_personal"] = (["read", "create", "write", "delete"], "dept")
STD_ROLES["dept_head"]["perms"]["room_booking"] = (
    ["read", "create", "write", "delete", "approve", "cancel"], "dept")
STD_ROLES["company_head"]["perms"]["leave_request"] = (
    ["read", "approve", "export"], "company")
STD_ROLES["company_head"]["perms"]["leave_comp_request"] = (
    ["read", "approve", "export"], "company")
STD_ROLES["company_head"]["perms"]["leave_encashment"] = (["read", "export"], "company")
STD_ROLES["company_head"]["perms"]["leave_balance"] = (["read"], "company")
#  duoc-CR-761: Quản lý công ty XEM lịch / ca của cả công ty mình (chỉ đọc) — `roster_visibility` đọc phạm vi của
#  `work_schedule_personal.read`. KHÔNG có create / write / delete nên không xếp ca hay gán lịch riêng được (đó là việc của
#  Trưởng phòng bậc phòng và Nhân sự).
STD_ROLES["company_head"]["perms"]["work_schedule_personal"] = (["read"], "company")
STD_ROLES["company_head"]["perms"]["room_booking"] = (
    ["read", "create", "write", "approve", "cancel"], "company")

#  Vai trò MẪU cho phòng Nhân sự — người cấp quỹ và giữ luật nghỉ. Không gán tự
#  động cho ai; gán ở màn *Nhân sự ▸ Phân quyền tài khoản*.
#
#  ⚠️ Cho vai trò này là cho quyền **tặng thêm ngày phép cho bất kỳ ai**
#  (`leave_balance.write` mở cột "điều chỉnh tay"). Đó chính là lý do
#  `leave_balance` là khóa riêng chứ không đi kèm `leave_request`.
STD_ROLES["hr_leave"] = {"name": "Nhân sự — Quản lý nghỉ phép", "perms": {
    "leave_request": (["read", "create", "write", "delete", "export"], "all"),
    "leave_comp_request": (["read", "create", "write", "delete", "export"], "all"),
    "leave_encashment": (["read", "create", "write", "delete", "approve", "cancel", "export"], "all"),
    "leave_balance": (["read", "create", "write", "delete", "export"], "all"),
    "leave_type": (["read", "create", "write", "delete"], "all"),
    "holiday": (["read", "create", "write", "delete"], "all"),
    "work_schedule": (["read", "create", "write", "delete"], "all"),
    #  Đọc kèm — thiếu là form Cấp quỹ / Lịch nghỉ rỗng sạch ô chọn người và
    #  phòng ban, đúng lỗi đã dính với `vanthu_cty` (xem ghi chú ở `vanban_xem`).
    "employee": (["read"], "all"),
    "department": (["read"], "all"),
    "company": (["read"], "all"),
    "work_task": (["read", "create", "write", "delete"], "all"),
    #  Khai TAY vì vai trò này dựng SAU hai vòng `setdefault` ở trên — không
    #  chép vào đây thì người phòng Nhân sự không đặt nổi một phòng họp.
    "room_booking": (["read", "create", "write", "delete", "cancel"], "own"),
    "meeting_room": (["read"], "all"),
}}

#  ── Điểm cà phê × POS365 (doc/erp/diem-ca-phe/tai-lieu-ky-thuat/04-phan-quyen.md §3) ────────────
#  Người dùng thường KHÔNG cần grant nào: Ví của tôi đi endpoint riêng
#  `/api/coffee/my-wallet` chỉ đòi đăng nhập. Ba quyền của PS12 nằm ở ba ô khác
#  nhau và KHÔNG gộp về một vai trò nào ngoài quản trị.
STD_ROLES["coffee_admin"] = {"name": "Điểm cà phê — Quản trị", "perms": {
    "coffee_policy": (["read", "create", "write"], "all"),
    "coffee_member": (["read", "create", "write"], "all"),
    #  `approve` = quyền CHỐT cấp phát kỳ (A-06 chốt 08/09/2026: từng kỳ phải có
    #  người duyệt — beat chỉ nhắc, không tự cấp).
    "coffee_ledger": (["read", "write", "approve"], "all"),
    "pos_order": (["read", "write"], "all"),
    #  Đọc kèm — thiếu là form Gán cấp rỗng sạch ô chọn người (bài học `vanthu_cty`).
    "employee": (["read"], "all"),
    "department": (["read"], "all"),
    "company": (["read"], "all"),
}}
#  Tài khoản quầy: CHỈ tra cứu số dư (C-04). API `/api/coffee/lookup` tự cắt dữ
#  liệu trả về còn {name, balance} nên quyền read này không kéo theo xem lịch sử.
STD_ROLES["coffee_counter"] = {"name": "Điểm cà phê — Quầy (tra cứu)", "perms": {
    "coffee_member": (["read"], "all"),
}}

#  ── Tra cứu thị trường (bao-CR-557, 02/10/2026) ──────────────────────────────
#  Đại ca chốt: Tra cứu thị trường (giá tờ khai hải quan) chỉ cho trưởng phòng
#  thu mua và vài người được chỉ định, KHÔNG đi kèm cả cụm thu mua — nhà máy và
#  nhân viên thu mua thường không được xem. Nên tách hẳn thành vai trò riêng,
#  gán tay ở màn Phân quyền. Hai khóa vẫn nằm trong `_SYS_ENTITIES` nên
#  `pur_manager` không tự nhận lại khi seed chạy.
#  `customs_regulation` đi kèm vì tab "Cấu hình" của chính màn này đọc danh mục
#  hóa chất; khóa thuốc BVTV (`customs_pesticide`) vẫn để quản trị tick tay.
STD_ROLES["market_lookup"] = {"name": "Tra cứu thị trường", "perms": {
    "customs_price": (["read", "create", "write", "delete", "export"], "all"),
    "customs_regulation": (["read", "create", "write", "delete"], "all"),
}}

#  bao-CR-621 (doc/erp/21 §4.4): Kho skill AI — một vai trò = một chức năng (CR-428).
#  Quản trị: mọi bộ skill toàn công ty. Biên tập: soạn + xuất bản bộ của PHÒNG MÌNH (phạm vi `dept`).
STD_ROLES["ai_skill_admin"] = {"name": "Quản trị kho skill AI", "perms": {
    "ai_skill": (["read", "create", "write", "delete", "approve"], "all"),
    #  ai-CR-212 (Agent 1 chuyển yêu cầu K4 17/10): phát / thu hồi khóa kết nối AI hộ — toàn công ty.
    "ai_mcp_key_admin": (["read", "create", "delete"], "all"),
}}
#  bao-CR-810: năm vai trò mẫu của Kho cho Sản xuất gia công (thêm Thủ kho, phase-02 mục 7.3) (thiết kế `doc/erp/kho/tai-lieu-ky-thuat/06-...md` mục 4).
#  Điều phối lập phiếu, Quản lý sản xuất xác nhận; chỉ Quản lý sản xuất và Kế toán kho thấy cột tiền (`stock_value`).
_STOCK_CATALOG_READS = {"warehouse": (["read"], "all"), "product": (["read"], "all"), "supplier": (["read"], "all"),
                        "company": (["read"], "all"), "unit": (["read"], "all")}
#  bao-CR-818: hai vai Kho nhận thêm giấy phép nơi gia công và hợp đồng (đọc, tạo theo công ty). SỬA hợp đồng mình lập nằm ở vai
#  riêng `processing_contract_owner` (phạm vi `own`): một dòng quyền chỉ mang MỘT phạm vi cho mọi hành động của một khóa.
STD_ROLES["stock_coordinator"] = {"name": "Kho sản xuất — Điều phối kho", "perms": {
    "stock_doc": (["read", "create", "write", "delete", "print", "export"], "company"),
    "stock": (["read", "export", "write"], "company"),
    **_STOCK_CATALOG_READS,
    "supplier_license": (["read", "create", "write"], "all"),
    "contract": (["read", "create"], "company"),
}}
STD_ROLES["stock_manager"] = {"name": "Kho sản xuất — Quản lý sản xuất", "perms": {
    "stock_doc": (["read", "create", "write", "delete", "approve", "cancel", "print", "export"], "company"),
    "stock": (["read", "export", "write", "approve"], "company"),
    "stock_value": (["read"], "company"),
    "stock_scrap": (["cancel"], "company"),      # phase-02 mục 11.5: hủy phiếu chuyển hủy đã xác nhận
    **_STOCK_CATALOG_READS,
    "supplier_license": (["read", "create", "write", "delete"], "all"),
    "contract": (["read", "create"], "company"),
}}
#  bao-CR-818 (C8): gán KÈM một vai Kho cho người phòng Sản xuất. Không `delete`.
STD_ROLES["processing_contract_owner"] = {"name": "Sản xuất — Sửa hợp đồng mình lập", "perms": {
    "contract": (["write"], "own"),
}}
STD_ROLES["stock_accountant"] = {"name": "Kho sản xuất — Kế toán kho", "perms": {
    "stock_doc": (["read", "print", "export"], "company"),
    "stock": (["read", "export"], "company"),
    "stock_value": (["read"], "company"),
    **_STOCK_CATALOG_READS,
}}
STD_ROLES["stock_viewer"] = {"name": "Kho sản xuất — Xem tồn", "perms": {
    "stock": (["read"], "company"),
}}
#  bao-CR-810 phase-02 mục 7.3 (chủ dự án chốt 15/12/2026): thủ kho chính thức. Phạm vi *của mình* (`own`) với `stock` /
#  `stock_doc` đọc bảng gán thủ kho; chưa gán kho thì không thấy phiếu nào. Không xem tiền (`stock_value`), không hủy phiếu
#  (`stock_doc.cancel`, `stock_scrap`), không xuất tệp, không sửa tồn hay chốt sổ. Cần thêm quyền thì gán KÈM vai khác.
STD_ROLES["stock_keeper"] = {"name": "Kho sản xuất — Thủ kho", "perms": {
    "stock_doc": (["read", "create", "write", "delete", "approve", "print"], "own"),
    "stock": (["read"], "own"),
    "goods_receipt": (["read", "write"], "own"),
    **_STOCK_CATALOG_READS,
}}
STD_ROLES["ai_skill_editor"] = {"name": "Biên tập skill AI phòng ban", "perms": {
    "ai_skill": (["read", "create", "write", "approve"], "dept"),
    #  ai-CR-212: phát / thu hồi khóa AI hộ nhân sự PHÒNG MÌNH (phạm vi trên hồ sơ nhân sự của chủ khóa).
    "ai_mcp_key_admin": (["read", "create", "delete"], "dept"),
}}


#  duoc-CR-816: bốn vai trò mẫu của phần Sản xuất (định mức, tên pháp lý, mã sản phẩm). KHÔNG gán ai: anh Được gán ở màn Phân quyền.
#  `bom`, `legal_name` vẫn nằm trong `_SYS_ENTITIES` nên `pur_manager` không có. Ma trận ở doc/erp/san-xuat/plans/261212-san-pham-p6-*.
#  Khai SAU `_CATALOG_READ` và dòng `product` đặt sau `**_CATALOG_READ` để ghi đè quyền đọc thường của `product`.
STD_ROLES["mfg_manager"] = {"name": "Sản xuất — Quản lý sản xuất", "source_limit": "production", "perms": {
    **_CATALOG_READ,
    "product": (["read", "create", "write", "approve"], "all"),
    "bom": (["read", "create", "write", "delete", "approve", "print", "export"], "all"),
    "legal_name": (["read", "print", "export"], "all"),
    #  Yêu cầu và Đơn hàng sản xuất (plan mục 11): xem hết, duyệt nhánh, đổi trạng thái, hủy và mở lại đơn, thấy đơn giá.
    "production_request": (["read", "print", "export"], "all"),
    #  Plan điều 30: Quản lý làm được mọi việc của Chuyên viên (lập, sửa, tách, gửi duyệt, ghi lần nhập, bỏ phần còn lại),
    #  cộng `cancel` riêng: Hủy đơn, mở lại đơn đã đóng, hoàn lại phần đã bỏ, đổi trạng thái trên đơn đã hủy.
    "production_order": (["read", "create", "write", "approve", "cancel", "print", "export"], "all"),
    "production_price": (["read", "write"], "all"),
    #  Plan điều 52: duyệt yêu cầu thanh toán cho nơi gia công như Quản lý thu mua; CHỈ nguồn `production`
    #  (cờ `source_limit` trên vai, điều 55), không thấy công nợ mua hàng. Ghi nhận đã chi vẫn ở Tài chính (chặn ở dịch vụ).
    "payable": (["read", "export"], "all"),
    "payment_request": (["read", "create", "write", "approve", "print", "export"], "all"),
}}
STD_ROLES["mfg_bom_editor"] = {"name": "Sản xuất — Lập định mức và khai mã", "perms": {
    **_CATALOG_READ,
    "product": (["read", "create", "write"], "all"),
    "bom": (["read", "create", "write", "delete", "print", "export"], "all"),
    "legal_name": (["read"], "all"),
}}
STD_ROLES["mfg_legal"] = {"name": "Sản xuất — Pháp lý", "perms": {
    **_CATALOG_READ,
    "product": (["read"], "all"),
    "bom": (["read", "print"], "all"),
    "legal_name": (["read", "create", "write", "delete", "print", "export"], "all"),
    #  Bộ phận Pháp lý duyệt chặng 1 của đơn: xem đơn và yêu cầu; ghi khối của mình theo nhánh duyệt, không theo khóa.
    "production_request": (["read"], "all"),
    "production_order": (["read"], "all"),
    #  duoc-CR-914: xem màn *Hạn giấy tờ nơi gia công*. DB đã có vai này thì migration `legallic914` chèn dòng quyền.
    "supplier_license": (["read"], "all"),
}}
#  Yêu cầu và Đơn hàng sản xuất (plan mục 11, hop-dong-api.md mục 3.1). KHÔNG gán ai. Kinh doanh không có `production_order`:
#  phần tiến độ của đơn hiện trên yêu cầu đọc ở máy chủ, không qua quyền đơn. Bộ phận ghi khối của mình theo nhánh duyệt
#  (người được khai ở bước duyệt), không theo khóa, nên năm vai bộ phận chỉ cần xem.
#  Plan điều 22: người lập sửa nháp của mình, người cùng phòng chỉ xem, trưởng phòng sửa theo phạm vi phòng. Một dòng quyền chỉ
#  mang một phạm vi cho mọi hành động, nên Kinh doanh gán HAI vai: `mfg_sales` (của mình) + `mfg_sales_team` (xem cả phòng).
STD_ROLES["mfg_sales"] = {"name": "Sản xuất — Kinh doanh lập yêu cầu", "perms": {
    **_CATALOG_READ,
    "production_request": (["read", "create", "write", "cancel", "print", "export"], "own"),
}}
STD_ROLES["mfg_sales_team"] = {"name": "Sản xuất — Kinh doanh xem yêu cầu cả phòng", "perms": {
    "production_request": (["read", "print", "export"], "dept"),
}}
STD_ROLES["mfg_sales_head"] = {"name": "Sản xuất — Trưởng phòng Kinh doanh duyệt yêu cầu", "perms": {
    **_CATALOG_READ,
    "production_request": (["read", "create", "write", "approve", "cancel", "print", "export"], "dept"),
}}
STD_ROLES["mfg_coordinator"] = {"name": "Sản xuất — Chuyên viên lên đơn", "source_limit": "production", "perms": {
    **_CATALOG_READ,
    "production_request": (["read", "print", "export"], "company"),
    #  `approve` của đơn = đổi trạng thái tay, trả về tự động, bỏ phần còn lại; Hủy đơn, mở lại, hoàn lại là `cancel`.
    "production_order": (["read", "create", "write", "approve", "print", "export"], "company"),
    #  Plan điều 52: lập yêu cầu thanh toán cho nơi gia công như nhân viên thu mua; CHỈ nguồn `production`.
    "payable": (["read"], "company"),
    "payment_request": (["read", "create", "write", "print", "export"], "company"),
}}
#  Gán KÈM vai Chuyên viên cho người được xem và sửa đơn giá gia công.
STD_ROLES["mfg_price"] = {"name": "Sản xuất — Đơn giá gia công", "perms": {
    "production_price": (["read", "write"], "company"),
}}
for _code, _name in (("mfg_dept_material", "Điều phối nguyên liệu"), ("mfg_dept_packaging", "Điều phối vật tư bao bì"),
                     ("mfg_dept_costing", "Giá vốn"), ("mfg_dept_incident", "Sự cố"), ("mfg_dept_qldl", "QLDL")):
    STD_ROLES[_code] = {"name": f"Sản xuất — Bộ phận {_name}", "perms": {
        **_CATALOG_READ,
        "production_request": (["read"], "company"),
        "production_order": (["read"], "company"),
    }}
STD_ROLES["mfg_bom_viewer"] = {"name": "Sản xuất — Xem định mức", "perms": {
    **_CATALOG_READ,
    "product": (["read"], "all"),
    "bom": (["read", "print"], "all"),
    "legal_name": (["read"], "all"),
}}
#  duoc-CR-938: cụm quyền dùng chung, gán kèm cho bất kỳ ai cần xem tab Thông tin của sản phẩm; không theo phòng ban.
STD_ROLES["product_info_viewer"] = {"name": "Sản phẩm — Xem thông tin chung", "perms": {
    "product": (["read"], "all"),
    "product_supplier_code": (["read"], "all"),
    "legal_name": (["read"], "all"),
    "product_file": (["read"], "all"),
}}
#  duoc-CR-944: như vai trên nhưng chỉ thấy mã loại THÀNH PHẨM. Dùng THAY vai trên: gán cả hai thì vẫn thấy mọi loại.
STD_ROLES["product_finished_info_viewer"] = {
    "name": "Sản phẩm — Xem thông tin thành phẩm", "item_role_limit": str(int(ItemRole.FINISHED)),
    "perms": dict(STD_ROLES["product_info_viewer"]["perms"])}
#  Gán kèm khi ai đó cần xem thêm giá mua cũ: chỉ mở đúng tab Lịch sử mua hàng.
STD_ROLES["product_purchase_viewer"] = {"name": "Sản phẩm — Xem lịch sử mua hàng", "perms": {
    "product_purchase_history": (["read"], "all"),
}}
#  duoc-CR-944: xem định mức của thành phẩm, chỉ phần vật tư bao bì; dòng nguyên liệu, bán thành phẩm vẫn bị che.
STD_ROLES["product_finished_bom_viewer"] = {"name": "Sản phẩm — Xem định mức thành phẩm", "perms": {
    "bom": (["read"], "all"),
}}
#  duoc-CR-944: xem đủ ba phần của định mức, kể cả định mức CỦA bán thành phẩm. Là công thức bí mật nên tách vai riêng, chỉ gán cho người cần.
STD_ROLES["product_formula_viewer"] = {"name": "Sản phẩm — Xem định mức bán thành phẩm", "perms": {
    **{entity: (["read"], "all") for entity in CONTENT_ENTITIES},
}}
#  duoc-CR-939: mở riêng trang Nơi gia công được phép cho người không xem định mức.
STD_ROLES["allowed_processor_viewer"] = {"name": "Sản phẩm — Xem nơi gia công được phép", "perms": {
    "allowed_processor": (["read"], "all"),
}}


#  ── Danh mục Loại hồ sơ (16/09/2026) ────────────────────────────────────────
#  Cùng lý lẽ với danh mục Chức vụ: **mọi vai trò phải ĐỌC được**, vì nó là
#  nguồn của ô chọn "Loại hồ sơ" trên màn hồ sơ. Thiếu `read` thì ô chọn rỗng
#  sạch và người dùng đọc ra "công ty chưa khai loại nào", trong khi thứ họ gặp
#  là một lỗi 403 bị nuốt (403 trên GET không bật toast). Chỉ `read` — thêm bớt
#  loại là việc của `dossier_admin`.
#
#  ⚠️ **Vòng này phải đứng Ở ĐÂY, sau MỌI dòng khai vai trò.** Ba vai trò
#  `hr_leave` · `coffee_admin` · `coffee_counter` được gán vào `STD_ROLES` bằng
#  phép gán rời phía trên, tức là SAU các vòng `setdefault` ở giữa tệp — vòng
#  nào đứng trước chúng thì không với tới. (Hệ quả: ba vai trò đó hiện KHÔNG có
#  `job_position.read`, một lỗ có sẵn từ duoc-CR-320; chưa sửa ở đợt này.)
for _role_info in STD_ROLES.values():
    _role_info["perms"].setdefault("dossier_type", (["read"], "all"))

#  Lịch làm việc: vòng `setdefault` ở phần Nghỉ phép chạy TRƯỚC khi `coffee_admin` ·
#  `coffee_counter` · `market_lookup` được khai nên ba vai trò đó hụt `read` (cùng cảnh `holiday`).
#  Vòng này đứng sau mọi khai báo vai trò để vét nốt; `setdefault` không đè `hr_leave`.
for _role_info in STD_ROLES.values():
    _role_info["perms"].setdefault("work_schedule", (["read"], "all"))


#  ── Cây thư mục văn bản (phase 03, duoc-CR-475) ─────────────────────────────
#  Cùng lý lẽ + cùng vị trí (SAU mọi dòng khai vai trò, kể cả `hr_leave` ·
#  `coffee_admin` · `coffee_counter` gán rời phía trên) với danh mục Loại hồ sơ
#  ngay trên: MỌI vai trò phải ĐỌC được cây thư mục — phục vụ tìm kiếm/duyệt
#  văn bản là việc của toàn công ty, không riêng phòng Văn thư. `vanban_xem`/
#  `vanban_sua` đã khai tay ở trên (giữ nguyên vì có trong `perms` sẵn);
#  `setdefault` không đè. Tạo/sửa/xóa thư mục vẫn chỉ `vanban_sua`.
for _role_info in STD_ROLES.values():
    _role_info["perms"].setdefault("doc_folder", (["read"], "all"))


#  ── Tab của trang sản phẩm (duoc-CR-927) ───────────────────────────────────
#  Sáu khóa mới tách ra từ khóa cũ, nên vai trò nào đang làm được gì thì vẫn làm được nấy: suy từ khóa cũ thay vì chép tay vào từng vai.
#  Migration `quyentab927` áp cùng bảng này cho vai trò đã có trên DB. Phải đứng SAU mọi dòng khai vai trò.
PRODUCT_TAB_SOURCES = {
    #  khóa mới: ((khóa cũ, hành động được chép), ...)
    **{entity: (("bom", ("read", "write")),) for entity in EXTRA_ENTITIES},
    "bom_where_used": (("bom", ("read",)),),
    "product_purchase_history": (("product", ("read",)),),
    "product_history": (("product", ("read",)),),
    "product_supplier_code": (("bom", ("read", "export")), ("supplier", ("read", "export")), ("product", ("write", "approve"))),
    "product_file": (("product", ("read", "create", "write")),),
}


def derive_product_tab_perms(perms: dict) -> dict:
    """Quyền của sáu khóa tab suy từ quyền cũ của cùng vai trò; khóa nào không suy ra được hành động nào thì vắng mặt."""
    out = {}
    for entity, sources in PRODUCT_TAB_SOURCES.items():
        actions = [a for a in _ALL_ACTIONS if any(a in kept and a in perms.get(src, ((), ""))[0] for src, kept in sources)]
        if "read" in actions:
            out[entity] = (actions, "all")
    return out


#  Nguyên liệu và bán thành phẩm là bí mật: hai vai này chỉ xem phần vật tư bao bì (anh Được chốt 29/12/2026). Ai cần thì tick tay.
ROLES_WITHOUT_FORMULA = ("mfg_legal", "mfg_bom_viewer")
#  Hai tab lịch sử phải được tick mới xem (duoc-CR-938): vai nền Nhân sự và vai chỉ xem thông tin chung không suy hai khóa này từ `product`.
PRODUCT_HISTORY_ENTITIES = ("product_purchase_history", "product_history")
ROLES_WITHOUT_HISTORY = ("employee", "product_info_viewer", "product_finished_info_viewer")
#  Vai cấp lẻ giữ đúng các khóa đã khai: xem định mức không kéo theo Dùng trong sản phẩm, Mã nhà cung cấp, Nơi gia công được phép (duoc-CR-944).
ROLES_WITHOUT_DERIVED_TABS = ("product_finished_bom_viewer", "product_formula_viewer")

for _code, _role_info in STD_ROLES.items():
    if _code in ROLES_WITHOUT_DERIVED_TABS:
        continue
    for _entity, _grant in derive_product_tab_perms(_role_info["perms"]).items():
        if _entity in EXTRA_ENTITIES and _code in ROLES_WITHOUT_FORMULA:
            continue
        if _entity in PRODUCT_HISTORY_ENTITIES and _code in ROLES_WITHOUT_HISTORY:
            continue
        _role_info["perms"][_entity] = _grant


#  duoc-CR-939: ai xem được định mức thì xem được nơi gia công được phép (như trước khi tách khóa); vai chỉ xem thông tin chung thì không.
for _code, _role_info in STD_ROLES.items():
    if _code not in ROLES_WITHOUT_DERIVED_TABS and "read" in _role_info["perms"].get("bom", ((), ""))[0]:
        _role_info["perms"].setdefault("allowed_processor", (["read"], "all"))


#  ── Mô tả một câu cho từng vai trò chuẩn (bao-CR-428) ─────────────────────
#  Hiện dưới tên vai trò ở màn Phân quyền và là câu trợ lý AI trả lời khi ai
#  hỏi "vai trò X là gì". Cố ý NGẮN — một câu, nói việc chứ không liệt kê khóa.
#  Seed CHỈ điền khi cột `description` đang trống (D-018): người quản trị sửa
#  câu này trên màn hình thì lần deploy sau vẫn giữ nguyên.
#
#  Luật đại ca chốt 19/09/2026: MỘT vai trò = MỘT chức năng; một người giữ
#  nhiều vai trò. Thêm vai trò mới thì thêm một dòng ở đây, đừng nhét thêm
#  việc vào vai trò có sẵn.
ROLE_DESCRIPTIONS = {
    "admin": "Quản trị toàn hệ thống: phân quyền, cấu hình, mọi phân hệ.",
    "employee": "Nhân viên thường: lập yêu cầu mua hàng và yêu cầu báo giá của mình.",
    "hr_profile": "Giữ hồ sơ nhân viên, kể cả trường nhạy cảm (CCCD, ngân hàng).",
    "dept_head": "Trưởng phòng: duyệt yêu cầu mua hàng và xem báo cáo của phòng mình.",
    "company_head": "Lãnh đạo công ty: xem yêu cầu mua hàng toàn công ty và dùng trợ lý AI.",
    "pur_staff": "Nhân viên thu mua: xử lý yêu cầu được giao, khảo sát giá, lập đơn hàng.",
    "pur_manager": "Quản lý thu mua: toàn quyền nghiệp vụ thu mua, không quản trị hệ thống.",
    "pur_dept_manager": "Quản lý thu mua của một phòng tự mua hàng, chỉ thấy phiếu của phòng mình.",
    "pur_dept_staff": "Nhân viên thu mua của một phòng: xử lý mọi phiếu đã duyệt của phòng mình.",
    "pur_dept_admin": "Admin thu mua của một phòng: quản danh mục, xem chứng từ thu mua đã duyệt của phòng mình, duyệt điều phối.",
    "pur_admin": "Admin thu mua: quản danh mục, xem mọi chứng từ thu mua nhưng không duyệt.",
    "help_admin": "Soạn và sửa bài trong Trung tâm hướng dẫn sử dụng.",
    "support": "Tiếp nhận và xử lý phiếu hỗ trợ của người dùng.",
    "forum_admin": "Quản trị Diễn đàn nội bộ: chuyên mục, ẩn hoặc xóa bài vi phạm.",
    "vanban_xem": "Chỉ xem văn bản của công ty mình, không sửa, không in.",
    "vanban_sua": "Soạn, sửa và gửi duyệt văn bản; không xóa, không tự duyệt.",
    "booking_dispatcher": "Điều phối xe: duyệt phiếu đặt xe, phân xe và tài xế.",
    "booking_manager": "Quản lý đội xe: điều phối và quản danh mục xe, tài xế.",
    "booking_driver": "Tài xế: xem và cập nhật chuyến xe được phân cho mình.",
    "booking_requester": "Người đặt xe: tạo và theo dõi phiếu đặt xe của mình.",
    "seal_clerk": "Văn thư: đóng dấu và hoàn thành phiếu duyệt dấu của công ty mình.",
    "seal_approver": "Trưởng bộ phận: duyệt phiếu xin đóng dấu của phòng mình.",
    "seal_admin": "Quản danh mục con dấu và xem mọi phiếu duyệt dấu.",
    "seal_director": "Giám đốc: nhận thông báo và xem phiếu đóng dấu đã duyệt của công ty mình.",
    "seal_legal": "Pháp lý: kiểm tra hồ sơ ở bước Pháp lý của luồng duyệt dấu, xem mọi phiếu duyệt dấu.",
    "dossier_admin": "Quản danh mục loại hồ sơ và kho hồ sơ công ty.",
    "hr_leave": "Quản lý nghỉ phép: loại nghỉ, ngày lễ, quỹ phép và đơn nghỉ của mọi người.",
    "coffee_admin": "Quản trị Điểm cà phê: chính sách, thành viên, chốt cấp phát kỳ.",
    "coffee_counter": "Quầy cà phê: chỉ tra cứu số dư của thành viên.",
    "market_lookup": "Tra cứu thị trường: xem, nạp và cấu hình dữ liệu giá tờ khai hải quan.",
    "ai_skill_admin": "Quản trị kho skill AI: soạn, xuất bản và gán quyền đọc mọi bộ skill; phát / thu hồi khóa AI hộ.",
    "ai_skill_editor": "Biên tập skill AI cho phòng mình: soạn, xuất bản, gán quyền đọc bộ của phòng; phát khóa AI hộ phòng mình.",
    "mfg_manager": "Quản lý sản xuất: toàn quyền định mức (kể cả duyệt, in, xuất), khai mã sản phẩm, xem tên pháp lý.",
    "mfg_bom_editor": "Lập định mức và khai mã sản phẩm: tạo, sửa, in, xuất định mức; chỉ xem tên pháp lý.",
    "mfg_legal": "Pháp lý sản xuất: lập và sửa tên pháp lý, hồ sơ, giấy tờ; xem hạn giấy phép nơi gia công, xem và in định mức; đổi trạng thái pháp lý của mã.",
    "mfg_bom_viewer": "Xem định mức: chỉ đọc và in định mức, không xuất tệp; dành cho giá vốn, kế toán, phòng lab.",
    "product_info_viewer": "Chỉ xem tab Thông tin của sản phẩm: thông tin chung, thuộc tính, mã nhà cung cấp, pháp lý, tệp đính kèm.",
    "product_finished_info_viewer": "Chỉ xem tab Thông tin, và chỉ của mã loại thành phẩm. Dùng thay vai Xem thông tin chung, không gán cả hai.",
    "product_purchase_viewer": "Xem lịch sử mua hàng của sản phẩm, có đơn giá mua; gán kèm vai trò xem được sản phẩm.",
    "product_finished_bom_viewer": "Xem định mức của thành phẩm, chỉ phần vật tư bao bì; nguyên liệu và bán thành phẩm bị che. Không sửa, in, xuất.",
    "product_formula_viewer": "Xem định mức đủ ba phần, gồm công thức bán thành phẩm; không sửa, không in, không xuất. Chỉ gán cho người được biết công thức.",
    "allowed_processor_viewer": "Xem trang Nơi gia công được phép và tên nơi gia công trong Pháp lý; không mở định mức.",
    "processing_contract_owner": "Sửa hợp đồng gia công do chính mình lập; gán kèm vai trò Kho sản xuất.",
    "stock_keeper": "Thủ kho một hay vài kho được gán: lập, xác nhận xuất, nhận hàng, in phiếu ở kho mình; không xem tiền, "
                    "không hủy phiếu.",
}


def fill_role_description(db, role, code, commit: bool = True):
    """Điền mô tả mặc định cho vai trò ĐANG TRỐNG mô tả. Không ghi đè câu đã sửa tay.

    `commit=False`: để nơi gọi gom vào MỘT giao dịch (vai mới + quyền + mô tả, duoc-CR-816)."""
    if getattr(role, "description", None):
        return False
    text = ROLE_DESCRIPTIONS.get(code)
    if not text:
        return False
    role.description = text
    db.add(role)
    if commit:
        db.commit()
    return True


def seed_standard_roles(db):
    """Tạo các vai trò chuẩn + ma trận quyền. Không tạo user; gán cho nhân sự ở màn Phân quyền.

    QUAN TRỌNG — seed chạy MỖI LẦN khởi động container (start.prod.sh), nên ma trận quyền chỉ
    được nạp cho vai trò VỪA ĐƯỢC TẠO. Vai trò đã tồn tại thì GIỮ NGUYÊN quyền trên DB: người
    quản trị sửa gì ở màn "Phân quyền" thì lần deploy sau vẫn còn.
    Muốn áp lại đúng theo STD_ROLES: đặt SEED_FORCE_SYNC=true trong .env, restart api, rồi tắt.
    """
    for code, info in STD_ROLES.items():
        role = db.query(Role).filter(Role.code == code).first()
        is_new = role is None
        if is_new:
            #  duoc-CR-816: vai MỚI + quyền + mô tả đi cùng MỘT giao dịch. Trước đây `Role` commit trước, quyền commit sau:
            #  sập giữa hai lần để lại vai rỗng mà lần sau coi là "đã có" (D-018) và không bao giờ nạp quyền.
            role = Role(code=code, name=info["name"], source_limit=info.get("source_limit", ""),
                        item_role_limit=info.get("item_role_limit", ""))
            db.add(role)
            db.flush()
        # bao-CR-428: mô tả chỉ điền khi trống — chạy cho cả vai trò cũ, KHÔNG qua cổng FORCE_SYNC.
        fill_role_description(db, role, code, commit=not is_new)
        if not is_new and not FORCE_SYNC:
            continue   # vai trò đã có trên DB -> KHÔNG đụng vào quyền đã chỉnh tay
        existing = {p.entity for p in db.query(Permission).filter(Permission.role_id == role.id).all()}
        for entity, (actions, scope) in info["perms"].items():
            if entity in existing:
                continue
            db.add(Permission(
                role_id=role.id, entity=entity, scope=scope,
                can_read="read" in actions, can_create="create" in actions,
                can_write="write" in actions, can_delete="delete" in actions,
                can_approve="approve" in actions, can_cancel="cancel" in actions,
                can_print="print" in actions, can_export="export" in actions,
                can_import="import" in actions,
            ))
        db.commit()

    if not FORCE_SYNC:
        return   # phần dưới GHI ĐÈ scope trên DB — chỉ chạy khi cố ý đồng bộ lại

    # Ép scope PYC theo mô hình mới: NV thu mua = 'assigned' (chỉ phiếu của mình / được gán,
    # KHÔNG thấy mọi phiếu đã duyệt — khớp tài liệu); Admin thu mua giữ 'proc'.
    for role_code, scope in [("pur_staff", "assigned"), ("pur_admin", "proc")]:
        role = db.query(Role).filter(Role.code == role_code).first()
        if role:
            db.query(Permission).filter(
                Permission.role_id == role.id, Permission.entity == "purchase_request"
            ).update({"scope": scope}, synchronize_session=False)
    # ĐMH: NV thu mua chỉ thấy đơn mình tạo / NSPT là mình (assigned), giống YCMH — áp cả DB cũ
    _ps = db.query(Role).filter(Role.code == "pur_staff").first()
    if _ps:
        db.query(Permission).filter(
            Permission.role_id == _ps.id, Permission.entity == "purchase_order"
        ).update({"scope": "assigned", "can_delete": True}, synchronize_session=False)  # xóa được đơn NHÁP của mình
    db.commit()


#  bao-CR-810: vai trò mẫu CHỈ cho máy lập trình (không nằm trong STD_ROLES nên `seed_prod` không tạo; prod cấu hình tay). Thủ kho
#  thấy đơn qua bảng gán kho (`tab_warehouse_keeper`), nên `goods_receipt` phạm vi `own`; không cấp ĐMH, phiếu kho, giá trị kho.
LOCAL_SAMPLE_ROLES = {
    "warehouse_receiver": {"name": "Thủ kho nhận hàng theo ĐMH (mẫu máy lập trình)", "perms": {
        "goods_receipt": (["read", "write"], "own"),
        "warehouse": (["read"], "all"),
        "product": (["read"], "all"),
        "unit": (["read"], "all"),
        "company": (["read"], "all"),
    }},
}


def seed_local_sample_roles(db):
    """Tạo vai trò mẫu của máy lập trình (chỉ `seed.py` gọi). Vai trò đã có thì giữ nguyên quyền."""
    for code, info in LOCAL_SAMPLE_ROLES.items():
        if db.query(Role).filter(Role.code == code).first() is not None:
            continue
        role = Role(code=code, name=info["name"])
        db.add(role)
        db.flush()
        for entity, (actions, scope) in info["perms"].items():
            db.add(Permission(role_id=role.id, entity=entity, scope=scope, can_read="read" in actions,
                              can_create="create" in actions, can_write="write" in actions))
        db.commit()


def resync_role_perms(db, code: str, perms: dict):
    """Ghi ĐÈ toàn bộ ma trận quyền của 1 vai trò theo `perms` (xóa cũ → tạo lại).

    NGUY HIỂM: xóa sạch phân quyền admin đã chỉnh trên UI. CHỈ gọi trong nhánh FORCE_SYNC."""
    role = db.query(Role).filter(Role.code == code).first()
    if not role:
        return
    db.query(Permission).filter(Permission.role_id == role.id).delete(synchronize_session=False)
    for entity, (actions, scope) in perms.items():
        db.add(Permission(
            role_id=role.id, entity=entity, scope=scope,
            can_read="read" in actions, can_create="create" in actions,
            can_write="write" in actions, can_delete="delete" in actions,
            can_approve="approve" in actions, can_cancel="cancel" in actions,
            can_print="print" in actions, can_export="export" in actions,
            can_import="import" in actions,
        ))
    db.commit()


def seed_help_admin(db, company_id):
    """Tài khoản quản trị riêng cho app Help Center (idempotent).

    Đăng nhập bằng mã nhân viên HDSD0001 hoặc username 'helpadmin'.
    Mật khẩu mặc định 'helpadmin' — đổi qua biến môi trường HELP_ADMIN_PASSWORD.
    """
    role = db.query(Role).filter(Role.code == "help_admin").first()
    if not role:
        return  # seed_standard_roles chưa chạy — không nên xảy ra

    emp = db.query(Employee).filter(Employee.code == "HDSD0001").first()
    if not emp:
        emp = Employee(code="HDSD0001", full_name="Quản trị Hướng dẫn sử dụng",
                       company_id=company_id, position="Quản trị HDSD", is_active=True)
        db.add(emp)
        db.commit()
        db.refresh(emp)

    user = db.query(User).filter(User.employee_id == emp.id).first()
    if not user:
        user = User(email="helpadmin", employee_id=emp.id,
                    password_hash=hash_password(os.getenv("HELP_ADMIN_PASSWORD", "helpadmin")),
                    is_active=True)
        db.add(user)
        db.commit()
        db.refresh(user)

    if not db.query(UserRole).filter(UserRole.user_id == user.id,
                                     UserRole.role_id == role.id).first():
        db.add(UserRole(user_id=user.id, role_id=role.id))
        db.commit()
    print("Help Center admin: helpadmin (hoặc HDSD0001)")


_HOME_SECTIONS = [
    ("quick_start", "Bắt đầu ngay", 0),
    ("categories", "Các Phân hệ", 1),
    ("faq", "Không tìm thấy điều bạn cần?", 2),
    ("tips", "Mẹo tra cứu", 3),
]


def seed_help_home_sections(db):
    """4 khung cấu hình trang chủ Help Center (idempotent — chỉ tạo nếu chưa có `key` đó,
    KHÔNG ghi đè title mà người dùng đã tự sửa qua trang quản trị)."""
    from app.modules.help_center.model import HelpHomeSection

    existing = {s.key for s in db.query(HelpHomeSection).all()}
    for key, title, sort_order in _HOME_SECTIONS:
        if key not in existing:
            db.add(HelpHomeSection(key=key, title=title, is_visible=True, sort_order=sort_order))
    db.commit()


def seed_category_assignees(db):
    """Nạp phân công NSTM mẫu (SAMPLE_CATEGORY_ASSIGNEES) — CHỈ khi bảng còn RỖNG.

    Giống phòng ban mẫu: seed chạy lại mỗi lần khởi động, nên nếu nạp vô điều kiện thì
    mỗi lần deploy sẽ dựng lại đúng những dòng người dùng vừa xóa trên UI.

    Bỏ qua dòng nào không tìm thấy phân loại/nhân sự tương ứng (môi trường khác có thể
    chưa nạp danh mục đó, hoặc đã tắt tài khoản demo bằng SEED_DEMO_ACCOUNTS=false).
    """
    from app.modules.category_assignee.model import CategoryAssignee

    if db.query(CategoryAssignee).count():
        return 0

    groups = {g.name.strip().upper(): g.id for g in db.query(ItemGroup).all() if g.name}
    emps = {e.code.strip().upper(): e.id for e in db.query(Employee).all() if e.code}
    n = 0
    for group_name, primary_code, backup_code in SAMPLE_CATEGORY_ASSIGNEES:
        gid = groups.get(group_name.upper())
        pid = emps.get(primary_code.upper())
        if not gid or not pid:
            continue
        db.add(CategoryAssignee(item_group_id=gid, primary_employee_id=pid,
                                backup_employee_id=emps.get(backup_code.upper(), 0) if backup_code else 0))
        n += 1
    db.commit()
    return n


def cleanup_legacy_staff_role(db):
    """Gộp vai trò legacy 'Nhân viên' (code STAFF) vào 'Nhân sự' (code employee) rồi XÓA.
    Idempotent: chỉ chạy khi vẫn còn vai trò STAFF."""
    staff = db.query(Role).filter(Role.code == "STAFF").first()
    if not staff:
        return
    emp_role = db.query(Role).filter(Role.code == "employee").first()
    if emp_role:
        # 1) Nhân sự để role_name = tên STAFF → đổi sang tên 'Nhân sự'
        db.query(Employee).filter(Employee.role_name == staff.name).update(
            {"role_name": emp_role.name}, synchronize_session=False)
        # 2) Tài khoản đang gán vai trò STAFF → chuyển sang vai trò employee (khỏi mất quyền)
        staff_uids = [ur.user_id for ur in db.query(UserRole).filter(UserRole.role_id == staff.id).all()]
        for uid in staff_uids:
            if db.query(UserRole).filter(UserRole.user_id == uid, UserRole.role_id == emp_role.id).first():
                db.query(UserRole).filter(UserRole.user_id == uid, UserRole.role_id == staff.id).delete(
                    synchronize_session=False)   # đã có vai trò employee → chỉ bỏ gán STAFF
            else:
                db.query(UserRole).filter(UserRole.user_id == uid, UserRole.role_id == staff.id).update(
                    {"role_id": emp_role.id}, synchronize_session=False)
    # 3) Dọn quyền + scope + gán còn sót của STAFF rồi xóa vai trò
    from app.modules.user.model import UserScope
    db.query(Permission).filter(Permission.role_id == staff.id).delete(synchronize_session=False)
    db.query(UserScope).filter(UserScope.role_id == staff.id).delete(synchronize_session=False)
    db.query(UserRole).filter(UserRole.role_id == staff.id).delete(synchronize_session=False)
    db.delete(staff)
    db.commit()


def assign_default_roles(db):
    """Tài khoản nào CHƯA có vai trò → gán 'Nhân sự' (employee) để ai cũng tạo/xem PYC của mình.
    Không đụng tài khoản đã có vai trò (admin, đã gán tay...)."""
    emp_role = db.query(Role).filter(Role.code == "employee").first()
    if not emp_role:
        return 0
    assigned = {ur.user_id for ur in db.query(UserRole).all()}
    n = 0
    for u in db.query(User).all():
        if u.id not in assigned:
            db.add(UserRole(user_id=u.id, role_id=emp_role.id))
            n += 1
    if n:
        db.commit()
    return n


def ensure_admin_role(db):
    """Vai trò 'admin' (quản trị hệ thống) + quyền đầy đủ cho MỌI entity.

    CỐ Ý chạy mỗi lần khởi động: đây là vai trò "chìa khóa dự phòng" — không được để phân hệ mới
    ra đời mà admin hệ thống không vào được.

    ⚠️ NGOẠI LỆ CÓ CHỦ ĐÍCH của D-018 "seed không ghi đè phân quyền" — CHỈ cho vai trò `admin`
    (bao-CR-523, khách chốt 30/09/2026): vai trò Quản trị hệ thống LUÔN FULL mọi
    `ENTITIES × ACTIONS`, phạm vi `all`. Nên ngoài việc THÊM entity còn thiếu, hàm này còn
    ÉP LẠI những dòng có sẵn bị bỏ tick / thu hẹp phạm vi (prod 30/09: 70 dòng cho 72 entity,
    chỉ 64 dòng đủ). Cửa ghi ma trận (`privilege_escalation.block_admin_role_reduction`) đã chặn
    làm hụt từ giao diện; bước này dọn phần lệch có từ trước và phần lệch do sửa tay dưới DB.
    Vai trò khác — kể cả `ADMINISTRATOR` đời cũ — vẫn giữ luật cũ: chỉ THÊM, không sửa dòng có sẵn.
    """
    admin_role = db.query(Role).filter(Role.code == "admin").first()
    if not admin_role:
        admin_role = Role(code="admin", name="Quản trị hệ thống")
        db.add(admin_role)
        db.commit()
        db.refresh(admin_role)
    fill_role_description(db, admin_role, "admin")

    full_flags = {f"can_{action}": True for action in ACTIONS}
    for _ar in db.query(Role).filter(Role.code.in_(["admin", "ADMINISTRATOR"])).all():
        rows = db.query(Permission).filter(Permission.role_id == _ar.id).all()
        existing = {p.entity for p in rows}
        for entity in ENTITIES:
            if entity not in existing:
                db.add(Permission(role_id=_ar.id, entity=entity, scope="all", **full_flags))
        if _ar.code != "admin":
            continue
        repaired = 0
        for p in rows:
            if p.entity not in ENTITIES:
                continue
            if p.scope != "all" or not all(getattr(p, key) for key in full_flags):
                for key in full_flags:
                    setattr(p, key, True)
                p.scope = "all"
                repaired += 1
        if repaired:
            print(f"Vai trò Quản trị hệ thống: ép lại đủ quyền cho {repaired} dòng bị làm hụt.")
    db.commit()
    return admin_role


def force_resync_roles(db):
    """GHI ĐÈ phân quyền các vai trò chuẩn về đúng STD_ROLES (chỉ chạy khi SEED_FORCE_SYNC=true).

    Gồm các bản vá dữ liệu một lần cho DB seed từ đời trước; đã áp xong ở local/dev/prod.
    Mặc định KHÔNG chạy để deploy không xóa phân quyền admin chỉnh tay trên màn "Phân quyền"."""
    if not FORCE_SYNC:
        return
    # Bổ sung can_cancel cho các vai trò quản trị (admin, ADMINISTRATOR) tạo trước khi có action 'cancel'
    admin_role_ids = [r.id for r in db.query(Role).filter(Role.code.in_(["admin", "ADMINISTRATOR"])).all()]
    if admin_role_ids:
        db.query(Permission).filter(Permission.role_id.in_(admin_role_ids), Permission.can_cancel == False).update({"can_cancel": True}, synchronize_session=False)
    # QL thu mua "Ghi nhận đã chi" (pay) cần quyền write trên payment_request — áp cả DB đã seed trước đây
    _pm = db.query(Role).filter(Role.code == "pur_manager").first()
    if _pm:
        db.query(Permission).filter(
            Permission.role_id == _pm.id, Permission.entity == "payment_request"
        ).update({"can_write": True}, synchronize_session=False)
    db.commit()

    # Sửa phạm vi employee-read cho các vai trò đã seed trước đây (khi còn để "all").
    # Danh sách nhân sự phải giới hạn theo phòng ban/công ty của người xem.
    _EMP_READ_SCOPE = {"dept_head": "dept", "company_head": "company",
                       "pur_staff": "dept"}   # pur_manager giờ full (như admin) — không giới hạn employee
    for rcode, sc in _EMP_READ_SCOPE.items():
        r = db.query(Role).filter(Role.code == rcode).first()
        if r:
            db.query(Permission).filter(
                Permission.role_id == r.id, Permission.entity == "employee",
                Permission.scope == "all",
            ).update({"scope": sc}, synchronize_session=False)
    db.commit()

    # CR-117: hạ phạm vi HỢP ĐỒNG từ 'all' về 'company' cho các vai trò không phải quản lý.
    # Trước CR-117 entity `contract` không có trong SCOPE_FIELDS nên phạm vi ghi gì cũng
    # KHÔNG lọc — mọi DB đang chạy đều để 'all' vì nó vô hại. Nay bộ lọc ăn thật, phải áp lại.
    # Chỉ hạ dòng đang là 'all'; vai trò nào đã được chỉnh tay xuống 'own'/'dept' thì để yên.
    # (pur_admin không nằm ở đây — nó được ghi đè trọn gói bằng resync_role_perms bên dưới.)
    for rcode in ("dept_head", "company_head", "pur_staff"):
        r = db.query(Role).filter(Role.code == rcode).first()
        if r:
            db.query(Permission).filter(
                Permission.role_id == r.id, Permission.entity == "contract",
                Permission.scope == "all",
            ).update({"scope": "company"}, synchronize_session=False)
    db.commit()

    # Cập nhật lại 2 vai trò thu mua theo phân quyền mới:
    #  - Quản lý thu mua: toàn quyền nghiệp vụ (như admin, trừ user/role/setting)
    #  - Admin thu mua: CRUD danh mục, nghiệp vụ chỉ đọc (proc)
    resync_role_perms(db, "pur_manager", STD_ROLES["pur_manager"]["perms"])
    resync_role_perms(db, "pur_admin", STD_ROLES["pur_admin"]["perms"])

    # Task 5 (CR-007): gỡ quyền xem NCC (supplier.read) khỏi vai trò nhân viên cơ bản.
    _basic_role_ids = [r.id for r in db.query(Role).filter(Role.code.in_(["employee", "staff"])).all()]
    if _basic_role_ids:
        db.query(Permission).filter(Permission.role_id.in_(_basic_role_ids),
                                    Permission.entity == "supplier").delete(synchronize_session=False)
        db.commit()
    print("SEED_FORCE_SYNC=true: đã ghi đè ma trận quyền các vai trò chuẩn theo app/seed.py.")


def ensure_default_product_brand(db) -> bool:
    """bao-CR-810 N13 (rà D18/D19 vòng 4): bảo đảm danh mục có thương hiệu hàng hóa DEGO, để `stock.receipt_brand` luôn trả được
    DEGO cho mã chưa có thương hiệu (thiếu DEGO thì lần nhận theo ĐMH vào dòng trống, nạp tồn ban đầu sau đó vào dòng DEGO: cùng mã
    cùng kho tách hai dòng tồn). Chỉ thêm khi chưa có (so mã không phân biệt hoa thường), không ghi đè. Nơi gọi tự commit.

    Bản rà vòng 5 N24: DEGO do seed tạo KHÔNG có công ty mặc định (`default_company_id` trống); nạp tồn ban đầu vẫn lấy công ty theo
    `--brand-company` trong lượt nạp nhưng không lưu vào thương hiệu, ai cần thì khai ở màn thương hiệu. DEGO đã ngưng dùng vẫn là
    thương hiệu mặc định (`find_default_brand_id` không lọc `is_active`). Người dùng xóa DEGO (được khi chưa mã nào dùng) thì lần
    deploy sau seed tạo lại: cố ý, khác nếp *thứ đã xóa không tự mọc lại*, vì luật *mã chưa có thương hiệu thì DEGO* cần nó."""
    from app.modules.product.model import ProductBrand
    from app.modules.stock.receipt_brand import DEFAULT_BRAND_CODE, find_default_brand_id

    if find_default_brand_id(db):
        return False
    db.add(ProductBrand(code=DEFAULT_BRAND_CODE, name=DEFAULT_BRAND_CODE, is_active=True))
    db.flush()
    return True


def seed_cost_types(db) -> int:
    """bao-CR-453: nạp 15 loại chi phí thu mua gốc vào `tab_po_cost_type` — CHỈ THÊM mã còn thiếu.

    Không ghi đè tên / nhóm / NCC mặc định người dùng đã sửa trên màn danh mục (D-018). Chạy
    được ở cả local, dev lẫn prod; migration đã seed sẵn nên trên DB đã nâng cấp hàm này
    thường không thêm gì. Trả về số dòng vừa thêm.
    """
    from app.modules.purchase_order.model import DEFAULT_COST_TYPES, POCostType

    existing = {int(code) for (code,) in db.query(POCostType.code).all()}
    added = 0
    for code, name, group_kind, creates_payable, default_supplier_code, sort_order in DEFAULT_COST_TYPES:
        if code in existing:
            continue
        db.add(POCostType(code=code, name=name, group_kind=group_kind, creates_payable=creates_payable,
                          default_supplier_code=default_supplier_code, sort_order=sort_order,
                          is_active=True))
        added += 1
    if added:
        db.commit()
    return added


SAMPLE_WORK_TASK_TYPES = [
    # mã, tên, giờ ước lượng mặc định
    ("BAO_GIA_NCC", "Báo giá nhà cung cấp", 4),
    ("KHAO_SAT_GIA", "Khảo sát giá thị trường", 6),
    ("SOAN_HOP_DONG", "Soạn hợp đồng", 8),
    ("DOI_SOAT_CONG_NO", "Đối soát công nợ", 3),
]


def seed_work_task_types(db) -> int:
    """duoc-CR-656: vài loại việc mẫu cho Dự án (dùng chung, `company_id = 0`) — CHỈ local, chỉ thêm mã còn thiếu."""
    from decimal import Decimal

    from app.modules.work.task_type_model import WorkTaskType

    have = {c for (c,) in db.query(WorkTaskType.code).filter(WorkTaskType.company_id == 0).all()}
    added = 0
    for i, (code, name, hours) in enumerate(SAMPLE_WORK_TASK_TYPES):
        if code in have:
            continue
        db.add(WorkTaskType(company_id=0, code=code, name=name, default_estimate_hours=Decimal(hours), sort_order=i))
        added += 1
    if added:
        db.commit()
    return added


# ---- Phân hệ VĂN THƯ · danh mục nền ----
# Ba sổ mở sẵn cho pháp nhân đầu tiên: đến / đi / nội bộ.
# Mỗi sổ một bộ đếm riêng, đếm lại từ 1 mỗi năm — đúng lệ hành chính.
SAMPLE_DOCUMENT_BOOKS = [
    # mã, tên sổ, loại (1 đến · 2 đi · 3 nội bộ), tiền tố số
    ("SD001", "Sổ văn bản đến", 1, "VBĐ"),
    ("SDI001", "Sổ văn bản đi", 2, "VBĐI"),
    ("SNB001", "Sổ văn bản nội bộ", 3, "NB"),
]

SAMPLE_EXTERNAL_PARTIES = [
    ("SKHDT", "Sở Kế hoạch và Đầu tư", 1),
    ("CUCTHUE", "Cục Thuế TP.HCM", 1),
    ("VCB", "Ngân hàng Vietcombank — CN Tân Bình", 2),
]


def seed_document_phase1(db):
    """Nạp insert-only dữ liệu A01, C20, A04, A05 và dòng A06 pháp nhân gốc.

    Chỉ thêm bản ghi còn thiếu và điền ô đang rỗng. Không ghi đè mã người dùng
    đã sửa, vì các mã này có thể đã xuất hiện trên văn bản ban hành.
    """
    changed = 0

    existing_types = {row.code.upper(): row for row in db.query(DocType).all()}
    #  duoc-CR-629 (review H3): loại HDLD có sẵn mà KHÔNG phải do seed tạo → KHÔNG tự sửa (có thể do văn thư
    #  tự lập cho HĐ giấy), chỉ kêu to. Văn bản loại này sẽ bị ẩn nếu không gắn với HĐLĐ nào.
    if "HDLD" in existing_types:
        from app.modules.document.labor_contract_archive_access import check_doc_type
        for problem in check_doc_type(db):
            logging.getLogger("app.seed").error(
                "CR-629 ĐIỀU KIỆN DỪNG TRIỂN KHAI: %s — xem plans/261019-0935-hdld-sinh-van-ban-luu-tru-cr629/phase-05", problem)
    for values in ALL_DOC_TYPES:
        if values["code"].upper() in existing_types:
            continue
        row = DocType(**values)
        db.add(row)
        existing_types[values["code"].upper()] = row
        changed += 1

    #  duoc-CR-629b: mẫu HĐLĐ (template_kind=2) nằm chung bảng mẫu văn bản; migration `lbrct03` đặt
    #  `doc_type_id` = loại HDLD nếu loại đã có lúc chạy, không thì 0. Điền bù Ở ĐÂY (insert-only: chỉ ô đang 0).
    hdld = existing_types.get("HDLD")
    if hdld is not None:
        db.flush()
        from app.modules.labor_contract.template_model import LaborContractTemplate
        for tpl in db.query(LaborContractTemplate).filter(LaborContractTemplate.doc_type_id == 0).all():
            tpl.doc_type_id = hdld.id
            changed += 1

    #  Mức mật / độ khẩn. Insert-only theo `code`: bảy dòng gốc phải luôn có
    #  mặt (số trên `tab_document` mới tra ra tên), nhưng tên và mô tả thì quản
    #  trị sửa được trên giao diện — seed chạy lại ở mỗi lần deploy, ghi đè là
    #  xóa mất chữ người ta vừa sửa.
    existing_levels = {row.code.upper() for row in db.query(SecurityLevel).all()}
    for values in SECURITY_LEVELS:
        if values["code"].upper() in existing_levels:
            continue
        db.add(SecurityLevel(**values, is_active=True))
        existing_levels.add(values["code"].upper())
        changed += 1

    existing_companies = {row.code.upper(): row for row in db.query(Company).all()}
    #  bao-CR-535: mã số thuế đã thuộc công ty khác (khác MÃ) thì KHÔNG tạo thêm — một pháp nhân
    #  một mã số thuế (bao-CR-534). Thiếu chốt này seed đẻ lại "DEGO HOLDING" mỗi lần deploy sau
    #  khi bao-CR-532 đã gộp nó vào "DEGO".
    taken_tax_codes = {"".join((row.tax_code or "").split()).upper()
                       for row in existing_companies.values()} - {""}
    for values in DOCUMENT_COMPANIES:
        row = existing_companies.get(values["code"].upper())
        if row is None:
            tax_key = "".join((values.get("tax_code") or "").split()).upper()
            if tax_key and tax_key in taken_tax_codes:
                continue
            taken_tax_codes.add(tax_key)
            row = Company(**values, is_active=True)
            db.add(row)
            existing_companies[values["code"].upper()] = row
            changed += 1
            continue
        first_document_backfill = not (row.short_name or "").strip()
        for field in ("issue_code", "short_name"):
            if not (getattr(row, field, "") or "").strip() and values.get(field):
                setattr(row, field, values[field])
                changed += 1
        # Chỉ điền level cùng lần backfill dữ liệu Văn thư đầu tiên. Những lần
        # startup sau không ghi đè cấp pháp nhân mà người dùng đã chỉnh trên UI.
        if first_document_backfill and row.level != values["level"]:
            row.level = values["level"]
            changed += 1

    db.flush()

    employee_by_code = {row.code.upper(): row for row in db.query(Employee).all()}
    for department in db.query(Department).all():
        config = DEPARTMENT_DOCUMENT_CONFIG.get((department.code or "").upper())
        if config and not (department.issue_code or "").strip():
            department.issue_code = config["issue_code"]
            department.kind = config["kind"]
            changed += 1

        manager_code = (config or {}).get("manager_employee_code", "").upper()
        manager = employee_by_code.get(manager_code) if manager_code else None
        if manager and not department.manager_id:
            department.manager_id = manager.id
            changed += 1

        if not department.company_id:
            continue
        link = (
            db.query(DepartmentCompany)
            .filter(DepartmentCompany.department_id == department.id,
                    DepartmentCompany.company_id == department.company_id)
            .one_or_none()
        )
        if link is None:
            db.add(DepartmentCompany(
                department_id=department.id,
                company_id=department.company_id,
                manager_employee_id=department.manager_id or None,
                issue_code_override="",
                is_active=department.is_active,
            ))
            changed += 1
        elif not link.manager_employee_id and department.manager_id:
            link.manager_employee_id = department.manager_id
            changed += 1

    db.flush()
    changed += _seed_doc_type_link_rules(db, existing_types)

    db.commit()
    return changed


def _seed_doc_type_link_rules(db, types_by_code: dict) -> int:
    """E01 — bảy dòng quy tắc quan hệ mẫu. INSERT-ONLY.

    Không ghi đè dòng đã có: Hành chính chỉnh "bắt buộc hay không" trên giao diện
    rồi mà seed đè lại thì mỗi lần deploy là một lần chặn nhầm người gửi duyệt.
    """
    from app.modules.doc_catalog.link_rule_model import DocTypeLinkRule

    added = 0
    for source_code, relation, target_code, required, min_count, max_count in DOC_TYPE_LINK_RULES:
        source = types_by_code.get(source_code.upper())
        target = types_by_code.get(target_code.upper())
        if source is None or target is None:
            continue
        exists = (
            db.query(DocTypeLinkRule.id)
            .filter(DocTypeLinkRule.source_type_id == source.id,
                    DocTypeLinkRule.relation == relation,
                    DocTypeLinkRule.target_type_id == target.id)
            .first()
        )
        if exists:
            continue
        db.add(DocTypeLinkRule(
            source_type_id=source.id, relation=relation, target_type_id=target.id,
            is_required=required, min_count=min_count, max_count=max_count,
        ))
        added += 1
    return added


def seed_doc_catalog(db, company_id=0):
    """Danh mục phụ phân hệ Văn thư — CHỈ nạp khi bảng còn rỗng.

    Bảng có dữ liệu rồi thì bỏ qua hoàn toàn: seed chạy lại mỗi lần deploy, nạp
    đè sẽ dựng lại đúng những loại mà Hành chính vừa xóa trên giao diện.
    """
    n = 0
    if db.query(DocumentBook).count() == 0 and company_id:
        for code, name, kind, prefix in SAMPLE_DOCUMENT_BOOKS:
            db.add(DocumentBook(code=code, name=name, kind=kind, number_prefix=prefix,
                                company_id=company_id, reset_yearly=True, start_no=1,
                                is_active=True))
            n += 1

    if db.query(ExternalParty).count() == 0:
        for code, name, kind in SAMPLE_EXTERNAL_PARTIES:
            db.add(ExternalParty(code=code, name=name, kind=kind, is_active=True))
            n += 1

    # Mã đi vào số hiệu văn bản: điền cho pháp nhân đang BỎ TRỐNG, lấy từ `code`
    # nếu mã đó vốn đã chỉ có chữ và số ("DEGO", "IDA"). Mã có dấu hoặc khoảng
    # trắng thì để trống — Hành chính khai tay, chứ tự bịa ra một mã rồi cấp số
    # theo nó là không rút lại được (P1-T05 khóa mã sau khi đã cấp số).
    for company in db.query(Company).filter(
            (Company.issue_code == "") | (Company.issue_code.is_(None))).all():
        candidate = (company.code or "").strip().upper()
        if candidate.isalnum() and len(candidate) <= 20:
            company.issue_code = candidate
            n += 1

    db.commit()
    return n


def seed_sample_documents(db, company_id=0):
    """Vài văn bản mẫu — **CHỈ dùng cho máy local**, `seed_prod.py` không gọi hàm này.

    Có mẫu để mở màn hình lên là thấy ngay bảng danh sách, trang chi tiết và tab
    phiên bản trông ra sao, chứ không phải một bảng trắng. Chỉ nạp khi bảng còn
    rỗng — nạp đè sẽ dựng lại đúng những bản ghi vừa bị xóa lúc thử nghiệm.
    """
    from datetime import date

    from app.modules.document.model import (STATUS_DRAFT, STATUS_EFFECTIVE,
                                            Document)
    from app.modules.document.version_model import (CHANGE_MAJOR, VERSION_APPROVED,
                                                    VERSION_DRAFT, VERSION_SUPERSEDED,
                                                    DocumentVersion)

    if db.query(Document).count() or not company_id:
        return 0

    doc_types = {t.code: t for t in db.query(DocType).all()}
    employee = db.query(Employee).first()
    department = db.query(Department).first()
    if not doc_types or not employee:
        return 0

    owner_id = employee.id
    dept_id = department.id if department else None

    def add_document(type_code, title, summary, status, versions):
        from app.modules.document import numbering

        doc_type = doc_types.get(type_code)
        if not doc_type:
            return 0
        doc = Document(
            doc_type_id=doc_type.id, company_id=company_id, department_id=dept_id,
            owner_employee_id=owner_id, drafter_employee_id=owner_id,
            title=title, summary=summary, keywords="mẫu, thử nghiệm",
            secrecy_level=doc_type.default_secrecy, urgency=1, status=status,
            effective_date=date.today() if status == STATUS_EFFECTIVE else None,
        )
        db.add(doc)
        db.flush()

        #  Văn bản mẫu đang có hiệu lực thì phải có số hiệu thật — một văn bản
        #  "có hiệu lực" mà bỏ trống ô số hiệu là hình ảnh sai ngay từ dữ liệu
        #  mẫu. Đi qua đúng bộ cấp số chứ không gán chuỗi tay.
        if status == STATUS_EFFECTIVE:
            numbering.assign(db, doc, doc_type, date.today().year)

        last = None
        for major, minor, ver_status, html, change in versions:
            version = DocumentVersion(
                document_id=doc.id, major=major, minor=minor, status=ver_status,
                #  Bản ĐÃ THAY THẾ cũng là bản đã từng được duyệt, nên phải khóa
                #  y như bản đang dùng. Chỉ khóa mỗi bản `APPROVED` là để lại một
                #  bản cũ còn "mở": trang chi tiết ưu tiên mở bản chưa khóa nên
                #  sẽ mở nhầm bản 1.0, băng cảnh báo đọc ra "chưa có hiệu lực"
                #  thay vì "đã bị thay thế", và nút Mở phiên bản mới biến mất vì
                #  hệ tưởng còn một bản nháp đang dở.
                is_locked=ver_status in (VERSION_APPROVED, VERSION_SUPERSEDED),
                content_html=html, change_summary=change,
                change_kind=CHANGE_MAJOR if change else 0,
                effective_from=date.today() if ver_status != VERSION_DRAFT else None,
                prev_version_id=last.id if last else None,
            )
            db.add(version)
            db.flush()
            last = version
            if ver_status == VERSION_APPROVED:
                doc.current_version_id = version.id
        if doc.current_version_id is None and last is not None:
            doc.current_version_id = last.id
        return 1

    n = add_document(
        "QC", "Quy chế quản lý văn bản nội bộ",
        "Quy định cách lập, duyệt, ban hành và lưu trữ văn bản trong tập đoàn.",
        STATUS_EFFECTIVE,
        [
            #  Bản 1.0 đã bị 2.0 thay thế — để trang chi tiết có sẵn một băng
            #  cảnh báo "đã bị thay thế" mà xem.
            (1, 0, VERSION_SUPERSEDED,
             "<p>Bản đầu tiên của quy chế quản lý văn bản.</p>", ""),
            (2, 0, VERSION_APPROVED,
             "<p><strong>QUY CHẾ QUẢN LÝ VĂN BẢN NỘI BỘ</strong></p>"
             "<p>Điều 1. Phạm vi áp dụng: toàn bộ pháp nhân thuộc tập đoàn.</p>"
             "<p>Điều 2. Văn bản chỉ có hiệu lực sau khi được duyệt và cấp số.</p>",
             "Bổ sung Điều 2 về hiệu lực và cấp số"),
        ])
    n += add_document(
        "CV", "Công văn trao đổi lịch làm việc quý III",
        "Đề nghị các đơn vị gửi lịch làm việc quý III trước ngày 25 hằng tháng.",
        STATUS_DRAFT,
        [(1, 0, VERSION_DRAFT, "<p>Kính gửi: Các đơn vị trực thuộc.</p>", "")])

    db.commit()
    return n


def run():
    # Schema do Alembic quản lý (start.sh chạy `alembic upgrade head` trước). Seed chỉ nạp DATA.
    db = SessionLocal()
    try:
        admin_role = ensure_admin_role(db)
        n_report_access = ensure_report_access_defaults(db)   # báo cáo mới -> admin tự có
        if n_report_access:
            print(f"Phân quyền báo cáo: chèn {n_report_access} dòng cho phép mặc định cho 'admin'.")

        # Vai trò chuẩn (Nhân sự / Trưởng phòng / Quản lý cty / NV thu mua / QL thu mua / Admin thu mua)
        seed_standard_roles(db)
        force_resync_roles(db)
        seed_local_sample_roles(db)   # bao-CR-810: thủ kho mẫu, chỉ máy lập trình
        seed_cost_types(db)   # bao-CR-453 — danh mục Loại chi phí thu mua, chỉ thêm mã thiếu

        # Deduplication tracking sets (using upper case for case-insensitivity)
        seen_companies = {c[0].upper() for c in db.query(Company.code).all()}
        seen_suppliers = {s[0].upper() for s in db.query(Supplier.code).all()}
        seen_products = {p[0].upper() for p in db.query(Product.code).all()}
        seen_warehouses = {w[0].upper() for w in db.query(Warehouse.code).all()}
        seen_units = {u[0].upper() for u in db.query(Unit.code).all()}
        seen_item_groups = {g[0].upper() for g in db.query(ItemGroup.name).all()}
        seen_brands = {b[0].upper() for b in db.query(Brand.code).all()}
        seen_departments = {d[0].upper() for d in db.query(Department.code).all() if d[0]}

        # Danh mục mẫu + master data JSON CHỈ nạp khi bảng còn RỖNG (cài mới / DB test).
        # DB đang chạy thì bỏ qua: nếu không, mỗi lần deploy sẽ dựng lại đúng những bản ghi
        # mà người dùng đã XÓA trên màn danh mục.
        for code, name, mst in (SAMPLE_COMPANIES if not seen_companies else []):
            db.add(Company(code=code, name=name, tax_code=mst, is_active=True))
            seen_companies.add(code.upper())
        db.commit()
        company = (db.query(Company).filter(Company.code == "DEGO").first()
                   or db.query(Company).order_by(Company.id).first())

        for code, name, mst, stype, terms, vat in (SAMPLE_SUPPLIERS if not seen_suppliers else []):
            db.add(Supplier(code=code, name=name, tax_code=mst, supplier_type=stype,
                            payment_terms=terms, vat=vat, is_active=True))
            seen_suppliers.add(code.upper())
        # Master data thật từ JSON (sinh từ doc/datamau) — cũng chỉ nạp cho bảng còn rỗng.
        seed_dir = os.path.join(os.path.dirname(__file__), "seed_data")

        def _load(n, skip=False):
            if skip:
                return []
            p = os.path.join(seed_dir, n)
            return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []

        # duoc-CR-809: đơn vị + phân loại nạp TRƯỚC sản phẩm mẫu để mã mẫu có `stock_unit_id` / `item_group_id`
        # (bộ đồng bộ `before_flush` tra id theo tên lúc ghi mã). DB đang chạy (đã có đơn vị) thì bỏ qua, như mọi danh mục mẫu.
        units_were_empty = not seen_units
        for u in _load("units.json", skip=bool(seen_units)):
            nm = (u.get("name") or "").strip()
            code = nm[:25]
            if code and code.upper() not in seen_units:
                db.add(Unit(code=code, name=nm[:100], is_active=True))
                seen_units.add(code.upper())
        ig_seq = db.query(ItemGroup).count()
        for g in _load("item_groups.json", skip=bool(seen_item_groups)):
            nm = (g.get("name") or "").strip()
            if nm and nm[:100].upper() not in seen_item_groups:
                ig_seq += 1
                code = (g.get("code") or f"PL{ig_seq:03d}")[:25]
                db.add(ItemGroup(code=code, name=nm[:100], std_days=str(g.get("std_days", "")),
                                 std_days_unavail=str(g.get("std_days_unavail", "")),
                                 note=g.get("note", ""), apply_date=g.get("apply_date", ""), is_active=True))
                seen_item_groups.add(nm[:100].upper())
        if units_were_empty:
            from app.modules.catalog.standard_units import ensure_standard_units
            db.flush()                   # phiên không autoflush: đơn vị vừa thêm phải xuống DB thì hàm mới thấy
            ensure_standard_units(db)    # gán nhóm / hệ số, chèn đơn vị chuẩn còn thiếu (DB dựng mới không chạy migration)
        db.commit()

        for code, name, group, unit in (SAMPLE_PRODUCTS if not seen_products else []):
            db.add(Product(code=code, name=name, item_group=group, unit=unit, is_active=True))
            seen_products.add(code.upper())
        # Phòng ban: cũng chỉ nạp khi bảng còn rỗng, tránh dựng lại phòng ban đã bị xóa trên UI.
        for code, name in (SAMPLE_DEPARTMENTS if not seen_departments else []):
            db.add(Department(code=code, name=name, company_id=company.id, is_active=True))
            seen_departments.add(code.upper())
        db.commit()

        for c in _load("companies.json", skip=bool(seen_companies)):
            code = (c.get("code") or "")[:25]
            if code and code.upper() not in seen_companies:
                db.add(Company(code=code, name=c.get("name", ""), address=c.get("address", ""),
                               tax_code=c.get("tax_code", ""), is_active=True))
                seen_companies.add(code.upper())
        for s in _load("suppliers.json", skip=bool(seen_suppliers)):
            code = (s.get("code") or "")[:25]
            if code and code.upper() not in seen_suppliers:
                db.add(Supplier(code=code, name=s.get("name", ""), address=s.get("address", ""),
                                tax_code=s.get("tax_code", ""), supplier_type=s.get("supplier_type", "goods"),
                                is_active=True))
                seen_suppliers.add(code.upper())
        db.commit()

        # Danh mục: kho, ĐVT, phân loại, thương hiệu
        for w in _load("warehouses.json", skip=bool(seen_warehouses)):
            code = (w.get("code") or "")[:25]
            if code and code.upper() not in seen_warehouses:
                db.add(Warehouse(code=code, name=w.get("name", ""), address=w.get("address", ""), is_active=True))
                seen_warehouses.add(code.upper())
        for b in _load("brands.json", skip=bool(seen_brands)):
            code = (b.get("code") or "")[:25]
            if code and code.upper() not in seen_brands:
                db.add(Brand(code=code, department=b.get("department", ""), is_active=True))
                seen_brands.add(code.upper())
        db.commit()

        emp = db.query(Employee).filter(Employee.code == settings.ADMIN_CODE).first()
        if not emp:
            emp = Employee(code=settings.ADMIN_CODE, full_name="Quản trị viên",
                           company_id=company.id, position="Admin", is_active=True)
            db.add(emp)
            db.commit()
            db.refresh(emp)

        user = db.query(User).filter(User.employee_id == emp.id).first()
        if not user:
            user = User(email="hgbao.idagroup@gmail.com", employee_id=emp.id,
                        password_hash=hash_password(settings.ADMIN_PASSWORD), is_active=True)
            db.add(user)
            db.commit()
            db.refresh(user)
            db.add(UserRole(user_id=user.id, role_id=admin_role.id))
            db.commit()

        # Seed second admin: DEGO0001 (username: admin, pass: admin, name: Dego Admin)
        emp2 = db.query(Employee).filter(Employee.code == "DEGO0001").first()
        if not emp2:
            emp2 = Employee(code="DEGO0001", full_name="Dego Admin",
                            company_id=company.id, position="Admin", is_active=True)
            db.add(emp2)
            db.commit()
            db.refresh(emp2)

        user2 = db.query(User).filter(User.employee_id == emp2.id).first()
        if not user2:
            user2 = User(email="admin", employee_id=emp2.id,
                         password_hash=hash_password("admin"), is_active=True)
            db.add(user2)
            db.commit()
            db.refresh(user2)
            db.add(UserRole(user_id=user2.id, role_id=admin_role.id))
            db.commit()

        # Seed demo accounts (chỉ khi bật — prod đặt SEED_DEMO_ACCOUNTS=false để bỏ qua)
        if getattr(settings, "SEED_DEMO_ACCOUNTS", True):
            seed_demo_accounts(db, company.id)
        else:
            print("Bỏ qua seed tài khoản demo (SEED_DEMO_ACCOUNTS=false).")

        # Bảy tài khoản của nhóm "Tài khoản Test (Data)" trong menu đổi tài khoản
        # nhanh — CHỈ local. Trước 24/08/2026 bảy dòng đó nằm trong menu mà không
        # có bản ghi nào trong CSDL, bấm vào chỉ ăn toast lỗi.
        # CHẠY SAU seed_standard_roles vì nó gán vai trò chuẩn.
        if getattr(settings, "SEED_DEMO_ACCOUNTS", True):
            from app.seed_tai_khoan_test import seed_test_accounts

            n_test = seed_test_accounts(db, company.id)
            if n_test:
                print(f"Tạo {n_test} tài khoản test (TESTREQ, DEMONV, DEMOTP…).")

            # bao-CR-414: hai bộ tài khoản "Nhà máy" / "Thu mua chung" cho phòng tự mua hàng.
            from app.seed_tai_khoan_cr414 import seed_cr414_accounts

            n_cr414 = seed_cr414_accounts(db, company.id)
            if n_cr414:
                print(f"Tạo {n_cr414} tài khoản test CR-414 (NM_YC, NM_MUA, TM_AD…).")

            # bao-CR-822: bộ tài khoản demo Kho (thủ kho, quản lý kho, kế toán kho). Bọc lỗi để
            # một kho hay một vai thiếu ở máy local không làm seed dừng (start.sh chạy `set -e`).
            try:
                from app.seed_tai_khoan_kho import seed_kho_accounts

                n_kho = seed_kho_accounts(db, company.id)
                if n_kho:
                    print(f"Tạo {n_kho} tài khoản demo Kho (KHO_TK, KHO_QL, KHO_KT).")
            except Exception as exc:  # noqa: BLE001 — seed demo không được chặn api local khởi động
                db.rollback()
                print(f"Bỏ qua bộ tài khoản demo Kho: {exc}")

        # Phân công NSTM mẫu — CHẠY SAU seed_demo_accounts vì tham chiếu mã nhân sự demo
        n_assign = seed_category_assignees(db)
        if n_assign:
            print(f"Nạp {n_assign} dòng phân công NSTM mẫu.")

        # Tài khoản quản trị Trung tâm Hướng dẫn sử dụng (app help-center)
        seed_help_admin(db, company.id)

        # 4 khung cấu hình trang chủ Help Center (Bắt đầu ngay/Phân hệ/Câu hỏi/Mẹo)
        seed_help_home_sections(db)

        #  duoc-CR-811: tính chất của mã, SAU đơn vị chuẩn và phân loại. Hàm tự bắt mọi lỗi (không làm seed chết).
        from app.modules.product_attribute.standard_seed import ensure_standard_attributes
        ensure_standard_attributes(db)
        n_lc_vars = ensure_system_variables(db)   # duoc-CR-630: 48 biến HĐLĐ hệ thống, insert-only
        db.commit()
        n_stock_reasons = ensure_stock_reasons(db)   # bao-CR-810: 37 loại nhập xuất của Kho sản xuất, chỉ chèn thêm
        db.commit()
        if n_stock_reasons:
            print(f"Nạp {n_stock_reasons} loại nhập xuất của Kho sản xuất.")
        n_production_depts = ensure_production_depts(db)   # Đơn hàng sản xuất: bảy bộ phận duyệt và các ô, chỉ chèn thêm
        db.commit()
        if n_production_depts:
            print(f"Nạp {n_production_depts} bộ phận và ô ghi của Đơn hàng sản xuất.")
        if ensure_default_product_brand(db):   # bao-CR-810 N13: thương hiệu DEGO cho mã chưa có thương hiệu
            db.commit()
            print("Thêm thương hiệu hàng hóa DEGO.")
        if n_lc_vars:
            print(f"Nạp {n_lc_vars} biến mẫu hợp đồng lao động.")

        # Phase 1 Văn thư: 32 loại + Trích lục, 13 mã pháp nhân, mã phòng ban và
        # dòng A06 cho pháp nhân gốc. Chỉ thêm/điền ô trống, không ghi đè.
        n_phase1 = seed_document_phase1(db)
        if n_phase1:
            print(f"Nạp/cập nhật {n_phase1} dòng dữ liệu Phase 1 Văn thư.")

        # Thư mục PHÁP NHÂN (phase 03 cây thư mục, duoc-CR-475) KHÔNG còn tự
        # sinh ở seed (rà soát 24/09/2026): gốc bị xóa tay không được tự mọc
        # lại — nay sinh LAZY đúng lúc một văn bản cần nó, xem
        # `doc_catalog/folder_root_service.get_or_create_company_root`.
        # `ensure_company_roots` vẫn còn cho script vận hành gọi tay.

        # Danh mục phụ phân hệ Văn thư (đơn vị gửi nhận, sổ mẫu)
        n_doc = seed_doc_catalog(db, company.id if company else 0)
        if n_doc:
            print(f"Nạp {n_doc} dòng danh mục Văn thư.")

        # Loại việc mẫu của Dự án — CHỈ local (duoc-CR-656).
        n_types = seed_work_task_types(db)
        if n_types:
            print(f"Nạp {n_types} loại việc mẫu.")

        # Văn bản mẫu — CHỈ local (`seed_prod.py` không gọi hàm này).
        n_sample = seed_sample_documents(db, company.id if company else 0)
        if n_sample:
            print(f"Nạp {n_sample} văn bản mẫu.")

        # Văn thư ở TỪNG pháp nhân con — CHỈ local. Không có mấy tài khoản này thì
        # bản clone sinh ra ở 12 công ty con không ai mở được, tức là nửa sau của
        # luồng "ban hành xuống pháp nhân con" không diễn được.
        from app.seed_van_thu_phap_nhan_con import seed_subsidiary_document_data

        n_vt = seed_subsidiary_document_data(db)
        if n_vt:
            print(f"Tạo {n_vt} văn thư ở pháp nhân con.")

        # Gán vai trò mặc định "Nhân sự" cho tài khoản chưa có vai trò
        n_default = assign_default_roles(db)
        if n_default:
            print(f"Gán vai trò 'Nhân sự' mặc định cho {n_default} tài khoản.")

        # Gộp vai trò 'Nhân viên' (STAFF/staff, kể cả demo — MariaDB không phân biệt hoa/thường)
        # vào 'Nhân sự' rồi xóa. CHẠY SAU seed_demo_accounts để dọn cả role demo vừa tạo.
        cleanup_legacy_staff_role(db)

        # Hình thức thanh toán mặc định "Công nợ 30 ngày": CHỈ điền cho NCC đang BỎ TRỐNG.
        # (Trước đây ghi đè TOÀN BỘ NCC mỗi lần khởi động -> xóa sạch điều khoản riêng của từng NCC.)
        _q = db.query(Supplier).filter((Supplier.payment_terms == None) | (Supplier.payment_terms == ""))  # noqa: E711
        if FORCE_SYNC:
            _q = db.query(Supplier)   # cố ý áp lại cho toàn bộ NCC
        n_updated = _q.update({"payment_terms": "Công nợ 30 ngày"}, synchronize_session=False)
        db.commit()
        if n_updated:
            print(f"Đã điền hình thức thanh toán 'Công nợ 30 ngày' cho {n_updated} nhà cung cấp.")

        from app.modules.ai_skill.handbook_seed import ensure_system_handbook

        #  ai-CR-220: bộ "Cẩm nang hệ thống" cho trợ lý — gieo SAU pháp nhân (gán quyền theo từng pháp nhân), có rồi không đụng.
        ensure_system_handbook(db)
        print(f"Seed done. Admin login: {settings.ADMIN_CODE} / (mật khẩu trong .env)")
    finally:
        db.close()


if __name__ == "__main__":
    run()

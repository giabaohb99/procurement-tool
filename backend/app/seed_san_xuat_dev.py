"""GÓI DỰNG DEV phần Yêu cầu và Đơn hàng sản xuất (phiếu kiểm mục 4, A1 giao 26/12/2026). CHỈ LOCAL / DEV.

Một lần chạy làm sáu việc, chạy lại không nhân đôi:

  (a) GHI LẠI quyền của các vai `mfg_*` có khóa Sản xuất (`production_*`) đúng theo `STD_ROLES` của bản seed hiện tại, gồm cả
      `payable`, `payment_request` của Chuyên viên và Quản lý sản xuất (plan điều 52, chỉ nguồn `production`).
      Vì sao cần: `seed_standard_roles` chỉ nạp quyền cho vai VỪA TẠO; với vai đã có, kể cả khi bật `SEED_FORCE_SYNC`,
      nó chỉ THÊM dòng cho khóa vai đó chưa có (`if entity in existing: continue`), không bao giờ sửa dòng đã có. Dev có
      sẵn `mfg_manager`, `mfg_legal`, `mfg_sales_head`... từ seed cũ nên dòng `production_*` cũ giữ nguyên quyền cũ.
      Bước này xóa rồi ghi lại toàn bộ ma trận của ĐÚNG các vai đó; vai khác không chạm.
  (b) 19 tài khoản thử (bảng ở phiếu kiểm mục 4) cùng năm phòng DEMO; Kinh doanh gán `mfg_sales` + `mfg_sales_team`.
  (c) Luồng duyệt một bước cho `production_request`: trưởng bộ phận của người lập (plan giả định 3). Luồng `production_order`
      hai chặng (plan mục 6.2): chặng 1 Pháp lý, chặng 2 sáu bộ phận chạy cùng lúc, mỗi nhánh giao theo vai, một người
      trong vai ký là xong, giữ kết quả khi gửi lại. Bật bộ máy cho cả hai loại. Luồng đã có (cùng mã) thì giữ nguyên.
  (d) Đánh dấu `is_processor` cho các nhà cung cấp đang gắn kho (`tab_warehouse.supplier_id`).
  (e) Năm mã thành phẩm DEMO, tên chung.
  (f) In bảng quyền các vai `mfg_*` để đối chiếu (chỉ đọc). Chạy riêng phần này: thêm `--chi-in`.

Mật khẩu (chủ dự án chốt 26/12, chỉ để demo): mỗi tài khoản thử có mật khẩu bằng chính mã đăng nhập của nó (SX_KD -> SX_KD),
đặt thẳng giá trị băm như các seed tài khoản demo khác. Đặt biến môi trường `SX_DEMO_PASSWORD` thì dùng một mật khẩu chung
thay thế (tùy chọn). Chạy lại thì đặt lại mật khẩu cho đúng các tài khoản này, không chạm tài khoản khác. Hàm tự từ chối khi
`APP_ENV` là prod.

Chạy trên dev (A1):
    docker exec <container api dev> python -m app.seed_san_xuat_dev
    docker exec <container api dev> python -m app.seed_san_xuat_dev --chi-in
"""
import json
import os
import sys

from sqlalchemy import or_

from app.core.auth import hash_password, perm_cache_clear
from app.core.config import settings
from app.core.product_codes import ItemRole
from app.modules.employee.model import Employee
from app.modules.role.model import Permission, Role
from app.modules.user.model import User, UserRole, UserScope

ACTOR = 1
BLOCKED_ENVS = ("prod", "production")
PASSWORD_ENV = "SX_DEMO_PASSWORD"
COMPANY_ONE_ID = 1

#  Phòng DEMO: mã, tên, khóa công ty ("1" công ty số 1, "2" công ty thứ hai đang dùng).
DEPARTMENTS = (
    ("SXDEMO_KDA", "SX Demo Kinh doanh A", "1"),
    ("SXDEMO_KDB", "SX Demo Kinh doanh B", "1"),
    ("SXDEMO_KDC", "SX Demo Kinh doanh công ty 2", "2"),
    ("SXDEMO_SX", "SX Demo Sản xuất", "1"),
    ("SXDEMO_SXC", "SX Demo Sản xuất công ty 2", "2"),
)
SALES = ("mfg_sales", "mfg_sales_team")
#  (mã, họ tên, mã phòng DEMO, các vai)
ACCOUNTS = (
    ("SX_KD", "Kinh doanh A (Demo SX)", "SXDEMO_KDA", SALES),
    ("SX_KD2", "Kinh doanh B (Demo SX)", "SXDEMO_KDB", SALES),
    ("SX_KD3", "Kinh doanh A thứ hai (Demo SX)", "SXDEMO_KDA", SALES),
    ("SX_KDC", "Kinh doanh công ty 2 (Demo SX)", "SXDEMO_KDC", SALES),
    ("SX_TPKD", "Trưởng phòng Kinh doanh A (Demo SX)", "SXDEMO_KDA", ("mfg_sales_head",)),
    ("SX_TPKD2", "Trưởng phòng Kinh doanh B (Demo SX)", "SXDEMO_KDB", ("mfg_sales_head",)),
    ("SX_CV", "Chuyên viên Sản xuất (Demo SX)", "SXDEMO_SX", ("mfg_coordinator",)),
    ("SX_CV2", "Chuyên viên có đơn giá (Demo SX)", "SXDEMO_SX", ("mfg_coordinator", "mfg_price")),
    ("SX_QL", "Quản lý sản xuất (Demo SX)", "SXDEMO_SX", ("mfg_manager",)),
    ("SX_CVC", "Chuyên viên Sản xuất công ty 2 (Demo SX)", "SXDEMO_SXC", ("mfg_coordinator",)),
    ("SX_QLC", "Quản lý sản xuất công ty 2 (Demo SX)", "SXDEMO_SXC", ("mfg_manager",)),
    ("SX_PL", "Pháp lý (Demo SX)", "SXDEMO_SX", ("mfg_legal",)),
    ("SX_NL", "Nguyên liệu một (Demo SX)", "SXDEMO_SX", ("mfg_dept_material",)),
    ("SX_NL2", "Nguyên liệu hai (Demo SX)", "SXDEMO_SX", ("mfg_dept_material",)),
    ("SX_VT", "Vật tư bao bì (Demo SX)", "SXDEMO_SX", ("mfg_dept_packaging",)),
    ("SX_GV", "Giá vốn (Demo SX)", "SXDEMO_SX", ("mfg_dept_costing",)),
    ("SX_SC", "Sự cố (Demo SX)", "SXDEMO_SX", ("mfg_dept_incident",)),
    ("SX_DL", "QLDL (Demo SX)", "SXDEMO_SX", ("mfg_dept_qldl",)),
    ("SX_NONE", "Không có quyền Sản xuất (Demo SX)", "SXDEMO_SX", ()),
)
#  Trưởng bộ phận của phòng DEMO (luồng duyệt yêu cầu chọn trưởng bộ phận của người lập).
DEPARTMENT_HEADS = {"SXDEMO_KDA": "SX_TPKD", "SXDEMO_KDB": "SX_TPKD2"}

FLOW_ENTITY = "production_request"
FLOW_CODE = "SX_YC_TRUONG_PHONG"
ORDER_FLOW_ENTITY = "production_order"
ORDER_FLOW_CODE = "SX_DH_BAY_BO_PHAN"
#  (chặng, mã nhánh = mã bộ phận, tên, vai duyệt)
ORDER_FLOW_STEPS = (
    (1, "PHAP_LY", "Pháp lý", "mfg_legal"),
    (2, "NVL", "Nguyên liệu và bán thành phẩm", "mfg_dept_material"),
    (2, "VTBB", "Vật tư bao bì", "mfg_dept_packaging"),
    (2, "GIA_VON", "Giá vốn", "mfg_dept_costing"),
    (2, "SU_CO", "Sự cố", "mfg_dept_incident"),
    (2, "QLDL", "QLDL", "mfg_dept_qldl"),
    (2, "QLSX", "Quản lý sản xuất", "mfg_manager"),
)
DEMO_PRODUCTS = tuple((f"SXDEMO{i:02d}", f"Thành phẩm DEMO {i:02d}") for i in range(1, 6))
#  Hạn dùng (ngày) của vài mã DEMO để thử tự tính hạn khi nhập kho (phiếu M8-05, 06). Chỉ ghi khi mã chưa có hạn dùng.
DEMO_SHELF_LIFE = {"SXDEMO01": 730, "SXDEMO02": 365}


def production_role_codes() -> list[str]:
    """Các vai `mfg_*` của bản seed có ít nhất một khóa Sản xuất."""
    from app.seed import STD_ROLES

    return [code for code, info in STD_ROLES.items()
            if code.startswith("mfg_") and any(key.startswith("production_") for key in info["perms"])]


def resync_production_roles(db) -> list[str]:
    """(a) Tạo vai còn thiếu, rồi ghi lại toàn bộ ma trận quyền của từng vai theo `STD_ROLES`."""
    from app.seed import STD_ROLES, resync_role_perms

    done = []
    for code in production_role_codes():
        info = STD_ROLES[code]
        role = db.query(Role).filter(Role.code == code).first()
        if role is None:
            role = Role(code=code, name=info["name"], created_by=ACTOR, updated_by=ACTOR)
            db.add(role)
        role.source_limit = info.get("source_limit", "")   # điều 55: cờ giới hạn nguồn theo bản seed (chỉ dev)
        db.flush()
        resync_role_perms(db, code, info["perms"])   # tự commit
        done.append(code)
    return done


def _companies(db) -> dict[str, int]:
    from app.modules.company.model import Company

    other = (db.query(Company.id).filter(Company.id != COMPANY_ONE_ID, Company.is_active.is_(True))
             .order_by(Company.id).first())
    if other is None:
        print("  CẢNH BÁO: chỉ có một công ty đang dùng, SX_KDC sẽ cùng công ty với mọi người. Các ca kiểm khác công ty "
              "(Q16, Q28) không còn ý nghĩa cho tới khi có công ty thứ hai.")
    return {"1": COMPANY_ONE_ID, "2": other[0] if other else COMPANY_ONE_ID}


def ensure_departments(db) -> dict[str, int]:
    from app.modules.department.model import Department

    companies = _companies(db)
    out = {}
    for code, name, company_key in DEPARTMENTS:
        dept = db.query(Department).filter(Department.code == code).first()
        if dept is None:
            dept = Department(code=code, name=name, company_id=companies[company_key], is_active=True,
                              created_by=ACTOR, updated_by=ACTOR)
            db.add(dept)
            db.flush()
        out[code] = dept.id
    db.commit()
    return out


def seed_accounts(db, password: str | None, departments: dict[str, int]) -> int:
    """(b) Tạo / đồng bộ các tài khoản thử. Chạy lại đưa vai và phòng về đúng bảng (chỉnh tay trên màn sẽ mất)."""
    from app.modules.department.model import Department

    created = 0
    employees: dict[str, Employee] = {}
    for code, full_name, dept_code, role_codes in ACCOUNTS:
        dept = db.get(Department, departments[dept_code])
        emp = db.query(Employee).filter(Employee.code == code).first()
        if emp is None:
            emp = Employee(code=code, full_name=full_name, company_id=dept.company_id, department_id=dept.id,
                           position=full_name.split(" (")[0], status="official", is_active=True,
                           created_by=ACTOR, updated_by=ACTOR)
            db.add(emp)
            db.flush()
            created += 1
        else:
            emp.company_id, emp.department_id, emp.is_active = dept.company_id, dept.id, True
        employees[code] = emp
        email = f"{code.lower()}@dego.test"
        user = (db.query(User).filter(User.employee_id == emp.id).first()
                or db.query(User).filter(User.email == email).first())
        if user is None:
            user = User(email=email, employee_id=emp.id, is_active=True, password_hash=hash_password(password or code),
                        created_by=ACTOR, updated_by=ACTOR)
            db.add(user)
            db.flush()
        else:
            user.password_hash, user.is_active, user.employee_id = hash_password(password or code), True, emp.id
        db.query(UserRole).filter(UserRole.user_id == user.id).delete(synchronize_session=False)
        for role_code in role_codes:
            role = db.query(Role).filter(Role.code == role_code).first()
            if role is None:
                print(f"  {code}: chưa có vai \"{role_code}\", bỏ phần đó.")
                continue
            db.add(UserRole(user_id=user.id, role_id=role.id, created_by=ACTOR, updated_by=ACTOR))
        db.query(UserScope).filter(UserScope.user_id == user.id).delete(synchronize_session=False)
        db.flush()
        perm_cache_clear(user.id)
    for dept_code, head_code in DEPARTMENT_HEADS.items():
        db.get(Department, departments[dept_code]).manager_id = employees[head_code].id
    db.commit()
    return created


def ensure_request_flow(db) -> str:
    """(c) Luồng một bước: trưởng bộ phận của người lập. Đã có luồng cùng mã thì không đụng (quản trị có thể đã sửa)."""
    from app.modules.approval.flow_model import (APPROVER_DEPT_HEAD, MULTI_ANY, NO_APPROVER_BLOCK, NODE_APPROVAL,
                                                 ROLE_APPROVE, ApprovalFlow, ApprovalNode, ApprovalSwitch)

    message = "đã có, giữ nguyên"
    if db.query(ApprovalFlow).filter(ApprovalFlow.entity == FLOW_ENTITY, ApprovalFlow.code == FLOW_CODE).first() is None:
        flow = ApprovalFlow(entity=FLOW_ENTITY, code=FLOW_CODE, name="Duyệt yêu cầu sản xuất",
                            description="Một bước: trưởng bộ phận của người lập duyệt (plan giả định 3).",
                            condition=json.dumps([]), priority=0, is_active=True, created_by=ACTOR, updated_by=ACTOR)
        db.add(flow)
        db.flush()
        db.add(ApprovalNode(flow_id=flow.id, seq=1, branch_key="", name="Trưởng phòng duyệt",
                            node_kind=NODE_APPROVAL, flow_role=ROLE_APPROVE, approver_kind=APPROVER_DEPT_HEAD,
                            approver_ref="", multi_mode=MULTI_ANY, sla_hours=24, on_no_approver=NO_APPROVER_BLOCK,
                            created_by=ACTOR, updated_by=ACTOR))
        message = f"vừa khai (id {flow.id})"
    switch = db.query(ApprovalSwitch).filter(ApprovalSwitch.entity == FLOW_ENTITY).first()
    if switch is None:
        db.add(ApprovalSwitch(entity=FLOW_ENTITY, is_enabled=True, created_by=ACTOR, updated_by=ACTOR))
    else:
        switch.is_enabled = True
    db.commit()
    return message


def ensure_order_flow(db) -> str:
    """(c) Luồng Đơn hàng sản xuất hai chặng, chặng 2 chạy mọi nhánh cùng lúc. Đã có luồng cùng mã thì không đụng."""
    from app.modules.approval.flow_model import (APPROVER_ROLE, BRANCH_ALL, MULTI_ANY, NO_APPROVER_BLOCK, NODE_APPROVAL,
                                                 ROLE_APPROVE, ApprovalFlow, ApprovalNode, ApprovalSwitch)

    message = "đã có, giữ nguyên"
    if db.query(ApprovalFlow).filter(ApprovalFlow.entity == ORDER_FLOW_ENTITY,
                                     ApprovalFlow.code == ORDER_FLOW_CODE).first() is None:
        flow = ApprovalFlow(entity=ORDER_FLOW_ENTITY, code=ORDER_FLOW_CODE, name="Duyệt đơn hàng sản xuất",
                            description="Chặng 1 Pháp lý; chặng 2 sáu bộ phận chạy cùng lúc (plan mục 6.2).",
                            condition=json.dumps([]), priority=0, is_active=True, keep_approved_on_resubmit=True,
                            created_by=ACTOR, updated_by=ACTOR)
        db.add(flow)
        db.flush()
        for index, (seq, code, name, role_code) in enumerate(ORDER_FLOW_STEPS):
            parallel = seq == 2
            db.add(ApprovalNode(flow_id=flow.id, seq=seq, branch_key=f"b{index}" if parallel else "", name=name,
                                node_kind=NODE_APPROVAL, flow_role=ROLE_APPROVE, approver_kind=APPROVER_ROLE,
                                approver_ref=role_code, multi_mode=MULTI_ANY, sla_hours=24,
                                on_no_approver=NO_APPROVER_BLOCK, branch_mode=BRANCH_ALL if parallel else 0,
                                branch_code=code, created_by=ACTOR, updated_by=ACTOR))
        message = f"vừa khai (id {flow.id})"
    switch = db.query(ApprovalSwitch).filter(ApprovalSwitch.entity == ORDER_FLOW_ENTITY).first()
    if switch is None:
        db.add(ApprovalSwitch(entity=ORDER_FLOW_ENTITY, is_enabled=True, created_by=ACTOR, updated_by=ACTOR))
    else:
        switch.is_enabled = True
    db.commit()
    return message


def mark_processors(db) -> list[str]:
    """(d) Nhà cung cấp đang gắn kho thì là nơi gia công."""
    from app.modules.catalog.model import Warehouse
    from app.modules.supplier.model import Supplier

    ids = {r[0] for r in db.query(Warehouse.supplier_id).filter(Warehouse.supplier_id.isnot(None)).distinct()}
    rows = db.query(Supplier).filter(Supplier.id.in_(ids)).order_by(Supplier.code).all() if ids else []
    for supplier in rows:
        supplier.is_processor = True
    db.commit()
    return [s.code for s in rows]


def ensure_demo_products(db) -> int:
    """(e) Mã thành phẩm DEMO, đơn vị lấy đơn vị đang dùng đầu tiên trong nhóm thường gặp nếu có."""
    from app.modules.catalog.model import Unit
    from app.modules.product.model import Product

    unit = None
    for name in ("Chai", "Hộp", "Gói", "Cái"):
        unit = db.query(Unit).filter(Unit.name == name, Unit.is_active.is_(True)).first()
        if unit is not None:
            break
    added = 0
    for code, name in DEMO_PRODUCTS:
        if db.query(Product.id).filter(Product.code == code).first() is not None:
            continue
        db.add(Product(code=code, name=name, item_role=int(ItemRole.FINISHED), item_group="Thành phẩm",
                       stock_unit_id=unit.id if unit else None, unit=unit.name if unit else "", is_active=True,
                       created_by=ACTOR, updated_by=ACTOR))
        added += 1
    db.flush()
    for product in db.query(Product).filter(Product.code.in_(list(DEMO_SHELF_LIFE))):
        if not product.shelf_life_days:
            product.shelf_life_days = DEMO_SHELF_LIFE[product.code]
    db.commit()
    return added


def print_role_matrix(db) -> None:
    """(f) Bảng quyền các vai `mfg_*` trên khóa `production_*` (chỉ đọc)."""
    flags = (("read", "can_read"), ("create", "can_create"), ("write", "can_write"), ("approve", "can_approve"),
             ("cancel", "can_cancel"), ("print", "can_print"), ("export", "can_export"))
    rows = (db.query(Role.code, Permission.entity, Permission.scope, Permission)
            .join(Permission, Permission.role_id == Role.id)
            .filter(Role.code.startswith("mfg_", autoescape=True),
                    or_(Permission.entity.startswith("production_", autoescape=True),
                        Permission.entity.in_(("payable", "payment_request"))))
            .order_by(Role.code, Permission.entity).all())
    print(f"{'vai':22} {'khóa':20} {'phạm vi':10} hành động")
    for code, entity, scope, perm in rows:
        actions = ",".join(name for name, col in flags if getattr(perm, col))
        print(f"{code:22} {entity:20} {scope:10} {actions}")


def run(db, password: str | None = None) -> None:
    """`password` trống: mật khẩu mỗi tài khoản bằng chính mã đăng nhập."""
    env = str(settings.APP_ENV or "").strip().lower()
    if env in BLOCKED_ENVS:
        raise RuntimeError("TỪ CHỐI: gói dựng dev Sản xuất chỉ dành cho local / dev")
    roles = resync_production_roles(db)
    print(f"(a) Ghi lại quyền {len(roles)} vai: {', '.join(roles)}")
    departments = ensure_departments(db)
    created = seed_accounts(db, password, departments)
    how = "mật khẩu chung từ biến môi trường" if password else "mật khẩu bằng mã đăng nhập"
    print(f"(b) {len(ACCOUNTS)} tài khoản thử ({how}), tạo mới {created} hồ sơ; trưởng phòng KD A là SX_TPKD, KD B là SX_TPKD2")
    print(f"(c) Luồng duyệt yêu cầu sản xuất {ensure_request_flow(db)}; luồng đơn hàng sản xuất {ensure_order_flow(db)}; "
          "bộ máy đã bật cho cả hai")
    processors = mark_processors(db)
    print(f"(d) Đánh dấu nơi gia công {len(processors)} nhà cung cấp: {', '.join(processors) or '(không có)'}")
    print(f"(e) Thêm {ensure_demo_products(db)} mã thành phẩm DEMO (SXDEMO01..05)")
    print("(f) Bảng quyền các vai mfg_* sau khi ghi:")
    print_role_matrix(db)


if __name__ == "__main__":
    import app.core.all_models  # noqa: F401  — nạp đủ model kẻo quan hệ lỗi khi chạy lẻ
    from app.core.database import SessionLocal

    session = SessionLocal()
    try:
        if "--chi-in" in sys.argv:
            print_role_matrix(session)
        else:
            run(session, os.environ.get(PASSWORD_ENV) or None)
    finally:
        session.close()

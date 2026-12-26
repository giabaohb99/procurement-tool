"""Seed cho môi trường THẬT (prod + dev-UAT). Chạy: python -m app.seed_prod

Chạy TỰ ĐỘNG mỗi lần api khởi động (backend/start.prod.sh) nên phải TUYỆT ĐỐI an toàn:
chỉ THÊM phần còn thiếu, KHÔNG ghi đè bất cứ dữ liệu nào người dùng đã sửa trên giao diện.

Khác `app/seed.py` (bản đầy đủ, dùng cho LOCAL):
  - KHÔNG nạp dữ liệu mẫu: công ty/NCC/sản phẩm mẫu, danh mục từ app/seed_data/*.json.
  - KHÔNG tạo tài khoản demo (DEMO*, TESTREQ...).
  - KHÔNG ghi đè hình thức thanh toán của NCC.
  - KHÔNG đồng bộ lại ma trận quyền của các vai trò chuẩn.

Việc nó làm — đúng phần tối thiểu để hệ thống chạy được:
  1. Vai trò 'admin' có đủ quyền cho MỌI entity (chìa khóa dự phòng khi ra phân hệ mới).
     Thêm entity còn thiếu VÀ ép lại dòng có sẵn bị bỏ tick / thu hẹp phạm vi về FULL + `all`
     — ngoại lệ có chủ đích của luật "không ghi đè" (D-018), CHỈ cho vai trò 'admin'
     (bao-CR-523: vai trò Quản trị hệ thống luôn đủ mọi quyền). Xem `seed.ensure_admin_role`.
  2. Tạo vai trò chuẩn nào CHƯA có (STD_ROLES). Vai trò đã có thì GIỮ NGUYÊN quyền đang chạy.
  3. Tài khoản quản trị đầu tiên — chỉ khi DB chưa có tài khoản admin nào (cài mới).
  4. Tài khoản quản trị Help Center + 4 khung cấu hình trang chủ HDSD (insert-only).

KHÔNG tự gán vai trò 'Nhân sự' cho tài khoản chưa có vai trò (CR-022): quyền của tài khoản chỉ
được cấp ở màn "Phân quyền tài khoản", không có đường tự cấp ngầm nào.

Muốn áp LẠI phân quyền chuẩn theo file seed (vd sau khi đổi STD_ROLES): đặt SEED_FORCE_SYNC=true
trong .env, restart api MỘT lần, rồi trả về false trước lần deploy sau.
"""
from app.core.auth import hash_password
from app.core.config import settings
from app.core.database import SessionLocal
from app.modules.company.model import Company
from app.modules.employee.model import Employee
from app.modules.role.model import Role, Permission  # noqa: F401
from app.modules.user.model import User, UserRole

from app.modules.report_access.seed_defaults import ensure_report_access_defaults
from app.modules.labor_contract.variable_seed import ensure_system_variables
from app.modules.production.dept_seed import ensure_production_depts
from app.modules.stock.reason_seed import ensure_stock_reasons
from app.seed import (ensure_admin_role, ensure_default_product_brand, force_resync_roles,
                      seed_cost_types, seed_document_phase1, seed_help_admin,
                      seed_help_home_sections, seed_standard_roles)


def bootstrap_admin_account(db):
    """Tài khoản quản trị đầu tiên — CHỈ tạo khi DB chưa có tài khoản nào mang vai trò 'admin'.
    DB đang chạy (đã có admin) thì hàm này không đụng gì cả."""
    admin_role = db.query(Role).filter(Role.code == "admin").first()
    if not admin_role:
        return
    if db.query(UserRole).filter(UserRole.role_id == admin_role.id).first():
        return   # đã có quản trị viên -> bỏ qua

    company = db.query(Company).order_by(Company.id).first()
    if not company:
        company = Company(code="DEGO", name="CÔNG TY TNHH DEGO HOLDING",
                          tax_code="1801722464", is_active=True)
        db.add(company)
        db.commit()
        db.refresh(company)

    emp = db.query(Employee).filter(Employee.code == settings.ADMIN_CODE).first()
    if not emp:
        emp = Employee(code=settings.ADMIN_CODE, full_name="Quản trị viên",
                       company_id=company.id, position="Admin", is_active=True)
        db.add(emp)
        db.commit()
        db.refresh(emp)

    user = db.query(User).filter(User.employee_id == emp.id).first()
    if not user:
        user = User(email=settings.ADMIN_CODE, employee_id=emp.id,
                    password_hash=hash_password(settings.ADMIN_PASSWORD), is_active=True)
        db.add(user)
        db.commit()
        db.refresh(user)

    db.add(UserRole(user_id=user.id, role_id=admin_role.id))
    db.commit()
    print(f"Tạo tài khoản quản trị đầu tiên: {settings.ADMIN_CODE} (mật khẩu trong .env)")


def run():
    db = SessionLocal()
    try:
        ensure_admin_role(db)          # 1 — ép 'admin' FULL mỗi lần deploy (bao-CR-523)
        n_report_access = ensure_report_access_defaults(db)   # báo cáo mới -> admin tự có
        if n_report_access:
            print(f"Phân quyền báo cáo: chèn {n_report_access} dòng cho phép mặc định cho 'admin'.")
        seed_standard_roles(db)        # 2 — chỉ tạo vai trò còn thiếu
        force_resync_roles(db)         # no-op trừ khi SEED_FORCE_SYNC=true
        bootstrap_admin_account(db)    # 3

        _company = db.query(Company).order_by(Company.id).first()   # 4
        seed_help_admin(db, _company.id if _company else None)
        seed_help_home_sections(db)

        #  duoc-CR-809: DB dựng mới (`create_all` + `stamp head`) không chạy migration `sanpham809` nên chưa có đơn vị chuẩn.
        #  Chỉ nạp khi bảng đơn vị còn RỖNG — DB đang chạy đã được migration gán, và đơn vị người dùng đã xóa không được dựng lại.
        from app.modules.catalog.model import Unit
        from app.modules.catalog.standard_units import ensure_standard_units
        if db.query(Unit.id).first() is None:
            res = ensure_standard_units(db)
            db.commit()
            print(f"Nạp {res['inserted']} đơn vị tính chuẩn (DB mới).")

        #  duoc-CR-811: tính chất của mã (15 tính chất hệ thống, lựa chọn, bộ ô theo họ phân loại). KHÔNG BAO GIỜ ném lỗi (set -e ở
        #  start.prod.sh): hàm tự bắt mọi lỗi; bọc thêm ở đây để import hỏng cũng không làm API chết. Chạy một lần mỗi phiên bản bộ dữ liệu.
        try:
            from app.modules.product_attribute.standard_seed import ensure_standard_attributes
            res_attr = ensure_standard_attributes(db)
            if res_attr["attributes"] or res_attr["options"] or res_attr["group_links"]:
                print(f"Nạp {res_attr['attributes']} tính chất, {res_attr['options']} lựa chọn, {res_attr['group_links']} dòng bộ ô.")
        except Exception as exc:  # noqa: BLE001
            print(f"Bỏ qua nạp tính chất của mã: {exc!r}")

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

        n_phase1 = seed_document_phase1(db)
        if n_phase1:
            print(f"Nạp/cập nhật {n_phase1} dòng dữ liệu Phase 1 Văn thư.")

        # Thư mục PHÁP NHÂN (phase 03 cây thư mục, duoc-CR-475) KHÔNG còn tự
        # sinh ở seed (rà soát 24/09/2026): gốc bị xóa tay không được tự mọc
        # lại trên môi trường thật mỗi lần deploy — nay sinh LAZY đúng lúc một
        # văn bản cần nó, xem
        # `doc_catalog/folder_root_service.get_or_create_company_root`.

        n_cost_types = seed_cost_types(db)   # bao-CR-453 — chỉ thêm mã còn thiếu
        if n_cost_types:
            print(f"Nạp {n_cost_types} loại chi phí thu mua còn thiếu vào danh mục.")

        from app.modules.ai_skill.handbook_seed import ensure_system_handbook

        n_handbook = ensure_system_handbook(db)   # ai-CR-220 — chỉ gieo khi CHƯA từng có bộ, có rồi không đụng
        if n_handbook:
            print(f"Gieo bộ skill \"Cẩm nang hệ thống\": {n_handbook} skill.")

        print("Seed prod done (không nạp dữ liệu mẫu, không ghi đè dữ liệu đã có).")
    finally:
        db.close()


if __name__ == "__main__":
    run()

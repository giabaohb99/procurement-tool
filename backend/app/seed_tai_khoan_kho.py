"""BỘ TÀI KHOẢN DEMO KHO (bao-CR-822, 25/12/2026).

Menu DEV "Đổi tài khoản nhanh" (`frontend-v2/src/app/layouts/demo-accounts.ts`) có thêm nhóm
**"Kho"**. Tệp này tạo đúng các tài khoản đó, mỗi tài khoản một vai mẫu của Kho để buổi demo và
lượt kiểm cho thấy đúng quyền từng vai:

  · KHO_TK — Thủ kho (`stock_keeper`): lập và xác nhận phiếu ở kho được giao, nhận hàng theo ĐMH;
             KHÔNG xem giá, KHÔNG hủy phiếu, KHÔNG xuất tệp. Được giao các kho ở `KEEPER_WAREHOUSES`.
  · KHO_QL — Quản lý kho (`stock_manager`): xác nhận phiếu điều chỉnh / kiểm kê do người khác lập,
             hủy phiếu, xem giá, báo cáo. Đây là "tài khoản thứ hai" của kịch bản demo (luật người
             xác nhận khác người lập).
  · KHO_KT — Kế toán kho (`stock_accountant`): xem giá, báo cáo, xuất tệp; không xác nhận, không hủy.

KHO_TK và KHO_QL giữ thêm vai `employee` để mở được Trợ lý: năm vai Kho không có quyền `assistant`.
Lưu ý: vai `employee` của bản seed KHÔNG có quyền Trợ lý; trên dev có là do gán tay ở màn Phân
quyền. Ở local hai tài khoản này vì vậy chưa dùng được Trợ lý. Không sửa `STD_ROLES` vì việc này.

Quyền giữ ở mức tối thiểu: không vai quản trị, không dòng kiêm nhiệm, không dòng phạm vi mở thêm.
Phạm vi công ty của các vai Kho đọc công ty trên HỒ SƠ NHÂN SỰ, nên hồ sơ phải thuộc công ty thật
(tham số `company_id`); để 0 thì bị chặn sạch.

Mật khẩu theo đúng quy ước của bộ CR-414 (xem `seed_tai_khoan_cr414.py`).

CHỈ chạy ở LOCAL / DEV. `seed.py` gọi khi `SEED_DEMO_ACCOUNTS` bật; `seed_prod.py` KHÔNG gọi tệp
này. Hàm tự từ chối khi `APP_ENV` là prod: tệp nằm sẵn trong ảnh api của hệ thật, gõ nhầm container
không được phép tạo ra tài khoản có mật khẩu đoán được.

Chạy lại là đưa vai trò, phạm vi của các mã này về đúng bản seed (chỉnh tay trên màn Phân quyền sẽ
mất). Thiếu vai trò chính thì bỏ qua mã đó; thiếu kho thì bỏ qua dòng gán kho. Không tự tạo vai trò,
không tự tạo kho.

Chạy tay (chạy lại không sinh thêm bản ghi):
    docker compose exec api python -m app.seed_tai_khoan_kho
"""
from fastapi import HTTPException

from app.core.auth import hash_password, perm_cache_clear
from app.core.config import settings
from app.core.stock_codes import WarehouseLevel
from app.modules.catalog.keeper_service import add_keeper, ensure_assignable
from app.modules.catalog.model import Warehouse, WarehouseKeeper
from app.modules.employee.model import Employee
from app.modules.user.model import User, UserRole, UserScope
from app.seed_tai_khoan_cr414 import _find_department_id, _find_role

#  (mã, họ tên, chức danh, mã vai trò chính)
ACCOUNTS = [
    ("KHO_TK", "Thủ kho (Demo Kho)", "Thủ kho", "stock_keeper"),
    ("KHO_QL", "Quản lý kho (Demo Kho)", "Quản lý kho", "stock_manager"),
    ("KHO_KT", "Kế toán kho (Demo Kho)", "Kế toán kho", "stock_accountant"),
]

#  Vai trò gán THÊM ngoài vai chính (quyền là hợp của mọi vai người đó giữ).
EXTRA_ROLES = {
    "KHO_TK": ["employee"],
    "KHO_QL": ["employee"],
}

#  Thủ kho được giao kho nào: mã tài khoản → danh sách MÃ kho vật lý. Dòng gán ghi công ty của hồ sơ
#  (không để trống công ty: để trống là nhận hàng của mọi công ty).
KEEPER_WAREHOUSES = {
    "KHO_TK": ["DEGOCANTHO", "KHOLABDEGO", "DEGOORGANIC"],
}

#  Phòng đặt hồ sơ, thử lần lượt theo TÊN. Quyền Kho không dựa vào phòng, nên không thấy phòng nào
#  thì để trống và vẫn tạo tài khoản. Ưu tiên phòng demo để tài khoản không nằm trong phòng thật.
DEPARTMENT_NAMES = ("Phòng Demo Thu Mua", "Phòng Kho vận")

KEEPER_NOTE = "Tài khoản demo Kho (bao-CR-822)"
COMPANY_ME_ID = 1
BLOCKED_ENVS = ("prod", "production")


def _find_site(db, code: str) -> Warehouse | None:
    return (db.query(Warehouse)
            .filter(Warehouse.code == code, Warehouse.level == int(WarehouseLevel.SITE)).first())


def _assign_keeper(db, account_code: str, user: User, warehouse_code: str, company_id: int) -> bool:
    """Gán `user` làm thủ kho của kho vật lý `warehouse_code` cho công ty `company_id`. Đã có dòng gán
    thì thôi. Trả True khi vừa thêm dòng mới. Không thấy kho hoặc luật gán từ chối: in một dòng rồi bỏ qua."""
    site = _find_site(db, warehouse_code)
    if site is None:
        print(f"  {account_code}: chưa có kho vật lý \"{warehouse_code}\", bỏ dòng gán thủ kho đó.")
        return False
    existing = (db.query(WarehouseKeeper.id)
                .filter(WarehouseKeeper.warehouse_id == site.id, WarehouseKeeper.user_id == user.id,
                        WarehouseKeeper.company_id == company_id).first())
    if existing is not None:
        return False
    try:
        ensure_assignable(db, site)
        add_keeper(db, site, user.id, company_id, KEEPER_NOTE, 1)   # tự commit, tự ghi nhật ký
    except HTTPException as exc:
        db.rollback()
        print(f"  {account_code}: không gán được thủ kho ở {warehouse_code}: {exc.detail}")
        return False
    return True


def seed_kho_accounts(db, company_id: int = COMPANY_ME_ID) -> int:
    """Tạo / đồng bộ bộ tài khoản demo Kho. Trả về số HỒ SƠ NHÂN SỰ vừa tạo mới."""
    env = str(settings.APP_ENV or "").strip().lower()
    if env in BLOCKED_ENVS:
        raise RuntimeError("TỪ CHỐI: bộ tài khoản demo Kho chỉ dành cho local / dev, không tạo trên hệ thật")

    department_id = 0
    for name in DEPARTMENT_NAMES:
        found = _find_department_id(db, name)
        if found:
            department_id = found
            break

    count = 0
    for code, full_name, job_title, role_code in ACCOUNTS:
        role = _find_role(db, role_code)
        if role is None:
            print(f"  Bỏ qua {code}: chưa có vai trò \"{role_code}\".")
            continue

        emp = db.query(Employee).filter(Employee.code == code).first()
        if not emp:
            emp = Employee(
                code=code, full_name=full_name, company_id=company_id,
                department_id=department_id, position=job_title,
                status="official", is_active=True, created_by=1, updated_by=1,
            )
            db.add(emp)
            db.flush()
            count += 1
        else:
            #  Chạy lại thì kéo hồ sơ về đúng công ty đã hẹn: phạm vi các vai Kho đọc công ty ở đây.
            emp.company_id = company_id
            emp.department_id = department_id
            emp.is_active = True

        email = f"{code.lower()}@dego.test"
        user = (db.query(User).filter(User.employee_id == emp.id).first()
                or db.query(User).filter(User.email == email).first())
        if not user:
            user = User(email=email, employee_id=emp.id, is_active=True,
                        password_hash=hash_password(code), created_by=1, updated_by=1)
            db.add(user)
            db.flush()
        else:
            user.password_hash = hash_password(code)
            user.is_active = True
            user.employee_id = emp.id
            db.flush()

        #  Gán lại vai trò mỗi lần chạy: dữ liệu demo phải về đúng trạng thái đã hẹn.
        db.query(UserRole).filter(UserRole.user_id == user.id).delete(synchronize_session=False)
        db.add(UserRole(user_id=user.id, role_id=role.id, created_by=1, updated_by=1))
        for extra_code in EXTRA_ROLES.get(code, []):
            extra_role = _find_role(db, extra_code)
            if extra_role is None:
                print(f"  {code}: chưa có vai trò \"{extra_code}\", bỏ phần đó.")
                continue
            db.add(UserRole(user_id=user.id, role_id=extra_role.id, created_by=1, updated_by=1))

        #  KHÔNG ghi dòng "Chỉ trong công ty": dòng đó chỉ thu hẹp, không mở thêm (xem bộ CR-414).
        db.query(UserScope).filter(UserScope.user_id == user.id).delete(synchronize_session=False)
        db.flush()

        for warehouse_code in KEEPER_WAREHOUSES.get(code, []):
            _assign_keeper(db, code, user, warehouse_code, company_id)

        perm_cache_clear(user.id)

    db.commit()
    return count


if __name__ == "__main__":
    import app.core.all_models  # noqa: F401  — nạp đủ model kẻo quan hệ lỗi khi chạy lẻ
    from app.core.database import SessionLocal

    if not getattr(settings, "SEED_DEMO_ACCOUNTS", True):
        raise SystemExit("Bỏ qua: SEED_DEMO_ACCOUNTS đang tắt ở môi trường này.")
    session = SessionLocal()
    try:
        created = seed_kho_accounts(session)
        print(f"Xong. Tạo mới {created} hồ sơ nhân sự demo Kho.")
    finally:
        session.close()

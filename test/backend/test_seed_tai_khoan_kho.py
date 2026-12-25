"""bao-CR-822 (25/12/2026): bộ tài khoản demo Kho `seed_tai_khoan_kho.py`.

- Chạy hai lần không sinh thêm hồ sơ, tài khoản, vai trò, dòng gán thủ kho.
- Mỗi mã đúng bộ vai đã hẹn; hồ sơ thuộc công ty được truyền vào; không vai quản trị, không dòng phạm vi.
- Thủ kho có dòng gán ở đúng kho vật lý, ghi công ty của hồ sơ; kho không có thì bỏ qua, không tự tạo kho.
- Thiếu vai trò thì bỏ qua mã đó, không tự tạo vai trò.
- `APP_ENV` là prod thì từ chối và không ghi gì; `seed_prod` không nhắc tới tệp này.
"""
import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from test_pham_vi_cua_minh_theo_kho_cr810 import env  # noqa: F401


def _counts(db):
    from app.modules.catalog.model import Warehouse, WarehouseKeeper
    from app.modules.employee.model import Employee
    from app.modules.role.model import Role
    from app.modules.user.model import User, UserRole, UserScope

    return {name: db.query(model).count() for name, model in (
        ("employee", Employee), ("user", User), ("user_role", UserRole), ("user_scope", UserScope),
        ("keeper", WarehouseKeeper), ("warehouse", Warehouse), ("role", Role))}


def _role_codes(db, code):
    from app.modules.employee.model import Employee
    from app.modules.role.model import Role
    from app.modules.user.model import User, UserRole

    emp = db.query(Employee).filter(Employee.code == code).one()
    user = db.query(User).filter(User.employee_id == emp.id).one()
    rows = (db.query(Role.code).join(UserRole, UserRole.role_id == Role.id)
            .filter(UserRole.user_id == user.id).all())
    return emp, user, sorted(r[0] for r in rows)


@pytest.fixture
def seeded(env, monkeypatch):  # noqa: F811
    """Vai trò chuẩn đã seed; bảng gán kho trỏ một kho có thật (NM) và một mã không có."""
    from app import seed_tai_khoan_kho
    from app.seed import seed_standard_roles

    seed_standard_roles(env.db)
    monkeypatch.setattr(seed_tai_khoan_kho, "KEEPER_WAREHOUSES", {"KHO_TK": ["NM", "KHONGCO"]})
    return env


def test_seed_twice_adds_nothing_the_second_time(seeded):
    from app.seed_tai_khoan_kho import seed_kho_accounts

    db = seeded.db
    assert seed_kho_accounts(db, seeded.company.id) == 3
    first = _counts(db)
    assert seed_kho_accounts(db, seeded.company.id) == 0
    assert _counts(db) == first


def test_each_account_holds_its_roles_and_belongs_to_the_company(seeded):
    from app.modules.user.model import UserScope
    from app.seed_tai_khoan_kho import seed_kho_accounts

    db = seeded.db
    seed_kho_accounts(db, seeded.company.id)
    expected = {
        "KHO_TK": ["employee", "stock_keeper"],
        "KHO_QL": ["employee", "stock_manager"],
        "KHO_KT": ["stock_accountant"],
    }
    for code, roles in expected.items():
        emp, user, held = _role_codes(db, code)
        assert held == roles, code
        assert "admin" not in held, code
        assert emp.company_id == seeded.company.id and emp.company_id != 0, code
        assert emp.is_active and user.is_active, code
        assert db.query(UserScope).filter(UserScope.user_id == user.id).count() == 0, code


def test_keeper_is_assigned_to_the_site_with_the_company_and_missing_site_is_skipped(seeded):
    from app.modules.catalog.model import Warehouse, WarehouseKeeper
    from app.seed_tai_khoan_kho import seed_kho_accounts

    db = seeded.db
    warehouses_before = db.query(Warehouse).count()
    seed_kho_accounts(db, seeded.company.id)
    _, keeper_user, _ = _role_codes(db, "KHO_TK")
    rows = db.query(WarehouseKeeper).filter(WarehouseKeeper.user_id == keeper_user.id).all()
    assert [(r.warehouse_id, r.company_id) for r in rows] == [(seeded.nm, seeded.company.id)]
    assert db.query(Warehouse).count() == warehouses_before        # không tự tạo kho KHONGCO
    for code in ("KHO_QL", "KHO_KT"):
        _, other, _ = _role_codes(db, code)
        assert db.query(WarehouseKeeper).filter(WarehouseKeeper.user_id == other.id).count() == 0, code


def test_missing_roles_skip_the_accounts_without_creating_roles(env):  # noqa: F811
    from app.modules.employee.model import Employee
    from app.seed_tai_khoan_kho import seed_kho_accounts

    db = env.db
    before = _counts(db)
    assert seed_kho_accounts(db, env.company.id) == 0
    assert _counts(db) == before
    assert db.query(Employee).filter(Employee.code.like("KHO%")).count() == 0


@pytest.mark.parametrize("app_env", ["prod", "production", " PROD "])
def test_refuses_on_production_and_writes_nothing(seeded, monkeypatch, app_env):
    from app.core.config import settings
    from app.seed_tai_khoan_kho import seed_kho_accounts

    db = seeded.db
    before = _counts(db)
    monkeypatch.setattr(settings, "APP_ENV", app_env)
    with pytest.raises(RuntimeError):
        seed_kho_accounts(db, seeded.company.id)
    assert _counts(db) == before


def test_seed_prod_never_mentions_the_warehouse_demo_seed():
    import inspect

    from app import seed, seed_prod

    assert "seed_tai_khoan_kho" not in inspect.getsource(seed_prod), (
        "seed_prod.py chạy ở hệ thật và ở dev: không được gọi bộ tài khoản demo Kho")
    assert "seed_tai_khoan_kho" in inspect.getsource(seed), "seed.py (local) gọi bộ tài khoản demo Kho"

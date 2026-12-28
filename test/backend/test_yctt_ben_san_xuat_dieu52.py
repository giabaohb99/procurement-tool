"""Plan Sản xuất điều 52: bên Sản xuất lập và duyệt yêu cầu thanh toán cho nơi gia công như Thu mua, CHỈ nguồn `production`.

Chuyên viên (`mfg_coordinator`) lập được, Quản lý sản xuất (`mfg_manager`) duyệt được; Kinh doanh và các bộ phận duyệt không
lập được; bên Sản xuất không thấy công nợ mua hàng; ghi nhận đã chi vẫn ở Tài chính. Vai thật lấy từ `STD_ROLES`."""
import pytest
from app.core.auth import get_perm_profile, perm_cache_clear, user_has_permission
from app.core.scoping import apply_scope
from app.modules.payable.model import Payable
from app.modules.payment_request import service as pr_service
from app.modules.payment_request.model import PaymentRequest
from app.modules.role.model import Role
from app.modules.user.model import UserRole
from app.seed import STD_ROLES, resync_role_perms
from fastapi import HTTPException
from scope_factory import build_world


def _give(db, world, key: str, *codes: str):
    user = world.actor(key).user
    for code in codes:
        role = db.query(Role).filter(Role.code == code).first()
        if role is None:
            role = Role(code=code, name=STD_ROLES[code]["name"], source_limit=STD_ROLES[code].get("source_limit", ""))
            db.add(role)
            db.flush()
            resync_role_perms(db, code, STD_ROLES[code]["perms"])
        db.add(UserRole(user_id=user.id, role_id=role.id))
    db.commit()
    perm_cache_clear(user.id)
    return user


def _setup(db):
    world = build_world(db)
    co = world.co["A"]
    goods = Payable(source_type="goods", ref_type="delivery", ref_id=1, company_id=co, supplier_code="NCC1",
                    amount=100, total=100, remaining=100)
    prod = Payable(source_type="production", ref_type="production_receipt", ref_id=2, company_id=co,
                   supplier_code="GC1", amount=200, total=200, remaining=200)
    db.add_all([goods, prod])
    db.flush()
    pr_goods = PaymentRequest(code="YC-G", source_type="goods", company_id=co, status="submitted", total=100)
    pr_prod = PaymentRequest(code="YC-P", source_type="production", company_id=co, status="submitted", total=200)
    db.add_all([pr_goods, pr_prod])
    db.commit()
    return world, goods, prod, pr_goods, pr_prod


def _sees(db, user, model, entity, action="read"):
    q = apply_scope(db.query(model.id), model, entity, user, get_perm_profile(db, user), action)
    return {row.id for row in q.all()}


def test_chuyen_vien_lap_duoc_chi_nguon_gia_cong_khong_thay_cong_no_mua_hang(db):
    world, goods, prod, pr_goods, pr_prod = _setup(db)
    cv = _give(db, world, "a1", "mfg_coordinator")
    assert user_has_permission(db, cv, "payment_request", "create")
    assert _sees(db, cv, Payable, "payable") == {prod.id}, "không thấy công nợ mua hàng"
    assert _sees(db, cv, PaymentRequest, "payment_request") == {pr_prod.id}
    pr_service.ensure_payables_in_scope(db, cv, [prod.id])
    with pytest.raises(HTTPException) as exc:
        pr_service.ensure_payables_in_scope(db, cv, [goods.id])
    assert exc.value.status_code == 403
    pr_service.ensure_source_allowed(db, cv, "production", "create")
    with pytest.raises(HTTPException):
        pr_service.ensure_source_allowed(db, cv, "goods", "create")
    with pytest.raises(HTTPException):
        pr_service.ensure_source_allowed(db, cv, "production", "pay")   # chi vẫn ở Tài chính
    with pytest.raises(HTTPException):
        pr_service.ensure_source_allowed(db, cv, "goods", "read")   # /hanging: tiền treo của Thu mua


def test_tong_no_khong_gac_pham_vi_van_gioi_han_nguon_cho_ben_san_xuat(db):
    """Rà của Agent 4: con số *Tổng nợ NCC* (`scoped=False`) ở màn Công nợ và Trợ lý không được kéo nợ mua hàng vào."""
    from types import SimpleNamespace

    from app.modules.assistant.tools.payable_tool import _scoped_payables

    world, goods, prod, *_ = _setup(db)
    cv = _give(db, world, "a1", "mfg_coordinator")
    ctx = SimpleNamespace(db=db, user=cv, profile=get_perm_profile(db, cv))
    q, _hit, err = _scoped_payables(ctx, {}, scoped=False)
    assert err is None and {p.id for p in q.all()} == {prod.id}


def test_quan_ly_san_xuat_duyet_duoc_yeu_cau_gia_cong_khong_duyet_duoc_cua_thu_mua(db):
    world, _goods, _prod, pr_goods, pr_prod = _setup(db)
    ql = _give(db, world, "a2", "mfg_manager")
    assert user_has_permission(db, ql, "payment_request", "approve")
    assert _sees(db, ql, PaymentRequest, "payment_request", "approve") == {pr_prod.id}
    assert pr_goods.id not in _sees(db, ql, PaymentRequest, "payment_request")
    with pytest.raises(HTTPException):
        pr_service.ensure_source_allowed(db, ql, "production", "pay")


def test_kinh_doanh_va_bo_phan_duyet_khong_lap_duoc(db):
    world, *_ = _setup(db)
    for key, codes in (("a1", ("mfg_sales", "mfg_sales_team")), ("a2", ("mfg_sales_head",)),
                       ("a3", ("mfg_legal", "mfg_dept_material", "mfg_dept_costing"))):
        user = _give(db, world, key, *codes)
        assert not user_has_permission(db, user, "payment_request", "create"), codes
        assert not user_has_permission(db, user, "payable", "read"), codes


def test_vai_thu_mua_va_vai_san_xuat_cung_nguoi_thi_khong_bi_gioi_han(db):
    """Người vừa là nhân viên thu mua vừa là Chuyên viên sản xuất: vai không giới hạn thắng, Thu mua không đổi hành vi."""
    world, goods, prod, pr_goods, pr_prod = _setup(db)
    both = _give(db, world, "a1", "mfg_coordinator", "pur_staff")
    assert _sees(db, both, Payable, "payable") == {goods.id, prod.id}
    pr_service.ensure_source_allowed(db, both, "goods", "create")
    pr_service.ensure_source_allowed(db, both, "goods", "pay")


def test_sua_phieu_khong_gan_duoc_khoan_mua_hang_va_tien_treo_nguon_khac_rong(db):
    """Rà của Agent 4, A1: PATCH phiếu gia công gắn id khoản mua hàng bị chặn; /hanging nguồn khác trả rỗng."""
    import json

    from app.modules.payment_request import controller as prc
    from app.modules.payment_request.schema import LineIn, PRequestUpdate

    world, goods, prod, _pr_goods, pr_prod = _setup(db)
    cv = _give(db, world, "a1", "mfg_coordinator")
    pr_prod.status = "draft"
    db.commit()
    with pytest.raises(HTTPException) as exc:
        prc.update_(pr_prod.id, PRequestUpdate(lines=[LineIn(payable_id=goods.id)]), db, cv)
    assert exc.value.status_code == 403
    out = json.loads(prc.get_hanging_("NCC1", "", 0, "goods", db, cv).body)
    assert out["data"] == {"total": 0, "items": []}


def test_dieu56_co_ghi_nhan_chi_va_hoan_tien_theo_may_chu(db):
    """Nút *Ghi nhận chi*, *Hoàn tiền* theo cờ máy chủ: bên Sản xuất không có; Quản lý thu mua có khi phiếu đã duyệt."""
    world, _goods, _prod, _pr_goods, pr_prod = _setup(db)
    pr_prod.status = "approved"
    db.commit()
    ql = _give(db, world, "a2", "mfg_manager")
    assert pr_service.money_flags(db, ql, pr_prod) == {"can_pay": False, "can_refund": False}
    pm = _give(db, world, "a3", "pur_manager")
    assert pr_service.money_flags(db, pm, pr_prod) == {"can_pay": True, "can_refund": False}


def test_dieu55_gioi_han_nguon_theo_co_tren_vai_khong_theo_ma_vai(db):
    """Vai chép từ Chuyên viên với mã khác vẫn bị giới hạn nhờ cờ; vai mang mã mẫu mà bỏ cờ thì không giới hạn."""
    world, goods, prod, *_ = _setup(db)
    copy = Role(code="sx_cv_ban_sao", name="Chuyên viên chép", source_limit="production")
    db.add(copy)
    db.flush()
    resync_role_perms(db, "sx_cv_ban_sao", STD_ROLES["mfg_coordinator"]["perms"])
    STD_ROLES["sx_cv_ban_sao"] = {"name": "x", "perms": {}}
    try:
        cp = _give(db, world, "a1", "sx_cv_ban_sao")
    finally:
        STD_ROLES.pop("sx_cv_ban_sao")
    assert _sees(db, cp, Payable, "payable") == {prod.id}, "chép vai thì cờ đi theo"
    plain = Role(code="mfg_coordinator", name="Mã mẫu, bỏ cờ", source_limit="")
    db.add(plain)
    db.flush()
    resync_role_perms(db, "mfg_coordinator", STD_ROLES["mfg_coordinator"]["perms"])
    free = _give(db, world, "a2", "mfg_coordinator")
    assert _sees(db, free, Payable, "payable") == {goods.id, prod.id}, "không khóa theo mã vai nữa"


def test_dieu55_o_source_limit_kiem_nguon_hop_le():
    from pydantic import ValidationError

    from app.modules.role.schema import RoleCreate, RoleUpdate

    assert RoleCreate(code="x", name="X", source_limit=" production , goods ").source_limit == "production,goods"
    assert RoleUpdate(source_limit="").source_limit == ""
    with pytest.raises(ValidationError):
        RoleCreate(code="x", name="X", source_limit="khong_co")


def test_bm039_vai_san_xuat_lap_phieu_go_tay_nguon_gia_cong_cong_ty_minh(db):
    """Rà Agent 4: phiếu giả mang đúng nguồn, nên Chuyên viên lập phiếu gõ tay nguồn production cho công ty mình được."""
    world, *_ = _setup(db)
    cv = _give(db, world, "a1", "mfg_coordinator")
    pr_service.ensure_company_in_scope(db, cv, world.co["A"], "production")
    with pytest.raises(HTTPException):
        pr_service.ensure_company_in_scope(db, cv, world.co["A"], "goods")


def test_dieu55_sua_co_vai_null_la_bo_gioi_han_va_co_hieu_luc_ngay(db):
    from app.modules.role import service as role_service
    from app.modules.role.schema import RoleUpdate

    world, goods, prod, *_ = _setup(db)
    cv = _give(db, world, "a1", "mfg_coordinator")
    assert _sees(db, cv, Payable, "payable") == {prod.id}
    role = db.query(Role).filter(Role.code == "mfg_coordinator").one()
    role_service.update_role(db, role.id, RoleUpdate(source_limit=None), 1)
    assert db.get(Role, role.id).source_limit == ""
    assert _sees(db, cv, Payable, "payable") == {goods.id, prod.id}, "bỏ cờ có hiệu lực ngay, không chờ hồ sơ quyền hết hạn"

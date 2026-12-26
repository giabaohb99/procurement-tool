"""Gói dựng dev Sản xuất (`app/seed_san_xuat_dev.py`): chạy hai lần không nhân đôi, quyền vai cũ được ghi lại, vai khác
không bị chạm, không chạy được ở prod. Dữ liệu giả từ `scope_factory`."""
import pytest

from app.modules.approval.flow_model import ApprovalFlow, ApprovalNode, ApprovalSwitch
from app.modules.catalog.model import Warehouse
from app.modules.product.model import Product
from app.modules.role.model import Permission, Role
from app.modules.supplier.model import Supplier
from app.modules.user.model import User
from app import seed_san_xuat_dev as dev

PASSWORD = "mat-khau-thu-1"   # giá trị giả chỉ trong bài kiểm


def _perm(db, role_code: str, entity: str) -> Permission | None:
    return (db.query(Permission).join(Role, Role.id == Permission.role_id)
            .filter(Role.code == role_code, Permission.entity == entity).first())


def test_chay_hai_lan_khong_nhan_doi_va_ghi_lai_quyen_vai_cu(db, world, capsys):
    #  Vai cũ từ seed đời trước: dòng production_request chỉ có read, approve, export (đúng ca Agent 4 gặp).
    old = Role(code="mfg_sales_head", name="Vai cũ")
    other = Role(code="pur_staff", name="Vai khác")
    db.add_all([old, other])
    db.flush()
    db.add(Permission(role_id=old.id, entity="production_request", scope="dept", can_read=True, can_approve=True,
                      can_export=True))
    db.add(Permission(role_id=other.id, entity="purchase_request", scope="own", can_read=True))
    holder = Supplier(code="NGCDEV", name="Nơi gia công có kho", is_processor=False, is_active=True)
    plain = Supplier(code="NCCDEV", name="Nhà cung cấp thường", is_processor=False, is_active=True)
    db.add_all([holder, plain])
    db.flush()
    db.add(Warehouse(code="KHONGC", name="Kho nơi gia công", supplier_id=holder.id))
    db.commit()

    dev.run(db)
    dev.run(db)

    head = _perm(db, "mfg_sales_head", "production_request")
    assert head.can_create and head.can_write and head.can_cancel and head.scope == "dept"
    manager = _perm(db, "mfg_manager", "production_order")
    assert manager.can_create and manager.can_write and manager.can_cancel
    assert not _perm(db, "mfg_coordinator", "production_order").can_cancel
    untouched = _perm(db, "pur_staff", "purchase_request")
    assert untouched.scope == "own" and not untouched.can_write, "vai không phải mfg_* giữ nguyên"
    assert db.query(User).filter(User.email.startswith("sx_", autoescape=True)).count() == len(dev.ACCOUNTS)
    assert db.query(ApprovalFlow).filter_by(entity="production_request").count() == 1
    order_flow = db.query(ApprovalFlow).filter_by(entity="production_order").one()
    nodes = db.query(ApprovalNode).filter_by(flow_id=order_flow.id).order_by(ApprovalNode.seq, ApprovalNode.id).all()
    assert [(n.seq, n.branch_code) for n in nodes] == [(1, "PHAP_LY"), (2, "NVL"), (2, "VTBB"), (2, "GIA_VON"),
                                                       (2, "SU_CO"), (2, "QLDL"), (2, "QLSX")]
    assert db.query(ApprovalNode).count() == 1 + 7, "chạy hai lần vẫn một bộ luồng"
    assert db.query(ApprovalSwitch).filter_by(entity="production_request").one().is_enabled
    assert db.query(ApprovalSwitch).filter_by(entity="production_order").one().is_enabled
    assert db.query(Product).filter(Product.code.startswith("SXDEMO")).count() == len(dev.DEMO_PRODUCTS)
    db.expire_all()
    assert db.get(Supplier, holder.id).is_processor and not db.get(Supplier, plain.id).is_processor
    out = capsys.readouterr().out
    assert "mfg_sales_head" in out and "production_request" in out
    from app.core.auth import verify_password

    kd = db.query(User).filter(User.email == "sx_kd@dego.test").one()
    assert verify_password("SX_KD", kd.password_hash), "mật khẩu bằng mã đăng nhập (chủ dự án chốt)"
    dev.run(db, PASSWORD)
    db.expire_all()
    assert verify_password(PASSWORD, db.query(User).filter(User.email == "sx_kd@dego.test").one().password_hash)
    assert PASSWORD not in capsys.readouterr().out, "không in mật khẩu"


def test_tu_choi_o_prod(db, world, monkeypatch):
    monkeypatch.setattr(dev.settings, "APP_ENV", "prod")
    with pytest.raises(RuntimeError):
        dev.run(db, PASSWORD)

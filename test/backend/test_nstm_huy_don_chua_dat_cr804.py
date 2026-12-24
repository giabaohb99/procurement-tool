"""bao-CR-804 — nhân viên thu mua hủy đơn mua hàng CHƯA ĐẶT HÀNG. CHỈ kiểm phần vừa làm:

- người có quyền Hủy mà KHÔNG có quyền Duyệt ĐMH (ba vai trò nhân viên thu mua) hủy được đơn khi mọi dòng còn Chưa đặt
  hàng, đã Hủy đơn, hoặc Tạm ngưng từ lúc chưa đặt; có một dòng đã đặt trở lên (kể cả Tạm ngưng sau khi đã đặt) thì chặn,
  thông báo nêu mã hàng của dòng đó;
- người có quyền Duyệt (quản lý, admin thu mua) giữ luật cũ: đơn đã đặt hàng vẫn hủy được;
- migration `stfcancel804` bật `can_cancel` trên `purchase_order` cho đúng ba mã vai trò, vai trò khác không đổi.
"""
import importlib.util
from pathlib import Path

import pytest
import sqlalchemy as sa

from app.modules.purchase_order.model import POItem, PurchaseOrder
from hdld_factory import client_as  # noqa: F401  (fixture)

BACKEND = next(p for p in (Path(__file__).resolve().parents[2] / "backend", Path("/app")) if (p / "app").exists())  # repo hoặc container (backend gắn ở /app)
MIGRATION = next((BACKEND / "migrations" / "versions").glob("stfcancel804_*.py"))
REASON = {"reason": "Nhà cung cấp hết hàng"}


def _order(db, world, lines):
    """ĐMH đã duyệt; `lines` = [(mã hàng, tiến độ, tiến độ trước tạm ngưng)]."""
    po = PurchaseOrder(code="PO-CR804", company_id=world.co["A"], status="approved", order_date="2026-12-01",
                       created_by=1, updated_by=1)
    db.add(po)
    db.flush()
    for code, progress, before_pause in lines:
        db.add(POItem(po_id=po.id, product_code=code, product_name=code, qty_order=10, price=1, progress_status=progress,
                      status_before_pause=before_pause, created_by=1, updated_by=1))
    db.commit()
    return po


def _staff(world):
    """Như ba vai trò nhân viên thu mua sau bao-CR-804: có Hủy, không có Duyệt."""
    return world.grant("a1", "purchase_order", "all", actions=("read", "write", "cancel"))


def _manager(world):
    return world.grant("a2", "purchase_order", "all", actions=("read", "write", "approve", "cancel"))


def _cancel(client_as, actor, po):  # noqa: F811
    return client_as(actor).post(f"/api/purchase-orders/{po.id}/cancel", json=REASON)


@pytest.mark.parametrize("lines", [
    [("SP01", "not_ordered", ""), ("SP02", "not_ordered", "")],
    [("SP01", "not_ordered", ""), ("SP02", "cancelled", "")],
    [("SP01", "paused", "not_ordered"), ("SP02", "paused", "")],
], ids=["chua-dat", "chua-dat-va-huy-don", "tam-ngung-tu-luc-chua-dat"])
def test_nhan_vien_huy_duoc_don_chua_dat_hang(db, world, client_as, lines):  # noqa: F811
    po = _order(db, world, lines)
    response = _cancel(client_as, _staff(world), po)
    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(PurchaseOrder, po.id).status == "cancelled"


@pytest.mark.parametrize("lines, blocked", [
    ([("SP01", "not_ordered", ""), ("SP02", "ordered", "")], "SP02"),
    ([("SP01", "received", "")], "SP01"),
    ([("SP01", "not_ordered", ""), ("SP02", "paused", "ordered")], "SP02"),
], ids=["co-dong-da-dat", "da-nhan-hang", "tam-ngung-sau-khi-dat"])
def test_nhan_vien_bi_chan_khi_co_dong_da_dat(db, world, client_as, lines, blocked):  # noqa: F811
    po = _order(db, world, lines)
    response = _cancel(client_as, _staff(world), po)
    assert response.status_code == 400
    assert blocked in response.text and "Chưa đặt hàng" in response.text
    db.expire_all()
    assert db.get(PurchaseOrder, po.id).status == "approved"


def test_quan_ly_van_huy_duoc_don_da_dat_hang(db, world, client_as):  # noqa: F811
    po = _order(db, world, [("SP01", "ordered", ""), ("SP02", "received", "")])
    assert _cancel(client_as, _manager(world), po).status_code == 200


def test_nhan_vien_khong_co_quyen_huy_thi_403(db, world, client_as):  # noqa: F811
    po = _order(db, world, [("SP01", "not_ordered", "")])
    actor = world.grant("a3", "purchase_order", "all", actions=("read", "write"))
    assert _cancel(client_as, actor, po).status_code == 403


# ── Migration ────────────────────────────────────────────────────
def _load_migration():
    spec = importlib.util.spec_from_file_location("stfcancel804", MIGRATION)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _run(conn, fn):
    from alembic.migration import MigrationContext
    from alembic.operations import Operations
    with Operations.context(MigrationContext.configure(conn)):
        fn()


def test_migration_bat_huy_cho_dung_ba_vai_tro():
    mig = _load_migration()
    assert (mig.revision, mig.down_revision) == ("stfcancel804", "prtrail803")
    engine = sa.create_engine("sqlite://")
    with engine.connect() as conn:
        conn.execute(sa.text("CREATE TABLE tab_role (id INTEGER PRIMARY KEY, code TEXT)"))
        conn.execute(sa.text("CREATE TABLE tab_permission (id INTEGER PRIMARY KEY AUTOINCREMENT, role_id INTEGER, entity TEXT, "
                             "scope TEXT, can_cancel BOOLEAN)"))
        roles = {13: "pur_staff", 81: "pur_staff_degooranic", 84: "pur_dept_staff", 85: "pur_dept_admin", 14: "pur_manager"}
        for rid, code in roles.items():
            conn.execute(sa.text("INSERT INTO tab_role (id, code) VALUES (:i, :c)"), {"i": rid, "c": code})
            conn.execute(sa.text("INSERT INTO tab_permission (role_id, entity, scope, can_cancel) VALUES (:i, 'purchase_order', 'x', :v)"),
                         {"i": rid, "v": rid == 14})
        conn.execute(sa.text("INSERT INTO tab_permission (role_id, entity, scope, can_cancel) VALUES (13, 'purchase_request', 'x', 0)"))

        def cancel_flags():
            rows = conn.execute(sa.text("SELECT role_id, entity, can_cancel FROM tab_permission ORDER BY role_id, entity")).all()
            return {(r[0], r[1]): bool(r[2]) for r in rows}

        _run(conn, mig.upgrade)
        flags = cancel_flags()
        assert [rid for (rid, ent), on in flags.items() if on and ent == "purchase_order"] == [13, 14, 81, 84]
        assert flags[(85, "purchase_order")] is False and flags[(13, "purchase_request")] is False
        _run(conn, mig.upgrade)                                   # chạy lại vô hại
        assert cancel_flags() == flags

        _run(conn, mig.downgrade)
        flags = cancel_flags()
        assert [rid for (rid, ent), on in flags.items() if on] == [14]

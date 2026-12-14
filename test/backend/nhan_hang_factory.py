"""Khung dựng dữ liệu cho bài kiểm thủ kho nhận hàng theo ĐMH và đồng bộ hai chiều (bao-CR-810, tài liệu Kho 03).

Dựng trên `kho_factory.build_stock_env`: công ty IDA, nhà cung cấp HL, kho HL (bật sổ), BS (bật sổ), CU (chưa bật sổ), TONG (kho tổng),
mã chai CHT9001 đơn vị Cái.
"""
from decimal import Decimal

from kho_factory import build_stock_env  # noqa: F401 — nơi gọi dùng chung


def make_po(env, *, status="approved", qty=100, unit="Cái", warehouse="HL", price=1000, company_id=None,
            deliveries=((100, 0, None),), product=None, created_by=999):
    """ĐMH một dòng, mỗi lần giao (ship, received, kho riêng hoặc None là theo dòng). Trả (po, item, [deliveries])."""
    from app.modules.purchase_order.model import PODelivery, POItem, PurchaseOrder

    db = env.db
    po = PurchaseOrder(code="", status=status, company_id=env.company.id if company_id is None else company_id,
                       supplier_code=env.supplier.code, supplier_name=env.supplier.name, order_date="2026-12-01",
                       created_by=created_by, updated_by=created_by)
    db.add(po)
    db.flush()
    po.code = f"PO{po.id:05d}"
    product = product or env.chai
    item = POItem(po_id=po.id, product_code=product.code, product_name=product.name, unit=unit, qty_order=qty,
                  price=price, warehouse_code=warehouse, progress_status="ordered", created_by=created_by)
    db.add(item)
    db.flush()
    rows = []
    for no, (ship, received, wh) in enumerate(deliveries, start=1):
        d = PODelivery(po_id=po.id, po_item_id=item.id, delivery_no=no, warehouse_code=wh or "", ship_qty=ship,
                       received_qty=received, received_date="2026-12-02" if received else "", created_by=created_by)
        db.add(d)
        rows.append(d)
    db.commit()
    return po, item, rows


def assign_keeper(env, warehouse, user_id: int, company_id=None):
    from app.modules.catalog.model import WarehouseKeeper

    row = WarehouseKeeper(warehouse_id=warehouse.id, user_id=user_id, company_id=company_id)
    env.db.add(row)
    env.db.commit()
    return row


def make_user(env, email: str):
    from app.modules.user.model import User

    user = User(email=email, password_hash="x", is_active=True, employee_id=0)
    env.db.add(user)
    env.db.commit()
    return user


def grant(env, user, entity: str, scope: str = "all", actions=("read",)):
    from app.core.auth import perm_cache_clear
    from app.modules.role.model import Permission, Role
    from app.modules.user.model import UserRole

    db = env.db
    role = Role(code=f"VT_{user.id}_{entity}_{scope}_{len(actions)}_{db.query(Role).count()}", name="Vai trò thử")
    db.add(role)
    db.flush()
    db.add(Permission(role_id=role.id, entity=entity, scope=scope, **{f"can_{a}": True for a in actions}))
    db.add(UserRole(user_id=user.id, role_id=role.id))
    db.commit()
    perm_cache_clear(user.id)
    return role


def received(env, delivery) -> Decimal:
    env.db.expire_all()
    from app.modules.purchase_order.model import PODelivery

    return Decimal(str(env.db.query(PODelivery).filter(PODelivery.id == delivery.id).one().received_qty))


def deltas(env, po, **filters):
    from app.modules.stock.model import PoReceiptDelta

    q = env.db.query(PoReceiptDelta).filter(PoReceiptDelta.po_id == po.id)
    for key, value in filters.items():
        q = q.filter(getattr(PoReceiptDelta, key) == value)
    return q.order_by(PoReceiptDelta.id).all()


def keeper_env(env, *, company_id=None, warehouse=None):
    """Thủ kho có `goods_receipt` (read, write) phạm vi `own`, gán kho HL (hoặc kho truyền vào)."""
    user = make_user(env, "thukho")
    grant(env, user, "goods_receipt", "own", ("read", "write"))
    assign_keeper(env, warehouse or env.kho, user.id, company_id)
    return user


def site_with_defect_sub(env):
    """Xếp HL thành kho con Dùng được của một kho vật lý, thêm kho con Lỗi HL-L cùng kho vật lý (mô hình ba cấp, cụm b).
    Thủ kho gán ở HL thấy cả HL-L vì dòng gán ở kho con tính lên kho vật lý cha."""
    from app.modules.catalog.model import Warehouse

    site = Warehouse(code="HLVL", name="Hà Long (kho vật lý)", level=1, sub_kind=0, warehouse_type=1, is_group=True,
                     is_active=True, company_id=env.company.id)
    env.db.add(site)
    env.db.flush()
    env.kho.level, env.kho.sub_kind, env.kho.parent_id = 2, 1, site.id
    defect = Warehouse(code="HL-L", name="Hà Long hàng lỗi", level=2, sub_kind=3, parent_id=site.id, is_defect=True,
                       uses_stock_ledger=True, is_active=True)
    env.db.add(defect)
    env.db.commit()
    return site, defect

"""Dụng cụ dựng dữ liệu GIẢ cho bài kiểm Yêu cầu và Đơn hàng sản xuất (hop-dong-api.md). Dùng thế giới mẫu `scope_factory`.

Không tên khách thật, không giá thật. Mã hàng SXA01, SXA02; nơi gia công NGC01.
"""
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest
from sqlalchemy import event

from app.core.production_codes import ProductionOrderStatus
from app.modules.product.model import Product, ProductBrand
from app.modules.production.model import (ProductionOrder, ProductionOrderLine, ProductionOrderLineRequest,
                                          ProductionRequest, ProductionRequestLine)
from app.modules.supplier.model import Supplier
from hdld_factory import client_as  # noqa: F401

REQ_URL = "/api/production-requests"
ORDER_URL = "/api/production-orders"


def data(res):
    assert res.status_code < 300, (res.status_code, res.text[:500])
    return res.json()["data"]


def field_errors(res) -> list[str]:
    assert res.status_code == 400, (res.status_code, res.text[:500])
    return [e["field"] for e in res.json()["error"]["details"]["errors"]]


def build_catalog(db):
    brand = ProductBrand(code="TH1", name="Thương hiệu một")
    p1 = Product(code="SXA01", name="Thành phẩm A01", legal_name="Tên pháp lý A01", item_group="Thành phẩm")
    p2 = Product(code="SXA02", name="Thành phẩm A02")
    ngc = Supplier(code="NGC01", name="Nơi gia công một", is_processor=True, is_active=True)
    db.add_all([brand, p1, p2, ngc])
    db.commit()
    return SimpleNamespace(brand=brand, p1=p1, p2=p2, ngc=ngc)


def request_body(world, cat, *, company="A", submit=False, lines=None) -> dict:
    need = (date.today() + timedelta(days=25)).isoformat()
    return {
        "company_id": world.co[company], "brand_id": cat.brand.id, "request_date": date.today().isoformat(),
        "note": "", "submit": submit,
        "lines": lines if lines is not None else [
            {"product_id": cat.p1.id, "qty_carton": "50", "pack_size": 100, "need_date": need,
             "wish_processor_id": cat.ngc.id, "request_kind": "Mới"},
        ],
    }


def sales(world, key: str):
    """Kinh doanh theo vai mẫu: lập, sửa, hủy của mình; xem cả phòng (gán kèm vai xem phòng)."""
    world.grant(key, "production_request", "own", actions=("read", "create", "write", "cancel", "print", "export"))
    world.grant(key, "production_request", "dept", actions=("read", "print", "export"))
    return world.actor(key)


def add_order_for(db, req_line: ProductionRequestLine, *, qty: Decimal | None = None, status=ProductionOrderStatus.NOT_SENT,
                  processor_id: int, company_id: int, received: Decimal = Decimal("0")) -> ProductionOrder:
    """Dựng thẳng một đơn một dòng nối tới dòng yêu cầu (lát c chưa có thì dùng cách này)."""
    qty = req_line.qty if qty is None else qty
    order = ProductionOrder(company_id=company_id, processor_id=processor_id, order_date=date.today(),
                            status=int(status))
    db.add(order)
    db.flush()
    order.code = f"DHSX{order.id:05d}"
    line = ProductionOrderLine(order_id=order.id, line_no=1, product_id=req_line.product_id,
                               product_code=req_line.product_code, pack_size=req_line.pack_size, qty_ordered=qty,
                               qty_received=received, qty_produced=received)
    db.add(line)
    db.flush()
    db.add(ProductionOrderLineRequest(order_line_id=line.id, request_line_id=req_line.id, qty=qty))
    db.commit()
    return order


def lines_of(db, request_id: int) -> list[ProductionRequestLine]:
    db.expire_all()
    return (db.query(ProductionRequestLine).filter(ProductionRequestLine.request_id == request_id)
            .order_by(ProductionRequestLine.line_no).all())


def request_row(db, request_id: int) -> ProductionRequest:
    db.expire_all()
    return db.get(ProductionRequest, request_id)


COORDINATOR_ACTIONS = ("read", "create", "write", "approve", "print", "export")


def coordinator(world, key: str):
    """Chuyên viên Sản xuất theo vai mẫu `mfg_coordinator`: đơn phạm vi công ty, không có `cancel`."""
    world.grant(key, "production_order", "company", actions=COORDINATOR_ACTIONS)
    world.grant(key, "production_request", "company", actions=("read", "print", "export"))
    return world.actor(key)


def manager(world, key: str):
    """Quản lý sản xuất (plan điều 30): mọi việc của Chuyên viên cộng `cancel`."""
    world.grant(key, "production_order", "all", actions=(*COORDINATOR_ACTIONS, "cancel"))
    world.grant(key, "production_request", "all", actions=("read", "print", "export"))
    return world.actor(key)


def selects_during(db, fn):
    """Chạy `fn`, trả (kết quả, số câu SELECT)."""
    seen = []
    engine = db.get_bind()
    listener = lambda conn, cur, stmt, *a: seen.append(stmt)   # noqa: E731
    event.listen(engine, "before_cursor_execute", listener)
    try:
        out = fn()
    finally:
        event.remove(engine, "before_cursor_execute", listener)
    return out, len([s for s in seen if s.lstrip().upper().startswith("SELECT")])


@pytest.fixture
def sx(db, world, client_as):  # noqa: F811
    cat = build_catalog(db)
    return SimpleNamespace(db=db, world=world, cat=cat, client_as=client_as)

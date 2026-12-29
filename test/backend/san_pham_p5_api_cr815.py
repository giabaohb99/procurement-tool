"""Dụng cụ cho bài kiểm ĐƯỜNG API cặp mã nhà cung cấp (duoc-CR-815, đợt B): client có khóa đủ hành động, dữ liệu giả của đợt A."""
from sqlalchemy import event

from hdld_factory import client_as  # noqa: F401
from san_pham_p5_factory_cr815 import (APPROVED, PENDING, STOPPED, USER, add_pair, fk_db, make_world, no_sync, raw_pair)  # noqa: F401

BASE = "/api/product-supplier-codes"


def pair_client(world, client_as, *, code=("read", "write", "approve"), product=("read",), supplier=("read",), bom=(), key="a1"):  # noqa: F811
    """Client của một người; mặc định đủ quyền trên khóa `product_supplier_code` (duoc-CR-927), kèm `product.read`, `supplier.read`."""
    for entity, actions in (("product_supplier_code", code), ("product", product), ("supplier", supplier), ("bom", bom)):
        if actions:
            world.grant(key, entity, "all", actions=actions)
    return client_as(world.actor(key))


def data(res):
    assert res.status_code < 300, (res.status_code, res.text[:400])
    return res.json()["data"]


def detail_msg(res) -> str:
    body = res.json()
    return (body.get("error") or {}).get("message", "") or str(body.get("message", ""))


def body(w, product, supplier, code="A-001", **extra) -> dict:
    return {"product_id": product.id, "supplier_id": supplier.id, "supplier_item_code": code, **extra}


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

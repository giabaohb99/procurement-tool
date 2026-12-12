"""duoc-CR-812 P3 đợt A: đồng bộ `legal_name_id` <-> `legal_name` và đường gắn tên cho mã (C6 phần pháp lý) — (S) SQLite bật khóa ngoài."""
import pytest
from fastapi import HTTPException
from sqlalchemy import event

from app.modules.audit.model import AuditLog
from app.modules.product.model import Product
from san_pham_p3_factory_cr812 import add_name, add_product, client_as, fk_db, legal_client  # noqa: F401


def _ok(res, code=200):
    assert res.status_code == code, res.text
    return res.json()["data"]


def _err(res, code=400):
    assert res.status_code == code, res.text
    return res.json()["error"]["message"]


# ── Bộ đồng bộ before_flush ─────────────────────────────────────────────────────
def test_set_id_copies_name_and_unknown_id_is_400(fk_db):  # noqa: F811
    n = add_name(fk_db, "Tên thử L9001")
    p = add_product(fk_db, "P1", legal_name_id=n.id, legal_name="Chữ cũ")
    assert p.legal_name == "Tên thử L9001"
    with pytest.raises(HTTPException) as exc:
        add_product(fk_db, "P2", legal_name_id=424242)
    assert exc.value.status_code == 400 and "424242" in exc.value.detail
    fk_db.rollback()
    q = add_product(fk_db, "P3", legal_name="Chữ tự do")
    q.legal_name_id = n.id                     # đổi từ trống sang có id
    fk_db.commit()
    assert q.legal_name == "Tên thử L9001"


def test_text_only_change_keeps_text_and_does_not_guess_id(fk_db):  # noqa: F811
    n = add_name(fk_db, "Tên thử L9001")
    p = add_product(fk_db, "P1", legal_name="Tên thử L9001")      # trùng chữ với danh mục mà KHÔNG gắn id
    p.legal_name = "Chữ khác"
    fk_db.commit()
    assert p.legal_name == "Chữ khác" and p.legal_name_id is None
    assert n.id                                                   # có tên mà vẫn không tự tra id


def test_text_change_on_linked_product_is_overwritten_not_400(fk_db):  # noqa: F811
    n = add_name(fk_db, "Tên thử L9001")
    p = add_product(fk_db, "P1", legal_name_id=n.id)
    p.legal_name = "Chữ người sửa"
    fk_db.commit()
    assert p.legal_name == "Tên thử L9001" and p.legal_name_id == n.id


def test_id_cleared_keeps_text(fk_db):  # noqa: F811
    n = add_name(fk_db, "Tên thử L9001")
    p = add_product(fk_db, "P1", legal_name_id=n.id)
    p.legal_name_id = None                     # KHÁC cặp đơn vị / phân loại: id về trống thì giữ chữ
    fk_db.commit()
    assert p.legal_name_id is None and p.legal_name == "Tên thử L9001"
    p.legal_name = "Chữ mới"                   # không còn id nên sửa chữ tự do
    fk_db.commit()
    assert p.legal_name == "Chữ mới"


def test_rename_propagates_to_every_linked_product(fk_db):  # noqa: F811
    a, b = add_name(fk_db, "Tên thử L9001"), add_name(fk_db, "Tên thử L9002")
    linked = [add_product(fk_db, f"P{i}", legal_name_id=a.id) for i in range(3)]
    other = add_product(fk_db, "PX", legal_name_id=b.id)
    free = add_product(fk_db, "PY", legal_name="Tên thử L9001")        # chữ trùng nhưng không gắn id: KHÔNG đổi
    a.name = "Tên thử L9009"
    fk_db.commit()
    assert {p.legal_name for p in linked} == {"Tên thử L9009"}
    assert other.legal_name == "Tên thử L9002" and free.legal_name == "Tên thử L9001"


def test_rename_over_many_products_is_fast(fk_db):  # noqa: F811
    import time
    n = add_name(fk_db, "Tên thử L9001")
    fk_db.add_all([Product(code=f"M{i}", name="m", legal_name_id=n.id) for i in range(300)])
    fk_db.commit()
    n.name = "Tên thử L9010"
    start = time.perf_counter()
    fk_db.commit()
    assert time.perf_counter() - start < 3
    assert fk_db.query(Product).filter(Product.legal_name == "Tên thử L9010").count() == 300


def test_flush_without_legal_columns_adds_no_legal_query(fk_db):  # noqa: F811
    p = add_product(fk_db, "P1", legal_name="x")
    engine = fk_db.get_bind()
    seen = []

    def watch(conn, cursor, statement, *a):
        seen.append(statement)

    event.listen(engine, "before_cursor_execute", watch)
    try:
        p.name = "Tên mới"
        fk_db.commit()
    finally:
        event.remove(engine, "before_cursor_execute", watch)
    assert not any("tab_legal_name" in s for s in seen)


def test_old_patch_overwrites_text_when_linked_and_ignores_id(fk_db, world, client_as):  # noqa: F811
    n = add_name(fk_db, "Tên thử L9001")
    p = add_product(fk_db, "P1", legal_name_id=n.id)
    world.grant("a1", "product", "all", actions=("read", "write"))
    c = client_as(world.actor("a1"))
    data = _ok(c.patch(f"/api/products/{p.id}", json={"legal_name": "Chữ khác", "legal_name_id": 999}))
    assert data["legal_name"] == "Tên thử L9001" and data["legal_name_id"] == n.id      # id không nhận qua PATCH cũ


# ── Đường gắn PUT /api/products/legal-name ──────────────────────────────────────
def _audit(db, pid):
    return db.query(AuditLog).filter_by(entity="product", entity_id=pid, action="product_legal_name").count()


def test_link_and_unlink_products(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db, "Tên thử L9001")
    ids = [add_product(fk_db, f"P{i}", legal_name="cũ").id for i in range(3)]
    data = _ok(c.put("/api/products/legal-name", json={"product_ids": ids, "legal_name_id": n.id}))
    assert data["changed"] == 3 and data["unchanged"] == 0
    assert {p.legal_name for p in fk_db.query(Product).all()} == {"Tên thử L9001"}
    assert [_audit(fk_db, i) for i in ids] == [1, 1, 1]
    again = _ok(c.put("/api/products/legal-name", json={"product_ids": ids, "legal_name_id": n.id}))
    assert again["changed"] == 0 and [_audit(fk_db, i) for i in ids] == [1, 1, 1]       # không đổi: không nhật ký
    _ok(c.put("/api/products/legal-name", json={"product_ids": ids[:1], "legal_name_id": None}))
    row = fk_db.get(Product, ids[0])
    fk_db.refresh(row)
    assert row.legal_name_id is None and row.legal_name == "Tên thử L9001"               # bỏ tên: giữ chữ
    assert _audit(fk_db, ids[0]) == 2


def test_link_validation_and_inactive_warning(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db, "Tên thử L9001", is_active=False)
    pid = add_product(fk_db, "P1").id
    assert "id 9999" in _err(c.put("/api/products/legal-name", json={"product_ids": [pid], "legal_name_id": 9999}))
    msg = _err(c.put("/api/products/legal-name", json={"product_ids": [pid, 777777], "legal_name_id": n.id}))
    assert "1 mã không có" in msg
    assert "ngưng dùng" in _ok(c.put("/api/products/legal-name", json={"product_ids": [pid], "legal_name_id": n.id}))["warning"]
    assert _err(c.put("/api/products/legal-name", json={"product_ids": [], "legal_name_id": n.id}), 422)


def test_link_limit_500(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    assert _err(c.put("/api/products/legal-name", json={"product_ids": list(range(1, 502)), "legal_name_id": n.id}), 422)
    rows = [Product(code=f"B{i}", name="b") for i in range(500)]
    fk_db.add_all(rows)
    fk_db.commit()
    ids = [r.id for r in rows]
    assert _ok(c.put("/api/products/legal-name", json={"product_ids": ids, "legal_name_id": n.id}))["changed"] == 500


def test_link_permissions(fk_db, world, client_as):  # noqa: F811
    n = add_name(fk_db)
    pid = add_product(fk_db, "P1").id
    body = {"product_ids": [pid], "legal_name_id": n.id}
    world.grant("a1", "product", "all", actions=("read", "write"))
    assert client_as(world.actor("a1")).put("/api/products/legal-name", json=body).status_code == 403   # chỉ product.write
    world.grant("a2", "legal_name", "all", actions=("read",))
    world.grant("a2", "product", "all", actions=("read",))
    assert client_as(world.actor("a2")).put("/api/products/legal-name", json=body).status_code == 403   # chỉ legal_name.read
    world.grant("a3", "legal_name", "all", actions=("write",))                                           # KHÔNG có product.write
    world.grant("a3", "product", "all", actions=("read",))
    assert _ok(client_as(world.actor("a3")).put("/api/products/legal-name", json=body))["changed"] == 1


# ── Nhập Excel danh mục (CSV đi cùng đường ghi ORM nên cùng luật) ─────────────────
def test_excel_text_change_on_linked_product_succeeds_with_warning(fk_db):  # noqa: F811
    from test_san_pham_p1_dong_bo_cot_cr809 import _product_wb, _run
    n = add_name(fk_db, "Tên thử L9001")
    add_product(fk_db, "LINKED", name="Có id", legal_name_id=n.id)
    add_product(fk_db, "FREE", name="Không id", legal_name="Chữ cũ")
    rows = [{"code": "LINKED", "name": "Có id", "legal_name": "Chữ khác"},
            {"code": "FREE", "name": "Không id", "legal_name": "Chữ mới"}]
    batch, logs = _run(fk_db, _product_wb(rows))
    assert batch.error_count == 0 and batch.warning_count == 1
    warn = [log for log in logs if log.category == "legal_name_text_kept"]
    assert len(warn) == 1 and warn[0].target_code == "LINKED" and "giữ theo danh mục" in warn[0].message
    fk_db.expire_all()
    got = {p.code: p for p in fk_db.query(Product).all()}
    assert got["LINKED"].legal_name == "Tên thử L9001" and got["LINKED"].legal_name_id == n.id
    assert got["FREE"].legal_name == "Chữ mới" and got["FREE"].legal_name_id is None

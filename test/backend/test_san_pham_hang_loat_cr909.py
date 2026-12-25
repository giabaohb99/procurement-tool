"""duoc-CR-909: đổi trạng thái và xóa nhiều mã đã tick ở danh sách — (S) SQLite."""
import pytest
from sqlalchemy import event

from app.modules.audit.model import AuditLog
from app.modules.product import service
from app.modules.product.model import Product
from app.modules.product.references import list_reference_columns, load_reference_counts
from app.modules.purchase_history.model import PurchaseHistory
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_product, fk_db  # noqa: F401

STATUS, CHECK = "/api/products/bulk/status", "/api/products/bulk/delete-check"


@pytest.fixture
def boss(world, client_as):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read", "write", "delete"))
    return client_as(world.actor("a1"))


def _use(db, code, times=1):
    db.add_all([PurchaseHistory(product_code=code) for _ in range(times)])
    db.commit()


def test_status_changes_every_ticked_product_and_logs_only_real_changes(boss, fk_db):  # noqa: F811
    a, b, other = (add_product(fk_db, c) for c in ("A1", "B1", "C1"))
    assert boss.post(STATUS, json={"ids": [a.id], "biz_status": 3, "note": "Cũ"}).status_code == 200
    res = boss.post(STATUS, json={"ids": [a.id, b.id, b.id, 999999], "biz_status": 3, "note": " Hết bán "})
    assert res.status_code == 200, res.text
    assert res.json()["data"] == {"changed": 1, "unchanged": 1}
    fk_db.expire_all()
    assert [(fk_db.get(Product, p.id).biz_status, fk_db.get(Product, p.id).is_active) for p in (a, b, other)] == [
        (3, False), (3, False), (1, True)]
    logs = fk_db.query(AuditLog).filter_by(entity="product", action="product_status", entity_id=b.id).all()
    assert len(logs) == 1 and logs[0].message.endswith("Ghi chú: Hết bán")


def test_worse_status_without_a_reason_changes_nothing(boss, fk_db):  # noqa: F811
    items = [add_product(fk_db, c) for c in ("A1", "B1")]
    res = boss.post(STATUS, json={"ids": [p.id for p in items], "biz_status": 2, "note": "  "})
    assert res.status_code == 400 and "ghi chú" in res.json()["error"]["message"]
    fk_db.expire_all()
    assert {p.biz_status for p in fk_db.query(Product).all()} == {1}
    assert fk_db.query(AuditLog).filter_by(action="product_status").count() == 0


@pytest.mark.parametrize("url,extra", [(STATUS, {"biz_status": 1}), (CHECK, {})])
def test_bad_id_lists_are_rejected(boss, url, extra):
    assert boss.post(url, json={"ids": [], **extra}).status_code == 422
    assert boss.post(url, json={"ids": list(range(1, 502)), **extra}).status_code == 422
    assert boss.post(url, json={"ids": [999999], **extra}).status_code == 404


def test_delete_check_splits_free_and_used_products_without_deleting(boss, fk_db):  # noqa: F811
    free, used = add_product(fk_db, "A1"), add_product(fk_db, "B1")
    _use(fk_db, "B1", 2)
    data = boss.post(CHECK, json={"ids": [used.id, free.id]}).json()["data"]
    assert data == {"deletable": [{"id": free.id, "code": "A1"}],
                    "blocked": [{"id": used.id, "code": "B1", "reason": "2 lịch sử mua hàng"}]}
    assert fk_db.query(Product).count() == 2
    res = boss.delete("/api/products", params={"ids": f"{free.id},{used.id}"})      # xóa thật vẫn chặn cả lô nếu lọt mã đang dùng
    assert res.status_code == 400 and '"B1"' in res.json()["error"]["message"]
    assert fk_db.query(Product).count() == 2
    assert boss.delete("/api/products", params={"ids": str(free.id)}).status_code == 200
    assert [p.code for p in fk_db.query(Product).all()] == ["B1"]


def test_actions_need_their_own_permission(world, client_as, fk_db):  # noqa: F811
    p = add_product(fk_db, "A1")
    world.grant("a2", "product", "all", actions=("read", "export"))
    c = client_as(world.actor("a2"))
    assert c.post(STATUS, json={"ids": [p.id], "biz_status": 1}).status_code == 403
    assert c.post(CHECK, json={"ids": [p.id]}).status_code == 403


def test_batch_count_matches_the_single_count_with_a_fixed_number_of_queries(fk_db):  # noqa: F811
    items = [add_product(fk_db, f"P{i}") for i in range(12)]
    for i, p in enumerate(items[:5]):
        _use(fk_db, p.code, i + 1)
    ids = [p.id for p in items]
    seen = []
    engine = fk_db.get_bind()
    event.listen(engine, "before_cursor_execute", lambda *a: seen.append(a[2]))
    batch = load_reference_counts(fk_db, ids)
    assert len(seen) == len(list_reference_columns())
    assert batch == {p.id: refs for p in items if (refs := service.count_references(fk_db, p.code))}

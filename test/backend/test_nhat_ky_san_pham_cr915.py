"""duoc-CR-915 (A9): `/api/audit-logs?entity__in=` cho màn *Nhật ký sản phẩm*.

Hỏi nhiều đối tượng một lượt không được rộng hơn hỏi từng cái: đối tượng không đọc được thì vắng mặt, không đọc được cái nào thì
403, phạm vi từng dòng và phần che câu bị gác (CR-816) giữ nguyên.
"""
from quyen_tab_san_pham_cr927 import grant_with_tabs
import pytest
from sqlalchemy import event

from app.modules.audit.model import AuditLog
from app.modules.product.model import Product, ProductBrand
from hdld_factory import client_as  # noqa: F401
from test_va_nhat_ky_thao_tac import make_two_contracts, read_logs

ALL_ENTITIES = "product,bom,legal_name,product_brand,attribute,attribute_template,attribute_section,item_group,unit"


def _seed(db):
    for entity, action, message in (
        ("product", "update", "Sửa mã P1"), ("product", "product_supplier_code", "Đổi mã A-001 của NGC9001"),
        ("bom", "bom_change", "Sửa bản B1"), ("bom", "formula_view", "Xem B1"),
        ("legal_name", "legal_change", "Thêm giấy số GIẢ-915"), ("product_brand", "create", "Tạo thương hiệu T1"),
        ("attribute", "attribute_change", "Đổi cổ chai"), ("auth", "login", "Đăng nhập"), ("employee", "update", "Sửa hồ sơ"),
    ):
        db.add(AuditLog(entity=entity, entity_id=5, action=action, message=message, created_by=1))
    db.commit()


def _get(client, expect=200, **params):
    res = client.get("/api/audit-logs", params=params)
    assert res.status_code == expect, res.text
    return res.json().get("data")


def test_only_readable_entities_come_back(db, world, client_as):  # noqa: F811
    _seed(db)
    grant_with_tabs(world, "a1", product=("read",))
    c = client_as(world.actor("a1"))
    page = _get(c, entity__in=ALL_ENTITIES, page=1)
    assert {r["entity"] for r in page["items"]} == {"product", "product_brand", "attribute"}
    assert page["total"] == len(page["items"]) == 4
    #  Kẹp thêm đối tượng lạ hay đối tượng kỹ thuật cũng không lộ ra gì.
    assert {r["entity"] for r in _get(c, entity__in="product,auth,employee,xyz")} == {"product"}


def test_no_readable_entity_is_403(db, world, client_as):  # noqa: F811
    _seed(db)
    grant_with_tabs(world, "a1", product=("read",))
    c = client_as(world.actor("a1"))
    _get(c, 403, entity__in="bom,legal_name")
    _get(c, 403, entity__in="auth")
    _get(client_as(world.actor("a2")), 403, entity__in=ALL_ENTITIES)


def test_gated_messages_stay_masked_and_unsearchable(db, world, client_as):  # noqa: F811
    _seed(db)
    grant_with_tabs(world, "a1", product=("read",))
    world.grant("a2", "setting", "all", actions=("read",))            # xem toàn hệ nhưng thiếu cổng riêng
    for key in ("a1", "a2"):
        c = client_as(world.actor(key))
        text = " ".join(r["message"] for r in _get(c, entity__in=ALL_ENTITIES))
        assert "NGC9001" not in text and "GIẢ-915" not in text
        assert _get(c, entity__in=ALL_ENTITIES, search="A-001") == []


def test_admin_sees_requested_entities_only(db, world, client_as):  # noqa: F811
    _seed(db)
    world.grant("a1", "audit", "all", actions=("read",))
    rows = _get(client_as(world.actor("a1")), entity__in=ALL_ENTITIES)
    assert {r["entity"] for r in rows} == {"product", "bom", "legal_name", "product_brand", "attribute"}


def test_formula_views_hidden_until_asked(db, world, client_as):  # noqa: F811
    _seed(db)
    grant_with_tabs(world, "a1", bom=("read",))
    c = client_as(world.actor("a1"))
    assert [r["action"] for r in _get(c, entity__in="bom")] == ["bom_change"]
    assert [r["action"] for r in _get(c, entity__in="bom", action="formula_view")] == ["formula_view"]


def test_row_scope_applies_to_its_own_entity_only(db, world, client_as):  # noqa: F811
    """Hợp đồng lọc theo dòng: hỏi chung với sản phẩm phải ra đúng những dòng hợp đồng như khi hỏi riêng."""
    make_two_contracts(world)
    _seed(db)
    actor = world.grant("a1", "contract", scope="own", actions=("read",))
    grant_with_tabs(world, "a1", product=("read",))
    alone = {r["id"] for r in read_logs(db, actor.user, entity="contract")}
    everything = {r.id for r in db.query(AuditLog).filter(AuditLog.entity == "contract")}
    mixed = _get(client_as(actor), entity__in="contract,product")
    assert {r["id"] for r in mixed if r["entity"] == "contract"} == alone
    assert alone < everything                                         # phạm vi thật sự có cắt
    assert any(r["entity"] == "product" for r in mixed)


@pytest.mark.parametrize("params", [
    {"entity__in": " , ,"}, {"entity__in": ",".join(f"e{i}" for i in range(21))}, {"entity__in": "a" * 501},
    {"entity__in": "product", "entity": "bom"}, {"entity__in": "product", "entity_id": 5},
])
def test_bad_lists_are_422(world, client_as, params):  # noqa: F811
    world.grant("a1", "audit", "all", actions=("read",))
    _get(client_as(world.actor("a1")), 422, **params)


# ── Nhãn bản ghi ────────────────────────────────────────────────────────────────
def _log(db, entity, entity_id, action="update"):
    db.add(AuditLog(entity=entity, entity_id=entity_id, action=action, message="", created_by=1))


def _product(db, n):
    p = Product(code=f"SP915{n}", name=f"Mã thử {n}")
    db.add(p)
    db.flush()
    return p


def test_rows_carry_record_label_and_blank_when_gone(db, world, client_as):  # noqa: F811
    p = _product(db, 1)
    same = ProductBrand(code="AZIN", name="AZIN")
    db.add(same)
    db.flush()
    _log(db, "product", p.id)
    _log(db, "product", 999_999, "delete")
    _log(db, "product_brand", same.id)
    db.commit()
    grant_with_tabs(world, "a1", product=("read",))
    c = client_as(world.actor("a1"))
    labels = {(r["entity"], r["entity_id"]): r["entity_label"] for r in _get(c, entity__in=ALL_ENTITIES, page=1)["items"]}
    assert labels == {("product", p.id): "SP9151 · Mã thử 1", ("product", 999_999): "", ("product_brand", same.id): "AZIN"}
    assert _get(c, entity="product", entity_id=p.id)[0]["entity_label"] == ""      # hỏi một đối tượng thì không tra


def test_system_reader_without_product_read_gets_no_label(db, world, client_as):  # noqa: F811
    p = _product(db, 2)
    _log(db, "product", p.id)
    db.commit()
    world.grant("a1", "setting", "all", actions=("read",))
    rows = _get(client_as(world.actor("a1")), entity__in="product")
    assert [r["entity_label"] for r in rows] == [""]


def test_label_query_count_does_not_grow_with_rows(db, world, client_as):  # noqa: F811
    grant_with_tabs(world, "a1", product=("read",))
    c = client_as(world.actor("a1"))
    hits = []

    def listener(_conn, _cur, statement, *_):
        if "FROM tab_product " in statement.replace("\n", " ") + " ":
            hits.append(statement)

    def count(rows):
        start = db.query(Product).count()
        for n in range(rows):
            _log(db, "product", _product(db, f"-{start}-{n}").id)
        db.commit()
        hits.clear()
        event.listen(db.get_bind(), "before_cursor_execute", listener)
        try:
            items = _get(c, entity__in="product,product_brand", page=1, page_size=100)["items"]
        finally:
            event.remove(db.get_bind(), "before_cursor_execute", listener)
        assert all(r["entity_label"] for r in items)
        return len(hits)

    assert count(2) == count(30) == 1

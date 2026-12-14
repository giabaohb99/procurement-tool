"""duoc-CR-823 bước 5: bộ đệm đọc danh mục có phiên bản (`core/catalog_read_cache.py`). Redis giả trong bộ nhớ, đồng hồ giả để
thử TTL. Ca chính: ghi xong đọc thấy MỚI, hai người khác quyền không lẫn, TTL, Redis chết không lỗi, không đệm thứ không được đệm."""
import re
from pathlib import Path

import pytest
from sqlalchemy import text

from app.core import catalog_read_cache as cache
from app.modules.catalog.model import Unit
from app.modules.supplier.model import Supplier
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_brand, add_group, add_unit

BACKEND = next(p for p in (Path(__file__).resolve().parents[2] / "backend", Path(__file__).resolve().parents[2]) if (p / "app").exists())


class FakeRedis:
    """Chỉ phần `get / set(ex) / incr`; `now` là đồng hồ giả để thử hết hạn."""

    def __init__(self):
        self.data: dict[str, tuple[str, float | None]] = {}
        self.now = 0.0
        self.reads = 0

    def get(self, key):
        self.reads += 1
        item = self.data.get(key)
        if item is None or (item[1] is not None and item[1] <= self.now):
            return None
        return item[0]

    def set(self, key, value, ex=None):
        self.data[key] = (value, self.now + ex if ex else None)

    def incr(self, key):
        cur = int(self.get(key) or 0) + 1
        self.data[key] = (str(cur), None)
        return cur


class DeadRedis:
    def __getattr__(self, name):
        def boom(*a, **k):
            raise ConnectionError("Redis chết")
        return boom


@pytest.fixture(autouse=True)
def _reset_breaker(monkeypatch):
    monkeypatch.setattr(cache, "_down_until", 0.0)


@pytest.fixture
def redis_fake(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(cache, "_client", lambda: fake)
    monkeypatch.setattr(cache, "_enabled", lambda db: True)
    return fake


def _client(world, client_as, key="a1", entities=("unit", "item_group", "product", "supplier")):  # noqa: F811
    for entity in entities:
        world.grant(key, entity, "all", actions=("read",))
    return client_as(world.actor(key))


def _names(res):
    assert res.status_code == 200, res.text
    return [r["name"] for r in res.json()["data"]["items"]]


def test_unit_list_is_cached_then_fresh_after_orm_write(db, world, client_as, redis_fake):  # noqa: F811
    add_unit(db, "Kg")
    c = _client(world, client_as)
    assert _names(c.get("/api/units?page_size=50")) == ["Kg"]
    db.execute(text("UPDATE tab_unit SET name = 'Raw'"))
    db.commit()
    assert _names(c.get("/api/units?page_size=50")) == ["Kg"]                  # SQL thô không qua sự kiện: còn HIT (lưới là TTL)
    add_unit(db, "Lít")                                                        # ghi bằng ORM: tăng phiên bản
    assert sorted(_names(c.get("/api/units?page_size=50"))) == ["Lít", "Raw"]


def test_update_and_delete_bump_version(db, world, client_as, redis_fake):  # noqa: F811
    unit = add_unit(db, "Kg")
    c = _client(world, client_as)
    assert _names(c.get("/api/units?page_size=50")) == ["Kg"]
    unit.name = "Kilogam"
    db.commit()
    assert _names(c.get("/api/units?page_size=50")) == ["Kilogam"]
    db.delete(unit)
    db.commit()
    assert _names(c.get("/api/units?page_size=50")) == []


def test_bulk_update_bumps_version(db, world, client_as, redis_fake):  # noqa: F811
    add_unit(db, "Kg")
    c = _client(world, client_as)
    assert _names(c.get("/api/units?page_size=50")) == ["Kg"]
    db.query(Unit).update({"name": "Đổi hàng loạt"})
    db.commit()
    assert _names(c.get("/api/units?page_size=50")) == ["Đổi hàng loạt"]


def test_rollback_does_not_bump(db, world, client_as, redis_fake):  # noqa: F811
    add_unit(db, "Kg")
    c = _client(world, client_as)
    c.get("/api/units?page_size=50")
    before = redis_fake.data.get("catalog_cache:ver:unit")
    db.add(Unit(code="RB", name="Hủy", is_active=True))
    db.flush()
    db.rollback()
    assert redis_fake.data.get("catalog_cache:ver:unit") == before


def test_ttl_expires_entry(db, world, client_as, redis_fake):  # noqa: F811
    add_unit(db, "Kg")
    c = _client(world, client_as)
    assert _names(c.get("/api/units?page_size=50")) == ["Kg"]
    db.execute(text("UPDATE tab_unit SET name = 'Raw'"))
    db.commit()
    redis_fake.now += cache.TTL - 1
    assert _names(c.get("/api/units?page_size=50")) == ["Kg"]
    redis_fake.now += 2
    assert _names(c.get("/api/units?page_size=50")) == ["Raw"]


def test_different_params_do_not_share_entry(db, world, client_as, redis_fake):  # noqa: F811
    add_unit(db, "Kg")
    add_unit(db, "Lít")
    c = _client(world, client_as)
    assert len(_names(c.get("/api/units?page_size=1"))) == 1
    assert len(_names(c.get("/api/units?page_size=50"))) == 2
    assert _names(c.get("/api/units?name=Lít&page_size=50")) == ["Lít"]


def test_user_without_permission_still_gets_403_when_cache_is_warm(db, world, client_as, redis_fake):  # noqa: F811
    add_unit(db, "Kg")
    allowed = _client(world, client_as, "a1")
    denied = client_as(world.actor("a2"))                                      # không có quyền nào
    assert _names(allowed.get("/api/units?page_size=50")) == ["Kg"]
    assert _names(allowed.get("/api/units?page_size=50")) == ["Kg"]            # HIT
    assert denied.get("/api/units?page_size=50").status_code == 403


def test_two_users_with_different_permissions_get_own_answers(db, world, client_as, redis_fake):  # noqa: F811
    """a1 đọc được đơn vị, a2 chỉ đọc được phân loại: cùng đệm ấm, mỗi người chỉ thấy đường mình có quyền."""
    add_unit(db, "Kg")
    add_group(db, "Chai", "PLO1")
    a1 = _client(world, client_as, "a1", entities=("unit",))
    a2 = _client(world, client_as, "a2", entities=("item_group",))
    assert _names(a1.get("/api/units?page_size=50")) == ["Kg"]
    assert _names(a2.get("/api/item-groups?page_size=50")) == ["Chai"]
    assert a1.get("/api/item-groups?page_size=50").status_code == 403
    assert a2.get("/api/units?page_size=50").status_code == 403


def test_non_public_entity_is_never_cached(redis_fake):
    for entity in ("purchase_request", "purchase_order", "employee"):
        assert cache.is_cacheable_entity(entity) is False
    for entity in ("unit", "item_group", "product", "supplier"):
        assert cache.is_cacheable_entity(entity) is True


def test_dead_redis_reads_and_writes_without_error(db, world, client_as, monkeypatch):  # noqa: F811
    monkeypatch.setattr(cache, "_client", lambda: DeadRedis())
    monkeypatch.setattr(cache, "_enabled", lambda db: True)
    add_unit(db, "Kg")                                                         # ghi: bump hỏng nhưng không ném
    c = _client(world, client_as)
    assert _names(c.get("/api/units?page_size=50")) == ["Kg"]
    add_unit(db, "Lít")
    assert sorted(_names(c.get("/api/units?page_size=50"))) == ["Kg", "Lít"]


def test_dead_redis_is_skipped_for_cooldown(db, world, client_as, monkeypatch):  # noqa: F811
    """Redis hỏng một lần thì lời gọi sau không thử lại trong `_COOLDOWN` giây (khỏi chờ timeout mỗi lượt)."""
    calls = []

    def dead_client():
        calls.append(1)
        return DeadRedis()
    monkeypatch.setattr(cache, "_client", dead_client)
    monkeypatch.setattr(cache, "_enabled", lambda db: True)
    add_unit(db, "Kg")
    c = _client(world, client_as)
    for _ in range(4):
        assert _names(c.get("/api/units?page_size=50")) == ["Kg"]
    assert len(calls) <= 2                                                     # một lần lúc ghi + tối đa một lần lúc đọc, rồi nghỉ


def test_cache_off_on_sqlite_without_patch(db, world, client_as, monkeypatch):  # noqa: F811
    """Không vá `_enabled`: SQLite của bộ test không bao giờ đệm (khỏi trả dữ liệu bài trước)."""
    fake = FakeRedis()
    monkeypatch.setattr(cache, "_client", lambda: fake)
    add_unit(db, "Kg")
    c = _client(world, client_as)
    fake.reads = 0
    assert _names(c.get("/api/units?page_size=50")) == ["Kg"]
    assert fake.reads == 0 and not [k for k in fake.data if not k.startswith("catalog_cache:ver:")]   # đường đọc không chạm Redis
    assert db.get_bind().dialect.name == "sqlite"


def test_item_group_brand_attribute_supplier_lists_cached_and_invalidated(db, world, client_as, redis_fake):  # noqa: F811
    add_group(db, "Chai", "PLO1")
    add_brand(db, "B1", "Brand 1")
    db.add(Supplier(code="S1", name="NCC 1"))
    db.commit()
    c = _client(world, client_as)
    assert _names(c.get("/api/item-groups?page_size=50")) == ["Chai"]
    assert _names(c.get("/api/product-brands?page_size=50")) == ["Brand 1"]
    assert _names(c.get("/api/suppliers?page_size=50")) == ["NCC 1"]
    add_group(db, "Nắp", "PLO2")
    add_brand(db, "B2", "Brand 2")
    db.add(Supplier(code="S2", name="NCC 2"))
    db.commit()
    assert sorted(_names(c.get("/api/item-groups?page_size=50"))) == ["Chai", "Nắp"]
    assert sorted(_names(c.get("/api/product-brands?page_size=50"))) == ["Brand 1", "Brand 2"]
    assert sorted(_names(c.get("/api/suppliers?page_size=50"))) == ["NCC 1", "NCC 2"]


def test_attributes_list_fresh_after_option_added_via_api(db, world, client_as, redis_fake):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read", "write", "approve", "create"))
    c = client_as(world.actor("a1"))
    made = c.post("/api/attributes", json={"code": "mau_cr823", "name": "Màu CR823", "data_type": 4})
    assert made.status_code in (200, 201), made.text
    attr_id = made.json()["data"]["id"]
    first = c.get("/api/attributes").json()["data"]["items"]
    assert [len(a["options"]) for a in first if a["id"] == attr_id] == [0]
    assert c.get("/api/attributes").json()["data"]["items"] == first             # HIT
    added = c.post(f"/api/attributes/{attr_id}/options", json={"label": "Đỏ"})
    assert added.status_code in (200, 201), added.text
    after = c.get("/api/attributes").json()["data"]["items"]
    assert [len(a["options"]) for a in after if a["id"] == attr_id] == [1]


# ── Bài canh: thứ KHÔNG được đệm ─────────────────────────────────────────────────
@pytest.mark.parametrize("rel", [
    "app/modules/bom", "app/modules/product_history", "app/modules/formula_view_session", "app/modules/allowed_processor",
    "app/modules/product_supplier_code", "app/modules/legal_name",
])
def test_formula_view_and_permission_dependent_modules_never_use_the_cache(rel):
    """Thẻ, chi tiết bản, bung lượng, where-used, lịch sử, thống kê xem công thức, nơi được phép phụ thuộc quyền / ghi dấu xem."""
    offenders = [str(p.relative_to(BACKEND)) for p in (BACKEND / rel).rglob("*.py")
                 if re.search(r"catalog_read_cache", p.read_text(encoding="utf-8"))]
    assert offenders == [], offenders


def test_product_list_and_card_routes_do_not_use_the_cache():
    for rel in ("app/modules/product/controller.py", "app/modules/product/service.py"):
        assert "catalog_read_cache" not in (BACKEND / rel).read_text(encoding="utf-8")


# ── Rà mã: SAVEPOINT, tham số lạ, tab_unit, client dùng chung ───────────────────────
def _ver(fake, group="unit"):
    return fake.data.get(f"catalog_cache:ver:{group}")


def test_releasing_savepoint_does_not_bump_but_root_commit_does(db, redis_fake):  # noqa: F811
    db.commit()
    nested = db.begin_nested()
    db.add(Unit(code="SP1", name="Trong savepoint", is_active=True, symbol="s"))
    db.flush()
    nested.commit()                                    # nhả savepoint: dữ liệu chưa ghi thật
    assert _ver(redis_fake) is None
    db.commit()                                        # commit gốc
    assert _ver(redis_fake) == ("1", None)


def test_savepoint_rollback_keeps_marks_of_outer_writes(db, redis_fake):  # noqa: F811
    db.add(Unit(code="OUT1", name="Ngoài savepoint", is_active=True, symbol="o"))
    db.flush()
    nested = db.begin_nested()
    nested.rollback()                                  # hủy savepoint rỗng không được xóa dấu của phần đã ghi ở ngoài
    assert _ver(redis_fake) is None
    db.commit()
    assert _ver(redis_fake) == ("1", None)


def test_savepoint_rollback_then_root_rollback_leaves_no_mark(db, redis_fake):  # noqa: F811
    nested = db.begin_nested()
    db.add(Unit(code="SP2", name="Sẽ hủy", is_active=True, symbol="s"))
    db.flush()
    nested.rollback()
    db.rollback()
    db.commit()
    assert _ver(redis_fake) is None


def test_unknown_params_share_cache_key_but_filters_do_not(db, world, client_as, redis_fake):  # noqa: F811
    add_unit(db, "Kg")
    add_unit(db, "Lít")
    c = _client(world, client_as)
    for junk in range(5):
        c.get(f"/api/units?page_size=50&zzjunk={junk}&utm=a{junk}")
    keys = [k for k in redis_fake.data if k.startswith("catalog_cache:unit:")]
    assert len(keys) == 1                              # tham số lạ không sinh khóa mới
    assert _names(c.get("/api/units?page_size=50&name=Lít")) == ["Lít"]
    assert len([k for k in redis_fake.data if k.startswith("catalog_cache:unit:")]) == 2


def test_unit_write_also_bumps_attribute_cache(db, redis_fake):  # noqa: F811
    add_unit(db, "Kg")
    assert _ver(redis_fake, "attribute") == ("1", None) and _ver(redis_fake) == ("1", None)


def test_redis_client_is_shared_not_rebuilt_each_call(monkeypatch):
    built = []

    class Fake:
        @classmethod
        def from_url(cls, *a, **k):
            built.append(1)
            return cls()
    import redis
    monkeypatch.setattr(redis, "Redis", Fake)
    monkeypatch.setattr(cache, "_shared_client", None)
    assert cache._client() is cache._client()
    assert built == [1]

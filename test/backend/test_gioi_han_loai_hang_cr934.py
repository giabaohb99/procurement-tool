"""duoc-CR-934: ô *Chỉ xem loại hàng* của từng người: danh mục sản phẩm, các tab của mã và định mức chỉ còn các loại hàng được chọn.

Mẫu có đủ loại: `hh` thành phẩm, `btpr` bán thành phẩm, `cht` vật tư bao bì, `nlt1` nguyên liệu. Người thử `a1` chỉ được xem vật tư bao bì.
"""
from types import SimpleNamespace

import pytest

from app.core.auth import get_perm_profile, perm_cache_clear
from app.core.item_role_limit import ITEM_ROLE_DIM, ensure_no_item_role_limit, list_allowed_item_roles
from app.core.product_codes import ItemRole
from app.modules.assistant.tools.base import ToolContext
from app.modules.assistant.tools.catalog import product_purchase_history, product_search, recent_purchases
from app.modules.product.model import Product
from app.modules.purchase_history.model import PurchaseHistory
from app.modules.user import service as user_service
from app.modules.user.model import UserRole, UserScope
from app.modules.user.schema import ScopeUpdate
from san_pham_p4_api_cr814 import client_as, data, fk_db, no_sync  # noqa: F401
from san_pham_p4_factory_cr814 import build_sample

FULL = ("read", "create", "write", "delete", "approve", "export", "import")
TABS = ("product_purchase_history", "product_history", "product_supplier_code", "product_file", "bom_where_used", "bom", "bom_material", "bom_formula")
PACK, RAW, FINISHED = int(ItemRole.PACKAGING), int(ItemRole.MATERIAL), int(ItemRole.FINISHED)


@pytest.fixture
def env(fk_db, world):  # noqa: F811
    s = build_sample(fk_db)
    for p in (s.p.cht, s.p.hh):
        fk_db.add(PurchaseHistory(product_code=p.code, product_name=p.name, price=1000, qty_order=1, order_date="2026-12-01"))
    fk_db.commit()
    return SimpleNamespace(s=s, p=s.p, db=fk_db, world=world, user=world.actor("a1").user)


def _grant(env, *entities, roles=()):
    """Mỗi khóa là một vai trò của `a1`; `roles` là loại hàng khai cho vai trò đó."""
    for entity in entities:
        env.world.grant("a1", entity, "all", actions=FULL)
        role_id = env.db.query(UserRole.role_id).filter(UserRole.user_id == env.user.id).order_by(UserRole.id.desc()).first()[0]
        for role in roles:
            env.db.add(UserScope(user_id=env.user.id, role_id=role_id, dim=ITEM_ROLE_DIM, value=str(role)))
    env.db.commit()
    perm_cache_clear(env.user.id)


@pytest.fixture
def limited(env, client_as):  # noqa: F811
    _grant(env, "product", *TABS, roles=(PACK,))
    return client_as(env.world.actor("a1"))


ALL_ROLES = {"item_role": "0,1,2,3,4,5", "page_size": 200}


def _roles_in(client, **params):
    return {r["item_role"] for r in data(client.get("/api/products", params={**ALL_ROLES, **params}))["items"]}


# ── Danh mục mã ─────────────────────────────────────────────────────────────────
def test_list_and_detail_only_show_the_chosen_types(env, limited):
    assert _roles_in(limited) == {PACK}
    assert limited.get(f"/api/products/{env.p.cht.id}").status_code == 200
    for hidden in (env.p.hh, env.p.btpr, env.p.nlt1):
        res = limited.get(f"/api/products/{hidden.id}")
        assert res.status_code == 404 and hidden.code not in res.text


def test_no_limit_means_everything(env, client_as):  # noqa: F811
    _grant(env, "product")
    client = client_as(env.world.actor("a1"))
    assert {PACK, RAW, FINISHED} <= _roles_in(client)
    assert client.get(f"/api/products/{env.p.hh.id}").status_code == 200


def test_another_role_without_a_limit_opens_everything(env, limited):
    _grant(env, "product")
    assert {PACK, RAW, FINISHED} <= _roles_in(limited)


def test_two_limited_roles_add_up(env, limited):
    _grant(env, "product", roles=(RAW,))
    assert _roles_in(limited) == {PACK, RAW}


def test_a_broken_value_blocks_instead_of_opening(env, client_as):  # noqa: F811
    _grant(env, "product", roles=("abc",))
    assert _roles_in(client_as(env.world.actor("a1"))) == set()


def test_writes_stay_inside_the_limit(env, limited):
    hidden, shown = env.p.hh.id, env.p.cht.id
    assert limited.patch(f"/api/products/{hidden}", json={"name": "x"}).status_code == 404
    assert limited.delete(f"/api/products/{hidden}").status_code == 404
    assert limited.post(f"/api/products/{hidden}/status", json={"design_status": 1}).status_code == 404
    assert limited.patch(f"/api/products/{shown}", json={"item_role": FINISHED}).status_code == 403
    assert limited.patch(f"/api/products/{shown}", json={"name": "Chai mới"}).status_code == 200
    assert env.db.get(Product, shown).item_role == PACK
    body = {"code": "TPMOI1", "name": "Thành phẩm mới", "unit": "Cái", "item_role": FINISHED}
    assert limited.post("/api/products", json=body).status_code == 403
    assert env.db.query(Product).filter(Product.code == "TPMOI1").count() == 0


def test_catalog_file_import_is_closed_for_a_limited_person(env, limited):
    res = limited.post("/api/products/import/csv", files={"file": ("a.csv", "Mã,Tên\nX1,Y".encode(), "text/csv")})
    assert res.status_code == 403
    _grant(env, "product")
    ensure_no_item_role_limit(get_perm_profile(env.db, env.user))


# ── Các tab của mã ──────────────────────────────────────────────────────────────
def test_every_tab_of_a_hidden_product_is_closed(env, limited):
    pid, code = env.p.hh.id, env.p.hh.code
    urls = [f"/api/products/{pid}/section-summary", f"/api/products/{pid}/card", f"/api/products/{pid}/attributes",
            f"/api/products/{pid}/bom-label-check", f"/api/products/{code}/purchase-history", f"/api/products/{code}/purchase-history/filters",
            f"/api/product-history?object=product&id={pid}"]
    got = {url: limited.get(url).status_code for url in urls}
    assert set(got.values()) == {404}, got
    assert limited.get(f"/api/attachments?entity=product_artwork&entity_id={pid}").status_code == 403


def test_tabs_of_a_shown_product_still_open(env, limited):
    pid, code = env.p.cht.id, env.p.cht.code
    for url in (f"/api/products/{pid}/section-summary", f"/api/products/{pid}/card", f"/api/products/{pid}/bom-label-check",
                f"/api/product-history?object=product&id={pid}", f"/api/attachments?entity=product_artwork&entity_id={pid}"):
        assert limited.get(url).status_code == 200, url
    assert data(limited.get(f"/api/products/{code}/purchase-history"))["total"] == 1


# ── Định mức ────────────────────────────────────────────────────────────────────
def test_boms_follow_the_type_of_their_product(env, limited):
    assert data(limited.get("/api/boms"))["total"] == 0
    assert limited.get(f"/api/boms/{env.s.hh.id}").status_code == 404
    assert limited.post("/api/boms", json={"product_id": env.p.hh.id, "base_qty": 1}).status_code == 404
    assert data(limited.get("/api/boms/where-used", params={"component_id": env.p.cht.id}))["total"] == 0


def test_own_scope_can_still_start_a_bom_for_a_product_made_by_someone_else(env, client_as):  # noqa: F811
    env.world.grant("a1", "bom", "own", actions=FULL)
    res = client_as(env.world.actor("a1")).post("/api/boms", json={"product_id": env.p.hh.id, "base_qty": 1})
    assert res.status_code == 201, res.text


# ── Trợ lý ──────────────────────────────────────────────────────────────────────
def test_assistant_tools_follow_the_limit(env, limited):
    ctx = ToolContext(db=env.db, user=env.user)
    assert product_search(ctx, {"keyword": env.p.nlt1.code})["items"] == []
    assert product_search(ctx, {"keyword": env.p.cht.code})["items"]
    assert product_search(ctx, {"keyword": env.p.hh.code})["items"] == []          # duoc-CR-946: AI tìm cả thành phẩm, giới hạn vẫn áp
    assert env.p.hh.code not in str(recent_purchases(ctx, {})["items"])
    assert "items" not in product_purchase_history(ctx, {"product_code": env.p.hh.code})
    assert product_purchase_history(ctx, {"product_code": env.p.cht.code})["total"] == 1


# ── Lưu phạm vi ─────────────────────────────────────────────────────────────────
def test_saving_scope_keeps_the_limit_when_the_old_screen_does_not_send_it(env, limited):
    rid = env.db.query(UserRole.role_id).filter(UserRole.user_id == env.user.id).order_by(UserRole.id).first()[0]

    def save(**kw):
        user_service.set_user_scope(env.db, env.user.id, rid, ScopeUpdate(**kw), env.user.id)
        return user_service.get_user_scope(env.db, env.user.id, rid)["item_roles"]

    assert save(item_roles=[RAW, RAW, PACK]) == [RAW, PACK]
    assert list_allowed_item_roles(get_perm_profile(env.db, env.user), "product", "read") == {RAW, PACK}
    assert save(companies=[env.world.co["A"]]) == [RAW, PACK]
    assert save(item_roles=[]) == []
    assert list_allowed_item_roles(get_perm_profile(env.db, env.user), "product", "read") is None


def test_unknown_type_is_refused_by_the_schema():
    with pytest.raises(ValueError):
        ScopeUpdate(item_roles=[99])

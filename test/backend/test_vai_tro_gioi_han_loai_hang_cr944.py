"""duoc-CR-944: giới hạn loại hàng ghi ngay trên vai trò; vai *Sản phẩm — Xem thông tin thành phẩm* tick là chỉ thấy thành phẩm."""
import pytest

from app import seed
from app.core.auth import get_perm_profile, perm_cache_clear
from app.core.item_role_limit import ITEM_ROLE_DIM, list_allowed_item_roles, parse_role_limit
from app.core.product_codes import ItemRole
from app.modules.role.model import Role
from app.modules.user.model import UserRole, UserScope
from san_pham_p4_api_cr814 import client_as, data, fk_db, no_sync  # noqa: F401
from san_pham_p4_factory_cr814 import build_sample

CODE = "product_finished_info_viewer"
ALL = {"item_role": "0,1,2,3,4,5", "page_size": 200}
PACK, FINISHED = int(ItemRole.PACKAGING), int(ItemRole.FINISHED)


@pytest.fixture
def sample(fk_db):  # noqa: F811
    s = build_sample(fk_db)
    seed.seed_standard_roles(fk_db)
    return s


def _assign(db, world, *codes):
    """Gán đúng các vai trò do seed tạo ra cho `a2`."""
    actor = world.actor("a2")
    db.query(UserRole).filter(UserRole.user_id == actor.user.id).delete()
    for (rid,) in db.query(Role.id).filter(Role.code.in_(codes)):
        db.add(UserRole(user_id=actor.user.id, role_id=rid))
    db.commit()
    perm_cache_clear(actor.user.id)
    return actor


def _roles_in(client):
    return {r["item_role"] for r in data(client.get("/api/products", params=ALL))["items"]}


@pytest.mark.parametrize("text, expected", [("", None), (None, None), (" , ", None), ("4", {4}), (" 3, 4 ,4", {3, 4}),
                                            ("abc", set()), ("99", set()), ("-1", set()), ("4,abc", {4})])
def test_broken_limit_blocks_instead_of_opening(text, expected):
    assert parse_role_limit(text) == expected


def test_role_shows_finished_goods_only(sample, fk_db, world, client_as):  # noqa: F811
    client = client_as(_assign(fk_db, world, CODE))
    assert _roles_in(client) == {FINISHED}
    assert client.get(f"/api/products/{sample.p.hh.id}").status_code == 200
    for hidden in (sample.p.btpr, sample.p.cht, sample.p.nlt1):
        res = client.get(f"/api/products/{hidden.id}")
        assert res.status_code == 404 and hidden.code not in res.text
    assert client.get(f"/api/boms?product_id={sample.p.hh.id}").status_code == 403
    assert client.patch(f"/api/products/{sample.p.hh.id}", json={"name": "x"}).status_code == 403


def test_limit_stays_on_its_own_role(sample, fk_db, world, client_as):  # noqa: F811
    """Vai định mức không giới hạn thì vẫn mở được định mức của bán thành phẩm, mà danh mục mã vẫn chỉ có thành phẩm."""
    client = client_as(_assign(fk_db, world, CODE, "product_formula_viewer"))
    assert _roles_in(client) == {FINISHED}
    assert data(client.get(f"/api/boms?product_id={sample.p.btpr.id}"))["items"]


def test_holding_the_general_role_too_shows_every_type(sample, fk_db, world, client_as):  # noqa: F811
    assert _roles_in(client_as(_assign(fk_db, world, CODE, "product_info_viewer"))) > {FINISHED}


@pytest.mark.parametrize("own, expected", [((FINISHED, PACK), {FINISHED}), ((PACK,), set())])
def test_account_limit_can_only_narrow_the_role_limit(sample, fk_db, world, own, expected):  # noqa: F811
    user = _assign(fk_db, world, CODE).user
    role_id = fk_db.query(Role.id).filter(Role.code == CODE).scalar()
    for role in own:
        fk_db.add(UserScope(user_id=user.id, role_id=role_id, dim=ITEM_ROLE_DIM, value=str(role)))
    fk_db.commit()
    perm_cache_clear(user.id)
    assert list_allowed_item_roles(get_perm_profile(fk_db, user), "product", "read") == expected


def test_only_this_standard_role_carries_a_limit():
    assert {c for c, r in seed.STD_ROLES.items() if r.get("item_role_limit")} == {CODE}
    assert seed.STD_ROLES[CODE]["perms"] == seed.STD_ROLES["product_info_viewer"]["perms"]
    assert 0 < len(seed.ROLE_DESCRIPTIONS[CODE]) <= 255

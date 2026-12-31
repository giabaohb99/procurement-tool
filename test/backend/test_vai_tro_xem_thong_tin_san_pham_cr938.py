"""duoc-CR-938: vai trò dùng chung *Sản phẩm — Xem thông tin chung* chỉ mở tab Thông tin; tải tệp cần thêm quyền ở `product_file`."""
import pytest

from app import seed
from san_pham_p4_api_cr814 import client_as, fk_db, no_sync  # noqa: F401
from san_pham_p4_factory_cr814 import build_sample

CODE = "product_info_viewer"
OPEN = {"product", "product_supplier_code", "legal_name", "product_file"}
CLOSED = {"bom", "bom_formula", "bom_material", "bom_where_used", "stock", "product_purchase_history", "product_history"}


@pytest.fixture
def sample(fk_db):  # noqa: F811
    return build_sample(fk_db)


def _login(world, client_as, **extra):  # noqa: F811
    """Người chỉ có đúng các khóa của vai trò này, cộng thêm `extra`."""
    grants = {e: seed.STD_ROLES[CODE]["perms"][e][0] for e in OPEN}
    for entity, actions in {**grants, **extra}.items():
        world.grant("a2", entity, "all", actions=tuple(actions))
    return client_as(world.actor("a2"))


def _upload(client, pid):
    """Tệp sai đuôi: qua được cửa quyền thì dừng ở cửa kiểm đuôi tệp, không ghi gì ra kho tệp."""
    return client.post("/api/attachments", data={"entity": "product_artwork", "entity_id": pid},
                       files={"files": ("nhan.exe", b"thu", "application/octet-stream")})


def test_role_opens_only_the_information_tab():
    perms = seed.STD_ROLES[CODE]["perms"]
    assert all(perms[e] == (["read"], "all") for e in OPEN)
    assert not CLOSED & set(perms)
    assert seed.ROLE_DESCRIPTIONS[CODE]


def test_closed_tabs_answer_403(sample, world, client_as):  # noqa: F811
    client, pid = _login(world, client_as), sample.p.btpr.id
    assert client.get(f"/api/products/{pid}").status_code == 200
    assert client.get(f"/api/products/{pid}/legal-names").status_code == 200
    assert client.get(f"/api/attachments?entity=product_artwork&entity_id={pid}").status_code == 200
    for url in (f"/api/boms?product_id={pid}", f"/api/boms/{sample.hh.id}", f"/api/product-history?object=product&id={pid}"):
        assert client.get(url).status_code == 403, url


def test_viewer_cannot_upload_files(sample, world, client_as):  # noqa: F811
    assert _upload(_login(world, client_as), sample.p.btpr.id).status_code == 403


def test_edit_right_on_files_is_enough_to_upload(sample, world, client_as):  # noqa: F811
    res = _upload(_login(world, client_as, product_file=("read", "write")), sample.p.btpr.id)
    assert res.status_code == 400, res.text


# ── Vai trò Nhân sự: hai tab lịch sử phải tick mới xem ──────────────────────────
HISTORY = {"product_purchase_history", "product_history"}


def test_base_staff_role_has_no_history_but_buyers_keep_it():
    assert not HISTORY & set(seed.STD_ROLES["employee"]["perms"])
    assert {"product", "product_file"} <= set(seed.STD_ROLES["employee"]["perms"])
    for code in ("pur_staff", "pur_manager", "dept_head", "mfg_manager"):
        assert HISTORY <= set(seed.STD_ROLES[code]["perms"]), code


def test_purchase_history_role_opens_only_that_tab(sample, world, client_as):  # noqa: F811
    perms = seed.STD_ROLES["product_purchase_viewer"]["perms"]
    assert perms["product_purchase_history"] == (["read"], "all")
    assert not ((OPEN | CLOSED) - {"product_purchase_history"}) & set(perms)
    client, code = _login(world, client_as, product_purchase_history=("read",)), sample.p.btpr.code
    assert client.get(f"/api/products/{code}/purchase-history").status_code == 200
    assert client.get(f"/api/product-history?object=product&id={sample.p.btpr.id}").status_code == 403
    assert client.get(f"/api/boms/{sample.hh.id}").status_code == 403


def test_processor_role_opens_that_page_but_no_bom(sample, world, client_as):  # noqa: F811
    """duoc-CR-939: gán thêm vai này là xem được Nơi gia công được phép, không kéo theo định mức hay lịch sử."""
    perms = seed.STD_ROLES["allowed_processor_viewer"]["perms"]
    assert perms["allowed_processor"] == (["read"], "all")
    assert not (OPEN | CLOSED) & set(perms)
    client = _login(world, client_as, allowed_processor=("read",))
    assert client.get("/api/allowed-processors").status_code == 200
    assert client.get("/api/processors/options").status_code == 200
    assert client.get(f"/api/boms/{sample.hh.id}").status_code == 403


def test_migration_removes_history_from_staff_only_and_can_go_back(fk_db):  # noqa: F811
    from alembic.migration import MigrationContext
    from alembic.operations import Operations

    from app.modules.role.model import Permission, Role
    from test_quyen_theo_tab_san_pham_cr927 import load_migration
    roles = {c: Role(code=c, name=c) for c in ("employee", "pur_staff")}
    fk_db.add_all(roles.values())
    fk_db.flush()
    fk_db.add_all(Permission(role_id=r.id, entity=e, scope="all", can_read=True) for r in roles.values() for e in ("product", *HISTORY))
    fk_db.flush()

    def held(code):
        return {e for (e,) in fk_db.query(Permission.entity).filter(Permission.role_id == roles[code].id)}

    module = load_migration("lichsusp938_bo_lich_su_san_pham_khoi_nhan_su")
    with Operations.context(MigrationContext.configure(fk_db.connection())):
        module.upgrade()
        module.upgrade()      # chạy lại không lỗi
        assert held("employee") == {"product"} and held("pur_staff") == {"product"} | HISTORY
        module.downgrade()
        module.downgrade()
    assert held("employee") == {"product"} | HISTORY


# ── duoc-CR-944: vai trò xem định mức bán thành phẩm ────────────────────────────
FORMULA_ROLE = "product_formula_viewer"
BOM_KEYS = {"bom", "bom_material", "bom_formula"}


def _login_formula(world, client_as, code=FORMULA_ROLE):  # noqa: F811
    for entity in BOM_KEYS & set(seed.STD_ROLES[code]["perms"]):
        world.grant("a2", entity, "all", actions=tuple(seed.STD_ROLES[code]["perms"][entity][0]))
    return _login(world, client_as)


def test_formula_role_holds_only_the_three_bom_keys():
    perms = seed.STD_ROLES[FORMULA_ROLE]["perms"]
    assert all(perms[e] == (["read"], "all") for e in BOM_KEYS)
    assert not ((OPEN | CLOSED) - BOM_KEYS | {"allowed_processor"}) & set(perms)
    assert len(seed.ROLE_DESCRIPTIONS[FORMULA_ROLE]) <= 255


def test_formula_role_opens_semi_finished_bom_read_only(sample, world, client_as):  # noqa: F811
    client = _login_formula(world, client_as)
    pid = sample.p.btpr.id
    items = client.get(f"/api/boms?product_id={pid}").json()["data"]["items"]
    assert items and not any(i["content_hidden"] for i in items)
    bom_id = items[0]["id"]
    got = client.get(f"/api/boms/{bom_id}").json()["data"]
    assert got["lines"] and got["hidden_parts"] == [] and got["editable_types"] == []
    assert client.patch(f"/api/boms/{bom_id}", json={"note": "x"}).status_code == 403
    assert client.post(f"/api/boms/{bom_id}/revise").status_code == 403
    assert client.get("/api/boms/export").status_code == 403
    assert client.get(f"/api/boms/where-used?component_id={pid}").status_code == 403


def test_packaging_only_role_still_cannot_open_it(sample, world, client_as):  # noqa: F811
    client = _login_formula(world, client_as, "mfg_bom_viewer")
    assert client.get(f"/api/boms?product_id={sample.p.btpr.id}").json()["data"]["items"] == []


def test_finished_goods_role_shows_packaging_and_hides_the_formula(sample, world, client_as):  # noqa: F811
    code = "product_finished_bom_viewer"
    perms = seed.STD_ROLES[code]["perms"]
    assert perms["bom"] == (["read"], "all")
    assert not ((OPEN | CLOSED) - {"bom"} | {"allowed_processor"}) & set(perms)
    client = _login_formula(world, client_as, code)
    got = client.get(f"/api/boms/{sample.hh.id}")
    assert got.status_code == 200, got.text
    data = got.json()["data"]
    assert data["lines"] and data["hidden_parts"] and data["editable_types"] == []
    assert client.get(f"/api/boms?product_id={sample.p.btpr.id}").json()["data"]["items"] == []
    assert client.post(f"/api/boms/{sample.hh.id}/revise").status_code == 403
    assert client.get("/api/boms/export").status_code == 403

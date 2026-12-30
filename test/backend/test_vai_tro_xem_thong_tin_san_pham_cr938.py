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

"""duoc-CR-939: *Nơi gia công được phép* có khóa riêng; thiếu khóa thì cụm Pháp lý, lịch sử, Excel cũng không nêu nơi gia công."""
from io import BytesIO

import pytest
from openpyxl import load_workbook

from app import seed
from app.core.change_log_read_policy import mask_change_row
from app.modules.legal_name.model import LegalDocument, LegalNameProduct, LegalRecordScope
from hdld_factory import client_as  # noqa: F401
from san_pham_p3_factory_cr812 import add_doc, add_name, add_product, add_record, add_supplier, fk_db  # noqa: F401
from test_quyen_theo_tab_san_pham_cr927 import load_migration

SECRET = "Xưởng kín 9939"


@pytest.fixture
def legal(fk_db):  # noqa: F811
    db = fk_db
    proc = add_supplier(db, "NGC9939", SECRET, is_processor=True)
    name = add_name(db, "Tên pháp lý 9939")
    rec = add_record(db, name.id, 1)
    doc = add_doc(db, rec.id, 2)
    db.get(LegalDocument, doc.id).supplier_id = proc.id
    product = add_product(db, "SP9939", legal_name_id=name.id)
    db.add(LegalRecordScope(legal_record_id=rec.id, supplier_id=proc.id, relation_type=1, note=f"chỉ {SECRET}"))
    if not db.query(LegalNameProduct).filter_by(product_id=product.id).first():
        db.add(LegalNameProduct(product_id=product.id, legal_name_id=name.id))
    db.commit()
    return proc.id, name.id, product.id


def _login(world, client_as, key, **ents):  # noqa: F811
    for entity, actions in ents.items():
        world.grant(key, entity, "all", actions=actions)
    return client_as(world.actor(key))


def _urls(name_id, product_id):
    return f"/api/legal-names/{name_id}", f"/api/products/{product_id}/legal-names", "/api/legal-records"


def test_page_needs_its_own_key(legal, world, client_as):  # noqa: F811
    viewer = _login(world, client_as, "a1", product=("read",), legal_name=("read",), bom=("read",))
    assert viewer.get("/api/allowed-processors").status_code == 403
    assert _login(world, client_as, "a2", allowed_processor=("read",)).get("/api/allowed-processors").json()["data"]["total"] == 1


def test_legal_reader_never_receives_processor_names(legal, world, client_as):  # noqa: F811
    proc, name_id, pid = legal
    c = _login(world, client_as, "a1", product=("read",), legal_name=("read", "export"))
    for url in _urls(name_id, pid):
        res = c.get(url)
        assert res.status_code == 200 and SECRET not in res.text and '"processors_hidden":true' in res.text.replace(" ", ""), url
    assert "allowed_processors" not in c.get(f"/api/products/{pid}/card").json()["data"]
    assert c.get("/api/processors/options").status_code == 403
    for url in ("/api/legal-records", "/api/legal-records/export", "/api/legal-documents/expiring"):
        assert c.get(url, params={"processor_id": proc}).status_code == 403, url
    sheet = load_workbook(BytesIO(c.get("/api/legal-records/export").content)).active
    text = " ".join(str(v) for row in sheet.iter_rows(values_only=True) for v in row if v)
    assert SECRET not in text and "không đủ quyền xem" in text


@pytest.mark.parametrize("ents", [{"legal_name": ("read",), "allowed_processor": ("read",)}, {"legal_name": ("read", "write")}])
def test_key_holder_and_legal_editor_see_everything(legal, world, client_as, ents):  # noqa: F811
    _proc, name_id, pid = legal
    c = _login(world, client_as, "a2", product=("read",), **ents)
    for url in _urls(name_id, pid):
        assert SECRET in c.get(url).text, url


def test_history_masks_processor_columns():
    row = {"op": 2, "table_name": "tab_legal_record_scope", "field": "note", "before_value": "", "after_value": SECRET,
           "snapshot_json": None, "is_masked": False}
    assert SECRET not in str(mask_change_row(row, frozenset({("legal_name", "read")})))
    assert SECRET in str(mask_change_row(row, frozenset({("allowed_processor", "read")})))


def test_standard_roles():
    holders = {c for c, r in seed.STD_ROLES.items() if "allowed_processor" in r["perms"]}
    assert holders == {"mfg_manager", "mfg_bom_editor", "mfg_legal", "mfg_bom_viewer", "allowed_processor_viewer"}


def test_migration_keeps_old_readers_except_information_viewer(fk_db):  # noqa: F811
    from alembic.migration import MigrationContext
    from alembic.operations import Operations

    from app.modules.role.model import Permission, Role
    roles = {c: Role(code=c, name=c) for c in ("by_bom", "by_legal", "plain", "product_info_viewer")}
    fk_db.add_all(roles.values())
    fk_db.flush()
    for code, entity in (("by_bom", "bom"), ("by_legal", "legal_name"), ("plain", "product"), ("product_info_viewer", "legal_name")):
        fk_db.add(Permission(role_id=roles[code].id, entity=entity, scope="all", can_read=True))
    fk_db.flush()
    module = load_migration("noigiacong939_khoa_noi_gia_cong_duoc_phep")

    def holders():
        ids = {i for (i,) in fk_db.query(Permission.role_id).filter(Permission.entity == "allowed_processor")}
        return {c for c, r in roles.items() if r.id in ids}

    with Operations.context(MigrationContext.configure(fk_db.connection())):
        module.upgrade()
        module.upgrade()
        assert holders() == {"by_bom", "by_legal"}
        assert fk_db.query(Permission).filter(Permission.entity == "allowed_processor").count() == 2
        module.downgrade()
    assert holders() == set()

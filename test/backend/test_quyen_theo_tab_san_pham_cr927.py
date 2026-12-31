"""duoc-CR-927: mỗi tab của trang sản phẩm một khóa quyền; nguyên liệu và bán thành phẩm của định mức cần thêm `bom_material`, `bom_formula`.

Người *bao bì* ở đây có đủ mọi quyền trên `bom` nhưng KHÔNG có hai khóa đó: không đường nào được trả mã, lượng, tên của phần công thức.
"""
from io import BytesIO

import pytest
from openpyxl import load_workbook

from app.core.bom_content import EXTRA_ENTITIES
from app.modules.bom.model import Bom, BomLine
from app.seed import PRODUCT_TAB_SOURCES, ROLES_WITHOUT_FORMULA, STD_ROLES, derive_product_tab_perms
from san_pham_p4_api_cr814 import client_as, data, fk_db, line, no_sync  # noqa: F401
from san_pham_p4_factory_cr814 import CONTAINER, OTHER, RAW, build_sample, reopen

SECRETS = ("BTPR9001", "NLT9001", "NLT9002", "PPT9001")
ALL = ("read", "create", "write", "delete", "approve", "print", "export")


@pytest.fixture
def sample(fk_db):  # noqa: F811
    return build_sample(fk_db)


def _login(world, client_as, key, **ents):  # noqa: F811
    for entity, actions in ents.items():
        world.grant(key, entity, "all", actions=actions)
    return client_as(world.actor(key))


@pytest.fixture
def packer(world, client_as):  # noqa: F811
    """Người bao bì: mọi quyền định mức và tra ngược, thiếu nguyên liệu và bán thành phẩm."""
    return _login(world, client_as, "a1", bom=ALL, product=("read",), bom_where_used=("read",))


@pytest.fixture
def mixer(world, client_as):  # noqa: F811
    return _login(world, client_as, "a2", bom=ALL, product=("read",), bom_where_used=("read",), bom_formula=("read", "write"), bom_material=("read", "write"))


def _assert_clean(text: str):
    assert not [code for code in SECRETS if code in text], text[:600]


# ── Đọc ─────────────────────────────────────────────────────────────────────────
def test_detail_drops_formula_lines_and_says_so(sample, packer, mixer):
    res = packer.get(f"/api/boms/{sample.hh.id}")
    got = data(res)
    _assert_clean(res.text)
    assert got["content_hidden"] is True and got["hidden_parts"] == ["bán thành phẩm"] and len(got["lines"]) == 5 and got["line_count"] == 5 and got["density"] is None
    full = data(mixer.get(f"/api/boms/{sample.hh.id}"))
    assert full["content_hidden"] is False and full["hidden_parts"] == [] and len(full["lines"]) == 6


def test_semi_finished_bom_is_closed_on_every_route(sample, packer, mixer):
    bom_id, pid = sample.btpr.id, sample.p.btpr.id
    calls = [("get", f"/api/boms/{bom_id}", None), ("get", f"/api/boms/{bom_id}/print", None), ("get", f"/api/boms/{bom_id}/export", None),
             ("post", f"/api/boms/{bom_id}/explode", {"qty": 1}), ("patch", f"/api/boms/{bom_id}", {"note": "x"}),
             ("put", f"/api/boms/{bom_id}/lines", {"items": []}), ("post", "/api/boms", {"product_id": pid, "base_qty": 1})]
    for method, url, body in calls:
        res = getattr(packer, method)(url, **({"json": body} if body is not None else {}))
        assert res.status_code == 403, (method, url, res.status_code)
        _assert_clean(res.text)
    listed = packer.get("/api/boms")
    assert [b["id"] for b in data(listed)["items"]] == [sample.hh.id] and data(listed)["total"] == 1
    _assert_clean(listed.text)
    assert data(mixer.get("/api/boms"))["total"] == 2


def test_list_line_count_is_the_visible_one(sample, packer, mixer):
    assert data(packer.get("/api/boms"))["items"][0]["line_count"] == 5
    row = next(b for b in data(mixer.get("/api/boms"))["items"] if b["id"] == sample.hh.id)
    assert row["line_count"] == 6


def test_unnamed_filter_ignores_hidden_lines(sample, fk_db, packer, mixer):  # noqa: F811
    """duoc-CR-931: lọc *Dòng chưa có mã* không được cho biết trong phần công thức đang giấu có gì."""
    raw = fk_db.query(BomLine).filter(BomLine.bom_id == sample.hh.id, BomLine.line_role == RAW).first() or \
        fk_db.query(BomLine).filter(BomLine.bom_id == sample.hh.id, BomLine.component_id == sample.p.btpr.id).one()
    raw.component_id, raw.component_code, raw.component_text = None, "", "Hoạt chất bí mật"
    raw.line_role, raw.supplied_by = RAW, 1
    fk_db.commit()
    ids = lambda who, flag: [b["id"] for b in data(who.get("/api/boms", params={"has_unnamed_lines": flag}))["items"]]  # noqa: E731
    assert sample.hh.id in ids(mixer, True)
    assert ids(packer, True) == [] and ids(packer, False) == [sample.hh.id]


def test_audit_log_of_semi_finished_bom_is_closed(sample, fk_db, packer, mixer):  # noqa: F811
    from app.core.audit import record

    for bom in (sample.hh, sample.btpr):
        record(fk_db, 1, "bom", bom.id, "bom_change", f"Sửa {bom.code}")
    fk_db.commit()
    listed = packer.get("/api/audit-logs", params={"entity": "bom"})
    assert listed.status_code == 200 and sample.hh.code in listed.text and sample.btpr.code not in listed.text
    many = packer.get("/api/audit-logs", params={"entity__in": "bom,unit"})
    assert many.status_code == 200 and sample.btpr.code not in many.text
    assert packer.get("/api/audit-logs", params={"entity": "bom", "entity_id": sample.btpr.id}).status_code == 404
    assert sample.btpr.code in mixer.get("/api/audit-logs", params={"entity": "bom", "entity_id": sample.btpr.id}).text


def test_order_bom_lookup_hides_semi_finished(sample, fk_db, world, packer, mixer):  # noqa: F811
    from app.modules.production.dept_service import dept_lookup

    codes = lambda key: {r["value"] for r in dept_lookup(fk_db, world.actor(key).user, "bom")}  # noqa: E731
    assert codes("a1") == {sample.hh.code} and codes("a2") == {sample.hh.code, sample.btpr.code}


@pytest.mark.parametrize("levels", ["1", "all"])
def test_print_explode_materials_and_card_do_not_leak(sample, packer, levels):
    hh = sample.hh.id
    urls = [("get", f"/api/boms/{hh}/print?levels={levels}&qty=100", None), ("post", f"/api/boms/{hh}/explode", {"qty": 100, **({"levels": 1} if levels == "1" else {})}),
            ("post", f"/api/boms/{hh}/materials", {"qty": 100}),
            ("get", f"/api/products/{sample.p.hh.id}/card", None), ("get", f"/api/products/{sample.p.btpr.id}/card", None)]
    for method, url, body in urls:
        res = getattr(packer, method)(url, **({"json": body} if body else {}))
        assert res.status_code == 200, (url, res.text[:300])
        #  Thẻ của chính mã bán thành phẩm vẫn in mã đó (thông tin sản phẩm), chỉ cấm thành phần của nó.
        text = res.text.replace("BTPR9001", "") if f"/products/{sample.p.btpr.id}/" in url else res.text
        _assert_clean(text)


@pytest.mark.parametrize("levels", ["1", "all"])
def test_excel_does_not_leak(sample, packer, mixer, levels):
    def cells(c):
        res = c.get(f"/api/boms/{sample.hh.id}/export", params={"levels": levels, "qty": 100})
        assert res.status_code == 200, res.text[:300]
        return " ".join(str(v) for ws in load_workbook(BytesIO(res.content)) for row in ws.iter_rows(values_only=True) for v in row if v is not None)
    text = cells(packer)
    _assert_clean(text)
    assert "CHT9001" in text and "BTPR9001" in cells(mixer)


def test_assistant_tools_do_not_leak(sample, fk_db, world, packer):  # noqa: F811
    import json

    from app.core.logging_codes import AI_CHANNEL_MCP, AI_CHANNEL_TELEGRAM, AI_CHANNEL_WEB
    from app.core.request_context import ai_channel_scope
    from app.modules.assistant.tools import run_tool

    def ask(name, args):
        with ai_channel_scope(AI_CHANNEL_WEB):
            return json.dumps(run_tool(fk_db, user, name, args), ensure_ascii=False, default=str)

    user = world.actor("a1").user
    for name, args in (("product_bom_card", {}), ("product_bom_explode", {"qty": 10})):
        text = ask(name, {"product_code": "HH9036", **args})
        _assert_clean(text)
        assert "CHT9001" in text, text
        inner = ask(name, {"product_code": "BTPR9001", **args})
        _assert_clean(inner.replace("BTPR9001", ""))


def test_cannot_copy_or_activate_a_bom_with_a_hidden_part(sample, fk_db, packer, mixer):  # noqa: F811
    """duoc-CR-933: bản chép ra là *của tôi*, nên chép được phần đang giấu là đọc được nó."""
    for path in ("revise", "duplicate"):
        res = packer.post(f"/api/boms/{sample.hh.id}/{path}")
        assert res.status_code == 403 and "bán thành phẩm" in res.text, res.text[:300]
        _assert_clean(res.text)
    assert fk_db.query(Bom).count() == 2
    rev = data(mixer.post(f"/api/boms/{sample.hh.id}/revise"))
    assert packer.post(f"/api/boms/{rev['id']}/activate").status_code == 403
    assert mixer.post(f"/api/boms/{rev['id']}/activate").status_code == 200


def test_where_used_hides_formula_use_but_keeps_packaging_use(sample, packer, mixer):
    def total(c, product):
        return data(c.get("/api/boms/where-used", params={"component_id": product.id}))["total"]
    assert total(packer, sample.p.cht) == 1 and total(packer, sample.p.btpr) == 0 and total(packer, sample.p.nlt1) == 0
    assert total(mixer, sample.p.btpr) == 1 and total(mixer, sample.p.nlt1) == 1


# ── Ghi ─────────────────────────────────────────────────────────────────────────
def _payload(detail):
    keys = ("id", "line_no", "line_role", "component_id", "component_text", "component_bom_id", "qty", "qty_basis", "unit_id", "density",
            "loss_pct", "supplied_by", "same_as_product_id", "note")
    return [{k: ln.get(k) for k in keys} for ln in detail["lines"]]


def test_saving_visible_lines_keeps_the_hidden_one(sample, fk_db, packer):  # noqa: F811
    reopen(fk_db, sample.hh)
    detail = data(packer.get(f"/api/boms/{sample.hh.id}"))
    items = _payload(detail)
    next(i for i in items if i["line_role"] == CONTAINER)["qty"] = "2"
    saved = data(packer.put(f"/api/boms/{sample.hh.id}/lines", json={"items": items, "expected_signature": detail["lines_signature"]}))
    assert saved["changes"] == {"added": 0, "updated": 1, "removed": 0} and saved["content_hidden"] is True
    fk_db.expire_all()
    lines = fk_db.query(BomLine).filter_by(bom_id=sample.hh.id).all()
    assert len(lines) == 6 and sample.p.btpr.id in {ln.component_id for ln in lines}


def test_formula_lines_cannot_be_submitted_or_probed(sample, fk_db, packer):  # noqa: F811
    reopen(fk_db, sample.hh)
    url = f"/api/boms/{sample.hh.id}/lines"
    items = _payload(data(packer.get(f"/api/boms/{sample.hh.id}")))
    hidden = fk_db.query(BomLine).filter_by(bom_id=sample.hh.id, component_id=sample.p.btpr.id).one()
    kg = sample.u.kg.id
    tries = [{"component_id": sample.p.nlt1.id, "qty": "1", "unit_id": kg, "line_role": RAW},              # thêm nguyên liệu
             {"component_id": sample.p.btpr.id, "qty": "1", "unit_id": kg, "line_role": OTHER},            # ruột khoác vai khác
             {"id": hidden.id, "component_id": sample.p.cht.id, "qty": "1", "unit_id": sample.u.cai.id, "line_role": OTHER}]
    for extra in tries:
        assert packer.put(url, json={"items": [*items, extra]}).status_code == 403, extra
    fk_db.expire_all()
    assert fk_db.query(BomLine).filter_by(bom_id=sample.hh.id).count() == 6


def test_header_save_does_not_wipe_the_hidden_density(sample, fk_db, packer):  # noqa: F811
    reopen(fk_db, sample.hh)
    sample.hh.density = 1.2
    fk_db.commit()
    assert data(packer.patch(f"/api/boms/{sample.hh.id}", json={"note": "ghi chú", "density": None}))["density"] is None
    fk_db.expire_all()
    row = fk_db.get(Bom, sample.hh.id)
    assert float(row.density) == 1.2 and row.note == "ghi chú"


# ── Từng tab ────────────────────────────────────────────────────────────────────
TAB_ROUTES = [("bom", "/api/boms"), ("bom_where_used", "/api/boms/where-used?component_id={pid}"),
              ("product_purchase_history", "/api/products/HH9036/purchase-history"),
              ("product_history", "/api/product-history?object=product&id={pid}"), ("product_supplier_code", "/api/product-supplier-codes"),
              ("product_file", "/api/attachments?entity=product_artwork&entity_id={pid}")]


@pytest.mark.parametrize("entity,url", TAB_ROUTES)
def test_each_tab_opens_with_its_own_key_only(sample, world, client_as, entity, url):  # noqa: F811
    url = url.format(pid=sample.p.hh.id)
    others = {e: ("read",) for e, _ in TAB_ROUTES if e != entity}
    denied = _login(world, client_as, "a1", product=("read", "write"), supplier=("read",), bom_formula=("read",), bom_material=("read",), **others)
    assert denied.get(url).status_code == 403, url
    allowed = _login(world, client_as, "a2", product=("read",), **{entity: ("read",)})
    assert allowed.get(url).status_code == 200, (url, allowed.get(url).text[:300])


def test_formula_key_alone_opens_nothing(sample, world, client_as):  # noqa: F811
    c = _login(world, client_as, "a1", product=("read",), bom_formula=("read",), bom_material=("read",))
    assert c.get("/api/boms").status_code == 403 and c.get(f"/api/boms/{sample.btpr.id}").status_code == 403


# ── Vai trò sẵn có không mất quyền ──────────────────────────────────────────────
def test_split_keeps_every_old_right():
    got = derive_product_tab_perms({"bom": (["read", "print"], "all"), "product": (["read", "write"], "all")})
    assert got == {"bom_material": (["read"], "all"), "bom_formula": (["read"], "all"), "bom_where_used": (["read"], "all"), "product_purchase_history": (["read"], "all"),
                   "product_history": (["read"], "all"), "product_supplier_code": (["read", "write"], "all"), "product_file": (["read", "write"], "all")}
    assert derive_product_tab_perms({"stock": (["read"], "all")}) == {}


def test_formula_key_goes_to_bom_readers_except_legal_and_viewer():
    """Công thức là bí mật: vai Pháp lý, Xem định mức chỉ có phần vật tư bao bì; Quản lý sản xuất và người lập định mức có đủ."""
    for entity in EXTRA_ENTITIES:
        assert {c for c, r in STD_ROLES.items() if entity in r["perms"]} == {
            "mfg_manager", "mfg_bom_editor", "product_formula_viewer"}  # duoc-CR-944: vai chỉ xem, gán riêng từng người
        assert all(set(STD_ROLES[c]["perms"][entity][0]) == {"read", "write"} for c in ("mfg_manager", "mfg_bom_editor"))
    for code in ROLES_WITHOUT_FORMULA:
        assert "read" in STD_ROLES[code]["perms"]["bom"][0] and "bom_where_used" in STD_ROLES[code]["perms"]


def load_migration(name="quyentab927_quyen_theo_tab_san_pham"):
    import importlib.util
    from pathlib import Path

    import app
    path = Path(app.__file__).parents[1] / "migrations" / "versions" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_migration_copies_the_same_table_as_the_seed():
    module = load_migration()
    #  Các loại nội dung định mức tách thêm và có `write` ở `noidungdm933` (duoc-CR-933), migration này giữ nguyên như lúc viết.
    later = set(EXTRA_ENTITIES)
    assert {k: v for k, v in module.SOURCES.items() if k not in later} == {k: v for k, v in PRODUCT_TAB_SOURCES.items() if k not in later}
    assert module.ROLES_WITHOUT_FORMULA == ROLES_WITHOUT_FORMULA


def test_migration_gives_formula_to_manager_but_not_to_legal_and_viewer(fk_db):  # noqa: F811
    from alembic.migration import MigrationContext
    from alembic.operations import Operations

    from app.modules.role.model import Permission, Role
    roles = {c: Role(code=c, name=c) for c in ("mfg_manager", "mfg_legal", "mfg_bom_viewer")}
    fk_db.add_all(roles.values())
    fk_db.flush()
    fk_db.add_all(Permission(role_id=r.id, entity="bom", scope="all", can_read=True) for r in roles.values())
    fk_db.flush()
    module = load_migration()
    with Operations.context(MigrationContext.configure(fk_db.connection())):
        module.upgrade()
        module.upgrade()      # chạy lại không thêm dòng trùng
    got = {c: sorted(e for (e,) in fk_db.query(Permission.entity).filter(Permission.role_id == r.id)) for c, r in roles.items()}
    assert got["mfg_manager"] == ["bom", "bom_formula", "bom_where_used", "product_supplier_code"]
    assert got["mfg_legal"] == got["mfg_bom_viewer"] == ["bom", "bom_where_used", "product_supplier_code"]

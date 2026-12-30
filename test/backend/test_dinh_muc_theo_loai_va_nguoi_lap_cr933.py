"""duoc-CR-933: mỗi loại nội dung của định mức một khóa quyền, mỗi khóa một phạm vi theo người lập bản.

Hai bản của cùng mẫu: `mine` do người thử (a1) lập, `theirs` do người khác lập. Đa số bài dùng quyền *vật tư bao bì của mọi người, phần còn
lại chỉ của mình*: mọi đường đọc phải mở đủ ở bản mình và giấu ở bản người khác.
"""
import re
from io import BytesIO
from types import SimpleNamespace

import pytest
from openpyxl import load_workbook
from sqlalchemy import update

from app.core import bom_content as bct
from app.core.bom_codes import BomLineRole, BomStatus
from app.core.product_codes import ItemRole
from app.modules.bom.model import Bom, BomLine
from app.modules.product.model import Product
from san_pham_p4_api_cr814 import client_as, data, fk_db, line, no_sync  # noqa: F401
from san_pham_p4_factory_cr814 import CONTAINER, INTERMEDIATE, LABEL, OTHER, RAW, build_sample, make_bom, reopen
from test_quyen_theo_tab_san_pham_cr927 import ALL, _payload, load_migration

EXTRA = {"bom_material": ("read", "write"), "bom_formula": ("read", "write")}


@pytest.fixture
def env(fk_db, world):  # noqa: F811
    s = build_sample(fk_db)
    s.hh.created_by = world.user_id("a1")
    s.btpr.created_by = world.user_id("a1")
    fk_db.commit()
    lines = [line(s.p.cht, "1", s.u.cai, CONTAINER), line(s.p.btpr, "0.5", s.u.kg, INTERMEDIATE), line(s.p.nlt1, "0.1", s.u.kg, RAW)]
    theirs = make_bom(fk_db, s.p.hh, lines, activate=False)
    theirs.created_by, theirs.density = world.user_id("b1"), 1
    fk_db.commit()
    return SimpleNamespace(s=s, mine=s.hh, theirs=theirs, core=s.btpr, db=fk_db)


@pytest.fixture
def user(env, world, client_as):  # noqa: F811
    """Vật tư bao bì của mọi người; nguyên liệu và bán thành phẩm chỉ của bản mình lập."""
    for entity in ("product", "bom_where_used"):
        world.grant("a1", entity, "all")
    world.grant("a1", "bom", "all", actions=ALL)
    for entity, actions in EXTRA.items():
        world.grant("a1", entity, "own", actions=actions)
    return client_as(world.actor("a1"))


def _clean(res):
    assert res.status_code == 200, res.text[:300]
    assert "BTPR9001" not in res.text and "NLT9001" not in res.text, res.text[:500]


# ── Đọc ─────────────────────────────────────────────────────────────────────────
def test_own_bom_is_full_and_others_is_packaging_only(env, user):
    mine, theirs = (data(user.get(f"/api/boms/{b.id}")) for b in (env.mine, env.theirs))
    assert mine["content_hidden"] is False and len(mine["lines"]) == 6 and all(ln["can_edit"] for ln in mine["lines"])
    assert theirs["content_hidden"] is True and theirs["hidden_parts"] == ["nguyên liệu, phụ gia", "bán thành phẩm"]
    assert [ln["line_role"] for ln in theirs["lines"]] == [CONTAINER] and theirs["density"] is None and theirs["editable_types"] == ["bom"]


def test_list_marks_which_rows_are_partly_hidden(env, user):
    rows = {r["id"]: r for r in data(user.get("/api/boms"))["items"]}
    assert set(rows) == {env.mine.id, env.theirs.id, env.core.id}
    assert (rows[env.theirs.id]["line_count"], rows[env.theirs.id]["content_hidden"], rows[env.theirs.id]["density"]) == (1, True, None)
    assert (rows[env.mine.id]["line_count"], rows[env.mine.id]["content_hidden"]) == (6, False)


def test_every_reading_route_hides_the_other_persons_part(env, user):
    i, pid = env.theirs.id, env.s.p.hh.id
    for levels in ("1", "all"):
        _clean(user.get(f"/api/boms/{i}/print", params={"levels": levels, "qty": 10}))
        res = user.get(f"/api/boms/{i}/export", params={"levels": levels, "qty": 10})
        cells = [str(v) for ws in load_workbook(BytesIO(res.content)) for row in ws.iter_rows(values_only=True) for v in row]
        assert "CHT9001" in cells and not {"BTPR9001", "NLT9001"} & set(cells)
    _clean(user.post(f"/api/boms/{i}/explode", json={"qty": 10}))
    _clean(user.post(f"/api/boms/{i}/materials", json={"qty": 10}))
    _clean(user.get(f"/api/products/{pid}/card", params={"bom_id": i}))
    assert "BTPR9001" in user.get(f"/api/products/{pid}/card", params={"bom_id": env.mine.id}).text
    assert "NLT9001" in user.post(f"/api/boms/{env.mine.id}/explode", json={"qty": 10}).text


def test_child_bom_of_someone_else_stays_closed_inside_my_bom(env, user):
    """Ruột trong bản của tôi, nhưng công thức của ruột do người khác lập: thấy dòng ruột, không thấy bên trong nó."""
    env.core.created_by = env.theirs.created_by
    env.db.commit()
    text = user.post(f"/api/boms/{env.mine.id}/explode", json={"qty": 10}).text
    assert "BTPR9001" in text and "NLT9001" not in text
    assert user.get(f"/api/boms/{env.core.id}").status_code == 403


def test_where_used_and_section_counts_follow_the_same_line_rule(env, user):
    def boms(product):
        got = data(user.get("/api/boms/where-used", params={"component_id": product.id, "status": [1, 3]}))
        return {r["bom_id"] for r in got["items"]}
    assert boms(env.s.p.cht) == {env.mine.id, env.theirs.id} and boms(env.s.p.btpr) == {env.mine.id}
    assert boms(env.s.p.nlt1) == {env.core.id}


def test_history_shows_values_for_my_bom_only(env, user, world):
    from app.core.change_log_read_policy import open_bom_gates, viewer_gates

    gates = viewer_gates(env.db, world.actor("a1").user)
    #  Màn nhật ký chung không cho biết dòng nào của bản nào: chưa xem được của mọi người thì che hết.
    assert ("bom", "read") not in gates and ("bom_formula", "read") not in gates
    assert ("bom", "read") in open_bom_gates(gates, visible=True, everything=False)
    assert ("bom_formula", "read") in open_bom_gates(gates, visible=True, everything=True)
    for bom in (env.mine, env.theirs):
        assert user.get("/api/product-history", params={"object": "bom", "id": bom.id}).status_code == 200


# ── Phạm vi ─────────────────────────────────────────────────────────────────────
def test_base_type_scope_decides_which_boms_open(env, world, client_as):  # noqa: F811
    world.grant("a1", "product", "all")
    world.grant("a1", "bom", "own", actions=ALL)
    c = client_as(world.actor("a1"))
    assert {r["id"] for r in data(c.get("/api/boms"))["items"]} == {env.mine.id}
    assert c.get(f"/api/boms/{env.theirs.id}").status_code == 404
    card = data(c.get(f"/api/products/{env.s.p.hh.id}/card"))
    assert {b["id"] for b in card["boms"]} <= {env.mine.id}
    assert c.get(f"/api/products/{env.s.p.hh.id}/card", params={"bom_id": env.theirs.id}).status_code == 403


def test_selected_people_scope(env, world, client_as):  # noqa: F811
    """*Của những người được chọn*: vai trò đặt Tất cả, tài khoản khai danh sách nhân sự."""
    world.grant("a2", "product", "all")
    world.grant("a2", "bom", "all")
    for entity in EXTRA:
        world.grant("a2", entity, "all", inc_employee=("b1",))
    c = client_as(world.actor("a2"))
    assert data(c.get(f"/api/boms/{env.theirs.id}"))["content_hidden"] is False
    assert data(c.get(f"/api/boms/{env.mine.id}"))["content_hidden"] is True
    assert c.get(f"/api/boms/{env.core.id}").status_code == 403


def test_material_without_formula(env, world, client_as):  # noqa: F811
    """Người mua nguyên liệu: thấy nguyên liệu, phụ gia, không thấy bán thành phẩm."""
    world.grant("a2", "bom", "all")
    world.grant("a2", "bom_material", "all")
    got = data(client_as(world.actor("a2")).get(f"/api/boms/{env.theirs.id}"))
    assert [ln["line_role"] for ln in got["lines"]] == [CONTAINER, RAW] and got["hidden_parts"] == ["bán thành phẩm"]
    assert [ln["can_edit"] for ln in got["lines"]] == [False, False]


# ── Ghi ─────────────────────────────────────────────────────────────────────────
def test_no_way_to_copy_or_activate_a_partly_hidden_bom(env, user):
    count = env.db.query(Bom).count()
    for path in ("duplicate", "activate"):
        res = user.post(f"/api/boms/{env.theirs.id}/{path}")
        assert res.status_code == 403 and "nguyên liệu" in res.text and "BTPR" not in res.text
    env.theirs.status = BomStatus.ACTIVE
    env.db.commit()
    assert user.post(f"/api/boms/{env.theirs.id}/revise").status_code == 403
    assert env.db.query(Bom).count() == count
    assert user.post(f"/api/boms/{env.mine.id}/duplicate").status_code == 201


def test_hidden_density_alone_also_blocks_copying(env, user):
    env.db.query(BomLine).filter(BomLine.bom_id == env.theirs.id, BomLine.line_role != CONTAINER).delete()
    env.db.commit()
    assert data(user.get(f"/api/boms/{env.theirs.id}"))["hidden_parts"] == ["bán thành phẩm"]
    assert user.post(f"/api/boms/{env.theirs.id}/duplicate").status_code == 403


def test_open_revision_of_someone_else_is_not_returned(env, world, client_as):  # noqa: F811
    env.theirs.replaces_bom_id = env.mine.id
    env.db.commit()
    for entity in ("bom", *EXTRA):
        world.grant("a1", entity, "own", actions=ALL)
    res = client_as(world.actor("a1")).post(f"/api/boms/{env.mine.id}/revise")
    assert res.status_code == 409 and env.theirs.code not in res.text


@pytest.fixture
def reader(env, world, client_as):  # noqa: F811
    """Sửa được vật tư bao bì, nguyên liệu và bán thành phẩm chỉ được xem."""
    reopen(env.db, env.mine)
    world.grant("a2", "bom", "all", actions=ALL)
    for entity in EXTRA:
        world.grant("a2", entity, "all")
    return client_as(world.actor("a2"))


def test_read_only_lines_go_back_unchanged(env, reader):
    url = f"/api/boms/{env.mine.id}/lines"
    detail = data(reader.get(f"/api/boms/{env.mine.id}"))
    assert {ln["line_role"] for ln in detail["lines"] if not ln["can_edit"]} == {8}
    items = _payload(detail)
    next(i for i in items if i["line_role"] == CONTAINER)["qty"], items[-1]["line_no"] = "3", 99
    assert reader.put(url, json={"items": items}).status_code == 200
    core = next(i for i in items if i["line_role"] == 8)
    for change in ({"qty": "9"}, {"note": "x"}, {"line_role": OTHER, "component_id": env.s.p.cht.id}):
        bad = [{**i, **change} if i is core else i for i in items]
        assert reader.put(url, json={"items": bad}).status_code == 403, change
    assert reader.put(url, json={"items": [i for i in items if i is not core]}).status_code == 403          # bỏ dòng
    fresh = {k: v for k, v in core.items() if k != "id"}
    assert reader.put(url, json={"items": [*items, fresh]}).status_code == 403                              # thêm dòng cùng loại


def test_read_only_density_is_kept_and_cannot_be_set_on_create(env, reader):
    env.mine.density = 1.5
    env.db.commit()
    got = data(reader.patch(f"/api/boms/{env.mine.id}", json={"note": "n", "density": 9}))
    assert float(got["density"]) == 1.5 and got["note"] == "n"
    body = {"product_id": env.s.p.hh.id, "base_qty": 1}
    assert reader.post("/api/boms", json={**body, "density": 2}).status_code == 403
    assert reader.post("/api/boms", json=body).status_code == 201


def test_reader_of_semi_finished_cannot_change_or_create_its_bom(env, reader):
    reopen(env.db, env.core)
    assert reader.get(f"/api/boms/{env.core.id}").status_code == 200
    assert reader.patch(f"/api/boms/{env.core.id}", json={"note": "x"}).status_code == 403
    assert reader.delete(f"/api/boms/{env.core.id}").status_code == 403
    assert reader.post("/api/boms", json={"product_id": env.s.p.btpr.id, "base_qty": 1}).status_code == 403


# ── Lượt rà độc lập 29/12/2026 ─────────────────────────────────────────────────
def test_line_signature_cannot_be_guessed_without_the_server_key(env, user):
    """Chữ ký tính cả dòng đang giấu: băm trần thì dò ra được mã và lượng của dòng đó."""
    import hashlib
    import json

    from app.modules.bom.line_rules import VALUE_FIELDS
    from app.modules.bom.lines_signature import _plain

    got = data(user.get(f"/api/boms/{env.theirs.id}"))["lines_signature"]
    lines = env.db.query(BomLine).filter_by(bom_id=env.theirs.id).order_by(BomLine.line_no, BomLine.id).all()
    raw = json.dumps([[ln.id, *[_plain(getattr(ln, f)) for f in VALUE_FIELDS]] for ln in lines], ensure_ascii=False, separators=(",", ":"))
    assert got and got != hashlib.sha256(raw.encode()).hexdigest()[:len(got)]


def test_read_only_line_keeps_its_unit(env, reader):
    """Gửi đơn vị trống từng làm máy tự điền đơn vị tồn vào dòng chỉ xem."""
    url = f"/api/boms/{env.mine.id}/lines"
    items = _payload(data(reader.get(f"/api/boms/{env.mine.id}")))
    core = next(i for i in items if i["line_role"] == 8)
    env.s.p.btpr.stock_unit_id = env.s.u.kg.id
    env.db.commit()
    bad = [{**i, "unit_id": None} if i is core else i for i in items]
    assert reader.put(url, json={"items": bad}).status_code == 403
    env.db.query(BomLine).filter_by(id=core["id"]).update({"unit_id": None})         # dòng cũ chưa có đơn vị
    env.db.commit()
    assert reader.put(url, json={"items": bad}).status_code == 200
    env.db.expire_all()
    assert env.db.get(BomLine, core["id"]).unit_id is None


def test_label_check_skips_a_label_line_holding_a_hidden_item(env, user):
    env.db.add(BomLine(bom_id=env.theirs.id, line_no=9, line_role=LABEL, component_id=env.s.p.btpr.id, component_code=env.s.p.btpr.code,
                       qty=1, qty_basis=1, supplied_by=1))
    env.db.commit()
    _clean(user.get(f"/api/products/{env.s.p.hh.id}/bom-label-check"))


def test_loop_error_names_the_chain_only_to_who_sees_every_bom(env, world, client_as):  # noqa: F811
    raw_bom = make_bom(env.db, env.s.p.nlt1, [], activate=False)
    loop = [{"line_role": OTHER, "component_id": env.s.p.hh.id, "qty": "1", "qty_basis": 1, "supplied_by": 1}]
    world.grant("a2", "bom", "all", actions=ALL)
    world.grant("a2", "bom_material", "all", actions=("read", "write"))
    res = client_as(world.actor("a2")).put(f"/api/boms/{raw_bom.id}/lines", json={"items": loop})
    assert res.status_code == 400 and "vòng lặp" in res.text and "HH9036" not in res.text
    world.grant("a3", "bom", "all", actions=ALL)
    for entity, actions in EXTRA.items():
        world.grant("a3", entity, "all", actions=actions)
    res = client_as(world.actor("a3")).put(f"/api/boms/{raw_bom.id}/lines", json={"items": loop})
    assert res.status_code == 400 and "HH9036" in res.text


def test_draft_with_a_hidden_part_cannot_be_deleted(env, user):
    assert user.delete(f"/api/boms/{env.theirs.id}").status_code == 403
    assert env.db.get(Bom, env.theirs.id) is not None


# ── Thêm loại mới ───────────────────────────────────────────────────────────────
@pytest.mark.parametrize("attr,enum", [("line_roles", BomLineRole), ("item_roles", ItemRole)])
def test_every_role_belongs_to_exactly_one_type(attr, enum):
    """Thêm vai dòng hay loại mã mà quên khai ở `core/bom_content.py` là đỏ ở đây."""
    listed = [r for t in bct.BOM_CONTENT_TYPES for r in getattr(t, attr)]
    assert sorted(listed) == sorted(int(r) for r in enum)


def test_undeclared_role_is_hidden_until_all_types_are_held(env, user, world, client_as):  # noqa: F811
    assert bct.list_line_entities(99, 1) == bct.list_line_entities(1, 99) == bct.list_product_entities(99) == bct.ALL_CONTENT
    row = env.db.query(BomLine).filter(BomLine.bom_id == env.theirs.id, BomLine.line_role == CONTAINER).one()
    row.line_role = 99
    env.db.commit()
    assert data(user.get(f"/api/boms/{env.theirs.id}"))["lines"] == []
    assert next(r for r in data(user.get("/api/boms"))["items"] if r["id"] == env.theirs.id)["line_count"] == 0
    env.db.execute(update(Product).where(Product.id == env.s.p.hh.id).values(item_role=99))   # ghi thẳng: ORM chặn mã lạ
    env.db.commit()
    assert {r["id"] for r in data(user.get("/api/boms"))["items"]} == {env.mine.id, env.core.id}
    assert user.get(f"/api/boms/{env.theirs.id}").status_code == 403


def test_role_screen_knows_the_types_and_their_two_scopes(env, world, client_as):  # noqa: F811
    world.grant("a1", "role", "all")
    meta = data(client_as(world.actor("a1")).get("/api/roles/meta"))
    assert meta["owner_only_entities"] == list(bct.CONTENT_ENTITIES) and not set(bct.CONTENT_ENTITIES) & set(meta["public_entities"])
    labels = {e["key"]: e["label"] for e in meta["entities"]}
    assert all(t.label in labels[t.entity] for t in bct.BOM_CONTENT_TYPES)


def test_no_module_reads_the_old_two_level_rule():
    from pathlib import Path

    import app
    hits = [str(p) for p in Path(app.__file__).parent.rglob("*.py") if re.search(r"formula_access|can_read_formula|formula_hidden", p.read_text("utf-8"))]
    assert hits == []


# ── Migration ───────────────────────────────────────────────────────────────────
def test_migration_keeps_what_each_role_could_do(fk_db):  # noqa: F811
    from alembic.migration import MigrationContext
    from alembic.operations import Operations

    from app.modules.role.model import Permission, Role
    roles = {c: Role(code=c, name=c) for c in ("editor", "viewer", "legal", "off")}
    fk_db.add_all(roles.values())
    fk_db.flush()

    def add(code, entity, **can):
        fk_db.add(Permission(role_id=roles[code].id, entity=entity, scope="own", **{f"can_{k}": v for k, v in can.items()}))
    add("editor", "bom", read=True, write=True)
    add("editor", "bom_formula", read=True)
    add("viewer", "bom", read=True)
    add("viewer", "bom_formula", read=True)
    add("legal", "bom", read=True, write=True)
    add("off", "bom", read=True, write=True)
    add("off", "bom_formula", read=False)
    fk_db.flush()
    module = load_migration("noidungdm933_quyen_theo_loai_noi_dung_dinh_muc")
    with Operations.context(MigrationContext.configure(fk_db.connection())):
        module.upgrade()
        fk_db.expire_all()
        fk_db.query(Permission).filter_by(role_id=roles["editor"].id, entity="bom_material").one().scope = "own"      # người quản trị siết lại
        fk_db.flush()
        module.upgrade()
    fk_db.expire_all()
    got = {(c, p.entity): (p.scope, p.can_read, p.can_write) for c, r in roles.items() for p in fk_db.query(Permission).filter_by(role_id=r.id)}
    assert got == {("editor", "bom"): ("all", True, True), ("editor", "bom_formula"): ("all", True, True), ("editor", "bom_material"): ("own", True, True),
                   ("viewer", "bom"): ("all", True, False), ("viewer", "bom_formula"): ("all", True, False), ("viewer", "bom_material"): ("all", True, False),
                   ("legal", "bom"): ("all", True, True),
                   ("off", "bom"): ("all", True, True), ("off", "bom_formula"): ("all", False, False), ("off", "bom_material"): ("all", False, False)}


def test_migration_counts_edit_rights_held_through_another_role(fk_db):  # noqa: F811
    """Một người sửa được nhờ vai A, xem được bán thành phẩm nhờ vai B: trước đây sửa được cả hai phần nên phải giữ."""
    from alembic.migration import MigrationContext
    from alembic.operations import Operations

    from app.modules.role.model import Permission, Role
    from app.modules.user.model import UserRole
    a, b, c = (Role(code=code, name=code) for code in ("a", "b", "c"))
    fk_db.add_all([a, b, c])
    fk_db.flush()
    fk_db.add(Permission(role_id=a.id, entity="bom", can_read=True, can_create=True))
    for role in (b, c):
        fk_db.add(Permission(role_id=role.id, entity="bom_formula", can_read=True))
    fk_db.add_all([UserRole(user_id=1, role_id=a.id), UserRole(user_id=1, role_id=b.id), UserRole(user_id=2, role_id=c.id)])
    fk_db.flush()
    module = load_migration("noidungdm933_quyen_theo_loai_noi_dung_dinh_muc")
    with Operations.context(MigrationContext.configure(fk_db.connection())):
        module.upgrade()
    fk_db.expire_all()
    got = {(p.role_id, p.entity): p.can_write for p in fk_db.query(Permission).filter(Permission.entity != "bom")}
    assert got == {(r.id, e): r is b for r in (b, c) for e in ("bom_formula", "bom_material")}

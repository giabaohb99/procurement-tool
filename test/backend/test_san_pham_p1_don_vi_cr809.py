"""duoc-CR-809 P1: gộp trùng đơn vị, đơn vị chuẩn, khóa ngoài (A11, E8 phần P1) — (S) SQLite.

SQLite so chữ phân biệt hoa thường: nhánh *cùng tên theo collation MySQL* chỉ thử được ở bản (M)
(`scripts/kiem_san_pham_p1_mysql.py`); ở đây thử phần Python (khóa so, cách viết khác, chọn dòng giữ).
"""
import pytest
from sqlalchemy.exc import IntegrityError

from app.modules.catalog.model import ItemGroup, Unit
from app.modules.catalog.name_key import normalize_name_key
from app.modules.catalog.unit_rules import validate_unit_row
from app.modules.product.model import Product, ProductBrand
from san_pham_p1_factory_cr809 import add_brand, add_group, add_product, add_unit, fk_db, load_sanpham809, no_sync  # noqa: F401


def _names(db):
    db.expire_all()
    return {u.name: u for u in db.query(Unit).order_by(Unit.id).all()}


def _merge(db):
    mod = load_sanpham809()
    db.flush()
    res = mod.merge_duplicate_units(db.connection())
    db.commit()
    return res


# ── Gộp trùng ──────────────────────────────────────────────────────────────────
def test_merge_groups_case_space_alias_and_picks_standard_spelling(db):
    add_unit(db, "kg", "KIEM1")            # id nhỏ nhất nhưng KHÔNG đúng chữ chuẩn
    add_unit(db, "Kg", "Kg")               # đúng bảng chuẩn: được giữ
    add_unit(db, "Kg ", "KIEM3")           # dấu cách cuối
    add_unit(db, "KG", "KIEM4")
    add_unit(db, "Lit", "KIEM5")           # chỉ có cách viết khác: nhóm 2 dòng cùng Lít
    add_unit(db, "Lít", "Lít")
    add_unit(db, "gr", "KIEM6")
    add_unit(db, "Gram", "Gram")
    add_unit(db, "Túi/Gói", "KIEM7")
    add_unit(db, "Túi", "Túi")
    add_unit(db, "Doi", "KIEM8")           # không có tên chuẩn: giữ id nhỏ nhất
    add_unit(db, "Đôi", "KIEM9")
    add_unit(db, "Cái", "Cái")
    for code, unit in (("A", "kg"), ("B", "Kg "), ("C", "KG"), ("D", "gr"), ("E", "Lit"), ("F", "Túi/Gói"),
                       ("G", "Đôi"), ("H", "Cái"), ("I", "")):
        add_product(db, code, unit=unit)
    res = _merge(db)
    names = _names(db)
    assert set(names) == {"Kg", "Lít", "Gram", "Túi", "Doi", "Cái"}
    assert res["groups"] == 5 and res["dropped"] == 7
    db.expire_all()
    got = {p.code: p.unit for p in db.query(Product).all()}
    assert got == {"A": "Kg", "B": "Kg", "C": "Kg", "D": "Gram", "E": "Lít", "F": "Túi", "G": "Doi", "H": "Cái", "I": ""}


def test_merge_is_idempotent_and_without_duplicates_does_nothing(db):
    for n in ("Cái", "Kg", "Lít", "Hộp"):
        add_unit(db, n)
    add_product(db, "A", unit="Kg")
    res = _merge(db)
    assert res["groups"] == 0 and res["dropped"] == 0 and res["products_retargeted"] == 0
    assert set(_names(db)) == {"Cái", "Kg", "Lít", "Hộp"}
    add_unit(db, "KG", "K2")
    assert _merge(db)["dropped"] == 1
    assert _merge(db)["groups"] == 0


def test_plan_is_read_only_and_proves_no_duplicates_left(db, no_sync):
    mod = load_sanpham809()
    for n in ("kg", "Kg", "Đôi", "Doi", "Mét"):
        add_unit(db, n, f"C{n}")
    add_product(db, "A", unit="kg")
    before_units = db.query(Unit).count()
    plan = mod.plan_unit_merge(db.connection())
    assert db.query(Unit).count() == before_units and db.query(Product).one().unit == "kg"
    assert len(plan) == 2
    dropped = {i for p in plan for i in p["drop"]}
    left = [normalize_name_key(u.name) for u in db.query(Unit).all() if u.id not in dropped]
    assert len(left) == len(set(left))


def test_plan_on_empty_unit_table(db):
    assert load_sanpham809().plan_unit_merge(db.connection()) == []


# ── Đơn vị chuẩn ───────────────────────────────────────────────────────────────
def _ensure(db):
    mod = load_sanpham809()
    db.flush()
    res = mod.ensure_standard_units(db.connection())
    db.commit()
    db.expire_all()
    return res


def test_ensure_standard_units_assigns_existing_and_inserts_missing(db):
    for n in ("Cái", "Kg", "Lít", "Gram", "Xấp"):
        add_unit(db, n)
    res = _ensure(db)
    units = {u.name: u for u in db.query(Unit).all()}
    assert len(units) == 24 + 1 and res["inserted"] == 24 - 4 and res["assigned"] == 4
    kg, gram = units["Kg"], units["Gram"]
    assert (kg.category, float(kg.factor_to_base), kg.is_base, kg.must_be_whole) == (2, 1000.0, False, False)
    assert (gram.category, float(gram.factor_to_base), gram.is_base) == (2, 1.0, True)
    cai = units["Cái"]
    assert (cai.category, cai.factor_to_base, cai.must_be_whole) == (1, None, True)
    assert units["Xấp"].category == 0                                    # ngoài bảng: nhóm 0
    assert units["Chai"].created_by == 0 and units["Chai"].code == "Chai" and units["Chai"].is_active is True
    for cat in (2, 3, 4, 5):
        assert db.query(Unit).filter(Unit.category == cat, Unit.is_base.is_(True)).count() == 1


def test_ensure_standard_units_is_idempotent_and_keeps_user_edits(db):
    add_unit(db, "Cái")
    _ensure(db)
    cai = db.query(Unit).filter(Unit.name == "Cái").one()
    cai.category = 6
    db.commit()
    res = _ensure(db)
    assert res["inserted"] == 0
    assert db.query(Unit).filter(Unit.name == "Cái").one().category == 6
    assert db.query(Unit).count() == 24


def test_ensure_standard_units_matches_alias_without_inserting_duplicate(db):
    add_unit(db, "gr", "gr")                          # chỉ có cách viết khác của Gram
    add_unit(db, "Túi/Gói", "tg")
    res = _ensure(db)
    names = {u.name for u in db.query(Unit).all()}
    assert "Gram" not in names and "Túi" not in names
    assert res["inserted"] == 22
    gr = db.query(Unit).filter(Unit.name == "gr").one()
    assert gr.category == 2 and gr.is_base is True


def test_ensure_standard_units_avoids_code_collision(db):
    add_unit(db, "Thứ khác", code="Chai")             # mã `Chai` đã bị dòng khác chiếm
    _ensure(db)
    chai = db.query(Unit).filter(Unit.name == "Chai").one()
    assert chai.code != "Chai" and chai.code.startswith("DVT")


# ── Khóa ngoài thật (E8 phần P1) ───────────────────────────────────────────────
def test_foreign_keys_block_deleting_parents_with_products(fk_db):
    db = fk_db
    u = add_unit(db, "Kg")
    g = add_group(db, "Chai")
    b = add_brand(db)
    add_product(db, "P1", stock_unit_id=u.id, item_group_id=g.id, brand_id=b.id)
    for row in (u, g, b):
        db.delete(row)
        with pytest.raises(IntegrityError):
            db.flush()
        db.rollback()


def test_foreign_keys_accept_null_and_reject_unknown_id(fk_db, no_sync):
    db = fk_db
    add_product(db, "OK")                              # mọi cột nối để NULL
    with pytest.raises(IntegrityError):
        add_product(db, "BAD", brand_id=999)
    db.rollback()


def test_legal_name_id_has_foreign_key_after_p3(fk_db, no_sync):
    """duoc-CR-812 đảo bài P1: `legal_name_id` có khóa ngoài thật tới `tab_legal_name`."""
    from app.modules.legal_name.model import LegalName

    with pytest.raises(IntegrityError):
        add_product(fk_db, "LN", legal_name_id=12345)        # id lạ bị từ chối
    fk_db.rollback()
    add_product(fk_db, "LN-NULL")                              # NULL lưu được
    row = LegalName(code="TEN-THU-L9001", name="Tên thử L9001")
    fk_db.add(row)
    fk_db.commit()
    add_product(fk_db, "LN-OK", legal_name_id=row.id)          # id có thật lưu được
    assert fk_db.query(Product).filter(Product.legal_name_id == row.id).count() == 1


def test_deleting_parent_without_products_is_allowed(fk_db):
    db = fk_db
    add_product(db, "P1")
    g = add_group(db, "Trống")
    db.delete(g)
    db.commit()
    assert db.query(ItemGroup).filter(ItemGroup.name == "Trống").count() == 0


def test_unit_name_is_unique(db):
    add_unit(db, "Kg")
    db.add(Unit(code="K2", name="Kg"))
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()


def test_brand_code_is_unique(db):
    add_brand(db, "IDA")
    db.add(ProductBrand(code="IDA", name="khác"))
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()


# ═══ Đợt B: luật đơn vị ở CRUD chung, CSV chung (C3, C20) ═══════════════════════
from decimal import Decimal  # noqa: E402

from hdld_factory import client_as  # noqa: E402,F401


def _unit_client(world, client_as, actions=("read", "create", "write", "delete", "import", "export")):  # noqa: F811
    world.grant("a1", "unit", "all", actions=actions)
    world.grant("a1", "item_group", "all", actions=actions)
    return client_as(world.actor("a1"))


def _post(c, name, **kw):
    return c.post("/api/units", json={"name": name, **kw})


def test_post_rejects_duplicate_name_by_fold_key(db, world, client_as):  # noqa: F811
    c = _unit_client(world, client_as)
    assert _post(c, "Kg").status_code == 201
    for dup in ("kg", " KG ", "Kg  "):
        res = _post(c, dup)
        assert res.status_code == 400 and "trùng tên" in res.json()["error"]["message"]
    assert _post(c, "Đôi").status_code == 201
    assert _post(c, "Doi").status_code == 400                      # khác dấu cũng là trùng
    assert db.query(Unit).count() == 2


def test_single_base_per_physical_group(db, world, client_as):  # noqa: F811
    c = _unit_client(world, client_as)
    assert _post(c, "Gram", category=2, is_base=True, factor_to_base=1).status_code == 201
    res = _post(c, "Gram2", category=2, is_base=True, factor_to_base=1)
    assert res.status_code == 400 and "đã có đơn vị gốc" in res.json()["error"]["message"]
    assert _post(c, "Kg", category=2, factor_to_base=1000).status_code == 201
    assert _post(c, "ML", category=3, is_base=True, factor_to_base=1).status_code == 201     # nhóm khác: được
    assert _post(c, "Cái", category=1, is_base=True, factor_to_base=1).status_code == 400    # nhóm đếm không có gốc
    assert _post(c, "Túi", category=6, is_base=True, factor_to_base=1).status_code == 400
    assert _post(c, "Mm", category=4, is_base=True, factor_to_base=2).status_code == 400     # gốc phải hệ số 1
    assert _post(c, "Cm", category=4, is_base=True).status_code == 400                       # trống hệ số cũng không


def test_patch_cannot_create_second_base_or_rename_to_duplicate(db, world, client_as):  # noqa: F811
    c = _unit_client(world, client_as)
    gram = _post(c, "Gram", category=2, is_base=True, factor_to_base=1).json()["data"]
    kg = _post(c, "Kg", category=2, factor_to_base=1000).json()["data"]
    assert c.patch(f"/api/units/{kg['id']}", json={"is_base": True, "factor_to_base": 1}).status_code == 400
    assert c.patch(f"/api/units/{kg['id']}", json={"name": "gram"}).status_code == 400
    assert c.patch(f"/api/units/{kg['id']}", json={"name": "KG"}).status_code == 200            # đổi hoa thường chính mình: được
    assert gram["id"]


def test_used_unit_locks_factor_category_and_base_flag(db, world, client_as):  # noqa: F811
    c = _unit_client(world, client_as)
    gram = _post(c, "Gram", category=2, is_base=True, factor_to_base=1).json()["data"]
    kg = _post(c, "Kg", category=2, factor_to_base=1000).json()["data"]
    cai = _post(c, "Cái").json()["data"]
    free = _post(c, "Tấn", category=2, factor_to_base=1000000).json()["data"]
    add_product(db, "P1", unit="Kg")
    add_product(db, "P2", unit="Gram")
    add_product(db, "P3", unit="Cái")
    url = lambda u: f"/api/units/{u['id']}"  # noqa: E731
    assert c.patch(url(kg), json={"factor_to_base": 999}).status_code == 400                    # đổi hệ số đang có
    assert c.patch(url(kg), json={"factor_to_base": None}).status_code == 400
    assert c.patch(url(kg), json={"category": 3}).status_code == 400                            # đổi nhóm
    assert c.patch(url(gram), json={"is_base": False}).status_code == 400                       # bỏ cờ gốc
    assert c.patch(url(kg), json={"symbol": "kg", "must_be_whole": True}).status_code == 200    # trường khác vẫn sửa được
    assert c.patch(url(kg), json={"name": "Ký"}).status_code == 200                              # đổi tên: lan xuống mã
    db.expire_all()
    assert db.query(Product).filter_by(code="P1").one().unit == "Ký"
    # hệ số TRỐNG sang có: được dù đã dùng
    assert c.patch(url(cai), json={"factor_to_base": 1}).status_code == 200
    # đơn vị chưa dùng: sửa thoải mái
    assert c.patch(url(free), json={"factor_to_base": 5, "category": 3}).status_code == 200


def test_factor_limits_return_422(db, world, client_as):  # noqa: F811
    c = _unit_client(world, client_as)
    assert _post(c, "Big", category=2, factor_to_base=10 ** 14).status_code == 422
    assert _post(c, "Frac", category=2, factor_to_base="0.12345678901").status_code == 422
    assert _post(c, "Zero", category=2, factor_to_base=0).status_code == 422


def _csv(header, rows):
    body = ",".join(header) + "\n" + "\n".join(",".join(r) for r in rows) + "\n"
    return {"file": ("u.csv", body.encode("utf-8"), "text/csv")}


def test_csv_rejects_duplicate_rows_but_keeps_valid_ones(db, world, client_as):  # noqa: F811
    c = _unit_client(world, client_as)
    _post(c, "Kg")
    files = _csv(["Mã", "Tên ĐVT"], [["N1", "kg"], ["N2", "Mét"], ["N3", "mét"], ["N4", "Hộp"]])
    res = c.post("/api/units/import/csv", files=files)
    assert res.status_code == 200, res.text
    msg = res.json()["message"]
    assert "Bỏ qua 2 dòng vi phạm luật" in msg and "trùng tên" in msg
    assert sorted(u.name for u in db.query(Unit).all()) == ["Hộp", "Kg", "Mét"]    # dòng 'mét' trùng dòng 'Mét' CÙNG tệp


def test_import_row_matched_by_name_only_never_respells_the_unit(db):
    """MySQL so tên không phân biệt hoa thường nên CSV đưa "Kg" vào `existing` cho dòng "N1,kg"; SQLite không tái hiện được."""
    kg = add_unit(db, "Kg", "DV1")
    for row in ({"code": "N1", "name": "kg"}, {"code": "", "name": "KG"}, {"name": "kg"}):
        assert "trùng tên" in (validate_unit_row(db, kg, row) or ""), row
    assert validate_unit_row(db, kg, {"code": "N1", "name": "Kg"}) is None      # đúng cách viết: cập nhật như cũ
    assert validate_unit_row(db, kg, {"code": "dv1", "name": "kg"}) is None     # khớp theo mã: được sửa cách viết
    assert validate_unit_row(db, kg, {"code": "DV1"}) is None                   # tệp không có cột tên


def test_csv_cannot_break_used_unit_rules_or_rename_nl(db, world, client_as):  # noqa: F811
    c = _unit_client(world, client_as)
    nl = add_group(db, "NL", code="PLONL")
    res = c.post("/api/item-groups/import/csv", files=_csv(["Mã", "Phân loại"], [[nl.code, "Nguyên liệu"], ["PLOX", "Khác"]]))
    assert res.status_code == 200 and "Bỏ qua 1 dòng vi phạm luật" in res.json()["message"]
    db.expire_all()
    assert db.get(ItemGroup, nl.id).name == "NL" and db.query(ItemGroup).filter_by(code="PLOX").count() == 1


def test_delete_unit_with_products_returns_400_not_500(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    c = _unit_client(world, client_as)
    kg = _post(c, "Kg").json()["data"]
    add_product(db, "P1", stock_unit_id=kg["id"])
    res = c.delete(f"/api/units/{kg['id']}")
    assert res.status_code == 400 and "đang được dùng" in res.json()["error"]["message"]
    assert Decimal("1") == 1


# ── Danh sách đơn vị: lọc nhóm và tên đơn vị gốc (duoc-CR-867) ─────────────────
def test_unit_list_filters_by_category_and_names_the_base_unit(db, world, client_as):  # noqa: F811
    add_unit(db, "Gram", category=2, factor_to_base=1, is_base=True)
    add_unit(db, "Kg", category=2, factor_to_base=1000)
    add_unit(db, "Chai", category=6)
    world.grant("a1", "unit", "all", actions=("read",))
    c = client_as(world.actor("a1"))

    def rows(query):
        res = c.get(f"/api/units?page_size=50&{query}")
        assert res.status_code == 200, res.text
        return {r["name"]: r["base_unit_name"] for r in res.json()["data"]["items"]}

    assert rows("") == {"Gram": "Gram", "Kg": "Gram", "Chai": ""}
    assert rows("category=2") == {"Gram": "Gram", "Kg": "Gram"}
    assert rows("category=6") == {"Chai": ""}
    assert rows("category=0") == {}                      # 0 là "chưa phân nhóm", không phải "tất cả"
    assert len(rows("category=abc")) == 3                # gõ tay sai: bỏ qua, không lỗi

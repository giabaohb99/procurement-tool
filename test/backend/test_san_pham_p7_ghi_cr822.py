"""P7a đợt 2, bộ ghi mã / trạng thái / tính chất (duoc-CR-822): idempotent, không đè sửa tay, lỗi một mã không chết lô. Chỉ dữ liệu giả."""
from san_pham_p7_ghi_dung_chung_cr822 import base_data, candidate, factory_of, runner_for, snapshot
from sqlalchemy import select

from app.modules.product.model import Product
from app.modules.product_attribute.model import AttributeOption, AttributeValue
from app.modules.production_data_loader.apply_links_attributes import apply_links, apply_options, apply_values, attribute_items
from app.modules.production_data_loader.apply_products import apply_products, apply_statuses
from app.modules.legal_name.model import LegalName, LegalNameProduct


def _product(db, code):
    return db.execute(select(Product).where(Product.code == code).execution_options(populate_existing=True)).scalars().first()


def test_create_then_second_run_is_all_skipped_and_never_overwrites_hand_edits(db):
    d = base_data(db)
    cands = {c.key: c for c in (candidate("NH001", "Nhãn giả một", d["unit"], d["group"]), candidate("NH002", "Nhãn giả hai", d["unit"], d["group"]))}
    run = runner_for(db)
    ids = apply_products(run, cands, snapshot(), {}, d["user"])
    assert run.entities[("tab_product", "ADD")] == 2 and set(ids) == {"nh001", "nh002"}
    row = _product(db, "NH001")
    assert (row.stock_unit_id, row.item_group_id, row.item_role, row.created_by) == (d["unit"], d["group"], 1, d["user"])
    row.name = "Tên người sửa tay"
    db.commit()
    again = runner_for(db)
    apply_products(again, cands, snapshot(), {}, d["user"])
    assert again.counts[("product", "skipped")] == 2 and not again.entities
    assert _product(db, "NH001").name == "Tên người sửa tay"


def test_existing_code_only_fills_blank_cells_decided_at_write_time(db):
    d = base_data(db)
    mine = candidate("NH010", "Tên nguồn", d["unit"], d["group"], values={"trade_name": "Nhãn hiệu nguồn"})
    from app.modules.catalog.model import Unit
    other = Unit(code="chai", name="Chai", created_by=1, updated_by=1)
    db.add(other)
    db.add(Product(code="NH010", name="Tên người nhập", stock_unit_id=None, item_group_id=None, created_by=1, updated_by=1))
    db.commit()
    stale = snapshot(products={"nh010": {"id": _product(db, "NH010").id}})
    row = _product(db, "NH010")
    row.stock_unit_id = other.id                                   # người điền ô đơn vị SAU lúc lập kế hoạch
    db.commit()
    run = runner_for(db)
    apply_products(run, {mine.key: mine}, stale, {}, d["user"])
    got = _product(db, "NH010")
    assert got.name == "Tên người nhập" and got.stock_unit_id == other.id           # không đè tên, không đè đơn vị mới điền
    assert got.item_group_id == d["group"] and got.trade_name == "Nhãn hiệu nguồn"   # chỉ điền ô còn trống
    assert run.entities[("tab_product", "UPDATE")] == 1


def test_bad_row_is_reported_and_next_code_still_loads(db):
    d = base_data(db)
    bad = candidate("NH020", "x" * 300, d["unit"], d["group"])
    good = candidate("NH021", "Nhãn tốt", d["unit"], d["group"])
    run = runner_for(db)
    ids = apply_products(run, {bad.key: bad, good.key: good}, snapshot(), {}, d["user"])
    assert set(ids) == {"nh021"} and [x.loai for x in run.plan.discs] == ["L13"]


def test_status_changes_only_from_default_and_carries_the_automatic_note(db):
    d = base_data(db)
    a = candidate("NH030", "A", d["unit"], d["group"], values={"biz_status": 3, "design_status": 0})
    b = candidate("NH031", "B", d["unit"], d["group"], values={"biz_status": 3, "design_status": 0})
    run = runner_for(db)
    ids = apply_products(run, {a.key: a, b.key: b}, snapshot(), {}, d["user"])
    hand = _product(db, "NH031")
    hand.biz_status = 2                                            # người đã đổi trạng thái
    db.commit()
    apply_statuses(run, {a.key: a, b.key: b}, ids, 9, d["user"])
    assert (_product(db, "NH030").biz_status, _product(db, "NH031").biz_status) == (3, 2)
    assert run.entities[("product_status", "UPDATE")] == 1
    from app.modules.audit.model import AuditLog
    msg = db.execute(select(AuditLog.message).where(AuditLog.action == "product_status")).scalars().one()
    assert "Nạp từ nguồn, lô 9" in msg


def test_attributes_options_and_second_run_adds_nothing_and_keeps_existing_values(db):
    d = base_data(db)
    c1 = candidate("NH040", "A", d["unit"], d["group"], raw={"capacity": "500ml", "neck": 24})
    c2 = candidate("NH041", "B", d["unit"], d["group"], raw={"capacity": "1L"})
    cands = {c.key: c for c in (c1, c2)}
    run = runner_for(db)
    ids = apply_products(run, cands, snapshot(), {}, d["user"])
    items = {k: attribute_items(c) for k, c in cands.items()}
    apply_options(run, items, factory_of(db), d["user"])
    apply_values(run, cands, items, ids, factory_of(db), d["user"])
    assert run.entities[("tab_attribute_option", "ADD")] == 1 and run.entities[("tab_attribute_value", "ADD")] == 3
    value = db.execute(select(AttributeValue).where(AttributeValue.source_id == ids["nh041"], AttributeValue.attribute_id == d["attrs"]["dung_tich"])
                       .execution_options(populate_existing=True)).scalars().one()
    value.value_num = 777                                          # người sửa tay
    db.commit()
    again = runner_for(db)
    apply_options(again, items, factory_of(db), d["user"])
    apply_values(again, cands, items, ids, factory_of(db), d["user"])
    assert not again.entities and db.query(AttributeOption).count() == 1
    db.expire_all()
    assert float(db.get(AttributeValue, value.id).value_num) == 777


def test_legal_link_only_fills_products_without_a_name(db):
    d = base_data(db)
    names = [LegalName(code=f"LN-{i}", name=f"Tên {i}", category=9, is_active=True, created_by=1, updated_by=1) for i in (1, 2, 3)]
    db.add_all(names)
    db.commit()
    c1, c2 = candidate("NH050", "A", d["unit"], d["group"], legal_key="k1"), candidate("NH051", "B", d["unit"], d["group"], legal_key="k1")
    run = runner_for(db)
    ids = apply_products(run, {c.key: c for c in (c1, c2)}, snapshot(), {}, d["user"])
    held = _product(db, "NH051")
    held.legal_name_id = names[1].id                               # đã gắn tên khác
    db.commit()
    apply_links(run, {c.key: c for c in (c1, c2)}, ids, {"k1": [names[0].id, names[2].id]}, d["user"])       # hai pháp lý cùng tên: gắn đủ cả hai
    linked = db.query(LegalNameProduct.legal_name_id).filter_by(product_id=_product(db, "NH050").id).all()
    assert {i for i, in linked} == {names[0].id, names[2].id}
    assert _product(db, "NH050").legal_name_id == names[0].id and _product(db, "NH051").legal_name_id == names[1].id
    assert run.entities[("product_legal_link", "ADD")] == 1

"""duoc-CR-876: giá thành trên bản định mức — số tiền, đổi đơn vị, bản con, bên lo, thiếu giá, phí gia công, quyền, số truy vấn."""
from datetime import date
from decimal import Decimal
from itertools import count as counter

import pytest
from sqlalchemy import event, select

from app.modules.bom import lifecycle_service as ls
from app.modules.bom.cost_service import compute_bom_cost
from app.modules.bom.model import BomFee
from app.modules.product_price.model import ProductPriceLedger, ProductPriceQuote
from app.modules.purchase_order.model import PurchaseOrder
from app.modules.supplier.model import Supplier
from san_pham_p4_api_cr814 import (CONTAINER, INTERMEDIATE, RAW, USER, add_units, bom_client, build_sample, client_as, data,  # noqa: F401
                                   detail_msg, fk_db, line, make_bom, make_products, no_sync)
from san_pham_p4_factory_cr814 import CAP, CARTON, CLIENT, FEE, LABEL, PROCESSOR

SOURCE_IDS = counter(1)


def buy(db, product, price, unit="Cái", day=date(2026, 10, 1), company_id=1):
    row = ProductPriceLedger(product_code=product.code, price=Decimal(str(price)), unit=unit, price_date=day, source_type=1, line_stage=1,
                             company_id=company_id, source_id=next(SOURCE_IDS))
    db.add(row)
    db.commit()


def cost_of(db, bom, **kw):
    return compute_bom_cost(db, bom.id, **kw)[0]


def by_code(cost):
    return {ln.component_code or ln.component_text: ln for ln in cost.lines}


@pytest.fixture
def base(fk_db):  # noqa: F811
    from types import SimpleNamespace
    u = add_units(fk_db)
    return SimpleNamespace(db=fk_db, u=u, p=make_products(fk_db, u))


def test_carton_is_split_not_rounded_up_and_units_convert(base):
    db, u, p = base.db, base.u, base.p
    buy(db, p.cht, 3000)
    buy(db, p.thc, 12000)
    buy(db, p.nlt1, 200000, unit="Kg")
    bom = make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER), line(p.thc, "1", u.cai, CARTON, basis=2),
                              line(p.nlt1, "30", u.gram, RAW)], carton=20, base_unit=u.chai)
    c = cost_of(db, bom)
    assert (c.materials, c.core, c.unit_cost) == (Decimal(3600), Decimal(6000), Decimal(9600))     # 3000 + 12000/20; 30 Gram x 200.000/Kg
    assert c.is_complete and not c.has_fee


def test_loss_percent_and_base_qty_are_applied(base):
    db, u, p = base.db, base.u, base.p
    buy(db, p.nlt1, 100, unit="Kg")
    bom = make_bom(db, p.btpr, [line(p.nlt1, "500", u.kg, RAW, loss_pct="10")], base_qty=1000, base_unit=u.kg)
    assert cost_of(db, bom).unit_cost == Decimal(55)


def test_missing_price_is_reported_never_counted_as_zero(base):
    db, u, p = base.db, base.u, base.p
    buy(db, p.cht, 3000)
    bom = make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER), line(p.nap, "1", u.cai, CAP),
                              line(None, "1", u.cai, LABEL, component_text="Nhãn in logo"),
                              line(p.thc, "1", u.cai, CARTON, basis=2)], base_unit=u.chai)
    c = cost_of(db, bom)
    lines = by_code(c)
    assert not c.is_complete and c.missing_count == 3 and c.unit_cost == 3000
    assert lines["NAP9001"].status == "missing" and lines["NAP9001"].amount is None and lines["NAP9001"].reason == "Chưa có giá mua"
    assert "Chưa gắn mã" in lines["Nhãn in logo"].reason and "quy cách thùng" in lines["THC9001"].reason


def test_zero_price_purchase_is_not_a_price(base):
    db, u, p = base.db, base.u, base.p
    buy(db, p.cht, 0)
    assert cost_of(db, make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER)], base_unit=u.chai)).missing_count == 1


def test_client_and_processor_lines_are_excluded(base):
    db, u, p = base.db, base.u, base.p
    for x in (p.cht, p.nap, p.nhg):
        buy(db, x, 1000)
    c = cost_of(db, make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER), line(p.nap, "1", u.cai, CAP, by=CLIENT),
                                        line(p.nhg, "1", u.cai, LABEL, by=PROCESSOR)], base_unit=u.chai))
    assert c.unit_cost == 1000 and c.is_complete
    assert [ln.status for ln in c.lines] == ["ok", "excluded", "excluded"]


def test_core_uses_child_bom_when_never_purchased_and_purchase_price_wins(base):
    db, u, p = base.db, base.u, base.p
    buy(db, p.nlt1, 100000, unit="Kg")
    child = make_bom(db, p.btpr, [line(p.nlt1, "500", u.kg, RAW)], base_qty=1000, base_unit=u.kg, density="1.05")
    db.add(BomFee(bom_id=child.id, fee_role=11, amount=2000))
    db.commit()
    bom = make_bom(db, p.hh, [line(p.btpr, "1", u.lit, INTERMEDIATE)], base_unit=u.chai)
    c = cost_of(db, bom)
    assert c.unit_cost == Decimal("54600") and c.lines[0].price_source == "child_bom"               # (50.000 + 2.000) x 1,05 Kg
    assert c.lines[0].child_bom_id == child.id
    buy(db, p.btpr, 60000, unit="Kg")
    c = cost_of(db, bom)
    assert c.unit_cost == Decimal("63000") and c.lines[0].price_source == "purchase"


def test_child_bom_missing_a_price_makes_parent_missing(base):
    db, u, p = base.db, base.u, base.p
    make_bom(db, p.btpr, [line(p.nlt1, "1", u.kg, RAW)], base_unit=u.kg)
    c = cost_of(db, make_bom(db, p.hh, [line(p.btpr, "1", u.kg, INTERMEDIATE)], base_unit=u.chai))
    assert c.missing_count == 1 and "còn thiếu 1 khoản giá" in c.lines[0].reason


def test_unconvertible_purchase_unit_is_missing_but_blank_unit_packaging_is_assumed(base):
    db, u, p = base.db, base.u, base.p
    buy(db, p.nlt1, 500000, unit="Bao")
    buy(db, p.nlt2, 500000, unit="Lít")
    buy(db, p.cht, 3000, unit="")
    c = cost_of(db, make_bom(db, p.hh, [line(p.nlt1, "1", u.kg, RAW), line(p.nlt2, "1", u.kg, RAW), line(p.cht, "1", u.cai, CONTAINER)],
                             base_unit=u.chai))
    assert c.missing_count == 2 and "Bao" in c.lines[0].reason and "tỷ trọng" in c.lines[1].reason
    assert c.lines[2].amount == 3000 and c.lines[2].price_unit == "Cái"                              # sổ giá trống thì theo đơn vị danh mục


def test_quote_beats_last_purchase(base):
    db, u, p = base.db, base.u, base.p
    buy(db, p.cht, 3000)
    db.add(ProductPriceQuote(product_code=p.cht.code, supplier_code="A", price=Decimal(3300), valid_from=date(2026, 11, 1), source_type=1))
    db.commit()
    c = cost_of(db, make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER)], base_unit=u.chai))
    assert c.unit_cost == 3300 and c.lines[0].price_source == "quote" and c.lines[0].price_date == date(2026, 11, 1)


# ── phí gia công ────────────────────────────────────────────────────────────────
def test_fee_line_without_amount_is_missing_until_entered(base):
    db, u, p = base.db, base.u, base.p
    buy(db, p.cht, 1000)
    bom = make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER), line(None, "1", None, FEE, component_text="Phí phối")], base_unit=u.chai)
    c = cost_of(db, bom)
    assert c.missing_count == 1 and {f.fee_role: f.status for f in c.fees} == {11: "missing", 12: "none", 13: "none"}
    db.add(BomFee(bom_id=bom.id, fee_role=11, amount=0))                                             # 0 là khai rõ không có phí
    db.commit()
    c = cost_of(db, bom)
    assert c.is_complete and c.has_fee and c.unit_cost == 1000


def test_fees_api_saves_on_active_bom_masks_message_and_revision_copies(base, world, client_as):  # noqa: F811
    db, u, p = base.db, base.u, base.p
    buy(db, p.cht, 1000)
    bom = make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER)], base_unit=u.chai)
    c = bom_client(world, client_as, extra=(("product", ("read",)), ("bom_cost", ("read", "write"))))
    out = data(c.put(f"/api/boms/{bom.id}/fees", json={"items": [{"fee_role": 11, "amount": 500}, {"fee_role": 12, "amount": "250.5"}]}))
    assert out["unit_cost"] == "1750.50" and out["fees_total"] == "750.50" and out["unit_name"] == "Chai"
    out = data(c.put(f"/api/boms/{bom.id}/fees", json={"items": [{"fee_role": 12, "amount": None}]}))
    assert [f["entered"] for f in out["fees"]] == ["500.00", None, None]
    from app.modules.audit.model import AuditLog
    msgs = [m for m in db.scalars(select(AuditLog.message).where(AuditLog.entity == "bom", AuditLog.entity_id == bom.id)) if "Sửa phí" in m]
    assert msgs and all("500" not in m for m in msgs)
    new = ls.revise_bom(db, bom.id, USER).bom
    assert [(f.fee_role, f.amount) for f in db.scalars(select(BomFee).where(BomFee.bom_id == new.id))] == [(11, Decimal(500))]
    assert c.delete(f"/api/boms/{new.id}").status_code == 200
    ls.retire_bom(db, bom.id, "thôi", USER)
    assert c.put(f"/api/boms/{bom.id}/fees", json={"items": [{"fee_role": 11, "amount": 1}]}).status_code == 400


@pytest.mark.parametrize("item", [{"fee_role": 10, "amount": 1}, {"fee_role": 11, "amount": -1}, {"fee_role": 11, "amount": "1.234"},
                                  {"fee_role": 11, "amount": "NaN"}, {"fee_role": 11, "amount": 10 ** 17}])
def test_fees_api_rejects_bad_values(base, world, client_as, item):  # noqa: F811
    bom = make_bom(base.db, base.p.hh, [], base_unit=base.u.chai, activate=False)
    c = bom_client(world, client_as, extra=(("bom_cost", ("read", "write")),))
    assert c.put(f"/api/boms/{bom.id}/fees", json={"items": [item]}).status_code == 422


# ── quyền, phạm vi, số truy vấn ─────────────────────────────────────────────────
def test_cost_needs_both_permissions(base, world, client_as):  # noqa: F811
    bom = make_bom(base.db, base.p.hh, [line(base.p.cht, "1", base.u.cai, CONTAINER)], base_unit=base.u.chai)
    url = f"/api/boms/{bom.id}"
    assert bom_client(world, client_as, key="a1").get(f"{url}/cost").status_code == 403                # chỉ bom.read
    world.grant("a2", "bom_cost", "all", actions=("read", "write"))
    assert client_as(world.actor("a2")).get(f"{url}/cost").status_code == 403                          # chỉ bom_cost
    viewer = bom_client(world, client_as, key="a3", extra=(("bom_cost", ("read",)),))
    assert viewer.get(f"{url}/cost").status_code == 200 and viewer.get("/api/boms/999999/cost").status_code == 404
    assert viewer.put(f"{url}/fees", json={"items": [{"fee_role": 11, "amount": 1}]}).status_code == 403
    assert "bom_cost" not in str(viewer.get(url).json()) and "fees" not in data(viewer.get(url))


def test_price_source_shows_order_and_supplier_only_with_permission(base, world, client_as):  # noqa: F811
    """Số đơn chỉ hiện với người mở được đơn đó, nhà cung cấp chỉ hiện khi có `supplier.read` (duoc-CR-877)."""
    db = base.db
    db.add_all([PurchaseOrder(id=502, code="PO00502", company_id=1, supplier_code="TD"), Supplier(code="TD", name="Tân Đức")])
    db.add(ProductPriceLedger(product_code=base.p.cht.code, price=Decimal(1690), unit="Cái", price_date=date(2026, 10, 1), source_type=2,
                              line_stage=1, company_id=1, source_id=next(SOURCE_IDS), doc_id=502, supplier_code="TD"))
    db.commit()
    bom = make_bom(db, base.p.hh, [line(base.p.cht, "1", base.u.cai, CONTAINER)], base_unit=base.u.chai)

    def login(key, *extra):
        return bom_client(world, client_as, key=key, extra=(("bom_cost", ("read",)), *extra))

    def source(client):
        ln = data(client.get(f"/api/boms/{bom.id}/cost"))["lines"][0]
        assert ln["price"] == "1690" and ln["price_origin"] == 2
        return ln["price_doc_id"], ln["price_doc_code"], ln["price_supplier"], ln["price_supplier_name"]

    assert source(login("a1")) == (0, "", "", "")
    assert source(login("a2", ("purchase_order", ("read",)))) == (502, "PO00502", "", "")
    assert source(login("a3", ("supplier", ("read",)))) == (0, "", "TD", "Tân Đức")
    db.get(PurchaseOrder, 502).is_deleted = True
    db.commit()
    assert source(client_as(world.actor("a2")))[:2] == (0, "")


def test_scope_condition_limits_ledger_rows(base):
    db, u, p = base.db, base.u, base.p
    buy(db, p.cht, 1000, company_id=1, day=date(2026, 9, 1))
    buy(db, p.cht, 9999, company_id=2, day=date(2026, 10, 1))
    bom = make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER)], base_unit=u.chai)
    assert cost_of(db, bom).unit_cost == 9999 and cost_of(db, bom, scope_cond=ProductPriceLedger.company_id == 1).unit_cost == 1000


def test_query_count_does_not_grow_with_lines(base):
    db, u, p = base.db, base.u, base.p
    small = make_bom(db, p.hh, [line(p.cht, "1", u.cai, CONTAINER)], base_unit=u.chai)
    big = make_bom(db, p.thc, [line(x, "1", u.cai, 7) for x in (p.cht, p.nap, p.nhg)] * 10, base_unit=u.cai)

    def count(bom) -> int:
        seen = []
        hook = lambda *a: seen.append(1)  # noqa: E731
        event.listen(db.get_bind(), "before_cursor_execute", hook)
        try:
            cost_of(db, bom)
        finally:
            event.remove(db.get_bind(), "before_cursor_execute", hook)
        return len(seen)

    assert count(small) == count(big) <= 9

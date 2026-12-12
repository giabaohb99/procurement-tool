"""duoc-CR-815 — hàm đổi mã bên nhà cung cấp (C22, hợp đồng cho Kho K3; B13-1 đến B13-3 của `03-truy-xuat.py`)."""
import dataclasses
import inspect
from decimal import Decimal

import pytest
from sqlalchemy import event

from app.modules.product_supplier_code import resolve as rs
from app.modules.product_supplier_code.resolve import SupplierItemMatch, SupplierItemMiss, resolve_supplier_item, resolve_supplier_items
from san_pham_p5_factory_cr815 import PENDING, STOPPED, add_pair, fk_db, make_world, raw_pair  # noqa: F401


@pytest.fixture
def w(fk_db):
    world = make_world(fk_db)
    db, p, s = world.db, world.p, world.s
    add_pair(db, p.cht, s.a, "A-001", approve=True)                    # B13-1
    add_pair(db, p.nap, s.a, "A-002")                                  # chờ duyệt (B13-2)
    add_pair(db, p.cht, s.a, "A-001-L", approve=True, condition=2)     # B13-3
    return world


def ask(w, code, cond=1, supplier=None):
    return resolve_supplier_items(w.db, (supplier or w.s.a).id, [(code, cond)])[(code, cond)]


def test_r1_to_r3_match_the_sample_of_file_03(w):
    hit = resolve_supplier_item(w.db, w.s.a.id, "A-001")
    assert hit.product_code == "CHT9001" and hit.conversion_factor == Decimal(1) and hit.supplier_unit_id is None
    assert resolve_supplier_item(w.db, w.s.a.id, "A-002") is None                      # chờ duyệt
    assert ask(w, "A-002").reason == "pending_only"
    assert resolve_supplier_item(w.db, w.s.a.id, "A-001-L", 2).product_code == "CHT9001"
    assert ask(w, "A-001", 2).reason == "not_found"                                     # 2 không lùi về 1 (quyết 11)
    assert ask(w, "A-001-L", 1).reason == "not_found"


def test_r4_checking_condition_resolves_like_normal_and_reports_condition_used(w):
    hit = ask(w, "A-001", 4)
    assert hit.product_code == "CHT9001" and hit.stock_condition == 1


def test_r5_trim_case_and_accent_insensitive_but_result_key_keeps_input(w):
    out = resolve_supplier_items(w.db, w.s.a.id, [("  a-001 ", 1), ("Á-001", 1), ("a​-001", 1)])
    assert all(isinstance(v, SupplierItemMatch) for v in out.values()) and set(out) == {("  a-001 ", 1), ("Á-001", 1), ("a​-001", 1)}


@pytest.mark.parametrize("code", ["", "   ", "​"])
def test_r6_empty_code(w, code):
    assert ask(w, code).reason == "empty_code"


@pytest.mark.parametrize("cond", [0, 5, -1, True, "1", None])
def test_r7_bad_condition(w, cond):
    assert ask(w, "A-001", cond).reason == "bad_condition"


def test_r8_stopped_pair_is_not_found(w):
    from app.modules.product_supplier_code import write_service as ws
    pair = w.db.query(rs.Pair).filter_by(supplier_item_code="A-001").one()
    ws.stop_pair(w.db, pair.id, 1)
    assert ask(w, "A-001").reason == "not_found"


def test_r9_two_approved_pairs_of_different_products_are_ambiguous(w):
    raw_pair(w.db, w.p.nap, w.s.a, "a-001")                            # dữ liệu cũ mơ hồ, chỉ SQLite phân biệt hoa thường
    assert ask(w, "A-001").reason == "ambiguous"


def test_r9b_same_product_twice_is_not_ambiguous(w):
    raw_pair(w.db, w.p.cht, w.s.a, "a-001")
    assert ask(w, "A-001").product_code == "CHT9001"


def test_r10_r11_factor_units_and_missing_stock_unit(w):
    add_pair(w.db, w.p.nap, w.s.a, "A-THUNG", approve=True, supplier_unit_id=w.u.thung.id, conversion_factor="24")
    hit = ask(w, "A-THUNG")
    assert hit.conversion_factor == Decimal("24") and hit.supplier_unit_name == "Thùng" and hit.stock_unit_name == "Cái"
    add_pair(w.db, w.p.vtk, w.s.a, "A-VTK", approve=True)
    assert ask(w, "A-VTK").stock_unit_id is None


def test_r13_other_supplier_not_mixed(w):
    assert ask(w, "A-001", supplier=w.s.b).reason == "not_found"


class _Count:
    def __init__(self, db):
        self.n = 0
        self.db = db

    def __enter__(self):
        event.listen(self.db.get_bind(), "before_cursor_execute", self._hit)
        return self

    def __exit__(self, *a):
        event.remove(self.db.get_bind(), "before_cursor_execute", self._hit)

    def _hit(self, *a):
        self.n += 1


def test_r12_r14_one_query_regardless_of_batch_size_and_same_results(w):
    few = [("A-001", 1), ("A-002", 1), ("ZZZ", 1)]
    many = few + [(f"X-{i}", 1) for i in range(597)]
    sid = w.s.a.id                                                       # đọc trước: thuộc tính hết hạn sau commit là một truy vấn
    with _Count(w.db) as c3:
        small = resolve_supplier_items(w.db, sid, few)
    with _Count(w.db) as c600:
        big = resolve_supplier_items(w.db, sid, many)
    assert c3.n == 1 and c600.n == 1
    assert all(big[k] == small[k] for k in few) and len(big) == 600
    assert big[("X-5", 1)].reason == "not_found"


def test_contract_for_stock_module_fields_types_and_no_writes(w):
    assert [f.name for f in dataclasses.fields(SupplierItemMatch)] == [
        "pair_id", "product_id", "product_code", "product_name", "product_biz_status", "stock_unit_id", "stock_unit_name",
        "supplier_unit_id", "supplier_unit_name", "conversion_factor", "stock_condition"]
    assert [f.name for f in dataclasses.fields(SupplierItemMiss)] == ["reason", "message"]
    assert isinstance(ask(w, "A-001").conversion_factor, Decimal)
    params = inspect.signature(resolve_supplier_item).parameters
    assert list(params) == ["db", "supplier_id", "supplier_item_code", "stock_condition"] and params["stock_condition"].default == 1
    writes = []
    event.listen(w.db.get_bind(), "before_cursor_execute", lambda c, cur, st, *a: writes.append(st) if st.lstrip()[:6].upper() in ("INSERT", "UPDATE", "DELETE") else None)
    ask(w, "A-001")
    ask(w, "nope")
    assert writes == []
    w.db.rollback()                                                     # không commit: rollback vẫn sạch
    assert ask(w, "A-001").product_code == "CHT9001"


def test_no_query_when_every_input_is_invalid(w):
    sid = w.s.a.id
    with _Count(w.db) as c:
        resolve_supplier_items(w.db, sid, [("", 1), ("A", 9)])
    assert c.n == 0

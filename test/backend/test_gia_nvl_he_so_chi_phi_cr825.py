"""duoc-CR-825 (P8 phần Sản phẩm), phần hệ số lượng, đơn vị hỏng và chi phí (hàm thuần, không DB).

T-03 hệ số theo chín ô bảng phase 01 mục 2 và các ca đơn vị không đổi được (không rơi về hệ số 1) · T-05 `compute_product_cost`: hệ số 1 trùng
số cũ, hệ số 2 nhân đôi phần đó, chai do khách lo cộng 0 không làm chi phí rỗng, nhiều dòng báo 8, đơn vị hỏng thì chi phí cả mã rỗng."""
from decimal import Decimal
from types import SimpleNamespace

import pytest

from app.core.packaging_price_codes import CostTrend, CostWarning
from app.modules.bom.quantity_math import UnitInfo
from app.modules.packaging_cost.bom_parts_service import BomRow
from app.modules.packaging_cost.cost_service import compute_product_cost
from app.modules.packaging_cost.impact_service import product_row
from app.modules.packaging_cost.shared_bom_factors import LineFacts, factor_text, line_factor

D = Decimal
CAI, ML, LIT, CHAI = (UnitInfo(1, "Cái", 1, None, True), UnitInfo(2, "ML", 3, D(1), False), UnitInfo(3, "Lít", 3, D(1000), False),
                      UnitInfo(4, "Chai", 1, None, True))
TABLE = {u.id: u for u in (CAI, ML, LIT, CHAI)}


def _facts(role=1, basis=1, qty=1, unit=None, comp=1, carton=24, box=6, base="2", base_unit=1, stock=1) -> LineFacts:
    return LineFacts(role, None if qty is None else D(str(qty)), basis, unit, comp, carton, box, D(base), base_unit, stock)


# ── T-03 ────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("role,basis,expect", [(1, 1, "0.5"), (4, 1, "12"), (1, 2, "0.041666667"), (4, 2, "1"), (1, 3, "0.166666667"), (4, 3, "4")])
def test_t03_sau_o_he_so(role, basis, expect):
    got = line_factor(_facts(role=role, basis=basis), lambda: TABLE)
    assert got.value is not None and factor_text(got.value) == expect


@pytest.mark.parametrize("kw,why", [
    (dict(stock=None), "unit_missing"), (dict(base_unit=4, stock=1), "unit_category_mismatch"),     # chai -> cái
    (dict(base_unit=2, stock=1), "unit_category_mismatch"),                                           # ml -> cái
    (dict(basis=3, box=0), "box_qty_missing"), (dict(basis=2, carton=0), "carton_qty_missing"),
    (dict(unit=2, comp=1), "unit_category_mismatch"),      # đơn vị dòng khác đơn vị tồn của thành phần
    (dict(qty=None), "qty_missing"), (dict(base="0"), "base_qty_missing"),
])
def test_t03_don_vi_hong_khong_roi_ve_he_so_1(kw, why):
    got = line_factor(_facts(**kw), lambda: TABLE)
    assert got.value is None and got.reason == why


def test_t03_1000_ml_sang_lit_ra_dung():
    got = line_factor(_facts(qty=1000, unit=2, comp=3, base="1"), lambda: TABLE)      # 1000 ml của thành phần tính theo lít
    assert got.value == D(1)
    assert line_factor(_facts(unit=2, comp=3, qty=500, base="1"), lambda: TABLE).value == D("0.5")


# ── T-05 ────────────────────────────────────────────────────────────────────────
def _price(old, new=None):
    return SimpleNamespace(old=D(old), new=D(old if new is None else new), unit="Cái")


PRICES = {"CH": _price(100), "NAP": _price(10), "NH": _price(5), "THL": _price(600), "TH": _price(1200)}


def _cost(codes=None, **extra):
    return compute_product_cost(BomRow("HH", "", "", 12, codes or {1: "CH", 2: "NAP", 3: "NH", 4: "THL", 5: "TH"}, **extra), PRICES)


def test_t05_he_so_1_trung_cu_he_so_2_nhan_doi_phan_do():
    base = _cost()
    assert base.cost_old_bottle == D("100") + D("10") + D("5") + D("600") / 12 + D("1200") / 12
    assert _cost(factors={1: D(1), 2: D(1), 3: D(1), 4: D(1), 5: D(1)}).cost_old_bottle == base.cost_old_bottle
    assert _cost(factors={2: D(2)}).cost_old_bottle == base.cost_old_bottle + D(10)
    assert _cost(factors={4: D(3)}).cost_old_bottle == base.cost_old_bottle + 2 * D(600) / 12


def test_t05_chai_do_khach_lo_cong_0_khong_lam_chi_phi_rong():
    c = _cost({2: "NAP", 3: "NH"}, outsourced_roles=frozenset({1}))
    assert c.cost_old_bottle == D(15)
    kinds = {k for k, _ in c.warnings}
    assert CostWarning.MISSING_BOTTLE_PRICE not in kinds and (CostWarning.OUTSOURCED_ROLE, 1) in [(k, int(r)) for k, r in c.warnings]
    nap = _cost({1: "CH", 3: "NH"}, outsourced_roles=frozenset({2}))
    assert CostWarning.MISSING_COMPONENT_CODE not in {k for k, _ in nap.warnings} and nap.cost_old_bottle == D(105)


def test_t05_nhieu_dong_canh_bao_8_va_don_vi_hong_chi_phi_rong():
    assert CostWarning.MULTI_LINE_ROLE in {k for k, _ in _cost(multi_line_roles=frozenset({3})).warnings}
    bad = _cost(unconvertible_roles=frozenset({1}))
    assert bad.cost_old_bottle is None and bad.trend == CostTrend.NO_PRICE
    kinds = {k for k, _ in bad.warnings}
    assert CostWarning.UNIT_NOT_CONVERTIBLE in kinds and CostWarning.MISSING_BOTTLE_PRICE not in kinds


def test_t05_product_row_them_truong_factor():
    cost = _cost(factors={2: D("0.5")})
    row = product_row(BomRow("HH", "n", "p", 12, {1: "CH", 2: "NAP"}), cost, {})
    assert [p["factor"] for p in row["parts"]][:3] == ["1", "0.5", "1"]

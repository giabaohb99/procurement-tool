"""duoc-CR-825 (P8 phần Sản phẩm), phần sáu hàm đọc bảng chung, hệ số, chi phí và đối chiếu.

T-02 `load_bom_rows` hai nguồn · T-04 đối chiếu cấu trúc · T-06 số truy vấn hai vị trí · T-07 `fg-options`, `bom-source`, tên pháp lý · T-08 mã nhóm NL · T-11 tương đương sáu hàm ·
T-12 so từng sản phẩm. Dữ liệu bảng chung dựng KHÁC bảng cũ có chủ ý (trừ T-02, T-06, T-12 dùng bộ song sinh)."""
from decimal import Decimal

import pytest
from sqlalchemy import select

from app.modules.packaging_cost.bom_parts_service import component_codes_query, list_bom_products, load_bom_rows, usage_by_code
from app.modules.packaging_cost.bom_source_switch import force_bom_source
from app.modules.packaging_cost.history_product_pairs import build_bom_pairs, count_bom_products
from app.modules.packaging_cost.legacy_bom_diff import diff_structure
from app.modules.packaging_cost.legacy_bom_numbers import compare_numbers, legacy_fingerprint
from app.modules.packaging_cost.model import PackagingBomPart
from app.modules.user.model import User
from bom_source_mirror_cr825 import rebuild_shared_from_legacy
from gia_nvl_chung_factory_cr825 import product, shared_bom, units
from hdld_factory import client_as  # noqa: F401  (fixture)
from lich_lam_viec_factory import count_queries
from so_gia_factory_cr784 import add_ledger, add_products, build_bom

D = Decimal
def _legacy(db, fg, bottle, cap="", **over):
    row = build_bom(fg_code=fg, fg_name=f"Sản phẩm {fg}", legal_name=f"Pháp lý {fg}", bottle_code=bottle, cap_code=cap, carton_qty=10,
                    created_by=1, updated_by=1, **over)
    db.add(row)
    db.commit()


# ── T-02, T-06, T-12: bộ song sinh ──────────────────────────────────────────────
@pytest.fixture
def twin(db):
    add_products(db, ("CH1", "Chai 1", "Cái"), ("CH2", "Chai 2", "Cái"), ("NAP", "Nắp", "Cái"), ("TH", "Thùng", "Cái"))
    add_ledger(db, "CH1", 100, "2026-01-01")
    add_ledger(db, "CH2", 80, "2026-01-01")
    add_ledger(db, "CH2", 90, "2026-02-01")
    add_ledger(db, "NAP", 10, "2026-01-01")
    add_ledger(db, "TH", 1200, "2026-01-01")
    _legacy(db, "HH1", "CH1", "NAP", carton_code="TH")
    _legacy(db, "HH2", "CH2", "NAP")
    _legacy(db, "HH3", "CH1")
    rebuild_shared_from_legacy(db)


def _view(db, shared: bool) -> dict:
    with force_bom_source(shared):
        pairs = build_bom_pairs([])
        return {"rows": [(r.fg_code, r.fg_name, r.legal_name, r.carton_qty, dict(r.codes)) for r in load_bom_rows(db)],
                "usage": usage_by_code(db), "codes": set(db.scalars(component_codes_query(db))),
                "pairs": set(db.execute(select(pairs.c.fg_code, pairs.c.fg_name, pairs.c.code, pairs.c.role)).all()),
                "count": db.scalar(select(count_bom_products([]))), "options": list_bom_products(db)}


def test_t02_sau_ham_giong_nhau_tren_bo_song_sinh(db, twin):
    assert _view(db, False) == _view(db, True)
    with force_bom_source(True):
        assert [r.fg_code for r in load_bom_rows(db, fg_codes=["HH2"])] == ["HH2"]
        assert [r.fg_code for r in load_bom_rows(db, uses_codes=["TH"])] == ["HH1"]
        assert load_bom_rows(db, fg_codes=[]) == [] and load_bom_rows(db, uses_codes=[]) == []
        assert usage_by_code(db, ["NAP"]) == {"NAP": 2}


def test_t02_dau_phieu_rong_khac_nghia_co_chu_y(db, twin):
    db.add(build_bom(fg_code="HHRONG", fg_name="Rỗng", carton_qty=5, created_by=1, updated_by=1))
    db.commit()
    rebuild_shared_from_legacy(db)
    old, new = _view(db, False), _view(db, True)
    assert "HHRONG" in {r[0] for r in old["rows"]} and "HHRONG" not in {r[0] for r in new["rows"]}
    assert old["count"] == new["count"] + 1


def test_t06_so_truy_van_hai_vi_tri_bang_nhau(db, twin):
    def run(shared):
        with force_bom_source(shared):
            def go():
                load_bom_rows(db)
                usage_by_code(db)
                db.execute(component_codes_query(db)).all()
                db.execute(select(build_bom_pairs([]).c.code)).all()
                db.execute(select(count_bom_products([]))).all()
                list_bom_products(db)
            return len(count_queries(db, go)[1])
    assert run(False) == run(True) == 6


def test_t12_so_tung_san_pham_khong_lech_tren_bo_song_sinh(db, twin):
    assert compare_numbers(db) == {}


# ── T-04 ────────────────────────────────────────────────────────────────────────
def test_t04_moi_loai_lech_ra_dung_nhom_va_dau_van_tay_doi(db):
    u = units(db)
    _legacy(db, "HHL1", "CHL1", "NAPL1", label_code="NHL1", carton_label_code="TLL1", carton_code="THL1")
    _legacy(db, "HHL2", "CHL2")
    db.add(build_bom(fg_code="HHL3", fg_name="Rỗng", carton_qty=3, created_by=1, updated_by=1))
    db.commit()
    before = legacy_fingerprint(db)
    lines = [(1, "CHL1", {"loss_pct": 3}), (2, "NAPX", {}), (3, "NHL1", {"qty": 2, "qty_basis": 1}), (3, "NHL9", {}),
             (4, "TLL1", {"supplied_by": 2}), (5, "THL1", {"unit_id": u.ml.id}), (7, "VTK", {})]
    shared_bom(db, "HHL1", lines, unit=u.cai, carton=8)
    shared_bom(db, "HHSO", [(1, "CHSO", {})], unit=u.cai)
    shared_bom(db, "HHAO", [(1, "CHAO", {"supplied_by": 2})], unit=u.cai)
    shared_bom(db, "HHPO", [(1, "CHPO", {})], unit=u.cai, processor_id=1)
    shared_bom(db, "HHBO", [(1, "CHBO", {"supplied_by": 3}), (2, "NAPBO", {})], unit=u.cai)
    found = diff_structure(db)
    assert {"only_legacy", "only_shared", "diff_code", "diff_carton_qty", "multi_line_role", "outsourced_role", "outsourced_bottle",
            "all_outsourced", "processor_only_default", "unit_not_convertible", "legacy_empty", "loss_pct",
            "role_beyond_five"} <= set(found)
    assert ("HHL2", "") in found["only_legacy"] and ("HHL3", "") in found["legacy_empty"]
    assert any("vai 2" in d for c, d in found["diff_code"] if c == "HHL1")
    assert [c for c, _ in found["all_outsourced"]] == ["HHAO"] and found["outsourced_bottle"][0][0] == "HHBO"
    part = db.query(PackagingBomPart).first()
    part.part_code = "DOI"
    db.commit()
    after = legacy_fingerprint(db)
    assert after["digest"] != before["digest"] and after["parts"] == before["parts"]


# ── T-11 ────────────────────────────────────────────────────────────────────────
def test_t11_tuong_duong_sau_ham_vai_nhieu_dong_dong_dau_do_khach_he_so_khac_1(db):
    u = units(db)
    shared_bom(db, "HHM1", [(1, "CHM1", {}), (2, "NAPM", {"qty": 2}), (2, "NAPM2", {}), (3, "NHM", {"supplied_by": 2}),
                            (3, "NHM2", {}), (5, "THM", {})], unit=u.cai, carton=12)
    shared_bom(db, "HHM2", [(1, "CHM2", {"supplied_by": 3}), (2, "NAPM", {})], unit=u.cai, carton=6)
    shared_bom(db, "HHM3", [(1, "CHM1", {}), (4, "TLM", {"qty_basis": 3})], unit=u.cai, carton=10, box=5)
    with force_bom_source(True):
        rows = load_bom_rows(db)
        pairs = build_bom_pairs([])
        got_pairs = set(db.execute(select(pairs.c.fg_code, pairs.c.code, pairs.c.role)).all())
        assert {r.fg_code for r in rows} == {"HHM1", "HHM2", "HHM3"} == {c for c, _ in list_bom_products(db)}
        expected_codes = {c for r in rows for c in r.code_set()}
        assert set(db.scalars(component_codes_query(db))) == expected_codes
        assert usage_by_code(db) == {c: sum(1 for r in rows if c in r.code_set()) for c in expected_codes}
        assert got_pairs == {(r.fg_code, c, role) for r in rows for role, c in r.codes.items()}
        assert db.scalar(select(count_bom_products([]))) == len(rows)
        by = {r.fg_code: r for r in rows}
        assert by["HHM1"].codes == {1: "CHM1", 2: "NAPM", 5: "THM"} and by["HHM1"].outsourced_roles == {3}     # Q13: vai 3 theo dòng đầu
        assert by["HHM1"].multi_line_roles == {2, 3} and by["HHM1"].factors[2] == D(2)
        assert by["HHM2"].codes == {2: "NAPM"} and by["HHM2"].outsourced_roles == {1}
        assert by["HHM3"].factors[4] == D(2)               # 1 x C(10) / B(5)


# ── T-07, T-08 ──────────────────────────────────────────────────────────────────
@pytest.fixture
def api(db, seed, client_as):  # noqa: F811
    return client_as(db.get(User, seed.u_req_id))


def test_t07_fg_options_bom_source_va_ten_phap_ly_chu(db, seed, api, cap_quyen, monkeypatch, twin):
    from app.modules.packaging_cost import bom_source_switch as sw
    assert api.get("/api/packaging-cost/bom-source").status_code == 403           # chưa có khóa nào của cụm
    cap_quyen(seed.u_req_id, "packaging_history", scope="all", read=True)
    off = api.get("/api/packaging-cost/bom-source").json()["data"]
    assert off == {"shared": False, "uncovered": 0}
    options_old = api.get("/api/packaging-cost/fg-options").json()["data"]
    monkeypatch.setattr(sw, "_read_setting", lambda: True)
    on = api.get("/api/packaging-cost/bom-source").json()["data"]
    assert on == {"shared": True, "uncovered": 0}
    assert api.get("/api/packaging-cost/fg-options").json()["data"] == options_old


def test_t07_ten_phap_ly_la_cot_chu_khong_noi_tab_legal_name(db):
    u = units(db)
    shared_bom(db, "HHPL", [(1, "CHPL", {})], unit=u.cai, legal_name="Tên chữ")
    from app.modules.legal_name.model import LegalName
    db.add(LegalName(code="PL1", name="Tên khác hẳn"))
    db.commit()
    seen: list[str] = []
    from sqlalchemy import event
    event.listen(db.get_bind(), "before_cursor_execute", lambda c, cur, stmt, *a: seen.append(stmt))
    with force_bom_source(True):
        assert [r.legal_name for r in load_bom_rows(db)] == ["Tên chữ"]
    assert not any("tab_legal_name" in s for s in seen)


def test_t08_ma_nhom_nl_khong_lot_vao_man_vtbb(db, seed, api, cap_quyen, monkeypatch):
    from app.modules.packaging_cost import bom_source_switch as sw
    u = units(db)
    shared_bom(db, "HHNL", [(1, "NLX", {}), (2, "NAPNL", {})], unit=u.cai)
    product(db, "NLX", item_group="NL")
    db.commit()
    add_ledger(db, "NLX", 50, "2026-01-01")
    add_ledger(db, "NAPNL", 10, "2026-01-01")
    cap_quyen(seed.u_req_id, "packaging_price_list", scope="all", read=True)
    monkeypatch.setattr(sw, "_read_setting", lambda: True)
    body = api.get("/api/packaging-cost/price-list").json()["data"]
    codes = {r["code"] for r in body["rows"]} if "rows" in body else {r["code"] for r in body["items"]}
    assert "NAPNL" in codes and "NLX" not in codes

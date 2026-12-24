"""duoc-CR-825 (P8 phần Sản phẩm), phần bộ chọn SQL, công tắc và bài canh.

T-01 `chosen_internal_boms` chọn đúng bản như `pick_boms(exact, nơi làm trống)` rơi `card` lấy bản đầu, từng mã (200 mã ngẫu nhiên hạt cố định;
bản MySQL ở `backend/scripts/kiem_san_pham_p8_mysql.py`). T-09 không đọc bản nháp / chờ duyệt / hết hiệu lực / bản thuế / bản có công ty / vai 6
trở lên / dòng không mã + bài canh `line_role` 1 đến 5. T-10 công tắc đọc một lần mỗi lượt gọi, chặn bật khi còn mã chưa phủ."""
import random
from pathlib import Path

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from app.core.bom_codes import BomPurpose, BomStatus
from app.core.request_context import RequestContext, reset_context, set_context
from app.modules.bom import pick_sql
from app.modules.bom.model import Bom
from app.modules.bom.pick import pick_boms
from app.modules.bom.pick_sql import chosen_internal_boms, chosen_packaging_lines
from app.modules.packaging_cost import bom_source_switch as sw
from app.modules.packaging_cost.bom_source_coverage import count_uncovered
from app.modules.packaging_cost import shared_bom_reader
from app.modules.packaging_cost.shared_bom_reader import load_bom_rows
from app.modules.setting import service as setting_service
from gia_nvl_chung_factory_cr825 import product, shared_bom, units
from so_gia_factory_cr784 import build_bom

def _random_boms(db, u, n=200, seed=825):
    rng = random.Random(seed)
    used: set[tuple] = set()
    ids = {}
    for i in range(n):
        code = f"HHP{i:03d}"
        owner = product(db, code, stock_unit_id=u.cai.id)
        ids[code] = owner.id
        for version in range(1, rng.randint(1, 4) + 1):
            processor, purpose = rng.choice([None, None, 1, 2]), rng.choice([1, 1, 1, 2])
            company, status = rng.choice([None, None, None, 1]), rng.choice([1, 2, 3, 3, 3, 4])
            default = rng.random() < 0.7
            key = (owner.id, processor, purpose, company)
            if status == 3 and default:
                if key in used:
                    default = False
                else:
                    used.add(key)
            db.add(Bom(code=f"B{i}-{version}", product_id=owner.id, product_code=code, version_no=version, status=status,
                       is_default=default, processor_id=processor, purpose=purpose, company_id=company, carton_qty=version,
                       base_unit_id=u.cai.id, created_by=1, updated_by=1))
    db.commit()
    return ids


def _expected(db, product_id: int):
    exact = pick_boms(db, [product_id], None, int(BomPurpose.INTERNAL), None, mode="exact")[product_id]
    if exact.bom_id:
        return exact.bom_id
    card = pick_boms(db, [product_id], None, int(BomPurpose.INTERNAL), None, mode="card")[product_id]
    return card.bom_id or (card.candidates[0] if card.candidates else None)


def test_t01_bo_chon_sql_trung_pick_boms_tung_ma(db):
    u = units(db)
    ids = _random_boms(db, u)
    got = {r.product_id: r.id for r in db.execute(select(chosen_internal_boms()))}
    assert len(got) > 40
    for pid in ids.values():
        assert got.get(pid) == _expected(db, pid)
    subset = ["HHP003", "HHP004", "HHP010"]
    part = {r.product_id: r.id for r in db.execute(select(chosen_internal_boms(subset)))}
    assert part == {ids[c]: got[ids[c]] for c in subset if ids[c] in got}
    assert db.execute(select(chosen_internal_boms([]))).all() == []


def test_t09_khong_doc_ban_khong_hieu_luc_vai_ngoai_cum_dong_khong_ma(db):
    u = units(db)
    ok = [(1, "CH1", {}), (2, "NAP1", {}), (6, "HOP1", {}), (9, "NLX", {}), (11, "PHI", {})]
    shared_bom(db, "HHA", ok, unit=u.cai)
    for i, status in enumerate((BomStatus.DRAFT, BomStatus.PENDING, BomStatus.RETIRED), start=1):
        shared_bom(db, f"HHS{i}", [(1, f"CHS{i}", {})], unit=u.cai, status=status)
    shared_bom(db, "HHTAX", [(1, "CHTAX", {})], unit=u.cai, purpose=BomPurpose.TAX)
    shared_bom(db, "HHCTY", [(1, "CHCTY", {})], unit=u.cai, company_id=1)
    shared_bom(db, "HHNOCODE", [(1, "CHNC", {"component_id": None})], unit=u.cai)
    rows = {r.fg_code: r for r in load_bom_rows(db)}
    assert set(rows) == {"HHA"}
    assert rows["HHA"].codes == {1: "CH1", 2: "NAP1"}            # vai 6, 9, 11 không bao giờ được đọc
    lines = chosen_packaging_lines()
    assert {r.line_role for r in db.execute(select(lines.c.line_role))} == {1, 2}


def test_bai_canh_dieu_kien_vai_1_den_5_o_where():
    src = Path(pick_sql.__file__).read_text(encoding="utf-8")
    assert "line_role.between(ROLE_MIN, ROLE_MAX)" in src
    assert "ROLE_MIN, ROLE_MAX = min(PACKAGING_ROLES), max(PACKAGING_ROLES)" in src
    from app.core.bom_codes import PACKAGING_ROLES
    assert PACKAGING_ROLES == (1, 2, 3, 4, 5)
    reader = Path(shared_bom_reader.__file__).read_text(encoding="utf-8")
    assert "BomLine" not in reader and "pick_boms" not in reader and "select_bom" not in reader   # chỉ đi qua pick_sql


def test_t10_cong_tac_doc_mot_lan_moi_luot_goi(monkeypatch):
    calls = []
    monkeypatch.setattr(sw, "_read_setting", lambda: calls.append(1) or len(calls) == 1)
    assert sw.is_shared_bom_source() is True and sw.is_shared_bom_source() is False       # ngoài lượt gọi: đọc thẳng mỗi lần
    calls.clear()
    token = set_context(RequestContext())
    try:
        first = sw.is_shared_bom_source()
        assert all(sw.is_shared_bom_source() == first for _ in range(3)) and len(calls) == 1   # trong lượt gọi: một lần
    finally:
        reset_context(token)
    token = set_context(RequestContext())                                                  # lượt sau: đọc lại
    try:
        sw.is_shared_bom_source()
        assert len(calls) == 2
    finally:
        reset_context(token)
    with sw.force_bom_source(True):
        assert sw.is_shared_bom_source() is True
    with sw.force_bom_source(False):
        assert sw.is_shared_bom_source() is False


def test_t10_khong_khai_khoa_thi_tat():
    assert sw._read_setting() is False


def test_t10_luu_cau_hinh_bat_bi_chan_khi_con_ma_chua_phu(db, app_settings_tu_db):
    u = units(db)
    db.add(build_bom(fg_code="HHOLD", fg_name="Cũ", bottle_code="CHOLD", carton_qty=6, created_by=1, updated_by=1))
    db.commit()
    assert count_uncovered(db) == 1
    with pytest.raises(HTTPException) as err:
        setting_service.save(db, {"packaging_bom_source_shared": True}, 1)
    assert err.value.status_code == 422 and "1 mã" in err.value.detail
    setting_service.save(db, {"packaging_bom_source_shared": False}, 1)                   # tắt luôn được
    shared_bom(db, "HHOLD", [(1, "CHOLD", {})], unit=u.cai, carton=6)
    assert count_uncovered(db) == 0
    setting_service.save(db, {"packaging_bom_source_shared": True}, 1)

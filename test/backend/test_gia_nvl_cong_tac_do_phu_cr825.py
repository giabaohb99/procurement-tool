"""duoc-CR-825 (P8), bài bổ sung sau rà mã độc lập: chặn bật công tắc, độ phủ theo cặp (mã hàng hóa, mã thành phần), bộ đệm
`/bom-source`, đường ra của script đối chiếu, ô nhớ nguồn của RequestContext không rò giữa lượt gọi / luồng."""
import threading
from pathlib import Path

import pytest
from fastapi import HTTPException

from app.core.request_context import RequestContext, reset_context, set_context
from app.modules.packaging_cost import bom_source_coverage as cov
from app.modules.packaging_cost import bom_source_switch as sw
from app.modules.packaging_cost.bom_source_coverage import count_uncovered, count_uncovered_cached, uncovered_codes
from app.modules.setting import service as setting_service
from gia_nvl_chung_factory_cr825 import shared_bom, units
from lich_lam_viec_factory import count_queries
from so_gia_factory_cr784 import build_bom

KEY = "packaging_bom_source_shared"


def _legacy(db, fg, **codes):
    db.add(build_bom(fg_code=fg, fg_name=fg, carton_qty=6, created_by=1, updated_by=1, **codes))
    db.commit()


# ── 1a. Chặn bật công tắc ───────────────────────────────────────────────────────
def test_bat_bi_chan_khi_con_ma_chua_phu_va_tat_luon_duoc(db, app_settings_tu_db):
    _legacy(db, "HHSW1", bottle_code="CHSW1")
    with pytest.raises(HTTPException) as err:
        setting_service.save(db, {KEY: True}, 1)
    assert err.value.status_code == 422
    setting_service.save(db, {KEY: False}, 1)            # tắt luôn được dù còn mã chưa phủ


def test_dang_bat_roi_luu_o_khac_khong_kiem_lai(db, app_settings_tu_db, monkeypatch):
    u = units(db)
    _legacy(db, "HHSW2", bottle_code="CHSW2")
    shared_bom(db, "HHSW2", [(1, "CHSW2", {})], unit=u.cai, carton=6)
    setting_service.save(db, {KEY: True}, 1)            # phủ đủ nên bật được
    _legacy(db, "HHSW3", bottle_code="CHSW3")            # sau đó phát sinh mã chưa phủ
    assert count_uncovered(db) == 1
    #  Bộ đệm cấu hình nạp bằng phiên riêng (không thấy SQLite của bài), nên giả "đang bật" ở chính hàm đọc cấu hình.
    real_get = setting_service.app_settings.get
    monkeypatch.setattr(setting_service.app_settings, "get", lambda k: True if k == KEY else real_get(k))
    calls = []
    monkeypatch.setattr(cov, "count_uncovered", lambda d: calls.append(1) or 99)
    setting_service.save(db, {KEY: True, "labor_contract_warn_days": 30}, 1)   # đang bật: không kiểm lại, không chặn
    assert calls == []


def test_khong_dong_den_cong_tac_thi_khong_kiem(db, app_settings_tu_db, monkeypatch):
    monkeypatch.setattr(cov, "count_uncovered", lambda d: pytest.fail("không được kiểm độ phủ"))
    setting_service.save(db, {"labor_contract_warn_days": 30}, 1)


# ── 2. Độ phủ theo cặp ──────────────────────────────────────────────────────────
def test_do_phu_theo_cap_san_pham_cu_nhieu_thanh_phan_ban_chung_it(db):
    u = units(db)
    _legacy(db, "HHCP1", bottle_code="CHCP1", cap_code="NACP1", label_code="NHCP1")
    shared_bom(db, "HHCP1", [(1, "CHCP1", {}), (2, "NACP1", {})], unit=u.cai, carton=6)     # thiếu nhãn
    assert uncovered_codes(db) == ["HHCP1"]
    shared_bom(db, "HHCP2", [(1, "CHCP2", {}), (2, "NACP2", {})], unit=u.cai, carton=6)
    _legacy(db, "HHCP2", bottle_code="CHCP2", cap_code="NACP2")
    assert uncovered_codes(db) == ["HHCP1"]               # đủ cặp thì phủ


def test_do_phu_cap_khac_ma_thanh_phan_la_chua_phu_va_khop_khong_phan_biet_hoa_thuong(db):
    u = units(db)
    _legacy(db, "HH0417.9", bottle_code="chcp3")
    shared_bom(db, "HH417.9", [(1, "CHCP3", {})], unit=u.cai, carton=6)      # fg_key bỏ số 0 đầu, mã thành phần không phân biệt hoa thường
    assert uncovered_codes(db) == []
    _legacy(db, "HHCP4", bottle_code="CHCP4")
    shared_bom(db, "HHCP4", [(1, "CHKHAC", {})], unit=u.cai, carton=6)
    assert uncovered_codes(db) == ["HHCP4"]


def test_do_phu_bo_dau_phieu_cu_khong_thanh_phan_va_dong_do_ben_khac_lo(db):
    u = units(db)
    _legacy(db, "HHCP5")                                                       # rỗng thành phần: không tính (legacy_empty)
    _legacy(db, "HHCP6", bottle_code="CHCP6")
    shared_bom(db, "HHCP6", [(1, "CHCP6", {"supplied_by": 2})], unit=u.cai, carton=6)   # bên khác lo: không phủ
    assert uncovered_codes(db) == ["HHCP6"]


def test_do_phu_so_truy_van_co_dinh(db):
    u = units(db)

    def measure():
        return len(count_queries(db, lambda: uncovered_codes(db))[1])
    _legacy(db, "HHQ0", bottle_code="CHQ0")
    base = measure()
    for i in range(1, 6):
        _legacy(db, f"HHQ{i}", bottle_code=f"CHQ{i}", cap_code=f"NAQ{i}")
        shared_bom(db, f"HHQ{i}", [(1, f"CHQ{i}", {})], unit=u.cai, carton=6)
    assert measure() == base == 2


# ── 4. Bộ đệm /bom-source ───────────────────────────────────────────────────────
def test_bo_dem_giu_ket_qua_roi_xoa_khi_luu_cau_hinh(db, app_settings_tu_db):
    cov.clear_coverage_cache()
    _legacy(db, "HHC1", bottle_code="CHC1")
    assert count_uncovered_cached(db) == 1
    _legacy(db, "HHC2", bottle_code="CHC2")
    assert count_uncovered_cached(db) == 1               # còn đệm
    setting_service.save(db, {KEY: False}, 1)            # lưu công tắc: xóa đệm
    assert count_uncovered_cached(db) == 2


def test_bo_dem_het_han_sau_ttl(db, monkeypatch):
    cov.clear_coverage_cache()
    now = [1000.0]
    monkeypatch.setattr(cov.time, "monotonic", lambda: now[0])
    _legacy(db, "HHT1", bottle_code="CHT1")
    assert count_uncovered_cached(db) == 1
    _legacy(db, "HHT2", bottle_code="CHT2")
    now[0] += cov.CACHE_TTL - 1
    assert count_uncovered_cached(db) == 1
    now[0] += 2
    assert count_uncovered_cached(db) == 2


# ── 1b. Đường ra của script ─────────────────────────────────────────────────────
def test_check_out_path_chan_trong_repo_cho_ngoai_repo(tmp_path):
    from scripts import doi_chieu_dinh_muc_bao_bi as script
    _check_out_path = script._check_out_path
    backend_dir = Path(script.__file__).resolve().parents[1]
    with pytest.raises(SystemExit):
        _check_out_path(str(backend_dir / "ra.xlsx"))
    with pytest.raises(SystemExit):
        _check_out_path(str(backend_dir))
    assert _check_out_path(str(tmp_path / "ra.xlsx")) == (tmp_path / "ra.xlsx").resolve()


# ── 1c. Ô nhớ nguồn của RequestContext ──────────────────────────────────────────
def test_o_nho_khong_ro_giua_luot_goi_va_luong(monkeypatch):
    values = iter([True, False])
    monkeypatch.setattr(sw, "_read_setting", lambda: next(values))
    token = set_context(RequestContext())
    try:
        assert sw.is_shared_bom_source() is True
        seen = {}
        thread = threading.Thread(target=lambda: seen.update(ctx=sw.get_context(), val=sw.is_shared_bom_source()))
        thread.start()
        thread.join()
        assert seen["ctx"] is None and seen["val"] is False      # luồng mới không thấy ngữ cảnh, đọc thẳng cấu hình
        assert sw.is_shared_bom_source() is True                 # ô của lượt này không bị luồng kia đổi
    finally:
        reset_context(token)
    assert RequestContext().packaging_bom_shared is None         # lượt mới bắt đầu trống

"""Bài kiểm phần thuần của script nạp thử thẻ / bảng phần Sản phẩm (duoc-CR-835): bảng dữ liệu nhất quán, đủ nhánh, không đụng nhãn của lô cũ."""
from scripts.nap_thu_ui_the_mobile_local_cr834_chung import CODE_PREFIX, MARK, SITE_PREFIX, make_png
from scripts.nap_thu_ui_the_mobile_local_cr834_dinh_muc import _eight, _thirty_two
from scripts.nap_thu_ui_the_mobile_local_cr834_ma_ncc import PAIRS
from scripts.nap_thu_ui_the_mobile_local_cr834_mua_kho_du_lieu import CASES, DOCS, LOTS, RECEIVE_SITE, SITES
from scripts.nap_thu_ui_the_mobile_local_cr834_phap_ly import NAMES
from scripts.nap_thu_ui_the_mobile_local_cr834_san_pham_du_lieu import PRODUCTS

KEYS = {p["key"] for p in PRODUCTS}


class _FakeCtx:
    """Giả `Ctx2` đủ cho `line()`: trả id theo thứ tự khóa, không đụng DB."""

    def product_id(self, code):
        return 1000 + sorted(KEYS).index(code.replace(CODE_PREFIX, ""))


def test_nhan_lo_khong_dung_nhan_lo_cu():
    # Mã, nhãn, kho của lô này không trùng khuôn với `THUUI-%`, `[THU UI]%`, `THUUI%` của lô CR-825 (câu LIKE của lệnh dọn cũ không khớp lô này).
    assert CODE_PREFIX == "THUUI2-" and not CODE_PREFIX.startswith("THUUI-")
    assert not MARK.startswith("[THU UI]") and SITE_PREFIX == "UIT2" and not SITE_PREFIX.startswith("THUUI")
    assert all(s[0].startswith(SITE_PREFIX) for s in SITES)


def test_san_pham_du_nam_loai_ma_va_nhanh_hien_the():
    assert len(KEYS) == len(PRODUCTS) >= 26                   # đủ để sang trang 2 ở cỡ trang 25
    assert {p["role"] for p in PRODUCTS} == {0, 1, 2, 3, 4}
    assert {p.get("biz", 1) for p in PRODUCTS} == {1, 2, 3}
    assert {p.get("design", 0) for p in PRODUCTS} == set(range(7))
    assert any(p["brand"] is None for p in PRODUCTS) and any(p["brand"] for p in PRODUCTS)
    assert max(len(p["name"]) for p in PRODUCTS) == 200 and all(len(p["name"]) <= 255 for p in PRODUCTS)
    assert any(len(p.get("specs", "")) == 255 for p in PRODUCTS)
    assert {p.get("shelf") for p in PRODUCTS} >= {30, 180, 730}
    assert any(p.get("stock") is False for p in PRODUCTS) and any(p.get("lot") for p in PRODUCTS)


def test_mua_kho_tham_chieu_ma_co_that_va_don_huy_khong_co_lan_nhan():
    assert all(c["product"] in KEYS for c in CASES) and len({c["key"] for c in CASES}) == len(CASES)
    assert all(not c["receipts"] for c in CASES if c.get("cancel")) and {c["company"] for c in CASES} == {1, 2}
    assert set(RECEIVE_SITE.values()) <= {s[0] for s in SITES}
    sites = {s[0] for s in SITES}
    assert all(d["site"] in sites and all(line[0] in KEYS for line in d["lines"]) for d in DOCS) and len({d["key"] for d in DOCS}) == len(DOCS)
    lot_keys = {lot[0] for lot in LOTS}
    assert all(line[3] in lot_keys for d in DOCS for line in d["lines"] if len(line) > 3)


def test_ma_ncc_va_phap_ly_phu_du_ket_cuc_va_khong_trung():
    assert len({(p[0], p[2]) for p in PAIRS}) == len(PAIRS) and all(p[0] in KEYS for p in PAIRS)
    assert {p[7] for p in PAIRS} >= {"mac_dinh", "duyet", "cho", "ngung", "duyet_roi_sua"} and {p[6] for p in PAIRS} == {1, 2, 3}
    assert all(k in KEYS for n in NAMES for k in n[2]) and len({n[0] for n in NAMES}) == len(NAMES)
    docs = [d for n in NAMES for r in n[3] for d in r["docs"]]
    assert any(d["off"] is None for d in docs) and any(d["perp"] for d in docs) and any(d["renew"] for d in docs)
    assert any((d["off"] or 0) < 0 for d in docs) and any(0 < (d["off"] or 0) <= 60 for d in docs) and any((d["off"] or 0) > 300 for d in docs)
    assert max(len(n[3]) for n in NAMES) >= 4 and max(len(r["docs"]) for n in NAMES for r in n[3]) >= 5


def test_bo_dong_dinh_muc_tam_va_ba_muoi_hai_dong_du_vai():
    ctx = _FakeCtx()
    eight, many = _eight(ctx, 7), _thirty_two(ctx, 7)
    assert len(eight) == 8 and len(many) == 32
    assert {ln["line_role"] for ln in many} == set(range(1, 14)) and {ln["supplied_by"] for ln in many} == {1, 2, 3}
    assert {ln["qty_basis"] for ln in many} == {1, 2, 3} and any(ln.get("loss_pct") for ln in many)
    assert any(ln.get("component_bom_id") == 7 for ln in many) and any(ln["qty"] is None for ln in many)


def test_anh_png_hop_le():
    data = make_png(10, 20, 30, size=8)
    assert data[:8] == b"\x89PNG\r\n\x1a\n" and data.endswith(b"IEND\xaeB`\x82")

"""bao-CR-810 — luật 19 nửa chặn: ghi lùi quá số ngày cấu hình (mặc định 7) chỉ người có quyền chốt sổ kho xác nhận được.

Chủ dự án chốt 12/12/2026: giới hạn theo số ngày cấu hình được, người có quyền `stock.approve` được vượt. Trong hạn vẫn chỉ
cảnh báo ghi lùi như cũ. Phiếu hủy được miễn.
"""
import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import CHECKER, build_stock_env, days_ago, make_doc


@pytest.fixture
def env(db):
    return build_stock_env(db)


@pytest.fixture
def backdate_days(monkeypatch):
    """Đặt ô cấu hình `stock_backdate_days`; các ô khác giữ nguyên."""
    from app.core import app_settings

    original = app_settings.get

    def use(value):
        monkeypatch.setattr(app_settings, "get", lambda key: value if key == "stock_backdate_days" else original(key))
    return use


def _post(env, doc, *, may_backdate: bool):
    from app.modules.stock import posting_service

    result = posting_service.post_stock_doc(env.db, doc.id, CHECKER, acknowledged=True, may_backdate=may_backdate)
    if result.posted:
        env.db.commit()
    env.db.expire_all()
    return result


def _receipt_on(env, days: int):
    return make_doc(env, 1, "NHAP_KHAC", [{"qty": "10", "unit_cost": "1000"}], doc_date=days_ago(days).isoformat())


def _rule19_blocks(result) -> list[str]:
    return [i.message for i in result.errors if i.rule == 19]


def test_qua_7_ngay_khong_co_quyen_chot_so_thi_bi_chan(env):
    doc = _receipt_on(env, 8)

    result = _post(env, doc, may_backdate=False)

    assert not result.posted
    assert len(_rule19_blocks(result)) == 1 and "quá 7 ngày" in _rule19_blocks(result)[0]
    env.db.refresh(doc)
    assert doc.status == 1 and doc.doc_no is None


def test_dung_7_ngay_van_xac_nhan_duoc(env):
    doc = _receipt_on(env, 7)

    assert _post(env, doc, may_backdate=False).posted


def test_nguoi_co_quyen_chot_so_duoc_vuot(env):
    doc = _receipt_on(env, 40)

    assert _post(env, doc, may_backdate=True).posted


def test_cau_hinh_0_la_khong_gioi_han_va_so_ngay_theo_cau_hinh(env, backdate_days):
    backdate_days(0)
    assert _post(env, _receipt_on(env, 60), may_backdate=False).posted

    backdate_days(2)
    blocked = _post(env, _receipt_on(env, 3), may_backdate=False)
    assert "quá 2 ngày" in " ".join(_rule19_blocks(blocked))
    assert _post(env, _receipt_on(env, 2), may_backdate=False).posted


def test_cau_hinh_hong_thi_lay_mac_dinh_7(backdate_days):
    from app.modules.stock.rules import backdate_limit_days

    for raw, expected in ((None, 7), ("", 7), ("abc", 7), (-3, 0), (15, 15)):
        backdate_days(raw)
        assert backdate_limit_days() == expected, raw


def test_xem_truoc_cung_bao_chan(env):
    from app.modules.stock import posting_service

    doc = _receipt_on(env, 10)

    result = posting_service.preview_stock_doc(env.db, doc, CHECKER, may_backdate=False)

    assert _rule19_blocks(result)


def test_huy_phieu_cu_theo_ngay_goc_khong_bi_luat_nay_chan(env):
    from app.modules.stock import posting_service

    doc = _receipt_on(env, 30)
    assert _post(env, doc, may_backdate=True).posted

    result = posting_service.cancel_stock_doc(env.db, doc.id, CHECKER, "lập nhầm", on_date=doc.doc_date)

    assert result.posted, [i.message for i in result.errors]


def test_api_lay_quyen_chot_so_lam_quyen_vuot(db, world, client_as):
    """Đường xác nhận đọc quyền `stock.approve` của người bấm: không có thì bị chặn, có thì qua."""
    from datetime import timedelta

    from app.core.vn_time import vn_today
    from app.modules.catalog.model import Unit, Warehouse
    from app.modules.product.model import Product, ProductBrand
    from app.modules.stock.model import StockReason
    from app.modules.stock.reason_seed import ensure_stock_reasons

    kho = Warehouse(code="HL", name="Kho Hà Long", warehouse_type=2, uses_stock_ledger=True)
    chai = Product(code="CPT0001", name="Chai PET", unit="Cái")
    brand = ProductBrand(code="DEGO", name="DEGO", default_company_id=world.co["A"])
    db.add_all([kho, chai, brand, Unit(code="DVT01", name="Cái")])
    ensure_stock_reasons(db)
    db.commit()
    reason = db.query(StockReason).filter(StockReason.code == "NHAP_KHAC").one()

    maker = world.actor("a1")
    maker.grant("stock_doc", "company", actions=("read", "create", "write"))
    plain = world.actor("a2")
    plain.grant("stock_doc", "company", actions=("read", "approve"))
    boss = world.actor("a3")
    boss.grant("stock_doc", "company", actions=("read", "approve"))
    boss.grant("stock", "company", actions=("read", "approve"))

    def new_doc():
        res = client_as(maker).post("/api/stock/docs", json={
            "doc_type": 1, "company_id": world.co["A"], "warehouse_id": kho.id, "reason_id": reason.id,
            "doc_date": (vn_today() - timedelta(days=20)).isoformat(),
            "lines": [{"product_id": chai.id, "brand_id": brand.id, "qty": "5", "unit_cost": "100"}]})
        assert res.status_code == 201, res.text
        return res.json()["data"]["id"]

    blocked = client_as(plain).post(f"/api/stock/docs/{new_doc()}/confirm", json={"acknowledged": True})
    assert blocked.status_code == 400 and "quá 7 ngày" in blocked.text

    passed = client_as(boss).post(f"/api/stock/docs/{new_doc()}/confirm", json={"acknowledged": True})
    assert passed.status_code == 200 and passed.json()["data"]["posted"] is True, passed.text

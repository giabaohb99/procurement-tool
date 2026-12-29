"""Nhắc khi ngày nhập thành phẩm muộn hơn ngày nhận về (A1 chốt 28/12: không chặn, chỉ nhắc khi lượt này làm lệch)."""
from datetime import timedelta

from app.modules.production.model import ProductionReceipt
from test_nhap_kho_don_san_xuat_lat_d import _batch, build_world

CODE = "made_after_home"


def _codes(out):
    return [w["code"] for w in out["warnings"]]


def test_doi_ngay_nhap_sang_sau_ngay_nhan_ve_thi_nhac(db):
    w = build_world(db)
    made_day, home_day = w.today - timedelta(days=6), w.today - timedelta(days=4)
    out = _batch(w, create=[{"kind": 1, "doc_date": made_day.isoformat(), "qty": "3000"}])
    out = _batch(w, create=[{"kind": 4, "doc_date": home_day.isoformat(), "qty": "1000"}])
    assert CODE not in _codes(out)
    made = db.query(ProductionReceipt).filter(ProductionReceipt.kind == 1).one()
    new_day = w.today - timedelta(days=2)
    out = _batch(w, update=[{"id": made.id, "doc_date": new_day.isoformat()}])
    warning = next(x for x in out["warnings"] if x["code"] == CODE)
    assert warning["message"] == (f"Ngày nhập thành phẩm {new_day:%d/%m/%Y} sau ngày nhận về {home_day:%d/%m/%Y}, "
                                  "kiểm lại ngày")
    out = _batch(w, update=[{"id": made.id, "note": "ghi chú"}])
    assert CODE not in _codes(out), "đã lệch từ trước, lượt này không làm lệch thêm: không nhắc lại"


def test_ngay_dung_thu_tu_khong_nhac(db):
    w = build_world(db)
    out = _batch(w, create=[{"kind": 1, "doc_date": (w.today - timedelta(days=3)).isoformat(), "qty": "3000"},
                            {"kind": 4, "doc_date": (w.today - timedelta(days=1)).isoformat(), "qty": "1000"}])
    assert CODE not in _codes(out)

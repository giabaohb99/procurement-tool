"""bao-CR-810 — Rà bản in phiếu kho có số lô, hạn dùng (cea41b1d5; biên bản doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md mục 19)."""
from datetime import date

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc, post
from test_mau_in_phieu_kho_cr810 import _boss, _print, penv  # noqa: F401 — kho ba cấp cho bản in

MONEY = ("unit_cost", "amount", "sale_price", "sale_amount")


def _lot_doc(env, doc_type=2, reason="XUAT_CP", **over):
    from app.modules.stock.model import StockLot

    lot = StockLot(product_id=env.chai.id, product_code=env.chai.code, lot_no="L2610-01", mfg_date=date(2026, 10, 5),
                   exp_date=date(2028, 10, 5))
    env.db.add(lot)
    env.db.commit()
    nm1 = env.nms["NM1"].id
    line = {"lot_id": lot.id, "serial_nos": ["SN-IN-1", "SN-IN-2"]}
    assert post(env, make_doc(env, 1, "NHAP_KHAC", [{**line, "qty": "10", "unit_cost": "7531"}], warehouse_id=nm1)).posted
    doc = make_doc(env, doc_type, reason, [{**line, "qty": "2"}], warehouse_id=nm1, **over)
    assert post(env, doc).posted
    return doc


@pytest.mark.parametrize("template", [1, 4, 8])
def test_phieu_co_lo_khong_lo_gia_khong_in_seri(penv, client_as, template):  # noqa: F811
    """Người không được xem giá, dù gửi bật *In giá*: không có số tiền nào trong cả câu trả lời. Seri không ra bản in."""
    doc = _lot_doc(penv)
    data = _print(client_as(_boss(penv, value=False)), doc.id, template=template, show_value="true")
    (sheet,) = data["sheets"]
    assert sheet["lines"][0]["lot_no"] == "L2610-01"
    assert not set(MONEY) & set(sheet["columns"]) and sheet["total_amount"] is None
    assert all(line[k] is None for line in sheet["lines"] for k in MONEY)
    assert not any(text in str(data) for text in ("7531", "15062", "SN-IN"))


def test_mau_7_co_cot_so_lo_khi_khong_dong_nao_co_lo(penv, client_as):  # noqa: F811
    env = penv
    doc = make_doc(env, 3, "PHAT_HIEN_LOI", [{"qty": "1"}], warehouse_id=env.nms["NM1"].id,
                   to_warehouse_id=env.nms["NML"].id, note="Rách nhãn")
    data = _print(client_as(_boss(env)), doc.id)
    assert data["template"] == 7 and "lot_no" in data["sheets"][0]["columns"]
    assert data["sheets"][0]["lines"][0]["lot_no"] == ""


@pytest.mark.xfail(strict=True, reason="P1 chưa sửa: print_service chỉ đọc số lô, ngày sản xuất; dòng in không có exp_date")
def test_dong_in_co_han_dung_cua_lo(penv, client_as):  # noqa: F811
    doc = _lot_doc(penv)
    line = _print(client_as(_boss(penv)), doc.id)["sheets"][0]["lines"][0]
    assert line["mfg_date"] == "2026-10-05"
    assert line.get("exp_date") == "2028-10-05"

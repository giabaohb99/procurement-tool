"""bao-CR-810 — Trợ lý AI ghi lần nhận vào lần giao cũ ở kho đã bật sổ (tài liệu Kho 03 mục 7.3, lượt rà đồng bộ thứ hai).

Công cụ `draft_po_receipt` / `confirm_draft` kind=po_receipt gửi kèm số gốc (`base.received_qty` = số nhận lúc soạn nháp), nên
luật chặn form không có số gốc (409) không chặn nhầm; lần giao đang chờ được điền số nhận như màn web.
"""
from app.modules.agent_hub import draft_create
from app.modules.catalog.model import Warehouse
from app.modules.purchase_order.model import PODelivery

from test_assistant_ghi_lan_nhan_hang_cr740 import _draft, _receive, kho  # noqa: F401 — fixture dùng chung


def test_tro_ly_dien_lan_giao_dang_cho_o_kho_bat_so(kho, db):
    db.add(Warehouse(code="KHO1", name="Kho 1", uses_stock_ledger=True))
    db.commit()
    pend = _receive(db, kho.po712, "NAP0169", 0, ship=504)
    out = _draft(kho, lines=[{"product_code": "NAP0169", "qty": 504}])
    (row,) = out["draft"]["rows"]
    assert row["op"] == "update" and row["delivery_id"] == pend.id
    draft_create.create(db, kho.staff, "po_receipt", out["draft"])
    db.expire_all()
    d = db.get(PODelivery, pend.id)
    assert (float(d.received_qty), d.received_date) == (504, "2026-11-06")

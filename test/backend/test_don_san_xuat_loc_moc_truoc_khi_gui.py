"""Ô lọc trạng thái đơn hàng sản xuất: các mốc trước khi gửi nơi gia công (Nháp, Đang duyệt, Bị trả lại, Đủ duyệt chờ gửi)."""
from datetime import date

from app.modules.production.model import ProductionOrder
from app.modules.production.order_query import apply_filters, list_orders

PAGE = {"offset": 0, "limit": 50}


def _order(db, code, approval, status=10, mode=1):
    db.add(ProductionOrder(code=code, company_id=1, processor_id=1, order_date=date(2026, 12, 31), approval_state=approval,
                           status=status, status_mode=mode))


def test_loc_va_dem_theo_moc(db):
    _order(db, "NHAP", 1)
    _order(db, "DUYET", 2)
    _order(db, "CHO-GUI", 3)
    _order(db, "DA-GUI", 3, status=80)
    _order(db, "TRA-LAI", 4)
    _order(db, "HUY", 1, status=180)
    _order(db, "DAT-TAY", 2, status=160, mode=2)
    db.commit()
    base = db.query(ProductionOrder)
    codes = lambda state: {o.code for o in apply_filters(base, before_send=state)}
    assert (codes(1), codes(2), codes(3), codes(4)) == ({"NHAP"}, {"DUYET"}, {"CHO-GUI"}, {"TRA-LAI"})

    result = list_orders(db, base, {"before_send": 2}, [], PAGE, ("order_date", "desc"), None)
    assert result["total"] == 1
    #  Đang chọn một mốc thì số đếm của các mốc và trạng thái khác vẫn giữ nguyên.
    assert result["before_send_counts"] == {"1": 1, "2": 1, "3": 1, "4": 1, "5": 0}
    assert result["status_counts"]["80"] == 1

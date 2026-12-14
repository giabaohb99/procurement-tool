"""Tồn kho thành phẩm theo lô và phương án dùng tồn kho cho đơn hàng (14/12/2026).

Kinh doanh đặt hàng → đối chiếu tồn khả dụng theo lô → chọn dùng tồn hay không → phần thiếu thành đơn sản xuất, phần dùng tồn
thành phương án do Điều phối sản xuất duyệt. Điều phối trả lại được cả sau khi duyệt; Kinh doanh chọn lại thì đơn sản xuất được
cộng bù. Tồn theo lô luôn khớp tồn tổng qua phiếu kho, chuyển kho, điều chỉnh, xuất giao.
"""
from datetime import date, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import func

from app.core.production_codes import ProductionRequestStatus as PR, SalesOrderStatus as SS
from app.core.stock_codes import StockPlanStatus as PS
from app.modules.catalog.model import Warehouse
from app.modules.finished_stock.model import FinishedLot
from app.modules.inventory.model import Inventory, InventoryMove
from app.modules.notification.model import Notification
from app.modules.user.model import User
from hdld_factory import client_as  # noqa: F401  (fixture)
from test_don_hang_dieu_phoi_qlsx261207 import FG, TODAY, _confirmed, _order, _run_doc, _stock_doc, err, k, ok  # noqa: F401


def _iso(days: int) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


@pytest.fixture
def s(db, k, cap_quyen, client_as):  # noqa: F811
    """Thêm quyền kho thành phẩm cho người lập (quản trị) và một Điều phối sản xuất (tài khoản DEMONV)."""
    for uid in (k.seed.u_req_id,):
        cap_quyen(uid, "finished_lot", scope="all", read=True, create=True, write=True)
        cap_quyen(uid, "stock_plan", scope="all", read=True, write=True, approve=True)
    nv = db.query(User).filter_by(email="DEMONV").one()
    cap_quyen(nv.id, "stock_plan", scope="all", read=True, write=True, approve=True)
    k.coord, k.coord_id = client_as(nv), nv.id
    db.add(Warehouse(code="KHOGIAO", name="Kho giao hàng"))
    db.commit()
    return k


def _lot(s, lot_no, qty, *, expiry=700, wh="KHOTONG", code=FG, **over):
    return ok(s.c.post("/api/finished-lots", json={
        "company_id": s.ida, "product_code": code, "warehouse_code": wh, "lot_no": lot_no, "qty": qty,
        "mfg_date": _iso(-30), "expiry_date": _iso(expiry), "producer_supplier_id": s.sup,
        "outsource_order_code": "LGC2611001", **over}))


def _lines(qty, use=None, **over):
    choice = {} if use is None else {"stock_choice": 1 if use else 2, "stock_use_qty": use}
    return [{"product_code": FG, "qty": qty, "unit_price": 1000, **choice, **over}]


def _approved(s, qty, use, customer_id=0, **over):
    if customer_id:
        so = ok(s.c.post("/api/sales-orders", json={
            "order_date": TODAY.isoformat(), "customer_id": customer_id, "company_id": s.ida, "production_due": _iso(20),
            "lines": _lines(qty, use, **over)}))
    else:
        _, so = _order(s, lines=_lines(qty, use, **over))
    ok(s.c.post(f"/api/sales-orders/{so['id']}/submit"))
    return ok(s.boss.post(f"/api/sales-orders/{so['id']}/approve"))


def _send(s, so):
    return ok(s.c.post(f"/api/sales-orders/{so['id']}/request-production"))


def _free(s, order_id=0):
    return ok(s.c.post("/api/sales-orders/stock-check", json={
        "company_id": s.ida, "order_id": order_id, "lines": [{"product_code": FG, "qty": 1}]}))["lines"][0]["free_total"]


def _lot_stock(db):
    db.expire_all()
    rows = (db.query(FinishedLot.lot_no, InventoryMove.warehouse_code, func.sum(InventoryMove.qty))
            .join(InventoryMove, InventoryMove.lot_id == FinishedLot.id).filter(InventoryMove.bucket == 1)
            .group_by(FinishedLot.lot_no, InventoryMove.warehouse_code).all())
    return {(n, w): float(q) for n, w, q in rows if q}


def _assert_books_match(db):
    """Tồn tổng của mỗi (kho, mã) bằng tổng sổ; tổng các lô không bao giờ vượt tồn tổng."""
    db.expire_all()
    for inv in db.query(Inventory).filter(Inventory.product_code == FG):
        moves = db.query(InventoryMove).filter_by(company_id=inv.company_id, warehouse_code=inv.warehouse_code,
                                                  product_code=FG, bucket=1).all()
        assert Decimal(str(inv.qty)) == sum((Decimal(str(m.qty)) for m in moves), Decimal(0))
        assert sum((Decimal(str(m.qty)) for m in moves if m.lot_id), Decimal(0)) <= Decimal(str(inv.qty))


def test_khai_lo_va_danh_sach_theo_lo(db, s):
    lot = _lot(s, "L-A", 100)
    assert lot["producer_name"] == "NCC Hà Long" and lot["stock"] == [
        {"warehouse_code": "KHOTONG", "qty": 100, "held": 0, "free": 100}]
    assert lot["moves"][0]["type_name"] == "Nhập đầu kỳ" and lot["moves"][0]["qty"] == 100
    _lot(s, "L-B", 50, expiry=60)
    _lot(s, "L-HET", 30, expiry=-1)
    rows = ok(s.c.get("/api/finished-lots"))["items"]
    assert [(r["lot_no"], r["expiry_state"]) for r in rows] == [("L-HET", 3), ("L-B", 2), ("L-A", 1)]   # hạn gần nhất trước
    assert [r["lot_no"] for r in ok(s.c.get("/api/finished-lots?expiry_state=2"))["items"]] == ["L-B"]
    assert [r["lot_no"] for r in ok(s.c.get("/api/finished-lots?search=L-A"))["items"]] == ["L-A"]
    assert "đã khai" in err(s.c.post("/api/finished-lots", json={
        "company_id": s.ida, "product_code": FG, "warehouse_code": "KHOTONG", "lot_no": "L-A", "qty": 1}), 409)
    assert "trước ngày sản xuất" in err(s.c.patch(f"/api/finished-lots/{lot['id']}", json={"expiry_date": _iso(-60)}), 422)
    total = ok(s.c.get("/api/finished-lots/summary"))["items"][0]
    assert total["qty"] == 180 and total["free"] == 150 and total["expired"] == 30 and total["lot_count"] == 3
    #  Không có quyền thì không vào được.
    assert s.boss.get("/api/finished-lots").status_code == 403


def test_gan_so_lo_cho_hang_chua_khai_khong_doi_ton(db, s):
    _run_doc(s, _stock_doc(s, "NHAP_KHAC", [{"product_code": FG, "qty": 40, "unit_price": 500}],
                           to_warehouse_code="KHOTONG")["id"])
    assert ok(s.c.get("/api/finished-lots/unassigned")) == [{"company_id": s.ida, "company_name": "Cty IDA",
                                                             "product_code": FG, "warehouse_code": "KHOTONG", "qty": 40}]
    body = {"company_id": s.ida, "product_code": FG, "warehouse_code": "KHOTONG", "lot_no": "L-CU", "from_unassigned": True}
    assert "chỉ còn 40" in err(s.c.post("/api/finished-lots", json={**body, "qty": 41}), 409)
    ok(s.c.post("/api/finished-lots", json={**body, "qty": 40}))
    inv = db.query(Inventory).filter_by(product_code=FG).one()
    assert float(inv.qty) == 40 and float(inv.value) == 20000 and _lot_stock(db) == {("L-CU", "KHOTONG"): 40}
    assert ok(s.c.get("/api/finished-lots/unassigned")) == []
    _assert_books_match(db)


def test_nhap_kho_tu_lenh_gia_cong_tu_sinh_lo(db, s):
    so, po = _confirmed(s, db)
    ok(s.c.put(f"/api/production-orders/supplier-profiles/{s.sup}", json={"warehouse_code": "NCCHL", "qc_before_stock": False}))
    _run_doc(s, _stock_doc(s, "NHAP_KHAC", [{"product_code": c, "qty": 300, "unit_price": 1} for c in
                                            ("CHAI01", "NAP01", "NHAN01", "THUNG01")], to_warehouse_code="NCCHL")["id"])
    lgc = ok(s.c.post("/api/outsource-orders", json={"production_order_line_id": po["lines"][0]["id"], "qty": 102}))
    ok(s.c.post(f"/api/outsource-orders/{lgc['id']}/send"))
    ok(s.c.post(f"/api/outsource-orders/{lgc['id']}/progress", json={"expected_date": _iso(3)}))
    lgc = ok(s.c.post(f"/api/outsource-orders/{lgc['id']}/receipts", json={
        "report_date": TODAY.isoformat(), "qty": 102, "lot_no": "HL-01", "mfg_date": TODAY.isoformat(),
        "expiry_date": _iso(730)}))
    ok(s.c.post(f"/api/qc-requests/receipts/{lgc['receipts'][0]['id']}/stock-in", json={"warehouse_code": "KHOTONG"}))
    row = ok(s.c.get("/api/finished-lots"))["items"][0]
    assert (row["lot_no"], row["outsource_order_code"], row["production_order_code"]) == ("HL-01", lgc["code"], po["code"])
    assert row["producer_name"] == "NCC Hà Long" and row["warehouse_code"] == "KHOTONG" and row["qty"] == 102
    assert row["expiry_date"] == _iso(730) and row["source"] == 1
    _assert_books_match(db)


def test_con_hang_thi_phai_chon_truoc_khi_trinh(db, s):
    _lot(s, "L-A", 100)
    _, so = _order(s, lines=_lines(150))
    msg = err(s.c.post(f"/api/sales-orders/{so['id']}/submit"), 422)
    assert "chọn Dùng tồn kho" in msg and "còn 100" in msg
    line = so["lines"][0]
    body = {**{f: line[f] for f in ("id", "product_code", "qty", "unit_price")}, "stock_choice": 1, "stock_use_qty": 120}
    ok(s.c.patch(f"/api/sales-orders/{so['id']}", json={"lines": [body]}))
    assert "không đủ tồn kho" in err(s.c.post(f"/api/sales-orders/{so['id']}/submit"), 422)
    assert "lớn hơn số lượng đặt" in err(s.c.patch(f"/api/sales-orders/{so['id']}",
                                                   json={"lines": [{**body, "stock_use_qty": 151}]}), 422)
    ok(s.c.patch(f"/api/sales-orders/{so['id']}", json={"lines": [{**body, "stock_use_qty": 100}]}))
    ok(s.c.post(f"/api/sales-orders/{so['id']}/submit"))


def test_doi_chieu_ton_hai_dong_cung_ma_va_bo_lo_het_han(db, s):
    _lot(s, "L-A", 100)
    _lot(s, "L-HET", 500, expiry=-1)
    rows = ok(s.c.post("/api/sales-orders/stock-check", json={"company_id": s.ida, "lines": [
        {"product_code": FG, "qty": 70}, {"product_code": FG, "qty": 70}, {"product_code": "KHONGCO", "qty": 5}]}))["lines"]
    assert [(r["available"], r["shortage"]) for r in rows] == [(100, 0), (30, 40), (0, 5)]
    assert rows[0]["expired"] == 500 and [x["lot_no"] for x in rows[0]["lots"]] == ["L-A"]
    assert "cost" not in str(rows) and "price" not in str(rows)


def test_dung_mot_phan_ton_phan_thieu_thanh_don_san_xuat(db, s):
    _lot(s, "L-XA", 60, expiry=700)
    _lot(s, "L-GAN", 40, expiry=200)
    so = _send(s, _approved(s, 150, 100))
    plan = so["stock_plan"]
    assert plan["status"] == PS.PENDING and plan["code"].startswith("PATK")
    assert [(x["lot_no"], x["qty"]) for x in plan["lines"]] == [("L-GAN", 40), ("L-XA", 60)]   # hạn gần nhất xuất trước
    po = ok(s.c.get(f"/api/production-orders/{so['production_order_id']}"))
    assert po["lines"][0]["qty_ordered"] == 50 and po["lines"][0]["qty_needed"] == 52   # 150 − 100 tồn, + 2 mẫu
    #  Đang giữ: đơn khác không lấy được, chính đơn này vẫn thấy phần của mình.
    assert _free(s) == 0 and _free(s, so["id"]) == 100
    note = db.query(Notification).filter_by(user_id=s.coord_id).one()
    assert note.link == f"/inventory/stock-plans/{plan['id']}" and "dùng tồn kho" in note.title
    #  Phiếu kho thường không được xuất lấn vào hàng giữ cho đơn.
    x = _stock_doc(s, "XUAT_KHAC", [{"product_code": FG, "qty": 10}], from_warehouse_code="KHOTONG")
    assert "đơn hàng" in err(_run_doc(s, x["id"]), 409)


def test_lay_du_tu_ton_khong_sinh_don_san_xuat_va_xuat_kho_xong_thi_hoan_thanh(db, s):
    _lot(s, "L-A", 100)
    so = _approved(s, 80, 80, warehouse_code="KHOGIAO")
    so = _send(s, so)
    assert so["production_order_id"] == 0 and so["production_request_status"] == PR.NOT_SENT
    assert "đã gửi phương án" in err(s.c.post(f"/api/sales-orders/{so['id']}/request-production"), 400)
    pid = so["stock_plan"]["id"]
    assert "Chờ điều phối duyệt" in err(s.coord.post(f"/api/stock-plans/{pid}/issue"), 409)
    plan = ok(s.coord.post(f"/api/stock-plans/{pid}/approve", json={"note": "ok"}))
    assert plan["status"] == PS.APPROVED and plan["needs_transfer"]
    assert ok(s.c.get(f"/api/sales-orders/{so['id']}"))["status"] == SS.IN_PROGRESS
    assert "Luân chuyển kho trước" in err(s.coord.post(f"/api/stock-plans/{pid}/issue"), 409)
    plan = ok(s.coord.post(f"/api/stock-plans/{pid}/transfer"))
    assert plan["lines"][0]["warehouse_code"] == "KHOGIAO" and plan["lines"][0]["from_warehouse_code"] == "KHOTONG"
    assert _lot_stock(db) == {("L-A", "KHOTONG"): 20, ("L-A", "KHOGIAO"): 80}
    assert _free(s) == 20                                            # hàng đã chuyển vẫn giữ cho đơn
    assert ok(s.coord.post(f"/api/stock-plans/{pid}/issue"))["status"] == PS.ISSUED
    assert _lot_stock(db) == {("L-A", "KHOTONG"): 20}
    so = ok(s.c.get(f"/api/sales-orders/{so['id']}"))
    assert so["status"] == SS.COMPLETED and so["lines"][0]["qty_delivered"] == 80
    assert "Đã xuất kho" in err(s.coord.post(f"/api/stock-plans/{pid}/return", json={"reason": "muộn"}), 409)
    _assert_books_match(db)


def test_dieu_phoi_tra_lai_sau_khi_duyet_kinh_doanh_chon_san_xuat_bu(db, s):
    _lot(s, "L-A", 100)
    so = _send(s, _approved(s, 150, 100))
    pid, po_id = so["stock_plan"]["id"], so["production_order_id"]
    ok(s.coord.post(f"/api/stock-plans/{pid}/approve", json={}))
    choice = f"/api/sales-orders/{so['id']}/stock-choice"
    line_id = so["lines"][0]["id"]
    assert "Điều phối trả lại" in err(s.c.post(choice, json={"lines": [{"line_id": line_id, "stock_choice": 2}]}), 409)
    assert s.coord.post(f"/api/stock-plans/{pid}/return", json={"reason": "  "}).status_code == 422
    plan = ok(s.coord.post(f"/api/stock-plans/{pid}/return", json={"reason": "Lô bị ẩm"}))
    assert plan["status"] == PS.RETURNED and _free(s) == 100          # nhả hàng ngay
    so = ok(s.c.get(f"/api/sales-orders/{so['id']}"))
    assert so["stock_plan"]["return_reason"] == "Lô bị ẩm"
    #  Chọn lại: dùng 30 từ tồn, 120 sản xuất. Đơn sản xuất đang chạy được cộng bù 50 → 120.
    so = ok(s.c.post(choice, json={"note": "Lấy ít lại", "lines": [{"line_id": line_id, "stock_choice": 1, "stock_use_qty": 30}]}))
    assert so["stock_plan"]["id"] == pid and so["stock_plan"]["status"] == PS.PENDING
    assert ok(s.c.get(f"/api/production-orders/{po_id}"))["lines"][0]["qty_ordered"] == 120
    ok(s.coord.post(f"/api/stock-plans/{pid}/return", json={"reason": "Giữ cho khách khác"}))
    so = ok(s.c.post(choice, json={"lines": [{"line_id": line_id, "stock_choice": 2}]}))
    assert so["stock_plan"] is None and so["production_order_id"] == po_id
    po = ok(s.c.get(f"/api/production-orders/{po_id}"))
    assert po["lines"][0]["qty_ordered"] == 150 and po["lines"][0]["qty_needed"] == 152
    actions = [d["action"] for d in ok(s.c.get(f"/api/stock-plans/{pid}/decisions"))]
    assert len(actions) == 6   # gửi, duyệt, trả, gửi lại, trả, hủy


def test_tra_lai_don_lay_du_tu_ton_thi_sinh_don_san_xuat_moi(db, s):
    _lot(s, "L-A", 100)
    so = _send(s, _approved(s, 80, 80))
    ok(s.coord.post(f"/api/stock-plans/{so['stock_plan']['id']}/return", json={"reason": "Hàng lỗi bao bì"}))
    assert "chọn lại" in err(s.c.post(f"/api/sales-orders/{so['id']}/request-production"), 409)
    so = ok(s.c.post(f"/api/sales-orders/{so['id']}/stock-choice",
                     json={"lines": [{"line_id": so["lines"][0]["id"], "stock_choice": 2}]}))
    assert so["production_request_status"] == PR.UNCONFIRMED
    assert ok(s.c.get(f"/api/production-orders/{so['production_order_id']}"))["lines"][0]["qty_ordered"] == 80


def test_dieu_phoi_doi_lo_va_chan_lo_het_han(db, s):
    a, b = _lot(s, "L-A", 100, expiry=200), _lot(s, "L-B", 100, expiry=700)
    so = _send(s, _approved(s, 50, 50))
    pid, line_id = so["stock_plan"]["id"], so["lines"][0]["id"]
    slots = ok(s.coord.get(f"/api/stock-plans/{pid}/pick-options"))[0]["slots"]
    assert [(x["lot_no"], x["free"]) for x in slots] == [("L-A", 100), ("L-B", 100)]
    pick = {"sales_order_line_id": line_id, "lot_id": b["id"], "warehouse_code": "KHOTONG", "to_warehouse_code": "KHOGIAO"}
    assert "phải bằng 50" in err(s.coord.post(f"/api/stock-plans/{pid}/approve", json={"allocations": [{**pick, "qty": 40}]}), 422)
    #  Lô A hết hạn sau khi gửi: duyệt nguyên phương án bị chặn, đổi sang lô B thì được.
    ok(s.c.patch(f"/api/finished-lots/{a['id']}", json={"mfg_date": _iso(-400), "expiry_date": _iso(-1)}))
    assert "hết hạn sử dụng" in err(s.coord.post(f"/api/stock-plans/{pid}/approve", json={}), 409)
    assert "hết hạn" in ok(s.coord.get(f"/api/stock-plans/{pid}"))["problems"][0]
    plan = ok(s.coord.post(f"/api/stock-plans/{pid}/approve", json={"allocations": [{**pick, "qty": 50}]}))
    assert [(x["lot_no"], x["to_warehouse_code"]) for x in plan["lines"]] == [("L-B", "KHOGIAO")] and plan["problems"] == []


def test_nguoi_gui_khong_tu_duyet(db, s, cap_quyen):
    for entity, acts in {"customer": dict(read=True, create=True), "sales_order": dict(read=True, create=True, write=True),
                         "finished_lot": dict(read=True)}.items():
        cap_quyen(s.coord_id, entity, scope="all", **acts)
    _lot(s, "L-A", 100)
    cust = ok(s.coord.post("/api/customers", json={"name": "Khách thử"}))
    so = ok(s.coord.post("/api/sales-orders", json={
        "order_date": TODAY.isoformat(), "customer_id": cust["id"], "company_id": s.ida, "approver_user_id": s.boss_id,
        "lines": _lines(10, 10)}))
    ok(s.coord.post(f"/api/sales-orders/{so['id']}/submit"))
    ok(s.boss.post(f"/api/sales-orders/{so['id']}/approve"))
    so = ok(s.coord.post(f"/api/sales-orders/{so['id']}/request-production"))   # lấy đủ từ tồn: không cần hạn sản xuất
    pid = so["stock_plan"]["id"]
    assert not ok(s.coord.get(f"/api/stock-plans/{pid}"))["can_decide"]
    assert "không tự duyệt" in err(s.coord.post(f"/api/stock-plans/{pid}/approve", json={}), 403)
    assert s.boss.post(f"/api/stock-plans/{pid}/approve", json={}).status_code == 403


def test_hai_don_tranh_mot_lo_va_huy_don_thi_nha_hang(db, s):
    _lot(s, "L-A", 100)
    first = _approved(s, 80, 80)
    second = _approved(s, 60, 60, customer_id=first["customer_id"])
    first = _send(s, first)
    msg = err(s.c.post(f"/api/sales-orders/{second['id']}/request-production"), 409)
    assert "không đủ tồn kho" in msg and "còn 20" in msg
    assert ok(s.c.get(f"/api/sales-orders/{second['id']}"))["stock_plan"] is None
    ok(s.c.post(f"/api/sales-orders/{first['id']}/cancel", json={"reason": "Khách hủy"}))
    assert _free(s) == 100
    _send(s, second)


def test_phieu_kho_va_dieu_chinh_tru_dung_lo(db, s):
    _lot(s, "L-XA", 50, expiry=700)
    _lot(s, "L-GAN", 30, expiry=100)
    assert _run_doc(s, _stock_doc(s, "XUAT_CHUYEN_KHO", [{"product_code": FG, "qty": 20}, {"product_code": FG, "qty": 20}],
                                  from_warehouse_code="KHOTONG", to_warehouse_code="KHOGIAO")["id"]).status_code == 200
    assert _lot_stock(db) == {("L-GAN", "KHOGIAO"): 30, ("L-XA", "KHOGIAO"): 10, ("L-XA", "KHOTONG"): 40}
    from app.modules.inventory import service as inv

    inv.adjust(db, company_id=s.ida, warehouse_code="KHOTONG", product_code=FG, product_name="", unit="Chai", qty=-15,
               note="Kiểm kê", user_id=1)
    assert _lot_stock(db)[("L-XA", "KHOTONG")] == 25
    _assert_books_match(db)


def test_chon_lai_khong_giam_duoi_so_da_lap_lenh(db, s):
    """Đơn sản xuất đã lập lệnh đủ rồi thì Kinh doanh không chuyển phần đó sang lấy tồn được nữa."""
    _lot(s, "L-A", 100)
    so = _send(s, _approved(s, 150, 50))
    from app.modules.production_order.model import ProductionOrderLine

    row = db.query(ProductionOrderLine).filter_by(order_id=so["production_order_id"]).one()
    row.qty_planned = 102
    db.commit()
    ok(s.coord.post(f"/api/stock-plans/{so['stock_plan']['id']}/return", json={"reason": "Xem lại"}))
    msg = err(s.c.post(f"/api/sales-orders/{so['id']}/stock-choice", json={
        "lines": [{"line_id": so["lines"][0]["id"], "stock_choice": 1, "stock_use_qty": 100}]}), 409)
    assert "đã lập lệnh gia công" in msg
    db.rollback()   # ngoài đời mỗi yêu cầu một phiên, lỗi là lùi; bài kiểm dùng chung một phiên
    assert ok(s.c.get(f"/api/sales-orders/{so['id']}"))["stock_plan"]["status"] == PS.RETURNED   # không ghi dở

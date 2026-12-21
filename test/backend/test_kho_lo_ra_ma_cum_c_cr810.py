"""bao-CR-810 — Rà độc lập mã lô cụm C (Agent 4 rà mã của Agent 5, 1aa3da41f). Mỗi bài dựng lại một lỗi tìm được.

Biên bản: `doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md` mục 8. Thiết kế: `doc/erp/kho/tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md`
mục 3.4 (đơn giá dòng đếm lô lạ).
"""
from decimal import Decimal as D

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả


def test_c1_thu_kho_khong_quyen_gia_lap_phieu_dem_lo_la_van_giu_gia_binh_quan(db, world, client_as):  # noqa: F811
    """C1: thủ kho (không có `stock_value.read`) lập phiếu kiểm kê có lô lạ. Máy điền giá bình quân lúc lưu, rồi bước bỏ ô tiền
    của người thiếu quyền giá (`_clear_money`) xóa luôn giá máy vừa điền. Kế toán xác nhận ngay (không ai lưu lại phiếu) thì
    dòng tồn lô mới mang giá trị 0 kèm cảnh báo 13: đúng điều 08 mục 3.4 muốn tránh."""
    from test_kho_lo_chon_theo_han_cr810 import _api_world, _client

    from app.modules.stock import doc_service, lot_service, posting_service
    from app.modules.stock.model import StockBalance, StockDocLine
    from app.modules.stock.schema import StockDocCreate

    kho, chai, body = _api_world(db, world)
    nguoi_nhap, nguoi_duyet = world.user_id("a3"), world.user_id("b1")
    b1, b2, la = lot_service.ensure_lots(db, chai, None, [{"lot_no": "B1"}, {"lot_no": "B2"}, {"lot_no": "LA9"}])
    for lot, qty, cost in ((b1, 10, 1000), (b2, 30, 2000)):
        data = StockDocCreate(**body(1, "NHAP_KHAC", [{"lot_id": lot.id, "qty": str(qty), "unit_cost": str(cost)}]))
        doc = doc_service.create_doc(db, data.model_dump(), nguoi_nhap)
        db.commit()
        assert posting_service.post_stock_doc(db, doc.id, nguoi_duyet, acknowledged=True).posted
        db.commit()

    thu_kho = _client(world, client_as, "a1", {"stock_doc": ("read", "create", "write"), "stock": ("read",)})
    ke_toan = _client(world, client_as, "a2", {"stock_doc": ("read", "approve"), "stock": ("read",),
                                                 "stock_value": ("read",)})
    res = thu_kho.post("/api/stock/docs", json=body(4, "DC_KIEM_KE", [{"lot_id": la.id, "counted_qty": "5"}]))
    assert res.status_code == 201, res.text
    doc_id = res.json()["data"]["id"]
    db.expire_all()
    #  (10 x 1000 + 30 x 2000) / 40 = 1750: máy điền, không phải người thiếu quyền giá gõ.
    cost = db.query(StockDocLine.unit_cost).filter(StockDocLine.doc_id == doc_id).scalar()
    assert cost is not None and D(str(cost)) == D(1750), cost

    res = ke_toan.post(f"/api/stock/docs/{doc_id}/confirm", json={"acknowledged": True})
    assert res.status_code == 200 and res.json()["data"]["posted"], res.text
    db.expire_all()
    value = db.query(StockBalance.value).filter(StockBalance.lot_id == la.id).scalar()
    assert D(str(value)) == D(8750)

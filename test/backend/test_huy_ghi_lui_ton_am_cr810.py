"""bao-CR-810 (A1 giao 21/12/2026 sau khi chấm 122 tình huống) — hủy phiếu nhập theo ngày gốc làm tồn âm giữa hai ngày.

Bài `test_kho_phieu_nhap_xuat::test_duong_api_xac_nhan_xem_truoc_huy_va_nt80_nt38_nt106` từng báo treo quá 120 giây ở bước này.
Gốc lỗi KHÔNG ở đường hủy phiếu: mỗi lượt gọi API của bài kiểm làm `RequestContextMiddleware._write` mở `SessionLocal()` tới DB
thật, chạy bằng `docker run` thì mỗi lần chờ khoảng 4 giây rồi mới hỏng. Fixture `_isolate_side_sessions` ở conftest cắt đường
đó. Bài này canh cả hai: ca hủy ghi lùi trả 400 *Ghi lùi làm tồn âm* ngay, phiếu gốc giữ nguyên; và phiên phụ của bài kiểm báo
lỗi tức thì thay vì đi tìm máy `db`.
"""
import time
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import days_ago


def _client(world, client_as, key, actions):  # noqa: F811
    actor = world.actor(key)
    actor.grant("stock_doc", "company", actions=actions)
    actor.grant("stock_value", "company", actions=("read",))
    return client_as(actor)


def test_phien_phu_cua_bai_kiem_bao_loi_ngay_khong_di_db_that():
    from sqlalchemy.exc import OperationalError

    from app.core import database

    started = time.perf_counter()
    with pytest.raises(OperationalError):
        database.SessionLocal()
    assert time.perf_counter() - started < 1


def test_huy_phieu_nhap_theo_ngay_goc_lam_ton_am_tra_400_ngay(db, world, client_as):  # noqa: F811
    from app.modules.catalog.model import Unit, Warehouse
    from app.modules.product.model import Product
    from app.modules.purchase_order.model import POItem, PurchaseOrder
    from app.modules.stock.model import StockDoc, StockReason
    from app.modules.stock.reason_seed import ensure_stock_reasons

    kho = Warehouse(code="HL", name="Hà Long", warehouse_type=2, uses_stock_ledger=True)
    chai = Product(code="CHT9001", name="Chai thử", unit="Cái")
    db.add_all([kho, chai, Unit(code="DVT01", name="Cái")])
    ensure_stock_reasons(db)
    po = PurchaseOrder(code="PO-GIA", status="approved", company_id=world.co["A"], order_date="2026-12-01")
    db.add(po)
    db.flush()
    db.add(POItem(po_id=po.id, product_code=chai.code, product_name=chai.name, unit="Cái", qty_order=1, price=2000))
    db.commit()
    reasons = {r.code: r.id for r in db.query(StockReason).all()}

    def body(doc_type, reason, qty, **over):
        return {"doc_type": doc_type, "company_id": world.co["A"], "warehouse_id": kho.id, "reason_id": reasons[reason],
                "lines": [{"product_id": chai.id, "qty": str(qty), "unit_cost": "2000"}], **over}

    lap = _client(world, client_as, "a1", ("read", "create", "write", "delete"))
    duyet = _client(world, client_as, "a2", ("read", "create", "write", "approve", "cancel"))

    #  Nhập 100 cách đây năm ngày, xuất 80 cách đây ba ngày, nhập thêm 80 hôm nay: tồn hôm nay 100 nên hủy theo ngày hủy được.
    #  Hủy phiếu nhập đầu theo NGÀY GỐC thì từ ngày xuất tới hôm nay tồn là −80: ghi lùi làm tồn âm.
    nhap = lap.post("/api/stock/docs", json=body(1, "NHAP_KHAC", 100, doc_date=str(days_ago(5)))).json()["data"]
    assert duyet.post(f"/api/stock/docs/{nhap['id']}/confirm", json={}).json()["data"]["posted"] is True
    xuat = lap.post("/api/stock/docs", json=body(2, "XUAT_KHAC", 80, doc_date=str(days_ago(3)))).json()["data"]
    assert duyet.post(f"/api/stock/docs/{xuat['id']}/confirm", json={"acknowledged": True}).json()["data"]["posted"] is True
    them = lap.post("/api/stock/docs", json=body(1, "NHAP_KHAC", 80)).json()["data"]
    assert duyet.post(f"/api/stock/docs/{them['id']}/confirm", json={}).json()["data"]["posted"] is True

    started = time.perf_counter()
    res = duyet.post(f"/api/stock/docs/{nhap['id']}/cancel", json={"reason": "nhập nhầm", "use_original_date": True})
    elapsed = time.perf_counter() - started
    assert res.status_code == 400 and "Ghi lùi làm tồn âm" in res.json()["error"]["message"], res.text
    assert elapsed < 10, f"hủy ghi lùi mất {elapsed:.1f} giây"

    db.expire_all()
    origin = db.get(StockDoc, nhap["id"])
    assert origin.status == 2                                                   # phiếu gốc vẫn đã xác nhận
    assert db.query(StockDoc).filter(StockDoc.reverses_doc_id == nhap["id"]).count() == 0
    detail = duyet.get(f"/api/stock/docs/{nhap['id']}").json()["data"]
    assert detail["status"] == 2 and D(str(detail["lines"][0]["qty"])) == D("100")

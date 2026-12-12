"""bao-CR-810 — màn thủ kho không lộ giá (tài liệu Kho 03 mục 6.1, 6.3).

JSON mọi đường của màn không có khóa cấm (dò đệ quy); thủ kho gọi màn ĐMH bị 403; phiếu nháp theo ĐMH không mang giá, giá có sau
khi xác nhận; `copy_doc` từ chối mã 2, 3, chép mã 1 không giá; người thiếu `stock_value.read` không thấy giá; lỗi lạ chỉ hiện câu chung.
"""
from decimal import Decimal

import pytest
from fastapi import HTTPException

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc, post
from nhan_hang_factory import build_stock_env, grant, keeper_env, make_po, make_user

FORBIDDEN = {"price", "unit_cost", "amount", "vat", "vat_rate", "exchange_rate", "currency", "base_amount", "order_total",
             "goods_total", "paid_total", "remaining_total", "paid_amount", "payment_terms", "note", "invoice_no",
             "invoice_name", "invoice_date", "attachments", "comments", "value", "avg_cost", "shipping_amount",
             "shipping_unit_price", "import_costs", "approve_note"}


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _keys(value) -> set[str]:
    if isinstance(value, dict):
        return set(value) | {k for v in value.values() for k in _keys(v)}
    if isinstance(value, list):
        return {k for v in value for k in _keys(v)}
    return set()


def test_moi_duong_man_thu_kho_khong_co_khoa_gia(env, client_as):
    from app.modules.stock.model import StockDoc

    po, item, (d1,) = make_po(env, price=12345)
    keeper = keeper_env(env)
    client = client_as(keeper)
    responses = [client.get("/api/goods-receipt/purchase-orders")]
    responses.append(client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                                 json={"po_item_id": item.id, "delivery_id": d1.id, "warehouse_code": "HL", "qty": "60"}))
    responses.append(client.get(f"/api/goods-receipt/purchase-orders/{po.id}"))
    responses.append(client.patch(f"/api/goods-receipt/deliveries/{d1.id}", json={"qc_result": "Đạt"}))
    responses.append(client.post(f"/api/goods-receipt/purchase-orders/{po.id}/stock-sync"))
    doc = env.db.query(StockDoc).filter(StockDoc.source_id == po.id).one()
    responses.append(client.post(f"/api/goods-receipt/receipts/{doc.id}/cancel", json={"reason": "nhầm"}))
    for res in responses:
        assert res.status_code == 200, res.text
        leaked = _keys(res.json()) & FORBIDDEN
        assert not leaked, (res.request.url, leaked)
        assert "12345" not in res.text
    #  Thủ kho không có quyền ĐMH: màn ĐMH đầy đủ (có giá) bị chặn.
    assert client.get(f"/api/purchase-orders/{po.id}").status_code == 403


def test_phieu_nhap_theo_dmh_nhap_khong_gia_xac_nhan_moi_co_gia(env):
    from app.modules.stock.model import StockDocLine

    po, item, (d1,) = make_po(env, price=3000)
    doc = make_doc(env, 1, "NHAP_MUA", [{"qty": "10", "unit_cost": "999", "source_line_id": d1.id}],
                   source_type=1, source_id=po.id, source_code=po.code, partner_id=env.supplier.id)
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    assert line.unit_cost is None and line.amount is None              # không gõ được giá cho dòng trỏ lần giao
    assert post(env, doc).posted
    env.db.refresh(line)
    assert Decimal(str(line.unit_cost)) == Decimal("3000")


def test_copy_doc_tu_choi_ma_2_3_chep_ma_1_khong_gia(env):
    from app.core.stock_codes import PoSyncMode
    from app.modules.stock import doc_service
    from app.modules.stock.model import StockDocLine

    po, item, (d1,) = make_po(env)
    doc = make_doc(env, 1, "NHAP_MUA", [{"qty": "10", "source_line_id": d1.id}],
                   source_type=1, source_id=po.id, source_code=po.code, partner_id=env.supplier.id)
    assert post(env, doc).posted
    copy = doc_service.copy_doc(env.db, doc, 101)
    env.db.commit()
    assert all(ln.unit_cost is None for ln in env.db.query(StockDocLine).filter(StockDocLine.doc_id == copy.id).all())
    for mode in (PoSyncMode.RECEIVING, PoSyncMode.FROM_PO):
        doc.po_sync_mode = int(mode)
        env.db.commit()
        with pytest.raises(HTTPException) as err:
            doc_service.copy_doc(env.db, doc, 101)
        assert err.value.status_code == 400
        env.db.rollback()


def test_nguoi_thieu_quyen_gia_tri_kho_khong_thay_gia_phieu_theo_dmh(env, client_as):
    po, item, (d1,) = make_po(env, price=4321)
    keeper = keeper_env(env)
    client_as(keeper).post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                           json={"po_item_id": item.id, "delivery_id": d1.id, "warehouse_code": "HL", "qty": "5"})
    from app.modules.stock.model import StockDoc

    doc = env.db.query(StockDoc).filter(StockDoc.source_id == po.id).one()
    viewer = make_user(env, "xem_phieu")
    grant(env, viewer, "stock_doc", "all", ("read",))
    res = client_as(viewer).get(f"/api/stock/docs/{doc.id}")
    assert res.status_code == 200, res.text
    assert "4321" not in res.text


def test_loi_la_khi_dong_bo_chi_hien_cau_chung(env, monkeypatch):
    from app.modules.stock import po_receipt_sync

    po, *_ = make_po(env)

    def boom(*args, **kwargs):
        raise RuntimeError("chi tiết nội bộ không được lộ")

    monkeypatch.setattr(po_receipt_sync, "apply_po_deltas", boom)
    assert po_receipt_sync.sync_po(env.db, po.id, 1) == [po_receipt_sync.GENERIC_ERROR]

"""bao-CR-810 — chiều ĐMH -> kho (tài liệu Kho 03 mục 8.2, 8.4, 8.6, 8.8): thu mua đổi số nhận thì phần chênh thành phiếu tự sinh.

Tăng: phiếu nhập mã 3; giảm: hủy phiếu mã 3 mới nhất, không còn thì điều chỉnh giảm; +10 rồi -10 triệt tiêu; lưu không đổi số thì
không có dòng chờ; kho chưa bật sổ, đơn nháp không bắt; ngày hỏng không ném lỗi; tồn âm giữ dòng chờ; *Bỏ qua* lọc phạm vi; dòng
*Trước bật sổ* không làm hiện nhãn *Lệch*; đường thật `update_po` bắt và đồng bộ.
"""
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import balance
from nhan_hang_factory import build_stock_env, deltas, grant, make_po, make_user, received

ACTOR = 7


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _change(env, po, delivery, new_qty, *, received_date=None):
    """Như một lần lưu ĐMH: chụp số, đổi số nhận, bắt phần chênh, commit (chưa đồng bộ)."""
    from app.core.stock_codes import ReceiptDeltaCause
    from app.modules.purchase_order.model import PODelivery
    from app.modules.stock import receipt_delta

    env.db.commit()
    before = receipt_delta.snapshot(env.db, po)
    row = env.db.query(PODelivery).filter(PODelivery.id == delivery.id).one()
    row.received_qty = new_qty
    if received_date is not None:
        row.received_date = received_date
    env.db.flush()
    receipt_delta.capture(env.db, po, before, ACTOR, ReceiptDeltaCause.PO_SAVE)
    env.db.commit()


def _sync(env, po):
    from app.modules.stock import po_receipt_sync

    return po_receipt_sync.sync_po(env.db, po.id, ACTOR)


def _auto_docs(env, po):
    from app.core.stock_codes import PoSyncMode
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return (env.db.query(StockDoc).filter(StockDoc.source_id == po.id, StockDoc.po_sync_mode == int(PoSyncMode.FROM_PO))
            .order_by(StockDoc.id).all())


def test_tang_lap_phieu_nhap_ma_3_giam_huy_phieu_moi_nhat(env):
    from app.core.stock_codes import StockDocStatus

    po, item, (d1,) = make_po(env)
    _change(env, po, d1, 10)
    assert _sync(env, po) == []
    (doc,) = _auto_docs(env, po)
    assert doc.is_auto and int(doc.status) == int(StockDocStatus.POSTED) and "thu mua sửa 0 thành 10" in doc.note
    assert balance(env, brand=None)[0] == D("10")
    assert received(env, d1) == D("10")                                # chiều này không ghi lại ĐMH
    _change(env, po, d1, 4)
    assert _sync(env, po) == []
    docs = _auto_docs(env, po)
    assert int(docs[0].status) == int(StockDocStatus.CANCELLED)
    assert balance(env, brand=None)[0] == D("4")                       # hủy 10, phần còn lại +4 nhập lại
    assert all(int(r.state) == 2 for r in deltas(env, po))


def test_cong_roi_tru_trong_cung_luot_triet_tieu_va_luu_khong_doi_khong_co_dong_cho(env):
    po, item, (d1,) = make_po(env)
    _change(env, po, d1, 0)
    assert deltas(env, po) == []
    _change(env, po, d1, 10)
    _change(env, po, d1, 0)
    assert _sync(env, po) == []
    assert _auto_docs(env, po) == []
    assert all(int(r.state) == 2 for r in deltas(env, po))


def test_khong_con_phieu_ma_3_thi_lap_dieu_chinh_giam_ton_am_giu_dong_cho(env):
    from app.core.stock_codes import StockDocType

    from kho_factory import make_doc, post, today

    po, item, (d1,) = make_po(env, deliveries=((100, 20, None),))
    _change(env, po, d1, 15, received_date=today().isoformat())
    errors = _sync(env, po)
    assert errors and all(int(r.state) == 1 for r in deltas(env, po))   # tồn 0: điều chỉnh giảm bị chặn, dòng chờ giữ
    stock_in = make_doc(env, 1, "NHAP_KHAC", [{"qty": "50", "unit_cost": "1000", "brand_id": None}])
    assert post(env, stock_in).posted
    assert _sync(env, po) == []
    (doc,) = _auto_docs(env, po)
    assert int(doc.doc_type) == int(StockDocType.ADJUSTMENT)
    assert balance(env, brand=None)[0] == D("45")


def test_kho_chua_bat_so_don_nhap_ngay_hong_khong_nem_loi(env):
    po_cu, _, (dc,) = make_po(env, warehouse="CU")
    _change(env, po_cu, dc, 10)
    assert deltas(env, po_cu) == []
    draft, _, (dd,) = make_po(env, status="draft")
    _change(env, draft, dd, 10)
    assert deltas(env, draft) == []
    po, _, (d1,) = make_po(env)
    _change(env, po, d1, 10, received_date="ngày hỏng")
    (row,) = deltas(env, po)
    from kho_factory import today

    assert row.receipt_date == today()


def test_bo_qua_phan_cho_loc_pham_vi(env, client_as):
    po, item, (d1,) = make_po(env, deliveries=((100, 20, None),))
    _change(env, po, d1, 15)
    _sync(env, po)
    (row,) = deltas(env, po)
    outsider = make_user(env, "ngoai")
    grant(env, outsider, "stock_doc", "company", ("read", "approve"))
    url = f"/api/goods-receipt/receipt-deltas/{row.id}/skip"
    assert client_as(outsider).post(url, json={"reason": "kho tự xử lý"}).status_code == 404
    boss = make_user(env, "chu_du_an")
    grant(env, boss, "stock_doc", "all", ("read", "approve"))
    client = client_as(boss)
    assert client.post(url, json={"reason": ""}).status_code == 422
    assert client.post(url, json={"reason": "kho tự xử lý"}).status_code == 200
    assert int(deltas(env, po)[0].state) == 3
    assert client.post(url, json={"reason": "lần nữa"}).status_code == 400


def test_dong_truoc_bat_so_khong_lam_hien_nhan_lech(env):
    from app.core.stock_codes import ReceiptDeltaCause, ReceiptDeltaState
    from app.modules.stock import po_receipt_sync
    from kho_factory import today
    from app.modules.stock.model import PoReceiptDelta

    po, item, (d1,) = make_po(env, deliveries=((100, 20, None),))
    summary = po_receipt_sync.summarize_deliveries(env.db, [d1], {item.id: item})[d1.id]
    assert summary["is_mismatch"] is True
    env.db.add(PoReceiptDelta(direction=1, po_id=po.id, po_item_id=item.id, delivery_id=d1.id, delivery_no=1,
                              product_code=item.product_code, warehouse_code="HL", receipt_date=today(), qty_delta=20,
                              cause=int(ReceiptDeltaCause.BEFORE_LEDGER), state=int(ReceiptDeltaState.SKIPPED)))
    env.db.commit()
    summary = po_receipt_sync.summarize_deliveries(env.db, [d1], {item.id: item})[d1.id]
    assert summary["is_mismatch"] is False and summary["before_ledger_qty"] == 20.0


def test_update_po_bat_phan_chenh_va_dong_bo_sau_commit(env):
    from app.modules.purchase_order import service as po_service
    from app.modules.purchase_order.schema import DeliveryBase, DeliveryIn, POItemIn, POUpdate

    po, item, (d1,) = make_po(env)
    row = POItemIn(id=item.id, product_code=item.product_code, product_name=item.product_name, unit=item.unit,
                   qty_order=float(item.qty_order), price=float(item.price), warehouse_code=item.warehouse_code,
                   deliveries=[DeliveryIn(id=d1.id, delivery_no=1, ship_qty=100, received_qty=30, received_date="2026-12-05",
                                             base=DeliveryBase(received_qty=0))])
    po_service.update_po(env.db, po.id, POUpdate(items=[row]), ACTOR)
    (delta,) = deltas(env, po)
    assert int(delta.state) == 2 and D(str(delta.qty_delta)) == D("30")
    assert balance(env, brand=None)[0] == D("30")

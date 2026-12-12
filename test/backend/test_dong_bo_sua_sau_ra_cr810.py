"""bao-CR-810 — sửa theo lượt rà độc lập phần đồng bộ hai chiều (tài liệu Kho 03 mục 8.6, 13.2, 13.3).

Lần giao / dòng hàng bị xóa (lưu ĐMH, bỏ cả dòng, hoàn tác lô nhập liệu) mà đã có phiếu mã 3 thì phần chênh âm vẫn hủy được phiếu;
form cũ không gửi số gốc mà số nhận ở kho bật sổ đã đổi thì 409; không đổi được đơn vị vận chuyển của lần giao đã nhận; đổi kho cùng
lúc giảm số thì phần giảm ghi vào kho cũ; nháp cũ mã 0 sửa ghi chú vẫn mã 0.
"""
import json
from decimal import Decimal as D
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from kho_factory import balance, today
from nhan_hang_factory import build_stock_env, deltas, make_po, received

ACTOR = 7


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _change(env, po, delivery, new_qty):
    from app.core.stock_codes import ReceiptDeltaCause
    from app.modules.purchase_order.model import PODelivery
    from app.modules.stock import receipt_delta

    env.db.commit()
    before = receipt_delta.snapshot(env.db, po)
    env.db.query(PODelivery).filter(PODelivery.id == delivery.id).one().received_qty = new_qty
    env.db.flush()
    receipt_delta.capture(env.db, po, before, ACTOR, ReceiptDeltaCause.PO_SAVE)
    env.db.commit()


def _sync(env, po):
    from app.modules.stock import po_receipt_sync

    return po_receipt_sync.sync_po(env.db, po.id, ACTOR)


def _row(item, deliveries, **over):
    from app.modules.purchase_order.schema import POItemIn

    fields = dict(id=item.id, product_code=item.product_code, product_name=item.product_name, unit=item.unit,
                  qty_order=float(item.qty_order), price=float(item.price), warehouse_code=item.warehouse_code,
                  deliveries=deliveries)
    fields.update(over)
    return POItemIn(**fields)


def _stocked(env, deliveries=((100, 0, None), (50, 0, None))):
    """Đơn có lần giao 1 đã vào sổ 10 bằng phiếu mã 3."""
    po, item, rows = make_po(env, deliveries=deliveries)
    _change(env, po, rows[0], 10)
    assert _sync(env, po) == []
    assert balance(env, brand=None)[0] == D("10")
    return po, item, rows


def _assert_cleared(env, po):
    rows = deltas(env, po)
    assert all(int(r.state) == 2 for r in rows), [(float(r.qty_delta), int(r.state), r.error) for r in rows]
    assert balance(env, brand=None)[0] == D("0")


def test_luu_dmh_bo_lan_giao_co_phieu_ma_3_thi_huy_phieu(env):
    from app.modules.purchase_order import service as po_service
    from app.modules.purchase_order.schema import DeliveryIn, POUpdate

    po, item, (d1, d2) = _stocked(env)
    po_service.update_po(env.db, po.id, POUpdate(items=[_row(item, [DeliveryIn(id=d2.id, delivery_no=2, ship_qty=50)])]),
                         ACTOR)
    _assert_cleared(env, po)


def test_huy_duyet_roi_bo_ca_dong_hang_co_phieu_ma_3_thi_huy_phieu(env):
    from app.modules.purchase_order import service as po_service
    from app.modules.purchase_order.schema import POUpdate

    from app.modules.purchase_order.model import POItem

    po, item, _ = _stocked(env, deliveries=((100, 0, None),))
    po.status = "draft"                     # *Hủy duyệt* về nháp: đơn đã duyệt không bỏ được dòng hàng
    keep = POItem(po_id=po.id, product_code=env.nhan.code, product_name=env.nhan.name, unit="Cái", qty_order=5, price=1,
                  warehouse_code="HL", progress_status="ordered", created_by=ACTOR)
    env.db.add(keep)
    env.db.commit()
    po_service.update_po(env.db, po.id, POUpdate(items=[_row(keep, [])]), ACTOR)
    _assert_cleared(env, po)


def _snapshot(env, po) -> str:
    from sqlalchemy import inspect as sa_inspect

    from app.modules.purchase_order import service as po_service

    def cols(o):
        return {c.key: getattr(o, c.key) for c in sa_inspect(o).mapper.column_attrs if c.key not in ("created_at", "updated_at")}

    data = {"po": cols(po), "items": []}
    for it in po_service.items_of(env.db, po.id):
        row = cols(it)
        row["_deliveries"] = [cols(x) for x in po_service.deliveries_of(env.db, it.id)]
        data["items"].append(row)
    return json.dumps(data, ensure_ascii=False, default=str)


def test_hoan_tac_lo_nhap_lieu_bo_lan_giao_moi_co_phieu_ma_3_thi_huy_phieu(env):
    from app.core.stock_codes import ReceiptDeltaCause
    from app.modules.import_tool.service import _revert_po
    from app.modules.purchase_order.model import PODelivery
    from app.modules.stock import po_receipt_sync, receipt_delta

    po, item, _ = make_po(env)
    snap = _snapshot(env, po)                       # bản chụp trước lô: chỉ có lần giao 1
    before = receipt_delta.snapshot(env.db, po)
    env.db.add(PODelivery(po_id=po.id, po_item_id=item.id, delivery_no=2, ship_qty=10, received_qty=10,
                          received_date="2026-12-03", created_by=ACTOR))
    env.db.flush()
    receipt_delta.capture(env.db, po, before, ACTOR, ReceiptDeltaCause.IMPORT)
    env.db.commit()
    assert _sync(env, po) == [] and balance(env, brand=None)[0] == D("10")
    _revert_po(env.db, [SimpleNamespace(survey_id=po.id, was_new=False, snapshot=snap)], ACTOR)
    env.db.commit()
    assert po_receipt_sync.sync_po(env.db, po.id, ACTOR) == []
    _assert_cleared(env, po)


def test_form_cu_khong_so_goc_ma_so_nhan_kho_bat_so_da_doi_thi_409(env):
    from app.modules.purchase_order import service as po_service
    from app.modules.purchase_order.model import PODelivery
    from app.modules.purchase_order.schema import DeliveryBase, DeliveryIn, POUpdate

    po, item, (d1,) = make_po(env)
    env.db.query(PODelivery).filter(PODelivery.id == d1.id).one().received_qty = 60    # kho vừa ghi lần nhận
    env.db.commit()
    stale = DeliveryIn(id=d1.id, delivery_no=1, ship_qty=100, received_qty=0)
    with pytest.raises(HTTPException) as exc:
        po_service.update_po(env.db, po.id, POUpdate(items=[_row(item, [stale])]), ACTOR)
    assert exc.value.status_code == 409 and "Nhận hàng theo ĐMH" in exc.value.detail
    env.db.rollback()
    assert received(env, d1) == D("60")
    #  Gửi đúng số đang lưu (không đổi) thì lưu được; có số gốc thì theo luật cộng phần người sửa.
    same = DeliveryIn(id=d1.id, delivery_no=1, ship_qty=100, received_qty=60)
    po_service.update_po(env.db, po.id, POUpdate(items=[_row(item, [same])]), ACTOR)
    based = DeliveryIn(id=d1.id, delivery_no=1, ship_qty=100, received_qty=5, base=DeliveryBase(received_qty=0))
    po_service.update_po(env.db, po.id, POUpdate(items=[_row(item, [based])]), ACTOR)
    assert received(env, d1) == D("65")


def test_form_cu_khong_so_goc_o_kho_chua_bat_so_van_luu_nhu_cu(env):
    from app.modules.purchase_order import service as po_service
    from app.modules.purchase_order.schema import DeliveryIn, POUpdate

    po, item, (d1,) = make_po(env, warehouse="CU", deliveries=((100, 60, None),))
    row = DeliveryIn(id=d1.id, delivery_no=1, ship_qty=100, received_qty=0, warehouse_code="CU")
    po_service.update_po(env.db, po.id, POUpdate(items=[_row(item, [row], warehouse_code="CU")]), ACTOR)
    assert received(env, d1) == D("0")


def test_khong_doi_don_vi_van_chuyen_cua_lan_giao_da_nhan(env):
    from app.modules.purchase_order import service as po_service
    from app.modules.purchase_order.schema import DeliveryIn, POUpdate

    po, item, (d1,) = make_po(env, warehouse="CU", deliveries=((100, 5, None),))
    row = DeliveryIn(id=d1.id, delivery_no=1, ship_qty=100, received_qty=5, ship_unit="Cuộn", warehouse_code="CU")
    with pytest.raises(HTTPException) as exc:
        po_service.update_po(env.db, po.id, POUpdate(items=[_row(item, [row], warehouse_code="CU")]), ACTOR)
    assert exc.value.status_code == 400 and "đơn vị vận chuyển" in exc.value.detail
    env.db.rollback()
    #  Lần giao chưa nhận thì đổi được.
    po2, item2, (d2,) = make_po(env, warehouse="CU")
    row = DeliveryIn(id=d2.id, delivery_no=1, ship_qty=100, received_qty=0, ship_unit="Cuộn", warehouse_code="CU")
    po_service.update_po(env.db, po2.id, POUpdate(items=[_row(item2, [row], warehouse_code="CU")]), ACTOR)


def test_doi_kho_sang_kho_chua_bat_so_cung_luc_giam_so_ghi_phan_giam_vao_kho_cu(env):
    from app.modules.purchase_order import service as po_service
    from app.modules.purchase_order.schema import DeliveryBase, DeliveryIn, POUpdate

    po, item, (d1,) = _stocked(env, deliveries=((100, 0, None),))
    row = DeliveryIn(id=d1.id, delivery_no=1, ship_qty=100, received_qty=0, warehouse_code="CU",
                     base=DeliveryBase(received_qty=10))
    po_service.update_po(env.db, po.id, POUpdate(items=[_row(item, [row])]), ACTOR)
    rows = deltas(env, po)
    assert [(r.warehouse_code, D(str(r.qty_delta))) for r in rows][-1] == ("HL", D("-10"))
    _assert_cleared(env, po)


def test_nhap_cu_ma_0_sua_ghi_chu_van_giu_ma_0(env):
    from app.core.stock_codes import StockSourceType
    from app.modules.stock import doc_service
    from app.modules.stock.model import StockDoc
    from kho_factory import make_doc

    po, item, (d1,) = make_po(env, deliveries=((100, 10, None),))
    doc = make_doc(env, 1, "NHAP_MUA", [{"qty": "5", "source_line_id": d1.id}],
                   source_type=int(StockSourceType.PURCHASE_ORDER), source_id=po.id)
    env.db.query(StockDoc).filter(StockDoc.id == doc.id).one().po_sync_mode = 0      # phiếu nháp lập trước khi có đồng bộ
    env.db.commit()
    doc_service.update_doc(env.db, doc, {"note": "ghi chú mới"}, ACTOR)
    env.db.commit()
    assert int(doc.po_sync_mode) == 0
    doc_service.update_doc(env.db, doc, {"reason_id": env.reasons["NHAP_KHAC"]}, ACTOR)
    doc_service.update_doc(env.db, doc, {"reason_id": env.reasons["NHAP_MUA"]}, ACTOR)
    assert int(doc.po_sync_mode) == 1                                              # đổi loại thật thì tính lại


def test_nhap_lieu_khoa_don_theo_khoa_chinh_chi_khi_chay_that():
    """`misa_code` không có chỉ mục: khóa theo nó là khóa cả bảng đơn suốt lô (cả khi chạy thử). Dựng tệp Excel quá nặng, khóa bằng
    mã nguồn như bài kiểm duoc-CR-784."""
    import inspect

    from app.modules.import_tool import po_import

    src = inspect.getsource(po_import.run)
    lookup = src[src.index("found = (db.query(PurchaseOrder.id)"):src.index("was_new = po is None")]
    assert "with_for_update" not in lookup.split("po = None")[0]
    assert "query.with_for_update().populate_existing() if apply else query" in lookup
    assert "receipt_before = {} if (was_new or not apply)" in src


#  ── Lượt rà đồng bộ thứ hai ───────────────────────────────────────────────────────────────────────────

def test_huy_duyet_giam_roi_tang_lai_thi_so_kho_theo_kip_dmh(env):
    """Đơn *Hủy duyệt* về nháp: lần giao đã có lịch sử phiếu mã 3 thì bắt phần chênh cả hai chiều (giảm 10 -> 4 rồi tăng lại 4 -> 10)."""
    from app.modules.purchase_order import service as po_service
    from app.modules.purchase_order.model import PurchaseOrder
    from app.modules.purchase_order.schema import DeliveryBase, DeliveryIn, POUpdate

    po, item, (d1,) = _stocked(env, deliveries=((100, 0, None),))
    env.db.query(PurchaseOrder).filter(PurchaseOrder.id == po.id).one().status = "draft"
    env.db.commit()
    for old, new in ((10, 4), (4, 10)):
        row = DeliveryIn(id=d1.id, delivery_no=1, ship_qty=100, received_qty=new, base=DeliveryBase(received_qty=old))
        po_service.update_po(env.db, po.id, POUpdate(items=[_row(item, [row])]), ACTOR)
    env.db.query(PurchaseOrder).filter(PurchaseOrder.id == po.id).one().status = "approved"
    env.db.commit()
    _sync(env, po)
    assert received(env, d1) == D("10")
    assert balance(env, brand=None)[0] == D("10")
    assert all(int(r.state) == 2 for r in deltas(env, po))


def test_phan_du_duong_cua_lan_giao_da_xoa_van_ghi_duoc(env):
    """Sau khi hủy phiếu mã 3 còn phần dư dương (dòng *phần còn lại*) mà lần giao vừa bị xóa: vòng sau vẫn dựng được lần giao thay thế."""
    from app.core.stock_codes import ReceiptDeltaCause
    from app.modules.purchase_order.model import PODelivery
    from app.modules.stock.model import PoReceiptDelta

    po, item, (d1, _d2) = _stocked(env)
    env.db.query(PODelivery).filter(PODelivery.id == d1.id).delete()
    env.db.add(PoReceiptDelta(direction=1, po_id=po.id, po_item_id=item.id, delivery_id=d1.id, delivery_no=1,
                              product_code=item.product_code, warehouse_code="HL", receipt_date=today(), qty_delta=3, cause=int(ReceiptDeltaCause.REMAINDER),
                              state=1, created_by=ACTOR, updated_by=ACTOR))
    env.db.commit()
    assert _sync(env, po) == []
    assert balance(env, brand=None)[0] == D("13")


def test_luu_dmh_ket_khoa_sau_commit_chinh_van_tra_thanh_cong_kem_canh_bao(env, monkeypatch):
    from sqlalchemy.exc import OperationalError

    from app.modules.purchase_order import edit_service
    from app.modules.purchase_order import service as po_service
    from app.modules.purchase_order.schema import DeliveryIn, POUpdate

    po, item, (d1,) = make_po(env, warehouse="CU")

    def _deadlock(*args, **kwargs):
        raise OperationalError("UPDATE ...", {}, Exception(1213, "Deadlock found"))

    monkeypatch.setattr(edit_service, "after_receipt_saved", _deadlock)
    row = DeliveryIn(id=d1.id, delivery_no=1, ship_qty=100, received_qty=7, warehouse_code="CU")
    po_service.update_po(env.db, po.id, POUpdate(items=[_row(item, [row])]), ACTOR)
    assert received(env, d1) == D("7")
    assert any("kẹt" in w for w in env.db.info.get("po_receipt_warnings", []))


@pytest.mark.parametrize("blank", [None, ""])
def test_so_goc_trong_van_bao_ve_ngay_nhan_va_ket_qua_kiem_cua_kho(env, blank):
    """Khóa có mặt trong `base` (kể cả null hay chuỗi rỗng) là ô được bảo vệ: kho ghi ngày nhận và *Đạt* trong lúc thu mua mở form,
    form lưu mà không đụng hai ô đó thì giữ số của kho."""
    from app.modules.purchase_order import service as po_service
    from app.modules.purchase_order.model import PODelivery
    from app.modules.purchase_order.schema import DeliveryBase, DeliveryIn, POUpdate

    po, item, (d1,) = make_po(env, warehouse="CU")
    row = env.db.query(PODelivery).filter(PODelivery.id == d1.id).one()
    row.received_qty, row.received_date, row.qc_result = 5, "2026-12-05", "Đạt"
    env.db.commit()
    form = DeliveryIn(id=d1.id, delivery_no=1, ship_qty=100, received_qty=0, received_date=blank or "", qc_result=blank or "",
                      warehouse_code="CU", base=DeliveryBase(received_qty=0, received_date=blank, qc_result=blank))
    po_service.update_po(env.db, po.id, POUpdate(items=[_row(item, [form])]), ACTOR)
    env.db.expire_all()
    saved = env.db.query(PODelivery).filter(PODelivery.id == d1.id).one()
    assert (D(str(saved.received_qty)), saved.received_date, saved.qc_result) == (D("5"), "2026-12-05", "Đạt")

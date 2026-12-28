"""Lát d phía Agent 5: lưu một lượt các lần nhập (hợp đồng 7.2), làm lại, popup dòng, thẻ Nhập kho của đơn.

Dùng thế giới của Agent 3 (`test_dong_bo_lan_nhap_san_xuat_lat_d.build_world`): một đơn, hai kho vật lý có ngăn Dùng được,
nên đường đi qua hàm đồng bộ sổ kho thật."""
from decimal import Decimal as D
from types import SimpleNamespace

import pytest

from app.core.production_codes import ProductionOrderStatus, ProductionReceiptState
from app.modules.production import receipt_service
from app.modules.production.common import FieldErrors
from app.modules.production.model import ProductionOrder, ProductionOrderLine, ProductionReceipt
from app.modules.production.schema import ReceiptBatchIn
from test_dong_bo_lan_nhap_san_xuat_lat_d import build_world

USER = SimpleNamespace(id=1, employee_id=0)


def _batch(w, **body):
    w.db.expire_all()
    order = w.db.get(ProductionOrder, w.order.id)
    line = w.db.get(ProductionOrderLine, w.line.id)
    return receipt_service.save_batch(w.db, order, line, ReceiptBatchIn(**body), USER)


def test_luu_mot_luot_lap_phieu_kho_dien_san_kho_va_tinh_lai(db):
    w = build_world(db)
    today = w.today.isoformat()
    out = _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "3000"},
                            {"kind": 4, "doc_date": today, "qty": "1000"}])
    assert out["summary"] == {"created": 2, "updated": 0, "cancelled": 0, "failed": 0, "pending": 0}, out
    assert [r["state"] for r in out["receipts"]] == [int(ProductionReceiptState.POSTED)] * 2
    assert all(r["stock_doc_code"] for r in out["receipts"])
    assert out["line"]["qty_produced"] == "3000.000" and out["line"]["qty_received"] == "1000.000"
    assert out["status_changed"]["to_label"] == "Đang nhận hàng"
    rows = db.query(ProductionReceipt).order_by(ProductionReceipt.receipt_no).all()
    assert (rows[0].to_warehouse_id, rows[1].from_warehouse_id, rows[1].to_warehouse_id) == (w.ngc, w.ngc, w.cty)

    out = _batch(w, update=[{"id": rows[0].id, "qty": "3500"}], cancel=[rows[1].id])
    assert out["summary"]["updated"] == 1 and out["summary"]["cancelled"] == 1
    assert out["line"]["qty_produced"] == "3500.000" and out["line"]["qty_received"] == "0.000"
    db.expire_all()
    assert db.get(ProductionReceipt, rows[1].id).state == int(ProductionReceiptState.REMOVED)


def test_loi_theo_o_khong_ghi_gi(db):
    w = build_world(db)
    tomorrow = (w.today.toordinal() + 1)
    from datetime import date

    with pytest.raises(FieldErrors) as err:
        _batch(w, create=[{"kind": 1, "doc_date": date.fromordinal(tomorrow).isoformat(), "qty": "0"}])
    assert {e["field"] for e in err.value.errors} == {"create[0].doc_date", "create[0].qty"}
    assert db.query(ProductionReceipt).count() == 0


def test_chi_sua_lab_khong_dung_so_kho_va_lam_lai(db):
    w = build_world(db)
    out = _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "100"}])
    rid = out["receipts"][0]["id"]
    out = _batch(w, update=[{"id": rid, "lab_result": 1, "note": "Lab đạt"}])
    assert out["receipts"] == [], "chỉ đổi ô Lab, ghi chú thì không gọi đồng bộ"
    row = db.get(ProductionReceipt, rid)
    row.state = int(ProductionReceiptState.FAILED)
    db.commit()
    order = db.get(ProductionOrder, w.order.id)
    assert receipt_service.retry(db, order, row, USER)["state"] == int(ProductionReceiptState.POSTED)
    with pytest.raises(Exception):
        receipt_service.retry(db, order, db.get(ProductionReceipt, rid), USER)


def test_the_nhap_kho_va_dong_don_theo_so_nhan_that(db):
    from app.modules.production.order_service import close_order

    w = build_world(db)
    _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "5000", "invoice_no": "HD-01"},
                      {"kind": 4, "doc_date": w.today.isoformat(), "qty": "5000"}])
    card = receipt_service.order_receipts(db, db.get(ProductionOrder, w.order.id))
    assert card["active_count"] == 2 and card["items"][0]["stock_doc_code"]
    assert " -> " in next(i["warehouse_label"] for i in card["items"] if i["kind"] == 4)
    order = db.get(ProductionOrder, w.order.id)
    changed, warnings = close_order(db, order, "", USER)
    assert order.status == ProductionOrderStatus.COMPLETED and warnings == [], "nhận đủ theo phiếu kho thật"


def test_khong_doi_loai_va_han_dung_tu_tinh(db):
    from datetime import timedelta

    w = build_world(db)
    product = w.env.chai
    product.shelf_life_days = 365
    db.commit()
    mfg = w.today - timedelta(days=10)
    out = _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "10", "mfg_date": mfg.isoformat(),
                             "lot_no": "L01"}])
    row = db.get(ProductionReceipt, out["receipts"][0]["id"])
    assert row.exp_date == mfg + timedelta(days=365)
    with pytest.raises(FieldErrors) as err:
        _batch(w, update=[{"id": row.id, "kind": 2}])
    assert [e["field"] for e in err.value.errors] == ["update[0].kind"]


def test_thu_tu_ghi_so_va_thoi_bo_khi_khong_go_duoc(db):
    """Rà ráp của Agent 6: gõ Nhận về trước Nhập thành phẩm vẫn qua (nhập ghi trước); bỏ lần nhập mà hàng đã chuyển về kho
    thì ghi sổ lỗi, Thôi bỏ đưa lại như cũ."""
    w = build_world(db)
    today = w.today.isoformat()
    out = _batch(w, create=[{"kind": 4, "doc_date": today, "qty": "1500"},
                            {"kind": 1, "doc_date": today, "qty": "3500"}])
    assert out["summary"]["failed"] == 0, out["receipts"]
    finished = next(r for r in db.query(ProductionReceipt) if r.kind == 1)
    out = _batch(w, cancel=[finished.id])
    assert out["summary"]["failed"] == 1, "hàng đã chuyển về kho nên chưa gỡ được phiếu nhập"
    assert out["line"]["qty_produced"] == "3500.000", "phiếu còn trong sổ thì số đã sản xuất vẫn tính 3.500"
    out = _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "480"}])
    assert out["line"]["qty_produced"] == "3980.000", "rà ráp Agent 6: không tụt về 480"
    _batch(w, cancel=[out["receipts"][0]["id"]])
    out = _batch(w, restore=[finished.id])
    db.expire_all()
    row = db.get(ProductionReceipt, finished.id)
    assert not row.is_cancelled and row.state == int(ProductionReceiptState.POSTED) and out["summary"]["failed"] == 0
    assert out["line"]["qty_produced"] == "3500.000"
    moving = next(r for r in db.query(ProductionReceipt) if r.kind == 4)
    out = _batch(w, cancel=[finished.id, moving.id])
    assert out["summary"] == {"created": 0, "updated": 0, "cancelled": 2, "failed": 0, "pending": 0}, "bỏ nhận về trước rồi bỏ nhập"


def test_ra_cheo_agent3_giam_nhan_ve_ghi_truoc_va_so_0_khi_sua(db):
    """Sửa giảm cả thành phẩm lẫn nhận về trong một lượt (thành phẩm gửi trước) vẫn qua; sửa số về 0 báo theo ô."""
    w = build_world(db)
    today = w.today.isoformat()
    _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "3000"}, {"kind": 4, "doc_date": today, "qty": "2500"}])
    finished = next(r for r in db.query(ProductionReceipt) if r.kind == 1)
    moving = next(r for r in db.query(ProductionReceipt) if r.kind == 4)
    out = _batch(w, update=[{"id": finished.id, "qty": "2000"}, {"id": moving.id, "qty": "1500"}])
    assert [r["id"] for r in out["receipts"]] == [moving.id, finished.id], "nhận về sửa giảm ghi sổ trước"
    assert out["receipts"][0]["state"] == int(ProductionReceiptState.POSTED)
    assert out["line"]["qty_received"] == "1500.000"
    #  Giảm lần nhập thành phẩm khi đã có hàng chuyển đi: receipt_sync hủy phiếu cũ rồi lập lại nên tồn âm giữa chừng
    #  (đã báo Agent 3); số đã sản xuất giữ số cũ cho tới khi sửa.
    with pytest.raises(FieldErrors) as err:
        _batch(w, update=[{"id": finished.id, "qty": "0"}])
    assert [e["field"] for e in err.value.errors] == ["update[0].qty"]


def test_dieu_44_phieu_tu_sinh_khong_sua_khong_huy_o_man_kho_va_dieu_46_nhac(db):
    """Điều 44: phiếu kho sinh từ lần nhập (nguồn 8) không sửa, không hủy qua đường của màn Phiếu kho (gọi thẳng hàm của API);
    chỉ đổi qua lần nhập. Điều 46: đơn chưa duyệt, chưa gửi vẫn ghi lần nhập, máy nhắc."""
    from fastapi import HTTPException

    from app.modules.stock import doc_service, posting_service
    from app.modules.stock.model import StockDoc

    w = build_world(db)
    out = _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "100"}])
    assert {x["code"] for x in out["warnings"]} == {"order_not_approved", "order_not_sent"}
    doc = db.query(StockDoc).filter(StockDoc.source_type == 8).one()
    with pytest.raises(HTTPException) as err:
        doc_service.update_doc(db, doc, {"note": "sửa tay"}, 1)
    assert err.value.status_code == 400
    db.rollback()
    with pytest.raises(HTTPException) as err:
        posting_service.cancel_stock_doc(db, doc.id, 1, "hủy tay")
    #  Từ 28/12 (khóa chuỗi phiếu do Sản xuất sinh, Agent 3): câu nêu thẳng đơn gốc thay cho câu chung "chứng từ gốc".
    assert err.value.status_code == 400 and "Đơn hàng sản xuất" in str(err.value.detail)


def test_dieu53_luot_tren_ba_lan_chi_luu_cho_ghi_so_roi_ghi_lan_luot_qua_retry(db):
    """Plan điều 53: tới 3 lần nhập ghi sổ ngay; nhiều hơn thì lưu ở *chờ ghi sổ*, trả `pending_ids`, màn gọi `retry` lần lượt.
    Số trên dòng chỉ tính lần đã khớp sổ."""
    w = build_world(db)
    today = w.today.isoformat()
    three = _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "10"} for _ in range(3)])
    assert three["pending_ids"] == [] and three["summary"]["pending"] == 0
    assert [r["state"] for r in three["receipts"]] == [int(ProductionReceiptState.POSTED)] * 3
    out = _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "100"} for _ in range(4)])
    assert len(out["pending_ids"]) == 4 and out["summary"]["pending"] == 4
    assert [r["state"] for r in out["receipts"]] == [int(ProductionReceiptState.PENDING)] * 4
    assert out["line"]["qty_produced"] == "30.000", "lần chờ ghi sổ chưa tính vào số của dòng"
    db.expire_all()
    order = db.get(ProductionOrder, w.order.id)
    popup = receipt_service.line_popup(db, order, receipt_service.line_base(db, order, w.line.id)[1], {})
    assert popup["pending_ids"] == out["pending_ids"], "mở lại popup thì Ghi sổ tiếp theo đúng thứ tự"
    for done, rid in enumerate(out["pending_ids"], start=1):
        db.expire_all()
        order = db.get(ProductionOrder, w.order.id)
        res = receipt_service.retry(db, order, db.get(ProductionReceipt, rid), USER)
        assert res["state"] == int(ProductionReceiptState.POSTED), res
        db.expire_all()
        assert db.get(ProductionOrderLine, w.line.id).qty_produced == D("30") + 100 * done


# ── Nhận về không nhỏ hơn Trả hàng, chặn ngay lúc lưu (A1 chốt 28/12, ca Agent 4 trên dev) ─────────────────────────────


def _other_goods_and_moves(w):
    """Kho công ty có sẵn 1.000 cùng mã của đơn khác; đơn này nhập 600, nhận về 400, trả 100."""
    from kho_factory import receipt

    receipt(w.env, "1000", warehouse_id=w.cty)
    today = w.today.isoformat()
    _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "600"}, {"kind": 4, "doc_date": today, "qty": "400"},
                      {"kind": 5, "doc_date": today, "qty": "100"}])
    rows = {r.kind: r for r in w.db.query(ProductionReceipt).filter_by(order_line_id=w.line.id)}
    return rows[4], rows[5]


def test_luu_giam_nhan_ve_duoi_tra_hang_bi_chan_khong_ghi_gi(db):
    w = build_world(db)
    home, back = _other_goods_and_moves(w)
    with pytest.raises(FieldErrors) as exc:
        _batch(w, update=[{"id": home.id, "qty": "50"}])
    err = exc.value.errors[0]
    assert err["field"] == "update[0].qty"
    assert err["message"] == "Không giảm được: 100 đã trả lại nơi gia công từ lần nhận về này; bỏ hoặc giảm Trả hàng trước"
    db.expire_all()
    assert db.get(ProductionReceipt, home.id).qty == D("400"), "không ghi gì"
    with pytest.raises(FieldErrors) as exc:
        _batch(w, cancel=[home.id])
    assert exc.value.errors[0]["field"] == "cancel[0]"


def test_luu_tra_hang_vuot_nhan_ve_bi_chan(db):
    w = build_world(db)
    home, back = _other_goods_and_moves(w)
    with pytest.raises(FieldErrors) as exc:
        _batch(w, update=[{"id": back.id, "qty": "500"}])
    assert exc.value.errors[0]["message"] == "Không trả được: dòng này mới nhận về 400; trả hàng không vượt số đã nhận về"
    with pytest.raises(FieldErrors) as exc:
        _batch(w, create=[{"kind": 5, "doc_date": w.today.isoformat(), "qty": "301"}])
    assert exc.value.errors[0]["field"] == "create[0].qty"


def test_luu_cung_luot_giam_nhan_ve_va_bo_tra_hang_thi_qua(db):
    w = build_world(db)
    home, back = _other_goods_and_moves(w)
    out = _batch(w, update=[{"id": home.id, "qty": "50"}], cancel=[back.id])
    assert out["summary"]["failed"] == 0, out
    assert out["line"]["qty_received"] == "50.000"


def test_luu_tren_ba_lan_vi_pham_bi_chan_truoc_hang_cho(db):
    """Lượt lớn (điều 53) cũng bị chặn ngay lúc lưu, không vào hàng chờ ghi sổ."""
    w = build_world(db)
    home, back = _other_goods_and_moves(w)
    today = w.today.isoformat()
    with pytest.raises(FieldErrors):
        _batch(w, create=[{"kind": 5, "doc_date": today, "qty": "100"} for _ in range(4)])
    assert w.db.query(ProductionReceipt).filter_by(order_line_id=w.line.id).count() == 3


def test_nhan_ve_rong_vuot_da_san_xuat_chi_nhac(db):
    """A1 chốt 28/12: nhận về ròng lớn hơn đã sản xuất thì vẫn lưu, chỉ nhắc; chỉ nhắc khi lượt làm lệch thêm."""
    w = build_world(db)
    today = w.today.isoformat()
    out = _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "300"}])
    assert not any(x["code"] == "received_over_produced" for x in out["warnings"])
    w.db.expire_all()
    from kho_factory import receipt
    receipt(w.env, "1000", warehouse_id=w.ngc)   # nơi gia công có sẵn hàng để nhận về trước
    out = _batch(w, create=[{"kind": 4, "doc_date": today, "qty": "400"}])
    assert out["summary"]["failed"] == 0, out
    warn = [x for x in out["warnings"] if x["code"] == "received_over_produced"]
    assert warn and warn[0]["message"] == "Đã nhận về 400 nhiều hơn đã sản xuất 300, kiểm lại số", out["warnings"]
    out = _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "50"}])
    assert not any(x["code"] == "received_over_produced" for x in out["warnings"]), "lượt làm bớt lệch thì không nhắc"
    prod = next(r for r in w.db.query(ProductionReceipt).filter_by(order_line_id=w.line.id, kind=1) if r.qty == D("300"))
    out = _batch(w, update=[{"id": prod.id, "qty": "100"}])
    assert any(x["code"] == "received_over_produced" for x in out["warnings"]), "giảm lần nhập làm lệch thêm thì nhắc"


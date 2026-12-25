"""bao-CR-810 — thủ kho ghi lần nhận theo ĐMH (tài liệu Kho 03 mục 5.2, 7.1, 7.4, 8.5).

Ghi lần nhận lập phiếu mã 2, xác nhận, ĐMH cộng trong cùng giao dịch; kho lỗi; thủ kho tự hủy được; xác nhận hỏng thì nháp nằm
lại; kho chưa bật sổ cộng thẳng; hệ số khi hai đơn vị khác nhau; mã chưa có đơn vị thì máy điền.
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import build_stock_env, deltas, keeper_env, make_po, received, site_with_defect_sub


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _post_receipt(client, po, item, **body):
    payload = {"po_item_id": item.id, "warehouse_code": "HL", "qty": "60"}
    payload.update(body)
    return client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts", json=payload)


def _docs(env, po):
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return env.db.query(StockDoc).filter(StockDoc.source_id == po.id).order_by(StockDoc.id).all()


def test_ghi_lan_nhan_lap_phieu_ma_2_xac_nhan_va_dmh_cong(env, client_as):
    from app.core.stock_codes import PoSyncMode, StockDocStatus
    from app.modules.stock.model import StockDocLine
    from kho_factory import balance

    po, item, (d1,) = make_po(env)
    keeper = keeper_env(env)
    res = _post_receipt(client_as(keeper), po, item, delivery_id=d1.id)
    assert res.status_code == 200, res.text
    assert res.json()["data"]["posted"] is True
    assert received(env, d1) == Decimal("60")
    (doc,) = _docs(env, po)
    assert int(doc.po_sync_mode) == int(PoSyncMode.RECEIVING) and int(doc.status) == int(StockDocStatus.POSTED)
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    assert line.source_line_id == d1.id
    assert Decimal(str(line.unit_cost)) == Decimal("1000")         # giá ĐMH điền lúc xác nhận
    assert balance(env, brand=None)[0] == Decimal("60")
    assert not deltas(env, po)                                      # chiều kho -> ĐMH không sinh phần chênh


def test_loi_o_buoc_cong_dmh_thi_so_cung_lui_va_nhap_nam_lai(env, monkeypatch):
    from types import SimpleNamespace

    from app.core.stock_codes import StockDocStatus
    from app.modules.goods_receipt import receiving_service
    from app.modules.stock import po_receipt_sync
    from app.modules.stock.model import StockLedger

    po, item, (d1,) = make_po(env)
    keeper = keeper_env(env)

    def boom(*args, **kwargs):
        raise RuntimeError("lỗi giả ở bước cộng ĐMH")

    monkeypatch.setattr(po_receipt_sync, "apply_doc_to_po", boom)
    data = SimpleNamespace(po_item_id=item.id, delivery_id=d1.id, warehouse_code="HL", qty=Decimal("60"), receipt_date=None,
                           qc_result=None, entry_factor=None)
    with pytest.raises(RuntimeError):
        receiving_service.record_receipt(env.db, keeper, po.id, data)
    env.db.rollback()
    assert env.db.query(StockLedger).count() == 0
    assert received(env, d1) == Decimal("0")
    (doc,) = _docs(env, po)
    assert int(doc.status) == int(StockDocStatus.DRAFT)              # nháp nằm lại, Thử ghi lại xác nhận tiếp


def test_vao_kho_loi_dmh_cong_du_kho_lan_giao_giu_nguyen(env, client_as):
    site_with_defect_sub(env)                     # HL và HL-L là hai kho con của cùng một kho vật lý
    po, item, (d1,) = make_po(env)
    keeper = keeper_env(env)
    client = client_as(keeper)
    assert _post_receipt(client, po, item, delivery_id=d1.id, qty="95").status_code == 200
    res = _post_receipt(client, po, item, delivery_id=d1.id, qty="5", warehouse_code="HL-L")
    assert res.status_code == 200, res.text
    assert received(env, d1) == Decimal("100")
    env.db.refresh(d1)
    assert d1.warehouse_code == ""                                  # kho của lần giao không đổi
    detail = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]
    receipts = detail["items"][0]["deliveries"][0]["receipts"]
    assert [r["is_defect"] for r in receipts] == [False, True]
    assert detail["items"][0]["deliveries"][0]["receipt_count"] == 2


def test_thu_kho_tu_huy_duoc_lan_nhan_minh_lap(env, client_as):
    from app.core.stock_codes import StockDocStatus

    po, item, (d1,) = make_po(env)
    keeper = keeper_env(env)
    client = client_as(keeper)
    _post_receipt(client, po, item, delivery_id=d1.id)
    (doc,) = _docs(env, po)
    assert client.post(f"/api/goods-receipt/receipts/{doc.id}/cancel", json={"reason": ""}).status_code == 422
    res = client.post(f"/api/goods-receipt/receipts/{doc.id}/cancel", json={"reason": "đếm nhầm"})
    assert res.status_code == 200, res.text
    assert received(env, d1) == Decimal("0")
    assert int(_docs(env, po)[0].status) == int(StockDocStatus.CANCELLED)


def test_kho_chua_bat_so_cong_thang_vao_lan_giao(env, client_as):
    from app.modules.stock.model import StockDoc

    po, item, (d1,) = make_po(env, warehouse="CU")
    keeper = keeper_env(env, warehouse=env.kho_cu)
    res = _post_receipt(client_as(keeper), po, item, delivery_id=d1.id, warehouse_code="CU", qty="40", qc_result="Đạt")
    assert res.status_code == 200, res.text
    assert res.json()["data"]["doc_id"] is None
    assert received(env, d1) == Decimal("40")
    assert env.db.query(StockDoc).count() == 0
    assert not deltas(env, po)
    env.db.refresh(d1)
    assert d1.qc_result == "Đạt"


def test_don_vi_khac_nhau_bat_buoc_he_so_va_tinh_gia_theo_8_5(env, client_as):
    from app.modules.stock.model import StockDocLine

    po, item, (d1,) = make_po(env, unit="Cuộn", qty=10, price=1000)
    keeper = keeper_env(env)
    client = client_as(keeper)
    res = _post_receipt(client, po, item, delivery_id=d1.id, qty="2")
    assert res.status_code == 400 and "hệ số" in res.json()["error"]["message"]
    plan = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]["items"][0]["unit_plan"]
    assert plan["needs_factor"] is True and plan["suggested_factor"] is None
    res = _post_receipt(client, po, item, delivery_id=d1.id, qty="2", entry_factor="5000")
    assert res.status_code == 200, res.text
    (doc,) = _docs(env, po)
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    assert Decimal(str(line.qty)) == Decimal("10000") and Decimal(str(line.entry_qty)) == Decimal("2")
    assert Decimal(str(line.unit_cost)) == Decimal("0.2") and Decimal(str(line.amount)) == Decimal("2000")
    assert received(env, d1) == Decimal("2")                        # ĐMH theo đơn vị ĐMH
    plan = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]["items"][0]["unit_plan"]
    assert plan["suggested_factor"] == 5000.0                       # gợi ý hệ số lần trước


def test_ma_chua_co_don_vi_thi_may_dien_tu_don_vi_dmh(env, client_as):
    env.nhan.unit = ""
    env.db.commit()
    po, item, (d1,) = make_po(env, product=env.nhan)
    keeper = keeper_env(env)
    res = _post_receipt(client_as(keeper), po, item, delivery_id=d1.id, qty="10")
    assert res.status_code == 200, res.text
    env.db.refresh(env.nhan)
    assert env.nhan.unit == "Cái"


def test_lan_nhan_ngoai_ke_hoach_tao_lan_giao_nguon_2(env, client_as):
    from app.modules.purchase_order.model import PODelivery

    po, item, (d1,) = make_po(env)
    keeper = keeper_env(env)
    res = _post_receipt(client_as(keeper), po, item, qty="7")
    assert res.status_code == 200, res.text
    extra = env.db.query(PODelivery).filter(PODelivery.id == res.json()["data"]["delivery_id"]).one()
    assert int(extra.created_source) == 2 and extra.delivery_no == 2 and Decimal(str(extra.received_qty)) == Decimal("7")


def test_chan_ngay_tuong_lai_so_khong_duong_va_kho_khong_duoc_giao(env, client_as):
    from datetime import timedelta

    from kho_factory import today

    po, item, (d1,) = make_po(env)
    keeper = keeper_env(env)
    client = client_as(keeper)
    tomorrow = (today() + timedelta(days=1)).isoformat()
    assert _post_receipt(client, po, item, delivery_id=d1.id, receipt_date=tomorrow).status_code == 400
    assert _post_receipt(client, po, item, delivery_id=d1.id, qty="0").status_code == 422
    res = _post_receipt(client, po, item, delivery_id=d1.id, warehouse_code="BS")
    assert res.status_code == 400 and "không thuộc kho" in res.json()["error"]["message"]


# ── Việc gác của plan gợi ý đơn vị (mục 9 câu 2): không tự điền đơn vị chứa hàng làm đơn vị tồn ──────────────────

def _unit(env, code, name, category=6):
    from app.modules.catalog.model import Unit

    unit = Unit(code=code, name=name, category=category)
    env.db.add(unit)
    env.db.commit()
    return unit


def test_dmh_ghi_thung_ma_chua_co_don_vi_thi_khong_dien_va_bao_ro(env, client_as):  # noqa: F811
    _unit(env, "THUNG", "Thùng")
    env.nhan.unit = ""
    env.db.commit()
    po, item, (d1,) = make_po(env, product=env.nhan, unit="Thùng")
    res = _post_receipt(client_as(keeper_env(env)), po, item, delivery_id=d1.id, qty="10")
    assert res.status_code == 400, res.text
    detail = res.json()["error"]["message"]
    assert f"Mã {env.nhan.code} chưa có đơn vị tồn" in detail
    assert "Thùng là đơn vị đóng gói" in detail and "Mã chưa có đơn vị" in detail
    assert "nhờ người khai mã chọn đơn vị" in detail                # thủ kho không có `product` write
    env.db.expire_all()
    assert env.nhan.stock_unit_id is None and not _docs(env, po)


def test_bi_chan_don_vi_dong_goi_khong_de_lai_lan_giao_rong(env, client_as):  # noqa: F811
    """Agent 4 kiểm dev 24/12: ghi lần nhận ngoài kế hoạch (không chọn lần giao) mà bị chặn vì ĐMH ghi Thùng thì không được để
    lại lần giao rỗng; bấm lại lần nữa cũng vậy. Lần giao có sẵn trong kế hoạch thì giữ nguyên."""
    from app.modules.purchase_order.model import PODelivery

    _unit(env, "THUNG", "Thùng")
    env.nhan.unit = ""
    env.db.commit()
    po, item, (d1,) = make_po(env, product=env.nhan, unit="Thùng")
    client = client_as(keeper_env(env))
    for _ in range(2):
        res = _post_receipt(client, po, item, qty="5")
        assert res.status_code == 400 and "Thùng là đơn vị đóng gói" in res.json()["error"]["message"], res.text
    env.db.expire_all()
    assert [d.id for d in env.db.query(PODelivery).filter(PODelivery.po_item_id == item.id)] == [d1.id]
    assert not _docs(env, po)


def test_buoc_lap_phieu_loi_http_cung_go_lan_giao_rong(env, client_as, monkeypatch):  # noqa: F811
    """Biên bản rà 24/12 N8: bước lập phiếu ném HTTPException (lô, đơn vị, thương hiệu không tồn tại) cũng gỡ lần giao vừa tạo."""
    from fastapi import HTTPException

    from app.modules.goods_receipt import receiving_service
    from app.modules.purchase_order.model import PODelivery

    def broken(*args, **kwargs):
        raise HTTPException(400, "Thương hiệu không tồn tại")

    monkeypatch.setattr(receiving_service, "_create_receipt_doc", broken)
    po, item, (d1,) = make_po(env)
    res = _post_receipt(client_as(keeper_env(env)), po, item, qty="5")
    assert res.status_code == 400 and "Thương hiệu không tồn tại" in res.json()["error"]["message"], res.text
    env.db.expire_all()
    assert [d.id for d in env.db.query(PODelivery).filter(PODelivery.po_item_id == item.id)] == [d1.id]


def test_buoc_lap_phieu_loi_bat_ngo_cung_go_lan_giao_rong(env, client_as, monkeypatch):  # noqa: F811
    """Rà chéo 25/12 n7: lỗi bất ngờ (không phải HTTPException / SyncError) ở bước lập phiếu cũng gỡ lần giao vừa tạo, lỗi vẫn
    nổi lên (500), không bị đổi thành câu 400."""
    from app.modules.goods_receipt import receiving_service
    from app.modules.purchase_order.model import PODelivery

    def broken(*args, **kwargs):
        raise RuntimeError("hỏng bất ngờ")

    monkeypatch.setattr(receiving_service, "_create_receipt_doc", broken)
    po, item, (d1,) = make_po(env)
    try:
        res = _post_receipt(client_as(keeper_env(env)), po, item, qty="5")
        assert res.status_code == 500, res.text
    except RuntimeError:
        pass                                    # TestClient đẩy thẳng lỗi máy chủ ra ngoài
    env.db.expire_all()
    assert [d.id for d in env.db.query(PODelivery).filter(PODelivery.po_item_id == item.id)] == [d1.id]


def test_dmh_ghi_chai_thuoc_nhom_dong_goi_nay_cung_luat_man_goi_y(env, client_as):  # noqa: F811
    """Việc B (A1 chốt 25/12, thay luật 24/12): Chai thuộc nhóm đóng gói nên màn Mã chưa có đơn vị cảnh báo, không chọn sẵn;
    lúc nhận hàng máy cũng không tự điền mà báo về màn đó. Một luật cho hai nơi."""
    _unit(env, "CHAI", "Chai")
    env.nhan.unit = ""
    env.db.commit()
    po, item, (d1,) = make_po(env, product=env.nhan, unit="Chai")
    res = _post_receipt(client_as(keeper_env(env)), po, item, delivery_id=d1.id, qty="10")
    assert res.status_code == 400, res.text
    detail = res.json()["error"]["message"]
    assert f"Mã {env.nhan.code} chưa có đơn vị tồn và máy không tự điền" in detail and "Chai là đơn vị đóng gói" in detail
    assert "Mã chưa có đơn vị" in detail and "Lần nhận này chưa được lưu" in detail   # đường thủ kho: không lưu gì
    assert "rồi ghi lại lần nhận." in detail
    env.db.expire_all()
    assert env.nhan.stock_unit_id is None and not _docs(env, po)


@pytest.mark.parametrize("unit_name", ["Chai", "Thùng"])
def test_duong_dong_bo_theo_dmh_cau_bao_ket_bang_thu_ghi_lai_so_kho(env, unit_name):
    """Agent 6 rà 25/12: thu mua gõ số nhận trên ĐMH thì số đã lưu trên đơn; câu báo không được bảo ghi lại lần nhận (sẽ thành
    nhận hai lần) mà bảo bấm Thử ghi lại sổ kho. Cả câu Việc B (Chai) lẫn câu đơn vị chứa hàng (Thùng)."""
    from app.modules.stock.po_receipt_sync import SyncError, stock_line_for

    _unit(env, unit_name.upper(), unit_name)
    env.nhan.unit = ""
    env.db.commit()
    make_po(env, product=env.nhan, unit=unit_name)
    with pytest.raises(SyncError) as err:
        stock_line_for(env.db, env.nhan, unit_name, Decimal("10"), 0, "DMH-MAU")
    message = str(err.value)
    assert f"Mã {env.nhan.code} chưa có đơn vị tồn" in message and "Số nhận trên đơn đã lưu" in message
    assert "máy tự sang sổ phần chờ" in message and "Lần nhận này chưa được lưu" not in message


def _pending_chai_po(env):
    """ĐMH đơn vị Chai, mã chưa có đơn vị tồn; thu mua gõ số nhận 10: số trên đơn lưu, phần sổ kho nằm chờ kèm câu báo."""
    from app.core.stock_codes import ReceiptDeltaState
    from test_dong_bo_dmh_sang_kho_cr810 import _auto_docs, _change, _sync

    env.nhan.unit = ""
    env.db.commit()
    po, item, (d1,) = make_po(env, product=env.nhan, unit="Chai", qty=10, deliveries=((10, 0, None),))
    _change(env, po, d1, 10)
    errors = _sync(env, po)
    assert errors and "Số nhận trên đơn đã lưu, chỉ phần sang sổ kho đang chờ" in errors[0]
    assert "máy tự sang sổ phần chờ" in errors[0]
    (row,) = deltas(env, po)
    assert row.state == int(ReceiptDeltaState.PENDING) and row.error == errors[0] and len(row.error) < 500   # không bị cắt
    assert row.error.endswith("kẻo số nhận bị cộng hai lần.")
    assert received(env, d1) == Decimal("10") and _auto_docs(env, po) == []
    return po, d1


def test_ghi_don_vi_xong_may_tu_sang_so_phan_cho(env):
    """A1 chốt 25/12: ghi đơn vị ở màn Mã chưa có đơn vị thì máy tự thử lại phần nhận đang chờ của mã đó; phần chờ thành phiếu,
    số nhận trên đơn giữ nguyên (không cộng hai lần); câu kết quả nói rõ đã sang sổ."""
    from app.core.stock_codes import ReceiptDeltaState, StockDocStatus
    from app.modules.stock import unit_suggest
    from app.modules.stock.model import StockDocLine
    from test_dong_bo_dmh_sang_kho_cr810 import _auto_docs

    chai = _unit(env, "CHAI", "Chai")
    po, d1 = _pending_chai_po(env)
    out = unit_suggest.apply(env.db, 1, [(env.nhan.id, chai.id)], unit_suggest.Viewer(can_po=False, can_supplier=False))
    assert out["written"] == 1 and out["receipt_sync"] == {"posted": 1, "pending": 0, "reason": ""}
    assert out["message"] == "Đã ghi đơn vị cho 1 mã. 1 lần nhận đang chờ đã sang sổ kho."
    (doc,) = _auto_docs(env, po)
    (line,) = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).all()
    assert int(doc.status) == int(StockDocStatus.POSTED) and Decimal(str(line.qty)) == Decimal("10")
    assert received(env, d1) == Decimal("10")                                # không cộng hai lần
    assert [r.state for r in deltas(env, po)] == [int(ReceiptDeltaState.DONE)]
    env.db.refresh(doc)
    assert not doc.created_by                                                 # máy lập: người lập trống (A1 chốt 25/12)


def test_ghi_don_vi_xong_phan_cho_con_vuong_ly_do_khac_thi_giu_don_vi_va_bao_ly_do(env, client_as):  # noqa: F811
    """Ghi đơn vị khác đơn vị ĐMH mà chưa có quy cách đổi: đơn vị vẫn ghi, phần chờ giữ lại kèm lỗi mới, câu kết quả nêu lý do.
    Có quy cách rồi thì nút Thử ghi lại sổ kho (dự phòng) vẫn chạy được."""
    from app.core.stock_codes import ReceiptDeltaState
    from app.modules.stock import unit_suggest
    from test_dong_bo_dmh_sang_kho_cr810 import _auto_docs

    _unit(env, "CHAI", "Chai")
    thung = _unit(env, "THUNG", "Thùng")
    po, d1 = _pending_chai_po(env)
    out = unit_suggest.apply(env.db, 1, [(env.nhan.id, thung.id)], unit_suggest.Viewer(can_po=False, can_supplier=False))
    env.db.refresh(env.nhan)
    assert out["written"] == 1 and env.nhan.stock_unit_id == thung.id        # lỗi đồng bộ không làm mất đơn vị vừa ghi
    assert (out["receipt_sync"]["posted"], out["receipt_sync"]["pending"]) == (0, 1)
    (row,) = deltas(env, po)
    assert row.state == int(ReceiptDeltaState.PENDING) and row.error and out["receipt_sync"]["reason"] == row.error
    assert "chưa có đơn vị tồn" not in row.error                             # lỗi mới, không còn lỗi thiếu đơn vị
    assert out["message"].startswith("Đã ghi đơn vị cho 1 mã. 1 lần nhận còn chờ: ")
    assert _auto_docs(env, po) == [] and received(env, d1) == Decimal("10")


# ── Việc B (A1 chốt 25/12): chỉ tự điền khi màn Mã chưa có đơn vị cũng chọn sẵn đúng một đơn vị ──────────────────

def test_viec_b_mua_hai_don_vi_khac_nhau_thi_khong_tu_dien(env):
    from app.modules.stock.po_receipt_sync import SyncError, ensure_stock_unit
    from app.modules.stock.unit_suggest import Viewer, build_rows

    _unit(env, "HOP", "Hộp", category=1)
    env.nhan.unit = ""
    env.db.commit()
    make_po(env, product=env.nhan, unit="Hộp")
    make_po(env, product=env.nhan, unit="Cái")
    row = build_rows(env.db, Viewer(can_po=False, can_supplier=False), [env.nhan])[0]
    assert row["kind"] == "many" and row["suggested_unit_id"] is None
    with pytest.raises(SyncError) as err:
        ensure_stock_unit(env.db, env.nhan, "Cái", 0, "DMH-2DV")
    assert "nhiều đơn vị khác nhau" in str(err.value) and "Hộp" in str(err.value) and "Cái" in str(err.value)
    assert "Mã chưa có đơn vị" in str(err.value) and "nhờ người khai mã" in err.value.hint
    assert env.nhan.stock_unit_id is None


def test_viec_b_cap_ma_ncc_khai_quy_cach_thi_khong_tu_dien(env):
    """Mua đều bằng Cái nhưng một cặp mã NCC khai 1 Cái = 12 đơn vị tồn: màn gợi ý cảnh báo, nhận hàng cũng không tự điền."""
    from app.modules.catalog.model import Unit
    from app.modules.product_supplier_code.model import ProductSupplierCode
    from app.modules.stock.po_receipt_sync import SyncError, ensure_stock_unit

    cai = env.db.query(Unit).filter(Unit.name == "Cái").first()
    env.nhan.unit = ""
    env.db.add(ProductSupplierCode(product_id=env.nhan.id, supplier_id=env.supplier.id, supplier_item_code="NCC-12",
                                   supplier_unit_id=cai.id, conversion_factor=Decimal("12")))
    env.db.commit()
    make_po(env, product=env.nhan, unit="Cái")
    with pytest.raises(SyncError) as err:
        ensure_stock_unit(env.db, env.nhan, "Cái", 0, "DMH-NCC")
    assert "1 Cái = 12 đơn vị tồn" in str(err.value) and "NCC-12" not in str(err.value)   # không lộ mã NCC
    assert env.nhan.stock_unit_id is None


def test_viec_b_mot_don_vi_khong_canh_bao_thi_van_tu_dien_va_ghi_nhat_ky(env):
    from app.modules.audit.model import AuditLog
    from app.modules.catalog.model import Unit
    from app.modules.stock.po_receipt_sync import ensure_stock_unit

    cai = env.db.query(Unit).filter(Unit.name == "Cái").first()
    env.nhan.unit = ""
    env.db.commit()
    make_po(env, product=env.nhan, unit="Cái")
    assert ensure_stock_unit(env.db, env.nhan, "Cái", 1, "DMH-CAI").id == cai.id
    assert env.nhan.stock_unit_id == cai.id
    assert env.db.query(AuditLog).filter(AuditLog.entity == "product", AuditLog.entity_id == env.nhan.id).count() == 1


def test_ma_da_co_don_vi_thi_dmh_ghi_thung_khong_dung_toi(env):
    from app.modules.stock.po_receipt_sync import ensure_stock_unit

    _unit(env, "THUNG", "Thùng")
    before = env.nhan.stock_unit_id
    assert before is not None
    unit = ensure_stock_unit(env.db, env.nhan, "Thùng", 1, "DMH-THU")
    assert unit is not None and unit.id == before and env.nhan.stock_unit_id == before


def test_nguoi_co_quyen_khai_ma_khong_bi_nhac_nho_nguoi_khac_va_loc_cung_chan(env):
    from app.modules.stock.po_receipt_sync import SyncError, ensure_stock_unit
    from nhan_hang_factory import grant, make_user

    _unit(env, "LOC", "Lốc")
    env.nhan.unit = ""
    env.db.commit()
    owner = make_user(env, "khai_ma")
    grant(env, owner, "product", "all", ("read", "write"))
    with pytest.raises(SyncError) as err:
        ensure_stock_unit(env.db, env.nhan, "lốc", owner.id, "DMH-LOC")
    assert "ĐMH ghi Lốc là đơn vị đóng gói" in str(err.value) and not err.value.hint
    with pytest.raises(SyncError) as err:
        ensure_stock_unit(env.db, env.nhan, "Lốc", 0, "DMH-LOC")         # đường máy (không người): nhắc nhờ người khai mã
    #  N7: lời nhắc theo quyền nằm ở `hint`, câu lưu vào dòng chờ (str) là câu trung tính.
    assert "nhờ người khai mã chọn đơn vị" in err.value.hint and "nhờ người khai mã" not in str(err.value)
    assert env.nhan.stock_unit_id is None


def test_xo_khong_nam_trong_danh_sach_van_tu_dien(env):
    from app.modules.stock.po_receipt_sync import ensure_stock_unit

    xo = _unit(env, "XO", "Xô", category=1)      # Xô không thuộc nhóm đóng gói ở danh mục này (Việc B: nhóm đóng gói thì cảnh báo)
    env.nhan.unit = ""
    env.db.commit()
    make_po(env, product=env.nhan, unit="Xô")
    assert ensure_stock_unit(env.db, env.nhan, "Xô", 1, "DMH-XO").id == xo.id


def test_dong_cho_thieu_quy_cach_dua_so_ve_roi_thu_kho_ghi_kem_quy_cach_dung_mot_lan(env, client_as):  # noqa: F811
    """Nhóm A mục 1 (A1 chốt 25/12): thu mua gõ 10 Thùng trên ĐMH, mã tồn theo Chai, chưa có quy cách Thùng sang Chai với nhà cung
    cấp này: số trên đơn lưu, phần sổ kho chờ kèm câu báo KHÔNG bảo ghi thêm lần nhận. Làm đúng câu báo: thu mua đưa số về như cũ,
    thủ kho ghi lần nhận 10 Thùng × 24: sổ kho vào đúng 240 Chai một lần, số nhận trên đơn là 10, không còn dòng chờ."""
    from app.core.stock_codes import ReceiptDeltaState, StockDocStatus
    from app.modules.stock.model import StockDoc, StockDocLine
    from test_dong_bo_dmh_sang_kho_cr810 import _auto_docs, _change, _sync

    chai, thung = _unit(env, "CHAI", "Chai"), _unit(env, "THUNG", "Thùng")
    env.nhan.stock_unit_id = chai.id
    env.db.commit()
    po, item, (d1,) = make_po(env, product=env.nhan, unit="Thùng", qty=10, deliveries=((10, 0, None),))
    _change(env, po, d1, 10)
    errors = _sync(env, po)
    assert errors and errors[0].startswith("Số nhận trên đơn đã lưu nhưng chưa biết 1 Thùng bằng bao nhiêu Chai")
    assert "ghi một lần nhận có hệ số" not in errors[0] and "Không ghi thêm lần nhận" in errors[0]
    assert _auto_docs(env, po) == [] and received(env, d1) == Decimal("10")
    _change(env, po, d1, 0)                                                   # thu mua đưa số về như cũ
    _sync(env, po)
    assert [r for r in deltas(env, po) if r.state == int(ReceiptDeltaState.PENDING)] == []
    res = client_as(keeper_env(env)).post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts", json={
        "po_item_id": item.id, "delivery_id": d1.id, "warehouse_code": "HL", "qty": "10",
        "entry_unit_id": thung.id, "entry_qty": "10", "entry_factor": "24"})
    assert res.status_code == 200, res.text
    env.db.expire_all()
    docs = env.db.query(StockDoc).filter(StockDoc.source_id == po.id, StockDoc.status == int(StockDocStatus.POSTED),
                                         StockDoc.reverses_doc_id.is_(None)).all()
    qty = sum(Decimal(str(ln.qty)) for d in docs for ln in env.db.query(StockDocLine).filter(StockDocLine.doc_id == d.id))
    assert qty == Decimal("240") and received(env, d1) == Decimal("10")
    assert [r for r in deltas(env, po) if r.state == int(ReceiptDeltaState.PENDING)] == []


def _pending_box_po(env):
    """ĐMH 10 Thùng, mã tồn theo Chai, chưa có quy cách Thùng sang Chai với nhà cung cấp: dòng chờ thiếu quy cách."""
    from test_dong_bo_dmh_sang_kho_cr810 import _change, _sync

    chai, thung = _unit(env, "CHAI", "Chai"), _unit(env, "THUNG", "Thùng")
    env.nhan.stock_unit_id = chai.id
    env.db.commit()
    po, item, (d1,) = make_po(env, product=env.nhan, unit="Thùng", qty=10, deliveries=((10, 0, None),))
    _change(env, po, d1, 10)
    errors = _sync(env, po)
    assert errors and "bấm Chọn quy cách trên dòng chờ ở màn Nhận hàng của đơn" in errors[0]
    (row,) = deltas(env, po)
    return po, item, d1, row, thung


def _posted_qty(env, po):
    from app.core.stock_codes import StockDocStatus
    from app.modules.stock.model import StockDoc, StockDocLine

    env.db.expire_all()
    docs = env.db.query(StockDoc).filter(StockDoc.source_id == po.id, StockDoc.status == int(StockDocStatus.POSTED),
                                         StockDoc.reverses_doc_id.is_(None)).all()
    return len(docs), sum(Decimal(str(ln.qty)) for d in docs for ln in env.db.query(StockDocLine).filter(StockDocLine.doc_id == d.id))


def test_chon_quy_cach_tren_dong_cho_sang_so_mot_lan_va_nho_cho_lan_sau(env, client_as):  # noqa: F811
    """A1 chốt 25/12: bấm Chọn quy cách trên dòng chờ, 1 Thùng = 24 Chai: sổ kho vào 240 Chai đúng một lần, số nhận giữ 10, dòng
    chờ hết; bấm lần hai bị từ chối, không ra phiếu thứ hai; đơn sau cùng nhà cung cấp tự dùng 24."""
    from app.core.stock_codes import ReceiptDeltaState
    from test_dong_bo_dmh_sang_kho_cr810 import _change, _sync

    po, item, d1, row, thung = _pending_box_po(env)
    client = client_as(keeper_env(env))
    detail = client.get(f"/api/goods-receipt/purchase-orders/{po.id}").json()["data"]
    (pending,) = detail["items"][0]["deliveries"][0]["pending"]
    assert pending["id"] == row.id and pending["needs_pack"] is True
    plan = detail["items"][0]["unit_plan"]
    assert (plan["po_unit_id"], plan["stock_unit"], plan["needs_factor"]) == (thung.id, "Chai", True)
    res = client.post(f"/api/goods-receipt/receipt-deltas/{row.id}/pack", json={"entry_factor": "24"})
    assert res.status_code == 200, res.text
    assert res.json()["data"]["errors"] == [] and res.json()["data"]["doc_id"]
    assert _posted_qty(env, po) == (1, Decimal("240")) and received(env, d1) == Decimal("10")
    assert [r.state for r in deltas(env, po)] == [int(ReceiptDeltaState.DONE)]
    again = client.post(f"/api/goods-receipt/receipt-deltas/{row.id}/pack", json={"entry_factor": "24"})
    assert again.status_code == 400 and _posted_qty(env, po) == (1, Decimal("240"))           # bấm hai lần: một phiếu
    po2, _, (d2,) = make_po(env, product=env.nhan, unit="Thùng", qty=5, deliveries=((5, 0, None),))
    _change(env, po2, d2, 5)
    assert _sync(env, po2) == [] and _posted_qty(env, po2) == (1, Decimal("120"))             # nhớ 24 cho nhà cung cấp này


def test_chon_quy_cach_nguoi_ngoai_pham_vi_kho_bi_tu_choi(env, client_as):  # noqa: F811
    po, item, d1, row, thung = _pending_box_po(env)
    outsider = keeper_env(env, warehouse=env.kho_2)                              # thủ kho BS, lần giao ở kho HL
    res = client_as(outsider).post(f"/api/goods-receipt/receipt-deltas/{row.id}/pack", json={"entry_factor": "24"})
    assert res.status_code in (400, 403, 404), res.text
    assert _posted_qty(env, po) == (0, Decimal("0")) and received(env, d1) == Decimal("10")
    bad = client_as(keeper_env(env)).post(f"/api/goods-receipt/receipt-deltas/{row.id}/pack", json={"entry_factor": "0"})
    assert bad.status_code == 422

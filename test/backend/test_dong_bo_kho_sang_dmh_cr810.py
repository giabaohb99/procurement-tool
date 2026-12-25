"""bao-CR-810 — chiều kho -> ĐMH (tài liệu Kho 03 mục 8.3): phiếu theo ĐMH ghi số nhận của lần giao khi xác nhận, hủy.

Nhập mua cộng, trả nhà cung cấp trừ, hủy ngược lại; lần giao của đơn khác, công ty khác bị chặn; đơn chưa duyệt, số sẽ âm: phiếu
vẫn xác nhận, có dòng chờ chiều 2, duyệt đơn thì tự ghi; luật 26 không cảnh báo khi cùng kho tổng; đơn đã hủy ghi thẳng; lỗi khóa
được thử lại; xem trước không cảnh báo thiếu giá.
"""
from decimal import Decimal as D

import pytest

from kho_factory import cancel, make_doc, post, receipt
from nhan_hang_factory import build_stock_env, deltas, make_po, received


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _purchase(env, po, delivery, qty, reason="NHAP_MUA", doc_type=1, **over):
    return make_doc(env, doc_type, reason, [{"qty": str(qty), "source_line_id": delivery.id}], source_type=1, source_id=po.id,
                    source_code=po.code, partner_id=env.supplier.id, **over)


def test_nhap_mua_cong_huy_phieu_tru_lai(env):
    po, item, (d1,) = make_po(env)
    doc = _purchase(env, po, d1, 60)
    assert post(env, doc).posted
    assert received(env, d1) == D("60")
    assert cancel(env, doc).posted
    assert received(env, d1) == D("0")
    assert not deltas(env, po)


def test_lan_giao_cua_don_khac_hoac_cong_ty_khac_bi_chan(env):
    po_a, _, (da,) = make_po(env)
    po_b, _, (db_,) = make_po(env)
    result = post(env, _purchase(env, po_a, db_, 10))
    assert not result.posted and result.errors[0].rule == 12 and "không thuộc đơn" in result.errors[0].message
    po_c, _, (dc,) = make_po(env, company_id=env.company_b.id)
    result = post(env, _purchase(env, po_c, dc, 10))
    assert not result.posted and "công ty khác" in result.errors[0].message


def test_don_chua_duyet_van_xac_nhan_cho_ghi_toi_khi_duyet(env):
    from app.modules.stock import po_receipt_sync

    po, item, (d1,) = make_po(env, status="submitted")
    assert post(env, _purchase(env, po, d1, 60)).posted
    assert received(env, d1) == D("0")
    (row,) = deltas(env, po)
    assert int(row.direction) == 2 and row.error.startswith("Đơn chưa duyệt: máy tự ghi")
    po.status = "approved"
    env.db.commit()
    po_receipt_sync.sync_po(env.db, po.id, 1)
    assert received(env, d1) == D("60")
    assert int(deltas(env, po)[0].state) == 2


def test_so_nhan_se_am_phieu_van_xac_nhan_co_dong_cho(env):
    receipt(env, 100, 1000)
    po, item, (d1,) = make_po(env)
    doc = _purchase(env, po, d1, 10, reason="XUAT_TRA", doc_type=2)
    assert post(env, doc).posted
    assert received(env, d1) == D("0")
    (row,) = deltas(env, po)
    assert row.error.startswith("Phiếu kho trừ 10 nhưng số nhận trên đơn chỉ còn 0: Thu mua kiểm lại")


def test_luat_26_khong_canh_bao_khi_cung_kho_tong(env):
    for warehouse in (env.kho, env.kho_2):
        warehouse.parent_id = env.kho_tong.id
    env.db.commit()
    po, item, (d1,) = make_po(env, warehouse="BS")
    result = post(env, _purchase(env, po, d1, 10), ack=False)
    assert 26 not in {w.rule for w in result.warnings}


def test_don_da_huy_ghi_thang_kem_canh_bao(env):
    po, item, (d1,) = make_po(env, status="cancelled")
    doc = _purchase(env, po, d1, 5)
    result = post(env, doc, ack=False)
    assert any("đã hủy" in w.message for w in result.warnings)
    assert post(env, doc).posted
    assert received(env, d1) == D("5")


def test_phieu_ma_3_khong_dung_dmh(env):
    from app.core.stock_codes import PoSyncMode

    po, item, (d1,) = make_po(env)
    doc = _purchase(env, po, d1, 5)
    doc.po_sync_mode = int(PoSyncMode.FROM_PO)
    env.db.commit()
    assert post(env, doc).posted
    assert received(env, d1) == D("0")


def test_loi_khoa_1213_1205_duoc_thu_lai():
    from sqlalchemy.exc import OperationalError

    from app.modules.stock.po_receipt_sync import is_lock_error

    assert is_lock_error(OperationalError("x", {}, Exception(1213, "Deadlock found")))
    assert is_lock_error(OperationalError("x", {}, Exception(1205, "Lock wait timeout")))
    assert not is_lock_error(OperationalError("x", {}, Exception(1054, "Unknown column")))


def test_xem_truoc_khong_canh_bao_thieu_gia_cho_dong_tro_lan_giao(env):
    from app.modules.stock import posting_service
    from app.modules.stock.model import StockDocLine

    po, item, (d1,) = make_po(env, price=2500)
    doc = _purchase(env, po, d1, 10)
    result = posting_service.preview_stock_doc(env.db, doc, 102)
    assert not any("chưa có giá" in w.message for w in result.warnings)
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    env.db.refresh(line)
    assert line.unit_cost is None                                        # xem trước không ghi giá vào phiếu nháp

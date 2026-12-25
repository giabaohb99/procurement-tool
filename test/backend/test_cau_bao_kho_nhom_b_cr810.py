"""bao-CR-810 soát câu báo Kho nhóm B (A1 chốt 25/12): dòng chờ giữa ĐMH và sổ kho nói rõ ai làm gì. Câu *Kho đã tắt sổ* cũ
gộp ba ca, nay tách: không tìm thấy kho, kho tổng, kho tắt sổ."""
from decimal import Decimal

import pytest

from nhan_hang_factory import build_stock_env, deltas, make_po


@pytest.fixture
def env(db):
    return build_stock_env(db)


@pytest.mark.parametrize("case, start, tail", [
    ("missing", "Không tìm thấy kho KHONGCO của lần giao: Thu mua sửa kho của lần giao trên đơn", "bấm Bỏ qua ở dòng chờ này"),
    ("group", "Kho ", "là kho nhóm, không ghi sổ thẳng vào được: Thu mua chọn một kho vật lý hoặc một ngăn"),
    ("off", "Kho ", "đã tắt sổ kho: người quản lý kho bật lại sổ ở màn Kho rồi bấm Thử ghi lại sổ kho"),
])
def test_kho_cua_lan_giao_khong_ghi_so_duoc_tach_ba_ca(env, case, start, tail):
    """Phần chênh bắt ở kho HL đang bật sổ; trước lúc đồng bộ kho của dòng chờ đổi thành mã không có / kho tổng, hoặc HL tắt sổ."""
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.model import PoReceiptDelta
    from test_dong_bo_dmh_sang_kho_cr810 import _change, _sync

    po, item, (d1,) = make_po(env, qty=10, deliveries=((10, 0, None),))
    _change(env, po, d1, 10)
    if case == "off":
        env.db.query(Warehouse).filter(Warehouse.code == "HL").update({Warehouse.uses_stock_ledger: False})
    else:
        code = "KHONGCO" if case == "missing" else "TONG"
        env.db.query(PoReceiptDelta).filter(PoReceiptDelta.po_id == po.id).update({PoReceiptDelta.warehouse_code: code})
    env.db.commit()
    errors = _sync(env, po)
    (row,) = deltas(env, po)
    assert errors and row.error == errors[0]
    assert row.error.startswith(start) and tail in row.error and "Kho đã tắt sổ" not in row.error


def test_cau_bao_lech_don_vi_va_so_nhan_khong_du_noi_ai_lam_gi():
    from app.modules.stock.po_receipt_sync import UNIT_ERROR_PREFIX, short_received_message, unit_mismatch_message

    text = unit_mismatch_message("Thùng", "Cái")
    assert text.startswith(UNIT_ERROR_PREFIX)                                 # dòng lệch đơn vị vẫn nhận ra bằng tiền tố
    assert "Thu mua sửa số nhận trên đơn cho đúng" in text and "Bấm Thử ghi lại sổ kho không giải quyết được" in text
    text = short_received_message(Decimal("0"), Decimal("10"))
    assert text.startswith("Phiếu kho trừ 10 nhưng số nhận trên đơn chỉ còn 0") and "bấm Bỏ qua" in text


def test_ma_chua_co_don_vi_va_don_vi_dmh_khong_co_trong_danh_muc_co_viec_phai_lam(env):
    """Nhóm B mục 5: đường đồng bộ theo ĐMH có đuôi RETRY_SYNC (không ghi lại lần nhận) và lời nhờ thêm đơn vị vào danh mục."""
    from app.modules.stock.unit_suggest import RETRY_SYNC

    env.nhan.unit = ""
    env.db.commit()
    from test_dong_bo_dmh_sang_kho_cr810 import _change, _sync

    po, item, (d1,) = make_po(env, product=env.nhan, unit="Lốc", qty=10, deliveries=((10, 0, None),))
    _change(env, po, d1, 10)
    errors = _sync(env, po)
    assert errors and "không có trong danh mục đơn vị" in errors[0]
    assert "nhờ người quản lý danh mục Đơn vị tính thêm" in errors[0] and errors[0].endswith(RETRY_SYNC)

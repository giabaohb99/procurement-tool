"""bao-CR-810 soát câu báo Kho nhóm A (A1 chốt 25/12): câu báo không bảo người dùng làm việc dễ cộng số nhận hai lần, và chỉ
đúng chỗ làm được. Mục 1 (thiếu quy cách) và mục 3 (Kho đã bật sổ) kiểm ở test_nhan_hang_ghi_lan_nhan_cr810 /
test_nhan_hang_lan_giao_cr810."""
import pytest
from fastapi import HTTPException

from kho_factory import build_stock_env, receipt


@pytest.fixture
def env(db):
    return build_stock_env(db)


def test_phieu_theo_dmh_khong_sao_chep_cau_bao_chi_sua_so_nhan(env):
    """Mục 4: phiếu của màn thủ kho / máy sinh theo ĐMH không sao chép; câu báo chỉ Sửa số nhận, không bảo ghi lần nhận mới."""
    from app.core.stock_codes import PoSyncMode, StockSourceType
    from app.modules.stock import doc_service

    doc = receipt(env, 5, 1000, reason="NHAP_MUA", source_code="DMH-MAU")
    doc.source_type, doc.po_sync_mode = int(StockSourceType.PURCHASE_ORDER), int(PoSyncMode.RECEIVING)
    env.db.commit()
    with pytest.raises(HTTPException) as err:
        doc_service.copy_doc(env.db, doc, 1)
    assert err.value.status_code == 400
    assert "bấm Sửa số nhận ở màn Nhận hàng" in err.value.detail and "chỉ ghi lần nhận mới khi hàng thật sự về thêm" in err.value.detail


def test_sua_so_nhan_phieu_khong_tro_lan_giao_cau_bao_huy_roi_ghi_moi(env):
    """Mục 2: phiếu không trỏ cùng một lần giao thì Sửa số nhận không làm được; câu báo không còn bảo sửa ở màn phiếu kho (màn đó
    không đổi được số của phiếu đã xác nhận) mà bảo hủy phiếu rồi ghi lần nhận mới."""
    from app.core.stock_codes import PoSyncMode, StockSourceType
    from app.modules.goods_receipt import receiving_service

    doc = receipt(env, 5, 1000, reason="NHAP_MUA", source_code="DMH-MAU")
    doc.source_type, doc.po_sync_mode = int(StockSourceType.PURCHASE_ORDER), int(PoSyncMode.RECEIVING)
    env.db.commit()
    with pytest.raises(HTTPException) as err:
        receiving_service.correct_receipt(env.db, None, doc.id, "4", "đếm lại")
    assert err.value.status_code == 400
    assert "hủy phiếu ở màn Phiếu kho rồi ghi lần nhận mới" in err.value.detail and "sửa ở màn phiếu kho" not in err.value.detail

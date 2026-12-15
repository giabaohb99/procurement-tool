"""Bộ dựng SONG SINH của bài kiểm P8 (duoc-CR-825, phase 03 mục 1): dựng lại định mức chung từ định mức bao bì cũ.

`rebuild_shared_from_legacy(db)` XÓA rồi DỰNG LẠI toàn bộ `tab_bom` / `tab_bom_line` từ `tab_packaging_bom` đang có trong phiên: mỗi mã cũ một
bản nội bộ hiệu lực, mặc định, nơi làm trống, cùng `carton_qty`; mỗi thành phần một dòng (`qty = 1`; vai 1 đến 3 theo đầu ra, vai 4, 5 theo
thùng; bên mình lo). Tạo `tab_product` cho MỌI mã (mã được làm ra và mã thành phần) và đặt đơn vị tồn `Cái` cho mã được làm ra. Ghi thẳng ORM.
Cố ý GIỐNG bảng cũ: ca khác nghĩa nằm ở `test_gia_nvl_doc_dinh_muc_chung_cr825*.py`.

Fixture `bom_source` (tự áp, tham số `cu` / `chung` cho các tệp trong `PARAMETRIZED_MODULES`): `chung` thay `_read_setting` của công tắc bằng hàm
"dựng lại bảng chung rồi trả True". Công tắc đọc một lần mỗi lượt gọi HTTP nên mỗi lượt gọi dựng lại đúng một lần; gọi thẳng dịch vụ thì
dựng lại mỗi lần đọc (dữ liệu bài nhỏ). Không `after_flush` (thêm đối tượng trong `after_flush` kéo sự kiện lại, sửa / xóa không đồng bộ).
"""
import pytest

from app.core.bom_codes import BomPurpose, BomStatus
from app.modules.bom.model import Bom, BomLine
from app.modules.catalog.model import Unit
from app.modules.packaging_cost.model import PackagingBom
from app.modules.product.model import Product
from lich_lam_viec_factory import count_queries

PARAMETRIZED_MODULES = {
    "test_tac_dong_gia_bao_bi_cr784", "test_phan_trang_tac_dong_gia_bao_bi_cr784", "test_loc_nang_cao_tac_dong_cr784",
    "test_the_tang_nhieu_nhat_bao_bi_cr784", "test_tong_hop_theo_san_pham_cr784", "test_gia_5_lan_gan_nhat_cr784",
    "test_lich_su_mua_bao_bi_cr784", "test_lich_su_theo_san_pham_cr784", "test_lich_su_bieu_do_theo_thanh_phan_cr784",
    "test_bang_gia_tim_moi_ma_cr791", "test_quyen_rieng_gia_nguyen_lieu_cr800", "test_cong_cu_gia_bao_bi_cr784",
    "test_tach_quyen_gia_nvl_cr792",
}
PER_CARTON_ROLES = (4, 5)


def _unit(db) -> Unit:
    unit = db.query(Unit).filter(Unit.name == "Cái").first()
    if unit is None:
        unit = Unit(code="CAI", name="Cái", is_active=True, category=1)
        db.add(unit)
        db.flush()
    return unit


def _ensure_product(db, code: str, **over) -> Product:
    row = db.query(Product).filter(Product.code == code).first()
    if row is None:
        row = Product(code=code, name=over.pop("name", "") or code, **over)
        db.add(row)
        db.flush()
        return row
    for key, value in over.items():
        setattr(row, key, value)
    return row


def rebuild_shared_from_legacy(db) -> None:
    """Xóa và dựng lại bảng định mức chung theo bảng cũ (xem đầu tệp). Commit khi xong."""
    count_queries.suspended = True
    try:
        db.commit()
        db.query(BomLine).delete()
        db.query(Bom).delete()
        unit = _unit(db)
        for legacy in db.query(PackagingBom).order_by(PackagingBom.id).all():
            maker = _ensure_product(db, legacy.fg_code, name=legacy.fg_name or legacy.fg_code, legal_name=legacy.legal_name or "",
                                    stock_unit_id=unit.id)
            bom = Bom(code=f"BOM-{legacy.id}", product_id=maker.id, product_code=maker.code, version_no=1,
                      status=int(BomStatus.ACTIVE), is_default=True, purpose=int(BomPurpose.INTERNAL),
                      carton_qty=legacy.carton_qty or 0, box_qty=0, base_qty=1, base_unit_id=unit.id, created_by=1, updated_by=1)
            db.add(bom)
            db.flush()
            for no, part in enumerate(sorted(legacy.parts, key=lambda p: p.part_type), start=1):
                comp = _ensure_product(db, part.part_code)
                db.add(BomLine(bom_id=bom.id, line_no=no, line_role=int(part.part_type), component_id=comp.id,
                               component_code=comp.code, qty=1, qty_basis=2 if int(part.part_type) in PER_CARTON_ROLES else 1,
                               supplied_by=1, created_by=1, updated_by=1))
        db.commit()
    finally:
        count_queries.suspended = False


def parametrize_bom_source(metafunc) -> None:
    """Gọi từ `conftest.pytest_generate_tests`: tệp trong `PARAMETRIZED_MODULES` chạy hai lần (`cu`, `chung`)."""
    if metafunc.module.__name__ in PARAMETRIZED_MODULES and "bom_source" in metafunc.fixturenames:
        metafunc.parametrize("bom_source", ["cu", "chung"], indirect=True)


@pytest.fixture(autouse=True)
def bom_source(request, monkeypatch):
    """`cu` (mặc định): công tắc tắt. `chung`: công tắc bật trên bộ song sinh. Biến môi trường `BOM_SOURCE_FORCE=chung` ép cho mọi tệp."""
    import os

    mode = getattr(request, "param", None) or os.environ.get("BOM_SOURCE_FORCE", "cu")
    if mode == "chung":
        db = request.getfixturevalue("db")
        from app.modules.packaging_cost import bom_source_switch

        def _mirror_then_true() -> bool:
            rebuild_shared_from_legacy(db)
            return True

        monkeypatch.setattr(bom_source_switch, "_read_setting", _mirror_then_true)
    return mode

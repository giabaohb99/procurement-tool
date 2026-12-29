"""Đồng bộ cặp `legal_name_id` <-> `legal_name` của mã (duoc-CR-812, tệp 01 mục 4.1; plan P3 phase-01 mục 3.4, quyết 4).

Tách khỏi `sync_rules.py` (đã 300 dòng); `sync_rules` chỉ gọi hai hàm dưới. Luật (KHÁC hai cặp đơn vị, phân loại của P1):

| Trường hợp | Kết quả |
|---|---|
| `legal_name_id` mới hoặc đổi sang id khác NULL | id phải có thật (400), `legal_name` = tên trong danh mục |
| `legal_name_id` về NULL | GIỮ chữ `legal_name` cũ (chữ này Thu mua đang hiển thị ở hàng trăm mã) |
| chỉ chữ đổi, mã đang có id | chữ chép lại theo tên của id (id thắng, KHÔNG 400); ghi dấu vào `session.info` để lô Excel báo cảnh báo |
| chỉ chữ đổi, mã không có id | giữ chữ, KHÔNG tự tra id |
| `legal_name_id` có giá trị mới | bảng nối `tab_legal_name_product` có luôn dòng của id đó (duoc-CR-919) |
| `LegalName.name` đổi trong phiên | lan xuống `legal_name` của mọi mã đang trỏ id đó |

`legal_name_id` là pháp lý CHÍNH của mã (chữ của nó Thu mua đang hiển thị); mọi pháp lý của mã nằm ở `LegalNameProduct`.

Cài ở bộ `before_flush` của P1 nên đúng với mọi đường ghi mã. Lỗi nghiệp vụ ném `HTTPException(400)`.
"""
from fastapi import HTTPException
from sqlalchemy import inspect

from app.modules.legal_name.model import LegalName, LegalNameProduct

#  `session.info[...]`: mã (code) bị chép lại chữ tên pháp lý trong phiên; nơi nhập Excel đọc để ghi cảnh báo vào nhật ký lô.
TEXT_OVERRIDDEN_INFO_KEY = "product_legal_text_overridden"


def _history(obj, name: str):
    return inspect(obj).attrs[name].history


def _changed(obj, name: str) -> bool:
    return _history(obj, name).has_changes()


def sync_product_legal_name(session, prod, is_new: bool) -> None:
    """Áp luật bảng trên cho một mã mới / đã sửa. Gọi trong `no_autoflush` của bộ đồng bộ."""
    if is_new:
        if prod.legal_name_id is None:
            return
        id_changed, text_changed = True, False
    else:
        id_changed, text_changed = _changed(prod, "legal_name_id"), _changed(prod, "legal_name")
        if not (id_changed or text_changed):
            return
    if prod.legal_name_id is None:
        return                      # id về trống, hoặc chỉ chữ đổi mà không có id: giữ chữ người gọi đặt
    name_row = session.get(LegalName, prod.legal_name_id)
    if name_row is None:
        raise HTTPException(400, f"Không có tên pháp lý với id {prod.legal_name_id}")
    if id_changed:
        _ensure_link(session, prod, is_new)
    if not id_changed and (prod.legal_name or "") != name_row.name:
        session.info.setdefault(TEXT_OVERRIDDEN_INFO_KEY, []).append(prod.code)
    if (prod.legal_name or "") != name_row.name:
        prod.legal_name = name_row.name


def _ensure_link(session, prod, is_new: bool) -> None:
    """Pháp lý chính luôn có dòng ở bảng nối, dù cột được ghi bằng đường nào."""
    for obj in session.new:
        if isinstance(obj, LegalNameProduct) and obj.legal_name_id == prod.legal_name_id and (
                obj.product is prod or (prod.id is not None and obj.product_id == prod.id)):
            return
    if not is_new and session.query(LegalNameProduct.id).filter(
            LegalNameProduct.product_id == prod.id, LegalNameProduct.legal_name_id == prod.legal_name_id).first():
        return
    session.add(LegalNameProduct(product=prod, legal_name_id=prod.legal_name_id,
                                 created_by=prod.updated_by or 0, updated_by=prod.updated_by or 0))


def propagate_legal_name_rename(session, names: list) -> int:
    """Đổi `LegalName.name` thì chép tên mới xuống chữ của mọi mã đang trỏ id đó. Trả số mã đã đổi chữ."""
    from app.modules.product.model import Product

    changed = 0
    for obj in names:
        if obj.id is None or not _changed(obj, "name"):
            continue
        for prod in session.query(Product).filter(Product.legal_name_id == obj.id).all():
            if (prod.legal_name or "") != obj.name:
                prod.legal_name = obj.name
                changed += 1
    return changed

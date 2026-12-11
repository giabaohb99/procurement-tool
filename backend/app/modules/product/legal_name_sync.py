"""Đồng bộ cặp `legal_name_id` <-> `legal_name` của mã (duoc-CR-812, tệp 01 mục 4.1; plan P3 phase-01 mục 3.4, quyết 4).

Tách khỏi `sync_rules.py` (đã 300 dòng); `sync_rules` chỉ gọi hai hàm dưới. Luật (KHÁC hai cặp đơn vị, phân loại của P1):

| Trường hợp | Kết quả |
|---|---|
| `legal_name_id` mới hoặc đổi sang id khác NULL | id phải có thật (400), `legal_name` = tên trong danh mục |
| `legal_name_id` về NULL | GIỮ chữ `legal_name` cũ (chữ này Thu mua đang hiển thị ở hàng trăm mã) |
| chỉ chữ đổi, mã đang có id | chữ chép lại theo tên của id (id thắng, KHÔNG 400); ghi dấu vào `session.info` để lô Excel báo cảnh báo |
| chỉ chữ đổi, mã không có id | giữ chữ, KHÔNG tự tra id |
| `LegalName.name` đổi trong phiên | lan xuống `legal_name` của mọi mã đang trỏ id đó |

Cài ở bộ `before_flush` của P1 nên đúng với mọi đường ghi mã. Lỗi nghiệp vụ ném `HTTPException(400)`.
"""
from fastapi import HTTPException
from sqlalchemy import inspect

from app.modules.legal_name.model import LegalName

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
    if not id_changed and (prod.legal_name or "") != name_row.name:
        session.info.setdefault(TEXT_OVERRIDDEN_INFO_KEY, []).append(prod.code)
    if (prod.legal_name or "") != name_row.name:
        prod.legal_name = name_row.name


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

"""Mã vạch của mã hàng (duoc-CR-889): chuẩn hóa, chặn trùng, tìm mã theo chuỗi vừa quét.

Tem công ty tự in mang chính MÃ HÀNG (`code`), cột `barcode` chỉ giữ mã in sẵn trên hàng của nhà sản xuất. Kho dùng lại
`find_scanned_product` khi cần quét ra mã hàng.
"""
import re

from fastapi import HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Query, Session

from .model import Product

_WHITESPACE_RE = re.compile(r"\s+")
_UPC_A_LENGTH = 12


def normalize_barcode(text: str | None) -> str | None:
    """Bỏ mọi khoảng trắng (mã EAN hay được chép kèm dấu cách). Rỗng thành None để không vướng ràng buộc duy nhất."""
    return _WHITESPACE_RE.sub("", text or "") or None


def sync_product_barcode(session: Session, product: Product) -> None:
    """Chạy trước khi ghi, cho MỌI đường ghi (biểu mẫu, nhập Excel): một mã vạch chỉ ra một mã hàng."""
    product.barcode = normalize_barcode(product.barcode)
    if product.barcode is None:
        return
    query = session.query(Product).filter(or_(Product.barcode == product.barcode, Product.code == product.barcode))
    if product.id is not None:
        query = query.filter(Product.id != product.id)
    with session.no_autoflush:
        owner = query.first()
    if owner is not None:
        raise HTTPException(400, f"Mã vạch {product.barcode} đã gắn cho mã {owner.code}: {owner.name}")


def find_scanned_product(base_query: Query, value: str) -> tuple[Product, str] | None:
    """`base_query` đã lọc phạm vi. Mã hàng thắng mã vạch. Mã hàng cũ có dấu cách ở giữa nên so cả chuỗi nguyên lẫn chuỗi đã bỏ cách."""
    raw = value.strip()
    compact = normalize_barcode(raw)
    if compact is None:
        return None
    by_code = base_query.filter(Product.code.in_({raw, compact})).first()
    if by_code is not None:
        return by_code, "code"
    #  Mã UPC-A 12 số có máy quét trả 13 số (thêm 0 đứng đầu), có máy trả đủ 12: coi như một.
    same = {compact}
    if compact.isdigit() and len(compact) == _UPC_A_LENGTH:
        same.add(f"0{compact}")
    elif compact.isdigit() and len(compact) == _UPC_A_LENGTH + 1 and compact[0] == "0":
        same.add(compact[1:])
    by_barcode = base_query.filter(Product.barcode.in_(same)).first()
    return (by_barcode, "barcode") if by_barcode is not None else None

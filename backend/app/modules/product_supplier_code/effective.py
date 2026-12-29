"""Cho một cặp mã có hiệu lực ngay lúc lưu, không qua duyệt (duoc-CR-922).

Thêm mới, mở lại và sửa ô then chốt của cặp đang hiệu lực đều đi qua đây. Vẫn giữ luật đổi ngược không mơ hồ: mã bên họ (cùng nhà
cung cấp, cùng tình trạng) đang hiệu lực cho một mã KHÁC thì 400 nêu mã đó. Hai người lưu cùng lúc thì khóa duy nhất
`uq_tab_psc_resolve` chặn người sau. Cặp chờ duyệt có từ trước vẫn duyệt bằng `approve_service`.
"""
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import supplier_code_codes as sc
from app.core.row_locking import lock_rows
from app.modules.product.model import Product

from .model import ProductSupplierCode as Pair
from .normalize import normalize_item_code


def _check_code_is_free(db: Session, pair: Pair) -> None:
    key = normalize_item_code(pair.supplier_item_code)
    if not key:
        return                                          # cặp cũ trống mã không dùng để đổi ngược, không đụng ai
    conds = [Pair.supplier_id == pair.supplier_id, Pair.stock_condition == pair.stock_condition,
             Pair.status == sc.SupplierCodeStatus.APPROVED, Pair.product_id != pair.product_id]
    if db.get_bind().dialect.name == "mysql":
        conds.append(Pair.supplier_item_code == pair.supplier_item_code)      # collation đã ghim gộp hoa thường, dấu
    holder = next((r for r in lock_rows(db, Pair, *conds) if normalize_item_code(r.supplier_item_code) == key), None)
    if holder is not None:
        code = db.execute(select(Product.code).where(Product.id == holder.product_id)).scalar() or holder.product_id
        raise HTTPException(400, f"Mã bên họ {pair.supplier_item_code} đang dùng cho mã {code}, ngưng cặp đó trước")


def make_effective(db: Session, pair: Pair, user_id: int) -> None:
    """Đưa cặp về hiệu lực, ghi lúc và người lưu. Gọi trong giao dịch ghi, TRƯỚC khi đẩy thay đổi xuống."""
    with db.no_autoflush:
        _check_code_is_free(db, pair)
    pair.status, pair.approved_at, pair.approved_by = int(sc.SupplierCodeStatus.APPROVED), datetime.now(), user_id

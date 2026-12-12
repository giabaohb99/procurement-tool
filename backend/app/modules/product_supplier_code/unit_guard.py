"""Chặn đổi đơn vị tồn của mã còn cặp mã nhà cung cấp chưa ngưng (duoc-CR-815, plan quyết 13).

Hệ số của cặp tính theo đơn vị tồn của mã: đổi đơn vị là đổi lượng Kho nhận. `product/sync_rules._check_unit_change_allowed` gọi
`count_open_pairs` (nhập muộn trong thân hàm) sau kiểm tồn kho, và chỉ khi đơn vị đổi thật (hàm đó thoát sớm khi đơn vị cũ trống
hay không đổi).
"""
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.core import supplier_code_codes as sc

from .model import ProductSupplierCode


def count_open_pairs(session: Session, product_id: int) -> int:
    """Số cặp chưa ngưng (chờ duyệt, đã duyệt) của mã.

    Đọc KHÓA CHIA SẺ (`FOR SHARE`): đọc thường dưới REPEATABLE-READ của MySQL thấy ảnh chụp cũ, nên người khác vừa thêm cặp rồi commit
    thì lượt đổi đơn vị vẫn "không thấy cặp" và lọt (rà mã N2). Khóa chia sẻ đọc bản mới nhất và chặn phiên thêm cặp (khóa chia sẻ
    của nó trên dòng mã) đi trước lượt UPDATE này. Khóa chết / hết chờ khóa thành 409, không để bay lên 500.
    """
    try:
        rows = session.execute(select(ProductSupplierCode.id).where(
            ProductSupplierCode.product_id == product_id, ProductSupplierCode.status.in_(sc.NOT_STOPPED)).with_for_update(read=True)).all()
    except OperationalError as exc:
        code = exc.orig.args[0] if getattr(exc, "orig", None) is not None and getattr(exc.orig, "args", None) else None
        if code in (1213, 1205):
            raise HTTPException(409, "Hệ thống đang bận ghi dữ liệu khác, thử lại sau ít giây") from None
        raise
    return len(rows)

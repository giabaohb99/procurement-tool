"""Chọn khóa quyền ĐỌC để gộp phạm vi dữ liệu của cặp mã nhà cung cấp (duoc-CR-815, plan quyết 20, rà N5).

Đường đọc gác `require_any(("bom", "read"), ("supplier", "read"))` nên người gọi có ÍT NHẤT MỘT trong hai khóa. `apply_scope` /
`get_scoped` tính phạm vi theo grant của ĐÚNG khóa được hỏi: hỏi `supplier` với người chỉ có `bom.read` ra `false()` (danh sách
rỗng). Hàm này trả khóa người đó thật sự giữ; cả hai khóa đều khai `PUBLIC` nên kết quả bằng HỢP của hai khóa.
Lời gọi `apply_scope` / `get_scoped` nằm trong từng tệp controller (bài BB-4 đếm chuỗi theo từng tệp), không để ở đây.
"""
from sqlalchemy.orm import Session

from app.core.auth import user_has_permission


def pick_read_entity(db: Session, user) -> str:
    """`"supplier"` nếu có `supplier.read`, không thì `"bom"` (cổng `require_any` bảo đảm có một trong hai)."""
    return "supplier" if user_has_permission(db, user, "supplier", "read") else "bom"


def pick_export_entity(db: Session, user) -> str:
    """Như `pick_read_entity` nhưng cho hành động xuất: `"supplier"` nếu có `supplier.export`, không thì `"bom"` (duoc-CR-824)."""
    return "supplier" if user_has_permission(db, user, "supplier", "export") else "bom"

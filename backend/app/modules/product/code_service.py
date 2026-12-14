"""Đổi mã sản phẩm sau khi tạo (kế hoạch 261207).

`product_code` là hạt nối các bảng chứng từ bằng CHUỖI, không FK (tài liệu mô hình dữ liệu sản phẩm §2 và §11). Tài liệu đó
cấm đổi mã đã phát sinh chứng từ vì đổi là mất dấu vết. Ngày 08/12/2026 người chủ chốt khác: **Quản trị hệ thống được đổi mã
kể cả mã đã có dữ liệu**. Để không mất dấu vết, đổi mã là đổi ĐỒNG LOẠT trong một giao dịch: mọi cột đang nối về mã (dò theo
metadata, cộng các cột mang tên khác liệt kê ở `EXTRA_LINKS`) đều chuyển sang mã mới. Người khác không đổi được.

Mã mới phải chưa có ở `tab_product` VÀ chưa có dòng nào ở các bảng nối (dữ liệu sót của mã đã xóa) — không thì đổi là trộn dữ
liệu hai mặt hàng.
"""
from fastapi import HTTPException
from sqlalchemy import func, literal, select, update
from sqlalchemy.orm import Session

from .model import Product

#  Tên cột mà các bảng dùng để nối về mã hàng. Dò theo metadata nên bảng mới thêm sau cũng tự được kéo theo.
LINK_COLUMNS = ("product_code", "system_product_code")
#  Cột nối về mã hàng nhưng mang tên khác. Bảng mới có cột kiểu này thì khai thêm ở đây (bài kiểm canh soi tên cột).
EXTRA_LINKS = (
    ("tab_product", "hh_code"),                         # vật tư bao bì trỏ về mã thành phẩm
    ("tab_outsource_order_material", "material_code"),  # vật tư của lệnh gia công
    ("tab_production_material_request", "material_code"),
    ("tab_survey", "item_code"),                        # mã VTBB / vật liệu nội bộ trên phiếu khảo sát cũ
    ("tab_item_code_request", "misa_code"),             # phiếu khai mã mới đã kích hoạt ra mã này
    ("tab_item_code_request", "hh_code"),
    ("tab_finished_bom", "fg_code"),                    # định mức thành phẩm (261207, 08/12/2026)
    ("tab_finished_bom_line", "material_code"),
)
#  Tên dễ đọc cho câu báo; bảng không có ở đây thì hiện tên bảng.
TABLE_LABELS = {
    "tab_purchase_request_item": "dòng YCMH",
    "tab_po_item": "dòng ĐMH",
    "tab_goods_receipt": "nhận hàng",
    "tab_inventory": "tồn kho",
    "tab_inventory_move": "luân chuyển kho",
    "tab_purchase_history": "lịch sử mua hàng",
    "tab_survey_request_option": "phương án khảo sát",
    "tab_survey": "phiếu khảo sát",
    "tab_product_price_ledger": "sổ giá",
    "tab_product_price_quote": "báo giá NCC",
    "tab_product_fixed_price": "đơn giá mua cố định",
    "tab_supplier_item_map": "mã NCC gia công",
    "tab_outsource_order": "lệnh gia công",
    "tab_outsource_order_material": "vật tư lệnh gia công",
    "tab_production_order_line": "dòng đơn sản xuất",
    "tab_production_material_request": "vật tư đơn sản xuất",
    "tab_finished_bom": "định mức thành phẩm",
    "tab_finished_bom_line": "dòng định mức thành phẩm",
    "tab_qc_request": "kiểm tra chất lượng",
    "tab_sales_order_line": "dòng đơn bán",
    "tab_stock_doc_line": "dòng phiếu kho",
    "tab_item_code_request": "phiếu khai mã mới",
    "tab_product": "vật tư liên kết (ô Mã HH)",
}

ADMIN_ONLY_MESSAGE = "Chỉ Quản trị hệ thống sửa được mã sản phẩm"


def iter_link_columns():
    """Mọi cột (bảng, cột) đang nối về mã hàng bằng chuỗi."""
    from app.core.base_model import Base

    for table in Base.metadata.sorted_tables:
        for col in LINK_COLUMNS:
            if col in table.c:
                yield table, table.c[col]
    for table_name, col in EXTRA_LINKS:
        table = Base.metadata.tables.get(table_name)
        if table is not None and col in table.c:
            yield table, table.c[col]


def count_code_usages(db: Session, code: str) -> list[dict]:
    """Số dòng đang trỏ tới mã này theo từng nơi (tên dễ đọc, gộp các cột cùng bảng). Rỗng = mã chưa phát sinh dữ liệu."""
    counts: dict[str, int] = {}
    for table, col in iter_link_columns():
        n = db.execute(select(func.count()).select_from(table).where(col == code)).scalar() or 0
        if n:
            label = TABLE_LABELS.get(table.name, table.name)
            counts[label] = counts.get(label, 0) + int(n)
    return [{"label": k, "count": v} for k, v in counts.items()]


def has_code_data(db: Session, code: str) -> bool:
    """Có dòng nào ở các bảng nối đang mang mã này không (dừng ở dòng đầu tiên tìm thấy)."""
    return any(db.execute(select(literal(1)).select_from(t).where(c == code).limit(1)).first()
               for t, c in iter_link_columns())


def is_code_taken(db: Session, code: str, exclude_id: int = 0) -> bool:
    """Mã đã có ở mã hàng khác chưa. So không phân biệt hoa thường, cùng cách MySQL so cột `code`."""
    q = db.query(Product.id).filter(func.lower(Product.code) == code.strip().lower())
    if exclude_id:
        q = q.filter(Product.id != exclude_id)
    return q.first() is not None


def get_code_edit_state(db: Session, product: Product, user_id: int) -> dict:
    """Người này sửa được mã không; với quản trị kèm `usages` (mã đang có ở đâu, bao nhiêu dòng) để giao diện bắt xác nhận."""
    from app.core.privilege_escalation import is_system_admin

    if not is_system_admin(db, user_id):
        return {"allowed": False, "reason": ADMIN_ONLY_MESSAGE, "usages": []}
    return {"allowed": True, "reason": "", "usages": count_code_usages(db, product.code)}


def rename_code(db: Session, product: Product, new_code: str, code_type_id: int, user_id: int) -> tuple[str, int]:
    """Đổi mã đồng loạt (chưa commit). Trả (mã cũ, số dòng ở bảng khác đã đổi theo) để ghi nhật ký.

    403 nếu không phải quản trị; 400 nếu mã mới trùng mã hàng khác, còn dữ liệu sót, hoặc sai tiền tố loại mã.
    """
    from app.core.privilege_escalation import is_system_admin
    from app.modules.item_master.service import check_code_matches_type

    new_code = (new_code or "").strip()
    old_code = product.code
    if not new_code:
        raise HTTPException(400, "Nhập mã sản phẩm")
    if not is_system_admin(db, user_id):
        raise HTTPException(403, ADMIN_ONLY_MESSAGE)
    if is_code_taken(db, new_code, product.id):
        raise HTTPException(400, f"Mã {new_code} đã có ở mã hàng khác")
    if has_code_data(db, new_code):
        raise HTTPException(400, f"Mã {new_code} còn dữ liệu cũ ở chứng từ (của một mã đã xóa), không dùng lại được")
    check_code_matches_type(db, new_code, code_type_id, creating=False)
    moved = 0
    for table, col in iter_link_columns():
        result = db.execute(update(table).where(col == old_code).values({col.name: new_code}))
        moved += result.rowcount or 0
    product.code = new_code
    return old_code, moved

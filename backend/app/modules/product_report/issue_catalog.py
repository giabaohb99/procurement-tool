"""Danh sách điều thiếu của hai báo cáo B09 *Mã chưa đủ điều kiện lên đơn* và B16 *Dữ liệu chưa sạch* (duoc-CR-915).

Mỗi điều khai: khóa gửi trên đường API, nhãn, bộ phận cần xử lý và quyền ĐỌC thêm. Người thiếu quyền thì điều đó không được tính, không
trả số đếm, không nằm trong `issues` của dòng, và lọc theo nó là 403: biết "mã này có dòng chưa có mã" đã là biết một phần định mức.
Riêng *Chưa có định mức* và *Chưa gắn tên pháp lý* chỉ cần `product.read`, đúng như danh sách mã đang làm (`product/list_include.py`).
"""
from dataclasses import dataclass

from fastapi import HTTPException

DATA_TEAM = "Quản lý dữ liệu"
LEGAL_TEAM = "Pháp lý"
DESIGN_TEAM = "Thiết kế"


@dataclass(frozen=True)
class Issue:
    key: str
    label: str
    department: str
    entity: str | None = None      # quyền `read` cần thêm ngoài `product.read`; `bom_content` là đủ mọi loại nội dung định mức


READINESS_ISSUES = (
    Issue("no_bom", "Chưa có định mức", DATA_TEAM),
    Issue("unnamed_lines", "Định mức có dòng chưa có mã", DATA_TEAM, "bom_content"),
    Issue("missing_density", "Dòng thể tích thiếu tỷ trọng", DATA_TEAM, "bom_content"),
    Issue("pinned_retired", "Ghim bản định mức đã hết hiệu lực", DATA_TEAM, "bom_content"),
    Issue("no_legal_name", "Chưa gắn tên pháp lý", LEGAL_TEAM),
    Issue("no_legal_record", "Chưa có hồ sơ pháp lý áp dụng", LEGAL_TEAM, "legal_name"),
    Issue("bad_document", "Giấy tờ hết hạn hoặc thiếu", LEGAL_TEAM, "legal_name"),
    Issue("design_pending", "Thiết kế chưa duyệt hoặc cần in lại", DESIGN_TEAM),
    Issue("suspended", "Đang tạm ngưng", DATA_TEAM),
    Issue("no_stock_unit", "Chưa có đơn vị tồn", DATA_TEAM),
)

CLEANUP_ISSUES = (
    Issue("no_role", "Chưa có loại mã", DATA_TEAM),
    Issue("no_group", "Chưa có phân loại hàng", DATA_TEAM),
    Issue("no_stock_unit", "Chưa có đơn vị tồn", DATA_TEAM),
    Issue("unit_no_category", "Đơn vị chưa có nhóm", DATA_TEAM),
    Issue("no_attributes", "Chưa điền thuộc tính nào", DATA_TEAM),
    Issue("neck_mismatch", "Chai và nắp lệch cổ", DATA_TEAM, "bom"),
    Issue("carton_count_mismatch", "Số chai một thùng lệch định mức", DATA_TEAM, "bom"),
    Issue("label_mismatch", "Nhãn định mức thiếu hoặc khác tên", DATA_TEAM, "bom"),
)


def pick_issues(catalog: tuple[Issue, ...], can_read: dict[str, bool]) -> list[Issue]:
    """Các điều người xem được biết."""
    return [i for i in catalog if i.entity is None or can_read.get(i.entity, False)]


def validate_wanted(catalog: tuple[Issue, ...], allowed: list[Issue], wanted: list[str] | None) -> set[str]:
    """Khóa lạ 422; khóa cần quyền mà người gọi không có 403 (không âm thầm bỏ lọc)."""
    keys = {w for w in wanted or [] if w}
    known = {i.key for i in catalog}
    if keys - known:
        raise HTTPException(422, "Điều cần lọc không hợp lệ: " + ", ".join(sorted(known)))
    if keys - {i.key for i in allowed}:
        raise HTTPException(403, "Không có quyền xem điều đang lọc")
    return keys

"""Đường đổi trạng thái của mã sản phẩm (duoc-CR-809, tệp 01 luật 4 và 5).

`POST /api/products/{pid}/status` đổi một hay nhiều trong ba trạng thái (sử dụng, thiết kế, pháp lý). Chuyển sang giá trị
XẤU HƠN (tạm ngưng, ngưng, cần in lại, bỏ, thiếu giấy tờ) bắt buộc có ghi chú. PATCH cũ KHÔNG nhận ba cột này; riêng `is_active` của
PATCH vẫn đồng bộ `biz_status` qua bộ đồng bộ (không ghi chú). Đổi giá trị `legal_status` cần `legal_name.write`, đổi `biz_status` /
`design_status` cần `product.write` (duoc-CR-816, quyết 10; kiểm theo trường THỰC SỰ đổi). Không có luật pháp lý nào chặn ở P1: kiểm pháp lý chỉ cảnh báo, làm ở P3.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require_any, user_has_permission
from app.core.database import get_db
from app.core.product_codes import (PRODUCT_BIZ_STATUS_SET, PRODUCT_DESIGN_STATUS_SET, PRODUCT_LEGAL_STATUS_SET,
                                    WORSE_BIZ, WORSE_DESIGN, WORSE_LEGAL)
from app.core.response import success
from app.core.scoping import get_scoped

from .model import Product
from .schema import ProductOut, ProductStatusChange

router = APIRouter(prefix="/api/products", tags=["product"])

# (tên trường, nhãn tiếng Việt, bộ mã, tập xấu hơn)
_STATUS_FIELDS = (
    ("biz_status", "Trạng thái sử dụng", PRODUCT_BIZ_STATUS_SET, WORSE_BIZ),
    ("design_status", "Trạng thái thiết kế", PRODUCT_DESIGN_STATUS_SET, WORSE_DESIGN),
    ("legal_status", "Trạng thái pháp lý", PRODUCT_LEGAL_STATUS_SET, WORSE_LEGAL),
)


def apply_status_change(obj: Product, body: ProductStatusChange) -> list[str]:
    """Gán các trạng thái khác giá trị hiện có; trả danh sách câu mô tả thay đổi. Ném 400 khi thiếu ghi chú cho bước xấu hơn."""
    sent = {name: getattr(body, name) for name, *_ in _STATUS_FIELDS if getattr(body, name) is not None}
    if not sent:
        raise HTTPException(400, "Chưa chọn trạng thái nào để đổi")
    changes: list[tuple[str, int, str]] = []
    worse: list[str] = []
    for name, label, code_set, worse_set in _STATUS_FIELDS:
        if name not in sent:
            continue
        new, old = int(sent[name]), int(getattr(obj, name))
        if new == old:
            continue
        changes.append((name, new, f"{label}: {code_set.label_of(str(old))} -> {code_set.label_of(str(new))}"))
        if new in worse_set:
            worse.append(label.lower())
    if worse and not body.note.strip():
        raise HTTPException(400, f"Cần ghi chú khi chuyển sang trạng thái này ({', '.join(worse)})")
    for name, new, _ in changes:
        setattr(obj, name, new)
    return [text for _, _, text in changes]


def _require_keys_for_changed(db: Session, user, obj: Product, body: ProductStatusChange) -> None:
    """403 nói rõ thiếu khóa nào, chỉ xét trường gửi lên mà giá trị KHÁC hiện tại (gửi lại nguyên giá trị không đòi quyền)."""
    changed = {name for name, *_ in _STATUS_FIELDS
               if getattr(body, name) is not None and int(getattr(body, name)) != int(getattr(obj, name))}
    if "legal_status" in changed and not user_has_permission(db, user, "legal_name", "write"):
        raise HTTPException(403, "Thiếu quyền sửa tên pháp lý (legal_name.write) để đổi trạng thái pháp lý")
    if changed & {"biz_status", "design_status"} and not user_has_permission(db, user, "product", "write"):
        raise HTTPException(403, "Thiếu quyền sửa sản phẩm (product.write) để đổi trạng thái sử dụng, thiết kế")


@router.post("/{pid}/status")
def change_product_status(pid: int, body: ProductStatusChange, db: Session = Depends(get_db),
                          user=Depends(require_any(("product", "write"), ("legal_name", "write")))):
    """Đổi trạng thái sử dụng, thiết kế hoặc pháp lý của một mã sản phẩm.

    Chỉ đổi các trạng thái có gửi lên. Chuyển sang trạng thái xấu hơn (tạm ngưng, ngưng, cần in lại, bỏ, thiếu giấy tờ) bắt buộc có
    `note`, thiếu thì trả 400. Đổi `biz_status` kéo theo `is_active` (ngưng thì bỏ tick).

    Quyền `product.write` hoặc `legal_name.write`: đổi giá trị `legal_status` cần `legal_name.write`, đổi `biz_status` / `design_status`
    cần `product.write` (gửi lại nguyên giá trị không đòi quyền, không 403 oan). Mã là danh mục dùng chung nên đọc bằng quyền đọc; ghi
    nhật ký `product_status`.
    """
    obj = get_scoped(db, Product, "product", pid, user, get_perm_profile(db, user), "read")
    if not obj:
        raise HTTPException(404, "Không tìm thấy sản phẩm")
    _require_keys_for_changed(db, user, obj, body)
    lines = apply_status_change(obj, body)
    if lines:
        obj.updated_by = user.id
        db.commit()
        db.refresh(obj)
        note = body.note.strip()
        record(db, user.id, "product", pid, "product_status", "; ".join(lines) + (f". Ghi chú: {note}" if note else ""))
    return success(ProductOut.model_validate(obj).model_dump(), "Đã đổi trạng thái" if lines else "Không có gì thay đổi")

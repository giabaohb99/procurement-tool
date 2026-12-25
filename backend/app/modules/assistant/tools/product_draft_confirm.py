"""Bước 2 của công cụ `draft_product` (duoc-CR-902): người dùng đã xem đề xuất và đồng ý thì tạo mã thật."""
from __future__ import annotations

import logging

from fastapi import HTTPException

from app.core.audit import record as audit_record
from app.modules.product import service
from app.modules.product.model import Product
from app.modules.product_attribute.attribute_read_service import list_attributes
from app.modules.product_attribute.value_service import save_product_values
from app.modules.user.model import User

from .base import ToolContext
from .product_attribute_tool import load_value_texts
from .product_draft_input import DraftProblem
from .product_draft_tool import ENTITY, build, normalize
from .stock_draft_tool import PROPOSAL_ENTITY, find_used_proposal

log = logging.getLogger("app.assistant.tools.product_draft")

URL = "/production/products/{id}"
CREATED_NOTE = "Ảnh, tên pháp lý, định mức thì thêm ở trang của mã."


def _describe_result(product: Product, message: str, warnings: list[str], **extra) -> dict:
    return {"entity": ENTITY, "id": product.id, "code": product.code, "url": URL.format(id=product.id), "save_warnings": warnings,
            "note": CREATED_NOTE, "updated_fields": ["Đã tạo mã qua AI"], "message": message, **extra}


def confirm_product_draft(db, user, draft: dict, nonce: str = "") -> dict:
    """Tạo mã thật: soạn lại từ đầu, đi qua service của trang Thêm sản phẩm. Lỗi là `HTTPException` kèm câu đọc được.

    `nonce` (thẻ Trợ lý web): một thẻ chỉ tạo MỘT mã. Dấu đã dùng ghi cùng giao dịch với mã nên tạo hỏng thì bấm lại được."""
    ctx = ToolContext(db=db, user=user)
    if not ctx.can(ENTITY, "create"):
        raise HTTPException(403, "Bạn không có quyền tạo mã sản phẩm.")
    marker = None
    if nonce:
        #  Hai lần bấm cùng lúc: lần sau chờ khóa dòng người dùng tới khi lần trước commit, rồi thấy dấu.
        db.query(User.id).filter(User.id == user.id).with_for_update().first()
        if (used := find_used_proposal(db, nonce)) is not None:
            db.rollback()
            product = db.get(Product, int(used.entity_id or 0))
            if product is None:
                raise HTTPException(409, "Đề xuất này đã dùng rồi; nhờ Trợ lý soạn lại đề xuất mới.")
            return _describe_result(product, f"Đề xuất này đã tạo mã {product.code} trước đó, không tạo thêm.", [], already_done=True)
    try:
        built = build(ctx, normalize(draft if isinstance(draft, dict) else {}))
        if nonce:
            marker = audit_record(db, user.id, PROPOSAL_ENTITY, 0, "create", f"Tạo mã sản phẩm qua thẻ Trợ lý web nonce={nonce}",
                                  commit=False)
        product = service.create_product(db, built["data"], user.id)
    except DraftProblem as error:
        db.rollback()
        raise HTTPException(400, str(error)) from None
    except HTTPException:
        db.rollback()
        raise
    if marker is not None:
        marker.entity_id, marker.doc_code = product.id, product.code
        db.commit()
    warnings = []
    if built["items"]:
        code = product.code
        try:
            save_product_values(db, product, built["items"], user.id)
        except HTTPException as error:
            db.rollback()
            log.warning("draft_product: mã %s đã tạo nhưng thuộc tính chưa lưu: %s", code, error.detail)
            warnings.append(f"Mã đã tạo nhưng thuộc tính chưa lưu được: {error.detail}. Mở mã để nhập lại.")
    return _describe_result(product, f"Đã tạo mã {product.code}", warnings)


def created_details(db, oid: int) -> list[str]:
    """Các dòng của mã vừa tạo, đọc lại từ cơ sở dữ liệu (gồm thuộc tính đã lưu thật)."""
    product = db.get(Product, oid)
    if product is None:
        return []
    values = load_value_texts(db, list_attributes(db), [oid]).get(oid, [])
    head = [("Mã hàng", product.code), ("Tên hàng", product.name), ("Loại mã", product.item_role_label), ("Phân loại", product.item_group),
            ("Đơn vị tính", product.unit)]
    return [f"{label}: {value}" for label, value in head if value] + (values or ["Thuộc tính: chưa khai"]) + [CREATED_NOTE]

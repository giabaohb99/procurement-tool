"""CỬA GHI duy nhất của AI vào tên pháp lý (duoc-CR-903): tạo MỘT tên, gắn tên có sẵn cho MỘT mã.

Bài canh `test_ai_cua_dinh_muc_cr821.py` chỉ cho đúng hai tệp AI chạm phân hệ pháp lý: `product_master_tool.py` (đọc) và tệp này (ghi).
Chỉ hai việc trên, luôn qua đề xuất có người bấm xác nhận. KHÔNG đụng hồ sơ, giấy tờ, phạm vi, không sửa hay xóa tên có sẵn.
"""
from __future__ import annotations

from app.core.legal_codes import LEGAL_CATEGORY_LABELS, LegalCategory
from app.modules.legal_name.model import LegalName
from app.modules.legal_name.name_service import create_name
from app.modules.legal_name.product_link_service import link_products
from app.modules.legal_name.schema import LegalNameCreate

from .base import ToolContext
from .master_draft_kinds import Built, MasterKind, find_same_name, pick_code, require_name, validate_model
from .product_draft_input import DraftProblem, pick_one
from .product_spec_common import cut

LEGAL_FIELDS = {"name": "Tên pháp lý", "code": "Mã", "category": "Loại", "active_ingredient": "Hoạt chất", "note": "Ghi chú"}


def _build_legal_name(ctx: ToolContext, draft: dict) -> Built:
    name = require_name(draft, "tên pháp lý")
    category = pick_code(draft["category"], LEGAL_CATEGORY_LABELS, "loại tên pháp lý")
    if (same := find_same_name(ctx.db, LegalName, name)) is not None:
        raise DraftProblem(f"Đã có tên pháp lý \"{cut(same.name)}\" (mã {same.code}). Muốn gắn tên này cho mã hàng nào thì cho mình mã hàng.")
    assumptions = [] if category else ["Chưa rõ loại nên đặt là Khác"]
    category = category or LegalCategory.OTHER
    data = validate_model(LegalNameCreate, {**{k: draft[k] for k in ("name", "code", "active_ingredient", "note")}, "category": int(category)},
                          LEGAL_FIELDS)
    return Built({**draft, "category": LEGAL_CATEGORY_LABELS[category]}, data, name, [], assumptions)


def _save_legal_name(db, user, built: Built) -> tuple[int, list[str]]:
    return create_name(db, built.payload, user.id).id, []


def _describe_legal_name(db, row: LegalName) -> list[tuple[str, object]]:
    return [(LEGAL_FIELDS[k], v) for k, v in {**{k: getattr(row, k) for k in LEGAL_FIELDS},
                                              "category": LEGAL_CATEGORY_LABELS[LegalCategory(row.category)]}.items()]


def find_active_legal_name(db, text: str) -> dict:
    """Tên pháp lý đang dùng khớp lời người dùng; không khớp hay khớp nhiều thì hỏi lại."""
    rows = [{"id": i, "name": n} for i, n in
            db.query(LegalName.id, LegalName.name).filter(LegalName.is_active.is_(True)).order_by(LegalName.name)]
    return pick_one(rows, text, "tên pháp lý")


def link_product(db, product, legal_name_id: int, user_id: int) -> None:
    link_products(db, [product], 1, legal_name_id, user_id)


LEGAL_NAME_KIND = MasterKind("legal_name", "create", "tên pháp lý", "Tạo tên pháp lý", "/production/legal-names/{id}", LegalName, LEGAL_FIELDS,
                             _build_legal_name, _save_legal_name, _describe_legal_name)

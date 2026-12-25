"""Khuôn chung + ba loại TẠO dữ liệu gốc bằng lời (duoc-CR-903): nhà cung cấp, đơn vị tính, phân loại hàng.

Mỗi loại khai một `MasterKind`: `build` dựng và kiểm từ bản nháp (không ghi), `save` ghi qua đúng service / route của màn.
Loại *sửa sản phẩm* ở `product_update_draft.py`, *tên pháp lý* ở `legal_name_draft.py`. Công cụ và bước xác nhận chung ở `master_draft_tool.py`.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from pydantic import BaseModel, ValidationError

from app.core.product_codes import PHYSICAL_UNIT_CATEGORIES, UNIT_CATEGORY_LABELS, UnitCategory
from app.core.status_codes import SUPPLIER_LEGAL_TYPE
from app.modules.catalog.controller import item_group_router, unit_router
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.catalog.name_key import normalize_name_key
from app.modules.catalog.schema import ItemGroupCreate, UnitCreate
from app.modules.catalog.unit_rules import check_unit_change
from app.modules.supplier import service as supplier_service
from app.modules.supplier.model import Supplier
from app.modules.supplier.schema import SupplierCreate

from .base import ToolContext
from .product_draft_input import DraftProblem
from .product_spec_common import cut
from .route_call import call_route

SUPPLIER_TYPES = {"goods": "Bán hàng", "transport": "Vận chuyển"}
YES = "Có"


@dataclass(frozen=True)
class Built:
    """Kết quả dựng: `draft` đã chốt mọi ô để bước xác nhận dựng lại ra đúng thứ đã xem; `payload` là thứ `save` cần."""

    draft: dict
    payload: object
    title: str
    warnings: list[str] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class MasterKind:
    entity: str
    action: str
    label: str                                  # *nhà cung cấp*: dùng trong câu
    confirm_label: str                          # chữ trên nút của thẻ
    url: str
    model: type
    fields: dict[str, str]                      # ô chữ của bản nháp -> nhãn hiện ra
    build: Callable[[ToolContext, dict], Built]
    save: Callable[..., tuple[int, list[str]]]  # (db, user, built) -> (id, phần chưa lưu được)
    describe: Callable[..., list[tuple[str, object]]]


def validate_model(schema: type[BaseModel], fields: dict, labels: dict[str, str]) -> BaseModel:
    """Chỉ gửi ô có giá trị; lỗi schema thành câu tiếng Việt nêu đúng tên ô."""
    try:
        return schema(**{k: v for k, v in fields.items() if v not in ("", None)})
    except ValidationError as error:
        first = error.errors()[0]
        label = labels.get(str((first.get("loc") or ("",))[0]), "Dữ liệu")
        limit = (first.get("ctx") or {}).get("max_length")
        raise DraftProblem(f"{label} dài quá {limit} ký tự, bạn rút gọn lại." if limit else f"{label} chưa hợp lệ.") from None


def pick_code(text: str, labels: dict, what: str):
    """Mã của một bộ mã cố định, theo nhãn (bỏ dấu, hoa thường) hoặc theo chính mã. Không khớp thì hỏi lại kèm các nhãn."""
    key = normalize_name_key(text)
    if not key:
        return None
    for code, label in labels.items():
        if key in (normalize_name_key(label), normalize_name_key(str(code))):
            return code
    raise DraftProblem(f"Không có {what} \"{cut(text, 100)}\". Chọn một trong: {', '.join(labels.values())}.")


def find_same_name(db, model, name: str) -> object | None:
    key = normalize_name_key(name)
    found = next((oid for oid, other in db.query(model.id, model.name).all() if normalize_name_key(other) == key), None)
    return db.get(model, found) if found else None


def require_name(draft: dict, label: str) -> str:
    if not normalize_name_key(draft["name"]):
        raise DraftProblem(f"Còn thiếu {label}.")
    return draft["name"]


def _run_create_route(router, db, user, data: BaseModel) -> int:
    """Gọi đúng route tạo của danh mục (cùng quyền, luật, nhật ký, làm mới đệm đọc với màn)."""
    endpoint = next(r.endpoint for r in router.routes if r.path == router.prefix and "POST" in r.methods)
    return int(call_route(endpoint, db, user, {"data": data})["id"])


# ---- Nhà cung cấp ----
SUPPLIER_FIELDS = {"name": "Tên nhà cung cấp", "code": "Mã", "tax_code": "Mã số thuế", "legal_type": "Loại hình", "supplier_type": "Loại",
                   "is_processor": "Nơi gia công", "address": "Địa chỉ", "contact_person": "Người liên hệ", "phone": "Điện thoại",
                   "payment_terms": "Điều khoản thanh toán"}


def _build_supplier(ctx: ToolContext, draft: dict) -> Built:
    name = require_name(draft, "tên nhà cung cấp")
    legal_type = pick_code(draft["legal_type"], SUPPLIER_LEGAL_TYPE.labels, "loại hình") or ""
    supplier_type = pick_code(draft["supplier_type"], SUPPLIER_TYPES, "loại nhà cung cấp") or "goods"
    processor = normalize_name_key(draft["is_processor"]) in ("co", "true", "yes", "1")
    code = draft["code"]
    if code and (owner := ctx.db.query(Supplier).filter(Supplier.code == code).first()):
        raise DraftProblem(f"Mã {code} đã có: {cut(owner.name)}. Bạn cho mã khác, hoặc bỏ trống để máy tự cấp.")
    fields = {k: draft[k] for k in ("name", "code", "tax_code", "address", "contact_person", "phone", "payment_terms")}
    data = validate_model(SupplierCreate, {**fields, "legal_type": legal_type, "supplier_type": supplier_type, "is_processor": processor},
                          SUPPLIER_FIELDS)
    warnings = []
    if draft["tax_code"] and (same := ctx.db.query(Supplier).filter(Supplier.tax_code == draft["tax_code"]).first()):
        warnings.append(f"Mã số thuế này đã có ở {same.code}: {cut(same.name)}")
    if (same := find_same_name(ctx.db, Supplier, name)) is not None:
        warnings.append(f"Đã có nhà cung cấp cùng tên: {same.code}")
    frozen = {**draft, "legal_type": SUPPLIER_LEGAL_TYPE.labels.get(legal_type, ""), "supplier_type": SUPPLIER_TYPES[supplier_type],
              "is_processor": YES if processor else ""}
    return Built(frozen, data, name, warnings, [] if code else ["Mã nhà cung cấp do máy tự cấp"])


def _save_supplier(db, user, built: Built) -> tuple[int, list[str]]:
    return supplier_service.create_supplier(db, built.payload, user.id).id, []


def _describe_supplier(db, row: Supplier) -> list[tuple[str, object]]:
    shown = {**{k: getattr(row, k) for k in SUPPLIER_FIELDS}, "legal_type": row.legal_type_label,
             "supplier_type": SUPPLIER_TYPES.get(row.supplier_type, ""), "is_processor": YES if row.is_processor else ""}
    return [(SUPPLIER_FIELDS[k], v) for k, v in shown.items()]


# ---- Đơn vị tính ----
UNIT_FIELDS = {"name": "Tên đơn vị", "code": "Mã", "category": "Nhóm", "symbol": "Ký hiệu"}


def _build_unit(ctx: ToolContext, draft: dict) -> Built:
    name = require_name(draft, "tên đơn vị tính")
    category = pick_code(draft["category"], UNIT_CATEGORY_LABELS, "nhóm đơn vị") or UnitCategory.UNCATEGORIZED
    if problem := check_unit_change(ctx.db, None, {"name": name, "category": int(category)}):
        raise DraftProblem(f"{problem}.")
    data = validate_model(UnitCreate, {"name": name, "code": draft["code"], "symbol": draft["symbol"], "category": int(category)}, UNIT_FIELDS)
    warnings = ["Chưa có hệ số quy đổi: mở đơn vị để điền thì mới đổi được sang đơn vị khác"] if category in PHYSICAL_UNIT_CATEGORIES else []
    return Built({**draft, "category": UNIT_CATEGORY_LABELS[category]}, data, name, warnings)


def _save_unit(db, user, built: Built) -> tuple[int, list[str]]:
    return _run_create_route(unit_router, db, user, built.payload), []


def _describe_unit(db, row: Unit) -> list[tuple[str, object]]:
    return [(UNIT_FIELDS[k], v) for k, v in {**{k: getattr(row, k) for k in UNIT_FIELDS},
                                             "category": UNIT_CATEGORY_LABELS[UnitCategory(row.category)]}.items()]


# ---- Phân loại hàng ----
GROUP_FIELDS = {"name": "Tên phân loại", "code": "Mã", "std_days": "Số ngày quy định", "note": "Ghi chú"}


def _build_item_group(ctx: ToolContext, draft: dict) -> Built:
    name = require_name(draft, "tên phân loại")
    if (same := find_same_name(ctx.db, ItemGroup, name)) is not None:
        raise DraftProblem(f"Đã có phân loại \"{cut(same.name)}\" (mã {same.code}).")
    return Built(draft, validate_model(ItemGroupCreate, {k: draft[k] for k in GROUP_FIELDS}, GROUP_FIELDS), name,
                 ["Tên phân loại không sửa được sau khi tạo"])


def _save_item_group(db, user, built: Built) -> tuple[int, list[str]]:
    return _run_create_route(item_group_router, db, user, built.payload), []


def _describe_item_group(db, row: ItemGroup) -> list[tuple[str, object]]:
    return [(label, getattr(row, k)) for k, label in GROUP_FIELDS.items()]


CREATE_KINDS: dict[str, MasterKind] = {
    "supplier": MasterKind("supplier", "create", "nhà cung cấp", "Tạo nhà cung cấp", "/production/suppliers/{id}", Supplier, SUPPLIER_FIELDS,
                           _build_supplier, _save_supplier, _describe_supplier),
    "unit": MasterKind("unit", "create", "đơn vị tính", "Tạo đơn vị", "/production/units/{id}", Unit, UNIT_FIELDS,
                       _build_unit, _save_unit, _describe_unit),
    "item_group": MasterKind("item_group", "create", "phân loại hàng", "Tạo phân loại", "/production/item-groups/{id}", ItemGroup, GROUP_FIELDS,
                             _build_item_group, _save_item_group, _describe_item_group),
}

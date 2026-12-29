"""Loại *sửa một mã sản phẩm đã có* của khuôn `master_draft_kinds` (duoc-CR-903): ô thông tin, thuộc tính, gắn tên pháp lý.

Chỉ ĐIỀN hoặc ĐỔI, không xóa trắng ô nào, không đổi mã, không đổi trạng thái. `before` trong bản nháp là giá trị cũ người dùng đã
thấy trên thẻ: lúc xác nhận mà khác thì dừng, không đè lên phần người khác vừa sửa.
"""
from __future__ import annotations

from fastapi import HTTPException

from app.modules.product import service
from app.modules.product.barcode_rules import normalize_barcode
from app.modules.product.code_rules import normalize_product_code
from app.modules.product.model import Product, ProductBrand
from app.modules.product.schema import ProductUpdate
from app.modules.product_attribute.attribute_read_service import list_attributes
from app.modules.product_attribute.value_service import save_product_values

from .base import ToolContext
from .legal_name_draft import find_active_legal_name, has_legal_name, link_product
from .master_draft_kinds import Built, MasterKind, validate_model
from .product_attribute_tool import load_value_texts, scoped_products
from .product_draft_input import DraftProblem, build_attribute_value, find_active_unit, find_brand, find_group
from .product_spec_common import cut

FIELDS = {"code": "Mã hàng", "name": "Tên hàng", "item_group": "Phân loại", "unit": "Đơn vị tính", "brand": "Thương hiệu",
          "trade_name": "Tên thương mại", "barcode": "Mã vạch", "specs": "Thông số kỹ thuật", "legal_name": "Tên pháp lý"}
MAX_ATTRIBUTES = 30


def _read_attribute_texts(db, product_id: int) -> dict[str, str]:
    lines = load_value_texts(db, list_attributes(db), [product_id]).get(product_id, [])
    return {name: value for name, _, value in (line.partition(": ") for line in lines)}


def _find_product(ctx: ToolContext, text: str) -> Product:
    code = normalize_product_code(text)
    if not code:
        raise DraftProblem("Bạn muốn sửa mã hàng nào?")
    product = scoped_products(ctx).filter(Product.code == code).first()
    if product is None:
        raise DraftProblem(f"Không tìm thấy mã {cut(code, 50)}, hoặc bạn không được xem.")
    return product


def _find_legal_name(ctx: ToolContext, text: str) -> dict:
    if not (ctx.can("legal_name") and ctx.can("legal_name", "write")):
        raise DraftProblem("Bạn không có quyền gắn tên pháp lý. Bỏ ô này thì mình sửa các ô còn lại.")
    return find_active_legal_name(ctx.db, text)


def _read_fields(ctx: ToolContext, product: Product, draft: dict) -> tuple[dict, dict[str, str], dict[str, str], dict | None]:
    """(ô gửi service, giá trị mới dạng chữ, giá trị cũ dạng chữ, tên pháp lý cần gắn), chỉ gồm ô người dùng nói tới."""
    db = ctx.db
    new = {k: draft[k] for k in ("name", "specs", "trade_name") if draft[k]}
    send = dict(new)
    if group := find_group(db, draft["item_group"]):
        new["item_group"] = send["item_group"] = group["name"]
    if unit := find_active_unit(db, draft["unit"]):
        new["unit"] = send["unit"] = unit.name
    if brand := find_brand(db, draft["brand"]):
        new["brand"], send["brand_id"] = brand["name"], brand["id"]
    if barcode := normalize_barcode(draft["barcode"]):
        taken = (Product.barcode == barcode) | (Product.code == barcode)
        if owner := db.query(Product).filter(taken, Product.id != product.id).first():
            raise DraftProblem(f"Mã vạch {barcode} đã gắn cho mã {owner.code}: {cut(owner.name)}.")
        new["barcode"] = send["barcode"] = barcode
    legal = _find_legal_name(ctx, draft["legal_name"]) if draft["legal_name"] else None
    if legal:
        new["legal_name"] = legal["name"]
    brand_now = db.get(ProductBrand, product.brand_id) if product.brand_id else None
    old = {k: (brand_now.name if brand_now else "") if k == "brand" else str(getattr(product, k) or "") for k in new}
    return send, new, old, legal


def build(ctx: ToolContext, draft: dict) -> Built:
    product = _find_product(ctx, draft["code"])
    if len(draft["attributes"]) > MAX_ATTRIBUTES:
        raise DraftProblem(f"Tối đa {MAX_ATTRIBUTES} thuộc tính một lượt.")
    needs_write = draft["attributes"] or any(draft[k] for k in FIELDS if k not in ("code", "legal_name"))
    if needs_write and not ctx.can("product", "write"):
        raise DraftProblem("Bạn không có quyền sửa sản phẩm.")
    send, new, old, legal = _read_fields(ctx, product, draft)
    #  Tên pháp lý: gắn THÊM (một mã nhiều pháp lý), nên xem mã đã nối id đó chưa, không so chữ.
    keep = {k for k in new if (not has_legal_name(ctx.db, product.id, legal["id"]) if k == "legal_name" else new[k] != old[k])}
    before = {FIELDS[k]: old[k] for k in keep}
    items, attributes = [], []
    if draft["attributes"]:
        dictionary = [a for a in list_attributes(ctx.db) if a["is_active"]]
        texts = _read_attribute_texts(ctx.db, product.id)
        for entry in draft["attributes"]:
            item, named = build_attribute_value(ctx.db, dictionary, entry)
            if any(a["attribute"] == named["attribute"] for a in attributes):
                raise DraftProblem(f"Thuộc tính \"{named['attribute']}\" được nêu hai lần, bạn chọn một giá trị.")
            if texts.get(named["attribute"], "") != named["value"]:
                items.append(item)
                attributes.append(named)
                before[named["attribute"]] = texts.get(named["attribute"], "")
    if not before:
        raise DraftProblem(f"Mã {product.code} đang đúng như vậy rồi, hoặc bạn chưa nói đổi ô nào. Bạn muốn đổi gì?")
    if draft.get("before") and draft["before"] != before:
        raise DraftProblem(f"Mã {product.code} vừa được người khác sửa. Nhờ Trợ lý soạn lại đề xuất.")
    columns = {"brand": "brand_id"}
    fields = {columns.get(k, k): send[columns.get(k, k)] for k in keep if k != "legal_name"}
    data = validate_model(ProductUpdate, fields, FIELDS) if fields else None
    frozen = {**{k: new.get(k, "") if k in keep else "" for k in FIELDS}, "code": product.code, "attributes": attributes, "before": before}
    warnings = [f"Tên hàng đổi từ \"{cut(old['name'])}\""] if "name" in keep else []
    return Built(frozen, (product, data, items, legal if "legal_name" in keep else None), product.code, warnings)


def save(db, user, built: Built) -> tuple[int, list[str]]:
    """Ba bước, mỗi bước một service của màn. Bước đầu hỏng thì ném ra (chưa ghi gì); bước sau hỏng thì giữ phần đã lưu và báo."""
    product, data, items, legal = built.payload
    product_id, saved, problems = product.id, False, []
    steps = []
    if data is not None:
        steps.append(("Thông tin", lambda: service.update_product(db, product_id, data, user.id)))
    if items:
        steps.append(("Thuộc tính", lambda: save_product_values(db, db.get(Product, product_id), items, user.id)))
    if legal:
        steps.append(("Tên pháp lý", lambda: link_product(db, db.get(Product, product_id), legal["id"], user.id)))
    for label, run in steps:
        try:
            run()
            saved = True
        except HTTPException as error:
            if not saved:
                raise
            db.rollback()
            problems.append(f"{label} chưa lưu được: {error.detail}")
    return product_id, problems


def describe(db, row: Product) -> list[tuple[str, object]]:
    brand = db.get(ProductBrand, row.brand_id) if row.brand_id else None
    head = [(label, (brand.name if brand else "") if k == "brand" else getattr(row, k)) for k, label in FIELDS.items()]
    return head + list(_read_attribute_texts(db, row.id).items())


PRODUCT_UPDATE_KIND = MasterKind("product", "write", "mã sản phẩm", "Lưu thay đổi", "/production/products/{id}", Product, FIELDS,
                                 build, save, describe)

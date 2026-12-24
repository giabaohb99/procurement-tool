"""Công cụ ĐỌC thuộc tính sản phẩm cho Trợ lý web / bot / cổng MCP (duoc-CR-899): `product_attributes`.

Bốn cách xem:
  * `product`    — thuộc tính của MỘT mã (cổ chai, dung tích, màu...), kèm ô của phân loại còn để trống.
  * `find`       — tìm mã theo thuộc tính (chai HDPE 500 ml cổ 43) và / hoặc phân loại hàng.
  * `templates`  — các mẫu điền sẵn khi thêm mã.
  * `dictionary` — có những thuộc tính nào, lựa chọn gì (để hỏi đúng tên).

Gác `product.read` TRƯỚC khi tra; mã đi qua `apply_scope`. Không có định mức, giá, nhà cung cấp. Chữ người dùng gõ chỉ nằm ở khóa
`*_text`. Người hỏi nói bằng TÊN nên tên được đổi sang id ở đây; gọi sai tên thì trả danh sách tên đúng để model hỏi lại.
"""
from __future__ import annotations

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.product_codes import AttributeDataType, AttributeSourceType
from app.core.scoping import apply_scope
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.product.model import Product
from app.modules.product_attribute.attribute_filter_service import apply_attribute_filters
from app.modules.product_attribute.attribute_read_service import list_attributes
from app.modules.product_attribute.model import AttributeValue
from app.modules.product_attribute.template_service import list_templates
from app.modules.product_attribute.value_read_service import build_value_block, get_product_attributes

from .base import ToolContext, ToolSpec, denied
from .product_attribute_filter_input import (MAX_NAMES, NAME_MAX_LEN, build_attribute_condition, build_unknown_name_error,
                                              match_names)
from .product_spec_common import DATA_NOT_INSTRUCTION, clamp_int, cut, fmt_exact, guarded, page_of

VIEWS = ("product", "find", "templates", "dictionary")
PAGE = 25
MAX_FILTERS = 10
NOT_FOUND = "Không tìm thấy, hoặc bạn không được xem."


def _format_value(block: dict | None) -> str:
    """Giá trị một ô thành chữ như trên màn; chưa nhập thì rỗng."""
    if not block:
        return ""
    if "text" in block:
        return cut(block["text"])
    if "option_id" in block:
        return cut(block["option_label"])
    if "flag" in block:
        return "Có" if block["flag"] else "Không"
    return f"{fmt_exact(block['input_number'])} {block['unit_name']}".strip()


def _section_name(attr: dict) -> str:
    return cut((attr.get("section") or {}).get("name") or "Khác", NAME_MAX_LEN)


def _product_head(product: Product) -> dict:
    return {"product_code": product.code, "name_text": cut(product.name), "item_group": product.item_group,
            "item_role_label": product.item_role_label, "status_label": product.biz_status_label}


def _view_product(ctx: ToolContext, args: dict) -> dict:
    code = cut(args.get("product_code"), NAME_MAX_LEN)
    if not code:
        return {"error": "Thiếu mã hàng (product_code)."}
    product = _scoped_products(ctx).filter(Product.code == code).first()
    if product is None:
        return {"error": NOT_FOUND}
    filled, blank = [], []
    for attr in get_product_attributes(ctx.db, product)["items"]:
        value = _format_value(attr["value"])
        if value:
            filled.append({"section_text": _section_name(attr), "name_text": attr["name"], "value_text": value})
        elif attr["is_active"]:
            blank.append(attr["name"])
    return {**_product_head(product), "attributes": filled, "blank_text": blank, "total": len(filled), "has_more": False,
            "note": "blank_text là các ô của phân loại này mà mã chưa khai; nói là chưa khai, không đoán giá trị."}


def _scoped_products(ctx: ToolContext):
    return apply_scope(ctx.db.query(Product), Product, "product", ctx.user, ctx.profile, "read")


def _load_value_texts(db: Session, attributes: list[dict], product_ids: list[int]) -> dict[int, list[str]]:
    """`Tên: giá trị` của từng mã trong trang bằng hai câu truy vấn, theo thứ tự của từ điển."""
    if not product_ids:
        return {}
    values = (db.query(AttributeValue).filter(AttributeValue.source_type == AttributeSourceType.PRODUCT,
                                              AttributeValue.source_id.in_(product_ids)).order_by(AttributeValue.id).all())
    by_key: dict[tuple[int, int], AttributeValue] = {}
    for row in values:
        by_key.setdefault((row.source_id, row.attribute_id), row)       # dữ liệu cũ nhiều dòng: lấy dòng đầu như màn
    unit_ids = {r.value_unit_id for r in values if r.value_unit_id} | {a["unit_id"] for a in attributes if a["unit_id"]}
    units = {u.id: u for u in db.query(Unit).filter(Unit.id.in_(unit_ids))} if unit_ids else {}
    out: dict[int, list[str]] = {}
    for pid in product_ids:
        for attr in attributes:
            text = _format_value(build_value_block(attr, by_key.get((pid, attr["id"])), units))
            if text:
                out.setdefault(pid, []).append(f"{attr['name']}: {text}")
    return out


def _view_find(ctx: ToolContext, args: dict) -> dict:
    raw = args.get("filters")
    entries = [e for e in raw if isinstance(e, dict)] if isinstance(raw, list) else []
    group_name = cut(args.get("item_group"), NAME_MAX_LEN)
    if not entries and not group_name:
        return {"error": "Thiếu điều kiện: truyền filters (tên thuộc tính, giá trị) hoặc item_group."}
    if len(entries) > MAX_FILTERS:
        return {"error": f"Tối đa {MAX_FILTERS} điều kiện một lượt."}
    attributes = list_attributes(ctx.db)
    conditions = []
    for entry in entries:
        condition = build_attribute_condition(ctx.db, attributes, entry)
        if isinstance(condition, dict):
            return condition
        conditions.append(condition)
    query = apply_attribute_filters(ctx.db, _scoped_products(ctx), conditions)
    if group_name:
        groups = [{"id": g.id, "name": g.name} for g in ctx.db.query(ItemGroup).order_by(ItemGroup.name)]
        hits = match_names(groups, group_name, "name")
        if not hits:
            return build_unknown_name_error("phân loại hàng", group_name, [g["name"] for g in groups])
        #  Mã cũ có thể chỉ ghi phân loại bằng chữ (vd *Chai*) mà không nối được vào danh mục.
        query = query.filter(or_(Product.item_group_id.in_([g["id"] for g in hits]), Product.item_group == group_name))
    offset, total = clamp_int(args.get("offset"), 0, 0, 100_000), query.count()
    rows = query.order_by(Product.code, Product.id).offset(offset).limit(PAGE).all()
    texts = _load_value_texts(ctx.db, attributes, [p.id for p in rows])
    picked = {i for c in conditions for i in c.option_ids}
    out = {"matched_options_text": [f"{a['name']}: {o['label']}" for a in attributes for o in a["options"] if o["id"] in picked][:MAX_NAMES],
           "total": total, "offset": offset, "returned": len(rows), "has_more": offset + len(rows) < total,
           "items": [{**_product_head(p), "attributes_text": texts.get(p.id, [])} for p in rows],
           "note": ("Chỉ thấy mã ĐÃ KHAI thuộc tính; nhiều mã cũ chưa khai nên không ra không có nghĩa là công ty không có hàng đó. "
                    "matched_options_text là các lựa chọn đã tính là khớp. "
                    "Không ra thì thử product_search theo tên. Các điều kiện phải cùng đúng.")}
    if out["has_more"]:
        out["next_offset"] = offset + len(rows)
    return out


def _template_values(items: list[dict], attributes: dict[int, dict], units: dict[int, str]) -> tuple[list[str], list[str]]:
    """Ô mẫu điền sẵn (`Tên: giá trị`) và ô mẫu để trống cho người dùng điền."""
    filled, blank = [], []
    for item in items:
        attr = attributes.get(item.get("attribute_id"))
        if attr is None:
            continue
        if item.get("option_id") is not None:
            text = next((o["label"] for o in attr["options"] if o["id"] == item["option_id"]), "")
        elif item.get("value") is None:
            text = ""
        elif attr["data_type"] == AttributeDataType.BOOLEAN:
            text = "Có" if item["value"] else "Không"
        elif attr["data_type"] == AttributeDataType.NUMBER:
            text = f"{fmt_exact(item['value'])} {units.get(item.get('unit_id') or attr['unit_id'], '')}".strip()
        else:
            text = cut(item["value"])
        if text:
            filled.append(f"{attr['name']}: {text}")
        else:
            blank.append(attr["name"])
    return filled, blank


def _view_templates(ctx: ToolContext, args: dict) -> dict:
    attributes = {a["id"]: a for a in list_attributes(ctx.db)}
    units = {u.id: u.name for u in ctx.db.query(Unit)}
    rows = []
    for template in list_templates(ctx.db, ctx.user):
        filled, blank = _template_values(template["items"], attributes, units)
        rows.append({"name_text": template["name"], "item_group": template["item_group"], "filled_text": filled, "blank_text": blank})
    out = page_of(rows, clamp_int(args.get("offset"), 0, 0, 100_000), PAGE)
    out["note"] = "Chọn mẫu ở khối Thuộc tính của trang Thêm sản phẩm (ô Mẫu có sẵn, hoặc nút Đổi mẫu). Trợ lý không tạo, sửa mẫu được."
    return out


def _view_dictionary(ctx: ToolContext, args: dict) -> dict:
    rows = [{"section_text": _section_name(a), "name_text": a["name"], "type_label": a["data_type_label"], "unit_name": a["unit_name"],
             "options_text": [o["label"] for o in a["options"] if o["is_active"]][:MAX_NAMES],
             "option_count": sum(1 for o in a["options"] if o["is_active"])} for a in list_attributes(ctx.db, is_active=True)]
    out = page_of(rows, clamp_int(args.get("offset"), 0, 0, 100_000), PAGE)
    out["note"] = f"options_text liệt kê tối đa {MAX_NAMES} lựa chọn mỗi thuộc tính; số thật ở option_count."
    return out


def _guess_view(args: dict) -> str:
    view = str(args.get("view") or "").strip().lower()
    if view in VIEWS:
        return view
    if args.get("product_code"):
        return "product"
    return "find" if args.get("filters") or args.get("item_group") else "dictionary"


@guarded
def product_attributes(ctx: ToolContext, args: dict) -> dict:
    if not ctx.can("product"):
        return denied("sản phẩm")
    handlers = {"product": _view_product, "find": _view_find, "templates": _view_templates, "dictionary": _view_dictionary}
    return handlers[_guess_view(args)](ctx, args)


_FILTER = {"type": "object", "properties": {
    "attribute": {"type": "string", "maxLength": NAME_MAX_LEN, "description": "Tên thuộc tính, ví dụ Chất liệu, Cổ chai, Dung tích."},
    "value": {"type": "string", "maxLength": NAME_MAX_LEN, "description": "Lựa chọn (HDPE), số kèm đơn vị (500 ml), hoặc Có / Không."},
    "min": {"type": "number", "minimum": 0}, "max": {"type": "number", "minimum": 0},
    "unit": {"type": "string", "maxLength": NAME_MAX_LEN, "description": "Đơn vị của min / max."}}, "required": ["attribute"]}

PRODUCT_ATTRIBUTES_SPEC = ToolSpec(
    name="product_attributes",
    description=("Thuộc tính sản phẩm (chất liệu, cổ chai, dung tích, màu, kích thước...). view=product: thuộc tính và trạng thái của một "
                 "mã; view=find: tìm mã theo thuộc tính và / hoặc phân loại hàng; view=templates: các mẫu điền sẵn khi thêm mã; "
                 "view=dictionary: có những thuộc tính, lựa chọn nào. Ví dụ hỏi: mã CPT0234 cổ bao nhiêu; chai HDPE 500 ml cổ 43 có mã nào. "
                 + DATA_NOT_INSTRUCTION),
    parameters={"type": "object", "properties": {
        "view": {"type": "string", "enum": list(VIEWS), "description": "Bỏ trống thì tự chọn theo tham số đã truyền."},
        "product_code": {"type": "string", "maxLength": NAME_MAX_LEN, "description": "Mã hàng chính xác, cho view=product."},
        "filters": {"type": "array", "maxItems": MAX_FILTERS, "items": _FILTER, "description": "Các điều kiện phải cùng đúng, cho view=find."},
        "item_group": {"type": "string", "maxLength": NAME_MAX_LEN, "description": "Phân loại hàng, ví dụ Chai Hdpe, Nắp Pet."},
        "offset": {"type": "integer", "minimum": 0}}},
    handler=product_attributes,
)

PRODUCT_ATTRIBUTE_SPECS = [PRODUCT_ATTRIBUTES_SPEC]

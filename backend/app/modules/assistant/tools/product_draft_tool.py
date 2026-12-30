"""Công cụ AI TẠO MÃ SẢN PHẨM bằng lời (duoc-CR-902): `draft_product` soạn đề xuất, người dùng xác nhận mới có mã.

Khuôn hai bước như `draft_stock_doc`: bước soạn KHÔNG ghi gì. Xác nhận ở thẻ *Tạo mã* của Trợ lý web (`confirm-update`,
`a = product_draft`, `product_draft_confirm.py`) hoặc `confirm_draft` kind `product` (cổng MCP, bot). Bước xác nhận soạn lại từ đầu dưới quyền người bấm rồi đi
qua đúng service của trang Thêm sản phẩm, nên bản nháp bị sửa cũng không vượt được luật nào.

Quyền: `product.create`; có thuộc tính thì thêm `product.write` (đúng quyền của đường lưu thuộc tính). Mã không đổi được sau khi
tạo nên mã trùng, tên trùng, mã gần giống đều báo ngay trên thẻ. KHÔNG gắn tên pháp lý, KHÔNG thêm danh mục hay lựa chọn mới.
"""
from __future__ import annotations

import json

from fastapi import HTTPException
from pydantic import ValidationError

from app.core.item_role_limit import list_allowed_item_roles
from app.core.product_codes import ITEM_ROLE_LABELS, ItemRole
from app.modules.catalog.item_group_rules import is_material_group_name
from app.modules.product.barcode_rules import normalize_barcode
from app.modules.product.code_rules import find_product_by_code, normalize_product_code, suggest_product_code
from app.modules.product.model import Product
from app.modules.product.schema import ProductCreateRequest
from app.modules.product_attribute.attribute_read_service import list_attributes
from app.modules.product_attribute.schema import SimilarProductsQuery
from app.modules.product_attribute.similar_service import find_similar, load_targets

from .base import ToolContext, ToolSpec
from .confirm_fields import USER_TEXT_ARG, _fold
from .product_attribute_filter_input import NAME_MAX_LEN
from .product_attribute_tool import scoped_products
from .product_draft_input import (ROLE_NAMES, DraftProblem, build_attribute_value, find_active_unit, find_brand, find_group,
                                  find_role, get_group_family, guess_from_group)
from .product_spec_common import DATA_NOT_INSTRUCTION, cut, guarded

ENTITY = KIND = "product"
MAX_ATTRIBUTES = 30
#  Ô chữ của bản nháp -> trần ký tự. Trần cắt rộng hơn cột một chút để quá dài thì BÁO LỖI, không lẳng lặng cắt tên hàng.
TEXT_FIELDS = ("name", "code", "role", "item_group", "unit", "brand", "specs", "barcode", "trade_name", "for_product")
FIELD_LABELS = {"code": "Mã hàng", "name": "Tên hàng", "item_role": "Loại mã", "specs": "Thông số kỹ thuật", "barcode": "Mã vạch",
                "trade_name": "Tên thương mại", "hh_code": "Dùng cho thành phẩm", "hh_name": "Tên thành phẩm"}
DRAFT_NOTE = ("Đây mới là ĐỀ XUẤT: CHƯA có mã nào được tạo. Trình người dùng bảng tóm tắt, điều máy tự hiểu và cảnh báo trùng; họ đồng ý "
              "thì gọi confirm_draft kind=product với đúng draft này. Mã hàng KHÔNG đổi được sau khi tạo, nên nhắc họ xem kỹ mã.")


def normalize(args: dict) -> dict:
    """Bản nháp sạch: chỉ giữ ô đã biết, gộp khoảng trắng. Tham số lạ hay sai kiểu bị bỏ, không vỡ."""
    draft = {f: " ".join(str(v).split())[:600] if isinstance(v := args.get(f), (str, int, float)) and not isinstance(v, bool) else ""
             for f in TEXT_FIELDS}
    raw = args.get("attributes")
    entries = [e for e in raw if isinstance(e, dict)] if isinstance(raw, list) else []
    draft["attributes"] = [{k: e[k] for k in ("attribute", "value", "unit") if isinstance(e.get(k), (str, int, float))}
                           for e in entries[:MAX_ATTRIBUTES + 1]]
    return draft


def _build_attributes(ctx: ToolContext, draft: dict, group: dict | None) -> tuple[list, list[dict]]:
    """Các giá trị thuộc tính lưu được + bản đã chuẩn tên; thiếu ô bắt buộc của phân loại thì hỏi."""
    entries = draft["attributes"]
    if len(entries) > MAX_ATTRIBUTES:
        raise DraftProblem(f"Tối đa {MAX_ATTRIBUTES} thuộc tính một lượt.")
    items, clean = [], []
    if entries:
        if not ctx.can(ENTITY, "write"):
            raise DraftProblem("Bạn được tạo mã nhưng không có quyền sửa sản phẩm nên không khai được thuộc tính. "
                               "Có tạo mã không kèm thuộc tính không?")
        attributes = list_attributes(ctx.db, is_active=True)
        for entry in entries:
            item, text = build_attribute_value(ctx.db, attributes, entry)
            items.append(item)
            clean.append(text)
        if len({i.attribute_id for i in items}) != len(items):
            raise DraftProblem("Có thuộc tính được nói hai lần với hai giá trị. Bạn chốt lại giúp một giá trị cho mỗi thuộc tính.")
        load_targets(ctx.db, items)          # cùng luật kiểu, đơn vị với lúc lưu: sai thì biết ngay ở bước soạn
    if group is not None and ctx.can(ENTITY, "write"):
        given = {i.attribute_id for i in items}
        missing = [a["name"] for a in list_attributes(ctx.db, is_active=True, item_group_id=group["id"])
                   if a.get("is_required") and a["id"] not in given]
        if missing:
            raise DraftProblem(f"Phân loại {group['name']} bắt buộc khai: {', '.join(missing)}. Bạn cho biết các ô này.")
    return items, clean


def _pick_role(ctx: ToolContext, draft: dict, group: dict | None, assumptions: list[str]) -> ItemRole | None:
    role = find_role(draft["role"])
    if group is not None and is_material_group_name(group["name"]) and role != ItemRole.MATERIAL:
        if role is not None:
            assumptions.append(f"Phân loại {group['name']} luôn là Nguyên liệu nên loại mã đặt là Nguyên liệu")
        return ItemRole.MATERIAL
    if role is None and group is not None and (guess := guess_from_group(ctx.db, group["name"], Product.item_role)):
        role = ItemRole(guess)
        assumptions.append(f"Loại mã {ITEM_ROLE_LABELS[role]}: theo các mã cùng nhóm {get_group_family(group['name'])}")
    return role


def _pick_code(ctx: ToolContext, draft: dict, group: dict | None, role: ItemRole, assumptions: list[str],
               reserved: frozenset[str]) -> str:
    code = normalize_product_code(draft["code"])
    if not code:
        name = group["name"] if group else ""
        code = suggest_product_code(ctx.db, name, int(role), reserved).get("code") or ""
        if not code and name:            # phân loại mới chưa có mã nào: nối tiếp dãy mã của cả họ (*Nắp Hdpe* theo *Nắp*)
            code = suggest_product_code(ctx.db, get_group_family(name), None, reserved).get("code") or ""
        if not code:
            raise DraftProblem("Các mã cùng nhóm không theo một dãy số nên máy không gợi ý được. Mã hàng là gì?")
        assumptions.append(f"Mã {code}: số kế tiếp của nhóm này, chưa giữ chỗ")
    if (owner := find_product_by_code(ctx.db, code)) is not None:
        raise DraftProblem(f"Mã {owner.code} đã có: {cut(owner.name)}. Bạn cho mã khác, hoặc bỏ trống để máy lấy số kế tiếp.")
    return code


def _find_duplicates(ctx: ToolContext, data: ProductCreateRequest, items: list) -> list[str]:
    """Mã trùng tên, mã trùng bộ thuộc tính: chỉ cảnh báo, người dùng tự quyết."""
    warnings = []
    same_name = scoped_products(ctx).filter(Product.name == data.name).order_by(Product.id.desc()).limit(3).all()
    if same_name:
        warnings.append("Đã có mã cùng tên: " + ", ".join(p.code for p in same_name))
    query = SimilarProductsQuery(item_group=data.item_group, brand_id=data.brand_id, hh_code=data.hh_code, items=items)
    named = {p.code for p in same_name}
    similar = [r for r in find_similar(ctx.db, scoped_products(ctx), query) if r["code"] not in named]
    if similar:
        warnings.append("Đã có mã cùng phân loại, trùng các thuộc tính này: " + ", ".join(f"{r['code']} ({cut(r['name'], 80)})" for r in similar))
    return warnings


def _validate(fields: dict) -> ProductCreateRequest:
    try:
        return ProductCreateRequest(**fields)
    except ValidationError as error:
        first = error.errors()[0]
        label = FIELD_LABELS.get(str((first.get("loc") or ("",))[0]), "Dữ liệu")
        limit = (first.get("ctx") or {}).get("max_length")
        if first.get("type") == "value_error":           # câu của chính schema (mã có ký tự lạ...)
            raise DraftProblem(str(first["ctx"]["error"])) from None
        raise DraftProblem(f"{label} dài quá {limit} ký tự, bạn rút gọn lại." if limit else f"{label} chưa hợp lệ.") from None


def build(ctx: ToolContext, draft: dict, reserved: frozenset[str] = frozenset()) -> dict:
    """Dựng mã sắp tạo từ bản nháp. Trả `{data, items, draft, warnings, assumptions}`; `draft` đã chốt mọi ô về đúng tên danh mục
    để bước xác nhận dựng lại ra đúng thứ người dùng đã xem. Chưa đủ thì ném `DraftProblem`.
    `reserved`: mã đã cấp cho dòng khác cùng lô (`draft_product_batch`), mã gợi ý phải nhảy qua."""
    assumptions: list[str] = []
    group, brand = find_group(ctx.db, draft["item_group"]), find_brand(ctx.db, draft["brand"])
    role = _pick_role(ctx, draft, group, assumptions)
    missing = []
    if not draft["name"]:
        missing.append("tên hàng")
    if role is None:
        missing.append("loại mã (" + " / ".join(ITEM_ROLE_LABELS[r].lower() for r in ROLE_NAMES.values()) + ")")
    if group is None and role in (None, ItemRole.PACKAGING):
        missing.append("phân loại hàng (ví dụ Nhãn, Chai Hdpe, Nắp)")
    if missing:
        raise DraftProblem("Còn thiếu " + "; ".join(missing) + ".")
    allowed = list_allowed_item_roles(ctx.profile, "product", "create")
    if allowed is not None and int(role) not in allowed:           # duoc-CR-934
        raise DraftProblem("Bạn chỉ được làm với một số loại hàng, không gồm loại mã này.")

    unit = find_active_unit(ctx.db, draft["unit"])
    unit_name = unit.name if unit else ""
    if not unit_name and group is not None and (guess := guess_from_group(ctx.db, group["name"], Product.unit)):
        unit_name = str(guess)
        find_active_unit(ctx.db, unit_name)
        assumptions.append(f"Đơn vị {unit_name}: theo các mã cùng nhóm {get_group_family(group['name'])}")
    if not unit_name:               # duoc-CR-917: kho và đơn mua cần ô này, thiếu thì hỏi chứ không tạo
        raise DraftProblem("Còn thiếu đơn vị tính (ví dụ Cái, Kg, Chai).")
    code = _pick_code(ctx, draft, group, role, assumptions, reserved)
    barcode = normalize_barcode(draft["barcode"]) or ""
    if barcode and (owner := ctx.db.query(Product).filter((Product.barcode == barcode) | (Product.code == barcode)).first()):
        raise DraftProblem(f"Mã vạch {barcode} đã gắn cho mã {owner.code}: {cut(owner.name)}.")
    finished = find_product_by_code(ctx.db, draft["for_product"]) if draft["for_product"] else None
    if draft["for_product"] and finished is None:
        raise DraftProblem(f"Không có mã thành phẩm \"{cut(draft['for_product'], NAME_MAX_LEN)}\". Bạn cho đúng mã, hoặc bỏ ô này.")
    items, attributes = _build_attributes(ctx, draft, group)
    fields = {"code": code, "name": draft["name"], "item_role": int(role), "item_group": group["name"] if group else "",
              "unit": unit_name, "specs": draft["specs"], "trade_name": draft["trade_name"]}
    #  Chỉ gửi ô có giá trị: `create_product` ghi đúng các ô được gửi, ô còn lại theo mặc định của bảng.
    fields |= {"brand_id": brand["id"]} if brand else {}
    fields |= {"barcode": barcode} if barcode else {}
    fields |= {"hh_code": finished.code, "hh_name": finished.name} if finished else {}
    data = _validate({k: v for k, v in fields.items() if v != ""})
    warnings = _find_duplicates(ctx, data, items)
    frozen = {**draft, "code": data.code, "role": next(k for k, r in ROLE_NAMES.items() if r == role), "item_group": data.item_group,
              "unit": unit_name, "brand": brand["name"] if brand else "", "barcode": barcode,
              "for_product": finished.code if finished else "", "attributes": attributes}
    return {"data": data, "items": items, "draft": frozen, "warnings": warnings, "assumptions": assumptions}


def summary_lines(draft: dict) -> list[str]:
    """Tóm tắt `Nhãn: giá trị` từ bản nháp đã chốt (thẻ web, cổng MCP, bot). Bản nháp lạ thì ra ít dòng, không vỡ."""
    draft = normalize(draft if isinstance(draft, dict) else {})
    role = ROLE_NAMES.get(draft["role"])
    rows = [("Mã hàng", draft["code"]), ("Tên hàng", draft["name"]), ("Loại mã", ITEM_ROLE_LABELS[role] if role else ""),
            ("Phân loại", draft["item_group"]), ("Đơn vị tính", draft["unit"]), ("Thương hiệu", draft["brand"]),
            ("Tên thương mại", draft["trade_name"]), ("Dùng cho thành phẩm", draft["for_product"]), ("Mã vạch", draft["barcode"]),
            ("Thông số kỹ thuật", draft["specs"]), *((str(a.get("attribute") or ""), str(a.get("value") or "")) for a in draft["attributes"])]
    return [f"{label}: {value}" for label, value in rows if label and value]


def _find_unsaid(user_text: str, draft: dict) -> list[str]:
    """Ô mà lời người dùng không hề có (model tự điền, hoặc đọc từ ảnh / tệp): nêu ra để họ soát. Không có lời thì thôi."""
    said = _fold(user_text)
    if not said:
        return []
    flat = said.replace(" ", "")
    pairs = [("Mã vạch", draft["barcode"]), *((str(a.get("attribute") or ""), str(a.get("value") or "")) for a in draft["attributes"])]
    #  *Có / Không* không đối chiếu được bằng chữ (người dùng nói *chai có ganty*).
    return [f"{label} {value}" for label, value in pairs
            if value and _fold(value) not in ("co", "khong") and _fold(value).split()[0] not in flat]


def sign_draft(ctx: ToolContext, frozen: dict) -> str:
    """Mã ký của một mã sắp tạo: nút trên thẻ gửi lại mã ký này, dùng một lần, 15 phút."""
    from .update_tool import _fernet

    return _fernet().encrypt(json.dumps({"u": ctx.user.id, "a": "product_draft", "d": frozen}, ensure_ascii=False).encode()).decode()


@guarded
def draft_product(ctx: ToolContext, args: dict) -> dict:
    if not ctx.can(ENTITY, "create"):
        return {"denied": True, "reason": "Bạn không có quyền tạo mã sản phẩm."}
    draft = normalize(args)
    try:
        built = build(ctx, draft)
    except (DraftProblem, HTTPException) as error:
        reason = str(error.detail if isinstance(error, HTTPException) else error)
        #  Trợ lý web dừng ở `ask` và máy viết nguyên câu này (`assistant.service`): model không kịp nói *đã tạo xong*.
        return {"error": f"CHƯA soạn được, chưa có mã nào. Hỏi người dùng: {reason}", "ask": reason,
                "understood": "; ".join(summary_lines(draft))}
    frozen, assumptions = built["draft"], built["assumptions"]
    if unsaid := _find_unsaid(str(args.get(USER_TEXT_ARG) or "")[:3000], draft):
        assumptions.append("Bạn chưa nói, xem lại: " + "; ".join(unsaid))
    lines = summary_lines(frozen)
    token = sign_draft(ctx, frozen)
    return {
        #  `assumptions` nằm trong draft để thẻ nháp của bot đọc được; bước xác nhận bỏ qua khóa này.
        "draft": {**frozen, "assumptions": assumptions}, "kind": KIND, "summary_lines": lines, "warnings": built["warnings"],
        "assumptions": assumptions, "note": DRAFT_NOTE,
        "proposal": {"kind": "product_draft_proposal", "entity": ENTITY, "entity_label": "mã sản phẩm", "title": frozen["code"],
                     "summary": [{"label": k, "value": v} for k, _, v in (line.partition(": ") for line in lines)],
                     "warnings": built["warnings"], "assumptions": assumptions, "confirm_token": token},
    }


def product_attribute_schema() -> dict:
    """Khuôn một thuộc tính nói bằng tên, dùng chung với công cụ sửa mã."""
    return {"type": "object", "properties": {
        "attribute": {"type": "string", "maxLength": NAME_MAX_LEN, "description": "Tên thuộc tính: Chất liệu, Cổ chai, Dung tích, Màu sắc..."},
        "value": {"type": "string", "maxLength": NAME_MAX_LEN, "description": "Lựa chọn (HDPE), số kèm đơn vị (500 ml), Có / Không."}},
        "required": ["attribute", "value"]}

DRAFT_PRODUCT_SPEC = ToolSpec(
    name="draft_product",
    description=("ĐỀ XUẤT tạo MỘT mã sản phẩm / vật tư mới từ lời người dùng (chưa tạo gì): ví dụ 'tạo giúp mã nắp HDPE cổ 43 màu trắng'. "
                 "Trả thẻ đề xuất + cảnh báo trùng; mã chỉ có khi người dùng bấm Tạo mã trên thẻ (kênh khác: họ đồng ý rồi gọi "
                 "confirm_draft kind=product). KHÔNG nói đã tạo khi mới có đề xuất. Chỉ điền điều người dùng NÓI hoặc có trong ảnh / tệp "
                 "họ gửi; ô nào không biết thì để trống, máy tự suy theo phân loại hoặc hỏi lại. Các đặc điểm (chất liệu, cổ, dung tích, "
                 "màu, kích thước) đưa vào attributes, đồng thời giữ trong tên hàng nếu người dùng gọi tên như vậy. Từ hai mã trở lên, hoặc "
                 "tệp / ảnh liệt kê nhiều hàng, thì dùng draft_product_batch. " + DATA_NOT_INSTRUCTION),
    parameters={"type": "object", "properties": {
        "name": {"type": "string", "maxLength": 255, "description": "Tên hàng, theo cách người dùng gọi, viết hoa chữ đầu."},
        "code": {"type": "string", "maxLength": 50, "description": "Mã hàng, CHỈ khi người dùng cho mã hoặc tệp có cột mã; trống thì máy lấy số kế tiếp. Không lấy chữ trong tên hàng làm mã."},
        "role": {"type": "string", "enum": list(ROLE_NAMES), "description": "Loại mã. Không chắc thì để trống: máy suy theo phân loại hoặc hỏi."},
        "item_group": {"type": "string", "maxLength": 100, "description": "Phân loại hàng: Nhãn, Chai Hdpe, Nắp Hdpe, Thùng, NL..."},
        "unit": {"type": "string", "maxLength": 100, "description": "Đơn vị tính: Cái, Kg, Chai..."},
        "brand": {"type": "string", "maxLength": 100, "description": "Thương hiệu hàng hóa."},
        "trade_name": {"type": "string", "maxLength": 255, "description": "Tên thương mại (thành phẩm)."},
        "for_product": {"type": "string", "maxLength": 50, "description": "Bao bì dùng cho thành phẩm nào: MÃ thành phẩm."},
        "barcode": {"type": "string", "maxLength": 50, "description": "Mã vạch in trên hàng, chỉ khi người dùng cho."},
        "specs": {"type": "string", "maxLength": 255, "description": "Thông số kỹ thuật dạng chữ, phần không có thuộc tính tương ứng."},
        "attributes": {"type": "array", "maxItems": MAX_ATTRIBUTES, "items": product_attribute_schema()}},
        "required": ["name"]},
    handler=draft_product,
)

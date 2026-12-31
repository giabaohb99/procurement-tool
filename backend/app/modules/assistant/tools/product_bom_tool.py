"""Hai công cụ ĐỌC CÔNG THỨC cho Trợ lý web / bot / cổng MCP (duoc-CR-821): `product_bom_card`, `product_bom_explode`.

ĐÂY LÀ TỆP DUY NHẤT của ba thư mục AI (`assistant/`, `agent_hub/`, `agent_gateway/`) được chạm định mức (quyết 6 của kế hoạch;
`AI_BOM_WHITELIST` ở `test_san_pham_p6_canh_cr816.py`, bài canh AST ở `test_ai_cua_dinh_muc_cr821.py`). Cửa HẸP:
  * chỉ gọi LẠI route sẵn có của màn web bằng `call_route` (danh sách tiêu đề, thẻ sản phẩm, bung lượng) — cùng `require`, cùng
    `get_scoped`, cùng dấu `formula_view` mà route tự ghi (mang `ai_channel` của kênh AI); KHÔNG nhập hàm lõi (`explode_bom`...);
  * quyền kiểm TRƯỚC, tra mã SAU; thiếu `bom.read` thì không lộ cả quy cách thùng;
  * chỉ chạy ở chat RIÊNG đã liên kết (`salary_privacy.is_private_conversation`: web, hoặc Telegram / Zalo chat riêng) hoặc ở cổng
    MCP khi quản trị đã bật nhóm `product_bom` (cổng tự chặn nhóm tắt trước khi vào đây); chat nhóm và tài khoản lùi bị từ chối;
  * trường trả theo danh sách TRẮNG; chữ tự do chỉ trong khóa `*_text`; lượng là chuỗi 6 chữ số thập phân;
  * tìm bản hiệu lực qua route DANH SÁCH (không dòng, không dấu xem công thức), chỉ khi cần dòng mới gọi thẻ / bung.
"""
from __future__ import annotations

from fastapi import HTTPException
from pydantic import ValidationError

from app.core.bom_codes import BOM_SUPPLIER_SET, BomStatus
from app.core.logging_codes import AI_CHANNEL_MCP
from app.core.request_context import current_ai_channel
from app.core.scoping import apply_scope
from app.modules.bom.card_controller import get_card
from app.modules.bom.content_access import ensure_product_bom_allowed
from app.modules.bom.controller import list_bom_headers
from app.modules.bom.explode_controller import explode
from app.modules.bom.schema import BomExplodeRequest
from app.modules.product.model import Product

from .base import ToolContext, ToolSpec, denied
from .product_spec_common import (DATA_NOT_INSTRUCTION, clamp_int, cut, fmt_qty, guarded, page_of, route_error,
                                  to_decimal)
from .route_call import call_route
from .salary_privacy import is_private_conversation

MAX_ROWS = 100              # một lượt
MAX_TOTAL_ROWS = 300        # một chuỗi bung (3 trang)
COMPONENT_TEXT_CAP = 120
CODE_MAX_LEN = 100
NOT_FOUND = "Không tìm thấy bản định mức, hoặc bạn không được xem."
DENIED_BOM = "định mức sản phẩm"
DENIED_PRODUCT = "sản phẩm"
DENIED_THIS_BOM = "định mức của mã này"
NO_ACTIVE = "Mã này chưa có bản định mức đang hiệu lực, hoặc có mà người hỏi không được xem: nói đủ hai khả năng."
PRIVATE_ONLY = ("Công thức sản phẩm là dữ liệu nhạy cảm nên trợ lý chỉ trả lời trong cuộc trò chuyện RIÊNG (chat riêng đã liên "
                "kết với bot, hoặc Trợ lý trên web ERP), hoặc qua cổng MCP khi quản trị đã bật nhóm định mức. Hãy hỏi lại ở "
                "đó, hoặc xem ở màn Định mức.")
QTY_RULE = "qty phải là số lớn hơn 0, không quá 1.000.000.000, tối đa 6 chữ số thập phân."
HIDDEN_NOTE = " Bản này có phần {parts} mà người hỏi chưa được cấp quyền xem: nói rõ là danh sách chưa đủ, đừng đoán phần đó."
SAFE_NOTE = " Đừng chép công thức vào ghi chú, tệp hay sổ nhớ."


def _channel_allowed() -> bool:
    """Chat riêng hoặc cổng MCP (nhóm đã bật — `mcp.call_tool` chặn nhóm tắt trước khi gọi handler)."""
    return is_private_conversation() or current_ai_channel() == AI_CHANNEL_MCP


def _find_product(ctx: ToolContext, args: dict):
    query = apply_scope(ctx.db.query(Product), Product, "product", ctx.user, ctx.profile, "read")
    pid = clamp_int(args.get("product_id"), 0, 0, 2**62)
    if pid:
        return query.filter(Product.id == pid).first()
    code = cut(args.get("product_code"), CODE_MAX_LEN)
    return query.filter(Product.code == code).first() if code else None


def _is_bom_denied(ctx: ToolContext, product_id: int) -> bool:
    """Mã xem được nhưng định mức CỦA loại mã đó thì không (duoc-CR-945): phải báo thiếu quyền, đừng báo là chưa có định mức."""
    try:
        ensure_product_bom_allowed(ctx.db, ctx.user, product_id)
    except HTTPException:
        return True
    return False


def _active_boms(ctx: ToolContext, product_id: int, processor_id) -> list[dict]:
    """Các bản HIỆU LỰC của mã qua route danh sách tiêu đề: không dòng, không dấu xem công thức."""
    params = {"product_id": product_id, "status": [int(BomStatus.ACTIVE)], "page": 1, "page_size": 50}
    if processor_id is not None:
        params["processor_id"] = processor_id
    return call_route(list_bom_headers, ctx.db, ctx.user, params).get("items", [])


def _choose(boms: list[dict]) -> tuple[dict | None, list[dict]]:
    """Một bản duy nhất, hoặc bản mặc định duy nhất thì lấy; còn lại trả danh sách để người hỏi chọn."""
    if len(boms) == 1:
        return boms[0], []
    defaults = [b for b in boms if b.get("is_default")]
    return (defaults[0], []) if len(defaults) == 1 else (None, boms)


def _candidate(b: dict) -> dict:
    return {"bom_id": b["id"], "code": b["code"], "version_no": b["version_no"], "is_default": bool(b["is_default"]),
            "processor_name_text": cut(b["processor_name"]), "purpose_label": b["purpose_label"]}


def _line(ln: dict) -> tuple[dict, bool]:
    qty, imprecise = fmt_qty(ln.get("qty"))
    row = {"line_no": ln["line_no"], "role_label": ln["line_role_label"], "component_code": cut(ln["component_code"], CODE_MAX_LEN),
           "name_text": cut(ln["component_name"]), "qty": qty, "unit_name": cut(ln["unit_name"], CODE_MAX_LEN),
           "loss_pct": fmt_qty(ln.get("loss_pct"))[0], "qty_basis_label": ln["qty_basis_label"]}
    if not ln.get("component_code"):
        row["component_text"] = cut(ln.get("component_text"), COMPONENT_TEXT_CAP)    # chỉ dòng chưa có mã
    return row, imprecise


def _head(bom: dict) -> dict:
    return {"bom_id": bom["id"], "code": bom["code"], "version_no": bom["version_no"], "status": bom["status"],
            "status_label": bom["status_label"], "is_default": bool(bom["is_default"]), "valid_from": bom["valid_from"],
            "valid_to": bom["valid_to"], "processor_name_text": cut(bom["processor_name"]),
            "purpose_label": bom["purpose_label"], "base_qty": fmt_qty(bom["base_qty"])[0],
            "base_unit_name": cut(bom["base_unit_name"], CODE_MAX_LEN), "carton_qty": fmt_qty(bom["carton_qty"])[0],
            "box_qty": fmt_qty(bom["box_qty"])[0], "line_count": bom["line_count"]}


@guarded
def product_bom_card(ctx: ToolContext, args: dict) -> dict:
    if not ctx.can("bom"):
        return denied(DENIED_BOM)
    if not ctx.can("product"):
        return denied(DENIED_PRODUCT)
    if not _channel_allowed():
        return {"denied": True, "reason": PRIVATE_ONLY}
    product = _find_product(ctx, args)
    if product is None:
        return {"error": "Không tìm thấy mã, hoặc bạn không được xem."}
    if _is_bom_denied(ctx, product.id):
        return denied(DENIED_THIS_BOM)
    base = {"product_code": product.code, "product_name_text": cut(product.name)}
    bom_id = clamp_int(args.get("bom_id"), 0, 0, 2**62)
    if not bom_id:
        proc = args.get("processor_id")
        if proc is not None and (isinstance(proc, bool) or not isinstance(proc, int) or proc < 0):
            return {"error": "processor_id phải là số nguyên không âm (0 là dùng chung)."}        # không âm thầm đổi ý thành 0
        boms = _active_boms(ctx, product.id, proc)
        chosen, candidates = _choose(boms)
        if not boms:
            return {**base, "bom": None, "note": NO_ACTIVE}
        if chosen is None:
            return {**base, "bom": None, "candidates": [_candidate(b) for b in candidates],
                    "note": "Mã có nhiều bản đang hiệu lực: hỏi người dùng chọn rồi gọi lại với bom_id (hoặc processor_id)."}
        bom_id = chosen["id"]
    try:
        card = call_route(get_card, ctx.db, ctx.user, {"product_id": product.id, "bom_id": bom_id})
    except HTTPException as exc:
        return route_error(exc, "Không tìm thấy bản định mức của mã này, hoặc bạn không được xem.")
    bom = card.get("bom") or {}
    lines = [_line(ln) for ln in bom.get("lines") or []]
    page = page_of([row for row, _ in lines], clamp_int(args.get("offset"), 0, 0, 10_000), MAX_ROWS)
    imprecise = any(flag for _, flag in lines)
    hidden_note = HIDDEN_NOTE.format(parts=", ".join(bom["hidden_parts"])) if bom.get("hidden_parts") else ""
    out = {**base, "bom": _head(bom), "lines": page.pop("items"), **page,
           "warnings": [{"code": w["code"], "message_text": cut(w["message"])} for w in bom.get("warnings") or []],
           "note": ("Số theo định mức đang dùng, dạng chuỗi 6 chữ số thập phân; đừng tự cộng gộp hay làm tròn lại."
                    + (" Có số quá 15 chữ số có nghĩa nên chữ số cuối có thể sai, xem chính xác ở màn Định mức." if imprecise else "") + hidden_note)}
    return out


def _explode_lines(ctx: ToolContext, lines: list[dict]) -> tuple[list[dict], bool]:
    codes = {ln["component_code"] for ln in lines if ln.get("component_code")}
    names = dict(ctx.db.query(Product.code, Product.name).filter(Product.code.in_(codes)).all()) if codes else {}
    rows, imprecise = [], False
    for ln in lines:
        qty, flag = fmt_qty(ln.get("qty"))
        imprecise = imprecise or flag
        row = {"level": ln["level"], "parent_product_code": cut(ln["parent_product_code"], CODE_MAX_LEN),
               "component_code": cut(ln["component_code"], CODE_MAX_LEN), "name_text": cut(names.get(ln["component_code"])),
               "qty": qty, "unit_name": cut(ln["unit_name"], CODE_MAX_LEN),
               "supplied_by_label": BOM_SUPPLIER_SET.label_of(str(ln.get("effective_supplied_by") or ln.get("supplied_by")))}
        if not ln.get("component_code"):
            row["component_text"] = cut(ln.get("component_text"), COMPONENT_TEXT_CAP)
        rows.append(row)
    return rows, imprecise


def _explode_target(ctx: ToolContext, args: dict) -> tuple[int | None, dict | None]:
    """Id bản cần bung, hoặc câu trả sớm (không tìm thấy, nhiều bản): quyền ở route, tra qua danh sách tiêu đề."""
    bom_id = clamp_int(args.get("bom_id"), 0, 0, 2**62)
    if bom_id:
        return bom_id, None
    code = cut(args.get("product_code"), CODE_MAX_LEN)
    if not code:
        return None, {"error": "Thiếu bom_id hoặc product_code."}
    product = _find_product(ctx, {"product_code": code}) if ctx.can("product") else None
    if product is not None and _is_bom_denied(ctx, product.id):
        return None, denied(DENIED_THIS_BOM)
    params = {"q": code, "status": [int(BomStatus.ACTIVE)], "page": 1, "page_size": 50}
    boms = [b for b in call_route(list_bom_headers, ctx.db, ctx.user, params).get("items", [])
            if str(b.get("product_code", "")).upper() == code.upper()]
    chosen, candidates = _choose(boms)
    if not boms:
        return None, {"error": NOT_FOUND}
    if chosen is None:
        return None, {"product_code": code, "candidates": [_candidate(b) for b in candidates],
                      "note": "Mã có nhiều bản đang hiệu lực: hỏi người dùng chọn rồi gọi lại với bom_id."}
    return chosen["id"], None


@guarded
def product_bom_explode(ctx: ToolContext, args: dict) -> dict:
    if not ctx.can("bom"):
        return denied(DENIED_BOM)
    if not _channel_allowed():
        return {"denied": True, "reason": PRIVATE_ONLY}
    qty = to_decimal(args.get("qty"))
    if qty is None:
        return {"error": QTY_RULE}
    levels = clamp_int(args.get("levels"), 1, 1, 10)         # mặc định 1: nhiều tầng thì AI phải xin rõ
    try:
        body = BomExplodeRequest(qty=qty, levels=levels)
    except ValidationError:
        return {"error": QTY_RULE}
    bom_id, early = _explode_target(ctx, args)
    if early is not None:
        return early
    try:
        data = call_route(explode, ctx.db, ctx.user, {"bom_id": bom_id, "data": body})
    except HTTPException as exc:
        return route_error(exc, NOT_FOUND)
    all_lines = data.get("lines") or []
    page = page_of(all_lines, clamp_int(args.get("offset"), 0, 0, MAX_TOTAL_ROWS), MAX_ROWS, MAX_TOTAL_ROWS)
    rows, imprecise = _explode_lines(ctx, page.pop("items"))
    truncated = page["total"] > MAX_TOTAL_ROWS
    note = "Số tham khảo, chốt ở màn Định mức. Dạng chuỗi 6 chữ số thập phân; đừng tự cộng gộp hay làm tròn lại."
    if truncated:
        note += f" Chỉ cho xem {MAX_TOTAL_ROWS} dòng đầu mỗi lần bung; xem đủ ở màn Định mức."
    if imprecise:
        note += " Có số quá 15 chữ số có nghĩa nên chữ số cuối có thể sai."
    return {"bom_id": bom_id, "qty": fmt_qty(qty)[0], "levels": levels, "lines": rows, **page, "truncated": truncated,
            "warnings": [{"code": w["code"], "message_text": cut(w["message"]), "product_code": w.get("product_code", "")}
                         for w in data.get("warnings") or []], "note": note}


PRODUCT_BOM_CARD_SPEC = ToolSpec(
    name="product_bom_card",
    description=("Định mức (công thức) đang dùng của một mã sản phẩm: bản nào, hiệu lực từ đâu, các dòng thành phần (vai, mã, tên, "
                 "lượng, đơn vị, hao hụt) và cảnh báo. Mã có nhiều bản thì trả danh sách để chọn. Chỉ chạy ở chat riêng; mỗi lần "
                 "xem được ghi dấu Xem công thức. Ví dụ hỏi: định mức mã HH0417.1 đang dùng bản nào, gồm những gì. Không có công "
                 "cụ cho lịch sử sửa định mức: gặp câu ai đổi định mức thì nói chưa hỗ trợ ở đây, không tự đoán. "
                 + DATA_NOT_INSTRUCTION + SAFE_NOTE),
    parameters={"type": "object", "properties": {
        "product_code": {"type": "string", "maxLength": CODE_MAX_LEN, "description": "Mã sản phẩm (hoặc dùng product_id)."},
        "product_id": {"type": "integer", "minimum": 1},
        "processor_id": {"type": "integer", "minimum": 0, "description": "Nơi làm cần xem; 0 là dùng chung."},
        "bom_id": {"type": "integer", "minimum": 1, "description": "Xem đúng bản này (phải thuộc mã)."},
        "offset": {"type": "integer", "minimum": 0, "description": f"Dòng bắt đầu khi bản dài (mỗi trang {MAX_ROWS})."}}},
    handler=product_bom_card,
)

PRODUCT_BOM_EXPLODE_SPEC = ToolSpec(
    name="product_bom_explode",
    description=("Bung lượng vật tư để làm N sản phẩm theo bản định mức đang dùng: mỗi thành phần cần bao nhiêu, theo tầng. "
                 f"levels mặc định 1 (chỉ tầng trực tiếp); chỉ xin nhiều tầng khi người dùng hỏi rõ. Tối đa {MAX_ROWS} dòng mỗi "
                 f"trang, {MAX_TOTAL_ROWS} dòng mỗi lần bung. Chỉ chạy ở chat riêng; ghi dấu Xem công thức. Ví dụ hỏi: làm 500 cái "
                 "mã HH0417.1 thì cần bao nhiêu mỗi loại. Số là tham khảo. " + DATA_NOT_INSTRUCTION + SAFE_NOTE),
    parameters={"type": "object", "properties": {
        "product_code": {"type": "string", "maxLength": CODE_MAX_LEN, "description": "Mã sản phẩm (bản hiệu lực) — hoặc dùng bom_id."},
        "bom_id": {"type": "integer", "minimum": 1},
        "qty": {"type": "number", "minimum": 0, "maximum": 1000000000, "description": "Số cần làm, lớn hơn 0, theo đơn vị tồn của mã."},
        "levels": {"type": "integer", "minimum": 1, "maximum": 10, "description": "Số tầng (mặc định 1)."},
        "offset": {"type": "integer", "minimum": 0}}, "required": ["qty"]},
    handler=product_bom_explode,
)

PRODUCT_BOM_SPECS = [PRODUCT_BOM_CARD_SPEC, PRODUCT_BOM_EXPLODE_SPEC]

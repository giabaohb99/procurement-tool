"""Hai công cụ ĐỌC dữ liệu gốc sản phẩm cho Trợ lý web / bot / cổng MCP (duoc-CR-821): đổi mã nhà cung cấp, tình trạng pháp lý.

  * `supplier_item_resolve` — mã bên nhà cung cấp <-> mã của mình (cặp mã đã duyệt, duoc-CR-815).
  * `product_legal_status`  — tên pháp lý, hồ sơ, giấy tờ của một mã, hoặc các giấy sắp hết hạn (duoc-CR-812).

Không công thức, không chạm định mức (định mức ở `product_bom_tool.py`, tệp DUY NHẤT được phép). Gác quyền TRƯỚC, tra mã SAU:
`bom.read` HOẶC `supplier.read` (cặp mã, như màn), `legal_name.read` (pháp lý). Mã ngoài phạm vi và mã không có cùng một câu.
Trường trả theo danh sách TRẮNG: bỏ tên người duyệt, ghi chú cặp; chữ tự do chỉ đi trong khóa `*_text`, cắt 200 ký tự.
"""
from __future__ import annotations

from datetime import date

from app.core import legal_codes as lc
from app.core import supplier_code_codes as sc
from app.core.vn_time import vn_today
from app.core.product_codes import STOCK_CONDITION_SET
from app.core.scoping import apply_scope
from app.modules.legal_name.check_controller import LegalCheckRequest, check_legal_status
from app.modules.legal_name.document_controller import list_expiring_legal_documents
from app.modules.legal_name.model import LegalName
from app.modules.product.model import Product
from app.modules.product_supplier_code.controller import list_product_supplier_codes
from app.modules.product_supplier_code.resolve import SupplierItemMatch, resolve_supplier_items
from app.modules.product_supplier_code.scope import pick_read_entity
from app.modules.supplier.model import Supplier

from .base import ToolContext, ToolSpec, denied
from .product_spec_common import (DATA_NOT_INSTRUCTION, clamp_int, cut, fmt_exact, guarded, page_of)
from .route_call import call_route

MAX_ITEMS = 50                  # trần mã một lượt chiều to_ours (hàm lõi chịu 500)
MAX_ITEMS_THEIRS = 20           # chiều to_theirs đi từng mã qua route danh sách
PAGE = 25
CODE_MAX_LEN = 100
NOT_FOUND = "Không tìm thấy, hoặc bạn không được xem."
AFFECTED_CAP = 1000
#  `to_ours` gọi hàm lõi (không qua `require`) nên tự gác: một trong hai khóa như màn.
DENIED_PAIR = "mã nhà cung cấp (cần quyền xem định mức hoặc nhà cung cấp)"
DENIED_LEGAL = "tên pháp lý và giấy tờ pháp lý của sản phẩm"


def _find_product(ctx: ToolContext, code: str):
    query = apply_scope(ctx.db.query(Product), Product, "product", ctx.user, ctx.profile, "read")
    return query.filter(Product.code == code).first()


def _find_supplier(ctx: ToolContext, args: dict, entity: str):
    query = apply_scope(ctx.db.query(Supplier), Supplier, entity, ctx.user, ctx.profile, "read")
    sid = clamp_int(args.get("supplier_id"), 0, 0, 2**62)
    if sid:
        return query.filter(Supplier.id == sid).first()
    code = cut(args.get("supplier_code"), CODE_MAX_LEN)
    return query.filter(Supplier.code == code).first() if code else None


def _item_inputs(raw, cap: int) -> list[tuple[str, int]]:
    """`items` thành [(mã, tình trạng hàng)]: nhận chuỗi trơn hoặc {code, stock_condition} (mã PHẢI là chuỗi); mã trùng, rỗng, quá dài
    bị bỏ. Duyệt tối đa `cap * 10` phần tử đầu và dừng khi đủ `cap` (rà mã N-1: trước đây quét cả thân yêu cầu rồi mới cắt, bậc hai)."""
    out: list[tuple[str, int]] = []
    seen: set[tuple[str, int]] = set()
    for entry in (raw[:cap * 10] if isinstance(raw, list) else []):
        if len(out) >= cap:
            break
        code = entry.get("code") if isinstance(entry, dict) else entry
        if not isinstance(code, str):
            continue
        cond = clamp_int(entry.get("stock_condition") if isinstance(entry, dict) else 1, 1, 0, 99)
        key = (cut(code, CODE_MAX_LEN), cond)
        if key[0] and key not in seen:
            seen.add(key)
            out.append(key)
    return out


def _match_row(code: str, match: SupplierItemMatch) -> dict:
    return {"supplier_item_code_text": code, "result": "matched", "product_code": cut(match.product_code, CODE_MAX_LEN),
            "name_text": cut(match.product_name), "stock_unit_name": cut(match.stock_unit_name, CODE_MAX_LEN),
            "supplier_unit_name": cut(match.supplier_unit_name, CODE_MAX_LEN), "conversion_factor": fmt_exact(match.conversion_factor),
            "stock_condition": match.stock_condition,
            "stock_condition_label": STOCK_CONDITION_SET.label_of(str(match.stock_condition))}


def _to_ours(ctx: ToolContext, supplier: Supplier, pairs: list[tuple[str, int]]) -> list[dict]:
    resolved = resolve_supplier_items(ctx.db, supplier.id, pairs)
    rows = []
    for code, cond in pairs:
        hit = resolved.get((code, cond))
        if isinstance(hit, SupplierItemMatch):
            rows.append(_match_row(code, hit))
        else:
            rows.append({"supplier_item_code_text": code, "result": getattr(hit, "reason", "not_found"),
                         "message": getattr(hit, "message", "Chưa có cặp mã hiệu lực cho mã bên họ này")})
    return rows


def _product_id_of(ctx: ToolContext, code: str) -> int | None:
    """Id của mã theo ĐÚNG mã (danh mục dùng chung PUBLIC); chỉ để lọc chính xác route cặp mã — dữ liệu trả vẫn đi qua route đã gác
    `bom.read` / `supplier.read`, nên mã có hay không cũng cùng một kết quả `not_found` với người thiếu quyền."""
    row = ctx.db.query(Product.id).filter(Product.code == code).first()
    return int(row[0]) if row else None


def _to_theirs(ctx: ToolContext, supplier: Supplier, codes: list[tuple[str, int]]) -> list[dict]:
    """Mã của mình -> mã bên họ: một lần gọi route danh sách cặp mã cho mỗi mã, lọc CHÍNH XÁC theo `product_id` (không theo `q`: tiền tố
    trang 50 có thể đẩy mã đúng ra ngoài — rà mã N-3). Trả mọi tình trạng hàng của cặp đã duyệt, kèm nhãn."""
    rows = []
    for code, _cond in codes:
        pid = _product_id_of(ctx, code)
        found = []
        if pid is not None:
            data = call_route(list_product_supplier_codes, ctx.db, ctx.user,
                              {"supplier_id": supplier.id, "product_id": pid, "status": [int(sc.SupplierCodeStatus.APPROVED)],
                               "page": 1, "page_size": 50})
            found = [{"supplier_item_code_text": cut(p["supplier_item_code"], CODE_MAX_LEN),
                      "supplier_unit_name": cut(p["supplier_unit_name"], CODE_MAX_LEN),
                      "conversion_factor": fmt_exact(p["conversion_factor"]), "stock_condition": p["stock_condition"],
                      "stock_condition_label": p["stock_condition_label"], "is_default": bool(p["is_default"]),
                      "name_text": cut(p["supplier_item_name"])} for p in data.get("items", [])]
        rows.append({"product_code": code, "result": "matched" if found else "not_found", "pairs": found,
                     **({} if found else {"message": "Chưa có cặp mã hiệu lực cho mã này ở nhà cung cấp này"})})
    return rows


@guarded
def supplier_item_resolve(ctx: ToolContext, args: dict) -> dict:
    if not (ctx.can("bom") or ctx.can("supplier")):
        return denied(DENIED_PAIR)
    direction = "to_theirs" if str(args.get("direction") or "").strip().lower() == "to_theirs" else "to_ours"
    supplier = _find_supplier(ctx, args, pick_read_entity(ctx.db, ctx.user))
    if supplier is None:
        return {"error": NOT_FOUND}
    pairs = _item_inputs(args.get("items"), MAX_ITEMS if direction == "to_ours" else MAX_ITEMS_THEIRS)
    if not pairs:
        return {"error": "Thiếu danh sách mã (items)."}
    rows = _to_ours(ctx, supplier, pairs) if direction == "to_ours" else _to_theirs(ctx, supplier, pairs)
    out = page_of(rows, clamp_int(args.get("offset"), 0, 0, MAX_ITEMS), PAGE)
    out.update(direction=direction, supplier_code=cut(supplier.code, CODE_MAX_LEN), supplier_name_text=cut(supplier.name),
               note=("Lượng của mình = lượng bên họ x hệ số (conversion_factor). Chỉ dùng cặp mã ĐANG HIỆU LỰC. "
                     "matched là đổi được; pending_only, not_found, ambiguous kèm câu giải thích ở message. to_theirs trả mọi tình trạng hàng."))
    return out


def _legal_documents(docs: list[dict]) -> list[dict]:
    today = vn_today()        # giờ Việt Nam như `expiry_service` (container chạy UTC: 00:00 đến 06:59 giờ VN lệch một ngày)
    out = []
    for d in docs:
        valid_to = d.get("valid_to")
        days_left = (date.fromisoformat(valid_to) - today).days if valid_to else None
        out.append({"doc_type_label": lc.LEGAL_DOC_TYPE_SET.label_of(str(d.get("doc_type"))), "doc_no_text": cut(d.get("doc_no"), 100),
                    "valid_to": valid_to, "days_left": days_left, "is_renewing": bool(d.get("is_renewing")),
                    "is_perpetual": bool(d.get("is_perpetual")), "state_label": d.get("state_label", "")})
    return out


def _legal_of_product(ctx: ToolContext, code: str) -> dict:
    product = _find_product(ctx, code)
    if product is None:
        return {"error": NOT_FOUND}
    checks = call_route(check_legal_status, ctx.db, ctx.user, {"data": LegalCheckRequest(product_ids=[product.id], detail=True)})
    check = checks.get(str(product.id)) or {}
    name = ctx.db.get(LegalName, product.legal_name_id) if product.legal_name_id else None
    records = [{"legal_name_text": cut(r.get("legal_name")), "legal_name_code": cut(r.get("legal_name_code"), CODE_MAX_LEN), "biz_status_label": lc.LEGAL_BIZ_STATUS_SET.label_of(str(r.get("biz_status"))),
                "state_label": r.get("state_label", ""), "applies": bool(r.get("applies")),
                "documents": _legal_documents(r.get("documents") or [])} for r in check.get("records") or []]
    return {"product_code": product.code, "legal_name_text": cut(name.name) if name else "",
            "legal_name_code": cut(name.code, CODE_MAX_LEN) if name else "", "display": check.get("display"), "label": check.get("label", ""),
            "warning_text": cut(check.get("warning"), 400), "records": records, "total": len(records), "has_more": False,
            "note": "label và warning_text là tình trạng pháp lý hiện hành của mã, tính như màn Thẻ sản phẩm. Một mã có thể gắn nhiều pháp lý: mỗi dòng records là hồ sơ của một pháp lý."}


def _legal_expiring(ctx: ToolContext, args: dict) -> dict:
    days = clamp_int(args.get("expiring_within_days"), 60, 1, 365)
    offset = clamp_int(args.get("offset"), 0, 0, 10_000)
    start = (offset // PAGE) * PAGE
    data = call_route(list_expiring_legal_documents, ctx.db, ctx.user,
                      {"within_days": days, "page": start // PAGE + 1, "size": PAGE, "only_in_business": True})
    items = [{"legal_name_text": cut(r["legal_name"]), "legal_name_code": cut(r["legal_name_code"], CODE_MAX_LEN),
              "record_no": r["record_no"], "doc_type_label": r["doc_type_label"], "doc_no_text": cut(r["doc_no"], 100),
              "valid_to": r["valid_to"], "days_left": r["days_left"], "state_label": r["state_label"],
              "is_renewing": bool(r["is_renewing"]),
              "affected_products": min(int(r["affected_products"] or 0), AFFECTED_CAP)} for r in data.get("items", [])]
    total = int(data.get("total") or 0)
    items = items[offset - start:]            # offset không chia hết cho trang: bỏ phần đã trả, không lặp dòng
    out = {"within_days": days, "total": total, "offset": offset, "returned": len(items), "has_more": start + PAGE < total,
           "items": items, "note": "Giấy còn hiệu lực tới hạn, đang gia hạn hoặc đã hết hạn; không kể giấy thiếu ngày."}
    if out["has_more"]:
        out["next_offset"] = start + PAGE
    return out


@guarded
def product_legal_status(ctx: ToolContext, args: dict) -> dict:
    if not ctx.can("legal_name"):
        return denied(DENIED_LEGAL)
    code = cut(args.get("product_code"), CODE_MAX_LEN)
    return _legal_of_product(ctx, code) if code else _legal_expiring(ctx, args)


_ITEM = {"type": "object", "properties": {"code": {"type": "string", "maxLength": CODE_MAX_LEN},
                                           "stock_condition": {"type": "integer", "minimum": 1, "maximum": 4,
                                                               "description": "1 thường (mặc định), 2 lỗi, 3 thu hồi, 4 chờ kiểm (tra như 1)."}},
         "required": ["code"]}

SUPPLIER_ITEM_RESOLVE_SPEC = ToolSpec(
    name="supplier_item_resolve",
    description=("Đổi mã hàng giữa nhà cung cấp và công ty: to_ours = mã P-123 của nhà cung cấp A là mã nào của mình; "
                 "to_theirs = mã của mình là mã nào bên nhà cung cấp A. Kèm đơn vị, hệ số đổi (lượng của mình = lượng bên họ x "
                 "hệ số), tình trạng hàng. Chỉ cặp mã đang hiệu lực. Ví dụ hỏi: mã P-123 bên NCC01 là mã nào của mình. "
                 + DATA_NOT_INSTRUCTION),
    parameters={"type": "object", "properties": {
        "supplier_code": {"type": "string", "maxLength": CODE_MAX_LEN, "description": "Mã nhà cung cấp (hoặc dùng supplier_id)."},
        "supplier_id": {"type": "integer", "minimum": 1},
        "direction": {"type": "string", "enum": ["to_ours", "to_theirs"], "description": "Mặc định to_ours."},
        "items": {"type": "array", "maxItems": MAX_ITEMS, "items": _ITEM,
                  "description": f"Mã cần đổi, tối đa {MAX_ITEMS} (to_theirs: {MAX_ITEMS_THEIRS}); nhận cả chuỗi trơn."},
        "offset": {"type": "integer", "minimum": 0}}, "required": ["items"]},
    handler=supplier_item_resolve,
)

PRODUCT_LEGAL_STATUS_SPEC = ToolSpec(
    name="product_legal_status",
    description=("Tình trạng pháp lý của sản phẩm: truyền product_code để xem tên pháp lý, hồ sơ, giấy tờ (số, hạn, còn bao nhiêu "
                 "ngày) và nhãn pháp lý hiện hành; không truyền mã mà truyền expiring_within_days để liệt kê giấy sắp hết hạn "
                 "(mặc định 60 ngày). Ví dụ hỏi: tên pháp lý của mã HH0417.1, giấy nào sắp hết hạn. " + DATA_NOT_INSTRUCTION),
    parameters={"type": "object", "properties": {
        "product_code": {"type": "string", "maxLength": CODE_MAX_LEN},
        "expiring_within_days": {"type": "integer", "minimum": 1, "maximum": 365, "description": "Mặc định 60."},
        "offset": {"type": "integer", "minimum": 0}}},
    handler=product_legal_status,
)

PRODUCT_MASTER_SPECS = [SUPPLIER_ITEM_RESOLVE_SPEC, PRODUCT_LEGAL_STATUS_SPEC]

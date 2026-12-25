"""Hai công cụ ĐỌC Kho cho Trợ lý web / bot / cổng MCP (bao-CR-810, plan `doc/erp/kho/plans/261223-cong-cu-ai-kho` bản 0.3).

  * `stock_serial_lookup` — một số seri đang ở đâu: dòng sổ seri + lịch sử từng lần vào ra. Gọi lại `GET /api/stock/serials` và
    `/serials/{id}/history` (quyền `stock.read`, phạm vi như khối Số seri ở chi tiết mã; phiếu ngoài `stock_doc.read` chỉ còn số, ngày, loại).
  * `stock_item_detail` — chi tiết một mã: thông tin sản phẩm, tồn từng kho / ngăn, lô và hạn dùng, seri, phiếu vào ra trong kỳ.
    Gọi lại `GET /api/stock/items/{code}` (quyền `stock.read`, tiền che theo `stock_value.read`); lô lấy từ
    `stock_matrix.sub_rows(..., by_stock_line=1)` như hộp chọn dòng chuyển hủy (plan mục 14.1 K3), không câu truy vấn mới.

Không viết câu đọc tồn / seri riêng: mọi số đi qua đúng hàm của màn. Ngoài phạm vi và không có cùng một câu.
"""
from __future__ import annotations

from urllib.parse import quote

from app.core.product_codes import STOCK_CONDITION_SET
from app.core.stock_codes import STOCK_DOC_TYPE_LABELS, StockSerialStatus
from app.modules.product.model import Product, ProductBrand

from .base import ToolContext, ToolSpec, denied
from .product_spec_common import DATA_NOT_INSTRUCTION, clamp_int, cut, guarded
from .route_call import call_route

NOT_FOUND_SERIAL = "Không thấy số seri này trong phạm vi kho bạn được xem."
NOT_FOUND_ITEM = "Không thấy mã hàng này."
DENIED_STOCK = "tồn kho, số seri (cần quyền xem tồn kho)"
CODE_MAX_LEN = 50
SERIAL_MAX_LEN = 80
EXACT_CAP = 5                  # số seri trùng đúng tối đa (một số có thể trùng ở nhiều mã)
PREFIX_CAP = 10
HISTORY_DEFAULT, HISTORY_MAX = 20, 50
MOVES_DEFAULT, MOVES_MAX = 30, 100
PO_CAP = 10
SUGGEST_CAP = 5
_DOC_TYPE = {int(k): v for k, v in STOCK_DOC_TYPE_LABELS.items()}


def _serial_route():
    from app.modules.stock import serial_controller

    return serial_controller


def _doc_url(doc_id) -> str:
    return f"/inventory/docs/{int(doc_id)}" if doc_id else ""


def _brand_names(ctx: ToolContext, ids) -> dict:
    ids = {int(i) for i in ids if i}
    return dict(ctx.db.query(ProductBrand.id, ProductBrand.name).filter(ProductBrand.id.in_(ids)).all()) if ids else {}


def _serial_brands(ctx: ToolContext, rows: list[dict]) -> dict:
    """Thương hiệu của từng dòng sổ seri: seri còn trong kho đọc ở sổ; seri đã ra thì sổ xóa trống, lấy ở dòng phiếu gần nhất
    (như `serial_lookup.matched_items`)."""
    from app.modules.stock.model import StockDocLine, StockSerial

    ids = [int(r["id"]) for r in rows]
    if not ids:
        return {}
    found = ctx.db.query(StockSerial.id, StockSerial.brand_id, StockSerial.last_doc_line_id).filter(StockSerial.id.in_(ids)).all()
    line_ids = {line for _, brand, line in found if brand is None and line}
    line_brands = (dict(ctx.db.query(StockDocLine.id, StockDocLine.brand_id).filter(StockDocLine.id.in_(line_ids)).all())
                   if line_ids else {})
    brand_of = {sid: (brand if brand is not None else line_brands.get(line)) for sid, brand, line in found}
    names = _brand_names(ctx, brand_of.values())
    return {sid: names.get(b, "") for sid, b in brand_of.items()}


def _serial_url(row: dict) -> str:
    """Màn Số seri đã gỡ (24/12/2026): mở chi tiết mã có ô seri, mọi thương hiệu; khối Số seri của mã ghim seri đó lên đầu."""
    code = quote(str(row.get("product_code") or ""), safe="")
    serial = quote(str(row.get("serial_no") or ""), safe="")
    return f"/inventory/items/{code}?serial={serial}" if code else f"/inventory/lookup?q={serial}"


def _serial_row(row: dict, brand_name: str) -> dict:
    status = int(row.get("status") or 0)
    out = {"serial_no": cut(row.get("serial_no"), SERIAL_MAX_LEN), "product_code": row.get("product_code") or "",
           "product_name_text": cut(row.get("product_name")), "brand_name": brand_name, "lot_no": row.get("lot_no") or "",
           "status": status, "status_label": row.get("status_label") or "", "company_id": row.get("company_id"),
           "site_name": row.get("site_name") or "", "warehouse_name": row.get("warehouse_name") or "",
           "last_doc_code": row.get("last_doc_code") or "", "last_doc_date": row.get("last_doc_date"),
           "last_doc_url": _doc_url(row.get("last_doc_id")), "last_partner_name_text": cut(row.get("last_partner_name")),
           "url": _serial_url(row)}
    if status == int(StockSerialStatus.OUT):
        out["note"] = "Seri đã ra khỏi kho; xem phiếu gần nhất."
    elif status == int(StockSerialStatus.NOT_IN):
        out["note"] = "Seri có trong sổ nhưng chưa nhập kho (phiếu nhập của seri đã hủy)."
    return out


def _history(ctx: ToolContext, serial_id: int, limit: int, offset: int) -> dict:
    data = call_route(_serial_route().get_serial_history, ctx.db, ctx.user, {"serial_id": serial_id})
    items = []
    for h in data.get("items") or []:
        seen = bool(h.get("in_scope"))
        entry = {"doc_code": h.get("doc_code") or "", "doc_type_label": _DOC_TYPE.get(int(h.get("doc_type") or 0), ""),
                 "doc_date": h.get("doc_date"), "cancelled": bool(h.get("cancelled")), "is_reversal": bool(h.get("is_reversal")),
                 "in_scope": seen}
        if seen:
            entry.update({"from_warehouse_name": h.get("from_warehouse_name") or "",
                          "to_warehouse_name": h.get("to_warehouse_name") or "",
                          "partner_name_text": cut(h.get("partner_name")), "created_by_name": h.get("created_by_name") or "",
                          "url": _doc_url(h.get("doc_id"))})
        items.append(entry)
    chunk = items[offset:offset + limit]
    out = {"total": len(items), "offset": offset, "returned": len(chunk), "has_more": offset + len(chunk) < len(items),
           "items": chunk}
    if out["has_more"]:
        out["next_offset"] = offset + len(chunk)
    return out


@guarded
def stock_serial_lookup(ctx: ToolContext, args: dict) -> dict:
    from app.modules.stock.serial_service import normalize_serial, serial_key

    if not ctx.can("stock"):
        return denied(DENIED_STOCK)
    text = normalize_serial(cut(args.get("serial"), SERIAL_MAX_LEN))
    if not text:
        return {"error": "Thiếu số seri cần tra."}
    params = {"q": text, "page": 1, "page_size": 50}
    code = cut(args.get("product_code"), CODE_MAX_LEN)
    if code:
        pid = ctx.db.query(Product.id).filter(Product.code == code).scalar()
        if pid is None:
            return {"error": NOT_FOUND_SERIAL}
        params["product_id"] = int(pid)
    lister = _serial_route().list_serials
    rows = call_route(lister, ctx.db, ctx.user, params).get("items") or []
    exact = [r for r in rows if serial_key(r.get("serial_no") or "") == serial_key(text)]
    if not exact:
        #  Route bỏ số *Chưa nhập* khi không lọc trạng thái: tra thêm để nói được "có trong sổ nhưng chưa nhập kho".
        not_in = call_route(lister, ctx.db, ctx.user, {**params, "status": int(StockSerialStatus.NOT_IN)}).get("items") or []
        exact = [r for r in not_in if serial_key(r.get("serial_no") or "") == serial_key(text)]
    limit = clamp_int(args.get("history_limit"), HISTORY_DEFAULT, 1, HISTORY_MAX)
    offset = clamp_int(args.get("offset"), 0, 0, 100_000)
    if exact:
        exact = exact[:EXACT_CAP]
        brands = _serial_brands(ctx, exact)
        items = [{**_serial_row(r, brands.get(int(r["id"]), "")), "history": _history(ctx, int(r["id"]), limit, offset)}
                 for r in exact]
        note = ("Mỗi dòng history là một phiếu đã xác nhận có seri này, mới nhất trước; in_scope = false là phiếu ngoài phạm vi "
                "xem của bạn, chỉ còn số, ngày, loại.")
        if len(exact) > 1:
            note += " Cùng một số seri có ở nhiều mã hàng: hỏi lại người dùng mã nào, hoặc truyền product_code."
        return {"match": "exact", "total": len(items), "items": items, "note": note + " " + DATA_NOT_INSTRUCTION}
    prefix = [r for r in rows if serial_key(r.get("serial_no") or "").startswith(serial_key(text))][:PREFIX_CAP]
    if not prefix:
        return {"match": "none", "total": 0, "items": [], "note": NOT_FOUND_SERIAL}
    brands = _serial_brands(ctx, prefix)
    return {"match": "prefix", "total": len(prefix), "items": [_serial_row(r, brands.get(int(r["id"]), "")) for r in prefix],
            "note": ("Không có số trùng đúng; đây là các số bắt đầu bằng chuỗi đã gõ. Hỏi lại người dùng số nào rồi tra lại để xem "
                     "lịch sử. " + DATA_NOT_INSTRUCTION)}


# ── Chi tiết một mã ───────────────────────────────────────────────────────────────────────────────────────────────────

def _site_id(ctx: ToolContext, code: str) -> int:
    from .erp_read_tool import _stock_site_id

    return _stock_site_id(ctx, code)


def _brand_param(ctx: ToolContext, raw) -> int | None:
    """`brand_code` thành `brand_id` của route: `none` là hàng chưa có thương hiệu (0); mã sai thì -1 (không khớp gì)."""
    text = cut(raw, CODE_MAX_LEN)
    if not text:
        return None
    if text.casefold() in ("none", "0", "chua co"):
        return 0
    found = ctx.db.query(ProductBrand.id).filter(ProductBrand.code == text).scalar()
    return int(found) if found is not None else -1


def _product_info(ctx: ToolContext, product: Product, head: dict) -> dict:
    from app.modules.catalog.model import Unit

    unit = ctx.db.get(Unit, product.stock_unit_id) if product.stock_unit_id else None
    brand = ctx.db.get(ProductBrand, product.brand_id) if product.brand_id else None
    return {"code": product.code, "name_text": cut(product.name), "item_role": int(product.item_role or 0),
            "item_role_label": product.item_role_label, "group_name": head.get("group_name") or "",
            "unit_name": unit.name if unit is not None else "", "brand_name": brand.name if brand else "",
            "legal_name_text": cut(product.legal_name), "biz_status_label": product.biz_status_label,
            "design_status_label": product.design_status_label, "legal_status_label": product.legal_status_label,
            "is_stock_item": bool(product.is_stock_item),
            #  Kiểm dev 24/12 A5 và lượt 8 L8-5: còn khóa `track_lot` thì model vẫn chép nguyên *(track_lot: false)* vào câu
            #  trả lời dù đã có nhãn; nay chỉ đưa nhãn lời thường.
            "lot_tracking_label": "Mã theo dõi lô" if product.track_lot else "Mã không theo dõi lô",
            "shelf_life_days": product.shelf_life_days, "is_active": bool(product.is_active)}


def _lots(ctx: ToolContext, product: Product, params: dict, site_id: int | None) -> list[dict]:
    """Tồn theo lô (plan mục 14.1 K3): đúng hàm màn chọn dòng chuyển hủy, tách theo dòng tồn; chỉ dòng có lô."""
    from app.core.auth import get_perm_profile
    from app.modules.stock import stock_matrix

    viewer = stock_matrix.Viewer.of(ctx.db, ctx.user, get_perm_profile(ctx.db, ctx.user))
    rows = stock_matrix.sub_rows(viewer, {**params, "by_stock_line": "1"}, product_ids={product.id}, site_id=site_id)
    out = [{"site_name": r["site_name"], "sub_name": r["sub_name"], "brand_name": r.get("brand_name") or "",
            "company_id": r["company_id"], "lot_no": r["lot_code"],
            "exp_date": r["exp_date"].isoformat() if r["exp_date"] else None,      # kết quả công cụ phải JSON được
            "condition_label": STOCK_CONDITION_SET.label_of(str(r["condition"] or 1)), "qty": float(r["qty"])}
           for r in rows if r.get("lot_id") and r["qty"]]
    out.sort(key=lambda r: (r["exp_date"] is None, r["exp_date"] or "", r["lot_no"]))
    return out


def _suggest(ctx: ToolContext, code: str) -> list[dict]:
    like = f"%{code.replace('%', '').replace('_', '')}%"
    rows = (ctx.db.query(Product.code, Product.name).filter((Product.code.like(like)) | (Product.name.like(like)))
            .order_by(Product.code).limit(SUGGEST_CAP).all())
    return [{"code": c, "name_text": cut(n)} for c, n in rows]


@guarded
def stock_item_detail(ctx: ToolContext, args: dict) -> dict:
    from fastapi import HTTPException

    from app.modules.stock import warehouse_controller

    if not ctx.can("stock"):
        return denied(DENIED_STOCK)
    code = cut(args.get("code"), CODE_MAX_LEN)
    if not code:
        return {"error": "Thiếu mã hàng."}
    product = ctx.db.query(Product).filter(Product.code == code).first()
    if product is None:
        hints = _suggest(ctx, code)
        return {"error": NOT_FOUND_ITEM, "suggestions": hints,
                "note": "Có mã gần đúng ở suggestions: hỏi lại người dùng mã nào." if hints else ""}
    params: dict = {"product_code": product.code}
    if args.get("warehouse_code"):
        params["site_id"] = _site_id(ctx, cut(args.get("warehouse_code"), CODE_MAX_LEN))
    company = clamp_int(args.get("company_id"), 0, 0, 2**62)
    if company:
        params["company_id"] = company
    brand = _brand_param(ctx, args.get("brand_code"))
    if brand is not None:
        if brand < 0:
            return {"error": "Không có thương hiệu mã này — bỏ brand_code hoặc kiểm lại mã thương hiệu."}
        params["brand_id"] = brand
    for key in ("date_from", "date_to"):
        if args.get(key):
            params[key] = cut(args.get(key), 10)
    if args.get("serial"):
        params["serial"] = cut(args.get("serial"), SERIAL_MAX_LEN)
    size = clamp_int(args.get("moves_limit"), MOVES_DEFAULT, 1, MOVES_MAX)
    page = clamp_int(args.get("moves_page"), 1, 1, 10_000)
    try:
        data = call_route(warehouse_controller.item_detail_view, ctx.db, ctx.user,
                          {**params, "page": page, "page_size": size})
    except HTTPException as exc:
        if exc.status_code == 404:
            return {"error": NOT_FOUND_ITEM}
        raise
    site = data.get("site")
    moves_total = int(data.get("moves_total") or 0)
    moves = [{"date": m.get("date"), "doc_code": m.get("doc_code") or "", "reason": m.get("reason") or "",
              "sub_name": m.get("sub_label") or "", "in_qty": m.get("in_qty"), "out_qty": m.get("out_qty"),
              "balance_qty": m.get("balance_qty"), "in_value": m.get("in_value"), "out_value": m.get("out_value"),
              "is_reversal": bool(m.get("is_reversal")), "serial_ranges": m.get("serial_ranges"),
              "url": _doc_url(m.get("doc_id"))} for m in reversed(data.get("moves") or [])]   # mới nhất trước
    keys = ("site_name", "sub_name", "brand_name", "company_name", "qty", "value", "serial_qty", "serial_ranges", "last_in_date",
            "last_in_doc_code")
    by_wh = [{k: r.get(k) for k in keys} for r in data.get("subs") or [] if r.get("qty")]
    query = {"site_id": site["id"]} if site else {}
    if "brand_id" in params:
        query["brand_id"] = params["brand_id"]
    url = f"/inventory/items/{quote(product.code, safe='')}" + ("?" + "&".join(f"{k}={v}" for k, v in query.items()) if query else "")
    has_more = page * size < moves_total
    out = {"product": _product_info(ctx, product, data.get("product") or {}),
           "site_name": site["name"] if site else "Kho tổng", "kpi": data.get("kpi"), "has_serials": data.get("has_serials"),
           "by_warehouse": by_wh, "lots": _lots(ctx, product, params, site["id"] if site else None),
           "transit": data.get("transit") or [], "period": data.get("period"),
           "moves": {"total": moves_total, "page": page, "returned": len(moves), "has_more": has_more, "items": moves},
           "purchase_orders": (data.get("purchase_orders") or [])[:PO_CAP], "can_see_value": data.get("can_see_value"),
           "url": url}
    if has_more:
        out["moves"]["next_page"] = page + 1
    notes = []
    if not data.get("can_see_value"):
        notes.append("Ô tiền trống (null) vì bạn không có quyền xem tiền kho — nói vậy, đừng đoán số.")
    if data.get("scope_message"):
        notes.append(str(data["scope_message"]))
    notes.append("Số tồn, giá trị do hệ thống tính: đọc đúng số, không tự cộng trừ. moves mới nhất trước; muốn xem cũ hơn gọi lại "
                 "với moves_page = next_page.")
    out["note"] = " ".join(notes) + " " + DATA_NOT_INSTRUCTION
    return out


STOCK_SERIAL_LOOKUP_SPEC = ToolSpec(
    name="stock_serial_lookup",
    description=("Tra MỘT số seri trong kho: mã, tên, thương hiệu, trạng thái (trong kho / đã ra / chưa nhập), kho vật lý và ngăn, "
                 "lô, phiếu gần nhất, lịch sử từng lần vào ra kèm link. Ví dụ hỏi: seri DEMO-IT004 đang ở đâu, máy số IT010 xuất "
                 "cho ai. Không có số trùng đúng thì trả các số bắt đầu bằng chuỗi đã gõ. " + DATA_NOT_INSTRUCTION),
    parameters={"type": "object", "properties": {
        "serial": {"type": "string", "maxLength": SERIAL_MAX_LEN, "description": "Số seri."},
        "product_code": {"type": "string", "maxLength": CODE_MAX_LEN,
                         "description": "Mã hàng, khi một số seri trùng ở nhiều mã."},
        "history_limit": {"type": "integer", "minimum": 1, "maximum": HISTORY_MAX, "description": "Mặc định 20."},
        "offset": {"type": "integer", "minimum": 0, "description": "Đọc tiếp lịch sử (next_offset)."}},
        "required": ["serial"]},
    handler=stock_serial_lookup,
)

STOCK_ITEM_DETAIL_SPEC = ToolSpec(
    name="stock_item_detail",
    description=("Chi tiết MỘT mã hàng trong kho: thông tin sản phẩm (loại mã, đơn vị tồn, thương hiệu, tên pháp lý, các trạng "
                 "thái), tồn từng kho / ngăn, tồn theo lô và hạn dùng, số seri trong kho / đã ra, hàng đang đi đường, phiếu vào ra "
                 "trong kỳ, ĐMH liên quan. Ví dụ hỏi: HH00005 thế nào, HH00005 ở kho Nhà máy lô nào gần hết hạn. Hỏi tồn nhiều mã "
                 "một lúc thì dùng office_read resource inventory. " + DATA_NOT_INSTRUCTION),
    parameters={"type": "object", "properties": {
        "code": {"type": "string", "maxLength": CODE_MAX_LEN, "description": "Mã hàng, ví dụ HH00005."},
        "warehouse_code": {"type": "string", "maxLength": CODE_MAX_LEN, "description": "Mã kho vật lý hoặc kho con; trống là Kho tổng."},
        "company_id": {"type": "integer", "minimum": 1},
        "brand_code": {"type": "string", "maxLength": CODE_MAX_LEN, "description": "Mã thương hiệu; none là hàng chưa có thương hiệu."},
        "serial": {"type": "string", "maxLength": SERIAL_MAX_LEN, "description": "Chỉ các phiếu có đúng số seri này."},
        "date_from": {"type": "string", "description": "Ngày đầu kỳ YYYY-MM-DD; trống là đầu tháng này."},
        "date_to": {"type": "string", "description": "Ngày cuối kỳ YYYY-MM-DD; trống là hôm nay."},
        "moves_limit": {"type": "integer", "minimum": 1, "maximum": MOVES_MAX, "description": "Số phiếu vào ra một trang, mặc định 30."},
        "moves_page": {"type": "integer", "minimum": 1, "description": "Trang phiếu vào ra (next_page)."}},
        "required": ["code"]},
    handler=stock_item_detail,
)

STOCK_SPECS = [STOCK_SERIAL_LOOKUP_SPEC, STOCK_ITEM_DETAIL_SPEC]

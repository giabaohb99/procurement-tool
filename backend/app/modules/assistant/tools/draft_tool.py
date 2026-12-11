"""Tool soạn nháp chứng từ: `draft_survey_request` (YCBG) + `draft_purchase_request` (YCMH)
— KHÔNG ghi DB.

Vì sao không tạo thẳng phiếu nháp: yêu cầu chốt là tránh đẻ nháp rác. Trợ lý chỉ gom thông
tin qua hội thoại rồi chuẩn hóa thành BẢN ĐỀ XUẤT; giao diện chat đọc args của tool call này
và hiện nút mở form tạo phiếu đã điền sẵn — người dùng rà lại, tự bấm Tạo thì phiếu mới
sinh ra. Tool giữ đúng tầng 4 bảo mật (read-only, không ghi gì).
"""
from datetime import date

from sqlalchemy import or_

#  Bộ mã buổi nghỉ nhập thẳng ở đầu tệp vì `_SESSION_BY_NAME` dựng lúc nạp module.
#  `leave/constants.py` chỉ phụ thuộc `datetime` nên không sinh vòng nhập.
from app.modules.leave.constants import (SESSION_AFTERNOON as LEAVE_SESSION_AFTERNOON,
                                         SESSION_FULL as LEAVE_SESSION_FULL,
                                         SESSION_HOURLY as LEAVE_SESSION_HOURLY,
                                         SESSION_MORNING as LEAVE_SESSION_MORNING)

from . import confirm_fields
from .base import ToolContext, ToolSpec

MAX_LINES = 20          # phiếu do trợ lý soạn không cần dài hơn — dài hơn thì tự lập tay
MAX_TEXT = 2000         # chặn model nhồi cả bài văn vào một ô

_PARAMS = {
    "type": "object",
    "properties": {
        "purpose": {
            "type": "string",
            "description": "Mục đích khảo sát / lý do cần mua — ĐÚNG lời người dùng; họ chưa nói thì để trống, tool "
                           "nhắc hỏi. Không tự nghĩ ra.",
        },
        "asked_fields": confirm_fields.ASKED_PARAM,
        "note": {
            "type": "string",
            "description": "Ghi chú chung cho phiếu (nếu có).",
        },
        "company": {
            "type": "string",
            "description": "Công ty/pháp nhân NHẬN HÓA ĐƠN — CHỈ điền khi người dùng nói mua "
                           "cho pháp nhân KHÁC công ty của họ; bỏ trống thì form tự lấy công "
                           "ty của người hỏi. Điền đúng tên trong danh mục hệ thống.",
        },
        "lines": {
            "type": "array",
            "description": f"Danh sách mặt hàng cần khảo sát giá (tối đa {MAX_LINES} dòng).",
            "items": {
                "type": "object",
                "properties": {
                    "requirement_detail": {
                        "type": "string",
                        "description": "Tên hàng + thông số kỹ thuật & chất lượng — bắt buộc.",
                    },
                    "item_group": {
                        "type": "string",
                        "description": "Phân loại VTBB/NL — CHỈ điền khi chắc chắn đúng tên "
                                       "trong danh mục hệ thống; không chắc thì BỎ TRỐNG, "
                                       "đừng tự đặt tên mới (ô này là ô chọn, tên lạ sẽ bị bỏ).",
                    },
                    "request_qty": {"type": "number", "description": "Số lượng dự kiến mua."},
                    "uom": {"type": "string", "description": "Đơn vị tính (cái, bộ, kg...)."},
                    "proposed_price": {
                        "type": "number",
                        "description": "Giá đề xuất VNĐ (nếu người dùng có ước lượng).",
                    },
                    "other_requirement": {
                        "type": "string",
                        "description": "Yêu cầu khác: bảo hành, hãng, thời hạn giao...",
                    },
                    "result_due_date": {
                        "type": "string",
                        "description": "Ngày cần có kết quả khảo sát của dòng, YYYY-MM-DD "
                                       "(nếu người dùng nêu).",
                    },
                },
                "required": ["requirement_detail"],
            },
        },
    },
    "required": ["purpose", "lines"],
}

_DESC = (
    "SOẠN SẴN dữ liệu cho phiếu Yêu cầu báo giá (YCBG) từ thông tin người dùng cung cấp. "
    "KHÔNG tạo phiếu — chỉ chuẩn bị bản đề xuất; giao diện sẽ hiện nút mở form tạo YCBG đã "
    "điền sẵn để người dùng rà lại và tự bấm Tạo. Vai trò của bạn: gom đủ thông tin qua hội "
    "thoại rồi đổ vào form hộ người dùng. Ba nhóm thông tin: "
    "(1) Form TỰ ĐIỀN theo hồ sơ người hỏi: người yêu cầu, chức vụ, phòng ban, công ty nhận "
    "hóa đơn — ĐỪNG hỏi lại nhóm này. "
    "(2) PHẢI CÓ trước khi gọi: mặt hàng cần khảo sát giá, SỐ LƯỢNG dự kiến (kèm đơn vị "
    "tính) và mục đích. "
    "(3) HỎI THÊM theo ngữ cảnh: NGÀY CẦN KẾT QUẢ khảo sát (result_due_date), thông số/"
    "chất lượng, yêu cầu khác (bảo hành, hãng...), và 'có mua cho pháp nhân/công ty KHÁC "
    "công ty của bạn không?' — nếu có thì điền tham số company, không thì bỏ trống. "
    "Nhóm (3) chưa được nhắc tới thì gom hỏi CÙNG LƯỢT với nhóm (2) còn thiếu — hỏi đúng "
    "MỘT lượt duy nhất; người dùng trả lời 'chưa cần/không có' thì bỏ trống và gọi tool "
    "luôn, CẤM hỏi lại điều họ đã trả lời. "
    "KHÔNG tự bịa giá trị người dùng chưa nói "
    "(số lượng, thông số, phân loại); họ nói chưa biết số lượng thì mới để 0. Đủ thông tin "
    "thì PHẢI gọi ngay trong lượt trả lời — nút 'Tạo yêu cầu báo giá' trên giao diện chỉ "
    "xuất hiện khi tool được gọi, trả lời suông thì người dùng không có nút nào để bấm. Sau "
    "khi gọi, báo người dùng bấm nút 'Tạo yêu cầu báo giá' ngay dưới câu trả lời để mở form "
    "— nhấn mạnh phiếu CHƯA được tạo."
)


def _clean_text(value, limit: int = MAX_TEXT) -> str:
    return str(value or "").strip()[:limit]


def _clean_number(value) -> float:
    try:
        n = float(value)
    except (TypeError, ValueError):
        return 0.0
    return n if n >= 0 else 0.0


def _catalog_names(db, model) -> dict[str, str]:
    """Map tên viết thường -> tên đúng trong danh mục (chỉ mục đang hoạt động)."""
    rows = db.query(model.name).filter(model.is_active.is_(True)).all()
    return {name.strip().lower(): name for (name,) in rows if name}


def _match_catalog(value: str, catalog: dict[str, str]) -> str:
    """Khớp không phân biệt hoa thường với danh mục.

    Model hay điền "cái" trong khi danh mục là "Cái" — ô chọn trên form khớp đúng chuỗi
    nên hiện trống dù dữ liệu có. Khớp được thì trả về đúng chính tả danh mục; không khớp
    thì giữ nguyên (uom là chữ tự do trong DB, người dùng tự sửa trên form).
    """
    return catalog.get(value.strip().lower(), value) if value else value


def _apply_company(ctx: ToolContext, args: dict, result: dict) -> None:
    """Khớp tham số `company` (pháp nhân nhận hóa đơn) với danh mục công ty.

    Bỏ trống là bình thường — form tự lấy công ty của người hỏi. Model chỉ điền khi người
    dùng nói mua cho pháp nhân KHÁC, nên khớp được thì đè vào draft (company_id + tên);
    không khớp thì KHÔNG đè (form giữ mặc định) và trả danh sách hợp lệ để model nêu lại.
    """
    raw = _clean_text(args.get("company"), 255)
    if not raw:
        return
    from app.modules.company.model import Company

    rows = ctx.db.query(Company).filter(Company.is_active.is_(True)).all()
    q = raw.lower()
    hit = next((c for c in rows
                if q in {(c.name or "").strip().lower(), (c.short_name or "").strip().lower(),
                         (c.code or "").strip().lower()}), None)
    if hit:
        result["draft"]["company_id"] = hit.id
        result["draft"]["company_name"] = hit.name
        result["reminder"] += (f" Công ty nhận hóa đơn đã đặt theo yêu cầu: {hit.name} — "
                               "nhắc lại cho người dùng biết.")
    else:
        result["invalid_company"] = raw
        result["companies"] = sorted(c.name for c in rows if c.name)
        result["reminder"] += (" Tên công ty nhận hóa đơn KHÔNG khớp danh mục nên form vẫn "
                               "để công ty của người hỏi — nêu danh sách công ty hợp lệ "
                               "(companies) để người dùng chọn đúng pháp nhân.")


def _ask_purpose_qty(user_text: str, asked: set[str], purpose: str, items: list[tuple[str, object]]) -> list[dict]:
    """Mục đích model tự nghĩ (người dùng chưa nói) / dòng chưa có số lượng → câu hỏi cho `confirm_fields.need`."""
    out: list[dict] = []
    if "purpose" not in asked and (not purpose or not confirm_fields.stated(user_text, purpose)):
        out.append({"field": "purpose", "question": "Mua / khảo sát để làm gì (mục đích)?"})
    no_qty = [name or "?" for name, qty in items if _clean_number(qty) <= 0]
    if no_qty and "qty" not in asked:
        out.append({"field": "qty", "question": "Số lượng (kèm đơn vị) cho: " + ", ".join(no_qty[:8]) + "?"})
    return out


def _run(ctx: ToolContext, args: dict) -> dict:
    # Người không có quyền tạo YCBG thì đừng soạn hộ — model sẽ báo lại đúng lý do.
    if not ctx.can("survey_request", "create"):
        return {"denied": True,
                "error": "Người dùng không có quyền tạo Yêu cầu báo giá (survey_request.create)."}

    user_text, asked = confirm_fields.take_context(args)
    purpose = _clean_text(args.get("purpose"), 500)
    raw_lines = args.get("lines")
    if not isinstance(raw_lines, list) or not raw_lines:
        return {"error": "Thiếu lines — hỏi người dùng mặt hàng cần khảo sát rồi gọi lại."}
    #  Đại ca 09/10: mục đích / số lượng người dùng chưa nói thì hỏi lại một lượt, không tự điền.
    missing = _ask_purpose_qty(user_text, asked, purpose,
                               [(_clean_text(r.get("requirement_detail"), 80), r.get("request_qty"))
                                for r in raw_lines if isinstance(r, dict)])
    if missing:
        return confirm_fields.need(missing)
    if not purpose:
        return {"error": "Thiếu purpose — hỏi người dùng mục đích khảo sát rồi gọi lại."}

    # Ô ĐVT / Phân loại trên form là ô CHỌN theo danh mục — chuẩn hóa chính tả cho khớp.
    from app.modules.catalog.model import ItemGroup, Unit

    units = _catalog_names(ctx.db, Unit)
    groups = _catalog_names(ctx.db, ItemGroup)

    lines = []
    dropped_groups = []   # phân loại model bịa ngoài danh mục — bỏ trống, kể lại cho model
    missing_quantity = False
    for raw in raw_lines[:MAX_LINES]:
        if not isinstance(raw, dict):
            continue
        detail = _clean_text(raw.get("requirement_detail"))
        if not detail:
            continue
        #  Ô Phân loại trên form là ô CHỌN đúng danh mục — khác ô ĐVT chữ tự do. Tên lạ
        #  đổ vào ô chọn là form lỗi (bắt được khi khách test 26/08), nên không khớp thì
        #  BỎ TRỐNG chứ không giữ nguyên như uom.
        raw_group = _clean_text(raw.get("item_group"), 100)
        group = groups.get(raw_group.lower(), "") if raw_group else ""
        if raw_group and not group:
            dropped_groups.append(raw_group)
        qty = _clean_number(raw.get("request_qty"))
        if qty <= 0:
            missing_quantity = True
        lines.append({
            "requirement_detail": detail,
            "item_group": group,
            "request_qty": qty,
            "uom": _match_catalog(_clean_text(raw.get("uom"), 50), units),
            "proposed_price": _clean_number(raw.get("proposed_price")),
            "other_requirement": _clean_text(raw.get("other_requirement")),
            # Ngày sai định dạng thì bỏ trống chứ không nổ lỗi — người dùng sửa trên form.
            "result_due_date": _iso_date(raw.get("result_due_date")) or "",
        })
    if not lines:
        return {"error": "Không có dòng hợp lệ nào (mỗi dòng cần requirement_detail)."}

    result = {
        "status": "ready",
        "draft": {"purpose": purpose, "note": _clean_text(args.get("note"), 500), "lines": lines},
        "total": len(lines),
        # Nhắc lại cho model khỏi "tự nhận đã tạo phiếu" — lỗi hay gặp ở model nhỏ.
        "reminder": "Phiếu CHƯA được tạo. Hãy tóm tắt bản đề xuất và mời người dùng bấm nút "
                    "'Tạo yêu cầu báo giá' dưới câu trả lời để mở form đã điền sẵn.",
    }
    if dropped_groups:
        result["invalid_item_groups"] = dropped_groups
        result["item_groups"] = sorted(groups.values())
        result["reminder"] += (" Phân loại bạn điền KHÔNG có trong danh mục nên đã bị bỏ trống "
                               "— nói rõ điều này và nêu danh sách phân loại hợp lệ "
                               "(item_groups) để người dùng chọn, hoặc chọn trên form.")
    if missing_quantity:
        result["reminder"] += (" Có dòng chưa có số lượng — nhắc người dùng bổ sung số lượng "
                               "trên form trước khi bấm Tạo.")
    _apply_company(ctx, args, result)
    return result


DRAFT_SURVEY_REQUEST_SPEC = ToolSpec(
    name="draft_survey_request",
    description=_DESC,
    parameters=_PARAMS,
    handler=_run,
)


# ── Soạn nháp Yêu cầu mua hàng (YCMH) ─────────────────────────────────────────────────────

_PR_PARAMS = {
    "type": "object",
    "properties": {
        "purpose": {
            "type": "string",
            "description": "Mục đích mua hàng — ĐÚNG lời người dùng; họ chưa nói thì để trống, tool nhắc hỏi.",
        },
        "asked_fields": confirm_fields.ASKED_PARAM,
        "note": {"type": "string", "description": "Ghi chú chung cho phiếu (nếu có)."},
        "need_date": {
            "type": "string",
            "description": "Ngày cần hàng của cả phiếu, định dạng YYYY-MM-DD (nếu người dùng nêu).",
        },
        "company": {
            "type": "string",
            "description": "Công ty/pháp nhân NHẬN HÓA ĐƠN — CHỈ điền khi người dùng nói mua "
                           "cho pháp nhân KHÁC công ty của họ; bỏ trống thì form tự lấy công "
                           "ty của người hỏi. Điền đúng tên trong danh mục hệ thống.",
        },
        "lines": {
            "type": "array",
            "description": f"Danh sách mặt hàng cần mua (tối đa {MAX_LINES} dòng).",
            "items": {
                "type": "object",
                "properties": {
                    "product": {
                        "type": "string",
                        "description": "Mã hàng HOẶC tên/mô tả mặt hàng — bắt buộc. Có mã thì "
                                       "điền mã, không thì mô tả để hệ thống tự tra danh mục.",
                    },
                    "qty": {"type": "number", "description": "Số lượng cần mua."},
                    "uom": {"type": "string", "description": "Đơn vị tính (cái, bộ, kg...)."},
                    "price": {
                        "type": "number",
                        "description": "Đơn giá dự kiến VNĐ (nếu người dùng có ước lượng).",
                    },
                    "required_date": {
                        "type": "string",
                        "description": "Ngày cần hàng riêng của dòng, YYYY-MM-DD (nếu có).",
                    },
                    "warehouse": {
                        "type": "string",
                        "description": "Kho nhận hàng của dòng (tên kho, chữ tự do — nếu "
                                       "người dùng nêu).",
                    },
                    "note": {"type": "string", "description": "Ghi chú của dòng (thông số, yêu cầu...)."},
                },
                "required": ["product"],
            },
        },
    },
    "required": ["purpose", "lines"],
}

_PR_DESC = (
    "SOẠN SẴN dữ liệu cho phiếu Yêu cầu mua hàng (YCMH) từ thông tin người dùng cung cấp. "
    "KHÔNG tạo phiếu — chỉ chuẩn bị bản đề xuất; giao diện sẽ hiện nút mở form tạo YCMH đã "
    "điền sẵn để người dùng rà lại và tự bấm Tạo. Gọi khi người dùng muốn được giúp lập "
    "phiếu yêu cầu MUA hàng (đề nghị mua, không phải xin báo giá). Ba nhóm thông tin: "
    "(1) Form TỰ ĐIỀN theo hồ sơ người hỏi: người yêu cầu, chức vụ, phòng ban, công ty nhận "
    "hóa đơn — ĐỪNG hỏi lại nhóm này. "
    "(2) PHẢI CÓ trước khi gọi: mặt hàng, SỐ LƯỢNG (kèm đơn vị tính nếu chưa rõ) và mục đích. "
    "(3) HỎI THÊM theo ngữ cảnh: NGÀY CẦN HÀNG (need_date), KHO NHẬN hàng (warehouse từng "
    "dòng), thông số/yêu cầu kỹ thuật, và 'có mua cho pháp nhân/công ty KHÁC công ty của "
    "bạn không?' — nếu có thì điền tham số company, không thì bỏ trống. "
    "Nhóm (3) chưa được nhắc tới thì gom hỏi CÙNG LƯỢT với nhóm (2) còn thiếu — hỏi đúng "
    "MỘT lượt duy nhất; người dùng trả lời 'chưa cần/không có' thì bỏ trống và gọi tool "
    "luôn, CẤM hỏi lại điều họ đã trả lời. "
    "KHÔNG tự bịa giá trị người dùng chưa nói "
    "(số lượng, ngày cần hàng, thông số). Đủ thông tin thì PHẢI gọi ngay trong lượt trả lời "
    "— nút 'Tạo yêu cầu mua hàng' trên giao diện chỉ xuất hiện khi tool được gọi. Sau khi "
    "gọi, báo người dùng bấm nút đó để mở form — nhấn mạnh phiếu CHƯA được tạo; dòng nào "
    "chưa khớp được mã hàng trong danh mục thì nhắc họ chọn lại mã trên form."
)


def _match_product(db, query: str):
    """Khớp một dòng với danh mục sản phẩm: đúng mã trước, rồi mới tìm theo tên.

    Chỉ nhận khi tìm theo tên ra ĐÚNG MỘT kết quả — nhiều hơn thì trả danh sách gợi ý để
    model nói lại với người dùng, tự chọn bừa dòng đầu là điền sai mã vào phiếu thật.
    """
    from app.modules.product.item_role_filter import purchasing_item_role_condition
    from app.modules.product.model import Product

    # Nhánh đúng mã KHÔNG lọc loại mã (mã loại 4 đã có trong chứng từ vẫn khớp); nhánh tìm theo tên thì lọc.
    exact = (db.query(Product)
             .filter(Product.code == query, Product.is_active.is_(True)).first())
    if exact:
        return exact, []
    like = f"%{query}%"
    rows = (db.query(Product)
            .filter(Product.is_active.is_(True))
            .filter(purchasing_item_role_condition())
            .filter(or_(Product.code.like(like), Product.name.like(like),
                        Product.hh_name.like(like)))
            .limit(6).all())
    if len(rows) == 1:
        return rows[0], []
    return None, [{"code": r.code, "name": r.name, "unit": r.unit} for r in rows[:5]]


def _run_purchase(ctx: ToolContext, args: dict) -> dict:
    if not ctx.can("purchase_request", "create"):
        return {"denied": True,
                "error": "Người dùng không có quyền tạo Yêu cầu mua hàng (purchase_request.create)."}

    user_text, asked = confirm_fields.take_context(args)
    purpose = _clean_text(args.get("purpose"), 500)
    raw_lines = args.get("lines")
    if not isinstance(raw_lines, list) or not raw_lines:
        return {"error": "Thiếu lines — hỏi người dùng mặt hàng cần mua rồi gọi lại."}
    #  Đại ca 09/10: mục đích, số lượng, ngày cần hàng, kho nhận — thiếu thì hỏi MỘT lượt trước khi soạn.
    good = [r for r in raw_lines if isinstance(r, dict)]
    missing = _ask_purpose_qty(user_text, asked, purpose,
                               [(_clean_text(r.get("product"), 80), r.get("qty")) for r in good])
    if not _clean_text(args.get("need_date"), 10) and not any(_clean_text(r.get("required_date"), 10) for r in good) \
            and "need_date" not in asked:
        missing.append({"field": "need_date", "question": "Ngày cần hàng là ngày nào?"})
    if any(not _clean_text(r.get("warehouse"), 255) for r in good) and "warehouse" not in asked:
        from app.modules.catalog.model import Warehouse

        names = [n for (n,) in ctx.db.query(Warehouse.name).filter(Warehouse.is_active.is_(True))
                 .order_by(Warehouse.name).limit(8).all() if n]
        missing.append({"field": "warehouse", "question": "Nhận hàng ở kho nào?", "options": names})
    if missing:
        return confirm_fields.need(missing)
    if not purpose:
        return {"error": "Thiếu purpose — hỏi người dùng mục đích mua rồi gọi lại."}

    from app.modules.catalog.model import Unit

    units = _catalog_names(ctx.db, Unit)

    lines = []
    unmatched = []   # dòng chưa khớp mã + gợi ý — model dùng để nhắc người dùng
    for raw in raw_lines[:MAX_LINES]:
        if not isinstance(raw, dict):
            continue
        query = _clean_text(raw.get("product"), 255)
        if not query:
            continue
        product, suggestions = _match_product(ctx.db, query)
        line = {
            "product_code": product.code if product else "",
            "product_name": product.name if product else query,
            "item_group": product.item_group if product else "",
            "qty": _clean_number(raw.get("qty")),
            # ĐVT: danh mục sản phẩm là nguồn chuẩn; model chỉ điền khi chưa khớp được mã.
            "unit": (product.unit if product and product.unit
                     else _match_catalog(_clean_text(raw.get("uom"), 50), units)),
            "price": _clean_number(raw.get("price")),
            "required_date": _clean_text(raw.get("required_date"), 10),
            "warehouse": _clean_text(raw.get("warehouse"), 255),
            "note": _clean_text(raw.get("note"), 500),
        }
        lines.append(line)
        if not product:
            unmatched.append({"product": query, "suggestions": suggestions})
    if not lines:
        return {"error": "Không có dòng hợp lệ nào (mỗi dòng cần product)."}

    result = {
        "status": "ready",
        "draft": {
            "purpose": purpose,
            "note": _clean_text(args.get("note"), 500),
            "need_date": _clean_text(args.get("need_date"), 10),
            "lines": lines,
        },
        "total": len(lines),
        "reminder": "Phiếu CHƯA được tạo. Hãy tóm tắt bản đề xuất và mời người dùng bấm nút "
                    "'Tạo yêu cầu mua hàng' dưới câu trả lời để mở form đã điền sẵn.",
    }
    if unmatched:
        result["unmatched"] = unmatched
        result["reminder"] += (" Có dòng chưa khớp được mã hàng trong danh mục — liệt kê gợi ý "
                               "(nếu có) và nhắc người dùng chọn lại mã trên form.")
    if any(line["qty"] <= 0 for line in lines):
        result["reminder"] += (" Có dòng chưa có số lượng — nhắc người dùng bổ sung số lượng "
                               "trên form trước khi bấm Tạo.")
    _apply_company(ctx, args, result)
    return result


DRAFT_PURCHASE_REQUEST_SPEC = ToolSpec(
    name="draft_purchase_request",
    description=_PR_DESC,
    parameters=_PR_PARAMS,
    handler=_run_purchase,
)


# ── Soạn nháp ĐƠN NGHỈ PHÉP (phân hệ Nghỉ phép, không phải Văn thư) ──────────────────────
#
#  ⚠️ **Tool này từng trỏ NHẦM MODULE** (sửa 12/09/2026, bao-CR-387). Bản đầu (CR-159) dựng
#  lúc hệ chưa có phân hệ Nghỉ phép, nên nó soạn một *Giấy nghỉ phép* ở **Văn thư**: gác bằng
#  `document.create`, tra `DocType` mã `GNP`, và nút chat mở form tạo văn bản. Từ CR-259
#  (03/09/2026) giấy GNP **do hệ tự sinh** sau khi đơn được duyệt (`leave/approval_bridge.py`,
#  QĐ-NP5), nên đường cũ dẫn người dùng đi tạo tay đúng thứ gói tri thức `40-nghi-phep.md`
#  cấm: *"tạo tay là ra một tờ giấy không gắn với quỹ phép nào"* — không giữ chỗ `pending_days`,
#  không trừ quỹ, không vào luồng duyệt của Nghỉ phép.
#
#  Nay tool soạn thẳng **đơn nghỉ phép** ở `/hr/leave-requests/new`. Vẫn KHÔNG ghi DB: chỉ
#  chuẩn hóa dữ liệu, người dùng tự bấm Lưu trên form (tầng 4 của `base.py`).

#  Mã buổi nghỉ do model gõ (chuỗi dễ đọc) -> SMALLINT của `leave/constants.py`. Model không
#  bao giờ được gõ số ở đây: bộ số là chuyện nội bộ của DB, đổi chỗ là model gõ sai im lặng.
_SESSION_BY_NAME = {
    "full": LEAVE_SESSION_FULL,
    "morning": LEAVE_SESSION_MORNING,
    "afternoon": LEAVE_SESSION_AFTERNOON,
    "hourly": LEAVE_SESSION_HOURLY,
}

_LEAVE_PARAMS = {
    "type": "object",
    "properties": {
        "periods": {
            "type": "array",
            "description": "CÁC KHOẢNG NGÀY nghỉ khi người dùng nghỉ NHIỀU đợt KHÔNG liền nhau trong "
                           "CÙNG một đơn (tối đa 20, cùng một năm, không trùng ngày). Ví dụ **nghỉ 27/10 và "
                           "chiều 3/11 tới 7/11** = 2 khoảng: [{from_date:2026-10-27,to_date:2026-10-27}, "
                           "{from_date:2026-11-03,from_session:afternoon,to_date:2026-11-07}]. Mỗi khoảng có "
                           "buổi riêng; khoảng một ngày thì to_date = from_date. Có periods thì BỎ "
                           "from_date/to_date/from_session/to_session. Nghỉ MỘT đợt liền thì KHÔNG dùng "
                           "periods, điền from_date/to_date như thường. Nghỉ theo giờ (hourly) không dùng "
                           "periods. Khoảng giữa các đợt (ví dụ 28/10–02/11) là ngày đi làm, KHÔNG tính nghỉ.",
            "items": {
                "type": "object",
                "properties": {
                    "from_date": {"type": "string", "description": "YYYY-MM-DD"},
                    "to_date": {"type": "string", "description": "YYYY-MM-DD"},
                    "from_session": {"type": "string", "enum": ["full", "morning", "afternoon"],
                                     "description": "Buổi bắt đầu của khoảng. Mặc định full."},
                    "to_session": {"type": "string", "enum": ["full", "morning", "afternoon"],
                                   "description": "Buổi kết thúc của khoảng. Mặc định full."},
                },
                "required": ["from_date", "to_date"],
            },
        },
        "from_date": {
            "type": "string",
            "description": "Ngày bắt đầu nghỉ, YYYY-MM-DD — bắt buộc khi KHÔNG dùng periods. Người dùng nói ngày "
                           "tương đối (mai, thứ hai tuần sau...) thì tự quy ra theo ngày hôm nay.",
        },
        "to_date": {
            "type": "string",
            "description": "Ngày kết thúc nghỉ, YYYY-MM-DD — bắt buộc khi KHÔNG dùng periods. Nghỉ một ngày thì "
                           "bằng from_date.",
        },
        "reason": {"type": "string", "description": "Lý do nghỉ — ĐÚNG lời người dùng nói. Họ chưa nói thì BỎ "
                                                    "TRỐNG (tool sẽ nhắc hỏi), TUYỆT ĐỐI không tự nghĩ ra."},
        "leave_type": {
            "type": "string",
            "description": "MÃ loại nghỉ trong danh mục của công ty (annual = phép năm, "
                           "unpaid = không lương, sick = ốm đau...). Người dùng chưa nói loại nào thì BỎ "
                           "TRỐNG — tool trả danh sách để hỏi. Đừng bịa mã ngoài danh mục.",
        },
        "asked_fields": confirm_fields.ASKED_PARAM,
        "from_session": {
            "type": "string",
            "enum": list(_SESSION_BY_NAME),
            "description": "Buổi BẮT ĐẦU nghỉ: full (cả ngày) | morning (sáng) | "
                           "afternoon (chiều) | hourly (theo giờ). Mặc định full.",
        },
        "to_session": {
            "type": "string",
            "enum": list(_SESSION_BY_NAME),
            "description": "Buổi KẾT THÚC nghỉ: full | morning | afternoon | hourly. "
                           "Mặc định full. Nghỉ theo giờ thì CẢ HAI ô đều phải là hourly.",
        },
        "from_time": {
            "type": "string",
            "description": "Giờ bắt đầu HH:MM — chỉ khi nghỉ theo giờ (hourly).",
        },
        "to_time": {
            "type": "string",
            "description": "Giờ kết thúc HH:MM — chỉ khi nghỉ theo giờ (hourly).",
        },
        "days": {
            "type": "number",
            "description": "Số ngày phép xin nghỉ, CHỈ điền khi người dùng nói rõ một con số "
                           "khác với khoảng ngày (ví dụ nghỉ 5 ngày nhưng chỉ xin trừ 3 ngày "
                           "phép). Bỏ trống thì tool tự tính theo lịch làm việc và ngày lễ.",
        },
        "contact_phone": {"type": "string", "description": "SĐT liên hệ khi nghỉ (nếu có)."},
    },
    #  `from_date`/`to_date` HOẶC `periods` — handler kiểm; schema không ép để model chọn được `periods`.
    "required": [],
}

_LEAVE_DESC = (
    "SOẠN SẴN dữ liệu cho ĐƠN NGHỈ PHÉP của CHÍNH người hỏi, ở phân hệ Nhân sự ▸ Nghỉ phép. "
    "Người dùng nói **nghỉ việc ngày X** là XIN NGHỈ PHÉP ngày đó (hệ không làm thủ tục thôi việc — đại ca chốt 09/10). "
    "KHÔNG tạo đơn — chỉ chuẩn bị bản đề xuất; giao diện sẽ hiện nút mở form đơn nghỉ phép đã "
    "điền sẵn để người dùng rà lại và tự bấm Lưu. Form TỰ điền người nghỉ theo hồ sơ người "
    "hỏi — ĐỪNG hỏi lại. Gọi khi người dùng muốn xin nghỉ / lập đơn nghỉ phép và đã cho biết "
    "NGÀY nghỉ. Lý do / loại nghỉ người dùng chưa nói thì cứ gọi với ô đó TRỐNG — tool trả `need_info` để "
    "hỏi lại một lượt (kèm danh sách loại nghỉ); không tự điền thay họ. Nghỉ nửa ngày thì hỏi buổi nào. "
    "Người dùng nghỉ NHIỀU đợt không liền nhau trong một đơn (ví dụ **27/10 và 3/11 tới 7/11**) thì truyền "
    "`periods` (mỗi đợt một phần tử), KHÔNG gộp thành một from_date/to_date liền — gộp là tính nghỉ cả "
    "những ngày giữa các đợt. "
    "Đủ thông tin thì PHẢI gọi ngay trong lượt trả lời — nút "
    "'Tạo đơn nghỉ phép' chỉ xuất hiện khi tool được gọi. Sau khi gọi: tóm tắt bản đề xuất, "
    "nói rõ đơn CHƯA được tạo và CHƯA gửi duyệt, và đọc nguyên các cảnh báo trong `warnings` "
    "nếu có (trùng đơn cũ, không đủ quỹ phép, ứng phép, đơn lùi ngày, chưa đủ ngày vào làm, ngày cấm nghỉ). ĐỪNG dùng tool này để tạo văn bản **Giấy nghỉ "
    "phép** ở Văn thư: giấy đó hệ TỰ SINH sau khi đơn được duyệt."
)


def _iso_date(value) -> str | None:
    """`YYYY-MM-DD` hợp lệ thì trả lại đúng chuỗi đó, sai thì `None` (model điền nên phải đỡ)."""
    from datetime import date

    try:
        return date.fromisoformat(str(value or "").strip()[:10]).isoformat()
    except ValueError:
        return None


def _hhmm(value) -> str:
    """`HH:MM` hợp lệ thì trả lại, sai thì chuỗi rỗng — giống `_iso_date`, model gõ nên phải đỡ."""
    from datetime import time

    raw = _clean_text(value, 8)
    try:
        parts = [int(p) for p in raw.split(":")[:2]]
        return time(*parts).strftime("%H:%M")
    except (TypeError, ValueError):
        return ""


def _session_code(value) -> int:
    """Chữ buổi model gõ -> SMALLINT; ngoài bộ mã thì về cả ngày (ô chọn trên form, người dùng rà lại được)."""
    #  Model có thể gửi số 1/2/3 (hoặc "1"/"2"/"3") thay vì chữ — cùng bộ mã với update_tool.
    text = _clean_text(value, 20).lower()
    if text in ("1", "2", "3"):
        return {"1": LEAVE_SESSION_FULL, "2": LEAVE_SESSION_MORNING, "3": LEAVE_SESSION_AFTERNOON}[text]
    return _SESSION_BY_NAME.get(text, LEAVE_SESSION_FULL)


def _draft_periods(args: dict) -> tuple[list[dict], str | None]:
    """Các khoảng ngày model khai: `periods` nếu có, không thì MỘT khoảng từ from/to (tương thích ngược).
    Trả ([{from_date,to_date,from_session,to_session}], lỗi)."""
    raw = args.get("periods")
    if raw in (None, [], ""):
        raw = [{k: args.get(k) for k in ("from_date", "to_date", "from_session", "to_session")}]
    elif not isinstance(raw, list):
        return [], "periods phải là danh sách các khoảng ngày — hỏi lại người dùng."
    if len(raw) > 20:
        return [], "Một đơn nghỉ tối đa 20 khoảng ngày."
    out = []
    for i, item in enumerate(raw, 1):
        item = item if isinstance(item, dict) else {}
        start, end = _iso_date(item.get("from_date")), _iso_date(item.get("to_date"))
        if not start or not end:
            return [], ("Thiếu hoặc sai from_date / to_date (cần YYYY-MM-DD)"
                        + (f" ở khoảng thứ {i}" if len(raw) > 1 else "")
                        + " hoặc reason — hỏi người dùng bổ sung rồi gọi lại.")
        out.append({"from_date": start, "to_date": end,
                    "from_session": _session_code(item.get("from_session")),
                    "to_session": _session_code(item.get("to_session"))})
    return out, None


def _pick_leave_type(db, wanted: str):
    """Loại nghỉ đang BẬT khớp `wanted` (khớp mã trước, rồi tới tên), mặc định phép năm.

    Danh mục loại nghỉ là DỮ LIỆU, không phải hằng số (`catalog_model.LeaveType`) — mỗi
    công ty một bộ. Nên không đóng cứng bộ 7 mã như `core/leave_codes.py`: tra sống rồi
    lùi về loại trừ quỹ phép năm, và trả cả danh sách để tool nói được "không có loại đó".
    """
    from app.modules.leave.catalog_model import LeaveType

    rows = (db.query(LeaveType).filter(LeaveType.is_active.is_(True))
            .order_by(LeaveType.sort_order, LeaveType.id).all())
    if not rows:
        return None, []
    key = (wanted or "").strip().lower()
    if key:
        for r in rows:
            if (r.code or "").lower() == key:
                return r, rows
        for r in rows:
            if (r.name or "").lower() == key:
                return r, rows
    #  Không nêu loại (hoặc nêu loại lạ) thì lấy loại trừ vào quỹ phép năm — đúng thứ 9/10
    #  tờ đơn dùng. Không có loại nào như vậy thì lấy dòng đầu danh mục.
    return next((r for r in rows if r.counts_balance), rows[0]), rows


def _run_leave(ctx: ToolContext, args: dict) -> dict:
    #  Gác bằng khóa của CHÍNH phân hệ Nghỉ phép. Bản cũ gác `document.create` vì nó soạn
    #  văn bản GNP — giữ lại thì người có quyền văn thư mà không được nộp đơn vẫn soạn được
    #  một tờ đơn họ không lưu nổi, còn người chỉ có `leave_request.create` thì bị chặn oan.
    if not ctx.can("leave_request", "create"):
        return {"denied": True,
                "error": "Người dùng không có quyền lập đơn nghỉ phép (leave_request.create)."}

    from app.modules.leave import balance_service, workday_service
    from app.modules.leave.constants import HOLDING_STATUSES, LEAVE_SESSION_LABELS
    from app.modules.leave.request_model import LeaveRequest
    from app.modules.employee.model import Employee

    emp_id = int(getattr(ctx.user, "employee_id", 0) or 0)
    if not emp_id:
        return {"error": "Tài khoản của người hỏi chưa gắn hồ sơ nhân sự nên chưa nộp đơn "
                         "nghỉ phép được — báo họ liên hệ phòng Nhân sự."}
    emp = ctx.db.get(Employee, emp_id)

    user_text, asked = confirm_fields.take_context(args)
    period_items, period_error = _draft_periods(args)
    reason = _clean_text(args.get("reason"), 500)
    if period_error:
        return {"error": period_error}
    if not reason and not user_text:
        return {"error": "Thiếu hoặc sai from_date / to_date (cần YYYY-MM-DD) hoặc reason — "
                         "hỏi người dùng bổ sung rồi gọi lại."}
    #  Đầu đơn = bao ngoài (khoảng đầu ↔ khoảng cuối theo ngày); `periods` giữ từng khoảng (duoc-CR-683).
    period_items.sort(key=lambda p: (p["from_date"], p["to_date"]))
    multi = len(period_items) > 1
    from_date, to_date = period_items[0]["from_date"], period_items[-1]["to_date"]
    #  Đại ca 09/10: lý do / loại nghỉ người dùng CHƯA nói thì hỏi lại, không tự điền (lớp 1 + 2 của confirm_fields).
    missing: list[dict] = []
    if reason and not confirm_fields.stated(user_text, reason) and "reason" not in asked:
        reason = ""
    if not reason and "reason" not in asked:
        missing.append({"field": "reason", "question": "Lý do nghỉ là gì?"})
    if not _clean_text(args.get("leave_type"), 50) and "leave_type" not in asked:
        from app.modules.leave.catalog_model import LeaveType

        names = [n for (n,) in ctx.db.query(LeaveType.name).filter(LeaveType.is_active.is_(True))
                 .order_by(LeaveType.sort_order, LeaveType.id).limit(8).all() if n]
        missing.append({"field": "leave_type", "question": "Nghỉ loại nào?", "options": names})
    if missing:
        return confirm_fields.need(missing)
    reason = reason or "Việc cá nhân"
    if any(p["to_date"] < p["from_date"] for p in period_items):
        return {"error": "**Đến ngày** đang trước **Từ ngày** — xác nhận lại ngày nghỉ với "
                         "người dùng rồi gọi lại."}

    #  Giá trị ngoài bộ mã thì về mặc định thay vì nổ lỗi (xem `_session_code`).
    from_session, to_session = period_items[0]["from_session"], period_items[-1]["to_session"]
    assumptions: list[str] = []
    if from_session == LEAVE_SESSION_FULL and to_session == LEAVE_SESSION_FULL and not confirm_fields.mentions(
            user_text, "ca ngay", "nua ngay", "buoi sang", "buoi chieu", "sang", "chieu", "theo gio", "gio"):
        assumptions.append("nghỉ cả ngày")
    if "reason" in asked and reason == "Việc cá nhân" and not confirm_fields.stated(user_text, reason):
        assumptions.append("lý do **Việc cá nhân** (anh/chị chưa nêu lý do)")
    if (from_date == to_date and from_session == LEAVE_SESSION_AFTERNOON
            and to_session == LEAVE_SESSION_MORNING):
        #  Cùng câu chặn với `request_service.check_date_range` — một luật, một câu báo.
        return {"error": "Nghỉ từ buổi chiều đến buổi sáng CÙNG một ngày là khoảng trống — "
                         "hỏi lại người dùng buổi nghỉ."}

    hourly = any(LEAVE_SESSION_HOURLY in (p["from_session"], p["to_session"]) for p in period_items)
    if hourly and multi:
        return {"error": "Nghỉ theo giờ chỉ khai được MỘT khoảng ngày — bỏ periods hoặc đổi buổi nghỉ."}
    from_time = _hhmm(args.get("from_time")) if hourly else ""
    to_time = _hhmm(args.get("to_time")) if hourly else ""
    if hourly and not (from_time and to_time):
        return {"error": "Nghỉ theo giờ phải có đủ from_time và to_time dạng HH:MM — hỏi "
                         "người dùng khung giờ rồi gọi lại."}
    if hourly:
        #  Khai theo giờ thì CẢ HAI ô buổi phải là "Theo giờ", nếu không backend chặn lúc lưu.
        from_session = to_session = LEAVE_SESSION_HOURLY
        period_items[0]["from_session"] = period_items[0]["to_session"] = LEAVE_SESSION_HOURLY

    leave_type, catalog = _pick_leave_type(ctx.db, _clean_text(args.get("leave_type"), 50))
    if leave_type is None:
        return {"error": "Danh mục Loại nghỉ đang trống hoặc tắt hết — báo người dùng liên hệ "
                         "phòng Nhân sự khai danh mục trước khi nộp đơn."}

    from fastapi import HTTPException

    from app.modules.leave import request_periods
    from app.modules.leave.period_spans import PeriodView, period_text
    from app.modules.leave.request_service import validate_periods

    views = [PeriodView(from_date=date.fromisoformat(p["from_date"]), to_date=date.fromisoformat(p["to_date"]),
                        from_session=p["from_session"], to_session=p["to_session"]) for p in period_items]
    if multi:
        #  Cùng bộ luật với lúc lưu (chồng ngày, vắt năm, trần ngày) — báo sớm để khỏi điền form mới ăn chặn.
        try:
            views = validate_periods(views, None, None)
        except HTTPException as exc:
            return {"error": f"{exc.detail} — xác nhận lại ngày nghỉ với người dùng."}
    company_id = int(getattr(emp, "company_id", 0) or 0)
    span_days = request_periods.calendar_days(views)
    if not multi and span_days > workday_service.MAX_RANGE_DAYS:
        return {"error": f"Khoảng nghỉ dài {span_days} ngày, vượt trần "
                         f"{workday_service.MAX_RANGE_DAYS} ngày của một tờ đơn — nhiều khả "
                         "năng gõ nhầm năm, xác nhận lại với người dùng."}

    #  Số ngày GỢI Ý tính đúng như form: qua `workday_service`, tức theo lịch làm việc của người nghỉ và đã
    #  trừ ngày lễ của pháp nhân. Đây là NƠI DUY NHẤT của công thức — bản cũ gọi `suggested_days()`
    #  của giấy GNP (đếm cả cuối tuần) nên cùng một tờ đơn ra hai con số khác nhau.
    kwargs = {"company_id": company_id, "exclude_holiday": bool(leave_type.exclude_holiday),
              "employee": emp}
    if hourly:
        from datetime import time as _time

        days = workday_service.count_hourly_days(
            ctx.db, date.fromisoformat(from_date), date.fromisoformat(to_date),
            _time.fromisoformat(from_time), _time.fromisoformat(to_time), **kwargs)
    elif multi:
        per_days = workday_service.count_leave_days_periods(ctx.db, views, **kwargs)
        views = request_periods.with_days(views, per_days)
        days = round(sum(per_days), 2)
    else:
        days = workday_service.count_leave_days(
            ctx.db, date.fromisoformat(from_date), date.fromisoformat(to_date),
            from_session, to_session, **kwargs)
    try:
        asked = float(args.get("days"))
        days = asked if 0 < asked <= span_days else days
    except (TypeError, ValueError):
        pass

    warnings = []
    #  Hai chốt backend sẽ CHẶN lúc lưu. Nói trước ở đây để người dùng khỏi điền xong form
    #  mới ăn câu chặn — nhưng chỉ CẢNH BÁO, không tự sửa: quyết định là của họ.
    cap = float(leave_type.max_days_per_request or 0.0)   # 0 = không giới hạn
    if cap and days > cap:
        warnings.append(f"**{leave_type.name}** chỉ cho nghỉ tối đa {cap} ngày mỗi lần, "
                        f"đơn này đang {days} ngày.")
    #  Cùng hàm chốt trùng ngày với lúc lưu: ngày KHE giữa hai khoảng của đơn khác không báo nhầm.
    other = request_periods.find_overlap(ctx.db, emp_id, views)
    if other is not None:
        warnings.append(f"Đã có đơn **{other.code}** nghỉ {period_text(request_periods.periods_of(ctx.db, other))} "
                        "trùng khoảng ngày này — hệ sẽ chặn lúc lưu.")
    remaining = None
    if leave_type.counts_balance:
        #  `remaining()` chỉ ĐỌC (`ensure_balance` mới là hàm cấp phát) — tool read-only
        #  không được gọi nhầm sang hàm kia. Nó đã trừ phần chưa tới tháng (`available_days`, duoc-CR-715).
        remaining = balance_service.remaining(
            ctx.db, emp_id, date.fromisoformat(from_date).year, leave_type.id)
        #  duoc-CR-715: ứng phép — loại khai `max_negative_days` cho còn lại xuống tới -N (cùng luật `check_enough`).
        floor_days = float(leave_type.max_negative_days or 0.0)
        not_allocated = (" (Còn 0 ngày cũng có thể do quỹ phép năm nay CHƯA được cấp — hỏi lại "
                         "phòng Nhân sự.)" if remaining == 0 else "")
        if days > remaining + floor_days:
            #  `remaining()` trả 0.0 cho CẢ hai cảnh: hết phép, và chưa ai cấp quỹ năm nay.
            #  Nói cả hai — bảo người dùng "anh hết phép" khi thật ra Nhân sự chưa cấp quỹ
            #  là sai sự thật ở đúng chỗ họ không kiểm chứng được.
            warnings.append(
                f"Quỹ **{leave_type.name}** chỉ còn {remaining} ngày mà đơn xin {days} ngày — "
                + (f"loại này cho ứng tối đa {floor_days:g} ngày, vẫn không đủ; " if floor_days else
                   "hệ không cho ứng phép, ")
                + "phần vượt phải chuyển sang loại nghỉ không lương — hệ sẽ chặn lúc gửi duyệt."
                + not_allocated)
        elif days > remaining:
            warnings.append(f"Quỹ **{leave_type.name}** còn {remaining} ngày, đơn xin {days} ngày — loại này cho "
                            f"ỨNG PHÉP tối đa {floor_days:g} ngày nên vẫn gửi được; số còn lại sẽ thành "
                            f"{round(remaining - days, 2):g} ngày (trừ vào phép về sau).")

    #  duoc-CR-715 / CR-713: ba luật mới mà backend chặn hoặc cảnh báo — nói trước, không tự sửa.
    block_conflicts = _leave_rule_warnings(ctx, emp, leave_type, views, warnings)

    return {
        "status": "ready",
        "total": 1,
        "draft": {
            #  `kind` để giao diện chat phân biệt bản nháp đơn nghỉ phép với YCBG/YCMH.
            #  ⚠️ **Cố ý KHÔNG có `employee_id`**: form mặc định người nghỉ là chính người
            #  đang lập đơn. Để trợ lý điền ô đó là mở đường nộp đơn HỘ người khác qua chat.
            "kind": "leave_request",
            "lines": [{"leave_type_id": leave_type.id,
                       "leave_type": leave_type.name, "days": days}],
            "from_date": from_date,
            "to_date": to_date,
            "from_session": from_session,
            "to_session": to_session,
            #  Luôn ≥1 phần tử (duoc-CR-683); `from_date`/`to_date` ở trên là bao ngoài của chúng.
            "periods": [{"from_date": p["from_date"], "to_date": p["to_date"],
                         "from_session": p["from_session"], "to_session": p["to_session"]}
                        for p in period_items],
            "from_time": from_time,
            "to_time": to_time,
            "reason": reason,
            "contact_phone": _clean_text(args.get("contact_phone"), 30),
            "assumptions": assumptions,
        },
        "leave_type_label": leave_type.name,
        "from_session_label": LEAVE_SESSION_LABELS.get(from_session, ""),
        "to_session_label": LEAVE_SESSION_LABELS.get(to_session, ""),
        "total_days": days,
        "remaining_days": remaining,
        "warnings": warnings,
        #  duoc-CR-715 B: ngày cấm nghỉ đụng phải — KHÔNG chặn lập / gửi, chỉ chặn lượt duyệt cuối.
        "block_conflicts": block_conflicts,
        "periods_text": period_text(views),
        "note": f"Số ngày {days} là GỢI Ý theo lịch làm việc (đã trừ Chủ nhật và ngày lễ) — "
                "người dùng sửa được trên form. Đơn này chỉ khai MỘT loại nghỉ; cần nhiều "
                "loại trong cùng khoảng ngày thì bấm **Thêm loại nghỉ** ngay trên form.",
        "reminder": "Đơn CHƯA được tạo và CHƯA gửi duyệt. Hãy tóm tắt bản đề xuất (ngày nghỉ, "
                    "loại nghỉ, số ngày, lý do) rồi mời người dùng bấm nút 'Tạo đơn nghỉ phép' "
                    "dưới câu trả lời để mở form đã điền sẵn — họ rà lại, bấm Lưu nháp rồi "
                    "Gửi duyệt.",
    }


def _leave_rule_warnings(ctx: ToolContext, emp, leave_type, views, warnings: list[str]) -> list[dict]:
    """Ba luật CR-713 / CR-715 của đơn nghỉ, chạy trước đúng hàm backend dùng lúc lưu (chỉ ĐỌC):

    * chặn đơn lùi ngày (`leave_policy.ensure_not_backdated`, công tắc ở Cài đặt nhân sự) → backend chặn lúc lưu;
    * loại nghỉ chỉ dùng sau N ngày vào làm (`accrual_service.ensure_applicable`) → backend chặn lúc lưu;
    * ngày cấm nghỉ (`block_period_service.find_conflicts`) → lưu / gửi được, lượt DUYỆT CUỐI bị chặn trừ người miễn.

    Câu chặn của backend đi nguyên văn vào `warnings` — một luật, một câu báo. Trả các khoảng cấm đụng phải."""
    from fastapi import HTTPException

    from app.modules.leave import accrual_service, block_period_service, leave_policy

    for check in (lambda: leave_policy.ensure_not_backdated(ctx.db, ctx.user, views, creator_id=ctx.user.id),
                  lambda: accrual_service.ensure_applicable(leave_type, getattr(emp, "hire_date", None),
                                                            min(v.from_date for v in views))):
        try:
            check()
        except HTTPException as exc:
            warnings.append(f"{exc.detail} — hệ sẽ chặn lúc lưu.")
    conflicts = block_period_service.find_conflicts(ctx.db, emp, views)
    if conflicts:
        spans = "; ".join((f"{r.from_date:%d/%m/%Y}" if r.from_date == r.to_date
                           else f"{r.from_date:%d/%m/%Y} – {r.to_date:%d/%m/%Y}") + (f" ({r.reason})" if r.reason else "")
                          for r in conflicts)
        warnings.append(f"Đơn rơi vào **ngày cấm nghỉ**: {spans}. Vẫn lưu và gửi duyệt được, nhưng lượt duyệt cuối sẽ "
                        "bị chặn trừ khi người duyệt có vai trò được miễn — nên đổi ngày hoặc báo trước người duyệt.")
    return [{**c, "from_date": c["from_date"].isoformat(), "to_date": c["to_date"].isoformat()}
            for c in block_period_service.dump_conflicts(conflicts)]


DRAFT_LEAVE_REQUEST_SPEC = ToolSpec(
    name="draft_leave_request",
    description=_LEAVE_DESC,
    parameters=_LEAVE_PARAMS,
    handler=_run_leave,
)


# ── Gắn danh mục thật vào khai báo tool ──────────────────────────────────────────────────

_DRAFT_TOOL_NAMES = ("draft_survey_request", "draft_purchase_request", "draft_leave_request")


def inject_catalog_enums(defs, db) -> None:
    """Gắn `enum` danh mục THẬT của môi trường đang chạy vào khai báo 3 tool soạn nháp:
    Phân loại VTBB/NL (`item_group` — chỉ YCBG), pháp nhân nhận hóa đơn (`company`) và
    Loại nghỉ (`leave_type` — chỉ đơn nghỉ phép).

    Model thấy trước danh sách hợp lệ ngay trong schema nên hết bịa tên ngoài danh mục
    ("Thiết bị văn phòng / IT" — lỗi khách bắt được 26/08/2026) thay vì phải gọi sai rồi
    được tool sửa lưng. Phải deepcopy vì các def dùng CHUNG dict `_PARAMS` module-level —
    ghi thẳng enum vào đó là dính sang mọi request sau.
    """
    from copy import deepcopy

    from app.modules.catalog.model import ItemGroup
    from app.modules.company.model import Company
    from app.modules.leave.catalog_model import LeaveType

    try:
        groups = sorted({n for (n,) in db.query(ItemGroup.name)
                         .filter(ItemGroup.is_active.is_(True)).all() if n})
        companies = sorted({n for (n,) in db.query(Company.name)
                            .filter(Company.is_active.is_(True)).all() if n})
        #  Loại nghỉ gắn bằng MÃ (`code`) chứ không bằng tên: tên có dấu, người dùng gọi
        #  mỗi lúc một kiểu, còn mã thì `_pick_leave_type` tra thẳng. Tên đi kèm trong
        #  phần mô tả để model biết mã nào là gì.
        leave_types = [(c, n) for (c, n) in db.query(LeaveType.code, LeaveType.name)
                       .filter(LeaveType.is_active.is_(True))
                       .order_by(LeaveType.sort_order, LeaveType.id).all() if c]
    except Exception:  # noqa: BLE001 - danh mục lỗi thì giữ khai báo tĩnh, không sập lượt chat
        return
    if not groups and not companies and not leave_types:
        return

    for d in defs:
        if d.name not in _DRAFT_TOOL_NAMES:
            continue
        params = deepcopy(d.parameters)
        props = params.get("properties", {})
        if groups:
            item_group = (props.get("lines", {})
                          .get("items", {}).get("properties", {}).get("item_group"))
            if item_group is not None:
                item_group["enum"] = groups
        if companies:
            company = props.get("company")
            if company is not None:
                company["enum"] = companies
        leave_type = props.get("leave_type")
        if leave_types and leave_type is not None:
            leave_type["enum"] = [c for c, _ in leave_types]
            leave_type["description"] += (" Danh mục hiện có: "
                                          + " · ".join(f"{c} ({n})" for c, n in leave_types) + ".")
        d.parameters = params

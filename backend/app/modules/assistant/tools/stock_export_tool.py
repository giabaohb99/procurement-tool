"""bao-CR-810 (plan `doc/erp/kho/plans/261225-tro-ly-xuat-bao-cao-kho/plan.md`): `export_stock_report`, Trợ lý xuất Excel một báo
cáo Kho.

Gốc rễ lượt kiểm 8 L8-3: `export_excel_file` bắt model chép từng dòng số liệu ra tham số, tồn cả một kho chạm trần chữ đầu ra
nên lời gọi bị cắt, công cụ không chạy, câu trả lời rỗng. Công cụ này chỉ nhận MÃ báo cáo và bộ lọc gõ bằng mã / tên; máy đổi
tên ra id rồi gọi CHÍNH route xuất của màn Báo cáo kho trong tiến trình (`route_call`): `GET /api/stock/reports/{code}/export`;
số dòng đọc từ tệp vừa dựng (`_row_count`). Quyền (`stock.export`), phạm vi pháp nhân, che cột tiền khi
thiếu `stock_value.read`, khối chữ đầu tệp, dòng Tổng, nhật ký đều là của route, không viết lại. Tệp lưu như tệp của
`export_excel_file`: StoredFile của NGƯỜI HỎI, chỉ người đó tải được.
"""
from __future__ import annotations

from urllib.parse import urlencode

from fastapi import HTTPException

from .base import ToolContext, ToolSpec

KIND = "stock_report_export"
REPORTS = ("KB03", "KB05", "KB06", "KB08", "KB16")       # đợt 1 (A1 chốt 25/12); thêm mẫu = thêm mã vào đây
VALUE_REPORTS = {"KB16"}
TEXT_MAX = 100
XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
NOT_FOUND = "Không thấy {what} {text!r} trong phạm vi kho bạn được xem."
#  Tham số công cụ → kiểu ô lọc của báo cáo (`report_service.Filter.type` / khóa). Một tham số chỉ áp cho báo cáo có ô đó.
_BY_TYPE = {"warehouse": ("warehouse", "warehouse_group"), "company": ("company",), "product_code": ("product",),
            "brand": ("brand",), "supplier": ("supplier",), "item_group": ("item_group",)}
_BY_KEY = ("date_from", "date_to", "lot_no", "expiring_days", "expired", "include_no_lot", "only_need", "group_by")


class _Ask(Exception):
    """Cần người dùng nói rõ (tên trùng nhiều kho / nhiều mã, giá trị không hợp lệ): Trợ lý hỏi lại, không tự chọn."""


def _route(name: str):
    from app.modules.stock import report_controller

    return getattr(report_controller, name)


def _subtree(db, warehouse_id: int) -> set[int]:
    from app.modules.catalog.model import Warehouse

    ids, frontier = {warehouse_id}, {warehouse_id}
    for _ in range(3):                       # kho tổng → kho vật lý → ngăn
        frontier = {i for (i,) in db.query(Warehouse.id).filter(Warehouse.parent_id.in_(frontier)).all()} - ids
        if not frontier:
            break
        ids |= frontier
    return ids


def _visible(ctx: ToolContext, warehouse) -> bool:
    """Kho trong phạm vi xem kho (`stock.read`) của người hỏi: phạm vi rộng, hoặc có dòng sổ kho trong phạm vi ở kho đó hay ngăn
    của nó. Ngoài phạm vi và không có trả CÙNG một câu (tinh thần rà gộp 25/12 T2)."""
    from app.core.scoping import scope_condition
    from app.modules.stock.model import StockLedger

    cond = scope_condition(StockLedger, "stock", ctx.user, ctx.profile, "read")
    if cond is None:
        return True
    return ctx.db.query(StockLedger.id).filter(cond, StockLedger.warehouse_id.in_(_subtree(ctx.db, warehouse.id))).first() is not None


def _warehouse_id(ctx: ToolContext, text: str) -> int:
    from .stock_draft_tool import _Bad, _find_warehouse

    try:
        warehouse = _find_warehouse(ctx.db, ctx.user, text, "kho", allow=lambda w: _visible(ctx, w))
    except _Bad as error:
        if str(error).startswith("Không thấy"):
            raise _Ask(NOT_FOUND.format(what="kho", text=text)) from None
        raise _Ask(str(error).replace(": hỏi người dùng đúng mã kho.", ". Cho biết đúng mã kho.")) from None
    if not _visible(ctx, warehouse):                   # khớp đúng mã thì `_find_warehouse` chưa xét phạm vi
        raise _Ask(NOT_FOUND.format(what="kho", text=text))
    return int(warehouse.id)


def _one(rows: list, what: str, text: str, label) -> int:
    rows = list({r.id: r for r in rows}.values())
    if not rows:
        raise _Ask(f"Không thấy {what} {text!r}.")
    if len(rows) > 1:
        raise _Ask(f"Có {len(rows)} {what} khớp {text!r} ({', '.join(label(r) for r in rows[:5])}). Cho biết đúng mã.")
    return int(rows[0].id)


def _company_id(ctx: ToolContext, text: str) -> int:
    from .stock_draft_tool import _companies_named

    return _one(_companies_named(ctx.db, text), "công ty", text, lambda c: c.code or c.name)


def _product_id(ctx: ToolContext, text: str) -> int:
    from app.modules.product.model import Product

    from .stock_draft_tool import _plain

    exact = ctx.db.query(Product).filter(Product.code == text).all()
    if exact:
        return int(exact[0].id)
    key = _plain(text)
    rows = ctx.db.query(Product).filter(Product.is_active.is_(True)).order_by(Product.id).all() if len(key) >= 3 else []
    return _one([p for p in rows if key in _plain(p.name)], "mã hàng", text, lambda p: f"{p.code} {p.name}")


def _brand_id(ctx: ToolContext, text: str) -> int:
    from app.modules.product.model import ProductBrand

    from .stock_draft_tool import _plain, _same

    if _plain(text) in ("none", "chua co", "chua co thuong hieu", "khong thuong hieu"):
        return 0
    rows = [b for b in ctx.db.query(ProductBrand).all() if _same(text, b.code, b.name)]
    return _one(rows, "thương hiệu", text, lambda b: b.code or b.name)


def _supplier_id(ctx: ToolContext, text: str) -> int:
    from app.modules.supplier.model import Supplier

    from .stock_draft_tool import _plain

    exact = ctx.db.query(Supplier).filter(Supplier.code == text).all()
    if exact:
        return int(exact[0].id)
    key = _plain(text)
    rows = ctx.db.query(Supplier).order_by(Supplier.id).all() if len(key) >= 3 else []
    see = ctx.can("supplier")
    return _one([s for s in rows if key in _plain(s.name)], "nhà cung cấp, nơi gia công", text,
                (lambda s: f"{s.code} {s.name}") if see else (lambda s: s.code or "?"))


def _item_group(ctx: ToolContext, text: str) -> str:
    """Phân loại hàng: báo cáo lọc bằng ĐÚNG chữ `Product.item_group`, nên đổi chữ người dùng gõ ra đúng một giá trị đang có."""
    from app.modules.product.model import Product

    from .stock_draft_tool import _plain

    values = sorted({g for (g,) in ctx.db.query(Product.item_group).distinct() if g})
    key = _plain(text)
    same = [g for g in values if _plain(g) == key] or [g for g in values if key and key in _plain(g)]
    if len(same) == 1:
        return same[0]
    pool = same or values
    raise _Ask(f"{'Có ' + str(len(same)) + ' phân loại hàng khớp' if same else 'Không thấy phân loại hàng'} {text!r}"
               f"{' (' + ', '.join(pool[:8]) + ')' if pool else ''}. Cho biết đúng phân loại.")


_RESOLVERS = {"warehouse": _warehouse_id, "company": _company_id, "product_code": _product_id, "brand": _brand_id,
              "supplier": _supplier_id, "item_group": _item_group}


def _text(value) -> str:
    return str(value).strip()[:TEXT_MAX] if value not in (None, "") else ""


def build_query(ctx: ToolContext, report, args: dict) -> tuple[dict, list[str], list[str]]:
    """Đổi tham số công cụ ra chuỗi truy vấn của route báo cáo. Trả (query, giả định, tham số bỏ qua)."""
    by_type = {f.type: f for f in report.filters}
    by_key = {f.key: f for f in report.filters}
    query: dict = {}
    assumptions: list[str] = []
    ignored: list[str] = []
    for arg, types in _BY_TYPE.items():
        text = _text(args.get(arg))
        if not text:
            continue
        target = next((by_type[t] for t in types if t in by_type), None)
        if target is None:
            ignored.append(arg)
            continue
        query[target.key] = _RESOLVERS[arg](ctx, text)
    for key in _BY_KEY:
        value = args.get(key)
        if value in (None, ""):
            continue
        f = by_key.get(key)
        if f is None:
            ignored.append(key)
            continue
        if f.type == "bool":
            query[key] = "1" if value is True or str(value).strip().lower() in ("1", "true", "yes", "co") else "0"
        elif f.type == "select":
            options = {str(v): label for v, label in f.options}
            if str(value) not in options:
                raise _Ask(f"{f.label}: chọn một trong {', '.join(f'{k} ({v})' for k, v in options.items())}.")
            query[key] = str(value)
        else:
            query[key] = _text(value)
    if report.code == "KB03" and "date_from" not in query:
        assumptions.append(f"Người dùng chưa nói ngày bắt đầu: lấy từ đầu tháng này tới {query['date_to']}."
                           if "date_to" in query else
                           "Người dùng chưa nói kỳ: lấy từ đầu tháng này tới hôm nay (cột cuối kỳ là tồn hiện tại).")
    return query, assumptions, ignored


def _export_bytes(ctx: ToolContext, code: str, query: dict) -> tuple[bytes, str]:
    """Chạy đúng route xuất Excel của màn Báo cáo kho, trả (byte tệp, tên tệp do route đặt)."""
    from .route_call import _resolve, fake_request

    fn = _route("export_stock_report")
    request = fake_request(query)
    resp = fn(**_resolve(fn, ctx.db, ctx.user, {**query, "code": code}, request))
    disposition = resp.headers.get("content-disposition", "")
    name = disposition.split('filename="', 1)[-1].rstrip('"') if 'filename="' in disposition else f"bao-cao-kho-{code.lower()}.xlsx"
    return bytes(resp.body), name


def _row_count(body: bytes) -> int | None:
    """Số dòng dữ liệu của tệp route vừa dựng, đọc từ vùng lọc tự động (`write_xlsx` đặt từ dòng tiêu đề tới dòng dữ liệu cuối,
    không gồm dòng Tổng) để khỏi dựng báo cáo lần hai chỉ để lấy tổng. Không đọc được thì None."""
    import re
    import zipfile
    from io import BytesIO

    try:
        with zipfile.ZipFile(BytesIO(body)) as book:
            name = next(n for n in book.namelist() if n.startswith("xl/worksheets/sheet"))
            found = re.search(rb'<autoFilter ref="[A-Z]+(\d+):[A-Z]+(\d+)"', book.read(name))
    except (zipfile.BadZipFile, StopIteration, KeyError):
        return None
    return int(found.group(2)) - int(found.group(1)) if found else None


def _header(ctx: ToolContext, report, query: dict) -> list[str]:
    """Kỳ và bộ lọc ghi bằng tên, lấy từ chính khối chữ đầu tệp của route (bỏ dòng tên báo cáo, người xuất, giờ xuất)."""
    from .route_call import fake_request

    lines = _route("_export_header")(report, fake_request(query), ctx.db, ctx.user)
    return [ln for ln in lines[1:] if not ln.startswith(("Người xuất:", "Giờ xuất:"))]


def export_stock_report(ctx: ToolContext, args: dict) -> dict:
    from app.modules.stock.report_service import REPORTS_BY_CODE

    from .export_tool import _store_report_file
    from .route_call import call_route

    code = _text(args.get("report")).upper()
    if code not in REPORTS:
        return {"error": f"Chỉ xuất được các báo cáo {', '.join(REPORTS)}. Báo cáo khác mở màn Kho › Báo cáo kho rồi bấm Xuất Excel.",
                "screen": "/inventory/reports"}
    screen = f"/inventory/reports/{code}"
    if not ctx.can("stock", "export"):
        return {"denied": True, "reason": "Bạn không có quyền xuất báo cáo kho.", "screen": screen}
    if code in VALUE_REPORTS and not ctx.can("stock_value", "read"):
        return {"denied": True, "reason": "Báo cáo giá trị tồn cần quyền xem giá trị kho.", "screen": screen}
    report = REPORTS_BY_CODE[code]
    try:
        query, assumptions, ignored = build_query(ctx, report, args)
    except _Ask as ask:
        return {"error": f"CHƯA xuất tệp. {ask}", "ask": str(ask)}
    try:
        body, filename = _export_bytes(ctx, code, query)
        total = _row_count(body)
        if total is None:
            data = call_route(_route("get_stock_report"), ctx.db, ctx.user, {**query, "code": code, "page": 1, "page_size": 1})
            total = int(data.get("total") or 0)
    except HTTPException as error:
        #  Ô bắt buộc trống, ngày sai, quá trần dòng của tệp xuất: câu của route, nói lại cho người dùng (lọc hẹp lại).
        return {"error": f"CHƯA xuất tệp: {error.detail}", "screen": screen}
    screen = f"{screen}?{urlencode(query)}" if query else screen
    out = _store_report_file(ctx, body, filename.rsplit(".", 1)[0], ".xlsx", XLSX_MIME, total)
    out.update({"kind": KIND, "report": code, "title": report.title, "rows": total, "filters": _header(ctx, report, query),
                "assumptions": assumptions, "screen": screen})
    notes = [f"Tệp có {total} dòng, đúng như màn {code} {report.title} với cùng bộ lọc."]
    if not ctx.can("stock_value", "read"):
        notes.append("Không có cột tiền vì người hỏi không có quyền xem giá trị kho.")
    if ignored:
        notes.append(f"Báo cáo này không lọc theo: {', '.join(ignored)} (đã bỏ qua, nói cho người dùng).")
    notes.append("Trả lời: tên báo cáo, các dòng filters, số dòng, giả định nếu có; bảo bấm nút Tải báo cáo, đừng tự chèn link.")
    out["note"] = " ".join(notes)
    return out


_PARAMS = {"type": "object", "properties": {
    "report": {"type": "string", "enum": list(REPORTS),
               "description": ("KB03 nhập xuất tồn theo kỳ (cả câu xuất tồn kho thường ngày), KB05 tồn theo lô và hạn dùng, KB06 cần "
                               "đặt thêm, KB08 tồn tại nơi gia công, KB16 giá trị tồn theo kho.")},
    "warehouse": {"type": "string", "maxLength": TEXT_MAX, "description": "Mã hoặc tên kho người dùng nói (Dego Cần Thơ)."},
    "company": {"type": "string", "maxLength": TEXT_MAX, "description": "Mã hoặc tên công ty."},
    "product_code": {"type": "string", "maxLength": TEXT_MAX, "description": "Mã hàng (hoặc một phần tên hàng)."},
    "brand": {"type": "string", "maxLength": TEXT_MAX, "description": "Mã hoặc tên thương hiệu; none là hàng chưa có thương hiệu."},
    "supplier": {"type": "string", "maxLength": TEXT_MAX, "description": "KB06, KB08: mã hoặc tên nhà cung cấp, nơi gia công."},
    "item_group": {"type": "string", "maxLength": TEXT_MAX, "description": "KB03, KB05, KB06, KB16: phân loại hàng (Nguyên liệu...)."},
    "lot_no": {"type": "string", "maxLength": 50, "description": "KB05: số lô người dùng nói (xuất Excel lô DEMO-T22)."},
    "date_from": {"type": "string", "description": "KB03: từ ngày YYYY-MM-DD; trống là đầu tháng này."},
    "date_to": {"type": "string", "description": "KB03: đến ngày; KB16: tính đến ngày. YYYY-MM-DD, trống là hôm nay."},
    "expiring_days": {"type": "integer", "minimum": 0, "maximum": 3650, "description": "KB05: lô hết hạn trong số ngày tới."},
    "expired": {"type": "boolean", "description": "KB05: chỉ lô đã hết hạn."},
    "include_no_lot": {"type": "boolean", "description": "KB05: gồm hàng không lô."},
    "only_need": {"type": "boolean", "description": "KB06: chỉ dòng cần đặt thêm (mặc định có)."},
    "group_by": {"type": "string", "maxLength": 20,
                 "description": "KB03: detail / product / site / misa; KB08: processor / product."}},
    "required": ["report"]}

EXPORT_STOCK_REPORT_SPEC = ToolSpec(
    name="export_stock_report",
    description=("Xuất tệp Excel một báo cáo Kho, máy tự lấy số liệu theo đúng quyền và phạm vi người hỏi (cột tiền chỉ có khi được "
                 "xem giá trị kho). Dùng khi người dùng xin xuất Excel / tải tệp tồn kho, nhập xuất tồn, lô sắp hết hạn, hàng cần đặt "
                 "thêm, tồn ở nơi gia công, giá trị tồn. CHỈ gửi mã báo cáo và bộ lọc, KHÔNG chép số liệu; đừng dùng "
                 "export_excel_file cho báo cáo Kho. Tên kho / mã trùng thì công cụ trả ask: hỏi lại đúng câu đó."),
    parameters=_PARAMS,
    handler=export_stock_report,
)

"""Tool CÔNG NỢ PHẢI TRẢ + soạn nháp Yêu cầu thanh toán (YCTT) — chỉ đọc, không ghi.

- `payable_lookup`: "công nợ NCC X tháng này bao nhiêu, còn lại bao nhiêu" — tra khoản nợ
  theo đúng phạm vi quyền `payable` của người hỏi (cùng `apply_scope` với màn Công nợ).
- `draft_payment_request`: "làm yêu cầu thanh toán cho tôi" — CHỌN các khoản nợ còn phải
  trả rồi trả bản đề xuất; giao diện hiện nút mở form tạo YCTT với các khoản đã tick sẵn
  (đi đúng đường `?payables=<ids>` của màn Công nợ), người dùng rà lại và tự bấm Lưu.
  Chỉ chọn khoản `remaining > 0`: bài học từ lỗi phân bổ thanh toán (fix 82ce6ad) — dồn
  tiền vào khoản đã tất toán là công nợ âm.
"""
from datetime import datetime

from sqlalchemy import case, func, or_

from app.core.scoping import apply_scope
from app.modules.payable.model import Payable
from app.modules.payable.service import (ST_PAID, invoice_date_expr, invoice_date_map,
                                         join_invoice_date, status_label)

from .base import ToolContext, ToolSpec, denied
from .draft_tool import _clean_text

MAX_ROWS = 30          # trần dòng liệt kê của payable_lookup
MAX_DRAFT_LINES = 50   # trần khoản nợ đưa vào một bản nháp YCTT — nhiều hơn thì lập tay

_SOURCE_LABELS = {"goods": "Tiền hàng", "shipping": "Tiền vận chuyển"}


def _match_company(db, raw: str):
    """Khớp tên/tên tắt/mã công ty (không phân biệt hoa thường) với danh mục đang hoạt động.

    Trả (company, danh_sách_tên_hợp_lệ). Khác `_apply_company` của draft_tool: ở đây company
    là BỘ LỌC dữ liệu — khớp sai là lọc nhầm nợ của pháp nhân khác, nên không khớp thì phải
    chặn lại chứ không lặng lẽ bỏ qua.
    """
    from app.modules.company.model import Company

    rows = db.query(Company).filter(Company.is_active.is_(True)).all()
    q = raw.strip().lower()
    hit = next((c for c in rows
                if q in {(c.name or "").strip().lower(), (c.short_name or "").strip().lower(),
                         (c.code or "").strip().lower()}), None)
    return hit, sorted(c.name for c in rows if c.name)


def _scoped_payables(ctx: ToolContext, args: dict, scoped: bool = True):
    """Query khoản nợ đã gác phạm vi + các bộ lọc chung của cả hai tool.

    Trả (query, company_hit, loi) — `loi` khác None nghĩa là tham số sai, trả thẳng cho model.
    `scoped=False` (bao-CR-414 GĐ4): cùng bộ lọc nhưng KHÔNG gác phạm vi — chỉ để tính con
    số "Tổng nợ NCC" đối chiếu, không bao giờ dùng để liệt kê từng khoản.
    """
    q = ctx.db.query(Payable)
    if scoped:
        q = apply_scope(q, Payable, "payable", ctx.user, ctx.profile)
    else:
        #  Plan Sản xuất điều 52: vai giới hạn theo nguồn không được thấy tổng nợ của nguồn khác (rà của Agent 4).
        from app.core.scoping import allowed_sources

        sources = allowed_sources(ctx.profile, "payable", "read")
        if sources is not None:
            q = q.filter(Payable.source_type.in_(sources or [""]))

    company = _clean_text(args.get("company"), 255)
    company_hit = None
    if company:
        company_hit, matched_name = _match_company(ctx.db, company)
        if company_hit is None:
            return None, None, {"error": f"Không có công ty '{company}' trong danh mục — "
                                         "nêu danh sách hợp lệ (companies) để người dùng chọn.",
                                "companies": matched_name}
        q = q.filter(Payable.company_id == company_hit.id)

    supplier = _clean_text(args.get("supplier"), 255)
    if supplier:
        like = f"%{supplier}%"
        q = q.filter(or_(Payable.supplier_code.like(like), Payable.supplier_name.like(like)))

    date_from = _clean_text(args.get("date_from"), 10)
    if date_from:
        q = q.filter(Payable.incur_date != "", Payable.incur_date >= date_from)
    date_to = _clean_text(args.get("date_to"), 10)
    if date_to:
        q = q.filter(Payable.incur_date != "", Payable.incur_date <= date_to)

    # bao-CR-273 — lọc theo HẠN TRẢ: "cần thanh toán tháng này" là due_date chứ không phải
    # ngày phát sinh. Khoản không có hạn trả bị loại khi bộ lọc này được dùng.
    due_from = _clean_text(args.get("due_from"), 10)
    if due_from:
        q = q.filter(Payable.due_date != "", Payable.due_date >= due_from)
    due_to = _clean_text(args.get("due_to"), 10)
    if due_to:
        q = q.filter(Payable.due_date != "", Payable.due_date <= due_to)

    # bao-CR-309 — lọc theo NGÀY HÓA ĐƠN, bám đúng cặp lọc mà màn Công nợ có từ bao-CR-305.
    # Ngày này không nằm trên `tab_payable` mà dò dọc chuỗi chứng từ, nên mượn nguyên join +
    # biểu thức của phân hệ công nợ thay vì chép luật lần nữa — lệch luật là màn hình một
    # đằng trợ lý một nẻo. Hai join đều 1-1 nên không nhân dòng, group_by/sum vẫn đúng.
    inv_from = _clean_text(args.get("invoice_from"), 10)
    inv_to = _clean_text(args.get("invoice_to"), 10)
    if inv_from or inv_to:
        q = join_invoice_date(q)
        inv_expr = invoice_date_expr()
        if inv_from:
            q = q.filter(inv_expr >= inv_from)
        if inv_to:
            q = q.filter(inv_expr <= inv_to)
    return q, company_hit, None


def _payable_out(p: Payable, invoice_date: str = "") -> dict:
    #  `invoice_date` do người gọi gom sẵn cho cả danh sách bằng `invoice_date_map`
    #  (bao-CR-436) — ngày này phải dò dọc chuỗi chứng từ nên hỏi theo từng khoản là
    #  mỗi dòng thêm hai lượt vào cơ sở dữ liệu.
    return {
        "payable_id": p.id,
        "supplier_code": p.supplier_code,
        "supplier_name": p.supplier_name,
        "source_type": _SOURCE_LABELS.get(p.source_type, p.source_type),
        "po_code": p.po_code,
        "invoice_no": p.invoice_no,
        # Ba mốc ngày khác nhau, đừng gộp: ngày hóa đơn (chứng từ NCC) · ngày phát sinh
        # (nhận hàng) · hạn trả.
        "invoice_date": invoice_date,
        "incur_date": p.incur_date,
        "due_date": p.due_date,
        "total": float(p.total or 0),
        "paid_amount": float(p.paid_amount or 0),
        "remaining": float(p.remaining or 0),
        "status": status_label(p.status),
    }


# ── payable_lookup ──────────────────────────────────────────────────────────────────────

def _grouped_out(ctx: ToolContext, q, overdue, total, group_by: str) -> dict:
    """bao-CR-273 — tổng hợp NHÓM theo NCC/công ty trên TOÀN BỘ kết quả lọc.

    Trả lời "bao nhiêu NCC cần trả / công ty nào nợ nhiều nhất" bằng số thật thay vì để
    model tự đếm trên danh sách liệt kê trần 30 dòng (đếm thiếu khi nhiều hơn).
    """
    keys = ((Payable.supplier_code, Payable.supplier_name) if group_by == "supplier"
            else (Payable.company_id,))
    agg = (q.with_entities(
               *keys,
               func.count(Payable.id),
               func.coalesce(func.sum(Payable.total), 0),
               func.coalesce(func.sum(Payable.paid_amount), 0),
               func.coalesce(func.sum(Payable.remaining), 0),
               func.coalesce(func.sum(overdue), 0))
           .group_by(*keys)
           .order_by(func.coalesce(func.sum(Payable.remaining), 0).desc())
           .all())

    names: dict[int, str] = {}
    if group_by == "company":
        from app.modules.company.model import Company

        ids = [r[0] for r in agg if r[0]]
        if ids:
            names = {c.id: c.name for c in
                     ctx.db.query(Company).filter(Company.id.in_(ids)).all()}

    groups = []
    for r in agg[:MAX_ROWS]:
        if group_by == "supplier":
            head, n = {"supplier_code": r[0], "supplier_name": r[1]}, 2
        else:
            head, n = {"company_id": r[0], "company_name": names.get(r[0], "(không rõ)")}, 1
        groups.append({**head, "count": int(r[n]), "total": float(r[n + 1]),
                       "paid": float(r[n + 2]), "remaining": float(r[n + 3]),
                       "overdue": float(r[n + 4])})

    out = {
        "total": int(total[0]),
        #  ai-CR-216 (§5.6): công nợ ghi bằng VND; `total` = tiền hàng + VAT (sau VAT), `remaining` = còn nợ.
        "currency": "VND", "money_basis": "sau VAT",
        "summary": {"total": float(total[1]), "paid": float(total[2]),
                    "remaining": float(total[3]), "overdue": float(total[4])},
        "group_by": group_by,
        "group_count": len(agg),
        "groups": groups,
    }
    if len(agg) > MAX_ROWS:
        out["note"] = (f"Chỉ liệt kê {MAX_ROWS}/{len(agg)} nhóm nợ nhiều nhất — "
                       "group_count và summary vẫn tính trên toàn bộ.")
    if not agg:
        out["note"] = ("Không có khoản nợ nào khớp điều kiện trong phạm vi người hỏi được "
                       "xem — nói thẳng, đừng bịa số.")
    return out


def _run_lookup(ctx: ToolContext, args: dict) -> dict:
    if not ctx.can("payable"):
        return denied("công nợ phải trả (payable)")

    q, _, error = _scoped_payables(ctx, args)
    if error:
        return error

    status = _clean_text(args.get("status"), 20) or "outstanding"

    def _status_filter(query):
        if status == "outstanding":
            return query.filter(Payable.status != ST_PAID)
        if status == "paid":
            return query.filter(Payable.status == ST_PAID)
        return query

    q = _status_filter(q)

    # Tổng hợp trên TOÀN BỘ kết quả lọc (không chỉ trang liệt kê) — câu "còn lại bao nhiêu"
    # trả lời bằng con số này. Quá hạn = còn nợ mà hạn trả đã qua (cùng công thức /summary).
    today = datetime.now().date().strftime("%Y-%m-%d")
    overdue = case(
        (((Payable.status != ST_PAID) & (Payable.due_date != "") & (Payable.due_date < today)),
         Payable.remaining),
        else_=0,
    )

    def _totals(query):
        return query.with_entities(
            func.count(Payable.id),
            func.coalesce(func.sum(Payable.total), 0),
            func.coalesce(func.sum(Payable.paid_amount), 0),
            func.coalesce(func.sum(Payable.remaining), 0),
            func.coalesce(func.sum(overdue), 0),
        ).one()

    total = _totals(q)

    # bao-CR-414 GĐ4 — người xem phạm vi theo PHÒNG (quản lý thu mua của Nhà máy, thu mua
    # chung bị loại trừ một phòng) chỉ thấy một phần nợ của NCC. Tính thêm bộ số KHÔNG gác
    # phạm vi trên cùng bộ lọc để trợ lý nói được cả hai: "phần của bạn" và "tổng nợ NCC".
    # Chỉ là bốn con số, không liệt kê khoản nào ngoài phạm vi.
    q_all, _, _ = _scoped_payables(ctx, args, scoped=False)
    total_all = _totals(_status_filter(q_all))
    summary_all = None
    if any(abs(float(a) - float(b)) > 0.005 for a, b in zip(total[1:], total_all[1:])):
        summary_all = {"count": int(total_all[0]), "total": float(total_all[1]),
                       "paid": float(total_all[2]), "remaining": float(total_all[3]),
                       "overdue": float(total_all[4])}

    def _attach_all(out: dict) -> dict:
        if summary_all is not None:
            out["summary_all"] = summary_all
            out["scope_note"] = ("summary là PHẦN CỦA NGƯỜI HỎI (đúng phạm vi phòng họ được "
                                 "xem); summary_all là TỔNG NỢ NCC toàn hệ trên cùng bộ lọc. "
                                 "Nói rõ hai con số, đừng gộp làm một.")
        return out

    group_by = _clean_text(args.get("group_by"), 20)
    if group_by:
        if group_by not in ("supplier", "company"):
            return {"error": "group_by chỉ nhận supplier | company."}
        return _attach_all(_grouped_out(ctx, q, overdue, total, group_by))

    limit = args.get("limit")
    limit = max(1, min(int(limit), MAX_ROWS)) if isinstance(limit, (int, float)) else 20
    rows = q.order_by(Payable.due_date.asc(), Payable.id.desc()).limit(limit).all()
    inv_dates = invoice_date_map(ctx.db, rows)

    out = {
        "total": int(total[0]),
        #  ai-CR-216 (§5.6): công nợ ghi bằng VND; `total` = tiền hàng + VAT (sau VAT), `remaining` = còn nợ.
        "currency": "VND", "money_basis": "sau VAT",
        "summary": {"total": float(total[1]), "paid": float(total[2]),
                    "remaining": float(total[3]), "overdue": float(total[4])},
        "items": [_payable_out(p, inv_dates.get(p.id, "")) for p in rows],
        "has_more": int(total[0]) > len(rows),
    }
    if total[0] > limit:
        out["note"] = (f"Chỉ liệt kê {limit}/{total[0]} khoản tới hạn sớm nhất — summary vẫn "
                       "tính trên toàn bộ.")
    if not total[0]:
        out["note"] = ("Không có khoản nợ nào khớp điều kiện trong phạm vi người hỏi được "
                       "xem — nói thẳng, đừng bịa số.")

    # CR-268 — kết quả gom về ĐÚNG MỘT NCC mà NCC đó còn TIỀN TREO trả trước thì đính kèm
    # để trợ lý chủ động gợi ý cấn trừ. Treo là dữ liệu phân hệ YCTT nên phải có quyền
    # payment_request mới được xem — không vòng qua hàng rào bằng tool công nợ.
    supplier_codes = {p.supplier_code for p in rows if p.supplier_code}
    from app.core.scoping import allowed_sources

    #  Tiền treo là của yêu cầu thanh toán nguồn `goods`: vai giới hạn nguồn (bên Sản xuất) không xem (plan điều 52).
    hanging_ok = allowed_sources(ctx.profile, "payment_request", "read") is None
    if len(supplier_codes) == 1 and ctx.can("payment_request") and hanging_ok:
        from app.modules.payment_request.service import summarize_hanging

        hang = summarize_hanging(ctx.db, next(iter(supplier_codes)))
        if hang["total"] > 0.01:
            unlinked = round(sum(it["hanging"] for it in hang["items"] if not it["po_code"]), 2)
            out["prepay_hanging"] = {
                "total": hang["total"],
                "unlinked": unlinked,
                "items": hang["items"],
                "hint": ("NCC này còn TIỀN TREO trả trước (CR-268) — nhắc người dùng cấn "
                         "trừ trước khi chi thêm. Phần KHÔNG gắn đơn (unlinked): đường "
                         "CHÍNH là ghi phần 'Cấn trừ trả trước' ngay trên phiếu YCTT "
                         "tiếp theo (hộp thoại tạo YCTT ở đơn mua hàng gợi ý sẵn, trừ "
                         "thật khi phiếu được DUYỆT — CR-260); đường phụ là nút Cấn trừ "
                         "(icon cái cân) trên màn Công nợ. Cả hai đều trừ tối đa = "
                         "min(treo, nợ còn lại). Phần gắn đơn sẽ TỰ đối trừ khi đơn đó "
                         "nhận hàng, không cần thao tác. Nghiệp vụ đầy đủ: "
                         "doc/erp/thu-mua/chuc-nang/14-yeu-cau-thanh-toan.md mục F."),
            }
    return _attach_all(out)


PAYABLE_LOOKUP_SPEC = ToolSpec(
    name="payable_lookup",
    description=(
        "Tra CÔNG NỢ PHẢI TRẢ cho nhà cung cấp (khoản nợ sinh ra khi nhận hàng) — dùng cho "
        "câu 'công nợ NCC X tháng này bao nhiêu', 'còn nợ NCC nào bao nhiêu tiền', 'khoản "
        "nào quá hạn chưa trả'. Kết quả có summary (tổng nợ / đã trả / CÒN LẠI / quá hạn) "
        "tính trên toàn bộ kết quả lọc, kèm từng khoản nợ với payable_id — muốn lập Yêu cầu "
        "thanh toán từ các khoản này thì gọi tiếp draft_payment_request và truyền đúng các "
        "payable_id đó. Mặc định chỉ lấy khoản CÒN PHẢI TRẢ. Có BA MỐC NGÀY khác nhau, chọn "
        "đúng cặp: date_from/date_to = ngày PHÁT SINH nợ (lúc nhận hàng); due_from/due_to = "
        "HẠN TRẢ, dùng cho 'cần thanh toán tháng này/tuần này'; invoice_from/invoice_to = "
        "NGÀY HÓA ĐƠN trên chứng từ NCC, dùng cho 'hóa đơn tháng 8', 'nợ theo hóa đơn kỳ "
        "này' — đúng cặp lọc màn Công nợ đang có. Câu 'bao nhiêu NCC cần trả / công ty nào nợ nhiều nhất' "
        "thì truyền group_by=supplier|company — trả tổng hợp từng nhóm (số khoản / còn nợ / "
        "quá hạn) tính trên TOÀN BỘ kết quả lọc, ĐỪNG tự đếm trên danh sách liệt kê vì danh "
        "sách có trần dòng. Lọc về đúng một NCC mà NCC đó "
        "còn TIỀN TREO trả trước (CR-268) thì kết quả kèm `prepay_hanging` — đọc `hint` "
        "trong đó để gợi ý người dùng cấn trừ trước khi lập phiếu chi mới."
    ),
    parameters={
        "type": "object",
        "properties": {
            "supplier": {
                "type": "string",
                "description": "Mã hoặc tên (một phần) nhà cung cấp để lọc. Bỏ trống = mọi NCC.",
            },
            "company": {
                "type": "string",
                "description": "Pháp nhân/công ty NỢ TIỀN — điền đúng tên/mã trong danh mục "
                               "khi người dùng nêu; bỏ trống = mọi công ty được xem.",
            },
            "status": {
                "type": "string",
                "enum": ["outstanding", "paid", "all"],
                "description": "outstanding = còn phải trả (mặc định) | paid = đã tất toán "
                               "| all = tất cả.",
            },
            "date_from": {"type": "string",
                          "description": "Ngày phát sinh nợ từ, YYYY-MM-DD (tùy chọn)."},
            "date_to": {"type": "string",
                        "description": "Ngày phát sinh nợ đến, YYYY-MM-DD (tùy chọn)."},
            "due_from": {"type": "string",
                         "description": "HẠN TRẢ từ ngày, YYYY-MM-DD — dùng cho 'cần thanh "
                                        "toán trong tháng/tuần' (tùy chọn)."},
            "due_to": {"type": "string",
                       "description": "HẠN TRẢ đến ngày, YYYY-MM-DD (tùy chọn)."},
            "invoice_from": {"type": "string",
                             "description": "NGÀY HÓA ĐƠN từ ngày, YYYY-MM-DD — dùng khi "
                                            "người dùng nói 'hóa đơn tháng ...' (tùy chọn)."},
            "invoice_to": {"type": "string",
                           "description": "NGÀY HÓA ĐƠN đến ngày, YYYY-MM-DD (tùy chọn)."},
            "group_by": {
                "type": "string",
                "enum": ["supplier", "company"],
                "description": "Trả TỔNG HỢP NHÓM thay vì liệt kê từng khoản: supplier = "
                               "gom theo NCC, company = gom theo công ty nợ tiền. Dùng cho "
                               "'bao nhiêu NCC cần trả', 'công ty nào nợ nhiều nhất'.",
            },
            "limit": {"type": "integer",
                      "description": f"Số khoản liệt kê tối đa, mặc định 20, trần {MAX_ROWS}."},
        },
    },
    handler=_run_lookup,
)


# ── draft_payment_request ───────────────────────────────────────────────────────────────

_DRAFT_DESC = (
    "SOẠN SẴN dữ liệu cho phiếu Yêu cầu thanh toán (YCTT) từ các khoản CÔNG NỢ CÒN PHẢI TRẢ. "
    "KHÔNG tạo phiếu — chỉ chọn khoản nợ và trả bản đề xuất; giao diện sẽ hiện nút mở form "
    "tạo YCTT với các khoản đã tick sẵn để người dùng rà lại và tự bấm Lưu. Gọi khi người "
    "dùng muốn lập yêu cầu/đề nghị thanh toán công nợ cho NCC. Cách chọn khoản nợ, ưu tiên "
    "theo thứ tự: (1) đã gọi payable_lookup trong hội thoại thì truyền đúng danh sách "
    "payable_ids người dùng muốn trả; (2) chưa tra thì truyền supplier (bắt buộc nếu không "
    "có payable_ids) + company + một trong ba cặp mốc ngày nếu người dùng nêu — tool "
    "tự lấy các khoản còn phải trả khớp điều kiện ('trả các khoản tới hạn tháng này' = lọc "
    "due_from/due_to theo HẠN TRẢ; 'trả các hóa đơn tháng 8' = lọc invoice_from/invoice_to "
    "theo NGÀY HÓA ĐƠN; date_from/date_to là ngày PHÁT SINH nợ). "
    "Khoản đã tất toán bị loại tự động. NCC còn TIỀN TREO trả "
    "trước thì bản nháp chia sẵn phần 'Cấn trừ trả trước' theo FIFO (draft.offsets + "
    "offset_total + cash_total — chi thật = còn lại trừ cấn trừ, thực thi khi phiếu được "
    "DUYỆT theo CR-260) và form mở ra điền sẵn cột cấn trừ. Sau khi gọi, báo người dùng bấm "
    "nút 'Tạo đề nghị thanh toán' dưới câu trả lời — nhấn mạnh phiếu CHƯA được tạo, số tiền "
    "đề nghị mặc định bằng số còn lại từng khoản và sửa được trên form. Qua cổng MCP (ai-CR-236): người dùng "
    "đồng ý thì gọi confirm_draft(kind=\"payment\") với đúng bản nháp — phiếu chỉ lưu Nháp, người lập tự vào web bấm "
    "Gửi duyệt."
)


def _run_draft(ctx: ToolContext, args: dict) -> dict:
    # Cần cả hai: quyền tạo YCTT (không có thì soạn hộ cũng vô ích) và quyền xem công nợ
    # (bản nháp lộ số nợ + tên NCC — không được vòng qua hàng rào của payable_lookup).
    if not ctx.can("payment_request", "create"):
        return {"denied": True,
                "error": "Người dùng không có quyền tạo Yêu cầu thanh toán "
                         "(payment_request.create)."}
    if not ctx.can("payable"):
        return {"denied": True,
                "error": "Người dùng không có quyền xem công nợ phải trả (payable) nên "
                         "không chọn được khoản nợ để lập phiếu."}

    raw_ids = args.get("payable_ids")
    ids = [int(x) for x in raw_ids if isinstance(x, (int, float))] if isinstance(raw_ids, list) else []
    if not ids and not _clean_text(args.get("supplier"), 255):
        return {"error": "Cần payable_ids (từ payable_lookup) hoặc tối thiểu supplier để "
                         "biết trả nợ cho NCC nào — hỏi người dùng rồi gọi lại."}

    q, _, error = _scoped_payables(ctx, args)
    if error:
        return error
    if ids:
        q = q.filter(Payable.id.in_(ids[:MAX_DRAFT_LINES]))
    # Chỉ khoản còn phải trả — tiền dồn vào khoản đã tất toán là công nợ âm (lỗi 82ce6ad).
    q = q.filter(Payable.status != ST_PAID, Payable.remaining > 0)

    total_matched = q.count()
    rows = q.order_by(Payable.due_date.asc(), Payable.id.desc()).limit(MAX_DRAFT_LINES).all()
    if not rows:
        return {"error": "Không có khoản nợ CÒN PHẢI TRẢ nào khớp điều kiện trong phạm vi "
                         "người hỏi được xem — nói thẳng với người dùng, đừng tự nới điều "
                         "kiện. Có thể gọi payable_lookup (status=all) để xem vì sao."}

    # Gom theo NCC để model tóm tắt — và vì backend tự TÁCH mỗi NCC một phiếu khi lưu.
    by_supplier: dict[str, dict] = {}
    for p in rows:
        g = by_supplier.setdefault(p.supplier_code or "?", {
            "supplier_code": p.supplier_code, "supplier_name": p.supplier_name,
            "lines": 0, "remaining": 0.0,
        })
        g["lines"] += 1
        g["remaining"] += float(p.remaining or 0)

    # CR-264 — NCC còn TIỀN TREO cấp NCC (không gắn đơn) thì chia sẵn phần cấn trừ theo
    # FIFO trên chính các khoản đã chọn (khoản tới hạn sớm trước, cùng thứ tự liệt kê) —
    # giống hộp thoại tạo YCTT ở ĐMH. Chỉ là ĐỀ XUẤT: form điền sẵn cột 'Cấn trừ trả
    # trước', người dùng sửa/bỏ được; thực thi vẫn ở lúc DUYỆT (CR-260). Treo là dữ liệu
    # phân hệ YCTT nên phải có quyền payment_request.read mới gợi ý — cùng hàng rào với
    # payable_lookup (create không kéo theo read).
    offsets: dict[int, float] = {}
    if ctx.can("payment_request"):
        from app.modules.payment_request.service import get_hanging_lines, line_hanging

        treo_left: dict[tuple, float] = {}
        for p in rows:
            key = (p.supplier_code, p.source_type)
            if key not in treo_left:
                treo = get_hanging_lines(ctx.db, p.supplier_code or "",
                                         p.source_type or "goods", "")
                treo_left[key] = round(sum(line_hanging(t) for _r, t in treo), 2)
            take = round(min(float(p.remaining or 0), treo_left[key]), 2)
            if take > 0.01:
                offsets[p.id] = take
                treo_left[key] = round(treo_left[key] - take, 2)
                g = by_supplier.get(p.supplier_code or "?")
                if g is not None:
                    g["offset"] = round(g.get("offset", 0.0) + take, 2)

    result = {
        "status": "ready",
        "draft": {
            #  `kind` để giao diện chat phân biệt với bản nháp YCBG/YCMH/nghỉ phép.
            "kind": "payment_request",
            "payable_ids": [p.id for p in rows],
            "suppliers": list(by_supplier.values()),
            "total_remaining": round(sum(float(p.remaining or 0) for p in rows), 2),
        },
        "total": len(rows),
        "reminder": "Phiếu CHƯA được tạo. Hãy tóm tắt các khoản nợ đã chọn (NCC, số khoản, "
                    "tổng còn lại) và mời người dùng bấm nút 'Tạo đề nghị thanh toán' dưới "
                    "câu trả lời — form mở ra đã tick sẵn các khoản này, số tiền đề nghị "
                    "mặc định bằng số CÒN LẠI từng khoản, sửa được trước khi Lưu.",
    }
    if offsets:
        offset_total = round(sum(offsets.values()), 2)
        result["draft"]["offsets"] = offsets
        result["draft"]["offset_total"] = offset_total
        result["draft"]["cash_total"] = round(result["draft"]["total_remaining"] - offset_total, 2)
        result["reminder"] += (
            f" NCC còn TIỀN TREO trả trước: đã chia sẵn phần cấn trừ {offset_total:,.0f} đ "
            "vào các khoản (FIFO, khoản tới hạn sớm trước) — form mở ra điền sẵn cột 'Cấn "
            "trừ trả trước', phần CHI THẬT giảm tương ứng (cash_total); người dùng sửa/bỏ "
            "được từng dòng. Cấn trừ chỉ THỰC THI khi phiếu được DUYỆT (CR-260) — nói rõ "
            "hai con số: chi thật và cấn trừ.")
    if ids:
        missing = sorted(set(ids) - {p.id for p in rows})
        if missing:
            result["skipped_ids"] = missing
            result["reminder"] += (" Một số payable_id bị loại (đã tất toán, ngoài phạm vi "
                                   "được xem hoặc không tồn tại) — nói rõ cho người dùng.")
    elif total_matched > len(rows):
        result["reminder"] += (f" Chỉ đưa vào {len(rows)}/{total_matched} khoản tới hạn sớm "
                               "nhất — phần còn lại người dùng tự tick thêm trên màn Công nợ.")
    if len(by_supplier) > 1:
        result["reminder"] += (" Các khoản thuộc NHIỀU nhà cung cấp — khi lưu hệ thống tự "
                               "tách mỗi NCC một phiếu, báo trước cho người dùng.")
    # bao-CR-274 — khoản nợ trải trên NHIỀU công ty: khi lưu hệ thống tách phiếu theo cả
    # công ty nhận hóa đơn (mỗi cặp NCC + công ty một phiếu) — báo trước để người dùng
    # không tưởng tất cả gom chung một phiếu.
    company_ids = {p.company_id for p in rows if p.company_id}
    if len(company_ids) > 1:
        from app.modules.company.model import Company

        company_names = sorted(
            c.name for c in ctx.db.query(Company).filter(Company.id.in_(company_ids)).all()
            if c.name)
        result["draft"]["companies"] = company_names
        result["reminder"] += (
            f" Các khoản thuộc {len(company_ids)} CÔNG TY khác nhau "
            f"({', '.join(company_names)}) — khi lưu hệ thống tự tách mỗi cặp NCC + công "
            "ty một phiếu, phiếu đứng tên đúng công ty nhận hóa đơn; báo trước cho người "
            "dùng. Muốn lập cho riêng một công ty thì gọi lại kèm company=<tên công ty>.")
    return result


# ── payment_request_read ────────────────────────────────────────────────────────────────

_PM_LABELS = {"transfer": "Chuyển khoản", "cash": "Tiền mặt"}


def _run_read_request(ctx: ToolContext, args: dict) -> dict:
    """Recap MỘT phiếu Yêu cầu thanh toán theo mã — cùng khuôn với procurement_doc_read."""
    if not ctx.can("payment_request"):
        return denied("Yêu cầu thanh toán (payment_request)")

    code = _clean_text(args.get("code"), 50).upper()
    if not code:
        return {"error": "Thiếu code — hỏi người dùng mã phiếu YCTT cần xem."}

    from app.modules.payment_request.model import PaymentRequest, PaymentRequestLine
    from app.modules.payment_request.service import (check_line_offsets, line_hanging,
                                                     parse_print_texts)

    from .procurement_doc_tool import _label

    req = (apply_scope(ctx.db.query(PaymentRequest), PaymentRequest, "payment_request",
                       ctx.user, ctx.profile)
           .filter(PaymentRequest.code == code).first())
    if req is None:
        return {"error": f"Không tìm thấy phiếu {code} trong phạm vi dữ liệu người hỏi "
                         "được xem — nói thẳng, đừng bịa."}
    #  duoc-CR-757: YCTT thanh toán nghỉ phép — tiền = lương ngày × số ngày. Trợ lý chỉ đọc số cho chính người nhận ở
    #  chat riêng; người khác (kể cả kế toán có quyền xem phiếu) chỉ được trạng thái + link, số xem trên màn ERP.
    from .salary_privacy import POLICY_SENTENCE, hides_payment_money

    if hides_payment_money(ctx, req):
        return {"code": req.code, "status": req.status, "status_label": _label("payment_request", req.status),
                "source_type": "Thanh toán nghỉ phép", "request_date": req.request_date,
                "url": f"/finance/payment-requests/{req.id}", "money_hidden": True,
                "note": f"Phiếu thanh toán nghỉ phép gắn với lương của một người — trợ lý không đọc số tiền. "
                        f"{POLICY_SENTENCE} Số tiền xem trên màn ERP nếu bạn có quyền."}

    lines = (ctx.db.query(PaymentRequestLine)
             .filter(PaymentRequestLine.request_id == req.id)
             .order_by(PaymentRequestLine.id.asc()).all())

    def _line_out(ln: PaymentRequestLine) -> dict:
        d = {
            "po_code": ln.po_code,
            "invoice_no": ln.invoice_no,
            "invoice_date": ln.invoice_date,
            "amount": float(ln.amount or 0),
        }
        # CR-260 — dòng có phần cấn trừ tiền treo thì nói rõ: `amount` là phần CHI THẬT,
        # `offset_amount` là phần trừ vào tiền treo; nghĩa vụ của dòng = amount + offset.
        if float(ln.offset_amount or 0) > 0.01:
            d["offset_amount"] = float(ln.offset_amount or 0)
        # CR-268 — phiếu trả trước ĐÃ CHI thì kèm sổ treo từng dòng để trợ lý giải thích
        # được "tiền đi đâu": đã đối trừ / NCC đã hoàn / còn treo.
        if req.prepay and req.status == "paid":
            d.update({
                "allocated_amount": float(ln.allocated_amount or 0),
                "refunded_amount": float(ln.refunded_amount or 0),
                "hanging": line_hanging(ln),
            })
        return d

    out = {
        "code": req.code,
        "currency": "VND",                   # ai-CR-216 (§5.6): số tiền đề nghị chi bằng VND (cùng số in trên phiếu)
        "status": req.status,
        "status_label": _label("payment_request", req.status),
        "supplier_code": req.supplier_code,
        "supplier_name": req.supplier_name,
        "source_type": _SOURCE_LABELS.get(req.source_type, req.source_type),
        "request_date": req.request_date,
        "payment_method": _PM_LABELS.get(req.payment_method, req.payment_method),
        "prepay": bool(req.prepay),
        "total": float(req.total or 0),
        "note": req.note,
        "reject_reason": req.reject_reason,
        "print_texts": parse_print_texts(req.print_texts),
        "lines": [_line_out(ln) for ln in lines],
        "url": f"/finance/payment-requests/{req.id}",
        "total_lines": len(lines),
    }
    # CR-260 — phiếu có phần cấn trừ tiền treo: `total` chỉ là phần CHI THẬT, kèm tổng
    # cấn trừ + trạng thái thực thi để trợ lý nói đúng bản chất từng giai đoạn.
    offset_total = round(sum(float(ln.offset_amount or 0) for ln in lines), 2)
    if offset_total > 0.01:
        out["offset_total"] = offset_total
        if req.status in ("approved", "paid"):
            out["offset_hint"] = (
                f"Phần cấn trừ {offset_total:,.0f} đ ĐÃ được trừ vào công nợ ngay lúc "
                "phiếu được DUYỆT (CR-260) — chỉ còn phần chi thật (`total`) đi tiếp "
                "các bước chi tiền.")
        elif req.status == "submitted":
            problems = check_line_offsets(ctx.db, req)
            out["offset_check"] = {"ok": not problems, "problems": problems}
            if problems:
                out["offset_hint"] = (
                    "Phiếu đang Chờ duyệt nhưng phần cấn trừ HIỆN KHÔNG còn khớp (xem "
                    "`offset_check.problems`) — bấm Duyệt sẽ bị chặn với đúng lý do đó. "
                    "KHÔNG có duyệt một phần: hướng xử lý là người duyệt TỪ CHỐI kèm lý "
                    "do, người lập mở lại hộp thoại tạo YCTT ở đơn mua hàng (số liệu tự "
                    "tính lại theo hiện trạng) rồi tạo phiếu mới.")
            else:
                out["offset_hint"] = (
                    f"Phiếu đang Chờ duyệt, phần cấn trừ {offset_total:,.0f} đ hợp lệ "
                    "tại thời điểm soát — bấm Duyệt sẽ trừ thật vào công nợ (CR-260). "
                    "Lưu ý tiền treo/nợ vẫn có thể bị phiếu khác dùng trong lúc chờ.")
        else:
            out["offset_hint"] = (
                f"Phần cấn trừ {offset_total:,.0f} đ trên phiếu mới là Ý ĐỊNH — chưa "
                "đụng công nợ, chỉ thực thi khi phiếu được DUYỆT (CR-260). Sửa/xóa nháp "
                "vô hại.")
    if req.prepay and req.status == "paid":
        hanging_total = round(sum(line_hanging(ln) for ln in lines), 2)
        out["prepay_hanging_total"] = hanging_total
        if hanging_total > 0.01:
            out["prepay_hint"] = (
                "Phiếu TRẢ TRƯỚC còn tiền treo. Dòng CÓ mã ĐMH sẽ tự đối trừ khi đơn đó "
                "nhận hàng, không cần thao tác. Dòng KHÔNG gắn đơn: đường CHÍNH là ghi "
                "phần 'Cấn trừ trả trước' trên phiếu YCTT tiếp theo của NCC này (hộp "
                "thoại tạo YCTT ở đơn mua hàng gợi ý sẵn, trừ thật khi phiếu được duyệt "
                "— CR-260); đường phụ là kế toán cấn trừ tay ở màn Công nợ (nút icon "
                "cái cân) hoặc ghi nhận NCC hoàn tiền ngay trên phiếu này. Xem "
                "doc/erp/thu-mua/chuc-nang/14-yeu-cau-thanh-toan.md mục F.")
    return out


PAYMENT_REQUEST_READ_SPEC = ToolSpec(
    name="payment_request_read",
    description=(
        "Xem chi tiết MỘT phiếu Yêu cầu thanh toán (YCTT) theo mã phiếu — trạng thái, NCC, "
        "hình thức thanh toán, tổng tiền, các dòng đề nghị chi (mã ĐMH, số hóa đơn, số "
        "tiền) và 3 câu chữ bản in (print_texts). Gọi khi người dùng hỏi về một YCTT cụ "
        "thể ('YCTT00045 tới đâu rồi', 'phiếu thanh toán đó bao nhiêu tiền', 'phiếu này "
        "duyệt được chưa / sao bị chặn duyệt'). Phiếu có phần CẤN TRỪ tiền treo (CR-260) "
        "trả thêm `offset_amount` từng dòng + `offset_total` (`total` chỉ là phần chi "
        "thật) và `offset_hint`; phiếu Chờ duyệt còn kèm `offset_check` — soát khô xem "
        "bấm Duyệt có bị chặn không, có vấn đề thì đọc `problems` để giải thích. Phiếu "
        "TRẢ TRƯỚC (prepay) đã chi còn trả thêm sổ tiền treo (đã đối trừ / NCC đã hoàn / "
        "còn treo, CR-268) — còn treo thì đọc `prepay_hint` để tư vấn bước xử lý. Khi "
        "trả lời, kèm `url` dạng link để người dùng bấm mở phiếu. Trợ lý KHÔNG duyệt/chi "
        "hộ được — việc đó người dùng tự làm trên màn chi tiết."
    ),
    parameters={
        "type": "object",
        "properties": {
            "code": {"type": "string",
                     "description": "Mã phiếu YCTT, ví dụ YCTT00045 — bắt buộc."},
        },
        "required": ["code"],
    },
    handler=_run_read_request,
)


DRAFT_PAYMENT_REQUEST_SPEC = ToolSpec(
    name="draft_payment_request",
    description=_DRAFT_DESC,
    parameters={
        "type": "object",
        "properties": {
            "payable_ids": {
                "type": "array",
                "items": {"type": "integer"},
                "description": "Danh sách payable_id lấy từ kết quả payable_lookup — cách "
                               "chính xác nhất, ưu tiên dùng khi đã tra công nợ trong hội thoại.",
            },
            "supplier": {
                "type": "string",
                "description": "Mã hoặc tên (một phần) NCC cần thanh toán — bắt buộc khi "
                               "không truyền payable_ids.",
            },
            "company": {
                "type": "string",
                "description": "Pháp nhân/công ty nợ tiền — điền đúng tên/mã trong danh mục "
                               "khi người dùng nêu; bỏ trống = mọi công ty được xem.",
            },
            "date_from": {"type": "string",
                          "description": "Chỉ lấy khoản phát sinh từ ngày, YYYY-MM-DD (tùy chọn)."},
            "date_to": {"type": "string",
                        "description": "Chỉ lấy khoản phát sinh đến ngày, YYYY-MM-DD (tùy chọn)."},
            "due_from": {"type": "string",
                         "description": "Chỉ lấy khoản có HẠN TRẢ từ ngày, YYYY-MM-DD — dùng "
                                        "cho 'trả các khoản tới hạn tháng/tuần này' (tùy chọn)."},
            "due_to": {"type": "string",
                       "description": "Chỉ lấy khoản có HẠN TRẢ đến ngày, YYYY-MM-DD (tùy chọn)."},
            "invoice_from": {"type": "string",
                             "description": "Chỉ lấy khoản có NGÀY HÓA ĐƠN từ ngày, "
                                            "YYYY-MM-DD — dùng cho 'trả các hóa đơn tháng "
                                            "...' (tùy chọn)."},
            "invoice_to": {"type": "string",
                           "description": "Chỉ lấy khoản có NGÀY HÓA ĐƠN đến ngày, "
                                          "YYYY-MM-DD (tùy chọn)."},
        },
    },
    handler=_run_draft,
)

"""bao-CR-810 công cụ AI Kho phần 2: tra phiếu kho theo số, tóm tắt phiếu, và công cụ 5 `propose_stock_confirm` (người thứ hai
XÁC NHẬN một phiếu kho Nháp qua Trợ lý / cổng MCP). Thiết kế: `doc/erp/kho/plans/261223-cong-cu-ai-kho/plan.md` mục 6.3, 8.1,
14.1 (K1, K2), 14.2 (điểm 1 đến 4).

Bước đề xuất không ghi gì: chạy xem trước bằng đúng hàm của màn (`stock.controller.preview_stock_doc`), có lỗi chặn thì không có
mã ký. Bước xác nhận (`confirm_stock_confirm`, chung cho web và MCP) kiểm lại từ đầu, so dấu của lần xem trước rồi gọi ĐÚNG route
`confirm_stock_doc` với `acknowledged=True` (người dùng đã đọc đúng các cảnh báo ấy), không gửi `lines` (ô *Thực xuất* làm trên
web). Route tự chia lại lô, tự thử lại khi hai giao dịch cùng tạo một dòng tồn, ghi nhật ký, mở phiên duyệt, báo chuông.

Không thấy phiếu, ngoài phạm vi xác nhận, không còn Nháp: cùng MỘT câu, không lộ phiếu có tồn tại.
"""
from __future__ import annotations

import hashlib
import json
from decimal import Decimal

from fastapi import BackgroundTasks, HTTPException

from .base import ToolContext, ToolSpec

ENTITY = "stock_doc"
LABEL = "phiếu kho"
URL = "/inventory/docs/{id}"
NOTE_MAX = 500
LINES_SHOWN = 10
SERIAL_RANGES_SHOWN = 3
FIND_LIMIT = 20
AI_MARK = "qua AI"
NO_PERMISSION = "Bạn không có quyền xác nhận phiếu kho."


# ── Tra phiếu theo số (K1) ─────────────────────────────────────────────────────────────────────────────────────────────

def find_stock_docs(db, ref) -> list:
    """Mọi phiếu khớp `ref`: id (số), hoặc số chính thức `doc_no` / số tạm `code` (không phân biệt hoa thường).

    `doc_no` chỉ duy nhất trong một công ty và có thể trùng `code` của phiếu khác, nên một chuỗi có thể ra nhiều phiếu: người gọi
    lọc theo việc mình làm được rồi hỏi lại nếu còn nhiều hơn một."""
    from sqlalchemy import or_

    from app.modules.stock.model import StockDoc

    text = str(ref or "").strip()[:50]
    if not text:
        return []
    if text.isdigit():
        doc = db.get(StockDoc, int(text))
        return [doc] if doc is not None else []
    key = text.upper()
    return (db.query(StockDoc).filter(or_(StockDoc.doc_no == key, StockDoc.code == key))
            .order_by(StockDoc.id).limit(FIND_LIMIT).all())


def doc_number(doc) -> str:
    return doc.doc_no or doc.code


def choices(db, docs) -> list[dict]:
    """Danh sách để AI hỏi lại khi một số phiếu khớp nhiều phiếu (chỉ gồm phiếu người hỏi làm được việc)."""
    from app.modules.stock import doc_service

    rows = doc_service.serialize_docs(db, docs, set())
    return [{"id": r["id"], "code": r.get("doc_no") or r.get("code"), "doc_type": r.get("doc_type_label", ""),
             "company": r.get("company_name", ""), "warehouse": r.get("warehouse_name", ""),
             "doc_date": str(r.get("doc_date") or ""), "url": URL.format(id=r["id"])} for r in rows]


def ambiguous(db, docs, ref) -> dict:
    return {"status": "ambiguous", "choices": choices(db, docs),
            "message": (f"Số {ref} khớp {len(docs)} phiếu kho. Hỏi người dùng đúng phiếu nào (công ty, kho, ngày) rồi gọi lại "
                        "với `id` của phiếu đó. Chưa làm gì.")}


# ── Tóm tắt phiếu (mục 6.3) ────────────────────────────────────────────────────────────────────────────────────────────

def _num(value) -> str:
    if value is None:
        return ""
    text = f"{Decimal(str(value)).normalize():f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def _line_text(line: dict) -> str:
    from app.modules.stock import serial_service

    head = f"{line.get('product_code') or ''} {line.get('product_name') or ''}".strip()
    if line.get("is_count_line"):
        qty = f"đếm {_num(line.get('counted_qty'))}"
        if line.get("book_qty") is not None:
            qty += f", sổ {_num(line.get('book_qty'))}"
    else:
        qty = f"{_num(line.get('qty'))} {line.get('unit_name') or ''}".strip()
        if line.get("entry_unit_id") and line.get("entry_unit_id") != line.get("unit_id") and line.get("entry_qty") is not None:
            qty += f" ({_num(line.get('entry_qty'))} {line.get('entry_unit_name') or ''})".rstrip()
    parts = [head, qty]
    if line.get("brand_name"):
        parts.append(f"thương hiệu {line['brand_name']}")
    if line.get("lot_no"):
        parts.append(f"lô {line['lot_no']}")
    serials = line.get("serial_nos") or []
    if serials:
        packed = serial_service.compact_ranges(serials, SERIAL_RANGES_SHOWN)
        more = f" và {packed['more']} số nữa" if packed.get("more") else ""
        parts.append("seri " + ", ".join(packed["ranges"]) + more)
    return " · ".join(p for p in parts if p)


def doc_summary(db, user, doc, step: str = "") -> list[dict]:
    """Tóm tắt `label / value` cho thẻ đề xuất: không có tiền khi người xem thiếu `stock_value.read` phủ phiếu."""
    from app.modules.stock import doc_service, scope_guard
    from app.modules.stock.controller import _can_see_value

    show_value = _can_see_value(db, user, doc.id)
    hide = not scope_guard.stock_scope_allows(db, user, int(doc.company_id or 0), doc.warehouse_id)
    row = doc_service.serialize_doc(db, doc, show_value, hide_stock=hide)
    kind = row.get("doc_type_label", "")
    if row.get("transfer_kind_label") and int(doc.transfer_kind or 0):
        kind += f" ({row['transfer_kind_label']})"
    warehouse = row.get("warehouse_name", "")
    target = row.get("dest_warehouse_name") or row.get("to_warehouse_name")
    if target:
        warehouse += f" → {target}"
    rows = [("Số phiếu", doc_number(doc)), ("Loại phiếu", kind), ("Loại nhập xuất", row.get("reason_name", "")),
            ("Công ty", row.get("company_name", "")), ("Kho", warehouse),
            ("Ngày", f"{doc.doc_date:%d/%m/%Y}" if doc.doc_date else ""), ("Người lập", row.get("created_by_name", ""))]
    if row.get("posted_by_name"):
        rows.append(("Người xác nhận", row["posted_by_name"]))
    if row.get("partner_name"):
        rows.append(("Đối tác", row["partner_name"]))
    lines = row.get("lines") or []
    for index, line in enumerate(lines[:LINES_SHOWN], start=1):
        rows.append((f"Dòng {index}", _line_text(line)))
    if len(lines) > LINES_SHOWN:
        rows.append(("Dòng khác", f"... và {len(lines) - LINES_SHOWN} dòng nữa"))
    if show_value and row.get("total_amount") is not None:
        rows.append(("Tổng tiền", f"{_num(row['total_amount'])} VND"))
    if step:
        rows.append(("Chặng", step))
    return [{"label": k, "value": str(v if v is not None else "")} for k, v in rows if v not in (None, "")]


# ── Công cụ 5: xác nhận phiếu Nháp ─────────────────────────────────────────────────────────────────────────────────────

def _not_found(ref) -> str:
    return (f"Không thấy phiếu kho Nháp {ref} mà bạn xác nhận được: phiếu không có, đã xác nhận / đã hủy, hoặc nằm ngoài phạm vi "
            "xác nhận của bạn.")


def _may_confirm(db, user) -> bool:
    from app.core.auth import user_has_permission

    return user_has_permission(db, user, ENTITY, "read") and user_has_permission(db, user, ENTITY, "approve")


def _confirmable(db, user, doc) -> tuple[bool, str | None]:
    """(được xác nhận, câu 403 của luật *của mình*). Phiếu Nháp, không do máy sinh, trong phạm vi đọc và phạm vi xác nhận."""
    from app.core.auth import get_perm_profile
    from app.core.scoping import get_scoped
    from app.core.stock_codes import StockDocStatus
    from app.modules.stock import scope_guard
    from app.modules.stock.model import StockDoc

    if doc is None or int(doc.status) != int(StockDocStatus.DRAFT) or doc.is_auto or doc.reverses_doc_id:
        return False, None
    if get_scoped(db, StockDoc, ENTITY, doc.id, user, get_perm_profile(db, user), "read") is None:
        return False, None
    scoped, why = scope_guard.load_scoped_doc(db, doc.id, user, "approve")
    if scoped is None:
        return False, None
    return why is None, why


def _body(resp) -> tuple[int, dict]:
    """K2: hàm route trả `JSONResponse` (`core.response.success / error`), không trả dict."""
    return int(resp.status_code), json.loads(bytes(resp.body).decode() or "{}")


def _preview(db, user, doc) -> dict:
    from app.modules.stock.controller import preview_stock_doc

    status, body = _body(preview_stock_doc(doc.id, db=db, user=user))
    if status != 200:
        raise HTTPException(status, (body.get("error") or {}).get("message") or "Không xem trước được phiếu")
    return body.get("data") or {}


def _signature(doc, preview: dict) -> str:
    """Dấu đề xuất (bản rà 14.2 điểm 1): trạng thái + lần sửa của phiếu, từng dòng xem trước (dòng, kho, lô, số), mã + câu của
    lỗi và cảnh báo. Không băm tồn trước / tồn sau: phiếu khác vào sổ giữa hai bước làm tồn đổi; đổi tới mức cảnh báo khác thì
    câu cảnh báo khác, dấu vẫn lệch."""
    lines = [[ln.get("line_id"), ln.get("warehouse_id"), ln.get("lot_id"), str(ln.get("qty_change"))]
             for ln in preview.get("lines") or []]
    #  Luật 13 nêu giá bình quân, số này đổi khi phiếu khác vào sổ cùng mã: băm dòng thay cho câu (biên bản rà 24/12 N11).
    issues = [[i.get("rule"), i.get("level"), i.get("line_no") if i.get("rule") == 13 else i.get("message")]
              for i in (preview.get("errors") or []) + (preview.get("warnings") or [])]
    raw = json.dumps([int(doc.status), str(doc.updated_at), lines, issues], ensure_ascii=False, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()[:32]


def _preview_lines(db, doc, preview: dict) -> list[dict]:
    from app.modules.catalog.warehouse_rules import warehouse_labels
    from app.modules.product.model import Product

    rows = preview.get("lines") or []
    products = dict(db.query(Product.id, Product.code).filter(Product.id.in_({r.get("product_id") for r in rows})).all()) if rows else {}
    names = warehouse_labels(db, list({r.get("warehouse_id") for r in rows if r.get("warehouse_id")}))
    return [{"line_no": r.get("line_no"), "product_code": products.get(r.get("product_id"), ""),
             "warehouse": names.get(r.get("warehouse_id"), ""), "qty_before": _num(r.get("qty_before")) or None,
             "qty_change": _num(r.get("qty_change")) or None, "qty_after": _num(r.get("qty_after")) or None}
            for r in rows[:50]]


def _pick_confirmable(db, user, ref):
    """(phiếu | None, phiếu khác nếu nhiều, câu 403). K1: lọc theo việc xác nhận được, còn nhiều thì hỏi lại."""
    found, why = [], None
    for doc in find_stock_docs(db, ref):
        ok, rule_why = _confirmable(db, user, doc)
        if ok:
            found.append(doc)
        elif rule_why:
            why = rule_why
    if len(found) == 1:
        return found[0], [], None
    return None, found, why


def _run_propose_confirm(ctx: ToolContext, args: dict) -> dict:
    from app.modules.stock import rules

    from .update_tool import _fernet

    if not _may_confirm(ctx.db, ctx.user):
        return {"denied": True, "reason": NO_PERMISSION}
    ref = args.get("id") if args.get("id") not in (None, "") else args.get("code")
    note = " ".join(str(args.get("note") or "").split())[:NOTE_MAX]
    doc, many, why = _pick_confirmable(ctx.db, ctx.user, ref)
    if doc is None:
        if len(many) > 1:
            return ambiguous(ctx.db, many, ref)
        return {"denied": True, "reason": why or _not_found(ref)}
    if blocked := rules.maker_checker_confirm_error(ctx.db, doc, ctx.user.id):
        return {"denied": True, "reason": blocked}          # đúng câu của nút Xác nhận mờ trên màn (luật 21)
    preview = _preview(ctx.db, ctx.user, doc)
    url = URL.format(id=doc.id)
    if preview.get("errors"):
        return {"status": "blocked", "code": doc_number(doc), "url": url,
                "errors": [e.get("message") for e in preview["errors"]],
                "message": "Phiếu có lỗi chặn nên chưa xác nhận được. Người lập sửa phiếu trên web rồi đề xuất lại."}
    payload = {"u": ctx.user.id, "a": "stock_confirm", "id": doc.id, "note": note, "s": _signature(doc, preview)}
    token = _fernet().encrypt(json.dumps(payload, ensure_ascii=False).encode()).decode()
    warnings = [w.get("message") for w in preview.get("warnings") or []]
    return {
        "status": "ready",
        "proposal": {"kind": "stock_confirm_proposal", "entity": ENTITY, "entity_label": LABEL, "id": doc.id,
                     "code": doc_number(doc), "summary": doc_summary(ctx.db, ctx.user, doc),
                     "lines": _preview_lines(ctx.db, doc, preview), "warnings": warnings, "note": note,
                     "confirm_token": token, "url": url},
        "reminder": ("Phiếu CHƯA vào sổ, tồn chưa đổi. Tóm tắt phiếu và tồn trước → tồn sau cho người dùng"
                     + (f", đọc đủ {len(warnings)} cảnh báo" if warnings else "")
                     + ". Chỉ xác nhận khi họ đồng ý rõ trong lượt chat này. Sửa Thực xuất thì làm trên web. Đề xuất hết hạn sau "
                       "15 phút; mỗi phiếu một lần xác nhận."),
    }


def _run_tasks(tasks: BackgroundTasks) -> None:
    for task in tasks.tasks:
        try:
            task.func(*task.args, **task.kwargs)
        except Exception:  # noqa: BLE001 — chuông / thư hỏng không làm hỏng phiếu đã vào sổ
            import logging
            logging.getLogger("app.assistant").exception("assistant: tác vụ nền sau xác nhận phiếu kho qua AI hỏng")


def _confirmed_by(db, doc_id: int, nonce: str):
    from app.modules.audit.model import AuditLog

    return (db.query(AuditLog.id).filter(AuditLog.entity == ENTITY, AuditLog.entity_id == doc_id, AuditLog.action == "approve",
                                         AuditLog.message.like(f"%nonce={nonce}%")).first())


def confirmed_result(doc) -> dict:
    """Kết quả *mã ký này đã xác nhận phiếu trước đó* — chung cho bấm lại và hỏi tình trạng thẻ (bao-CR-810)."""
    return {"entity": ENTITY, "entity_label": LABEL, "id": doc.id, "code": doc_number(doc), "posted": True,
            "updated_fields": [f"Đã xác nhận vào sổ {AI_MARK}"], "url": URL.format(id=doc.id), "already_done": True,
            "message": f"Đề xuất này đã xác nhận {LABEL} {doc_number(doc)} vào sổ trước đó, không ghi thêm."}


def confirm_stock_confirm(db, user, payload: dict, source: int = 0, nonce: str = "") -> dict:
    """Xác nhận phiếu SAU KHI người dùng đồng ý: kiểm lại từ đầu, so dấu xem trước, rồi gọi ĐÚNG route `confirm_stock_doc`.

    `nonce` (rà gộp 24/12 N1): chính mã ký này đã đưa phiếu vào sổ thì trả lại kết quả lần đầu kèm `already_done`, không báo lỗi."""
    from app.core.audit import record as audit_record
    from app.modules.stock import controller as stock_controller
    from app.modules.stock import rules, transit_service
    from app.modules.stock.model import StockDoc
    from app.modules.stock.schema import StockDocConfirm

    if not _may_confirm(db, user):
        raise HTTPException(403, NO_PERMISSION)
    doc_id = int(payload.get("id") or 0)
    doc = db.get(StockDoc, doc_id) if doc_id else None
    if nonce and doc is not None and _confirmed_by(db, doc_id, nonce) is not None:
        return confirmed_result(doc)
    ok, why = _confirmable(db, user, doc)
    if not ok:
        raise HTTPException(403 if why else 404, why or _not_found(doc_id))
    if blocked := rules.maker_checker_confirm_error(db, doc, user.id):
        raise HTTPException(403, blocked)
    if _signature(doc, _preview(db, user, doc)) != payload.get("s"):
        raise HTTPException(409, "Phiếu hoặc tồn đã đổi từ lúc đề xuất, xem lại rồi đề xuất lại.")
    note = str(payload.get("note") or "")[:NOTE_MAX]
    tasks = BackgroundTasks()
    status, body = _body(stock_controller.confirm_stock_doc(doc_id, StockDocConfirm(acknowledged=True), tasks, db=db, user=user))
    if status != 200:
        #  K2: lỗi chặn là JSONResponse 400, không ném; tự ném để cổng lùi giao dịch và trả *Chưa ghi gì*.
        raise HTTPException(status, (body.get("error") or {}).get("message") or "Phiếu chưa xác nhận được")
    data = body.get("data") or {}
    if not data.get("posted"):
        warnings = "; ".join(w.get("message", "") for w in data.get("warnings") or [])
        #  Rà phần 2 N1: route đã commit việc chia lại lô trước khi ghi sổ, nên không nói *Chưa ghi gì*.
        head = ("Máy vừa chia lại lô theo tồn mới: lô trên phiếu đã được chia lại, tồn chưa đổi"
                if data.get("lots_reassigned") else "Phiếu có cảnh báo mới")
        raise HTTPException(409, f"{head}; phiếu vẫn Nháp: {warnings}. Đề xuất lại để người dùng đọc cảnh báo mới.")
    _run_tasks(tasks)
    db.expire_all()
    doc = db.get(StockDoc, doc_id)
    audit_record(db, user.id, ENTITY, doc.id, "approve",
                 f"Xác nhận {LABEL} {doc_number(doc)} {AI_MARK}" + (f": {note}" if note else "")
                 + (f" nonce={nonce}" if nonce else ""))
    group_ids = list(data.get("group_doc_ids") or [])
    out = {"entity": ENTITY, "entity_label": LABEL, "id": doc.id, "code": doc_number(doc), "posted": True,
           "updated_fields": [f"Đã xác nhận vào sổ {AI_MARK}"], "url": URL.format(id=doc.id),
           "message": f"Đã xác nhận {LABEL} {doc_number(doc)} vào sổ"}
    if len(group_ids) > 1:
        out["group_doc_ids"] = group_ids
        out["note"] = f"Máy đã tách phiếu theo kho con thành {len(group_ids)} phiếu, đều đã vào sổ."
    if transit_service.is_send_doc(doc):
        out["note"] = "Phiếu gửi đã xuất khỏi kho đi; kho đến còn phải bấm nhận hàng trên web."
    return out


PROPOSE_STOCK_CONFIRM_SPEC = ToolSpec(
    name="propose_stock_confirm",
    description=("ĐỀ XUẤT xác nhận MỘT phiếu kho Nháp (ghi sổ kho, đổi tồn), cho người có quyền xác nhận phiếu kho. KHÔNG ghi "
                 "gì: chạy xem trước như màn web, trả tóm tắt, tồn trước → tồn sau, toàn bộ cảnh báo và mã xác nhận. Có lỗi "
                 "chặn thì không có mã. Chỉ xác nhận khi người dùng đồng ý rõ ĐÚNG phiếu đó trong lượt chat này; đọc đủ từng "
                 "cảnh báo. Mỗi lần một phiếu, không xác nhận hàng loạt. Người lập phiếu điều chỉnh, xuất hủy, chuyển vào kho "
                 "Chờ hủy không tự xác nhận được. Sửa Thực xuất và hủy phiếu chỉ làm trên web. Đây là XÁC NHẬN phiếu, khác "
                 "DUYỆT phiếu kho (propose_approval)."),
    parameters={"type": "object", "properties": {
        "id": {"type": "integer", "description": "Id phiếu (hoặc dùng code)."},
        "code": {"type": "string", "description": "Số phiếu Nháp, ví dụ PX00123."},
        "note": {"type": "string", "description": "Ghi chú cho nhật ký (tùy chọn)."}}},
    handler=_run_propose_confirm,
)

STOCK_DOC_SPECS = [PROPOSE_STOCK_CONFIRM_SPEC]

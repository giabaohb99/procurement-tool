"""Nghiệp vụ phiếu kho (kế hoạch 261128 P3, CN-SX-09, 10). Hàm ở đây không commit; controller commit một lần.

**Dòng đời** (chốt 01/12/2026, mọi phiếu có Trưởng bộ phận duyệt như YCMH): Nháp → Chờ duyệt → Đã duyệt → Đã ghi sổ. Chờ duyệt
có thể Trả lại (người lập sửa, trình lại) hoặc Từ chối (thành Đã hủy). Phiếu chưa ghi sổ thì hủy được.

**Tồn và giá vốn theo công ty.** Khóa dòng tồn là công ty × kho × mã, công ty = **công ty sở hữu** của phiếu. Hai công ty cùng
kho không trộn số lượng, không trộn giá bình quân. Công ty thiếu tồn khi xuất: `check_availability` báo thiếu và gợi ý các công ty
cùng kho đang có hàng; `create_company_transfer` lập phiếu chuyển công ty (xuất ở công ty chuyển đi theo giá vốn của nó, nhập ở
công ty nhận theo giá chuyển — mặc định bằng giá vốn đó, sửa được nhưng phải ghi lý do). Ghi sổ phiếu chuyển xong thì phiếu xuất
mới đủ tồn để ghi sổ.

**Ghi sổ** (`post`) trong một giao dịch: khóa các dòng tồn liên quan, cộng phát sinh theo (kho, mã, nhóm tồn), **chặn nếu bất
kỳ bộ nào xuống âm** và báo đúng dòng gây âm; rồi ghi `tab_inventory_move`, tính lại `tab_inventory`, ghi sổ vết. Phiếu chuyển
kho sinh hai dòng sổ mỗi dòng phiếu: xuất ở kho đi, nhập ở kho đến (cùng nhóm tồn, cùng đơn giá bình quân của kho đi).

Đơn giá: phiếu nhập lấy đơn giá trên dòng (để 0 thì lấy bình quân hiện tại); phiếu xuất và chuyển kho lấy bình quân của kho đi —
để giá trị tồn của nhóm thực tế không lệch. Nhóm tạm và lỗi không mang giá trị (`_recompute` chỉ tính giá trên nhóm thực tế).
"""
from collections import defaultdict
from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.decision_codes import DecisionAction
from app.core.stock_codes import STOCK_BUCKET_LABELS, StockBucket, StockDirection, StockDocStatus as S, StockTxnGroup
from app.modules.decision_log.service import record_decision

from . import approver_picker as picker
from .model import StockDoc, StockDocLine, StockTxnType

ENTITY = "stock_doc"
CODE_PREFIX = "PK"
_BUCKET_COLUMN = {StockBucket.ACTUAL: "qty", StockBucket.TEMP: "qty_temp", StockBucket.DEFECT: "qty_defect"}
EDITABLE = (S.DRAFT, S.RETURNED)
CANCELLABLE = (S.DRAFT, S.RETURNED, S.PENDING, S.APPROVED)
#  Giá chuyển lệch giá vốn công ty chuyển đi quá mức này (đồng / đơn vị) là "sửa giá", phải ghi lý do.
PRICE_TOLERANCE = Decimal("0.01")


def get_txn_type(db: Session, type_id: int) -> StockTxnType:
    tt = db.get(StockTxnType, int(type_id or 0)) if type_id else None
    if tt is None:
        raise HTTPException(404, "Không tìm thấy loại giao dịch kho")
    return tt


def _sides(doc: StockDoc, tt: StockTxnType) -> tuple[str, str, int, int]:
    """(kho xuất, kho nhập, công ty xuất, công ty nhập) của phiếu — rỗng / 0 ở chiều không có."""
    moves_out = tt.is_transfer or tt.is_company_transfer or tt.direction == StockDirection.OUT
    moves_in = tt.is_transfer or tt.is_company_transfer or tt.direction == StockDirection.IN
    out_company = doc.counter_company_id if tt.is_company_transfer else doc.company_id
    return (doc.from_warehouse_code if moves_out else "", doc.to_warehouse_code if moves_in else "",
            out_company if moves_out else 0, doc.company_id if moves_in else 0)


def _check_header(db: Session, doc: StockDoc, tt: StockTxnType) -> None:
    """Loại giao dịch dùng được cho phiếu tay và kho / công ty khai đúng theo chiều."""
    from app.modules.catalog.model import Warehouse

    if not tt.is_active:
        raise HTTPException(400, f"Loại giao dịch {tt.name} đã ngưng dùng")
    if (tt.is_transfer or tt.is_company_transfer) and tt.direction == StockDirection.IN:
        raise HTTPException(400, "Phiếu chuyển lập bằng loại xuất chuyển kho / xuất chuyển công ty; hệ tự sinh "
                                 "dòng nhập ở bên nhận")
    if tt.txn_group == StockTxnGroup.ISSUE_ORDER:
        raise HTTPException(400, "Xuất kho theo đơn hàng đi theo đơn gia công, không lập phiếu tay")
    if tt.is_company_transfer:
        if not doc.from_warehouse_code:
            raise HTTPException(400, "Phiếu chuyển công ty phải có kho")
        doc.to_warehouse_code = doc.to_warehouse_code or doc.from_warehouse_code
        if not doc.counter_company_id:
            raise HTTPException(400, "Phiếu chuyển công ty phải có công ty chuyển đi")
        if doc.company_id and doc.counter_company_id == doc.company_id:
            raise HTTPException(400, "Công ty chuyển đi và công ty nhận phải khác nhau")
    else:
        doc.counter_company_id = 0
        needs_from = tt.is_transfer or tt.direction == StockDirection.OUT
        needs_to = tt.is_transfer or tt.direction == StockDirection.IN
        if needs_from and not doc.from_warehouse_code:
            raise HTTPException(400, "Phiếu xuất / chuyển kho phải có kho xuất")
        if needs_to and not doc.to_warehouse_code:
            raise HTTPException(400, "Phiếu nhập / chuyển kho phải có kho nhập")
        if tt.is_transfer and doc.from_warehouse_code == doc.to_warehouse_code:
            raise HTTPException(400, "Kho xuất và kho nhập của phiếu chuyển kho phải khác nhau")
        if not needs_from:
            doc.from_warehouse_code = ""
        if not needs_to:
            doc.to_warehouse_code = ""
    codes = {c for c in (doc.from_warehouse_code, doc.to_warehouse_code) if c}
    have = {c for (c,) in db.query(Warehouse.code).filter(Warehouse.code.in_(codes)).all()} if codes else set()
    if codes - have:
        raise HTTPException(400, "Kho không có trong danh mục: " + ", ".join(sorted(codes - have)))
    if doc.company_id:
        picker.check_company(db, doc.company_id)
    if doc.counter_company_id:
        picker.check_company(db, doc.counter_company_id, "Công ty chuyển đi")


def _check_lines(db: Session, tt: StockTxnType, lines: list) -> dict[str, tuple]:
    """Mã phải có trong danh mục, không phải mã chi phí (không nhập kho), đúng phạm vi loại giao dịch. Trả mã → (tên, ĐVT)."""
    from app.core.item_master_codes import ItemKind
    from app.modules.item_master.model import ItemCodeType
    from app.modules.product.model import Product

    codes = {ln.product_code.strip().upper() for ln in lines}
    rows = db.query(Product).filter(Product.code.in_(codes)).all() if codes else []
    by_upper = {p.code.upper(): p for p in rows}
    missing = sorted(codes - set(by_upper))
    if missing:
        raise HTTPException(400, "Mã hàng không có trong danh mục: " + ", ".join(missing[:10]))
    types = {t.id: t for t in db.query(ItemCodeType).filter(ItemCodeType.id.in_({p.code_type_id for p in rows if p.code_type_id}))}
    bad_cost, bad_scope = [], []
    for p in rows:
        ct = types.get(p.code_type_id)
        if ct is not None and (not ct.is_stocked or ct.item_kind == ItemKind.COST):
            bad_cost.append(p.code)
        if tt.item_scope == "NL/BTP" and ct is not None and ct.item_kind not in (ItemKind.RAW_MATERIAL,
                                                                                  ItemKind.SEMI_FINISHED):
            bad_scope.append(p.code)
    if bad_cost:
        raise HTTPException(400, "Mã chi phí không nhập / xuất kho: " + ", ".join(bad_cost[:10]))
    if bad_scope:
        raise HTTPException(400, f"Loại {tt.name} chỉ dùng cho NL / BTP: " + ", ".join(bad_scope[:10]))
    return {k: (p.code, p.name, p.unit or "") for k, p in by_upper.items()}


def _replace_lines(db: Session, doc: StockDoc, lines: list, tt: StockTxnType, user_id: int) -> None:
    info = _check_lines(db, tt, lines)
    db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).delete()
    for i, ln in enumerate(lines, start=1):
        code, name, unit = info[ln.product_code.strip().upper()]
        db.add(StockDocLine(doc_id=doc.id, line_no=i, product_code=code, product_name=name[:255], unit=unit[:25],
                            qty=ln.qty, unit_price=ln.unit_price, note=ln.note, created_by=user_id, updated_by=user_id))


def _apply_requester(db: Session, doc: StockDoc, user, company_id: int, head_id: int, approver_user_id: int) -> None:
    """Chụp người lập (khóa cứng) và điền mặc định: công ty = công ty hồ sơ, TBP = trưởng phòng, người duyệt = TBP nếu TBP có
    quyền duyệt phiếu kho (kể cả khi người lập chính là TBP — chốt 03/12/2026)."""
    me = picker.requester_snapshot(db, user)
    doc.requester, doc.requester_employee_id, doc.requester_position = me.name[:255], me.employee_id, me.position[:100]
    doc.department_id, doc.department_name = me.department_id, me.department_name[:255]
    doc.company_id = int(company_id or me.company_id or 0)
    doc.head_of_dept_id = int(head_id or me.head_of_dept_id or 0)
    doc.head_of_dept = picker.check_head(db, doc.head_of_dept_id)[:255]
    default_approver = picker.user_of_employee(db, doc.head_of_dept_id)
    if not approver_user_id and picker.is_holder(db, default_approver):
        approver_user_id = default_approver
    doc.approver_user_id = int(approver_user_id or 0)


def create(db: Session, data, user) -> StockDoc:
    from app.core.utils import generate_code

    tt = get_txn_type(db, data.txn_type_id)
    doc = StockDoc(doc_date=data.doc_date, txn_type_id=tt.id, from_warehouse_code=data.from_warehouse_code.strip(),
                   to_warehouse_code=data.to_warehouse_code.strip(), brand_code=data.brand_code.strip(),
                   counter_company_id=data.counter_company_id, reason=data.reason, receiver=data.receiver,
                   price_note=data.price_note.strip(), status=int(S.DRAFT), created_by=user.id, updated_by=user.id)
    _apply_requester(db, doc, user, data.company_id, data.head_of_dept_id, data.approver_user_id)
    _check_header(db, doc, tt)
    doc.code = generate_code(db, StockDoc, CODE_PREFIX)
    db.add(doc)
    db.flush()
    _replace_lines(db, doc, data.lines, tt, user.id)
    db.flush()
    return doc


def ensure_editable(doc: StockDoc) -> None:
    if doc.status not in EDITABLE:
        raise HTTPException(400, "Chỉ sửa được phiếu nháp hoặc bị trả lại; phiếu đã trình phải chờ duyệt hoặc trả lại")


def update(db: Session, doc: StockDoc, data, user) -> None:
    ensure_editable(doc)
    tt = get_txn_type(db, doc.txn_type_id)
    values = data.model_dump(exclude_unset=True, exclude={"lines"})
    if "head_of_dept_id" in values:
        doc.head_of_dept = picker.check_head(db, values["head_of_dept_id"] or 0)[:255]
    for field, value in values.items():
        setattr(doc, field, value.strip() if isinstance(value, str) else (value if value is not None else 0))
    _check_header(db, doc, tt)
    if data.lines is not None:
        _replace_lines(db, doc, data.lines, tt, user.id)
    doc.updated_by = user.id
    db.flush()


# ── Tồn theo công ty, thiếu tồn, gợi ý chuyển công ty ─────────────────────────

def _company_names(db: Session, ids: set[int]) -> dict[int, str]:
    from app.modules.company.model import Company

    if not ids:
        return {}
    return {r.id: (r.code or r.short_name or r.name) for r in
            db.query(Company.id, Company.code, Company.short_name, Company.name).filter(Company.id.in_(ids))}


def _lines(db: Session, doc_id: int) -> list[StockDocLine]:
    return db.query(StockDocLine).filter(StockDocLine.doc_id == doc_id).order_by(StockDocLine.line_no).all()


def check_availability(db: Session, doc: StockDoc) -> dict:
    """Tồn của công ty xuất ở kho xuất so với số cần xuất, theo mã. Mỗi mã thiếu kèm các công ty KHÁC cùng kho đang có hàng
    (gợi ý chuyển công ty). Phiếu không có chiều xuất thì `lines` rỗng."""
    from app.modules.inventory.model import Inventory

    tt = get_txn_type(db, doc.txn_type_id)
    out_wh, _, out_company, _ = _sides(doc, tt)
    if not out_wh:
        return {"checked": False, "short": False, "lines": []}
    col = _BUCKET_COLUMN[StockBucket(tt.bucket)]
    need: dict[str, Decimal] = defaultdict(Decimal)
    first: dict[str, StockDocLine] = {}
    for ln in _lines(db, doc.id):
        need[ln.product_code] += Decimal(ln.qty)
        first.setdefault(ln.product_code, ln)
    rows = (db.query(Inventory).filter(Inventory.warehouse_code == out_wh, Inventory.product_code.in_(list(need)))
            .all() if need else [])
    by_code: dict[str, list] = defaultdict(list)
    for r in rows:
        by_code[r.product_code].append(r)
    names = _company_names(db, {r.company_id for r in rows} | {out_company})
    out = []
    for code, qty in need.items():
        own = next((r for r in by_code[code] if r.company_id == out_company), None)
        have = Decimal(str(getattr(own, col) or 0)) if own else Decimal(0)
        short = max(qty - have, Decimal(0))
        sources = []
        if short > 0 and not tt.is_company_transfer:
            for r in sorted(by_code[code], key=lambda r: -float(getattr(r, col) or 0)):
                avail = Decimal(str(getattr(r, col) or 0))
                if r.company_id != out_company and r.company_id and avail > 0:
                    sources.append({"company_id": r.company_id, "company_name": names.get(r.company_id, ""),
                                    "available": float(avail), "avg_cost": float(r.avg_cost or 0)})
        out.append({"line_no": first[code].line_no, "product_code": code, "product_name": first[code].product_name,
                    "need": float(qty), "available": float(have), "short": float(short), "sources": sources})
    return {"checked": True, "short": any(x["short"] > 0 for x in out), "warehouse_code": out_wh,
            "company_id": out_company, "company_name": names.get(out_company, ""), "bucket": tt.bucket, "lines": out}


def _shortage_message(av: dict) -> str:
    parts = []
    for x in av["lines"]:
        if x["short"] <= 0:
            continue
        hint = ", ".join(f"{s['company_name']} có {s['available']:g}" for s in x["sources"][:3])
        parts.append(f"dòng {x['line_no']} mã {x['product_code']}: {av['company_name'] or 'công ty'} còn {x['available']:g}, "
                     f"cần {x['need']:g}, thiếu {x['short']:g}" + (f" (cùng kho: {hint})" if hint else ""))
    return "; ".join(parts[:20])


def create_company_transfer(db: Session, doc: StockDoc, source_company_id: int, user) -> StockDoc:
    """Lập phiếu chuyển công ty NHÁP cho phần thiếu của phiếu xuất `doc`, lấy từ `source_company_id` cùng kho. Số chuyển mỗi mã
    = min(thiếu, công ty nguồn đang có); đơn giá = giá vốn hiện tại của công ty nguồn (sửa được trên phiếu, kèm lý do)."""
    from app.core.utils import generate_code

    if doc.status in (S.POSTED, S.CANCELLED):
        raise HTTPException(400, "Phiếu đã ghi sổ hoặc đã hủy, không cần chuyển thêm")
    av = check_availability(db, doc)
    picks = []
    for x in av["lines"]:
        src = next((s for s in x["sources"] if s["company_id"] == source_company_id), None)
        if x["short"] > 0 and src:
            picks.append((x["product_code"], min(Decimal(str(x["short"])), Decimal(str(src["available"]))),
                          Decimal(str(src["avg_cost"]))))
    if not picks:
        raise HTTPException(400, "Công ty đã chọn không có hàng cùng kho cho phần thiếu của phiếu này")
    tt = (db.query(StockTxnType).filter(StockTxnType.is_company_transfer.is_(True), StockTxnType.is_active.is_(True),
                                        StockTxnType.direction == int(StockDirection.OUT),
                                        StockTxnType.bucket == av["bucket"]).order_by(StockTxnType.id).first())
    if tt is None:
        raise HTTPException(400, "Chưa khai loại giao dịch Xuất chuyển công ty — chạy script nạp loại giao dịch kho")
    names = _company_names(db, {source_company_id, doc.company_id})
    reason = (f"Chuyển từ {names.get(source_company_id, '')} sang {names.get(doc.company_id, '')} "
              f"để đủ xuất phiếu {doc.code}")
    new = StockDoc(doc_date=doc.doc_date, txn_type_id=tt.id, from_warehouse_code=av["warehouse_code"],
                   to_warehouse_code=av["warehouse_code"], counter_company_id=source_company_id, source_doc_id=doc.id,
                   reason=reason[:500], status=int(S.DRAFT), created_by=user.id, updated_by=user.id)
    _apply_requester(db, new, user, doc.company_id, doc.head_of_dept_id, doc.approver_user_id)
    _check_header(db, new, tt)
    new.code = generate_code(db, StockDoc, CODE_PREFIX)
    db.add(new)
    db.flush()
    from .schema import StockDocLineIn

    _replace_lines(db, new, [StockDocLineIn(product_code=c, qty=q, unit_price=p) for c, q, p in picks], tt, user.id)
    db.flush()
    return new


def _check_transfer_price(db: Session, doc: StockDoc, tt: StockTxnType) -> None:
    """Phiếu chuyển công ty: đơn giá dòng lệch giá vốn công ty chuyển đi thì phải ghi lý do điều chỉnh giá."""
    from app.modules.inventory.service import _find_row

    if not tt.is_company_transfer or (doc.price_note or "").strip():
        return
    for ln in _lines(db, doc.id):
        row = _find_row(db, doc.counter_company_id, doc.from_warehouse_code, ln.product_code, lock=False)
        cost = Decimal(str(row.avg_cost or 0)) if row else Decimal(0)
        price = Decimal(str(ln.unit_price or 0))
        if price and abs(price - cost) > PRICE_TOLERANCE:
            raise HTTPException(400, f"Dòng {ln.line_no} mã {ln.product_code}: giá chuyển {price.normalize():f} khác giá vốn "
                                     f"công ty chuyển đi {cost.normalize():f}. Ghi lý do điều chỉnh giá trước khi trình")


# ── Trình, duyệt, trả lại, từ chối, hủy ───────────────────────────────────────

def submit(db: Session, doc: StockDoc, user) -> int:
    """Trình duyệt. Chặn khi thiếu công ty sở hữu / người duyệt / dòng hàng, công ty xuất không đủ tồn (409, kèm gợi ý), giá
    chuyển sửa mà không ghi lý do. Trả id phiên duyệt nhiều bước, 0 khi duyệt một bước."""
    from . import approval_bridge

    ensure_editable(doc)
    tt = get_txn_type(db, doc.txn_type_id)
    if not doc.company_id:
        raise HTTPException(422, "Chọn Công ty sở hữu trước khi trình")
    _check_header(db, doc, tt)
    picker.check_approver(db, doc.approver_user_id)
    if not _lines(db, doc.id):
        raise HTTPException(400, "Phiếu chưa có dòng hàng")
    av = check_availability(db, doc)
    if av["short"]:
        raise HTTPException(409, "Công ty sở hữu không đủ tồn để xuất, chưa trình: " + _shortage_message(av)
                            + ". Lập phiếu chuyển công ty ở mục Thiếu tồn của phiếu")
    _check_transfer_price(db, doc, tt)
    record_decision(db, user.id, ENTITY, doc.id, DecisionAction.SUBMIT, doc_code=doc.code, evidence=[
        ("Loại giao dịch", tt.name), ("Công ty sở hữu", _company_names(db, {doc.company_id}).get(doc.company_id, "")),
        ("Người duyệt đã chọn", _user_name(db, doc.approver_user_id))])
    doc.status, doc.return_note, doc.updated_by = int(S.PENDING), "", user.id
    db.flush()
    return approval_bridge.start_approval(db, doc, user)


def _user_name(db: Session, user_id: int) -> str:
    from app.core.audit import resolve_actor

    return resolve_actor(db, user_id) if user_id else ""


def can_approve(db: Session, doc: StockDoc, user) -> bool:
    """Duyệt một bước: người duyệt được chọn (kể cả chính người lập nếu họ tự chọn mình — chốt 03/12/2026), hoặc người có quyền
    `approve` mà phạm vi phủ phiếu. Người lập đã chọn NGƯỜI KHÁC thì không tự duyệt thay."""
    from app.core.auth import get_perm_profile, user_has_permission
    from app.core.scoping import get_scoped

    if not user_has_permission(db, user, ENTITY, "approve"):
        return False
    if user.id == doc.approver_user_id:
        return True
    if user.id == doc.created_by or (doc.requester_employee_id and
                                     doc.requester_employee_id == getattr(user, "employee_id", 0)):
        return False
    return get_scoped(db, StockDoc, ENTITY, doc.id, user, get_perm_profile(db, user), "approve") is not None


def _ensure_pending(doc: StockDoc) -> None:
    if doc.status != S.PENDING:
        raise HTTPException(400, "Phiếu không ở trạng thái chờ duyệt")


def mark_approved(db: Session, doc: StockDoc, actor_id: int) -> None:
    doc.status, doc.approved_by, doc.approved_at, doc.updated_by = int(S.APPROVED), actor_id, datetime.now(), actor_id
    record_decision(db, actor_id, ENTITY, doc.id, DecisionAction.APPROVE, doc_code=doc.code)


def approve(db: Session, doc: StockDoc, user) -> None:
    _ensure_pending(doc)
    if not can_approve(db, doc, user):
        raise HTTPException(403, "Bạn không phải người duyệt phiếu kho này (người lập chỉ duyệt khi tự chọn mình làm người duyệt)")
    mark_approved(db, doc, user.id)


def mark_returned(db: Session, doc: StockDoc, actor_id: int, reason: str) -> None:
    doc.status, doc.return_note, doc.updated_by = int(S.RETURNED), reason[:500], actor_id
    record_decision(db, actor_id, ENTITY, doc.id, DecisionAction.RETURN, doc_code=doc.code, reason=reason)


def return_to_requester(db: Session, doc: StockDoc, user, reason: str) -> None:
    _ensure_pending(doc)
    if not can_approve(db, doc, user):
        raise HTTPException(403, "Bạn không phải người duyệt phiếu kho này")
    mark_returned(db, doc, user.id, reason)


def mark_cancelled(db: Session, doc: StockDoc, actor_id: int, reason: str, action=DecisionAction.CANCEL) -> None:
    record_decision(db, actor_id, ENTITY, doc.id, action, doc_code=doc.code, reason=reason)
    doc.status = int(S.CANCELLED)
    doc.reason = (reason or "").strip()[:500] or doc.reason
    doc.updated_by = actor_id
    db.flush()
    _notify_origin(db, doc)


def reject(db: Session, doc: StockDoc, user, reason: str) -> None:
    _ensure_pending(doc)
    if not can_approve(db, doc, user):
        raise HTTPException(403, "Bạn không phải người duyệt phiếu kho này")
    mark_cancelled(db, doc, user.id, reason, DecisionAction.REJECT)


def cancel(db: Session, doc: StockDoc, user, reason: str) -> None:
    from . import approval_bridge

    if doc.status not in CANCELLABLE:
        raise HTTPException(400, "Chỉ hủy được phiếu chưa ghi sổ; phiếu đã ghi sổ thì lập phiếu điều chỉnh")
    if doc.status == S.PENDING:
        approval_bridge.withdraw_running_approval(db, doc, user, reason)
    mark_cancelled(db, doc, user.id, reason)


# ── Ghi sổ ────────────────────────────────────────────────────────────────────

def _transfer_in_type(db: Session, tt: StockTxnType) -> StockTxnType:
    """Loại giao dịch của nửa NHẬP khi chuyển kho / chuyển công ty (cùng cờ, chiều nhập); không có thì dùng loại của phiếu."""
    flag = StockTxnType.is_company_transfer if tt.is_company_transfer else StockTxnType.is_transfer
    pair = (db.query(StockTxnType).filter(flag.is_(True), StockTxnType.direction == int(StockDirection.IN),
                                          StockTxnType.bucket == tt.bucket).order_by(StockTxnType.id).first())
    return pair or tt


def post(db: Session, doc: StockDoc, user):
    """Ghi sổ phiếu ĐÃ DUYỆT. 409 kèm danh sách dòng khi ghi sổ làm tồn âm của công ty xuất; không ghi gì cả nếu có dòng âm."""
    from app.modules.finished_stock import lots
    from app.modules.inventory.model import InventoryMove
    from app.modules.inventory.service import _find_row, _recompute

    if doc.status != S.APPROVED:
        raise HTTPException(400, "Chỉ ghi sổ được phiếu đã được Trưởng bộ phận duyệt")
    tt = get_txn_type(db, doc.txn_type_id)
    _check_header(db, doc, tt)
    lines = _lines(db, doc.id)
    if not lines:
        raise HTTPException(400, "Phiếu chưa có dòng hàng")
    bucket = StockBucket(tt.bucket)
    out_wh, in_wh, out_company, in_company = _sides(doc, tt)
    names = _company_names(db, {out_company}) if out_wh else {}

    #  1) Khóa dòng tồn và kiểm âm TRƯỚC khi ghi bất cứ gì: cộng phát sinh xuất theo mã — một mã có thể nằm nhiều dòng.
    out_by_key: dict[str, Decimal] = defaultdict(Decimal)
    first_line: dict[str, int] = {}
    if out_wh:
        for ln in lines:
            out_by_key[ln.product_code] += Decimal(ln.qty)
            first_line.setdefault(ln.product_code, ln.line_no)
    avg_cost: dict[str, float] = {}
    errors = []
    held = _held_for_production(db, out_company, out_wh, set(out_by_key)) if out_wh and bucket == StockBucket.ACTUAL else {}
    for code, need in out_by_key.items():
        row = _find_row(db, out_company, out_wh, code, lock=True)
        have = Decimal(str(getattr(row, _BUCKET_COLUMN[bucket]) or 0)) if row else Decimal(0)
        avg_cost[code] = float(row.avg_cost or 0) if row else 0.0
        if have - held.get(code, Decimal(0)) - need < 0:
            who = f" công ty {names.get(out_company, '')}" if out_company else ""
            hold = f" (đang giữ cho sản xuất và đơn hàng {held[code].normalize():f})" if held.get(code) else ""
            errors.append(f"dòng {first_line[code]} mã {code} kho {out_wh}{who}: tồn {STOCK_BUCKET_LABELS[bucket].lower()} "
                          f"còn {have.normalize():f}{hold}, xuất {need.normalize():f}")
    if errors:
        raise HTTPException(409, "Ghi sổ làm tồn âm, chưa ghi gì: " + "; ".join(errors[:20]))

    #  2) Ghi dòng sổ. Mỗi nửa mang công ty của chính nó — giá vốn không trộn giữa hai công ty.
    in_type = _transfer_in_type(db, tt) if (tt.is_transfer or tt.is_company_transfer) else tt
    touched: set[tuple[int, str, str, str, str]] = set()
    for ln in lines:
        common = {"product_code": ln.product_code, "bucket": int(bucket), "doc_id": doc.id, "doc_line_id": ln.id,
                  "brand_code": doc.brand_code, "ref_type": "stock_doc", "ref_id": doc.id,
                  "note": f"{doc.code} · {tt.name}", "created_by": user.id, "updated_by": user.id}
        #  Thành phẩm theo lô: xuất chia ra từng lô (hạn gần nhất trước); nửa nhập của phiếu chuyển mang đúng các lô đó.
        parts = [(0, Decimal(ln.qty))]
        if out_wh and bucket == StockBucket.ACTUAL:
            parts = lots.split_out(db, out_company, out_wh, ln.product_code, ln.qty)
        if out_wh:
            for lot_id, part in parts:
                db.add(InventoryMove(company_id=out_company, warehouse_code=out_wh, qty=-part, lot_id=lot_id,
                                     unit_price=avg_cost.get(ln.product_code, 0), txn_type_id=tt.id, **common))
            touched.add((out_company, out_wh, ln.product_code, ln.product_name, ln.unit))
        if in_wh:
            if tt.is_transfer:
                price = avg_cost.get(ln.product_code, 0)
            elif tt.is_company_transfer:
                price = float(ln.unit_price or 0) or avg_cost.get(ln.product_code, 0)
            else:
                cur = _find_row(db, in_company, in_wh, ln.product_code, lock=False)
                price = float(ln.unit_price or 0) or (float(cur.avg_cost or 0) if cur else 0.0)
            for lot_id, part in parts:
                db.add(InventoryMove(company_id=in_company, warehouse_code=in_wh, qty=part, unit_price=price,
                                     lot_id=lots.lot_in_company(db, lot_id, in_company, user.id) if lot_id else 0,
                                     txn_type_id=in_type.id, **common))
            touched.add((in_company, in_wh, ln.product_code, ln.product_name, ln.unit))
    db.flush()
    for company, wh, code, name, unit in touched:
        _recompute(db, company, wh, code, name, unit)

    #  3) Đổi trạng thái + sổ vết.
    doc.status = int(S.POSTED)
    doc.posted_by, doc.posted_at = user.id, datetime.now()
    doc.updated_by = user.id
    total = sum(Decimal(ln.qty) for ln in lines)
    cn = _company_names(db, {doc.company_id, doc.counter_company_id} - {0})
    evidence = [("Loại giao dịch", tt.name), ("Nhóm tồn", STOCK_BUCKET_LABELS[bucket]),
                ("Kho xuất", out_wh or "—"), ("Kho nhập", in_wh or "—"), ("Số dòng", len(lines)),
                ("Tổng số lượng", f"{total.normalize():f}"), ("Công ty sở hữu", cn.get(doc.company_id, "—"))]
    if tt.is_company_transfer:
        evidence.append(("Công ty chuyển đi", cn.get(doc.counter_company_id, "—")))
        if doc.price_note:
            evidence.append(("Lý do điều chỉnh giá", doc.price_note))
    record_decision(db, user.id, ENTITY, doc.id, DecisionAction.POST, doc_code=doc.code, evidence=evidence)
    _notify_origin(db, doc)


def _held_for_production(db: Session, company_id: int, warehouse_code: str, codes: set[str]) -> dict[str, Decimal]:
    """Hàng đang giữ ở kho này (kế hoạch 261207): vật tư đã chuyển sang kho NCC cho lệnh gia công chưa tiêu hao, thành phẩm
    tạm giữ cho đơn sản xuất, và hàng giữ cho đơn hàng theo phương án dùng tồn kho. Phiếu kho thường không được xuất lấn vào phần này."""
    from app.modules.finished_stock.lots import held_at_warehouse
    from app.modules.production_order import material_plan
    from app.modules.production_order.service import reserved_finished

    held = {c: Decimal(q) for c, q in material_plan.reserved_by_outsource(db, company_id, codes,
                                                                          warehouse_code=warehouse_code).items()}
    for code in codes:
        fg = reserved_finished(db, company_id, warehouse_code, code)
        if fg:
            held[code] = held.get(code, Decimal(0)) + fg
    for code, qty in held_at_warehouse(db, company_id, warehouse_code, codes).items():   # phương án dùng tồn của đơn hàng
        held[code] = held.get(code, Decimal(0)) + qty
    return {c: q for c, q in held.items() if q > 0}


def _notify_origin(db: Session, doc: StockDoc) -> None:
    """Phiếu do chứng từ khác sinh ra (vd chuyển vật tư cho lệnh gia công) — báo chứng từ gốc tính lại số đã chuyển."""
    if doc.origin_type == "outsource_order":
        from app.modules.outsource_order.service import on_stock_doc_changed

        on_stock_doc_changed(db, doc)


# ── Đọc ───────────────────────────────────────────────────────────────────────

def lines_of(db: Session, doc_id: int) -> list[dict]:
    return [{"id": r.id, "line_no": r.line_no, "product_code": r.product_code, "product_name": r.product_name,
             "unit": r.unit, "qty": float(r.qty or 0), "unit_price": float(r.unit_price or 0), "note": r.note}
            for r in _lines(db, doc_id)]


def serialize(db: Session, docs: list[StockDoc], with_lines: bool = False) -> list[dict]:
    from app.core.audit import resolve_actor

    types = {t.id: t for t in db.query(StockTxnType).filter(StockTxnType.id.in_({d.txn_type_id for d in docs}))} \
        if docs else {}
    companies = _company_names(db, {d.company_id for d in docs} | {d.counter_company_id for d in docs})
    names: dict[int, str] = {}

    def name_of(uid: int) -> str:
        if uid and uid not in names:
            names[uid] = resolve_actor(db, uid)
        return names.get(uid, "") if uid else ""

    source_codes = dict(db.query(StockDoc.id, StockDoc.code).filter(
        StockDoc.id.in_({d.source_doc_id for d in docs if d.source_doc_id})).all()) if docs else {}
    out = []
    for d in docs:
        tt = types.get(d.txn_type_id)
        row = {"id": d.id, "code": d.code, "doc_date": d.doc_date.isoformat() if d.doc_date else None,
               "txn_type_id": d.txn_type_id, "txn_type_name": tt.name if tt else "",
               "direction": tt.direction if tt else 0, "bucket": tt.bucket if tt else 0,
               "is_transfer": bool(tt.is_transfer) if tt else False,
               "is_company_transfer": bool(tt.is_company_transfer) if tt else False,
               "company_id": d.company_id, "company_name": companies.get(d.company_id, ""),
               "counter_company_id": d.counter_company_id, "counter_company_name": companies.get(d.counter_company_id, ""),
               "department_id": d.department_id, "department_name": d.department_name,
               "requester": d.requester, "requester_employee_id": d.requester_employee_id,
               "requester_position": d.requester_position, "head_of_dept_id": d.head_of_dept_id,
               "head_of_dept": d.head_of_dept, "approver_user_id": d.approver_user_id,
               "approver_name": name_of(d.approver_user_id), "approved_by": d.approved_by,
               "approved_by_name": name_of(d.approved_by),
               "approved_at": d.approved_at.isoformat() if d.approved_at else None, "return_note": d.return_note,
               "source_doc_id": d.source_doc_id, "source_doc_code": source_codes.get(d.source_doc_id, ""),
               "price_note": d.price_note,
               "from_warehouse_code": d.from_warehouse_code, "to_warehouse_code": d.to_warehouse_code,
               "brand_code": d.brand_code, "status": d.status, "reason": d.reason, "receiver": d.receiver,
               "posted_by": d.posted_by, "posted_by_name": name_of(d.posted_by),
               "posted_at": d.posted_at.isoformat() if d.posted_at else None,
               "created_by": d.created_by, "creator_name": name_of(d.created_by),
               "created_at": d.created_at.isoformat() if d.created_at else None,
               "updated_at": d.updated_at.isoformat() if d.updated_at else None}
        if with_lines:
            row["lines"] = lines_of(db, d.id)
        out.append(row)
    return out

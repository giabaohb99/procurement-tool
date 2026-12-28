"""Yêu cầu thanh toán: gom khoản nợ theo NCC (mỗi NCC 1 phiếu); khi 'Đã chi' cập nhật payable."""
import json

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile
from app.core.base_model import mark_deleted
from app.core.scoping import apply_scope
from app.modules.payable.model import Payable
from app.modules.payable.service import recalc_status
from app.modules.supplier.model import Supplier

from . import leave_encashment_payout as payout
from .hr_payout_guard import PAYMENT_SOURCE_LEAVE_ENCASHMENT
from .model import PaymentRequest, PaymentRequestLine
from .schema import PRequestCreate, PRequestUpdate

# request_date: cho bộ lọc điều kiện lọc theo ngày (apply_range_filters vẫn lo _from/_to)
FILTERABLE = ["code", "supplier_code", "status", "source_type", "request_date", "payment_method"]
ENTITY = "payment_request"

# Loại công nợ một phiếu gom: hàng · vận chuyển · chi phí thu mua (bao-CR-319 P5).
# Mỗi phiếu chỉ MỘT loại × MỘT nhà cung cấp — `create_requests` tự tách theo cặp đó.
SOURCE_TYPES = ("goods", "shipping", "import_cost", "production")   # production: gia công (Đơn hàng sản xuất)

# CR-035 — hình thức thanh toán. Mặc định 'transfer' để phiếu cũ giữ nguyên bản in (có chuyển khoản).
PAYMENT_METHODS = ("transfer", "cash")


def norm_method(v) -> str:
    """Chuẩn hóa hình thức thanh toán; giá trị lạ -> 'transfer' (không để bản in mất thông tin NCC)."""
    return v if v in PAYMENT_METHODS else "transfer"


# CR-149 (ticket #14) — 3 câu chữ bản in người dùng sửa được: Nội dung thanh toán /
# Diễn giải bảng / Nội dung chuyển khoản. Chỉ nhận đúng 3 khóa này, khóa lạ bị bỏ.
PRINT_TEXT_KEYS = ("content", "line_desc", "transfer")
PRINT_TEXT_MAX = 500   # câu in trên khổ A4, dài hơn là tràn dòng — cắt thẳng tay


def norm_print_texts(v) -> str:
    """Chuẩn hóa dict người dùng gửi -> chuỗi JSON lưu DB; cả 3 khóa rỗng -> lưu ""
    (bản in rơi về câu tự động theo prepay như trước CR-149)."""
    if not isinstance(v, dict):
        return ""
    out = {}
    for k in PRINT_TEXT_KEYS:
        s = str(v.get(k) or "").strip()[:PRINT_TEXT_MAX]
        if s:
            out[k] = s
    return json.dumps(out, ensure_ascii=False) if out else ""


def parse_print_texts(raw) -> dict:
    """Đọc cột print_texts (JSON) -> dict cho API/bản in; rỗng hay hỏng -> {} (câu tự động)."""
    try:
        d = json.loads(raw or "")
    except (ValueError, TypeError):
        return {}
    if not isinstance(d, dict):
        return {}
    return {k: str(d[k]) for k in PRINT_TEXT_KEYS if str(d.get(k) or "").strip()}


def get_request(db: Session, rid: int) -> PaymentRequest:
    """Nạp phiếu theo id. ai-CR-176: phiếu đã xóa mềm coi như không có (404)."""
    obj = db.get(PaymentRequest, rid)
    if not obj or obj.is_deleted:
        raise HTTPException(404, "Không tìm thấy phiếu yêu cầu thanh toán")
    return obj


def lines_of(db: Session, rid: int):
    return db.query(PaymentRequestLine).filter(PaymentRequestLine.request_id == rid).all()


def matching_payables(db: Session, supplier_code: str, source_type: str,
                      po_code: str, invoice_no: str, company_id: int | None = None) -> list[Payable]:
    """Các khoản công nợ ứng với 1 dòng phiếu — khớp theo (NCC + loại + mã PO + số hóa đơn).

    Một hóa đơn có thể ứng với NHIỀU khoản nợ (mỗi lần giao 1 khoản), nên trả về danh sách.
    Chưa có số hóa đơn thì coi như chưa khớp được khoản nào."""
    if not (invoice_no or "").strip() or not supplier_code:
        return []
    q = db.query(Payable).filter(
        Payable.supplier_code == supplier_code,
        Payable.source_type == source_type,
        Payable.po_code == (po_code or ""),
        Payable.invoice_no == invoice_no)
    if company_id is not None:
        q = q.filter(Payable.company_id == company_id)
    return q.all()


def matching_payables_for_line(db: Session, req: PaymentRequest, ln: PaymentRequestLine) -> list[Payable]:
    """BM-039 (A1 chốt 28/12, rà của Agent 4): khớp theo chữ (NCC, loại, số đơn, số hóa đơn) CÓ GÁC CÔNG TY, cùng một luật cho
    mọi chỗ (đọc số nợ, gửi duyệt, chi, cấn trừ, soát cấn trừ):

    - dòng có `payable_id`: lọc theo công ty của CHÍNH khoản đó (khoản đã được kiểm phạm vi lúc gắn). Phiếu cũ gom nợ hai pháp
      nhân (trước bao-CR-274) vẫn khớp đủ các lần giao cùng hóa đơn trong đúng pháp nhân của từng khoản; sửa số đơn / số hóa
      đơn của dòng sang số của công ty khác thì không khớp được;
    - dòng gõ tay (không `payable_id`): lọc theo công ty của phiếu; phiếu không có công ty thì không khớp gì (gửi duyệt báo
      dòng không khớp, không khớp âm thầm sang công ty khác)."""
    company: int | None
    if ln.payable_id:
        own = db.query(Payable.company_id).filter(Payable.id == ln.payable_id).scalar()
        company = int(own or 0) if own is not None else int(req.company_id or 0)
    else:
        if not req.company_id:
            return []
        company = int(req.company_id)
    return matching_payables(db, req.supplier_code, req.source_type, ln.po_code, ln.invoice_no, company)


def payables_of_line(db: Session, req: PaymentRequest, ln: PaymentRequestLine) -> list[Payable]:
    """Các khoản công nợ mà MỘT dòng phiếu đang trỏ tới — khớp (NCC + loại + mã PO + số HĐ),
    không khớp được thì lùi về `payable_id` của dòng. Cùng luật với lúc chi tiền (`set_status`)
    nên số hiển thị và số sẽ bị trừ khi chi không lệch nhau."""
    pays = matching_payables_for_line(db, req, ln)
    if not pays and ln.payable_id:
        p = db.get(Payable, ln.payable_id)
        pays = [p] if p else []
    return pays


def delivery_invoice_date(db: Session, payables: list[Payable], use_incur_date: bool = True) -> str:
    """Ngày hóa đơn gốc = tab_po_delivery.invoice_date hoặc POItem.invoice_date hoặc incur_date của đợt giao.

    `use_incur_date=False` (bao-CR-509): chỉ lấy ngày hóa đơn GÕ THẬT trên đợt giao / dòng ĐMH,
    bỏ nấc lùi về ngày nhận hàng — nấc đó là giá trị mặc định chứ không phải dữ liệu, không
    được đè lên ngày người lập đã gõ tay trên phiếu."""
    from app.modules.purchase_order.model import PODelivery, POItem
    for p in payables:
        if not p:
            continue
        if p.ref_type == "delivery" and p.ref_id:
            d = db.get(PODelivery, p.ref_id)
            if d:
                if (d.invoice_date or "").strip():
                    return d.invoice_date
                if d.po_item_id:
                    it = db.get(POItem, d.po_item_id)
                    if it and (it.invoice_date or "").strip():
                        return it.invoice_date
        # Có số hóa đơn mà chưa gõ ngày hóa đơn riêng -> mặc định lấy ngày phát sinh công nợ (ngày nhận hàng)
        if use_incur_date and (p.invoice_no or "").strip() and (p.incur_date or "").strip():
            return p.incur_date
    return ""


def misa_by_po_code(db: Session, po_codes: list[str]) -> dict[str, str]:
    """Ticket #26 — map mã PO -> mã MISA của ĐMH, gom một truy vấn cho cả phiếu (tránh N+1).

    Dòng phiếu chỉ chụp lại mã PO dạng chuỗi (không có po_id), còn mã MISA nhập/sửa
    trên ĐMH sau khi phiếu đã lập nên phải join theo mã lúc đọc, không lưu lên dòng.
    """
    from app.modules.purchase_order.model import PurchaseOrder

    codes = {(c or "").strip() for c in po_codes if (c or "").strip()}
    if not codes:
        return {}
    rows = db.query(PurchaseOrder.code, PurchaseOrder.misa_code).filter(
        PurchaseOrder.code.in_(codes)).all()
    return {code: (misa or "") for code, misa in rows}


def filter_by_misa_code(q, misa_code: str):
    """Ticket #26 (đợt 2) — lọc danh sách phiếu theo mã MISA của ĐMH.

    Phiếu không lưu mã MISA (chỉ dòng phiếu chụp mã PO) nên lọc đi ba nhịp bằng subquery:
    ĐMH có mã MISA khớp -> mã PO -> dòng phiếu -> phiếu. Cùng khuôn với lọc po_code ở list_.
    """
    from sqlalchemy import select

    from app.modules.purchase_order.model import PurchaseOrder

    po_sub = select(PurchaseOrder.code).where(PurchaseOrder.misa_code.like(f"%{misa_code}%"))
    sub = select(PaymentRequestLine.request_id).where(PaymentRequestLine.po_code.in_(po_sub))
    return q.filter(PaymentRequest.id.in_(sub))


def misa_codes_by_request(db: Session, request_ids: list[int]) -> dict[int, str]:
    """Ticket #26 — gộp mã MISA các dòng của mỗi phiếu thành chuỗi "MS1, MS2" cho màn danh sách.

    Hai truy vấn cho cả trang (tránh N+1): dòng phiếu -> mã PO, rồi mã PO -> mã MISA.
    Một phiếu nhiều PO nên phải gộp; mã trùng trong cùng phiếu chỉ hiện một lần.
    """
    if not request_ids:
        return {}
    rows = db.query(PaymentRequestLine.request_id, PaymentRequestLine.po_code).filter(
        PaymentRequestLine.request_id.in_(request_ids)).order_by(PaymentRequestLine.id).all()
    misa = misa_by_po_code(db, [po for _, po in rows])
    agg: dict[int, list[str]] = {}
    for rid, po in rows:
        code = misa.get((po or "").strip(), "")
        bucket = agg.setdefault(rid, [])
        if code and code not in bucket:
            bucket.append(code)
    return {rid: ", ".join(codes) for rid, codes in agg.items()}


def _remaining(p: Payable) -> float:
    return round(float(p.total or 0) - float(p.paid_amount or 0), 2)


def _line_rows(db: Session, data_lines, supplier_code: str, fill_from_payable: bool) -> list[dict]:
    """Chuẩn hóa dòng người dùng gửi lên thành các dòng sẽ ghi DB, đã gom nhóm.

    - `fill_from_payable=True` (lúc TẠO): ô nào bỏ trống thì lấy theo khoản nợ.
      Lúc SỬA thì KHÔNG lấy đè — người dùng có quyền xóa trắng số hóa đơn trên bản nháp.
    - Gom các dòng cùng (mã PO + số hóa đơn) thành 1 dòng như trước; dòng CHƯA có số hóa đơn
      thì để riêng, vì chưa biết chúng có thuộc cùng một hóa đơn hay không.
    """
    groups: dict[tuple, dict] = {}
    for idx, ln in enumerate(data_lines):
        p = db.get(Payable, ln.payable_id) if ln.payable_id else None
        if p and supplier_code and p.supplier_code != supplier_code:
            continue
        po_code = ((ln.po_code or "") or (p.po_code if p and fill_from_payable else "")).strip()
        invoice_no = ((ln.invoice_no or "") or (p.invoice_no if p and fill_from_payable else "")).strip()
        invoice_date = (ln.invoice_date or "").strip()
        if not invoice_date and p and fill_from_payable:
            invoice_date = delivery_invoice_date(db, [p])
        amt = float(ln.amount or 0)
        offset = max(0.0, float(ln.offset_amount or 0))
        # CR-260: dòng có phần cấn trừ thì số chi thêm là CHỦ ĐÍCH (kể cả 0 đồng khi
        # treo phủ hết nợ) — không được tự điền lại bằng nợ còn lại như dòng thường.
        if amt <= 0 and p and offset <= 0:
            amt = _remaining(p)

        key = (po_code, invoice_no) if invoice_no else (po_code, "", idx)
        row = groups.get(key)
        if row:
            row["amount"] = round(row["amount"] + amt, 2)
            row["offset_amount"] = round(row["offset_amount"] + offset, 2)
            row["invoice_date"] = row["invoice_date"] or invoice_date
        else:
            groups[key] = {"payable_id": p.id if p else 0, "po_code": po_code,
                           "invoice_no": invoice_no, "invoice_date": invoice_date,
                           "amount": round(amt, 2), "offset_amount": round(offset, 2)}
    return list(groups.values())


def resolve_creator_dept_id(db: Session, user_id: int) -> int:
    """Phòng ban của người lập phiếu (tài khoản -> nhân sự -> phòng), 0 nếu chưa gắn.

    bao-CR-414 GĐ4: dùng cho phiếu gõ tay / phiếu gom toàn nợ cũ chưa gắn phòng."""
    from app.modules.employee.model import Employee
    from app.modules.user.model import User

    user = db.get(User, user_id) if user_id else None
    emp = db.get(Employee, user.employee_id) if (user and user.employee_id) else None
    return int(emp.department_id or 0) if emp else 0


def ensure_payables_in_scope(db: Session, user, ids) -> None:
    """bao-CR-274 — khoản nợ gắn vào phiếu phải nằm trong phạm vi `payable` người tạo được xem: `create_requests` lấy
    nợ theo id (`db.get`) nên bỏ qua lọc phạm vi, gõ thẳng id là kéo được nợ của pháp nhân khác vào phiếu.
    ai-CR-236: tách khỏi controller để cổng MCP (`agent_hub/draft_create`) gọi chung một luật với form web."""
    ids = {int(i) for i in ids if i}
    if not ids:
        return
    visible = {pid for (pid,) in apply_scope(
        db.query(Payable.id).filter(Payable.id.in_(ids)), Payable, "payable",
        user, get_perm_profile(db, user)).all()}
    if ids - visible:
        raise HTTPException(403, "Có khoản công nợ ngoài phạm vi bạn được xem — "
                                 "không đưa vào phiếu được")


def ensure_source_allowed(db: Session, user, source_type: str, action: str) -> None:
    """Plan Sản xuất điều 52: vai giới hạn theo nguồn (cờ `tab_role.source_limit`, bên Sản xuất) chỉ lập phiếu của nguồn mình, và
    không ghi nhận đã chi (chi vẫn ở Tài chính). Người có ít nhất một vai không giới hạn nguồn thì không đổi gì."""
    from app.core.scoping import allowed_sources

    sources = allowed_sources(get_perm_profile(db, user), ENTITY, "write" if action == "pay" else action)
    if sources is None:
        return
    if action == "pay" or source_type not in sources:
        raise HTTPException(403, "Việc này ngoài phần được giao cho vai của bạn"
                                 + (" (ghi nhận đã chi do Tài chính làm)" if action == "pay" else ""))


def money_flags(db: Session, user, req: PaymentRequest) -> dict:
    """Plan Sản xuất điều 56: nút *Ghi nhận chi* và *Hoàn tiền* ở chi tiết phiếu hiện theo cờ này, không theo quyền sửa phiếu.
    Cùng điều kiện với hai đường `/pay`, `/refund`: quyền `write` phủ phiếu, không chỉ có vai giới hạn nguồn (`ensure_source_allowed`
    loại `pay`), đúng trạng thái. Một câu phạm vi."""
    from app.core.auth import user_has_permission
    from app.core.scoping import allowed_sources

    if payout.is_payout(req) or not user_has_permission(db, user, ENTITY, "write"):
        return {"can_pay": False, "can_refund": False}
    if allowed_sources(get_perm_profile(db, user), ENTITY, "write") is not None:
        return {"can_pay": False, "can_refund": False}
    in_scope = apply_scope(db.query(PaymentRequest.id).filter(PaymentRequest.id == req.id), PaymentRequest, ENTITY, user,
                           get_perm_profile(db, user), "write").first() is not None
    refundable = (req.status == "paid" and bool(req.prepay)
                  and any(line_hanging(ln) > 0.01 for ln in lines_of(db, req.id))) if in_scope else False
    return {"can_pay": in_scope and req.status == "approved", "can_refund": refundable}


def ensure_company_in_scope(db: Session, user, company_id: int, source_type: str = "") -> None:
    """BM-039: phiếu gõ tay (không đi từ khoản nợ) nhận `company_id` do người gọi gửi; công ty đó phải nằm trong phạm vi `create`
    của người lập. Thử phạm vi trên một "phiếu giả" mang công ty đó, phòng và người lập của chính họ (một câu)."""
    from sqlalchemy import literal, select

    from app.core.scoping import scope_condition

    if not company_id:
        raise HTTPException(400, "Phiếu chưa có công ty")   # rà Agent 4: company_id 0 lách được việc khớp theo công ty
    profile = get_perm_profile(db, user)
    seat = type("_RequestSeat", (), {
        "company_id": literal(int(company_id)), "department_id": literal(int(profile.get("dept_id") or 0)),
        "created_by": literal(int(getattr(user, "id", 0) or 0)), "source_type": literal(source_type or ""),
        "source_ref_id": literal(0)})
    cond = scope_condition(seat, ENTITY, user, profile, "create")
    if cond is not None and db.execute(select(literal(1)).where(cond)).first() is None:
        raise HTTPException(403, "Công ty của phiếu nằm ngoài phạm vi bạn được lập")


def create_requests(db: Session, data: PRequestCreate, user_id: int) -> list[PaymentRequest]:
    """Tạo phiếu; các khoản nợ thuộc nhiều NCC hoặc nhiều CÔNG TY nhận hóa đơn -> tách
    mỗi cặp (NCC, công ty) 1 phiếu (bao-CR-274 — trước đây chỉ tách theo NCC, company_id
    lấy theo khoản nợ đầu tiên nên nợ 2 pháp nhân bị gom chung và phiếu đóng dấu nhầm
    công ty). Gom các khoản nợ cùng (mã PO + Số HĐ) thành 1 dòng duy nhất trên phiếu.

    CR-066: KHÔNG còn chặn thiếu số hóa đơn ở đây — bản nháp được để trống để in trình ký,
    điều kiện đủ chỉ bị bắt lúc GỬI DUYỆT (xem `check_submit`)."""
    if not data.lines:
        raise HTTPException(400, "Chưa có dòng đề nghị thanh toán nào")
    # duoc-CR-719: nguồn thanh toán nghỉ phép CHỈ do máy tạo (leave_encashment_payout), không qua API tạo phiếu.
    if data.source_type == PAYMENT_SOURCE_LEAVE_ENCASHMENT:
        raise HTTPException(400, "YCTT thanh toán nghỉ phép do hệ thống tự tạo khi duyệt phiếu thanh toán "
                                 "nghỉ phép — không tạo tay được")

    # gom theo (supplier_code, source_type, company_id); dòng gõ tay (không gắn khoản nợ)
    # lấy theo phần đầu phiếu
    groups: dict[tuple, list] = {}
    heads: dict[tuple, str] = {}     # key -> supplier_name
    # bao-CR-414 GĐ4 — phòng xử lý của các khoản nợ trong từng phiếu. Một phiếu KHÔNG được
    # trộn nợ của hai phòng (phòng nào tự mua thì phòng đó theo dõi thanh toán của mình);
    # nợ cũ department_id = 0 coi như "chưa gắn", đi chung với phòng nào cũng được.
    depts: dict[tuple, set[int]] = {}
    manual: list = []
    for ln in data.lines:
        p = db.get(Payable, ln.payable_id) if ln.payable_id else None
        if not p:
            manual.append(ln)
            continue
        key = (p.supplier_code, p.source_type, p.company_id or 0)
        groups.setdefault(key, []).append(ln)
        heads.setdefault(key, p.supplier_name)
        if int(p.department_id or 0):
            depts.setdefault(key, set()).add(int(p.department_id))
    for key, ids in depts.items():
        if len(ids) > 1:
            raise HTTPException(400, "Các khoản nợ chọn thuộc HAI phòng xử lý khác nhau — "
                                     "mỗi phiếu chỉ gom nợ của một phòng, hãy tách phiếu")
    creator_dept_id = resolve_creator_dept_id(db, user_id)

    if manual:
        supplier_code = (data.supplier_code or "").strip()
        if not supplier_code:
            raise HTTPException(400, "Chưa chọn nhà cung cấp cho phiếu")
        source_type = data.source_type if data.source_type in SOURCE_TYPES else "goods"
        # Form không chọn công ty mà các khoản nợ kèm theo đều thuộc MỘT công ty thì dòng
        # gõ tay đi chung phiếu đó (đúng hành vi cũ); nhiều công ty thì đứng phiếu riêng.
        pay_companies = {k[2] for k in groups}
        company_id = data.company_id or (pay_companies.pop() if len(pay_companies) == 1 else 0)
        key = (supplier_code, source_type, company_id)
        groups.setdefault(key, []).extend(manual)
        if key not in heads:
            sup = db.query(Supplier).filter(Supplier.code == supplier_code).first()
            heads[key] = sup.name if sup else supplier_code

    created = []
    for (supplier_code, source_type, company_id), items in groups.items():
        rows = _line_rows(db, items, supplier_code, fill_from_payable=True)
        if not rows:
            continue
        supplier_name = heads[(supplier_code, source_type, company_id)]
        group_depts = depts.get((supplier_code, source_type, company_id)) or set()
        req = PaymentRequest(
            supplier_code=supplier_code, supplier_name=supplier_name,
            company_id=company_id, source_type=source_type,
            # phòng của phiếu = phòng xử lý của nợ gắn vào; không có (gõ tay / nợ cũ) thì
            # là phòng của người lập
            department_id=next(iter(group_depts)) if group_depts else creator_dept_id,
            request_date=data.request_date, note=data.note, status="draft",
            payment_method=norm_method(data.payment_method),
            prepay=1 if data.prepay else 0,
            head_of_dept_id=int(data.head_of_dept_id or 0), head_of_dept=data.head_of_dept or "",   # bao-CR-553
            total=round(sum(r["amount"] for r in rows), 2), created_by=user_id, updated_by=user_id)
        sync_head_of_dept(db, req)
        db.add(req)
        db.flush()
        req.code = f"YCTT{req.id:05d}"

        for r in rows:
            db.add(PaymentRequestLine(request_id=req.id, payable_id=r["payable_id"], po_code=r["po_code"],
                                      invoice_no=r["invoice_no"], invoice_date=r["invoice_date"],
                                      amount=r["amount"], offset_amount=r["offset_amount"],
                                      created_by=user_id, updated_by=user_id))
        db.flush()
        created.append(req)
    if not created:
        raise HTTPException(400, "Không có dòng hợp lệ để tạo phiếu")
    db.commit()
    for req in created:
        record(db, user_id, ENTITY, req.id, "create")
    return created


def sync_head_of_dept(db: Session, req: PaymentRequest) -> None:
    """bao-CR-553 — ghi kép ô Trưởng bộ phận (có id thì tên theo id, chỉ có tên thì tra id),
    chung đường với YCMH / YCBG / ĐMH. Cả hai rỗng thì để rỗng: bản in tự lùi về trưởng phòng
    của người lập."""
    if not int(req.head_of_dept_id or 0) and not (req.head_of_dept or "").strip():
        req.head_of_dept_id, req.head_of_dept = 0, ""
        return
    from app.modules.employee.service import sync_employee_ref
    sync_employee_ref(db, req, "head_of_dept_id", "head_of_dept")


# CR-066: duyệt xong là khóa số tiền / số hóa đơn — chặn ở BACKEND chứ không chỉ ẩn nút trên UI.
EDIT_LOCK_MSG = {
    "submitted": "Phiếu đang chờ duyệt, không sửa được — thu hồi (từ chối) rồi mới sửa",
    "approved": "Phiếu đã duyệt, không sửa được số tiền và số hóa đơn nữa",
    "paid": "Phiếu đã chi, không sửa được",
    "cancelled": "Phiếu đã bị từ chối, không sửa được",
}


def _keep_unsent_offsets(db: Session, rid: int, data_lines) -> None:
    """bao-CR-511 — dòng gửi lên KHÔNG kèm `offset_amount` thì lấy lại phần cấn trừ đang lưu.

    Màn cũ (`frontend/`) chưa có ô cấn trừ nên bấm Lưu phiếu nháp là gửi dòng thiếu ô đó;
    trước đây schema mặc định 0 nên phần cấn trừ người khác nhập ở màn mới bị XÓA IM LẶNG
    — tới lúc duyệt không cấn trừ gì, NCC được chi đủ trong khi tiền treo vẫn treo.
    Khớp theo khoản nợ (`payable_id`), dòng gõ tay thì theo (mã PO, số HĐ).
    """
    if all(ln.offset_amount is not None for ln in data_lines):
        return
    by_payable: dict[int, float] = {}
    by_ref: dict[tuple, float] = {}
    for old in lines_of(db, rid):
        offset = float(old.offset_amount or 0)
        if offset <= 0:
            continue
        if old.payable_id:
            by_payable[old.payable_id] = by_payable.get(old.payable_id, 0.0) + offset
        by_ref[((old.po_code or "").strip(), (old.invoice_no or "").strip())] = offset
    for ln in data_lines:
        if ln.offset_amount is not None:
            continue
        if ln.payable_id and ln.payable_id in by_payable:
            ln.offset_amount = by_payable.pop(ln.payable_id)
        else:
            ln.offset_amount = by_ref.pop(((ln.po_code or "").strip(), (ln.invoice_no or "").strip()), 0.0)


def update_request(db: Session, rid: int, data: PRequestUpdate, user_id: int) -> PaymentRequest:
    req = get_request(db, rid)
    payout.ensure_not_payee(db, req, user_id)       # duoc-CR-719 H1: người nhận không tự sửa YCTT của mình
    # CR-149: người dùng in phiếu SAU khi duyệt, nên câu chữ bản in phải sửa được ở
    # cả submitted/approved — nhưng chỉ khi payload KHÔNG đụng trường nào khác
    # (tiền, hóa đơn, hình thức... vẫn khóa cứng như CR-066). paid/cancelled khóa hẳn.
    fields = data.model_dump(exclude_unset=True)
    only_print_texts = set(fields) == {"print_texts"}
    if req.status != "draft" and not (only_print_texts and req.status in ("submitted", "approved")):
        raise HTTPException(400, EDIT_LOCK_MSG.get(req.status, "Phiếu không còn ở trạng thái nháp, không sửa được"))
    is_pay = payout.is_payout(req)
    if is_pay:
        # duoc-CR-719: nguồn nghỉ phép chỉ nhận vài ô + số tiền của dòng duy nhất; mọi thứ khác 400.
        payout.apply_payout_update(db, req, fields, data.lines, user_id)
    for k, v in data.model_dump(exclude_unset=True, exclude={"lines"}).items():
        if is_pay and k == "prepay":
            continue
        if k == "payment_method":
            v = norm_method(v)
        elif k == "prepay":                 # CR-146: chỉ nhận 0/1
            v = 1 if v else 0
        elif k == "print_texts":            # CR-149: dict -> JSON đã lọc khóa + cắt độ dài
            v = norm_print_texts(v)
        setattr(req, k, v)
    if "head_of_dept_id" in fields or "head_of_dept" in fields:
        sync_head_of_dept(db, req)
    if data.lines is not None and not is_pay:
        _keep_unsent_offsets(db, rid, data.lines)
        db.query(PaymentRequestLine).filter(PaymentRequestLine.request_id == rid).delete()
        rows = _line_rows(db, data.lines, req.supplier_code, fill_from_payable=False)
        for r in rows:
            db.add(PaymentRequestLine(request_id=rid, payable_id=r["payable_id"], po_code=r["po_code"],
                                      invoice_no=r["invoice_no"], invoice_date=r["invoice_date"],
                                      amount=r["amount"], offset_amount=r["offset_amount"],
                                      created_by=user_id, updated_by=user_id))
        req.total = round(sum(r["amount"] for r in rows), 2)
    req.updated_by = user_id
    db.commit()
    record(db, user_id, ENTITY, rid, "update")
    db.refresh(req)
    return req


# ============ bao-CR-509 — CẬP NHẬT YCTT THEO CÔNG NỢ HIỆN TẠI ============
# Dòng phiếu lưu BẢN CHỤP số đề nghị chi / mã PO / số HĐ lúc lập. Sửa ĐMH sau đó làm
# công nợ đổi, còn phiếu đứng yên ở số cũ. Khách chốt 28/09/2026:
#   - chỉ phiếu NHÁP mới được nạp lại (xem trước rồi mới ghi), phiếu đã gửi duyệt trở
#     đi khóa như cũ nhưng màn chi tiết phải CẢNH BÁO khi số trên phiếu lệch công nợ;
#   - số mới = nợ còn lại hiện tại của các khoản khớp dòng, trừ phần cấn trừ (CR-260);
#   - dòng gõ tay không gắn công nợ giữ nguyên; khoản nợ đã xóa / đã tất toán thì số về 0
#     và HIỆN RA cho người dùng tự quyết, không tự bỏ dòng;
#   - phiếu trả trước (CR-268) không có công nợ nên không áp dụng.
# Một hàm `plan_refresh` dùng chung cho cả xem trước, ghi, và cờ lệch ở màn chi tiết —
# đừng chép luật sang giao diện.

# Tình trạng từng dòng khi so với công nợ (mã chuỗi, chỉ trả qua API, không lưu DB).
SYNC_CHANGED = "changed"            # số / mã PO / số HĐ / ngày HĐ sẽ đổi
SYNC_UNCHANGED = "unchanged"        # đã khớp công nợ
SYNC_MANUAL = "manual"              # dòng gõ tay, không gắn khoản nợ nào -> giữ nguyên
SYNC_PAYABLE_MISSING = "payable_missing"  # khoản nợ dòng từng gắn đã bị xóa -> về 0
SYNC_PAID_OFF = "paid_off"          # khoản nợ đã tất toán -> về 0
SYNC_DUPLICATE = "duplicate"        # cùng khoản nợ với một dòng phía trên -> về 0

# Trạng thái mà số trên phiếu còn phải bám công nợ. Đã chi / đã từ chối là chuyện đã xong.
_SYNC_WATCH_STATUSES = ("draft", "submitted", "approved")


def refresh_block_reason(req: PaymentRequest) -> str:
    """Lý do phiếu KHÔNG được nạp lại theo công nợ; rỗng = được."""
    if payout.is_payout(req):
        return "Phiếu thanh toán nghỉ phép không có công nợ, nên không cập nhật theo công nợ được"
    if req.prepay:
        return ("Phiếu thanh toán trước chưa gắn công nợ (tiền chi trước thành tiền treo), "
                "nên không cập nhật theo công nợ được")
    if req.status != "draft":
        return ("Chỉ phiếu Nháp mới cập nhật theo công nợ được — "
                + EDIT_LOCK_MSG.get(req.status, "phiếu không còn ở trạng thái nháp"))
    return ""


def plan_refresh(db: Session, req: PaymentRequest) -> dict:
    """Tính số MỚI của từng dòng theo công nợ hiện tại — KHÔNG ghi gì xuống DB.

    Phần cấn trừ (CR-260) chỉ trừ khi phiếu còn nháp / chờ duyệt: duyệt xong thì cấn trừ
    đã được thực thi vào `paid_amount` của khoản nợ, trừ thêm lần nữa là trừ hai lần.

    Một khoản nợ chỉ được tính cho MỘT dòng (dòng đứng trên): hai dòng cùng trỏ một khoản
    nợ mà dòng nào cũng nhận đủ nợ còn lại thì phiếu đề nghị chi gấp đôi."""
    subtract_offset = req.status in ("draft", "submitted")
    claimed: set[int] = set()
    rows: list[dict] = []
    for idx, ln in enumerate(lines_of(db, req.id), start=1):
        old_amount = round(float(ln.amount or 0), 2)
        old_po, old_inv, old_date = ln.po_code or "", ln.invoice_no or "", ln.invoice_date or ""
        offset = max(0.0, round(float(ln.offset_amount or 0), 2))
        pays = payables_of_line(db, req, ln)
        row = {"line_id": ln.id, "index": idx, "payable_ids": [p.id for p in pays],
               "offset_amount": offset, "payable_remaining": None,
               "po_code_old": old_po, "invoice_no_old": old_inv, "invoice_date_old": old_date,
               "amount_old": old_amount,
               "po_code_new": old_po, "invoice_no_new": old_inv, "invoice_date_new": old_date,
               "amount_new": old_amount}
        if not pays:
            if ln.payable_id:
                row.update(state=SYNC_PAYABLE_MISSING, amount_new=0.0,
                           reason="Khoản công nợ của dòng này không còn (đã bị xóa hoặc đổi) — "
                                  "số đề nghị về 0, cân nhắc bỏ dòng")
            else:
                row.update(state=SYNC_MANUAL, reason="Không gắn công nợ, giữ nguyên")
        else:
            fresh = [p for p in pays if p.id not in claimed]
            if not fresh:
                row.update(state=SYNC_DUPLICATE, amount_new=0.0, payable_remaining=0.0,
                           reason="Cùng khoản công nợ với một dòng phía trên (nợ đã tính ở dòng đó) — "
                                  "số đề nghị về 0")
            else:
                claimed.update(p.id for p in fresh)
                remaining = round(sum(max(0.0, _remaining(p)) for p in fresh), 2)
                deduct = offset if subtract_offset else 0.0
                new_amount = round(max(0.0, remaining - deduct), 2)
                # Mã PO / số HĐ: công nợ có thì theo công nợ, trống thì giữ bản gõ tay (khoản
                # chi phí nhập khẩu thường sinh nợ trước khi có số hóa đơn — bao-CR-319 P5).
                new_po = next((p.po_code for p in fresh if (p.po_code or "").strip()), "") or old_po
                new_inv = next((p.invoice_no for p in fresh if (p.invoice_no or "").strip()), "") or old_inv
                new_date = (delivery_invoice_date(db, fresh, use_incur_date=False) or old_date
                            or delivery_invoice_date(db, fresh))
                row.update(payable_remaining=remaining, amount_new=new_amount,
                           po_code_new=new_po, invoice_no_new=new_inv, invoice_date_new=new_date)
                if remaining <= 0.01:
                    row.update(state=SYNC_PAID_OFF,
                               reason="Khoản công nợ đã tất toán — số đề nghị về 0, cân nhắc bỏ dòng")
                else:
                    reason = f"Theo nợ còn lại {remaining:,.0f} đ"
                    if deduct > 0.01:
                        reason += f" trừ cấn trừ {deduct:,.0f} đ"
                    if (new_po, new_inv, new_date) != (old_po, old_inv, old_date):
                        reason += "; mã PO / số HĐ / ngày HĐ lấy theo công nợ"
                    if deduct > remaining + 0.01:
                        reason += "; phần cấn trừ VƯỢT nợ còn lại — duyệt sẽ bị chặn, hãy sửa phần cấn trừ"
                    changed = (abs(new_amount - old_amount) > 0.01
                               or (new_po, new_inv, new_date) != (old_po, old_inv, old_date))
                    row.update(state=SYNC_CHANGED if changed else SYNC_UNCHANGED,
                               reason=reason if changed else "Đã khớp công nợ")
        row["amount_changed"] = abs(row["amount_new"] - old_amount) > 0.01
        row["changed"] = row["amount_changed"] or (
            (row["po_code_new"], row["invoice_no_new"], row["invoice_date_new"]) != (old_po, old_inv, old_date))
        rows.append(row)

    old_total = round(sum(r["amount_old"] for r in rows), 2)
    new_total = round(sum(r["amount_new"] for r in rows), 2)
    block = refresh_block_reason(req)
    watched = not req.prepay and req.status in _SYNC_WATCH_STATUSES
    return {
        "request_id": req.id, "code": req.code, "status": req.status, "prepay": int(req.prepay or 0),
        "can_apply": not block, "blocked_reason": block,
        "old_total": old_total, "new_total": new_total,
        "changed_count": sum(1 for r in rows if r["changed"]),
        # Cờ cảnh báo ở màn chi tiết: chỉ tính theo SỐ TIỀN (mã PO / số HĐ lệch không đổi
        # số bị trừ lúc chi — `set_status` còn lùi về payable_id).
        "out_of_sync": watched and any(r["amount_changed"] for r in rows),
        "lines": rows,
    }


def apply_refresh(db: Session, rid: int, user_id: int) -> tuple[PaymentRequest, dict]:
    """GHI số mới theo công nợ vào phiếu NHÁP. Tính lại từ DB ngay lúc ghi — không tin số
    giao diện gửi lên, vì công nợ có thể đổi giữa lúc xem trước và lúc bấm Cập nhật."""
    req = get_request(db, rid)
    block = refresh_block_reason(req)
    if block:
        raise HTTPException(400, block)
    plan = plan_refresh(db, req)
    changed = [r for r in plan["lines"] if r["changed"]]
    if not changed:
        return req, plan
    by_id = {ln.id: ln for ln in lines_of(db, rid)}
    for r in changed:
        ln = by_id[r["line_id"]]
        ln.amount = r["amount_new"]
        ln.po_code = r["po_code_new"]
        ln.invoice_no = r["invoice_no_new"]
        ln.invoice_date = r["invoice_date_new"]
        ln.updated_by = user_id
    req.total = plan["new_total"]
    req.updated_by = user_id
    db.commit()
    details = "; ".join(
        f"{r['po_code_new'] or r['invoice_no_new'] or 'dòng ' + str(r['index'])}: "
        f"{r['amount_old']:,.0f} → {r['amount_new']:,.0f}" for r in changed[:10])
    if len(changed) > 10:
        details += f"; … và {len(changed) - 10} dòng khác"
    record(db, user_id, ENTITY, rid, "update",
           f"Cập nhật theo công nợ: {len(changed)} dòng thay đổi, tổng đề nghị "
           f"{plan['old_total']:,.0f} → {plan['new_total']:,.0f} đ ({details})")
    db.refresh(req)
    return req, plan


def check_submit(db: Session, req: PaymentRequest) -> None:
    """CR-066 — điều kiện GỬI DUYỆT: mỗi dòng phải khớp một khoản công nợ CÒN NỢ.

    Bản nháp được để trống số hóa đơn (in ra trình ký, điền tay), nhưng đã trình duyệt chi thì
    phải có hóa đơn và phải trỏ đúng vào khoản nợ — nếu không, lúc ghi nhận chi tiền sẽ không
    trừ được vào đâu, công nợ treo và dòng ĐMH không bao giờ lên 'Hoàn thành'.

    CR-268 — NGOẠI LỆ phiếu THANH TOÁN TRƯỚC (prepay=1): chưa có công nợ để khớp là
    đúng bản chất (chi trước khi nhận hàng / tạm ứng NCC), nên miễn điều kiện khớp.
    Tiền chi ra thành TIỀN TREO, đối trừ sau (xem apply_prepay_offsets / offset_supplier_hanging)."""
    if payout.is_payout(req):          # duoc-CR-719: nhánh nguồn nghỉ phép đứng ĐẦU, bỏ khớp công nợ
        payout.check_payout_submit(db, req)
        return
    lines = lines_of(db, req.id)
    if not lines:
        raise HTTPException(400, "Phiếu chưa có dòng đề nghị nào")
    offset_total = round(sum(float(ln.offset_amount or 0) for ln in lines), 2)
    if req.prepay:
        # CR-260: phiếu TRẢ TRƯỚC là phiếu SINH ra tiền treo — không có chuyện nó
        # lại cấn trừ tiền treo; lọt cả hai là vòng tiền tự nuốt đuôi.
        if offset_total > 0.01:
            raise HTTPException(400, "Phiếu trả trước không có phần cấn trừ tiền treo — "
                                     "bỏ phần cấn trừ hoặc bỏ tick 'Thanh toán trước'")
        bad = [str(i) for i, ln in enumerate(lines, start=1) if float(ln.amount or 0) <= 0]
        if bad:
            raise HTTPException(400, "Phiếu trả trước có dòng số tiền không dương: dòng " + ", ".join(bad))
        return
    # CR-260 — soát SƠ BỘ phần cấn trừ ngay lúc gửi duyệt cho người lập biết sớm;
    # soát CHẶT (kèm thực thi) nằm ở lúc DUYỆT — apply_line_offsets.
    if offset_total > 0.01:
        treo = get_hanging_lines(db, req.supplier_code, req.source_type, "")
        available = round(sum(line_hanging(t) for _r, t in treo), 2)
        if available + 0.01 < offset_total:
            raise HTTPException(400, f"Phần cấn trừ trên phiếu ({offset_total:,.0f} đ) vượt tiền treo "
                                     f"còn lại của NCC ({available:,.0f} đ) — sửa lại phiếu trước khi gửi duyệt")
    problems = []
    for i, ln in enumerate(lines, start=1):
        label = ln.po_code or f"dòng {i}"
        if not (ln.invoice_no or "").strip():
            problems.append(f"{label}: chưa có Số hóa đơn")
            continue
        pays = matching_payables_for_line(db, req, ln)
        if not pays and req.source_type in ("import_cost", "production") and ln.payable_id:
            # bao-CR-319 P5: khoản chi phí thường sinh nợ TRƯỚC khi có số hóa đơn (tờ khai,
            # hóa đơn cước về sau), người lập gõ số HĐ ngay trên phiếu → khớp theo đúng khoản
            # nợ mà dòng phiếu trỏ tới. Lúc chi tiền `set_status` cũng lùi về payable_id như vậy.
            p = db.get(Payable, ln.payable_id)
            if p and p.supplier_code == req.supplier_code and p.source_type == req.source_type:
                pays = [p]
        if not pays:
            problems.append(f"{label}: không có khoản công nợ nào khớp Số HĐ {ln.invoice_no} "
                            f"(sai số hóa đơn / mã PO, hoặc hàng chưa được ghi nhận nhận)")
        elif all(_remaining(p) <= 0.01 for p in pays):
            problems.append(f"{label}: khoản công nợ theo Số HĐ {ln.invoice_no} đã tất toán")
    if problems:
        raise HTTPException(400, "Chưa gửi duyệt được: " + "; ".join(problems))


def delete_request(db: Session, rid: int, user_id: int):
    req = get_request(db, rid)
    if payout.is_payout(req):
        raise HTTPException(400, payout.MSG_NO_DELETE)
    #  bao-CR-547 (đại ca chốt 01/10/2026): chỉ xóa được phiếu NHÁP. Trước đây chặn mỗi phiếu đã
    #  chi — phiếu chờ duyệt / đã duyệt mà chưa chi vẫn xóa được, mở xóa nhiều là xóa cả loạt.
    #  Phiếu đã gửi đi mà không dùng nữa thì Từ chối, không xóa.
    if req.status != "draft":
        raise HTTPException(400, "Chỉ xóa được phiếu yêu cầu thanh toán ở trạng thái Nháp")
    #  ai-CR-176: xóa MỀM — dòng đề nghị chi / đính kèm giữ nguyên, chỉ đánh cờ + mốc + người xóa.
    mark_deleted(req, user_id)
    db.commit()
    record(db, user_id, ENTITY, rid, "delete", f"Xóa mềm phiếu {req.code}")


#  bao-CR-511 — trạng thái NGUỒN hợp lệ cho từng đích, khớp đúng các nút trên hai màn:
#  Gửi duyệt từ Nháp · Duyệt / Từ chối từ Chờ duyệt · Ghi nhận đã chi từ Đã duyệt.
#  Trước đây không kiểm gì: gọi thẳng API là phiếu ĐÃ TỪ CHỐI sống lại thành Chờ duyệt,
#  hay phiếu ĐÃ CHI bị ghi chi lần hai (cộng tiền trả vào công nợ hai lần).
ALLOWED_FROM: dict[str, tuple[str, ...]] = {
    "submitted": ("draft",),
    "approved": ("submitted",),
    "cancelled": ("submitted",),
    "paid": ("approved",),
}
STATUS_LABELS = {"draft": "Nháp", "submitted": "Chờ duyệt", "approved": "Đã duyệt",
                 "paid": "Đã chi", "cancelled": "Đã từ chối"}


def set_status(db: Session, rid: int, status: str, user_id: int, reason: str = "",
               *, allow_any_source: bool = False) -> PaymentRequest:
    """`allow_any_source=True` chỉ dành cho công cụ nhập Misa (tạo phiếu rồi ghi Đã chi
    ngay, bỏ qua duyệt) — mọi đường người dùng bấm đều phải đi đúng thứ tự."""
    req = get_request(db, rid)
    if payout.is_payout(req):
        # duoc-CR-719: H1 người nhận không tự gửi/duyệt/từ chối/chi YCTT của mình; L2 khóa dòng + chặn dòng đã xóa mềm.
        payout.ensure_not_payee(db, req, user_id)
        req = payout.lock_live_payout(db, rid)
    allowed = ALLOWED_FROM.get(status)
    if not allow_any_source and allowed is not None and req.status not in allowed:
        raise HTTPException(
            400, f"Phiếu đang ở trạng thái \"{STATUS_LABELS.get(req.status, req.status)}\" — không chuyển "
                 f"sang \"{STATUS_LABELS.get(status, status)}\" được. Tải lại trang để xem trạng thái mới nhất.")
    if status == "submitted":
        check_submit(db, req)
    affected_po_ids: set[int] = set()
    production_payable_ids: set[int] = set()   # công nợ gia công: cộng lại hai cột tiền của đơn sản xuất sau khi chi
    # CR-260 — phần cấn trừ tiền treo ghi trên dòng phiếu THỰC THI đúng lúc DUYỆT
    # (trước đó chỉ là ý định, nháp sửa/xóa vô hại). Soát fail thì raise ngay tại
    # đây -> chưa commit gì, phiếu vẫn ở Chờ duyệt.
    is_pay = payout.is_payout(req)     # duoc-CR-719: nguồn nghỉ phép không có cấn trừ / công nợ / tiến độ ĐMH
    offset_applied = (apply_line_offsets(db, req, user_id, affected_po_ids)
                      if status == "approved" and not is_pay else 0.0)
    req.status = status
    req.updated_by = user_id
    if status == "cancelled":
        req.reject_reason = reason
    if status == "paid" and not is_pay and not req.prepay:
        #  Rà Agent 4 (BM-039): dòng không khớp khoản nợ nào (kể cả đường lùi `payable_id`) mà vẫn chuyển Đã chi thì công nợ
        #  không giảm, tiền cũng không thành tiền treo, không lỗi nào. Chặn và nói rõ dòng nào, trước khi trừ đồng nào.
        unmatched = [ln.po_code or ln.invoice_no or f"dòng {i}" for i, ln in enumerate(lines_of(db, rid), start=1)
                     if float(ln.amount or 0) > 0 and not payables_of_line(db, req, ln)]
        if unmatched:
            raise HTTPException(400, "Không ghi nhận chi được: dòng " + ", ".join(unmatched)
                                     + " không khớp khoản công nợ nào; sửa số đơn, số hóa đơn hoặc công ty của phiếu trước")
    if status == "paid" and is_pay:
        payout.mark_payout_paid(db, req)
    elif status == "paid":
        # cộng tiền đã trả vào các khoản nợ (phân bổ theo po_code + invoice_no)
        for ln in lines_of(db, rid):
            rem_to_pay = float(ln.amount or 0)
            if rem_to_pay <= 0:
                continue
            matched_payables = matching_payables_for_line(db, req, ln)
            if not matched_payables and ln.payable_id:
                p_single = db.get(Payable, ln.payable_id)
                if p_single:
                    matched_payables = [p_single]

            def _pay(p, amt):
                p.paid_amount = round(float(p.paid_amount or 0) + amt, 2)
                recalc_status(p)
                if p.source_type == "production":
                    production_payable_ids.add(p.id)
                if p.source_type == "goods" and p.ref_type == "delivery":
                    from app.modules.purchase_order.model import PODelivery
                    d = db.get(PODelivery, p.ref_id)
                    if d:
                        affected_po_ids.add(d.po_id)

            # Một hóa đơn có thể ứng với NHIỀU khoản nợ (mỗi lần giao 1 khoản). Chỉ trả vào
            # khoản CÒN NỢ — khoản đã tất toán phải bỏ qua, nếu không tiền dồn hết vào nó
            # (công nợ âm) còn khoản thật sự còn nợ vẫn treo, dòng ĐMH không bao giờ đủ
            # điều kiện vào `completed`.
            for p in matched_payables:
                if rem_to_pay <= 0:
                    break
                p_rem = max(0.0, float(p.total or 0) - float(p.paid_amount or 0))
                if p_rem <= 0:
                    continue
                pay_part = min(rem_to_pay, p_rem)
                _pay(p, pay_part)
                rem_to_pay = round(rem_to_pay - pay_part, 2)

            if rem_to_pay > 0 and matched_payables:
                # trả DƯ so với nợ (chi thêm, làm tròn...) -> ghi vào đúng khoản của dòng phiếu
                p = (db.get(Payable, ln.payable_id) if ln.payable_id else None) or matched_payables[-1]
                _pay(p, rem_to_pay)
                rem_to_pay = 0.0

            # CR-268 — ghi lại phần đã trừ được vào công nợ ngay lúc chi. Phiếu trả trước
            # chưa có công nợ thì rem_to_pay còn nguyên -> allocated = 0, toàn bộ số tiền
            # thành TIỀN TREO chờ đối trừ (apply_prepay_offsets lúc nhận hàng, hoặc kế toán
            # bấm tay). Phiếu trả trước chi SAU khi đã nhận hàng thì khớp nợ bình thường ở
            # trên -> allocated = đủ, không sinh treo ảo.
            ln.allocated_amount = round(float(ln.amount or 0) - rem_to_pay, 2)
        if production_payable_ids:
            from app.modules.production.payable_service import refresh_orders_of_payables
            refresh_orders_of_payables(db, production_payable_ids)
    db.commit()
    record(db, user_id, ENTITY, rid, status, reason)
    if offset_applied > 0.01:
        record(db, user_id, ENTITY, rid, "update",
               f"Cấn trừ {offset_applied:,.0f} đ tiền treo trả trước vào công nợ khi duyệt (CR-260)")
    # Cấn trừ lúc DUYỆT cũng có thể tất toán khoản nợ -> dòng ĐMH đủ điều kiện
    # tiến trạng thái, nên chạy auto-progress cho cả approved lẫn paid.
    if affected_po_ids:
        # tự tiến trạng thái dòng ĐMH; KHÔNG được làm hỏng thao tác chi tiền (đã commit)
        try:
            # LAZY import tránh circular (purchase_order ↔ payment/payable)
            from app.modules.purchase_order import service as po_service
            from app.modules.purchase_order.model import PurchaseOrder
            for po_id in affected_po_ids:
                po = db.get(PurchaseOrder, po_id)
                if po and not po.is_deleted:   # ai-CR-176
                    po_service.apply_auto_progress(db, po, user_id)
        except Exception:
            db.rollback()
    db.refresh(req)
    return req


# ============================== CR-268 — TIỀN TREO ==============================
# Phiếu THANH TOÁN TRƯỚC (prepay=1) chi tiền khi CHƯA có công nợ -> số đã chi "treo"
# lại chờ đối trừ. Hai loại treo, phân biệt bằng po_code trên DÒNG phiếu:
#   - Treo GẮN ĐƠN  (po_code = "POxxxxx"): tự động đối trừ vào công nợ HÀNG của đúng
#     đơn đó ngay khi nhận hàng sinh nợ (apply_prepay_offsets, gọi từ recompute_effects).
#   - Treo CẤP NCC  (po_code = ""): KHÔNG tự trừ — ngoài đời có hai đường: (A) cấn trừ
#     vào một đơn sau (kế toán bấm offset_supplier_hanging), hoặc (B) trả full đơn sau
#     rồi NCC hoàn cọc (kế toán ghi record_refund). Máy không đoán được ý người.
# Bất biến CỨNG: mọi lần đối trừ <= min(treo còn lại, nợ còn lại) — không bao giờ đẩy
# công nợ âm (vết xe payment-allocation-bug 82ce6ad).


def line_hanging(ln: PaymentRequestLine) -> float:
    """Tiền treo còn lại của 1 dòng = đã chi - đã đối trừ - NCC đã hoàn."""
    return round(float(ln.amount or 0) - float(ln.allocated_amount or 0)
                 - float(ln.refunded_amount or 0), 2)


def get_hanging_lines(db: Session, supplier_code: str, source_type: str = "goods",
                      po_code: str | None = None,
                      department_id: int = 0) -> list[tuple[PaymentRequest, PaymentRequestLine]]:
    """Các dòng còn TIỀN TREO của 1 NCC: dòng thuộc phiếu prepay=1 ĐÃ CHI, chưa trừ hết.

    po_code=None -> mọi dòng; po_code="" -> chỉ treo CẤP NCC (không gắn đơn);
    po_code="POxxxxx" -> chỉ treo gắn đúng đơn đó. Trả về theo phiếu CŨ trước (FIFO).

    department_id (bao-CR-414 GĐ4): khác 0 thì chỉ lấy treo của phiếu trả trước do ĐÚNG
    phòng đó lập (hoặc phiếu cũ chưa gắn phòng) — tiền ứng của Nhà máy không được đem
    cấn vào nợ của phòng khác. 0 = không lọc theo phòng (hành vi cũ)."""
    if not supplier_code:
        return []
    q = (db.query(PaymentRequest, PaymentRequestLine)
         .join(PaymentRequestLine, PaymentRequestLine.request_id == PaymentRequest.id)
         .filter(PaymentRequest.status == "paid",
                 PaymentRequest.prepay == 1,
                 PaymentRequest.supplier_code == supplier_code,
                 PaymentRequest.source_type == source_type))
    if po_code is not None:
        q = q.filter(PaymentRequestLine.po_code == (po_code or ""))
    if int(department_id or 0):
        q = q.filter(PaymentRequest.department_id.in_([0, int(department_id)]))
    rows = q.order_by(PaymentRequest.id.asc(), PaymentRequestLine.id.asc()).all()
    return [(req, ln) for req, ln in rows if line_hanging(ln) > 0.01]


def summarize_hanging(db: Session, supplier_code: str, source_type: str = "goods",
                      po_code: str | None = None) -> dict:
    """Gói dữ liệu tiền treo cho API/AI: tổng còn treo + từng dòng kèm số đã trừ/đã hoàn."""
    rows = get_hanging_lines(db, supplier_code, source_type, po_code)
    items = [{
        "request_id": req.id, "request_code": req.code, "request_date": req.request_date,
        "line_id": ln.id, "po_code": ln.po_code,
        "amount": float(ln.amount or 0),
        "allocated_amount": float(ln.allocated_amount or 0),
        "refunded_amount": float(ln.refunded_amount or 0),
        "hanging": line_hanging(ln),
    } for req, ln in rows]
    return {"total": round(sum(it["hanging"] for it in items), 2), "items": items}


def apply_prepay_offsets(db: Session, po_code: str, supplier_code: str, user_id: int) -> float:
    """TỰ ĐỘNG đối trừ tiền treo GẮN ĐƠN vào công nợ HÀNG của đúng đơn đó.

    Gọi từ purchase_order.service.recompute_effects (sau khi upsert công nợ, trước khi
    tính tiến độ dòng — is_line_paid đọc paid_amount). CHỈ flush, KHÔNG commit, KHÔNG
    record() (audit commit session, gọi ở đây là hỏng transaction đang dở).

    Idempotent: chạy lại không trừ thêm vì treo đã giảm tương ứng. Trả về tổng đã trừ."""
    if not po_code or not supplier_code:
        return 0.0
    treo = get_hanging_lines(db, supplier_code, "goods", po_code)
    if not treo:
        return 0.0
    payables = (db.query(Payable)
                .filter(Payable.supplier_code == supplier_code,
                        Payable.source_type == "goods",
                        Payable.po_code == po_code)
                .order_by(Payable.id.asc()).all())
    total_applied = 0.0
    for p in payables:
        p_rem = _remaining(p)
        if p_rem <= 0.01:
            continue
        touched = False
        for _req, ln in treo:
            hang = line_hanging(ln)
            if hang <= 0.01:
                continue
            part = round(min(hang, p_rem), 2)          # trần cứng min(treo, nợ)
            p.paid_amount = round(float(p.paid_amount or 0) + part, 2)
            ln.allocated_amount = round(float(ln.allocated_amount or 0) + part, 2)
            ln.updated_by = user_id
            p_rem = round(p_rem - part, 2)
            total_applied = round(total_applied + part, 2)
            touched = True
            if p_rem <= 0.01:
                break
        if touched:
            recalc_status(p)
    if total_applied:
        db.flush()
    return total_applied


def offset_supplier_hanging(db: Session, payable: Payable, amount: float, user_id: int) -> float:
    """Kế toán BẤM TAY cấn trừ tiền treo CẤP NCC (không gắn đơn) vào 1 khoản công nợ.

    amount <= 0 nghĩa là "trừ tối đa". Trần cứng: min(treo còn lại, nợ còn lại, số yêu cầu).
    Ăn treo theo phiếu CŨ trước. Hàm này COMMIT + ghi audit (gọi từ endpoint)."""
    p_rem = _remaining(payable)
    if p_rem <= 0.01:
        raise HTTPException(400, "Khoản công nợ này đã tất toán, không còn gì để cấn trừ")
    treo = get_hanging_lines(db, payable.supplier_code, payable.source_type, "",
                             department_id=int(payable.department_id or 0))
    available = round(sum(line_hanging(ln) for _r, ln in treo), 2)
    if available <= 0.01:
        raise HTTPException(400, "NCC này không còn tiền treo (không gắn đơn) để cấn trừ")
    want = float(amount or 0)
    take = round(min(p_rem, available) if want <= 0 else min(want, p_rem, available), 2)
    rem = take
    for _req, ln in treo:
        if rem <= 0.01:
            break
        part = round(min(line_hanging(ln), rem), 2)
        if part <= 0:
            continue
        ln.allocated_amount = round(float(ln.allocated_amount or 0) + part, 2)
        ln.updated_by = user_id
        rem = round(rem - part, 2)
    payable.paid_amount = round(float(payable.paid_amount or 0) + take, 2)
    recalc_status(payable)
    db.commit()
    record(db, user_id, "payable", payable.id, "update",
           f"Cấn trừ {take:,.0f} đ tiền treo trả trước của NCC {payable.supplier_code} (CR-268)")
    return take


def apply_line_offsets(db: Session, req: PaymentRequest, user_id: int,
                       affected_po_ids: set[int]) -> float:
    """CR-260 — THỰC THI phần cấn trừ tiền treo ghi trên dòng phiếu, gọi đúng lúc DUYỆT.

    Lúc lập phiếu `offset_amount` chỉ là Ý ĐỊNH (thu mua bấm ở hộp thoại ĐMH, hoặc
    kế toán sửa trên bản nháp) — công nợ chưa bị đụng, xóa nháp là hết chuyện. Người
    DUYỆT nhìn thấy phần cấn trừ trên phiếu rồi mới gật, nên thực thi đặt ở đây.

    Soát CHẶT trước khi trừ, thiếu là CHẶN DUYỆT với thông báo rõ (không tự đổi số):
    - treo cấp NCC còn lại >= tổng cấn trừ (đơn khác có thể đã dùng trong lúc chờ duyệt);
    - khoản nợ của từng dòng còn nợ >= phần cấn trừ của dòng (nợ có thể đã được trả bớt).
    Trần cứng min(treo, nợ) giữ nguyên như CR-268 — không bao giờ đẩy công nợ âm.
    Chỉ flush, KHÔNG commit (chạy trong transaction của set_status); fail -> raise
    trước commit nên không có nửa vời."""
    lines = [ln for ln in lines_of(db, req.id) if float(ln.offset_amount or 0) > 0.01]
    if not lines:
        return 0.0
    if req.prepay:
        raise HTTPException(400, "Phiếu trả trước không có phần cấn trừ tiền treo — từ chối để người lập sửa")

    treo = get_hanging_lines(db, req.supplier_code, req.source_type, "")
    need = round(sum(float(ln.offset_amount or 0) for ln in lines), 2)
    available = round(sum(line_hanging(t) for _r, t in treo), 2)
    if available + 0.01 < need:
        raise HTTPException(400, f"Không duyệt được: phần cấn trừ trên phiếu ({need:,.0f} đ) vượt tiền treo "
                                 f"còn lại của NCC ({available:,.0f} đ) — tiền treo có thể đã dùng cho phiếu/đơn "
                                 "khác trong lúc chờ duyệt. Từ chối phiếu để người lập sửa lại phần cấn trừ.")

    # Gom sẵn khoản nợ đích của từng dòng + soát đủ nợ TRƯỚC khi trừ đồng nào.
    line_targets: list[tuple[PaymentRequestLine, list[Payable], float]] = []
    for i, ln in enumerate(lines, start=1):
        want = round(float(ln.offset_amount or 0), 2)
        pays = matching_payables_for_line(db, req, ln)
        if not pays and ln.payable_id:
            p_single = db.get(Payable, ln.payable_id)
            pays = [p_single] if p_single else []
        label = ln.po_code or ln.invoice_no or f"dòng {i}"
        if not pays:
            raise HTTPException(400, f"Không duyệt được: {label} chưa khớp khoản công nợ nào để cấn trừ")
        rem_debt = round(sum(_remaining(p) for p in pays), 2)
        if rem_debt + 0.01 < want:
            raise HTTPException(400, f"Không duyệt được: {label} chỉ còn nợ {rem_debt:,.0f} đ, nhỏ hơn phần "
                                     f"cấn trừ {want:,.0f} đ (khoản nợ đã được trả/cấn bớt nơi khác) — "
                                     "từ chối phiếu để người lập sửa lại.")
        line_targets.append((ln, pays, want))

    total_applied = 0.0
    for ln, pays, want in line_targets:
        rem = want
        for p in pays:
            if rem <= 0.01:
                break
            p_rem = _remaining(p)
            if p_rem <= 0.01:
                continue
            part = round(min(rem, p_rem), 2)
            for _r, t in treo:                      # ăn treo theo phiếu CŨ trước (FIFO)
                if part <= 0.01:
                    break
                bite = round(min(line_hanging(t), part), 2)
                if bite <= 0:
                    continue
                t.allocated_amount = round(float(t.allocated_amount or 0) + bite, 2)
                t.updated_by = user_id
                p.paid_amount = round(float(p.paid_amount or 0) + bite, 2)
                part = round(part - bite, 2)
                rem = round(rem - bite, 2)
                total_applied = round(total_applied + bite, 2)
            recalc_status(p)
            if p.source_type == "goods" and p.ref_type == "delivery":
                from app.modules.purchase_order.model import PODelivery
                d = db.get(PODelivery, p.ref_id)
                if d:
                    affected_po_ids.add(d.po_id)
        # Hai dòng cùng trỏ một khoản nợ có thể qua được vòng soát từng-dòng ở trên
        # nhưng cộng lại vẫn vượt nợ — bắt nốt ở đây, tuyệt đối không nửa vời.
        if rem > 0.01:
            raise HTTPException(400, "Không duyệt được: các dòng cấn trừ cộng lại vượt nợ còn lại "
                                     "của cùng một khoản công nợ — từ chối phiếu để người lập sửa lại.")
    db.flush()
    return total_applied


def check_line_offsets(db: Session, req: PaymentRequest) -> list[str]:
    """CR-260 — soát KHÔ phần cấn trừ trên phiếu: cùng bộ luật với apply_line_offsets
    lúc DUYỆT nhưng không trừ đồng nào, không đụng DB. Trả danh sách vướng mắc, rỗng =
    hiện tại bấm Duyệt sẽ qua vòng soát cấn trừ.

    Dùng cho trợ lý AI trả lời "phiếu này duyệt được chưa / vì sao bị chặn". Kết quả
    chỉ đúng TẠI THỜI ĐIỂM soát — treo/nợ vẫn có thể bị phiếu/đơn khác dùng trước khi
    duyệt thật, nên đây là chẩn đoán chứ không phải cam kết."""
    lines = [ln for ln in lines_of(db, req.id) if float(ln.offset_amount or 0) > 0.01]
    if not lines:
        return []
    if req.prepay:
        return ["Phiếu trả trước không được có phần cấn trừ tiền treo — bỏ phần cấn trừ "
                "hoặc bỏ tick 'Thanh toán trước'"]
    problems: list[str] = []
    treo = get_hanging_lines(db, req.supplier_code, req.source_type, "")
    need = round(sum(float(ln.offset_amount or 0) for ln in lines), 2)
    available = round(sum(line_hanging(t) for _r, t in treo), 2)
    if available + 0.01 < need:
        problems.append(f"Tổng cấn trừ trên phiếu ({need:,.0f} đ) vượt tiền treo còn lại "
                        f"của NCC ({available:,.0f} đ)")
    # Trừ MÔ PHỎNG trên bản sao nợ còn lại — bắt được cả trường hợp hai dòng cùng trỏ
    # một khoản nợ mà cộng lại vượt nợ (vòng chốt cuối của apply_line_offsets).
    sim_remaining: dict[int, float] = {}
    for i, ln in enumerate(lines, start=1):
        want = round(float(ln.offset_amount or 0), 2)
        pays = matching_payables_for_line(db, req, ln)
        if not pays and ln.payable_id:
            p_single = db.get(Payable, ln.payable_id)
            pays = [p_single] if p_single else []
        label = ln.po_code or ln.invoice_no or f"dòng {i}"
        if not pays:
            problems.append(f"{label}: chưa khớp khoản công nợ nào để cấn trừ")
            continue
        for p in pays:
            sim_remaining.setdefault(p.id, _remaining(p))
        rem = want
        for p in pays:
            if rem <= 0.01:
                break
            part = round(min(rem, sim_remaining[p.id]), 2)
            if part <= 0:
                continue
            sim_remaining[p.id] = round(sim_remaining[p.id] - part, 2)
            rem = round(rem - part, 2)
        if rem > 0.01:
            problems.append(f"{label}: nợ còn lại nhỏ hơn phần cấn trừ {want:,.0f} đ "
                            "(khoản nợ đã được trả/cấn bớt nơi khác, hoặc trùng khoản nợ "
                            "với dòng khác trên phiếu)")
    return problems


def record_refund(db: Session, rid: int, amount: float, note: str, user_id: int) -> float:
    """Ghi nhận NCC HOÀN TIỀN cho phiếu trả trước (đường B: trả full đơn sau, NCC trả cọc).

    Chỉ áp cho phiếu prepay=1 ĐÃ CHI còn treo. amount <= 0 nghĩa là hoàn toàn bộ phần treo.
    Trần cứng: không vượt tiền treo còn lại. Hàm này COMMIT + ghi audit."""
    req = get_request(db, rid)
    if payout.is_payout(req):
        raise HTTPException(400, "YCTT thanh toán nghỉ phép không có tiền trả trước để hoàn")
    if req.status != "paid" or not req.prepay:
        raise HTTPException(400, "Chỉ ghi nhận hoàn tiền trên phiếu THANH TOÁN TRƯỚC đã chi")
    lines = [ln for ln in lines_of(db, rid) if line_hanging(ln) > 0.01]
    available = round(sum(line_hanging(ln) for ln in lines), 2)
    if available <= 0.01:
        raise HTTPException(400, "Phiếu này không còn tiền treo để ghi nhận hoàn")
    take = float(amount or 0)
    if take <= 0:
        take = available
    if take > available + 0.01:
        raise HTTPException(400, f"Số hoàn ({take:,.0f}) vượt tiền treo còn lại ({available:,.0f})")
    take = round(take, 2)
    rem = take
    for ln in lines:
        if rem <= 0.01:
            break
        part = round(min(line_hanging(ln), rem), 2)
        ln.refunded_amount = round(float(ln.refunded_amount or 0) + part, 2)
        ln.updated_by = user_id
        rem = round(rem - part, 2)
    req.updated_by = user_id
    db.commit()
    record(db, user_id, ENTITY, rid, "update",
           f"NCC hoàn lại {take:,.0f} đ tiền trả trước" + (f" — {note}" if (note or "").strip() else ""))
    return take

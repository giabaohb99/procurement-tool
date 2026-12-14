"""Nghiệp vụ đơn hàng CRM (kế hoạch 261207 P9, SX-DH-08…18). Hàm không commit; controller commit một lần.

**Dòng đời:** Nháp → Chờ duyệt → Đã duyệt → (gửi sản xuất) Đang thực hiện → Hoàn thành; Chờ duyệt có thể Trả lại hoặc Từ chối
(thành Đã hủy). Người duyệt là **Trưởng bộ phận thương hiệu** chọn trong danh sách người có quyền `sales_order.approve`, mặc định
trưởng phòng của người lập nếu người đó có quyền (khuôn phiếu kho). **Hạn mức:** người duyệt có dòng `SalesApprovalLimit` thì
không duyệt được đơn lớn hơn hạn mức; không có dòng là không giới hạn (chốt 07/12/2026). Kiểm cả lúc trình và lúc duyệt.

**Mã đơn** theo sổ đặt hàng: `<chữ của công ty đặt hàng>TP` + ddmmyy ngày đặt + 2 số (`ATP20012605`, `order_code.py`);
đơn sản xuất sinh ra dùng lại đúng mã này. Đơn nháp đổi công ty đặt hàng / ngày đặt thì cấp lại mã. Công ty đặt hàng
(`company_id`, mặc định công ty của người lập) là nơi nhận hóa đơn chi phí sản xuất.

**Một đơn nhiều dòng hàng** (10/12/2026): mỗi dòng là một mã HH mang đủ trường của sổ đặt hàng KD — mã yêu cầu dòng, tên
pháp lý (theo mã), dòng công thức, màu BTP ruột, NCC thành phẩm đề xuất (quyết chuyên viên SX phụ trách), lấy mẫu, yêu cầu
khác, NVL khách mang qua, VTBB phát sinh, dự kiến ngày thu tiền / ra hết hàng, SL tồn, ngày ra hết tồn — và các lần sản xuất
(`SalesOrderLineBatch`). *Ngày sẵn kho NCC* là `production_due` của đơn; *Số ngày SX* = ngày sẵn kho NCC − ngày yêu cầu, tính
khi đọc. **Đơn gấp** (`is_urgent`) tick tay được; máy tự BẬT khi số ngày SX ít hơn số ngày quy định theo Phân loại của một mã
trên đơn, không tự tắt. *Nội dung bổ sung theo yêu cầu của SX* và các lần sản xuất do phía sản xuất ghi theo từng dòng
(`set_line_production_note`, `set_line_batches`). **Mã hàng phải có sẵn và đang dùng**: mã mới đi qua Phiếu khai mã, được
duyệt rồi mới đặt được.

**Tiền tính ở máy chủ**, không tin số trình duyệt gửi: thành tiền dòng = SL × đơn giá − chiết khấu + thuế (làm tròn 2 số lẻ);
giá trị NT = Σ dòng; giá trị VND = NT × tỷ giá. Hạn thanh toán = ngày đặt + số ngày được nợ.

**Gửi yêu cầu sản xuất** (MISA *Gửi yêu cầu sản xuất*): đơn đã duyệt và có hạn sản xuất → sinh đơn sản xuất, tình trạng xác
nhận = Chưa xác nhận. **Thu hồi** chỉ khi còn Chưa xác nhận. Tình trạng sản xuất và số đã sản xuất / đã nhập kho do phía sản xuất
cập nhật ngược (`apply_production_progress`).
"""
from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.decision_codes import DecisionAction
from app.core.production_codes import (CustomerGroup, ProductionRequestStatus as PR, ProductionStatus,
                                       SalesOrderStatus as S, label_of)
from app.modules.decision_log.service import record_decision

from . import stock_choice
from .model import SalesApprovalLimit, SalesOrder, SalesOrderLine, SalesOrderLineBatch

ENTITY = "sales_order"
EDITABLE = (S.DRAFT, S.RETURNED)
_CENT = Decimal("0.01")


def _q2(x: Decimal) -> Decimal:
    return Decimal(x).quantize(_CENT, rounding=ROUND_HALF_UP)


# ── Người lập, người duyệt, hạn mức ────────────────────────────────────────────

def approver_options(db: Session) -> list[dict]:
    """Người chọn được làm người duyệt đơn: giữ quyền `sales_order.approve` (Phòng ban / Công ty / Tất cả), kèm hạn mức."""
    from app.modules.approval import permission_approvers

    users = permission_approvers.holders(db, ENTITY)
    user_of: dict[int, object] = {}
    for u in users:
        user_of.setdefault(u.employee_id, u)
    limits = {r.user_id: float(r.max_amount) for r in db.query(SalesApprovalLimit)}
    out = []
    for row in permission_approvers.holder_profiles(db, ENTITY):
        u = user_of.get(row["employee_id"])
        if u is not None:
            out.append({**row, "user_id": u.id, "max_amount": limits.get(u.id)})
    return out


def is_holder(db: Session, user_id: int) -> bool:
    from app.modules.approval import permission_approvers

    return bool(user_id) and int(user_id) in {u.id for u in permission_approvers.holders(db, ENTITY)}


def limit_of(db: Session, user_id: int) -> Decimal | None:
    row = db.query(SalesApprovalLimit).filter(SalesApprovalLimit.user_id == user_id).first()
    return Decimal(row.max_amount) if row else None


def _check_limit(db: Session, so: SalesOrder, user_id: int, who: str) -> None:
    cap = limit_of(db, user_id)
    if cap is not None and Decimal(so.amount or 0) > cap:
        raise HTTPException(422, f"Giá trị đơn {Decimal(so.amount):,.0f} vượt hạn mức duyệt {cap:,.0f} của {who}; "
                                 "chọn người duyệt có hạn mức cao hơn")


def check_approver(db: Session, so: SalesOrder) -> None:
    if not so.approver_user_id:
        raise HTTPException(422, "Chọn Trưởng bộ phận duyệt đơn trước khi trình")
    if not is_holder(db, so.approver_user_id):
        raise HTTPException(422, "Người duyệt đã chọn không có quyền duyệt đơn hàng, chọn lại")
    _check_limit(db, so, so.approver_user_id, "người duyệt đã chọn")


def _apply_requester(db: Session, so: SalesOrder, user, company_id: int, approver_user_id: int) -> None:
    from app.modules.stock_doc import approver_picker as picker

    me = picker.requester_snapshot(db, user)
    so.requester, so.requester_employee_id = me.name[:255], me.employee_id
    so.department_id, so.department_name = me.department_id, me.department_name[:255]
    so.company_id = int(company_id or me.company_id or 0)
    default_approver = picker.user_of_employee(db, me.head_of_dept_id)
    if not approver_user_id and is_holder(db, default_approver):
        approver_user_id = default_approver
    so.approver_user_id = int(approver_user_id or 0)


# ── Lập, sửa ──────────────────────────────────────────────────────────────────

def _customer(db: Session, customer_id: int):
    from app.modules.customer.model import Customer

    cust = db.get(Customer, int(customer_id or 0)) if customer_id else None
    if cust is None or cust.is_deleted or not cust.is_active:
        raise HTTPException(422, "Khách hàng không có trong danh mục hoặc đã ngừng dùng")
    return cust


def _apply_customer(db: Session, so: SalesOrder, customer_id: int, contact_id: int | None) -> None:
    from app.modules.customer.model import CustomerContact

    cust = _customer(db, customer_id)
    so.customer_id, so.customer_code, so.customer_name = cust.id, cust.code, cust.name
    if contact_id is not None:
        contact = db.get(CustomerContact, contact_id) if contact_id else None
        if contact_id and (contact is None or contact.customer_id != cust.id):
            raise HTTPException(422, "Người liên hệ không thuộc khách hàng đã chọn")
        so.contact_id, so.contact_name = (contact.id, contact.name) if contact else (0, "")


def _fill_customer_defaults(db: Session, so: SalesOrder, data) -> None:
    """Chọn khách mà để trống thì điền như MISA: liên hệ chính, người nhận / điện thoại / địa chỉ giao mặc định, số ngày được nợ."""
    from app.modules.customer.service import defaults_for_order

    d = defaults_for_order(db, _customer(db, so.customer_id))
    if not so.contact_id and d["contact_id"]:
        so.contact_id, so.contact_name = d["contact_id"], d["contact_name"]
    for k in ("receiver_name", "receiver_phone", "delivery_address"):
        if not getattr(so, k):
            setattr(so, k, d[k])
    if not so.payment_days and "payment_days" not in data.model_fields_set:
        so.payment_days = d["payment_days"]


def _check_company(db: Session, company_id: int) -> None:
    from app.modules.stock_doc import approver_picker as picker

    picker.check_company(db, company_id, "Công ty đặt hàng")


_LINE_KD = ("line_code", "formula_line", "btp_color", "sample_note", "other_requirements", "customer_materials",
            "extra_packaging", "expected_collect_date", "sellout_date", "stock_qty", "stock_sellout_date")


def _suppliers_of(db: Session, ids: set[int]) -> dict:
    from app.modules.supplier.model import Supplier

    ids = {i for i in ids if i}
    found = {s.id: s for s in db.query(Supplier).filter(Supplier.id.in_(ids))} if ids else {}
    bad = sorted(i for i in ids if i not in found or not found[i].is_active)
    if bad:
        raise HTTPException(422, "NCC thành phẩm đề xuất không có trong danh mục hoặc đã ngừng dùng")
    return found


def _replace_lines(db: Session, so: SalesOrder, lines, user_id: int) -> None:
    """Thay bộ dòng hàng THEO id: dòng có id thì sửa tại chỗ (giữ các lần sản xuất đã ghi), dòng không id thêm mới, dòng cũ
    không còn trong danh sách thì xóa kèm các lần sản xuất của nó."""
    from app.modules.product.model import Product

    codes = {ln.product_code for ln in lines}
    products = {p.code: p for p in db.query(Product).filter(Product.code.in_(codes))} if codes else {}
    missing = sorted(codes - set(products))
    if missing:
        raise HTTPException(422, "Mã hàng không có trong danh mục: " + ", ".join(missing[:10]))
    #  Mã hàng phải đã được duyệt và còn dùng: mã mới do kinh doanh lập phiếu khai mã ở màn Phiếu khai mã, QLSX duyệt xong mới
    #  có mã để đặt (đơn hàng không tạo mã, chốt 10/12/2026). Mã tạm ngưng / ngưng sử dụng thì `is_active` = False.
    stopped = sorted(c for c, p in products.items() if not p.is_active)
    if stopped:
        raise HTTPException(422, "Mã hàng chưa được duyệt hoặc đã ngưng dùng: " + ", ".join(stopped[:10]))
    suppliers = _suppliers_of(db, {ln.proposed_supplier_id for ln in lines})
    existing = {x.id: x for x in lines_of(db, so.id)}
    unknown = sorted(ln.id for ln in lines if ln.id and ln.id not in existing)
    if unknown:
        raise HTTPException(422, f"Dòng hàng #{unknown[0]} không thuộc đơn này")
    keep = {ln.id for ln in lines if ln.id}
    gone = [i for i in existing if i not in keep]
    if gone:
        db.query(SalesOrderLineBatch).filter(SalesOrderLineBatch.line_id.in_(gone)).delete(synchronize_session=False)
        db.query(SalesOrderLine).filter(SalesOrderLine.id.in_(gone)).delete(synchronize_session=False)
    for i, ln in enumerate(lines, start=1):
        p = products[ln.product_code]
        sup = suppliers.get(ln.proposed_supplier_id)
        gross = Decimal(ln.qty) * Decimal(ln.unit_price)
        disc = _q2(gross * Decimal(ln.discount_pct) / 100)
        vat = _q2((gross - disc) * Decimal(ln.vat_pct) / 100)
        row = existing.get(ln.id) if ln.id else None
        if row is None:
            row = SalesOrderLine(order_id=so.id, created_by=user_id)
            db.add(row)
        row.line_no, row.product_code, row.product_name = i, p.code, p.name or ""
        row.description, row.spec, row.unit = ln.description, ln.spec, ln.unit or p.unit or ""
        row.warehouse_code, row.qty, row.unit_price = ln.warehouse_code.strip(), ln.qty, ln.unit_price
        row.discount_pct, row.discount_amount, row.vat_pct, row.vat_amount = ln.discount_pct, disc, ln.vat_pct, vat
        row.amount, row.updated_by = _q2(gross - disc + vat), user_id
        for k in _LINE_KD:
            value = getattr(ln, k)
            setattr(row, k, value.strip() if isinstance(value, str) else value)
        row.stock_choice, row.stock_use_qty = stock_choice.normalize(ln, p.code, ln.qty)
        #  Tên pháp lý đi theo mã hàng — sổ KD ghi "chọn mã, tên có công thức, không cần nhập".
        row.legal_name = (p.legal_name or "").strip()[:255]
        #  NCC đề xuất quyết chuyên viên sản xuất phụ trách dòng (sơ đồ SX & MTCV).
        row.proposed_supplier_id = sup.id if sup else 0
        row.proposed_supplier_name = (sup.code or sup.name) if sup else ""
        row.coordinator_employee_id = int(sup.coordinator_employee_id or 0) if sup else 0
    db.flush()


def recompute_totals(db: Session, so: SalesOrder) -> None:
    lines = lines_of(db, so.id)
    so.amount_fc = _q2(sum((Decimal(x.amount) for x in lines), Decimal(0)))
    so.discount_amount = _q2(sum((Decimal(x.discount_amount) for x in lines), Decimal(0)))
    so.vat_amount = _q2(sum((Decimal(x.vat_amount) for x in lines), Decimal(0)))
    so.amount = _q2(Decimal(so.amount_fc) * Decimal(so.exchange_rate or 1))
    if not so.settlement_amount:
        so.settlement_amount = so.amount
    so.payment_due = so.order_date + timedelta(days=int(so.payment_days or 0)) if so.order_date else None


_SCALARS = ("order_date", "order_type", "description", "agent_customer_id", "parent_order_id", "product_category",
            "customer_po", "external_ref", "currency", "exchange_rate", "payment_term", "payment_days", "delivery_due",
            "production_due", "receiver_name", "receiver_phone", "delivery_address", "is_urgent")
#  Ô ngày được xóa trắng (gửi `null` là xóa, không phải "không đổi").
_NULLABLE = ("delivery_due", "production_due")


# ── NCC đề xuất ───────────────────────────────────────────────────────────────

def supplier_options(db: Session) -> list[dict]:
    """NCC chọn được làm *NCC thành phẩm đề xuất*: NCC hàng hóa đang dùng; NCC đã từng nhận lệnh gia công xếp lên đầu."""
    from app.modules.outsource_order.model import OutsourceOrder
    from app.modules.supplier.model import Supplier

    used = {sid for (sid,) in db.query(OutsourceOrder.supplier_id).distinct() if sid}
    rows = (db.query(Supplier.id, Supplier.code, Supplier.name)
            .filter(Supplier.is_active.is_(True), Supplier.supplier_type == "goods").all())
    out = [{"id": r.id, "code": r.code, "name": r.name, "outsourced": r.id in used} for r in rows]
    return sorted(out, key=lambda r: (not r["outsourced"], r["code"]))


def carrier_options(db: Session) -> list[dict]:
    """Đơn vị vận chuyển chọn được cho một lần nhận hàng: NCC loại vận chuyển đang dùng (cùng danh mục Đơn mua hàng dùng)."""
    from app.modules.supplier.model import Supplier

    rows = (db.query(Supplier.code, Supplier.name)
            .filter(Supplier.is_active.is_(True), Supplier.supplier_type == "transport").order_by(Supplier.code).all())
    return [{"code": r.code, "name": r.name} for r in rows]


def create(db: Session, data, user) -> SalesOrder:
    from .order_code import generate_order_code

    so = SalesOrder(**{k: getattr(data, k) for k in _SCALARS}, status=int(S.DRAFT), created_by=user.id, updated_by=user.id)
    so.currency = (so.currency or "VND").upper()
    so.owner_user_id = int(data.owner_user_id or user.id)
    _apply_customer(db, so, data.customer_id, data.contact_id)
    _fill_customer_defaults(db, so, data)
    _apply_requester(db, so, user, data.company_id, data.approver_user_id)
    if so.company_id:
        _check_company(db, so.company_id)
    so.code = generate_order_code(db, so.company_id, so.order_date)
    db.add(so)
    db.flush()
    _replace_lines(db, so, data.lines, user.id)
    _avoid_line_code_clash(db, so)
    recompute_totals(db, so)
    _apply_auto_urgent(db, so)
    db.flush()
    return so


def _avoid_line_code_clash(db: Session, so: SalesOrder) -> None:
    """Đơn gộp giữ mã YC từng dòng (ATP09042601…): mã đơn trùng mã YC của một dòng thì cấp mã kế tiếp."""
    from .order_code import generate_order_code

    if so.code and any(x.line_code == so.code for x in lines_of(db, so.id)):
        so.code = generate_order_code(db, so.company_id, so.order_date)


def ensure_editable(so: SalesOrder) -> None:
    if so.status not in EDITABLE:
        raise HTTPException(400, "Chỉ sửa được đơn nháp hoặc bị trả lại; đơn đã duyệt khóa dòng hàng")


def update(db: Session, so: SalesOrder, data, user) -> None:
    ensure_editable(so)
    fields = data.model_fields_set
    for k in _SCALARS:
        if k in fields and (getattr(data, k) is not None or k in _NULLABLE):
            setattr(so, k, getattr(data, k))
    so.currency = (so.currency or "VND").upper()
    if "customer_id" in fields and data.customer_id:
        _apply_customer(db, so, data.customer_id, data.contact_id if "contact_id" in fields else 0)
    elif "contact_id" in fields and data.contact_id is not None:
        _apply_customer(db, so, so.customer_id, data.contact_id)
    if "company_id" in fields and data.company_id is not None:
        so.company_id = data.company_id
        if so.company_id:
            _check_company(db, so.company_id)
    if "owner_user_id" in fields and data.owner_user_id:
        so.owner_user_id = data.owner_user_id
    if "approver_user_id" in fields and data.approver_user_id is not None:
        so.approver_user_id = data.approver_user_id
    if "lines" in fields and data.lines is not None:
        _replace_lines(db, so, data.lines, user.id)
    _refresh_code(db, so)
    so.updated_by = user.id
    recompute_totals(db, so)
    _apply_auto_urgent(db, so)
    db.flush()


def _refresh_code(db: Session, so: SalesOrder) -> None:
    """Mã mang chữ công ty đặt hàng + ngày đặt: đơn còn sửa được mà đổi công ty hay ngày đặt thì cấp mã mới."""
    from .order_code import code_matches, generate_order_code

    if not code_matches(db, so.code or "", so.company_id, so.order_date):
        so.code = generate_order_code(db, so.company_id, so.order_date)
    _avoid_line_code_clash(db, so)


def set_line_production_note(db: Session, so: SalesOrder, line_id: int, note: str, user) -> SalesOrderLine:
    """Phía sản xuất ghi nội dung cần kinh doanh bổ sung cho một dòng — mọi trạng thái trừ đơn đã hủy."""
    if so.status == S.CANCELLED:
        raise HTTPException(400, "Đơn đã hủy")
    line = _line_of(db, so, line_id)
    line.production_note, line.updated_by = (note or "").strip()[:1000], user.id
    return line


def _line_of(db: Session, so: SalesOrder, line_id: int) -> SalesOrderLine:
    line = (db.query(SalesOrderLine).filter(SalesOrderLine.id == line_id, SalesOrderLine.order_id == so.id).first()
            if line_id else None)
    if line is None:
        raise HTTPException(404, "Không thấy dòng hàng trên đơn này")
    return line


_BATCH_WRITE = ("ready_date", "ready_qty", "received_date", "received_qty", "warehouse_code", "carrier_code",
                "carrier_name", "ship_qty", "ship_unit", "shipping_unit_price", "shipping_amount", "other_cost",
                "invoice_no", "invoice_date", "committed_date", "std_days", "note")


def set_line_batches(db: Session, so: SalesOrder, line_id: int, batches, user) -> None:
    """Ghi bộ các lần sản xuất / nhận hàng của một dòng THEO id: lần có id thì sửa tại chỗ (giữ phiếu giao đã đính kèm), lần
    không id thêm mới, lần cũ không còn trong danh sách thì xóa. Đánh lại số lần 1, 2, 3… theo thứ tự gửi. Tổng SL đã nhận
    không vượt tổng SL đã sẵn kho; đơn đã hủy thì không ghi."""
    if so.status == S.CANCELLED:
        raise HTTPException(400, "Đơn đã hủy")
    line = _line_of(db, so, line_id)
    ready = sum((Decimal(b.ready_qty) for b in batches), Decimal(0))
    received = sum((Decimal(b.received_qty) for b in batches), Decimal(0))
    if received > ready:
        raise HTTPException(422, "Tổng SL đã nhận lớn hơn tổng SL đã sẵn kho NCC")
    existing = {b.id: b for b in db.query(SalesOrderLineBatch).filter(SalesOrderLineBatch.line_id == line.id)}
    unknown = sorted(b.id for b in batches if b.id and b.id not in existing)
    if unknown:
        raise HTTPException(422, f"Lần sản xuất #{unknown[0]} không thuộc dòng hàng này")
    keep = {b.id for b in batches if b.id}
    gone = [i for i in existing if i not in keep]
    if gone:
        db.query(SalesOrderLineBatch).filter(SalesOrderLineBatch.id.in_(gone)).delete(synchronize_session=False)
    for i, b in enumerate(batches, start=1):
        row = existing.get(b.id) if b.id else None
        if row is None:
            row = SalesOrderLineBatch(order_id=so.id, line_id=line.id, created_by=user.id)
            db.add(row)
        row.batch_no, row.updated_by, row.updated_at = i, user.id, datetime.now()
        for k in _BATCH_WRITE:
            value = getattr(b, k)
            setattr(row, k, value.strip() if isinstance(value, str) else value)
    line.updated_by = user.id
    db.flush()


# ── Duyệt ─────────────────────────────────────────────────────────────────────

def submit(db: Session, so: SalesOrder, user) -> None:
    ensure_editable(so)
    if not so.company_id:
        raise HTTPException(422, "Chọn Công ty đặt hàng trước khi trình")
    lines = lines_of(db, so.id)
    if not lines:
        raise HTTPException(400, "Đơn chưa có dòng hàng hóa")
    stock_choice.ensure_decided(db, so, lines)
    recompute_totals(db, so)
    check_approver(db, so)
    record_decision(db, user.id, ENTITY, so.id, DecisionAction.SUBMIT, doc_code=so.code, evidence=[
        ("Khách hàng", so.customer_name), ("Giá trị đơn", f"{Decimal(so.amount):,.0f} VND"),
        ("Người duyệt đã chọn", _user_name(db, so.approver_user_id))])
    so.status, so.return_note, so.updated_by = int(S.PENDING), "", user.id


def _user_name(db: Session, user_id: int) -> str:
    from app.core.audit import resolve_actor

    return resolve_actor(db, user_id) if user_id else ""


def can_approve(db: Session, so: SalesOrder, user) -> bool:
    """Người duyệt được chọn (kể cả tự chọn mình khi có quyền), hoặc người có quyền duyệt mà phạm vi phủ đơn; người lập đã chọn
    người khác thì không duyệt thay."""
    from app.core.auth import get_perm_profile, user_has_permission
    from app.core.scoping import get_scoped

    if not user_has_permission(db, user, ENTITY, "approve"):
        return False
    if user.id == so.approver_user_id:
        return True
    if user.id == so.created_by:
        return False
    return get_scoped(db, SalesOrder, ENTITY, so.id, user, get_perm_profile(db, user), "approve") is not None


def _ensure_pending_and_approver(db: Session, so: SalesOrder, user) -> None:
    if so.status != S.PENDING:
        raise HTTPException(400, "Đơn không ở trạng thái chờ duyệt")
    if not can_approve(db, so, user):
        raise HTTPException(403, "Bạn không phải người duyệt đơn hàng này")


def approve(db: Session, so: SalesOrder, user) -> None:
    _ensure_pending_and_approver(db, so, user)
    _check_limit(db, so, user.id, "bạn")
    so.status, so.approved_by, so.approved_at, so.updated_by = int(S.APPROVED), user.id, datetime.now(), user.id
    record_decision(db, user.id, ENTITY, so.id, DecisionAction.APPROVE, doc_code=so.code,
                    evidence=[("Giá trị đơn", f"{Decimal(so.amount):,.0f} VND")])


def return_to_requester(db: Session, so: SalesOrder, user, reason: str) -> None:
    _ensure_pending_and_approver(db, so, user)
    so.status, so.return_note, so.updated_by = int(S.RETURNED), reason[:500], user.id
    record_decision(db, user.id, ENTITY, so.id, DecisionAction.RETURN, doc_code=so.code, reason=reason)


def reject(db: Session, so: SalesOrder, user, reason: str) -> None:
    _ensure_pending_and_approver(db, so, user)
    so.status, so.cancel_reason, so.updated_by = int(S.CANCELLED), reason[:500], user.id
    record_decision(db, user.id, ENTITY, so.id, DecisionAction.REJECT, doc_code=so.code, reason=reason)


def cancel(db: Session, so: SalesOrder, user, reason: str) -> None:
    if so.status in (S.CANCELLED, S.COMPLETED):
        raise HTTPException(400, "Đơn đã hủy hoặc đã hoàn thành")
    if so.production_request_status in (PR.UNCONFIRMED, PR.CONFIRMED):
        raise HTTPException(400, "Đơn đã gửi sản xuất: thu hồi yêu cầu (khi chưa xác nhận) hoặc nhờ Điều phối hủy đơn sản xuất trước")
    stock_choice.release(db, so, user, reason)
    so.status, so.cancel_reason, so.updated_by = int(S.CANCELLED), reason[:500], user.id
    record_decision(db, user.id, ENTITY, so.id, DecisionAction.CANCEL, doc_code=so.code, reason=reason)


# ── Gửi / thu hồi yêu cầu sản xuất ─────────────────────────────────────────────

def request_production(db: Session, so: SalesOrder, user) -> None:
    """Gửi đơn đi: phần dùng tồn kho sang Điều phối sản xuất duyệt, phần còn lại thành đơn sản xuất (`stock_choice.send`)."""
    if so.status not in (S.APPROVED, S.IN_PROGRESS):
        raise HTTPException(400, f"Đơn {so.code} chưa được duyệt, chưa gửi yêu cầu sản xuất được")
    if so.production_request_status not in (PR.NOT_SENT, PR.REJECTED):
        raise HTTPException(400, f"Đơn {so.code} đã gửi yêu cầu sản xuất")
    stock_choice.send(db, so, lines_of(db, so.id), user)


def withdraw_production(db: Session, so: SalesOrder, user) -> None:
    """Thu hồi yêu cầu sản xuất khi phía sản xuất chưa xác nhận; phương án dùng tồn kho chưa xuất cũng được bỏ theo."""
    from app.modules.production_order import service as po_service

    if so.production_request_status != PR.UNCONFIRMED:
        raise HTTPException(409, "Chỉ thu hồi được khi phía sản xuất chưa xác nhận; đã xác nhận thì phải hủy đơn sản xuất")
    stock_choice.release(db, so, user, "Kinh doanh thu hồi yêu cầu")
    po_service.remove_unconfirmed(db, so.production_order_id, user)
    so.production_request_status, so.production_order_id, so.updated_by = int(PR.NOT_SENT), 0, user.id


def apply_production_progress(db: Session, so_id: int, *, request_status: int | None = None,
                              production_status: int | None = None, reject_reason: str | None = None,
                              line_progress: dict[int, tuple[Decimal, Decimal]] | None = None) -> None:
    """Phía sản xuất cập nhật ngược lên đơn CRM: tình trạng xác nhận / sản xuất, lý do từ chối, SL đã SX và đã nhập kho theo
    dòng (`{sales_order_line_id: (qty_produced, qty_stocked)}`)."""
    so = db.get(SalesOrder, so_id) if so_id else None
    if so is None:
        return
    if request_status is not None:
        so.production_request_status = int(request_status)
        if request_status == PR.CONFIRMED and so.status == S.APPROVED:
            so.status = int(S.IN_PROGRESS)
        if request_status in (PR.REJECTED, PR.CANCELLED) and so.status == S.IN_PROGRESS:
            so.status = int(S.APPROVED)
    if production_status is not None:
        so.production_status = int(production_status)
        if (production_status == ProductionStatus.DONE and so.status == S.IN_PROGRESS
                and not stock_choice.has_open_plan(db, so.id)):
            so.status = int(S.COMPLETED)
    if reject_reason is not None:
        so.production_reject_reason = reject_reason[:500]
    for line_id, (produced, stocked) in (line_progress or {}).items():
        ln = db.get(SalesOrderLine, line_id)
        if ln is not None and ln.order_id == so.id:
            ln.qty_produced, ln.qty_stocked = produced, stocked


# ── Đọc ───────────────────────────────────────────────────────────────────────

def lines_of(db: Session, order_id: int) -> list[SalesOrderLine]:
    return db.query(SalesOrderLine).filter(SalesOrderLine.order_id == order_id).order_by(SalesOrderLine.line_no).all()


def _company_names(db: Session, ids: set[int]) -> dict[int, str]:
    from app.modules.company.model import Company

    ids = {i for i in ids if i}
    return {r.id: r.name for r in db.query(Company.id, Company.name).filter(Company.id.in_(ids))} if ids else {}


_LINE_FIELDS = ("id", "line_no", "product_code", "product_name", "description", "spec", "unit", "warehouse_code", "qty",
                "unit_price", "discount_pct", "discount_amount", "vat_pct", "vat_amount", "amount", "qty_produced",
                "qty_stocked", "qty_delivered", "line_code", "legal_name", "formula_line", "btp_color",
                "proposed_supplier_id", "proposed_supplier_name", "coordinator_employee_id", "sample_note",
                "other_requirements", "customer_materials", "extra_packaging", "production_note", "expected_collect_date",
                "sellout_date", "stock_qty", "stock_sellout_date", "stock_choice", "stock_use_qty")
_BATCH_FIELDS = ("id", "batch_no", "ready_date", "ready_qty", "received_date", "received_qty", "note", "committed_date",
                 "std_days", "updated_at")
#  Phần nhận hàng chỉ phía sản xuất thấy (vận chuyển, chi phí, hóa đơn, kho): bỏ khỏi bản trả cho người không có
#  `production_order.read` — kinh doanh chỉ xem tiến độ (chốt 11/12/2026).
_BATCH_PRODUCTION_FIELDS = ("warehouse_code", "carrier_code", "carrier_name", "ship_qty", "ship_unit",
                            "shipping_unit_price", "shipping_amount", "other_cost", "invoice_no", "invoice_date")
_MONEY = ("amount_fc", "amount", "discount_amount", "vat_amount", "settlement_amount", "paid_amount", "exchange_rate")


def serialize(db: Session, orders: list[SalesOrder], user=None, with_lines: bool = False) -> list[dict]:
    from app.modules.catalog import lead_time

    companies = _company_names(db, {o.company_id for o in orders})
    heads = _department_heads(db, {o.department_id for o in orders})
    dispatch = _dispatch_statuses(db, {o.production_order_id for o in orders})
    std_map = lead_time.std_days_map(db) if orders else {}
    names: dict[int, str] = {}

    def name_of(uid: int) -> str:
        if uid and uid not in names:
            names[uid] = _user_name(db, uid)
        return names.get(uid, "") if uid else ""

    out = []
    for o in orders:
        row = {c.name: getattr(o, c.name) for c in SalesOrder.__table__.columns}
        for k in _MONEY:
            row[k] = float(row[k] or 0)
        row.update(status_label=label_of("sales_order_status", o.status),
                   order_type_label=label_of("sales_order_type", o.order_type),
                   payment_term_label=label_of("payment_term", o.payment_term),
                   production_request_status_label=label_of("production_request_status", o.production_request_status),
                   production_status_label=label_of("production_status", o.production_status),
                   company_name=companies.get(o.company_id, ""), owner_name=name_of(o.owner_user_id),
                   approver_name=name_of(o.approver_user_id), approved_by_name=name_of(o.approved_by),
                   created_by_name=name_of(o.created_by),
                   remaining_amount=float(Decimal(o.amount or 0) - Decimal(o.paid_amount or 0)),
                   department_head_name=heads.get(o.department_id, ""),
                   production_dispatch_status=dispatch.get(o.production_order_id, 0),
                   production_dispatch_status_label=(label_of("production_dispatch_status", dispatch[o.production_order_id])
                                                     if o.production_order_id in dispatch else ""))
        lines = lines_of(db, o.id)
        row.update(_production_timing(db, o, [x.product_code for x in lines], std_map))
        row["line_count"] = len(lines)
        row["total_qty"] = float(sum((Decimal(x.qty) for x in lines), Decimal(0)))
        if with_lines:
            row["lines"] = _serialize_lines(db, lines, _sees_production_detail(db, user))
            row["stock_plan"] = _stock_plan_of(db, o.id)
        if user is not None:
            row["can_approve"] = o.status == S.PENDING and can_approve(db, o, user)
        out.append(row)
    return out


def _stock_plan_of(db: Session, order_id: int) -> dict | None:
    """Phương án dùng tồn kho của đơn, kèm từng lô sẽ lấy — kinh doanh xem ngay trên đơn, không cần khóa `stock_plan`."""
    from app.modules.finished_stock import plans

    plan = plans.of_order(db, order_id)
    return plans.serialize(db, [plan], with_lines=True)[0] if plan is not None else None


def _plain(value):
    return float(value) if isinstance(value, Decimal) else value


def _sees_production_detail(db: Session, user) -> bool:
    """Người xem thấy phần nhận hàng của phía sản xuất (vận chuyển, chi phí, hóa đơn) không — cần `production_order.read`.
    Gọi nội bộ không kèm người xem (xuất Excel, script) thì thấy đủ."""
    if user is None:
        return True
    from app.core.auth import user_has_permission

    return user_has_permission(db, user, "production_order", "read")


def _serialize_lines(db: Session, lines: list[SalesOrderLine], production_detail: bool = True) -> list[dict]:
    """Dòng hàng kèm tên chuyên viên SX phụ trách và các lần sản xuất (sẵn kho NCC / đã nhận). `production_detail` = False
    thì mỗi lần chỉ còn phần tiến độ, không có vận chuyển / chi phí / hóa đơn."""
    from app.modules.employee.model import Employee

    ids = [x.id for x in lines]
    batches: dict[int, list[SalesOrderLineBatch]] = {}
    if ids:
        for b in (db.query(SalesOrderLineBatch).filter(SalesOrderLineBatch.line_id.in_(ids))
                  .order_by(SalesOrderLineBatch.batch_no, SalesOrderLineBatch.id)):
            batches.setdefault(b.line_id, []).append(b)
    emp_ids = {x.coordinator_employee_id for x in lines if x.coordinator_employee_id}
    names = {e.id: e.full_name for e in db.query(Employee.id, Employee.full_name).filter(Employee.id.in_(emp_ids))} \
        if emp_ids else {}
    fields = _BATCH_FIELDS + (_BATCH_PRODUCTION_FIELDS if production_detail else ())
    recorder_ids = {b.updated_by for bs in batches.values() for b in bs if b.updated_by}
    recorders = {uid: _user_name(db, uid) for uid in recorder_ids}
    out = []
    for x in lines:
        row = {k: _plain(getattr(x, k)) for k in _LINE_FIELDS}
        row["coordinator_name"] = names.get(x.coordinator_employee_id, "")
        row["batches"] = [{**{k: _plain(getattr(b, k)) for k in fields},
                           "updated_by_name": recorders.get(b.updated_by, "")} for b in batches.get(x.id, [])]
        out.append(row)
    return out


def _dispatch_statuses(db: Session, po_ids: set[int]) -> dict[int, int]:
    """{id đơn sản xuất: trạng thái duyệt điều phối} — trang đơn CRM hiện nút *Gửi lại* khi sản xuất trả về chỉnh sửa."""
    from app.modules.production_order.model import ProductionOrder

    po_ids = {i for i in po_ids if i}
    if not po_ids:
        return {}
    return {i: int(st or 0) for i, st in db.query(ProductionOrder.id, ProductionOrder.dispatch_status)
            .filter(ProductionOrder.id.in_(po_ids), ProductionOrder.is_deleted.is_(False))}


def _department_heads(db: Session, dept_ids: set[int]) -> dict[int, str]:
    """{bộ phận: tên trưởng bộ phận} — trưởng bộ phận đọc theo danh mục phòng ban lúc xem."""
    from app.modules.department.model import Department
    from app.modules.employee.model import Employee

    dept_ids = {i for i in dept_ids if i}
    if not dept_ids:
        return {}
    rows = (db.query(Department.id, Employee.full_name).join(Employee, Employee.id == Department.manager_id)
            .filter(Department.id.in_(dept_ids)).all())
    return {r.id: r.full_name or "" for r in rows}


def standard_production_days(db: Session, product_code: str, std_map: dict[str, int] | None = None) -> int:
    """Số ngày quy định để có hàng của một mã: theo Phân loại của mã (danh mục Phân loại, mốc dài nhất; chưa khai 15 ngày)."""
    from app.modules.catalog import lead_time
    from app.modules.product.model import Product

    group = (db.query(Product.item_group).filter(Product.code == product_code).scalar() or "") if product_code else ""
    return lead_time.std_days_of(std_map if std_map is not None else lead_time.std_days_map(db), group)


def _production_timing(db: Session, so: SalesOrder, product_codes: list[str], std_map: dict[str, int] | None) -> dict:
    """Số ngày SX (ngày sẵn kho NCC trừ ngày yêu cầu), số ngày quy định DÀI NHẤT trong các mã của đơn, và `schedule_urgent`:
    ngày sẵn kho yêu cầu GẦN hơn mốc quy định của một mã bất kỳ. Chưa có mã hoặc chưa có ngày thì không gấp."""
    days = (so.production_due - so.order_date).days if so.production_due and so.order_date else None
    if std_map is None:
        from app.modules.catalog import lead_time

        std_map = lead_time.std_days_map(db)
    codes = [c for c in product_codes if c]
    std = max((standard_production_days(db, c, std_map) for c in codes), default=None)
    return {"production_days": days, "standard_production_days": std,
            "schedule_urgent": bool(days is not None and std is not None and days < std)}


def _apply_auto_urgent(db: Session, so: SalesOrder) -> None:
    """Tự BẬT cờ Đơn gấp khi ngày sẵn kho NCC gần hơn số ngày quy định của một mã trên đơn (như YCMH). Chỉ bật, không bao
    giờ tự tắt: cờ kinh doanh tick tay phải giữ; muốn bỏ gấp thì sửa ngày sẵn kho rồi bỏ tick."""
    if so.is_urgent:
        return
    timing = _production_timing(db, so, [x.product_code for x in lines_of(db, so.id)], None)
    if timing["schedule_urgent"]:
        so.is_urgent = True


def preview_lines(db: Session, order_ids: list[int]) -> dict[int, list[dict]]:
    """Khung *Hàng hóa* xem nhanh trên danh sách (ảnh B2)."""
    out: dict[int, list[dict]] = {i: [] for i in order_ids}
    if not order_ids:
        return out
    for x in (db.query(SalesOrderLine).filter(SalesOrderLine.order_id.in_(order_ids))
              .order_by(SalesOrderLine.order_id, SalesOrderLine.line_no)):
        out[x.order_id].append({"product_code": x.product_code, "product_name": x.product_name, "unit": x.unit,
                                "qty": float(x.qty), "unit_price": float(x.unit_price), "amount": float(x.amount),
                                "qty_delivered": float(x.qty_delivered or 0)})
    return out


def is_internal_customer(db: Session, so: SalesOrder) -> bool:
    from app.modules.customer.model import Customer

    cust = db.get(Customer, so.customer_id)
    return bool(cust and cust.customer_group == CustomerGroup.INTERNAL)

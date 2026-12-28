"""Công nợ: sinh ngầm khi nhận hàng (2 luồng goods/shipping) + tính lại trạng thái trả."""
import re
from datetime import datetime, timedelta

from sqlalchemy import case, func
from sqlalchemy.orm import Session

from app.core.status_codes import PAYABLE_STATUS

from .model import Payable

FILTERABLE = ["supplier_code", "po_code", "invoice_no", "source_type", "status"]

# Ba giá trị của `Payable.status` (B-05). Đặt tên ở đây vì NĂM chỗ ngoài phân hệ này so sánh
# với `paid` để loại nợ đã tất toán — cảnh báo, hai khối Trang chủ, thẻ tổng hợp công nợ và
# báo cáo mua hàng. Gõ thẳng chuỗi ở từng chỗ là lần sau đổi mã sẽ sót đúng một chỗ, mà chỗ
# sót đó im lặng trả ra số tiền sai chứ không nổ.
ST_UNPAID = "unpaid"
ST_PARTIAL = "partial"
ST_PAID = "paid"


def debt_days(payment_terms: str) -> int:
    """Suy ra số ngày công nợ từ hình thức thanh toán của NCC (vd 'Công nợ 30 ngày')."""
    m = re.search(r"(\d+)\s*ng[aà]y", payment_terms or "", re.IGNORECASE)
    return int(m.group(1)) if m else 0


PRODUCTION_REF_TYPE = "production_receipt"   # khoản công nợ gia công trỏ lần nhập (production/payable_service.REF_TYPE)


def invoice_date_map(db: Session, items: list[Payable]) -> dict[int, str]:
    """Ngày hóa đơn của NHIỀU khoản nợ, HAI lượt truy vấn. Khóa = id khoản nợ.

    Ngày hóa đơn không có cột trên `tab_payable`: phải dò dọc chuỗi chứng từ, đợt
    giao hàng trước rồi mới tới dòng hàng. Hỏi theo từng khoản nợ là mỗi dòng danh
    sách tới hai lượt vào cơ sở dữ liệu — đo trên 192 khoản nợ thật: 346 lượt và
    238 ms, gom lại còn 2 lượt.

    Đây là bản Python DUY NHẤT của luật dò ngày; `get_invoice_date` chỉ là lối vào
    cho một khoản. Vẫn còn bản SQL `invoice_date_expr()` dùng để lọc và sắp xếp —
    **sửa luật thì phải sửa CẢ HAI**, xem chú thích của hàm đó.
    """
    from app.modules.purchase_order.model import PODelivery, POItem

    rows = [p for p in items if p is not None]
    if not rows:
        return {}
    result: dict[int, str] = {}
    #  Chỉ khoản nợ sinh từ một đợt giao mới có đường dò; khoản khác rơi thẳng xuống
    #  nhánh lùi ở dưới.
    ref_ids = {p.ref_id for p in rows if p.ref_type == "delivery" and p.ref_id}
    deliveries: dict[int, tuple[str, int]] = {}
    if ref_ids:
        deliveries = {
            did: ((inv or "").strip(), int(item_id or 0))
            for did, inv, item_id in db.query(PODelivery.id, PODelivery.invoice_date,
                                              PODelivery.po_item_id)
            .filter(PODelivery.id.in_(ref_ids)).all()
        }
    #  Chỉ hỏi dòng hàng của những đợt giao KHÔNG tự khai ngày — đợt đã khai thì
    #  không đi tiếp, y như bản dò từng khoản.
    item_ids = {iid for inv, iid in deliveries.values() if not inv and iid}
    item_dates: dict[int, str] = {}
    if item_ids:
        item_dates = {
            iid: (inv or "").strip()
            for iid, inv in db.query(POItem.id, POItem.invoice_date)
            .filter(POItem.id.in_(item_ids)).all()
        }
    #  Công nợ gia công (plan Sản xuất điều 25): ngày hóa đơn là ô ghi ở lần nhập sinh ra khoản; chưa ghi thì rỗng, KHÔNG lùi về
    #  ngày nhập (rà của Agent 4, Agent 2). Một câu cho cả trang.
    prod_ids = {p.ref_id for p in rows if p.ref_type == PRODUCTION_REF_TYPE and p.ref_id}
    prod_dates: dict[int, str] = {}
    if prod_ids:
        from app.modules.production.model import ProductionReceipt

        prod_dates = {rid: (d.isoformat() if d else "") for rid, d in db.query(
            ProductionReceipt.id, ProductionReceipt.invoice_date).filter(ProductionReceipt.id.in_(prod_ids))}
    for p in rows:
        found = ""
        if p.ref_type == PRODUCTION_REF_TYPE:
            result[p.id] = prod_dates.get(p.ref_id, "")
            continue
        if p.ref_type == "delivery" and p.ref_id and p.ref_id in deliveries:
            inv, item_id = deliveries[p.ref_id]
            found = inv or (item_dates.get(item_id, "") if item_id else "")
        if not found and (p.invoice_no or "").strip() and (p.incur_date or "").strip():
            found = p.incur_date
        result[p.id] = found
    return result


def get_invoice_date(db: Session, p: Payable) -> str:
    """Ngày hóa đơn của MỘT khoản nợ.

    ⚠️ **Cho một khoản thôi.** Cần cả một trang thì gọi `invoice_date_map` — đặt hàm
    này vào vòng lặp là mỗi dòng danh sách tới hai lượt vào cơ sở dữ liệu.
    """
    return invoice_date_map(db, [p]).get(getattr(p, "id", 0), "") if p else ""


def join_invoice_date(q):
    """Gắn sẵn hai outer-join mà `invoice_date_expr()` cần vào một query trên Payable.

    Cả hai đều 1-1 (`ref_id` trỏ đúng một đợt giao, `po_item_id` trỏ đúng một dòng) nên
    KHÔNG nhân dòng — gọi trước `count`/`sum`/`group_by` vẫn ra đúng số.
    """
    from app.modules.production.model import ProductionReceipt
    from app.modules.purchase_order.model import PODelivery, POItem

    return (q.outerjoin(PODelivery,
                        (Payable.ref_type == "delivery") & (Payable.ref_id == PODelivery.id))
             .outerjoin(POItem, POItem.id == PODelivery.po_item_id)
             .outerjoin(ProductionReceipt,
                        (Payable.ref_type == PRODUCTION_REF_TYPE) & (Payable.ref_id == ProductionReceipt.id)))


def invoice_date_expr():
    """Bản SQL của `invoice_date_map` — dùng để LỌC/SẮP ngay trong câu truy vấn.

    Ngày hóa đơn không có cột trên `tab_payable`, phải dò dọc chuỗi chứng từ, nên tồn tại
    hai bản: bản Python dựng dữ liệu (`invoice_date_map`) và bản SQL này. **Sửa luật thì
    phải sửa CẢ HAI** — lệch nhau là màn hình hiện một ngày còn bộ lọc hiểu một ngày khác,
    đúng kiểu lỗi bao-CR-305 vừa phải vá. Phải `join_invoice_date(q)` trước khi dùng.
    """
    from sqlalchemy import String, cast

    from app.modules.production.model import ProductionReceipt
    from app.modules.purchase_order.model import PODelivery, POItem

    goods = func.coalesce(
        func.nullif(PODelivery.invoice_date, ""),
        func.nullif(POItem.invoice_date, ""),
        case((Payable.invoice_no != "", func.nullif(Payable.incur_date, "")), else_=None),
    )
    #  Công nợ gia công: ngày hóa đơn ghi ở lần nhập, không lùi về ngày nhập (cùng luật `invoice_date_map`).
    return case((Payable.ref_type == PRODUCTION_REF_TYPE, cast(ProductionReceipt.invoice_date, String(10))), else_=goods)


def misa_code_by_po(db: Session, items: list[Payable]) -> dict[int, str]:
    """Ticket #18 — map po_id -> mã MISA của ĐMH, gom một truy vấn cho cả trang (tránh N+1).

    Payable không lưu misa_code (nhập/sửa trên ĐMH sau khi nợ đã sinh) nên phải join lúc đọc.
    """
    from app.modules.purchase_order.model import PurchaseOrder

    po_ids = {p.po_id for p in items if p.po_id}
    if not po_ids:
        return {}
    rows = db.query(PurchaseOrder.id, PurchaseOrder.misa_code).filter(
        PurchaseOrder.id.in_(po_ids)).all()
    return {pid: (code or "") for pid, code in rows}


def calc_due(incur_date: str, days: int) -> str:
    if not incur_date:
        incur_date = datetime.now().strftime("%Y-%m-%d")
    try:
        d = datetime.strptime(incur_date, "%Y-%m-%d")
    except ValueError:
        return incur_date
    return (d + timedelta(days=days or 0)).strftime("%Y-%m-%d")


def recalc_status(p: Payable):
    """Tính lại trạng thái + số còn lại từ hai con số tiền. Gọi sau MỖI lần phân bổ thanh toán.

    Trạng thái ở đây là HÀM của (paid, total), không phải máy trạng thái: sửa `total` của một
    khoản đã tất toán là nó tự lùi về `partial`. Vì vậy `paid` không phải trạng thái kết.
    """
    paid = float(p.paid_amount or 0)
    total = float(p.total or 0)
    p.remaining = round(total - paid, 2)   # tính sẵn, không sum lúc đọc
    if paid <= 0:
        p.status = ST_UNPAID
    elif paid + 0.01 < total:
        p.status = ST_PARTIAL
    else:
        p.status = ST_PAID


def status_label(v: str) -> str:
    """Nhãn tiếng Việt của mã trạng thái. Mã lạ thì trả về chính nó, không nuốt mất."""
    return PAYABLE_STATUS.label_of(v) or (v or "")


def debt_dept_of(po, db: Session | None = None) -> int:
    """Phòng mà khoản nợ của một đơn hàng TÍNH CHO — bao-CR-484 (đại ca chốt 25/09/2026).

    = ô "Phòng xử lý" của đơn (`handler_dept_id`). KHÔNG lùi về phòng lập đơn như luật CR-414
    GĐ4: từ CR-480, phòng xử lý trống nghĩa là thu mua chung xử lý, nên nợ của đơn nhà máy xin
    mà thu mua chung mua hộ là nợ của thu mua chung, không phải của nhà máy — họ không trả,
    không cấn trừ, không nên thấy nó ở bậc phòng. Đừng dùng `category_assignee.handling_dept_of`
    ở đây: hàm đó tra bộ phân công người phụ trách, một việc khác.

    bao-CR-524: có `db` thì đơn cũ còn `0` tính cho PHÒNG THU MUA MẶC ĐỊNH (id thật của PBA017)
    — nợ mới sinh không còn mang `0`. Không có `db` (hoặc danh mục chưa có phòng đó) thì trả
    đúng số trên đơn như trước.
    """
    handler = int(getattr(po, "handler_dept_id", 0) or 0)
    if po is None or db is None:
        return handler
    from app.core.central_purchasing import normalize_handler_dept_id
    return normalize_handler_dept_id(db, handler)


def resync_departments_from_orders(db: Session, dry_run: bool = False) -> int:
    """Gán lại phòng của MỌI khoản nợ có đơn theo `debt_dept_of` — bao-CR-484, chạy lại vô hại.

    Nợ sinh trước CR-484 mang phòng lập đơn khi đơn không có phòng xử lý; nợ chỉ được tính
    lại lúc lưu đơn nên đơn cũ không tự sửa. Chạy một lần sau deploy (qua
    `scripts/backfill_handling_dept.py`). Yêu cầu thanh toán đã lập thì KHÔNG đụng: đó là
    chứng từ đã đi duyệt, phòng trên nó là phòng lúc lập. Trả số dòng đổi.
    """
    from app.modules.purchase_order.model import PurchaseOrder

    from app.core.central_purchasing import normalize_handler_dept_id

    rows = (db.query(Payable, PurchaseOrder.handler_dept_id)
            .join(PurchaseOrder, PurchaseOrder.id == Payable.po_id)
            .filter(Payable.po_id > 0, PurchaseOrder.is_deleted.is_(False)).all())   # ai-CR-176
    changed = 0
    for p, handler in rows:
        want = normalize_handler_dept_id(db, handler)   # bao-CR-524: `0` → phòng thu mua mặc định
        if int(p.department_id or 0) == want:
            continue
        changed += 1
        if not dry_run:
            p.department_id = want
    if changed and not dry_run:
        db.commit()
    return changed


def upsert(db: Session, *, source_type: str, ref_id: int, company_id: int, supplier_code: str,
           supplier_name: str, po_id: int, po_code: str, invoice_no: str, incur_date: str,
           amount: float, vat: float, due_days: int, user_id: int,
           ref_type: str = "delivery", due_date: str = "", department_id: int = 0):
    """Tạo/cập nhật 1 khoản nợ (idempotent theo source_type + ref_type + ref_id).

    `ref_type = "delivery"` (mặc định): `ref_id` là id lần giao — hai luồng goods/shipping.
    `ref_type = "import_cost"` (bao-CR-319 P5): `ref_id` là id dòng chi phí thu mua (`tab_po_cost`).
    `due_date` có giá trị thì dùng thẳng (dòng chi phí có ô *Hạn thanh toán* riêng),
    rỗng thì tính từ ngày phát sinh + số ngày công nợ của NCC như trước.
    `department_id` (bao-CR-414 GĐ4, luật đổi ở bao-CR-484): phòng xử lý đơn — người gọi
    tính sẵn bằng `debt_dept_of(po, db)` (bao-CR-524: thu mua chung = id PBA017); cập nhật lại mỗi lần lưu đơn để
    đổi phòng xử lý là nợ đi theo.
    """
    p = db.query(Payable).filter(
        Payable.source_type == source_type, Payable.ref_type == ref_type, Payable.ref_id == ref_id
    ).first()
    if not p:
        p = Payable(source_type=source_type, ref_type=ref_type, ref_id=ref_id, created_by=user_id)
        db.add(p)
    p.company_id = company_id
    p.department_id = int(department_id or 0)
    p.supplier_code = supplier_code
    p.supplier_name = supplier_name
    p.po_id = po_id
    p.po_code = po_code
    p.invoice_no = invoice_no
    p.incur_date = incur_date
    p.period = (incur_date or "")[:4]
    p.due_date = (due_date or "").strip() or calc_due(incur_date, due_days)
    p.amount = round(amount, 2)
    p.vat = round(vat, 2)
    p.total = round(amount + vat, 2)
    p.updated_by = user_id
    recalc_status(p)
    db.flush()
    return p


def payment_block_reason(db: Session, p: Payable) -> str:
    """ai-CR-169: lý do KHÔNG cho xóa một khoản công nợ; rỗng = xóa được.

    Nợ đã có tiền trả (`paid_amount > 0`) hoặc đã có phiếu yêu cầu thanh toán trỏ vào thì xóa
    là số đã trả mất chỗ đối chiếu và YCTT thành mồ côi.
    """
    from app.modules.payment_request.model import PaymentRequestLine
    if float(p.paid_amount or 0) > 0:
        return f"đã trả {float(p.paid_amount):,.0f} đ"
    n_req = db.query(PaymentRequestLine).filter(PaymentRequestLine.payable_id == p.id).count()
    if n_req:
        return f"đang có {n_req} dòng yêu cầu thanh toán trỏ tới"
    return ""


def remove(db: Session, source_type: str, ref_id: int, ref_type: str = "delivery"):
    p = db.query(Payable).filter(
        Payable.source_type == source_type, Payable.ref_type == ref_type, Payable.ref_id == ref_id
    ).first()
    if p:
        if reason := payment_block_reason(db, p):
            from fastapi import HTTPException
            label = "công nợ hàng" if source_type == "goods" else f"công nợ {source_type}"
            raise HTTPException(
                400, f"Khoản {label} {p.po_code or ''} (hóa đơn {p.invoice_no or '-'}) {reason} — không gỡ "
                     "được lần giao này. Hủy / điều chỉnh thanh toán và yêu cầu thanh toán trước rồi mới sửa.")
        db.delete(p)
        db.flush()


def aging_bucket(due_date: str) -> str:
    if not due_date:
        return "Chưa đến hạn"
    try:
        d = datetime.strptime(due_date, "%Y-%m-%d").date()
    except ValueError:
        return "Chưa đến hạn"
    overdue = (datetime.now().date() - d).days
    if overdue <= 0:
        return "Chưa đến hạn"
    if overdue <= 30:
        return "1-30"
    if overdue <= 60:
        return "31-60"
    if overdue <= 90:
        return "61-90"
    return ">90"

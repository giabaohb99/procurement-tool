"""Hằng và hàm nền của ĐMH — mọi tệp nghiệp vụ con dùng chung, KHÔNG import tệp anh em (bao-CR-715)."""
import unicodedata
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.modules.supplier.model import Supplier

from .model import PODelivery, POItem, PurchaseOrder


def normalize_rate(value) -> float:
    """Đọc một ô tỷ giá thành số nhân được.

    bao-CR-319. Dòng cũ (trước khi có cột) và dòng VNĐ đều để trống hoặc 0 — phải đọc
    thành 1, vì nhân với 0 sẽ biến cả đơn hàng thành 0 đồng mà không báo lỗi ở đâu cả.
    Tách riêng khỏi `rate_of` để chỗ nào đọc thẳng cột (truy vấn gom cả trang) vẫn dùng
    chung đúng một luật, không phải chép lại.
    """
    return float(value or 0) or 1.0


def rate_of(obj) -> float:
    """Tỷ giá dùng để quy đổi về đồng tiền hạch toán, đọc từ một dòng hàng."""
    return normalize_rate(getattr(obj, "exchange_rate", 0))


def _pdate(s: str):
    try:
        return datetime.strptime(s, "%Y-%m-%d").date() if s else None
    except ValueError:
        return None


def _days(a: str, b: str) -> int:
    """Số ngày = (a − b). a,b là 'YYYY-MM-DD'. Trả 0 nếu thiếu."""
    da, db_ = _pdate(a), _pdate(b)
    return (da - db_).days if da and db_ else 0

# order_date nằm trong whitelist để BỘ LỌC ĐIỀU KIỆN lọc theo ngày (order_date__between/gte…).
# Lọc khoảng kiểu cũ (order_date_from/_to của thanh lọc cơ bản) vẫn do apply_range_filters lo.
FILTERABLE = ["code", "status", "supplier_code", "pr_code", "misa_code", "nspt", "is_urgent",
              "department", "document_status", "order_date", "order_type",
              "nspt_id", "department_id", "company_id",
              "approver_employee_id"]   # bao-CR-821: ô lọc Trưởng phòng phê duyệt (id nhân sự)
ENTITY = "purchase_order"

# ── Mã trạng thái của cụm ĐMH (B-06) ─────────────────────────────────────────────────────
# Đặt tên cho mã thay vì gõ chuỗi trần ở từng chỗ: `_recalc` ghi bốn cột này, còn hơn chục chỗ
# khác trong ba phân hệ đọc chúng. Gõ thẳng chuỗi là lần sau đổi mã sẽ sót đúng một chỗ, mà chỗ
# sót đó im lặng cho ra trạng thái sai chứ không nổ.
DELIV_PENDING = "pending"
DELIV_SHORT = "short"
DELIV_DEFECT = "defect"
DELIV_RECEIVED = "received"

LINE_NOT_DELIVERED = "not_delivered"
LINE_PARTIAL = "partial"
LINE_FULL = "full"

# Tiến độ dòng — xem thêm PROGRESS_ORDER / PROGRESS_EXCEPTIONS ở giữa tệp.
PROG_NOT_ORDERED = "not_ordered"
PROG_ORDERED = "ordered"
PROG_RECEIVED = "received"
PROG_DOC_PENDING = "doc_pending"
PROG_DOC_SENT = "doc_sent"
PROG_COMPLETED = "completed"
PROG_PAUSED = "paused"
PROG_CANCELLED = "cancelled"


def get_po(db: Session, pid: int) -> PurchaseOrder:
    """Nạp đơn theo id. ai-CR-176: đơn đã xóa mềm coi như không có (404)."""
    obj = db.get(PurchaseOrder, pid)
    if not obj or obj.is_deleted:
        raise HTTPException(404, "Không tìm thấy đơn mua hàng")
    return obj


def items_of(db: Session, po_id: int):
    return db.query(POItem).filter(POItem.po_id == po_id).order_by(POItem.id.asc()).all()


def deliveries_of(db: Session, item_id: int):
    return (db.query(PODelivery).filter(PODelivery.po_item_id == item_id)
            .order_by(PODelivery.id.asc()).all())


def _fold_unit(name) -> str:
    """Tên đơn vị bỏ dấu, bỏ hoa thường: *cai*, *CÁI*, *Cái* là một, như cách MySQL `utf8mb4_unicode_ci` so (biên bản rà đợt 1 N-b)."""
    #  Không đổi *đ* thành *d*: MySQL coi Đôi và Doi là hai (biên bản rà lượt 2 điểm nhỏ 1).
    text = unicodedata.normalize("NFD", (name or "").strip().casefold())
    return "".join(ch for ch in text if not unicodedata.combining(ch))


def normalize_ship_unit(ship_unit, line_unit) -> str:
    """Đơn vị vận chuyển lúc lưu lần giao: gõ khác dấu, khác hoa thường với đơn vị dòng thì lưu đúng tên đơn vị dòng, để luật so bằng
    Python (`is_shipped_in_line_unit`) và bằng SQL (`_still_open_sql`, lọc trễ hẹn) cho cùng một kết quả trên mọi CSDL."""
    shipped = (ship_unit or "").strip()
    line = (line_unit or "").strip()
    return line if shipped and line and _fold_unit(shipped) == _fold_unit(line) else shipped


def is_shipped_in_line_unit(ship_unit, line_unit) -> bool:
    """SL gửi của lần giao có cùng đơn vị với dòng ĐMH không (bao-CR-810, plan 261223 mục 5.1). Đơn vị vận chuyển trống là theo đơn vị
    dòng. Kiện, Chuyến chỉ để tính cước và đối chiếu: SL gửi khi đó KHÔNG so được với SL nhận, vì SL nhận luôn theo đơn vị dòng."""
    shipped = (ship_unit or "").strip()
    return not shipped or _fold_unit(shipped) == _fold_unit(line_unit)


def open_delivery_qtys(deliveries, line_unit, line_remaining: float) -> dict[int, float]:
    """Số còn chờ của từng lần giao của MỘT dòng, theo đơn vị dòng: {id lần giao: số}. 0 là lần giao đã xong.

    Lần giao cùng đơn vị: SL gửi trừ SL nhận. Lần giao gửi theo đơn vị khác: phần còn lại của cả dòng SAU KHI trừ phần còn chờ của các
    lần giao cùng đơn vị (biên bản rà đợt 1 N-a, plan mục 5.6), khi lần đó chưa nhận gì hoặc là lần giao cuối cùng thuộc loại này; các
    lần trước đã nhận thì coi là xong."""
    out = {d.id: max(float(d.ship_qty or 0) - float(d.received_qty or 0), 0.0)
           for d in deliveries if is_shipped_in_line_unit(d.ship_unit, line_unit)}
    foreign = [d for d in deliveries if d.id not in out]
    last = max(foreign, key=lambda d: (int(d.delivery_no or 0), d.id)) if foreign else None
    left = max(float(line_remaining or 0) - sum(out.values()), 0.0)
    for d in foreign:
        out[d.id] = left if float(d.received_qty or 0) <= 0 or d is last else 0.0
    return {d.id: out[d.id] for d in deliveries}


def _supplier_map(db: Session) -> dict:
    return {s.code: s for s in db.query(Supplier).all()}


def sync_urgent_group(db: Session, pr_code: str, is_urgent: bool, *, exclude_po_id: int | None = None) -> None:
    """Đồng bộ cờ Đơn gấp cho cả NHÓM: YCMH + mọi ĐMH cùng pr_code = is_urgent.

    Dùng UPDATE trực tiếp (không đi qua endpoint) nên không gây vòng lặp sync.
    exclude_po_id: bỏ qua chính ĐMH vừa lưu (đã set giá trị rồi)."""
    if not pr_code:
        return
    from app.modules.purchase_request.model import PurchaseRequest
    q = db.query(PurchaseOrder).filter(PurchaseOrder.pr_code == pr_code)
    if exclude_po_id:
        q = q.filter(PurchaseOrder.id != exclude_po_id)
    q.update({PurchaseOrder.is_urgent: is_urgent}, synchronize_session=False)
    db.query(PurchaseRequest).filter(PurchaseRequest.code == pr_code).update(
        {PurchaseRequest.is_urgent: is_urgent}, synchronize_session=False)
    db.commit()


def _sync_pr(db: Session, pr_code: str) -> None:
    """Đồng bộ tiến độ dòng ĐMH → dòng YCMH nguồn (khớp product_code) + suy lại trạng thái phiếu."""
    if not pr_code:
        return
    try:
        from app.modules.purchase_request import service as pr_service
        pr_service.sync_from_purchase_orders(db, pr_code)
    except Exception:
        pass  # sync không được phép làm hỏng thao tác chính

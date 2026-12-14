"""Cảnh báo (Phase 3) — tính tại chỗ: giao trễ/sắp tới hạn, công nợ đến hạn/quá hạn, HĐ sắp hết hạn,
HĐ lao động sắp hết hạn (duoc-CR-620).

Endpoint GET /api/alerts cho chuông/badge. Worker (Celery) sẽ gọi cùng logic để tạo notification + email (bước sau)."""
from datetime import datetime, timedelta
from urllib.parse import quote

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth import get_current_user, get_perm_profile, user_has_permission
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope
from app.core.supplier_license_codes import license_label
from app.core.vn_time import vn_today
from app.modules.contract.model import Contract
from app.modules.dashboard.service import load_dismissed_keys
from app.modules.labor_contract.expiry_service import find_expiring as find_expiring_labor_contracts
from app.modules.payable.due_alerts import group_due_payables
from app.modules.payable.model import Payable
from app.modules.payable.service import ST_PAID
from app.modules.processor_check import expiry as proc_expiry
from app.modules.processor_check.model import SupplierLicense
from app.modules.purchase_order.model import PODelivery, POItem, PurchaseOrder
from app.modules.supplier.model import Supplier

router = APIRouter(prefix="/api/alerts", tags=["alert"])

#  bao-CR-818: tình trạng hạn của hợp đồng gia công / giấy phép -> mức chuông. `renewing` là mức RIÊNG trong key (N8), hiện màu vàng.
_PROCESSOR_LEVEL = {proc_expiry.SOON: "warn", proc_expiry.RENEWING: "renewing", proc_expiry.EXPIRED: "danger"}


def _push_processing_contract(push, c: Contract, who: str, link: str, window: tuple) -> None:
    """Hợp đồng GIA CÔNG (bao-CR-818): ngưỡng của gia công (mặc định 90 ngày), giờ Việt Nam; hợp đồng thường không đổi một chữ."""
    state = proc_expiry.compute_contract_expiry_state(c.end_date, bool(c.is_renewing), *window)
    level = _PROCESSOR_LEVEL.get(state)
    if level is None:
        return
    left = proc_expiry.days_left(proc_expiry.parse_contract_date(c.end_date), window[0])
    head = {"warn": "HĐ gia công sắp hết hạn", "renewing": "HĐ gia công hết hạn, đang gia hạn",
            "danger": "HĐ gia công HẾT HẠN"}[level]
    push(f"contract:{c.id}:{level}", {"type": "contract", "level": "warn" if level == "renewing" else level,
                                      "title": f"{head}: {c.code} · {who} · {proc_expiry.days_text(left)}", "link": link})


def build(db: Session, user=None) -> dict:
    """Cảnh báo cho CHUÔNG — chỉ hiện phần người xem CÓ QUYỀN đọc (không gửi email).

    Mỗi khối còn lọc `apply_scope` theo phạm vi dữ liệu của người xem — quyền đọc
    cho qua cửa, nhưng chỉ thấy chứng từ trong phạm vi của mình (vd trưởng phòng
    scope company không thấy hợp đồng pháp nhân khác).

    Mỗi cảnh báo mang `key` ổn định (bản ghi gốc + mức) và BỎ QUA những key người
    xem đã "Đánh dấu làm hết" ở tab Việc cần làm (CR-215) — chuông, tab và
    dashboard cùng một trạng thái. Key kèm mức nên cảnh báo "sắp tới hạn" đã ẩn
    vẫn nổi lại khi leo thang thành "quá hạn"."""
    today = datetime.now().date()
    tstr = today.strftime("%Y-%m-%d")
    items = []

    # Ai được thấy loại cảnh báo nào (theo quyền read). user=None (worker) → thấy tất cả.
    see_delivery = user is None or user_has_permission(db, user, "purchase_order", "read")
    see_payable = user is None or user_has_permission(db, user, "payable", "read")
    see_contract = user is None or user_has_permission(db, user, "contract", "read")
    see_labor_contract = user is None or user_has_permission(db, user, "labor_contract", "read")
    see_license = user is None or user_has_permission(db, user, "supplier_license", "read")
    proc_window = proc_expiry.window(proc_expiry.read_processor_warn_days())   # bao-CR-818: đọc ngưỡng MỘT lần
    profile = get_perm_profile(db, user) if user is not None else None
    dismissed = load_dismissed_keys(db, user) if user is not None else set()

    def scoped(query, model, entity):
        return query if profile is None else apply_scope(query, model, entity, user, profile)

    def push(key, item):
        if key not in dismissed:
            items.append({"key": key, **item})

    def d_le(date_str, days):  # date_str <= today+days (và không rỗng)
        return date_str and date_str <= (today + timedelta(days=days)).strftime("%Y-%m-%d")

    # 1) Giao hàng: chưa nhận mà tới/quá hạn
    if see_delivery:
        # po_code chỉ chứa đơn TRONG PHẠM VI người xem — dòng giao của đơn ngoài
        # phạm vi bị bỏ qua ở vòng lặp dưới.
        po_code = {p.id: p.code
                   for p in scoped(db.query(PurchaseOrder), PurchaseOrder, "purchase_order").all()}
        item_name = {it.id: it.product_name for it in db.query(POItem).all()}
        for d in db.query(PODelivery).filter(PODelivery.received_qty <= 0).all():
            if d.po_id not in po_code:
                continue
            # Hạn giao = NCC cam kết giao. Trước đây ưu tiên `expected_date` của lần giao,
            # nhưng cột đó không nơi nào ghi (chỉ có 10 dòng rác nạp tay) nên nó thắng bằng
            # dữ liệu sai — đã bỏ dùng, xem migration e2c5a81f7b60.
            due = d.promised_date
            if not due:
                continue
            link = f"/purchase-orders/{d.po_id}"
            name = item_name.get(d.po_item_id, "")
            if due < tstr:
                push(f"delivery:{d.id}:danger", {"type": "delivery", "level": "danger", "title": f"Giao hàng TRỄ: {po_code.get(d.po_id,'')} · {name} (hẹn {due})", "link": link})
            elif d_le(due, 2):
                push(f"delivery:{d.id}:warn", {"type": "delivery", "level": "warn", "title": f"Sắp tới hạn giao: {po_code.get(d.po_id,'')} · {name} (hẹn {due})", "link": link})

    # 2) Công nợ: chưa trả xong, đến/quá hạn — bao-CR-542: MỘT dòng cho mỗi đơn + bên được trả
    #    (trước đây mỗi dòng hàng một dòng: đơn 5 dòng hàng báo 5 lần y hệt), kèm tiền còn nợ + số ngày trễ.
    if see_payable:
        rows = scoped(db.query(Payable).filter(Payable.status != ST_PAID), Payable, "payable").all()
        for g in group_due_payables(rows, today):
            # Click vào cảnh báo -> nhảy tới màn Công nợ, lọc sẵn theo đơn của khoản nợ
            link = f"/payables?po_code={quote(g.po_code)}" if g.po_code else "/payables"
            push(g.key, {"type": "payable", "level": g.level, "title": g.title(), "link": link})

    # 3) Hợp đồng sắp hết hạn / hết hạn
    if see_contract:
        # B-02: mã của bộ `CONTRACT_STATUS` (`app/core/status_codes.py`), trước là "Thanh lý".
        for c in scoped(db.query(Contract).filter(Contract.status != "liquidated"),
                        Contract, "contract").all():
            if not c.end_date:
                continue
            link = f"/contracts/{c.id}"
            who = c.party_name or c.party_code
            if c.is_processing:
                #  Khớp màn hạn: hợp đồng gia công đã hủy cũng thôi nhắc (rà cụm 1, G4); hợp đồng thường giữ luật cũ.
                if c.status != "cancelled":
                    _push_processing_contract(push, c, who, link, proc_window)
                continue
            if c.end_date < tstr:
                push(f"contract:{c.id}:danger", {"type": "contract", "level": "danger", "title": f"Hợp đồng HẾT HẠN: {c.code} · {who} ({c.end_date})", "link": link})
            elif d_le(c.end_date, 30):
                push(f"contract:{c.id}:warn", {"type": "contract", "level": "warn", "title": f"HĐ sắp hết hạn: {c.code} · {who} ({c.end_date})", "link": link})

    # 3b) Giấy phép nơi gia công (bao-CR-818): ngưỡng của gia công, giờ Việt Nam. Key kèm mức: đã ẩn *sắp hết* vẫn nổi lại khi sang
    #     *đang gia hạn* hay *hết hạn*.
    if see_license:
        for lic, sname in (db.query(SupplierLicense, Supplier.name).join(Supplier, Supplier.id == SupplierLicense.supplier_id)
                           .filter(SupplierLicense.is_active.is_(True), SupplierLicense.is_perpetual.is_(False),
                                   SupplierLicense.valid_to.isnot(None), SupplierLicense.valid_to <= proc_window[1])
                           .order_by(SupplierLicense.valid_to, SupplierLicense.id)):
            state = proc_expiry.compute_expiry_state(lic.valid_to, False, lic.is_renewing, *proc_window)
            level = _PROCESSOR_LEVEL.get(state)
            if level is None:
                continue
            left = proc_expiry.days_left(lic.valid_to, proc_window[0])
            name = license_label(lic.license_type, lic.license_name)
            head = {"warn": "Giấy phép sắp hết hạn", "renewing": "Giấy phép hết hạn, đang gia hạn",
                    "danger": "Giấy phép hết hạn"}[level]
            push(f"supplier_license:{lic.id}:{level}",
                 {"type": "supplier_license", "level": "warn" if level == "renewing" else level,
                  "title": f"{head}: {name} · {sname} · {proc_expiry.days_text(left)}",
                  "link": f"/suppliers/{lic.supplier_id}?tab=licenses&license={lic.id}"})

    # 4) Hợp đồng LAO ĐỘNG sắp hết / đã hết hạn (duoc-CR-620) — luật lọc nằm ở `expiry_service`,
    #    dùng chung với thẻ Tổng quan Nhân sự. Key kèm mức: "vàng" đã ẩn vẫn nổi lại khi sang "đỏ".
    #    ⚠️ `vn_today()` chứ không phải `today` ở trên: container chạy UTC, `datetime.now()` lệch
    #    một ngày từ 00:00–06:59 giờ VN — thẻ Tổng quan đếm theo giờ VN, chuông phải đếm cùng.
    if see_labor_contract:
        for c in find_expiring_labor_contracts(db, vn_today(), user=user, profile=profile):
            push(f"labor_contract:{c.id}:{c.level}",
                 {"type": "labor_contract", "level": c.level, "title": c.alert_title(), "link": c.alert_link()})

    danger = sum(1 for x in items if x["level"] == "danger")
    return {"total": len(items), "danger": danger, "warn": len(items) - danger, "items": items}


@router.get("")
def list_alerts(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return success(build(db, user))

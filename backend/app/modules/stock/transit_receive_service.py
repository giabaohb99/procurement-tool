"""Nhận hàng của một phiếu gửi (bao-CR-810 phase-02 mục 6, 8): lập phiếu nhận, phiếu hao hụt và xác nhận ngay trong MỘT giao dịch.

Thứ tự (bản rà C3, N4): nơi gọi đã tra quyền, phạm vi, luật nhận trên phiếu gửi rồi commit; ở đây câu ĐẦU TIÊN của giao dịch mới
là khóa đầu phiếu gửi (`SELECT ... FOR UPDATE`), đọc sau khóa nên thấy lần nhận người khác vừa commit. Mỗi kho con đích một phiếu
nhận (mã 4), phần hao hụt gom một phiếu xuất loại `XUAT_HAO`; mọi phiếu lập qua `doc_service.create_doc(from_receive=True)` và
xác nhận bằng `post_stock_doc(acknowledged=True, enforce_maker_checker=False, retry=False)`. Một phiếu lỗi thì lùi cả giao dịch.
Hàm không tự commit.
"""
from dataclasses import dataclass, field
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.product_codes import StockCondition
from app.core.stock_codes import (StockDocStatus, StockDocType, StockOwner, StockSourceType, SubWarehouseKind,
                                  TransitShortageAction, WarehouseLevel)
from app.core.vn_time import vn_today
from app.modules.catalog.model import Warehouse

from . import doc_service, posting_service
from .model import StockDoc, StockReason
from .reason_seed import REASON_TRANSFER
from .rules import Issue
from .transit_service import is_send_doc, lock_send_doc, send_line_states
from .warehouse_tree import is_normal_site_sub, parent_site, receipt_route_kind, sub_of_kind

ZERO = Decimal("0")
REASON_LOSS = "XUAT_HAO"
NOT_OPEN_SEND = "Chỉ nhận hàng được ở phiếu gửi đã xác nhận, chưa hủy, còn hàng trên đường"
_KIND_NAMES = {int(SubWarehouseKind.DEFECT): "Lỗi", int(SubWarehouseKind.PENDING_QC): "Chờ kiểm",
               int(SubWarehouseKind.HELD): "Giữ hộ"}


@dataclass
class ReceiveResult:
    posted: bool
    docs: list[StockDoc] = field(default_factory=list)
    errors: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)
    summary: str = ""
    has_shortage: bool = False
    finished: bool = False


def _fmt(value: Decimal) -> str:
    text = f"{Decimal(value).normalize():f}"
    return text if text not in ("-0", "") else "0"


def _reason_id(db: Session, code: str) -> int:
    reason_id = db.query(StockReason.id).filter(StockReason.code == code).scalar()
    if not reason_id:
        raise HTTPException(400, f"Chưa có loại nhập xuất {code}; chạy seed loại nhập xuất")
    return reason_id


def _need_sub(db: Session, site: Warehouse, kind: int) -> Warehouse:
    sub = sub_of_kind(db, site.id, kind)
    if sub is None:
        raise HTTPException(400, f"{site.name} chưa có kho con {_KIND_NAMES.get(kind, '')}; thêm ở màn Danh mục kho")
    return sub


def _usable_target(db: Session, site: Warehouse, to_sub: Warehouse, send_line) -> Warehouse:
    """Kho con nhận phần *dùng được* của một dòng: hàng giữ hộ vào Giữ hộ, hàng lỗi vào Lỗi, hàng chờ kiểm / thu hồi vào Chờ
    kiểm (mục 6 bước 3); còn lại vào kho con người nhận chọn. Loại kho con theo luật chung `warehouse_tree.receipt_route_kind`
    (plan 261216 mục 7 điểm 6). Kho đến không còn ngăn Chờ kiểm thì hàng chờ kiểm / thu hồi vào kho con người nhận chọn (ngăn
    Dùng được), cùng luật với `route_receipt_line` (plan 261216 rút gọn kho con mục 3.3)."""
    kind = receipt_route_kind(send_line.to_condition or StockCondition.NORMAL, send_line.owner_type)
    if kind == int(SubWarehouseKind.USABLE):
        return to_sub
    if kind == int(SubWarehouseKind.PENDING_QC) and sub_of_kind(db, site.id, kind) is None:
        return to_sub
    return _need_sub(db, site, kind)


def _line_payload(send_line, qty: Decimal) -> dict:
    """Dòng phiếu nhận / hao hụt: chép PHÍA NHẬN của dòng gửi để trúng dòng tồn ở Đang vận chuyển; phía nhận của phiếu nhận để
    máy suy theo kho con đích (`apply_sub_conditions`)."""
    return {"product_id": send_line.product_id, "brand_id": send_line.to_brand_id,
            "condition": int(send_line.to_condition or StockCondition.NORMAL), "lot_id": send_line.to_lot_id,
            "owner_type": int(send_line.owner_type or StockOwner.OWN), "owner_id": int(send_line.owner_id or 0),
            "to_brand_id": send_line.to_brand_id, "to_lot_id": send_line.to_lot_id, "qty": qty,
            "ref_line_id": send_line.id}


def receive_once(db: Session, send_id: int, data, actor_id: int, *, may_backdate: bool = True) -> ReceiveResult:
    """Một lượt nhận (đã ở đầu giao dịch). Lỗi đầu vào: `HTTPException` 400 (giao dịch đã lùi); lỗi của hàm xác nhận: trả
    `posted=False` kèm danh sách. Hai người cùng tạo một dòng tồn: `posting_service.ConcurrentWrite`, nơi gọi làm lại cả lượt."""
    def fail(message: str):
        db.rollback()
        raise HTTPException(400, message)

    send = lock_send_doc(db, send_id)
    if not is_send_doc(send) or int(send.status) != int(StockDocStatus.POSTED):
        fail(NOT_OPEN_SEND)
    states = send_line_states(db, send, lock=True)
    if not any(st.remaining > 0 for st in states.values()):
        fail(NOT_OPEN_SEND)
    to_sub = db.get(Warehouse, data.to_sub_id)
    dest = db.get(Warehouse, send.dest_warehouse_id) if send.dest_warehouse_id else None
    site = parent_site(db, dest) if dest is not None else parent_site(db, to_sub)
    if (to_sub is None or site is None or int(to_sub.level if to_sub.level is not None else -1) != int(WarehouseLevel.SUB)
            or to_sub.parent_id != site.id):
        fail(f"Kho con nhận phải là kho con của kho đến {site.name if site is not None else ''}".strip())
    if int(to_sub.sub_kind or 0) in (int(SubWarehouseKind.SCRAP), int(SubWarehouseKind.HELD)) or not to_sub.is_active:
        fail("Kho con nhận không được là kho con Chờ hủy, Giữ hộ hoặc kho đang ngưng dùng")
    if dest is None:
        #  Phiếu gửi cũ chưa có kho đến: kho con nhận phải thuộc một kho vật lý thường khác kho đi (bản rà phần A, N3); không
        #  thì hàng nằm lại Đang vận chuyển / Kho cảng hoặc quay về chính kho đi mà chuyến vẫn tính đã nhận.
        source_site = parent_site(db, db.get(Warehouse, send.warehouse_id)) if send.warehouse_id else None
        if not is_normal_site_sub(db, to_sub) or (source_site is not None and source_site.id == site.id):
            fail("Kho con nhận phải thuộc một kho vật lý thường, khác kho đi của phiếu gửi")
    doc_date = data.doc_date or vn_today()
    if doc_date < send.doc_date:
        fail(f"Ngày nhận không được sớm hơn ngày phiếu gửi ({send.doc_date:%d/%m/%Y})")

    targets: dict[int, list[dict]] = {}
    losses: list[dict] = []
    seen: set[int] = set()
    parts, shortage_parts = [], []
    for item in data.lines:
        state = states.get(item.line_id)
        if state is None:
            fail("Dòng nhận không thuộc phiếu gửi này")
        if item.line_id in seen:
            fail(f"Dòng {state.line.line_no} của phiếu gửi gửi lên hai lần")
        seen.add(item.line_id)
        usable, defect = Decimal(item.usable_qty or 0), Decimal(item.defect_qty or 0)
        rest = state.remaining
        if usable + defect > rest:
            fail(f"Dòng {state.line.line_no}: mã {state.line.product_code} nhận {_fmt(usable + defect)} vượt số còn phải "
                 f"nhận {_fmt(rest)}")
        short = rest - usable - defect
        if short > 0 and item.shortage_action is None:
            fail(f"Dòng {state.line.line_no}: mã {state.line.product_code} còn thiếu {_fmt(short)}; chọn Vẫn còn đang đi hoặc "
                 "Hao hụt")
        if usable > 0:
            targets.setdefault(_usable_target(db, site, to_sub, state.line).id, []).append(_line_payload(state.line, usable))
        if defect > 0:
            kind = (int(SubWarehouseKind.HELD) if int(state.line.owner_type or 1) != int(StockOwner.OWN)
                    else int(SubWarehouseKind.DEFECT))
            targets.setdefault(_need_sub(db, site, kind).id, []).append(_line_payload(state.line, defect))
        if short > 0 and int(item.shortage_action) == int(TransitShortageAction.LOSS):
            losses.append(_line_payload(state.line, short))
            shortage_parts.append(f"{state.line.product_code} hao hụt {_fmt(short)}")
        elif short > 0:
            shortage_parts.append(f"{state.line.product_code} còn đang đi {_fmt(short)}")
    if not targets and not losses:
        fail("Chưa nhập số nhận hay số hao hụt nào")

    common = {"company_id": send.company_id, "warehouse_id": send.to_warehouse_id, "dest_warehouse_id": site.id,
              "source_type": int(StockSourceType.STOCK_DOC), "source_id": send.id,
              "source_code": send.doc_no or send.code, "doc_date": doc_date, "note": data.note or ""}
    created: list[StockDoc] = []
    transfer_reason = _reason_id(db, REASON_TRANSFER)
    for sub_id, lines in targets.items():
        payload = {**common, "doc_type": int(StockDocType.TRANSFER), "reason_id": transfer_reason, "to_warehouse_id": sub_id,
                   "lines": lines}
        created.append(doc_service.create_doc(db, payload, actor_id, from_receive=True))
    if losses:
        payload = {**common, "doc_type": int(StockDocType.ISSUE), "reason_id": _reason_id(db, REASON_LOSS), "lines": losses}
        created.append(doc_service.create_doc(db, payload, actor_id, from_receive=True))
    db.flush()
    warnings: list[Issue] = []
    for doc in created:
        result = posting_service.post_stock_doc(db, doc.id, actor_id, acknowledged=True, enforce_maker_checker=False,
                                                may_backdate=may_backdate, retry=False)
        if not result.posted:
            return ReceiveResult(posted=False, errors=result.errors, warnings=result.warnings)
        warnings += result.warnings
    after = send_line_states(db, send, lock=True)
    finished = not any(st.remaining > 0 for st in after.values())
    numbers = ", ".join(d.doc_no or d.code for d in created)
    left = sum((st.remaining for st in after.values()), ZERO)
    parts.append(f"phiếu {numbers}, còn đang đi {_fmt(left)}")
    summary = f"Nhận hàng {send.doc_no or send.code}: " + "; ".join(parts + shortage_parts)
    return ReceiveResult(posted=True, docs=created, warnings=warnings, summary=summary,
                         has_shortage=bool(shortage_parts), finished=finished)


def receive(db: Session, send_id: int, data, actor_id: int, *, may_backdate: bool = True) -> ReceiveResult:
    """Nhận hàng, thử lại cả lượt khi hai người cùng tạo một dòng tồn hoặc MySQL báo kẹt khóa (bản rà lại phần A, K1, K2: hai
    chuyến khác nhau nhận cùng lúc kẹt nhau ở khoảng trống chỉ mục). Tối đa ba lượt, quá thì 409. KHÔNG tự commit."""
    from sqlalchemy.exc import OperationalError

    for attempt in range(posting_service.RETRIES):
        try:
            return receive_once(db, send_id, data, actor_id, may_backdate=may_backdate)
        except (posting_service.ConcurrentWrite, OperationalError) as exc:
            if isinstance(exc, OperationalError):
                posting_service.check_lock_error(db, exc)       # 1205: 409 ngay (L3-H1)
            db.rollback()
            if attempt == posting_service.RETRIES - 1:
                raise HTTPException(409, "Đang có người nhận hoặc ghi cùng lúc, bấm lại") from None
    raise AssertionError("không tới được đây")

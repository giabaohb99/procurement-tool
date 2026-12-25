"""Nhập kho tự xếp vào kho con (bao-CR-810, plan `doc/erp/kho/plans/261216-nhap-tu-xep-kho-con-va-bao-cao/plan.md` mục 2.3, 7).

Phiếu nhập nháp được lưu ở KHO VẬT LÝ. Bấm *Xác nhận*: máy xếp từng dòng vào kho con (`warehouse_tree.route_receipt_line`), gom
theo kho con; nhóm của dòng có `line_no` nhỏ nhất ở lại phiếu gốc (đổi `warehouse_id` sang kho con đó), mỗi nhóm còn lại sinh một
phiếu mới chép đầu phiếu gốc (trỏ về phiếu gốc bằng `group_doc_id`) và dời dòng sang. Mọi phiếu xác nhận trong MỘT giao dịch: một
phiếu bị chặn thì lùi hết, phiếu gốc nguyên trạng (nháp, ở kho vật lý). Luật 3 không nới: tách xong mới gọi hàm xác nhận.

Ba điều phải giữ khi sửa:
- Đầu lần tách khóa phiếu gốc rồi kiểm lại *còn nháp và còn ở kho vật lý*: hai người bấm cùng lúc không sinh hai bộ phiếu con.
- Xác nhận bằng `post_stock_doc(retry=False)`; gặp `ConcurrentWrite` (hàm xác nhận đã lùi giao dịch) thì lập lại CẢ lần tách.
- Phiếu con KHÔNG mang `is_auto` (vẫn là phiếu người dùng lập, hủy được ở màn phiếu); đính kèm đọc chung của phiếu gốc.
"""
from dataclasses import dataclass, field
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.core.stock_codes import StockDocStatus, StockDocType
from app.modules.catalog.model import Warehouse
from app.modules.product.model import Product

from . import doc_service, posting_service
from .model import StockDoc, StockDocLine
from .rules import BLOCK, Issue
from .warehouse_tree import derive_condition, is_physical_site, route_receipt_line

#  Ô đầu phiếu chép sang phiếu con. Không chép: số, trạng thái, người / lúc xác nhận, kho, nhóm, phiếu hủy / thay cho, `is_auto`,
#  và chi phí kèm lần nhập: `extra_cost` chia theo nhóm bằng `posting_service.split_extra_cost` (tổng các phiếu đúng số gốc).
_COPY_HEADER = ("doc_type", "transfer_kind", "reason_id", "doc_date", "company_id", "to_warehouse_id", "partner_id", "source_type",
                "source_id", "source_code", "invoice_no", "invoice_date", "ext_order_code", "sales_order_code", "cost_note",
                "extra_cost_in_stock", "driver_name", "vehicle_no", "requested_by", "note", "print_note",
                "counter_company_id", "dest_warehouse_id", "receiver_name", "deliverer_name", "delivery_address",
                "po_sync_mode")


@dataclass
class SplitResult:
    """Kết quả xác nhận nhóm. `doc_ids`: phiếu gốc đứng đầu rồi các phiếu con (chỉ có khi đã xác nhận)."""

    posted: bool
    errors: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)
    lines: list[dict] = field(default_factory=list)
    doc_ids: list[int] = field(default_factory=list)

    def as_dict(self, show_value: bool = True) -> dict:
        base = posting_service.PostResult(posted=self.posted, errors=self.errors, warnings=self.warnings, lines=self.lines)
        return {**base.as_dict(show_value=show_value), "group_doc_ids": list(self.doc_ids)}


def needs_split(db: Session, doc: StockDoc) -> bool:
    """Phiếu nhập nháp (không phải phiếu hủy) đang đặt ở kho vật lý: xác nhận phải đi qua `split_and_post`."""
    if (int(doc.doc_type) != int(StockDocType.RECEIPT) or int(doc.status) != int(StockDocStatus.DRAFT)
            or doc.reverses_doc_id or not doc.warehouse_id):
        return False
    return is_physical_site(db.get(Warehouse, doc.warehouse_id))


def _dedupe(issues: list[Issue]) -> list[Issue]:
    seen, out = set(), []
    for issue in issues:
        key = (issue.rule, issue.level, issue.message, issue.line_no)
        if key not in seen:
            seen.add(key)
            out.append(issue)
    return out


def plan_groups(db: Session, site_id: int, lines: list[StockDocLine]) -> tuple[list[tuple[Warehouse, list[StockDocLine]]],
                                                                                   list[Issue]]:
    """Gom dòng theo kho con máy xếp. Nhóm theo thứ tự xuất hiện của dòng (đã xếp `line_no`), nên nhóm đầu là nhóm của dòng có
    `line_no` nhỏ nhất. Dòng không xếp được (thiếu kho con): lỗi chặn luật 3 kèm số dòng."""
    product_ids = {ln.product_id for ln in lines}
    products = {p.id: p for p in db.query(Product).filter(Product.id.in_(product_ids)).all()} if product_ids else {}
    groups: dict[int, tuple[Warehouse, list[StockDocLine]]] = {}
    errors: list[Issue] = []
    for line in sorted(lines, key=lambda ln: (int(ln.line_no or 0), ln.id or 0)):
        try:
            sub = route_receipt_line(db, site_id, products.get(line.product_id), line.condition, line.owner_type)
        except HTTPException as exc:
            errors.append(Issue(3, BLOCK, f"Dòng {line.line_no}: {exc.detail}", int(line.line_no or 0)))
            continue
        groups.setdefault(sub.id, (sub, []))[1].append(line)
    return list(groups.values()), _dedupe(errors)


def _group_extra_costs(db: Session, doc: StockDoc, groups: list[tuple[Warehouse, list[StockDocLine]]]) -> list:
    """Chi phí kèm của từng nhóm (nhóm đầu là phiếu gốc). Không chia theo tồn được thì giữ nguyên ở phiếu gốc, phiếu con 0."""
    shares = posting_service.split_extra_cost(db, doc, [group_lines for _, group_lines in groups])
    if shares is not None:
        return shares
    return [Decimal(str(doc.extra_cost or 0))] + [Decimal(0)] * (len(groups) - 1)


def _derive_line_conditions(sub: Warehouse, lines: list[StockDocLine]) -> None:
    for line in lines:
        derived = derive_condition(int(sub.sub_kind or 0), line.condition)
        if derived is not None and int(line.condition or 0) != derived:
            line.condition = derived


def _split_once(db: Session, doc_id: int, actor_id: int, *, acknowledged: bool, enforce_maker_checker: bool,
                may_backdate: bool, actual_qty) -> SplitResult:
    doc = db.query(StockDoc).filter(StockDoc.id == doc_id).with_for_update().populate_existing().first()
    if doc is None:
        db.rollback()
        raise HTTPException(404, "Không tìm thấy phiếu kho")
    if int(doc.status) != int(StockDocStatus.DRAFT):
        db.rollback()
        raise HTTPException(409, "Phiếu không còn là nháp: đã được xác nhận hoặc hủy")
    if not needs_split(db, doc):
        #  Người khác vừa đổi kho của phiếu sang một kho con: xác nhận như phiếu thường.
        db.rollback()
        result = posting_service.post_stock_doc(db, doc_id, actor_id, acknowledged=acknowledged,
                                                enforce_maker_checker=enforce_maker_checker, may_backdate=may_backdate,
                                                actual_qty=actual_qty)
        return SplitResult(posted=result.posted, errors=result.errors, warnings=result.warnings, lines=result.lines,
                           doc_ids=[doc_id] if result.posted else [])
    lines = (db.query(StockDocLine).filter(StockDocLine.doc_id == doc_id).order_by(StockDocLine.line_no, StockDocLine.id)
             .with_for_update().populate_existing().all())
    if not lines:
        db.rollback()
        return SplitResult(posted=False, errors=[Issue(2, BLOCK, "Phiếu chưa có dòng nào")])
    groups, errors = plan_groups(db, doc.warehouse_id, lines)
    if errors:
        db.rollback()
        return SplitResult(posted=False, errors=errors)
    costs = _group_extra_costs(db, doc, groups)
    root_sub, root_lines = groups[0]
    doc.warehouse_id = root_sub.id
    doc.extra_cost = costs[0]
    doc.updated_by = actor_id
    _derive_line_conditions(root_sub, root_lines)
    doc_ids = [doc.id]
    for (sub, group_lines), cost in zip(groups[1:], costs[1:]):
        child = StockDoc(**{name: getattr(doc, name) for name in _COPY_HEADER}, warehouse_id=sub.id, group_doc_id=doc.id,
                         extra_cost=cost, extra_cost_note=(doc.extra_cost_note or "") if cost else "", is_auto=False,
                         status=int(StockDocStatus.DRAFT),
                         code=doc_service.placeholder_code(), created_by=doc.created_by, updated_by=actor_id)
        db.add(child)
        db.flush()
        doc_service.assign_doc_code(child)
        for line in group_lines:
            line.doc_id = child.id
            line.updated_by = actor_id
        _derive_line_conditions(sub, group_lines)
        doc_ids.append(child.id)
    db.flush()
    warnings: list[Issue] = []
    views: list[dict] = []
    for index, target_id in enumerate(doc_ids):
        result = posting_service.post_stock_doc(db, target_id, actor_id, acknowledged=True,
                                                enforce_maker_checker=enforce_maker_checker, may_backdate=may_backdate,
                                                retry=False, actual_qty=actual_qty if index == 0 else None)
        if not result.posted:
            #  Hàm xác nhận đã lùi CẢ giao dịch: phiếu con biến mất, phiếu gốc về kho vật lý, nháp.
            return SplitResult(posted=False, errors=result.errors, warnings=_dedupe(warnings + result.warnings),
                               lines=sorted(views + result.lines, key=lambda v: (v["line_no"], v["line_id"])))
        warnings += result.warnings
        views += result.lines
    warnings = _dedupe(warnings)
    views.sort(key=lambda v: (v["line_no"], v["line_id"]))
    if warnings and not acknowledged:
        db.rollback()
        return SplitResult(posted=False, warnings=warnings, lines=views)
    return SplitResult(posted=True, warnings=warnings, lines=views, doc_ids=doc_ids)


def split_and_post(db: Session, doc_id: int, actor_id: int, *, acknowledged: bool = False, enforce_maker_checker: bool = True,
                   may_backdate: bool = True, actual_qty=None) -> SplitResult:
    """Tách phiếu nhập ở kho vật lý theo kho con rồi xác nhận cả nhóm trong MỘT giao dịch. KHÔNG tự commit; nơi gọi phải gọi ở
    đầu một giao dịch mới (như `post_stock_doc`).

    Có lỗi chặn, hoặc có cảnh báo mà chưa `acknowledged`: giao dịch đã lùi, phiếu gốc nguyên trạng. Mọi phiếu cùng một kho con thì
    chỉ đổi kho của phiếu gốc rồi xác nhận (không sinh phiếu con)."""
    for _ in range(posting_service.RETRIES):
        try:
            return _split_once(db, doc_id, actor_id, acknowledged=acknowledged, enforce_maker_checker=enforce_maker_checker,
                               may_backdate=may_backdate, actual_qty=actual_qty)
        except posting_service.ConcurrentWrite:
            continue                         # hàm xác nhận đã lùi giao dịch: lập lại cả lần tách
        except OperationalError as exc:
            posting_service.check_lock_error(db, exc)      # 1205: 409 ngay; lỗi khác ném lại
            db.rollback()
    raise HTTPException(409, posting_service.BUSY)


def preview_split(db: Session, doc: StockDoc, actor_id: int, *, may_backdate: bool = True) -> posting_service.PostResult:
    """Xem trước phiếu nhập nháp ở kho vật lý (plan mục 7 điểm 1): xếp dòng ẢO vào kho con, xem trước từng nhóm (tồn trước / tồn
    sau đúng kho con), gộp kết quả theo dòng. Không ghi gì: mọi thay đổi chỉ trong bộ nhớ, xong thì nạp lại từ DB."""
    lines = (db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id)
             .order_by(StockDocLine.line_no, StockDocLine.id).all())
    site_id = doc.warehouse_id
    groups, errors = plan_groups(db, site_id, lines)
    warnings: list[Issue] = []
    views: list[dict] = []
    costs = _group_extra_costs(db, doc, groups) if groups else []
    try:
        with db.no_autoflush:
            for (sub, group_lines), cost in zip(groups, costs):
                doc.warehouse_id = sub.id
                doc.extra_cost = cost                  # cùng cách chia với lúc xác nhận
                _derive_line_conditions(sub, group_lines)
                result = posting_service.preview_stock_doc(db, doc, actor_id, may_backdate=may_backdate, lines=group_lines)
                errors += result.errors
                warnings += result.warnings
                views += result.lines
    finally:
        db.expire(doc)
        for line in lines:
            db.expire(line)
    views.sort(key=lambda v: (v["line_no"], v["line_id"]))
    return posting_service.PostResult(posted=False, doc=doc, errors=_dedupe(errors), warnings=_dedupe(warnings), lines=views)


# ── Nhóm phiếu: đọc ────────────────────────────────────────────────────────────────────────────────────────────────────

def group_root_id(doc: StockDoc) -> int:
    return int(doc.group_doc_id or doc.id)


def group_doc_ids(db: Session, doc: StockDoc) -> list[int]:
    """Mọi phiếu cùng nhóm với `doc`: phiếu gốc đứng đầu rồi phiếu con theo id. Phiếu không thuộc nhóm: chỉ chính nó."""
    root_id = group_root_id(doc)
    children = [i for (i,) in db.query(StockDoc.id).filter(StockDoc.group_doc_id == root_id).order_by(StockDoc.id).all()]
    return [root_id] + children


def posted_group_member_ids(db: Session, doc: StockDoc) -> list[int]:
    """Các phiếu KHÁC `doc` trong nhóm còn đang hiệu lực (đã xác nhận, chưa hủy): hủy một phiếu thì hủy kèm các phiếu này."""
    ids = [i for i in group_doc_ids(db, doc) if i != doc.id]
    if len(ids) == 0:
        return []
    return [i for (i,) in db.query(StockDoc.id).filter(StockDoc.id.in_(ids), StockDoc.status == int(StockDocStatus.POSTED),
                                                        StockDoc.reverses_doc_id.is_(None)).order_by(StockDoc.id.desc()).all()]


def is_group_parent(db: Session, doc: StockDoc) -> bool:
    """Phiếu gốc có ít nhất một phiếu con."""
    return not doc.group_doc_id and db.query(StockDoc.id).filter(StockDoc.group_doc_id == doc.id).first() is not None


def group_docs(db: Session, doc: StockDoc) -> list[StockDoc]:
    ids = group_doc_ids(db, doc)
    by_id = {d.id: d for d in db.query(StockDoc).filter(StockDoc.id.in_(ids)).all()}
    return [by_id[i] for i in ids if i in by_id]


def group_block(db: Session, doc: StockDoc) -> dict | None:
    """Khối `group` (`schema.GroupBlockOut`) của màn chi tiết: phiếu gốc và các phiếu cùng nhóm; null khi không thuộc nhóm."""
    from sqlalchemy import func

    if not doc.group_doc_id and not is_group_parent(db, doc):
        return None
    docs = group_docs(db, doc)
    warehouses = {w.id: w for w in db.query(Warehouse).filter(Warehouse.id.in_({d.warehouse_id for d in docs})).all()}
    counts = dict(db.query(StockDocLine.doc_id, func.count(StockDocLine.id))
                  .filter(StockDocLine.doc_id.in_([d.id for d in docs])).group_by(StockDocLine.doc_id).all())
    root_id = group_root_id(doc)
    rows = []
    for d in docs:
        sub = warehouses.get(d.warehouse_id)
        rows.append({"id": d.id, "doc_no": d.doc_no or d.code, "status": int(d.status), "warehouse_id": d.warehouse_id,
                     "warehouse_name": sub.name if sub is not None else "",
                     "sub_kind": int(sub.sub_kind or 0) if sub is not None else None,
                     "is_root": d.id == root_id, "line_count": int(counts.get(d.id, 0))})
    return {"root_id": root_id, "docs": rows}


def attachment_owner_id(db: Session, entity: str, entity_id: int) -> int:
    """Đính kèm của phiếu con đọc và ghi chung ở phiếu gốc (plan mục 7 điểm 9, không chép tệp). Thực thể khác: giữ nguyên."""
    if entity != "stock_doc" or not entity_id:
        return entity_id
    root = db.query(StockDoc.group_doc_id).filter(StockDoc.id == entity_id).scalar()
    return int(root or entity_id)

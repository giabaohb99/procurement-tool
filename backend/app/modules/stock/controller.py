"""Đường API của phiếu kho (bao-CR-810) — phần Kho cho Sản xuất gia công. Bước L2: phiếu nháp.

Hai lớp gác: `require("stock_doc", <hành động>)` và phạm vi dữ liệu (`apply_scope` / `get_scoped`) theo pháp nhân đứng tên phiếu
và người lập. Lấy một phiếu theo id LUÔN qua `get_scoped`: gõ id của công ty khác vào đường dẫn trả 404 như phiếu không có.
"""
from datetime import date

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Request
from sqlalchemy import func, or_
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require, require_any, user_has_permission
from app.core.base_controller import apply_filters, apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.response import error, success
from app.core.scoping import apply_scope, get_scoped, scope_condition

from . import (approval_bridge, count_service, doc_service, lot_service, notify_service, po_receipt_sync, posting_service,
               receipt_split_service, rules, scope_guard, transit_service)
from app.core.stock_codes import StockDocStatus, StockDocType, StockPrintTemplate, TransferKind

from .model import StockDoc, StockDocLine, StockReason
from .reason_seed import REASON_DEFECT_DONE, REASON_TRANSFER
from .schema import (
    InternalMoveIn,
    ReceiptRouteIn,
    ReceiptRouteLineOut,
    ReviewBlockOut,
    ScrapDraftIn,
    StockDocCancel,
    StockDocConfirm,
    StockDocCreate,
    StockDocPrintOut,
    StockDocUpdate,
    TransitReceiveIn,
    TransitReceiveOut,
)

router = APIRouter(prefix="/api/stock", tags=["stock"])

ENTITY = "stock_doc"
VALUE_ENTITY = "stock_value"
DOC_FILTERABLE = ["doc_type", "status", "company_id", "reason_id", "partner_id", "source_type", "source_id", "is_auto",
                  "created_by", "transfer_kind"]
OUT_OF_SCOPE = "Công ty của phiếu nằm ngoài phạm vi dữ liệu của bạn"
NO_STOCK_VIEW = "Kho của phiếu không thuộc phạm vi xem tồn của bạn: không lấy tồn sổ được"
#  Bước 0 của phase-02 (bao-CR-810): đường đã khai đúng hợp đồng vào / ra nhưng chưa có logic.


def _value_doc_ids(db: Session, user, doc_ids) -> set[int]:
    """Các phiếu (trong `doc_ids`) mà người xem được thấy giá: `stock_value.read` TRONG PHẠM VI công ty của phiếu.

    Chỉ hỏi "có khóa hay không" là sai: người có `stock_value.read` chỉ công ty A sẽ thấy giá phiếu công ty B (lượt rà 11/12).
    """
    doc_ids = [i for i in doc_ids if i]
    if not doc_ids or not user_has_permission(db, user, VALUE_ENTITY, "read"):
        return set()
    query = db.query(StockDoc.id).filter(StockDoc.id.in_(doc_ids))
    cond = scope_condition(StockDoc, VALUE_ENTITY, user, get_perm_profile(db, user), "read")
    if cond is not None:
        query = query.filter(cond)
    return {doc_id for (doc_id,) in query.all()}


def _can_see_value(db: Session, user, doc_id: int) -> bool:
    return doc_id in _value_doc_ids(db, user, [doc_id])


#  Cột tiền của đầu phiếu: chỉ người thấy giá MỌI phiếu (`stock_value.read` phạm vi toàn bộ) được xếp theo (luật chung mục 8,
#  bản rà D18/D19 lỗi nhỏ 4). Người khác gửi khóa này thì bỏ qua khóa, xếp mặc định, không báo lỗi.
_MONEY_SORT_KEYS = frozenset({"extra_cost"})


def _may_sort_money(db: Session, user) -> bool:
    if not user_has_permission(db, user, VALUE_ENTITY, "read"):
        return False
    return scope_condition(StockDoc, VALUE_ENTITY, user, get_perm_profile(db, user), "read") is None


#  bao-CR-810 D18, D19: phiếu kho không ai gõ giá nhập (giá trị hàng lấy theo ĐMH, không theo ĐMH thì giá mua gần nhất, chưa có
#  thì 0); người thiếu `stock_value.read` không nhập ô tiền nào (giá bán, thuế suất, số tiền điều chỉnh, chi phí kèm lần nhập).
#  Bỏ ô khỏi dữ liệu gửi lên chứ không ghi trống: dòng đang có không gửi ô nào thì giữ số đã lưu (kế toán điền rồi thủ kho lưu
#  lại phiếu không làm mất số).
_RECEIPT_PRICE_KEYS = frozenset({"unit_cost", "entry_unit_cost", "amount"})
_MONEY_LINE_INPUT = frozenset({"unit_cost", "entry_unit_cost", "amount", "sale_price", "sale_amount", "vat_rate",
                               "expense_amount"})


def _strip_money(values: dict, doc_type, may_price: bool) -> dict:
    drop = (set() if may_price else set(_MONEY_LINE_INPUT)) | (
        set(_RECEIPT_PRICE_KEYS) if int(doc_type or 0) == int(StockDocType.RECEIPT) else set())
    values = dict(values)
    if not may_price:
        values.pop("extra_cost", None)
    if drop and values.get("lines") is not None:
        values["lines"] = [{k: v for k, v in line.items() if k not in drop} for line in values["lines"]]
    return values


def _clear_money(db: Session, doc: StockDoc) -> None:
    """Phiếu vừa lập bởi người thiếu `stock_value.read` trong phạm vi công ty của phiếu: bỏ mọi ô tiền đã nhận. Không commit."""
    from .model import StockDocLine

    doc.extra_cost = 0
    for line in db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).all():
        for key in _MONEY_LINE_INPUT - {"entry_unit_cost"}:
            setattr(line, key, None)
    #  Rà cụm C lô (C1, 21/12): giá bình quân máy điền cho dòng đếm lô lạ (08 mục 3.4) không phải số người thiếu quyền gõ;
    #  bỏ ô tiền xong thì tính lại dòng đếm để máy điền lại, kẻo thủ kho lập rồi kế toán xác nhận ngay là lô mới mang giá trị 0.
    count_service.refresh_count_lines(db, doc)
    db.flush()


def _may_backdate(db: Session, user) -> bool:
    """Ghi lùi quá số ngày cấu hình (luật 19) cần quyền chốt sổ kho `stock.approve`."""
    return user_has_permission(db, user, "stock", "approve")


def _parse_date(raw: str | None, label: str) -> date | None:
    if not raw:
        return None
    try:
        return date.fromisoformat(raw.strip())
    except ValueError:
        raise HTTPException(400, f"{label} không đúng dạng năm-tháng-ngày") from None


def _load(db: Session, doc_id: int, user, action: str) -> StockDoc:
    """Phiếu trong phạm vi `action`; ngoài phạm vi: 404. Thấy phiếu nhờ grant *của mình* mà phiếu không theo luật của hành động
    (`scope_guard.load_scoped_doc`, cụm b lượt 3 + lượt 4): 403 kèm câu báo. Một lần tra phạm vi cho mỗi lần gọi."""
    if action == "read":
        doc, why = get_scoped(db, StockDoc, ENTITY, doc_id, user, get_perm_profile(db, user), action), None
    else:
        doc, why = scope_guard.load_scoped_doc(db, doc_id, user, action)
    if doc is None:
        raise HTTPException(404, "Không tìm thấy phiếu kho")
    if why:
        raise HTTPException(403, why)
    return doc


def _hide_stock(db: Session, user, company_id: int, result):
    """Bản rà cụm b lượt 3 C2: một hàm che tồn dùng chung cho xem trước, xác nhận, câu chặn và hủy. Dòng ở kho ngoài phạm vi
    `stock.read` của người xem: `qty_before` / `qty_after` / `qty_change` là null (dòng đếm có số chênh = đếm trừ sổ); câu báo có
    số tồn của kho đó đổi sang câu không số."""
    visible = scope_guard.make_stock_visibility_check(db, user, int(company_id or 0))
    for line in result.lines:
        if not visible(line.get("warehouse_id")):
            line["qty_before"] = line["qty_after"] = line["qty_change"] = None

    result.errors = scope_guard.mask_stock_issues(result.errors, visible)
    result.warnings = scope_guard.mask_stock_issues(result.warnings, visible)
    return result


def _serialize(db: Session, doc: StockDoc, user, show_value: bool | None = None) -> dict:
    """`doc_service.serialize_doc` kèm che tồn: kho của phiếu ngoài phạm vi `stock.read` thì dòng đếm không trả tồn sổ, số chênh."""
    if show_value is None:
        show_value = _can_see_value(db, user, doc.id)
    hide = not scope_guard.stock_scope_allows(db, user, int(doc.company_id or 0), doc.warehouse_id)
    row = doc_service.serialize_doc(db, doc, show_value, hide_stock=hide)
    row["transit"] = transit_service.transit_block(db, doc, user)
    row["can_cancel"], row["cancel_block"] = _cancel_state(db, doc, user, row["cancel_needs_scrap"])
    #  Phiếu thuộc chuỗi do Đơn hàng sản xuất sinh: màn khóa mọi nút sửa và hiện câu này (rỗng khi không thuộc chuỗi; A1 28/12).
    row["edit_block"] = rules.production_chain_block(db, doc) or ""
    #  Demo kho 21/12 (N18): luật người lập không tự xác nhận / tự hủy thì màn hiện nút mờ kèm câu này, không giấu nút.
    row["confirm_block"] = (rules.maker_checker_confirm_error(db, doc, user.id)
                            if user_has_permission(db, user, ENTITY, "approve") else None)
    row["review"] = approval_bridge.review_block(db, doc, user)      # phase-02 mục 12: phiên duyệt mới nhất
    row["group"] = receipt_split_service.group_block(db, doc)       # plan 261216 mục 2.3: nhóm phiếu nhập tách theo kho con
    return row


CANCEL_BY_MAKER = "Người lập không tự hủy phiếu này; nhờ người khác có quyền hủy"


def _cancel_state(db: Session, doc: StockDoc, user, needs_scrap: bool) -> tuple[bool, str | None]:
    """Nút *Hủy phiếu* (phase-02, bản rà hợp đồng N1): phiếu đã xác nhận, không phải phiếu hủy, không do hệ thống sinh, người xem
    có `stock_doc.cancel` phủ phiếu; phiếu chuyển vào kho con Hủy cần thêm `stock_scrap.cancel` theo công ty của phiếu (mục 11.5).
    Luật 4 mắt dùng chung hàm của đường hủy (`posting_service.four_eyes_cancel_error`). Chỉ để hiện nút: đường hủy vẫn kiểm lại.

    Trả (`can_cancel`, `cancel_block`): chỉ vướng luật 4 mắt (đủ quyền mà là người lập) thì kèm câu để màn hiện nút mờ (N18)."""
    if int(doc.status) != int(StockDocStatus.POSTED) or doc.reverses_doc_id:
        return False, None
    chain = rules.production_chain_block(db, doc)     # phiếu gửi / nhận do Đơn hàng sản xuất sinh: nút mờ kèm câu (A1 28/12)
    if chain:
        return False, chain
    if doc.is_auto:
        return False, None
    if not user_has_permission(db, user, ENTITY, "cancel") or not scope_guard.is_doc_in_scope(db, doc.id, user, "cancel"):
        return False, None
    if needs_scrap and not (user_has_permission(db, user, "stock_scrap", "cancel") and get_scoped(
            db, StockDoc, "stock_scrap", doc.id, user, get_perm_profile(db, user), "cancel") is not None):
        return False, None
    if posting_service.four_eyes_cancel_error(db, doc, user.id):
        return False, CANCEL_BY_MAKER
    return True, None


def _ensure_count_lines_visible(db: Session, doc: StockDoc, user) -> None:
    """Bản rà cụm b lượt 3 C2: phiếu có dòng đếm (máy điền tồn sổ) ở kho ngoài phạm vi `stock.read`: 403, lùi giao dịch."""
    db.flush()
    has_count = db.query(StockDocLine.id).filter(StockDocLine.doc_id == doc.id, StockDocLine.book_qty.isnot(None)).first()
    if has_count and not scope_guard.stock_scope_allows(db, user, int(doc.company_id or 0), doc.warehouse_id):
        db.rollback()
        raise HTTPException(403, NO_STOCK_VIEW)


def _ensure_in_scope(db: Session, doc: StockDoc, user, action: str) -> None:
    """Sau khi ghi: phiếu phải còn nằm trong phạm vi của người ghi (không lập phiếu cho công ty mình không được đụng).

    Điều kiện ở `scope_guard.is_doc_in_scope`, dùng chung với chuông phiếu kho.
    """
    db.flush()
    why = scope_guard.doc_scope_error(db, doc.id, user, action)
    if why is not None:
        db.rollback()
        raise HTTPException(403, why or OUT_OF_SCOPE)


@router.get("/pack-factors")
def get_pack_factors(product_id: int = Query(..., ge=1, le=2**63 - 1), unit_id: int | None = Query(None, ge=1, le=2**63 - 1),
                     po_item_id: int | None = Query(None, ge=1, le=2**63 - 1), db: Session = Depends(get_db),
                     user=Depends(require_any(("goods_receipt", "read"), ("stock_doc", "read")))):
    """Danh sách đơn vị và quy cách gợi ý của một mã cho ô *Quy cách* (hợp đồng API quy đổi đợt 2 mục 6).

    Quyền: `goods_receipt.read` hoặc `stock_doc.read`; không đòi `unit.read` vì danh sách đơn vị trả kèm. Chỉ trả con số quy cách,
    không trả mã hay phiếu đã dùng. `unit_id` vắng: chỉ trả `units`. Quy cách xếp: của chính mã (gần nhất trước), của mã khác cùng
    đơn vị tồn (dùng nhiều trước), số cố định cho Thùng; chỉ tính phiếu đã xác nhận. 404: mã không tồn tại.

    `po_item_id` (hộp Ghi lần nhận, A1 chốt 25/12): nhóm `product` chỉ còn quy cách của nhà cung cấp trên ĐMH của dòng đó; quy
    cách mã này đã dùng với nhà cung cấp khác thành nhóm `supplier_other` kèm `supplier_name` (rỗng khi không có `supplier.read`),
    không chọn sẵn. Nhóm `product` chỉ tính phiếu nhập mua (nguồn ĐMH hoặc lý do Nhập mua); phiếu khác của chính nhà đó vào
    `supplier_other`. Dòng ĐMH không có, hoặc đơn ngoài phạm vi xem (màn thủ kho, hoặc `purchase_order.read`): trả như ĐMH không có
    nhà cung cấp, không 404. Chỉ dùng để đọc nhà cung cấp của đơn, không trả gì khác của ĐMH.
    """
    from app.core.auth import user_has_permission
    from app.modules.product.model import Product
    from app.modules.purchase_order.model import POItem, PurchaseOrder

    from . import pack_spec
    from .po_receipt_sync import po_supplier_id

    product = db.query(Product).filter(Product.id == product_id).first()
    if product is None:
        raise HTTPException(404, "Không tìm thấy mã hàng")
    if po_item_id is None:
        return success(pack_spec.pack_factors(db, product, unit_id))
    po_id = db.query(POItem.po_id).filter(POItem.id == po_item_id).scalar()
    supplier_code = None
    if po_id:
        #  Biên bản rà R5-2: chỉ đọc nhà cung cấp của đơn người này thấy (màn thủ kho mục 4.2, hoặc phạm vi purchase_order.read).
        #  Đơn ngoài phạm vi hay không có thì coi như không biết nhà cung cấp, trả như ĐMH không nhà cung cấp, không 404 để không
        #  lộ đơn nào tồn tại.
        from app.core.auth import get_perm_profile
        from app.core.scoping import apply_scope
        from app.modules.goods_receipt import receiving_service

        visible = receiving_service.visible_po_query(db, receiving_service.load_access(db, user)).filter(PurchaseOrder.id == po_id)
        if visible.first() is None and user_has_permission(db, user, "purchase_order", "read"):
            visible = apply_scope(db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id), PurchaseOrder, "purchase_order", user,
                                  get_perm_profile(db, user))
        po = visible.first()
        supplier_code = po.supplier_code if po is not None else None
    return success(pack_spec.pack_factors(db, product, unit_id, supplier_id=po_supplier_id(db, supplier_code), by_supplier=True,
                                          supplier_names=user_has_permission(db, user, "supplier", "read")))


@router.get("/docs")
def list_stock_docs(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                    user=Depends(require(ENTITY, "read"))):
    """Danh sách phiếu kho của sổ kho sản xuất, có lọc và phân trang.

    Quyền `stock_doc.read`, trong phạm vi pháp nhân và người lập. Lọc: loại phiếu, trạng thái, công ty, loại nhập xuất, nhà
    cung cấp, người lập (`created_by`), `warehouse_id` (kho xuất, kho nhận hoặc kho đến thật của phiếu gửi qua Đang vận chuyển;
    kho vật lý thì gồm mọi ngăn bên dưới, một ngăn thì chỉ ngăn đó), `date_from` / `date_to` theo ngày của phiếu, `q` tìm theo số phiếu,
    số chứng từ gốc, số hóa đơn, ghi chú phiếu, mã hoặc tên hàng ở dòng phiếu, `transfer_kind`. Không gửi `transfer_kind` thì ẩn phiếu *ghi nhận nội bộ* (D15), trừ loại *Xử lý xong* (lấy ra khỏi Lỗi, phase-02 mục 11.6); sổ vẫn có dòng.
    phase-02 (thẻ *Đang vận chuyển*): `dest_site_id` (phiếu có kho đến thuộc kho vật lý này), `transit_state` (`TransitState`,
    chỉ phiếu gửi; phần A mới lọc); `status=2` không kèm `transit_state` thì bỏ phiếu gửi còn hàng trên đường. Mỗi dòng có `transit_state`, `transit_days` (null ngoài phiếu gửi); `counts.in_transit` là số
    phiếu gửi còn hàng trên đường trong phạm vi (null tới khi phần A xong).
    `no_invoice=1` (đối chiếu vòng 2 mục B5): chỉ phiếu nhập mua đã xác nhận còn trống Số hóa đơn, không tính phiếu hủy.
    `scope_message`: *Chưa được giao kho nào* khi mọi quyền đọc `stock_doc` là *của mình*, chưa gán kho và chưa lập phiếu nào
    (không xét ô lọc, để câu không bật tắt theo bộ lọc); còn lại null.
    """
    query = apply_filters(db.query(StockDoc), StockDoc, request, DOC_FILTERABLE)
    if not (request.query_params.get("transfer_kind") or "").strip():
        #  Ẩn ghi nhận nội bộ, trừ loại *Xử lý xong* (lấy hàng ra khỏi Lỗi, phase-02 mục 11.6): giữ dấu vết trên danh sách.
        done_id = db.query(StockReason.id).filter(StockReason.code == REASON_DEFECT_DONE).scalar()
        hide = StockDoc.transfer_kind != int(TransferKind.INTERNAL)
        query = query.filter(or_(hide, StockDoc.reason_id == done_id) if done_id else hide)
    query = apply_scope(query, StockDoc, ENTITY, user, get_perm_profile(db, user))
    params = request.query_params
    warehouse_id = (params.get("warehouse_id") or "").strip()
    if warehouse_id.isdigit():
        from app.modules.catalog.warehouse_rules import get_descendant_ids

        ids = get_descendant_ids(db, int(warehouse_id))
        query = query.filter(or_(StockDoc.warehouse_id.in_(ids), StockDoc.to_warehouse_id.in_(ids),
                                 StockDoc.dest_warehouse_id.in_(ids)))
    transit_state = (params.get("transit_state") or "").strip()
    if transit_state in ("1", "2"):
        moving = transit_service.in_transit_send_ids(db)
        query = query.filter(StockDoc.transfer_kind == int(TransferKind.SEND), StockDoc.reverses_doc_id.is_(None),
                             StockDoc.status == int(StockDocStatus.POSTED),
                             StockDoc.id.in_(moving) if transit_state == "1" else StockDoc.id.notin_(moving))
    elif (params.get("status") or "").strip() == str(int(StockDocStatus.POSTED)):
        #  Thẻ *Đã xác nhận* không liệt kê phiếu gửi còn hàng trên đường: chúng ở thẻ *Đang vận chuyển* (bản rà phần A, N1).
        query = query.filter(StockDoc.id.notin_(transit_service.in_transit_send_ids(db)))
    if (params.get("no_invoice") or "").strip() in ("1", "true"):
        #  Đối chiếu vòng 2 mục B5: phiếu nhập mua đã xác nhận còn trống Số hóa đơn (hóa đơn về sau thì điền). Không tính phiếu hủy.
        from .pack_spec import purchase_receipt_clause

        query = query.filter(StockDoc.status == int(StockDocStatus.POSTED), StockDoc.doc_type == int(StockDocType.RECEIPT),
                             StockDoc.reverses_doc_id.is_(None), purchase_receipt_clause(),
                             func.trim(func.coalesce(StockDoc.invoice_no, "")) == "")
    dest_site_id = (params.get("dest_site_id") or "").strip()
    if dest_site_id.isdigit():
        from app.modules.catalog.model import Warehouse

        site_ids = [int(dest_site_id)] + [i for (i,) in db.query(Warehouse.id).filter(Warehouse.parent_id == int(dest_site_id)).all()]
        query = query.filter(StockDoc.dest_warehouse_id.in_(site_ids))
    date_from, date_to = _parse_date(params.get("date_from"), "Từ ngày"), _parse_date(params.get("date_to"), "Đến ngày")
    if date_from:
        query = query.filter(StockDoc.doc_date >= date_from)
    if date_to:
        query = query.filter(StockDoc.doc_date <= date_to)
    keyword = (params.get("q") or "").strip()
    if keyword:
        from app.modules.product.model import Product

        from .search_text import contains, contains_any

        #  U4 (Agent 3 đánh giá bộ lọc 21/12): thủ kho hỏi *phiếu nháp nào có mã X* nên ô tìm nhận thêm mã hoặc tên hàng ở dòng phiếu.
        product_ids = db.query(Product.id).filter(contains_any(keyword, Product.code, Product.name))
        line_doc_ids = db.query(StockDocLine.doc_id).filter(
            or_(contains(StockDocLine.product_code, keyword), StockDocLine.product_id.in_(product_ids)))
        #  L8-2 (kiểm lượt 8, 25/12): ghi chú phiếu cũng tìm được, người dùng hay đánh dấu phiếu bằng ghi chú.
        query = query.filter(or_(contains_any(keyword, StockDoc.code, StockDoc.doc_no, StockDoc.source_code, StockDoc.invoice_no,
                                              StockDoc.note),
                                 StockDoc.id.in_(line_doc_ids)))
    total = query.count()
    default_order = [StockDoc.doc_date.desc(), StockDoc.id.desc()]
    sort_by = (params.get("sort_by") or "").strip()
    if sort_by in _MONEY_SORT_KEYS and not _may_sort_money(db, user):
        query = query.order_by(*default_order)
    else:
        query = apply_sort_from_request(query, StockDoc, request, default=default_order)
    docs = query.offset(pg["offset"]).limit(pg["limit"]).all()
    return success({"total": total, "items": doc_service.serialize_docs(db, docs, _value_doc_ids(db, user, [d.id for d in docs])),
                    "scope_message": _doc_scope_message(db, user), "counts": {"in_transit": _count_in_transit(db, user)}})


def _count_in_transit(db: Session, user) -> int:
    """Số đếm thẻ *Đang vận chuyển*: phiếu gửi còn hàng trên đường trong phạm vi đọc của người xem (không theo ô lọc)."""
    query = db.query(StockDoc.id).filter(StockDoc.id.in_(transit_service.in_transit_send_ids(db)))
    return apply_scope(query, StockDoc, ENTITY, user, get_perm_profile(db, user)).count()


def _doc_scope_message(db: Session, user) -> str | None:
    """Câu *Chưa được giao kho nào* của danh sách phiếu kho: người chưa gán kho vẫn thấy phiếu mình lập, nên chỉ báo khi họ
    chưa lập phiếu nào (danh sách rỗng hẳn)."""
    from app.modules.catalog.warehouse_rules import keeper_scope_message

    message = keeper_scope_message(db, user, get_perm_profile(db, user), ENTITY)
    if message and db.query(StockDoc.id).filter(StockDoc.created_by == user.id).first() is not None:
        return None
    return message


@router.get("/docs/{doc_id}")
def get_stock_doc(doc_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Một phiếu kho kèm các dòng.

    Quyền `stock_doc.read` trong phạm vi; ngoài phạm vi trả 404. Người thiếu `stock_value.read` trong phạm vi công ty của phiếu
    nhận `null` ở mọi ô tiền của mọi loại phiếu (D18). Khối `group` (`GroupBlockOut`, plan 261216 mục 2.3): phiếu nhập đã tách
    theo kho con thì liệt kê phiếu gốc và các phiếu cùng nhóm (id, số, kho con); phiếu không thuộc nhóm: null.
    """
    doc = _load(db, doc_id, user, "read")
    return success(_serialize(db, doc, user))


@router.post("/docs")
def create_stock_doc(data: StockDocCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db),
                     user=Depends(require(ENTITY, "create"))):
    """Tạo phiếu kho nháp kèm các dòng; cấp số phiếu (tiền tố + id), tồn chưa đổi.

    Quyền `stock_doc.create`; công ty của phiếu phải nằm trong phạm vi của người tạo (ngoài phạm vi: 403). Mã chưa có đơn vị
    tính thì chưa lập phiếu được (400). Người tạo không tự xác nhận được phiếu thì chuông *chờ xác nhận* báo người xác nhận
    được (một lần, lưu nháp về sau không báo lại).
    """
    values = data.model_dump()
    try:
        doc = doc_service.create_doc(db, _strip_money(values, values.get("doc_type"), True), user.id)
    except lot_service.LotAmbiguous as exc:      # số lô gõ trùng nhiều nơi làm ra: trả danh sách để chọn (Lô hàng đợt 1)
        db.rollback()
        return exc.response()
    except HTTPException:
        db.rollback()   # dòng sai làm dừng giữa chừng: không để lại đầu phiếu mồ côi
        raise
    _ensure_in_scope(db, doc, user, "create")
    _ensure_count_lines_visible(db, doc, user)
    if not _can_see_value(db, user, doc.id):
        _clear_money(db, doc)
    db.commit()
    db.refresh(doc)
    record(db, user.id, ENTITY, doc.id, "create", doc_code=doc.code)
    payload = _serialize(db, doc, user)
    notify_service.notify_pending_confirmation(db, payload["id"], user, background_tasks)
    payload["save_warnings"] = list(getattr(doc, "save_warnings", None) or [])     # vd máy bỏ seri ở phiếu gửi hai bước (T1)
    return success(payload, "Đã tạo phiếu nháp", 201)


@router.post("/docs/internal-move")
def internal_move(data: InternalMoveIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Ghi nhận nội bộ (plan bản 0.5 mục 4.1, 05-man-hinh D15): chuyển giữa hai kho con của CÙNG một kho vật lý.

    Máy lập phiếu chuyển kiểu *ghi nhận nội bộ* và xác nhận ngay trong một giao dịch: không nháp, không bước duyệt, không bắt lý
    do, không cần người xác nhận khác người lập. Quyền `stock_doc.create` trong phạm vi công ty. Kho con đến là Lỗi / Hủy, hai kho
    khác kho vật lý, thiếu tồn: 400 kèm `details`, không phiếu nào được ghi. Cảnh báo (nếu có) trả kèm, không chặn.

    phase-02 mục 11.6: kho con đi là Lỗi (lấy hàng ra) thì máy gắn loại *Xử lý xong*; người làm phải có `stock_doc.approve`
    (thiếu: 403 câu riêng) và phạm vi xác nhận phủ kho đó (thủ kho kho đó hoặc phạm vi rộng). Kho con đi là Hủy: luật 35 chặn.
    """
    from app.core.stock_codes import SubWarehouseKind
    from app.modules.catalog.model import Warehouse

    from .warehouse_tree import parent_site

    source = db.get(Warehouse, data.from_sub_id)
    from_defect = source is not None and int(source.sub_kind or 0) == int(SubWarehouseKind.DEFECT)
    if from_defect and not user_has_permission(db, user, ENTITY, "approve"):
        site = parent_site(db, source)
        raise HTTPException(403, f"Chỉ thủ kho {(site or source).name} hoặc người có quyền xác nhận mới lấy hàng ra khỏi kho Lỗi")
    reason_code = REASON_DEFECT_DONE if from_defect else REASON_TRANSFER
    reason_id = db.query(StockReason.id).filter(StockReason.code == reason_code).scalar()
    if not reason_id:
        raise HTTPException(400, f"Hệ thống thiếu loại nhập xuất {reason_code}; báo quản trị hệ thống")
    payload = {"doc_type": int(StockDocType.TRANSFER), "transfer_kind": int(TransferKind.INTERNAL), "company_id": data.company_id,
               "warehouse_id": data.from_sub_id, "to_warehouse_id": data.to_sub_id, "reason_id": reason_id,
               "doc_date": data.doc_date, "note": data.note, "lines": [line.model_dump() for line in data.lines]}
    may_backdate = _may_backdate(db, user)
    for attempt in range(posting_service.RETRIES):
        #  Chưa commit: lỗi chặn thì hàm xác nhận lùi cả giao dịch, phiếu vừa lập cũng mất (không để lại nháp). Hai người cùng tạo
        #  một dòng tồn, hoặc MySQL báo kẹt khóa ngay ở câu chèn phiếu (bản rà lại phần A lượt 3, L3-H2), thì lập lại cả phiếu.
        try:
            doc = doc_service.create_doc(db, payload, user.id)
            _ensure_in_scope(db, doc, user, "create")
            if from_defect:
                _ensure_in_scope(db, doc, user, "approve")
            doc_id = doc.id
            result = posting_service.post_stock_doc(db, doc_id, user.id, acknowledged=True, enforce_maker_checker=False,
                                                    may_backdate=may_backdate, retry=False)
            break
        except HTTPException:
            db.rollback()
            raise
        except (posting_service.ConcurrentWrite, OperationalError) as exc:
            if isinstance(exc, OperationalError):
                posting_service.check_lock_error(db, exc)       # 1205: 409 ngay; lỗi khác ném lại
                db.rollback()
            if attempt == posting_service.RETRIES - 1:
                raise HTTPException(409, "Đang có người ghi cùng lúc, bấm lại") from None
    _hide_stock(db, user, data.company_id, result)
    if result.errors:
        return _blocked(result)
    db.commit()
    doc = db.get(StockDoc, doc_id)
    record(db, user.id, ENTITY, doc.id, "create", f"Ghi nhận nội bộ, số {doc.doc_no}", doc_code=doc.code)
    show_value = _can_see_value(db, user, doc.id)
    return success({**result.as_dict(show_value=show_value), "doc": _serialize(db, doc, user, show_value)},
                   "Đã ghi nhận", 201)


@router.post("/docs/{doc_id}/copy")
def copy_stock_doc(doc_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db),
                   user=Depends(require(ENTITY, "create"))):
    """Sao chép một phiếu thành phiếu nháp mới (ngày hôm nay, cùng đầu phiếu và các dòng).

    Quyền `stock_doc.create`; phiếu nguồn phải xem được (phạm vi đọc), phiếu mới phải nằm trong phạm vi tạo. Chép từ phiếu
    đã hủy thì phiếu mới ghi *thay cho* phiếu đó. Không chép phiếu hủy (400). Chuông *chờ xác nhận* như lúc tạo phiếu.
    """
    source = _load(db, doc_id, user, "read")
    source_code = source.code
    try:
        doc = doc_service.copy_doc(db, source, user.id)
    except HTTPException:
        db.rollback()
        raise
    _ensure_in_scope(db, doc, user, "create")
    _ensure_count_lines_visible(db, doc, user)
    if not _can_see_value(db, user, doc.id):
        _clear_money(db, doc)          # như đường tạo: người thiếu quyền tiền không mang số tiền sang phiếu mới (lỗi nhỏ 3)
    db.commit()
    db.refresh(doc)
    record(db, user.id, ENTITY, doc.id, "create", f"Sao chép từ phiếu {source_code}", doc_code=doc.code)
    payload = _serialize(db, doc, user)
    notify_service.notify_pending_confirmation(db, payload["id"], user, background_tasks)
    return success(payload, "Đã sao chép thành phiếu nháp", 201)


@router.patch("/docs/{doc_id}")
def update_stock_doc(doc_id: int, data: StockDocUpdate, db: Session = Depends(get_db),
                     user=Depends(require(ENTITY, "write"))):
    """Sửa phiếu kho nháp; chỉ ghi các ô gửi lên, `lines` gửi lên là thay cả bộ dòng.

    Quyền `stock_doc.write` trong phạm vi. Phiếu đã xác nhận chỉ nhận các ô chữ (ghi chú, số hóa đơn, mã đơn, tài xế, số xe,
    người nhận, người giao, địa chỉ giao); phiếu nhập máy sinh theo ĐMH đã xác nhận chỉ nhận số và ngày hóa đơn; đổi ô khác,
    phiếu đã hủy, hoặc phiếu máy sinh khác: 400.
    """
    doc = _load(db, doc_id, user, "write")
    values = data.model_dump(exclude_unset=True)
    values = _strip_money(values, values.get("doc_type") or doc.doc_type, _can_see_value(db, user, doc.id))
    try:
        doc_service.update_doc(db, doc, values, user.id)
    except lot_service.LotAmbiguous as exc:      # số lô gõ trùng nhiều nơi làm ra: trả danh sách để chọn (Lô hàng đợt 1)
        db.rollback()
        return exc.response()
    except HTTPException:
        db.rollback()   # không ghi dở dang nửa phiếu
        raise
    _ensure_in_scope(db, doc, user, "write")
    if int(doc.status) == int(StockDocStatus.DRAFT):
        _ensure_count_lines_visible(db, doc, user)   # phiếu nháp lưu lại là máy lấy lại tồn sổ của dòng đếm
    db.commit()
    db.refresh(doc)
    record(db, user.id, ENTITY, doc.id, "update", doc_code=doc.code)
    payload = _serialize(db, doc, user)
    payload["save_warnings"] = list(getattr(doc, "save_warnings", None) or [])
    return success(payload, "Đã lưu phiếu")


@router.post("/docs/{doc_id}/count-lines", dependencies=[Depends(require("stock", "read"))])
def fill_stock_count_lines(doc_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Lấy tồn sổ của kho vào phiếu điều chỉnh nháp (kiểm kê bản nhẹ): mỗi dòng tồn đang có hàng thêm một dòng đếm.

    Quyền `stock_doc.write` trong phạm vi, cộng `stock.read` phủ kho của phiếu; thiếu: 403, ngoài phạm vi 404. Dòng đếm mang tồn sổ tại ngày của phiếu, số đếm để trống;
    dòng tồn đã có trên phiếu thì bỏ qua (bấm hai lần không thêm trùng). Phiếu không phải điều chỉnh, không còn nháp: 400.
    Chỉ có số lượng, không có giá: người thiếu `stock_value.read` không thấy tiền.
    """
    doc = _load(db, doc_id, user, "write")
    if not scope_guard.stock_scope_allows(db, user, int(doc.company_id or 0), doc.warehouse_id):
        #  C2 b (bản rà cụm b lượt 2): tồn sổ chỉ đọc được ở kho trong phạm vi `stock` của người gọi.
        raise HTTPException(403, NO_STOCK_VIEW)
    try:
        added = count_service.fill_count_lines(db, doc, user.id)
    except HTTPException:
        db.rollback()
        raise
    _ensure_in_scope(db, doc, user, "write")
    db.commit()
    db.refresh(doc)
    if added:
        record(db, user.id, ENTITY, doc.id, "update", f"Lấy tồn sổ của kho: thêm {added} dòng đếm", doc_code=doc.code)
    message = f"Đã thêm {added} dòng tồn của kho vào phiếu" if added else "Không có dòng tồn nào mới để thêm"
    return success(_serialize(db, doc, user), message)


@router.delete("/docs/{doc_id}")
def delete_stock_doc(doc_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "delete"))):
    """Xóa phiếu kho nháp cùng các dòng.

    Quyền `stock_doc.delete` trong phạm vi. Chỉ xóa được phiếu nháp; phiếu đã xác nhận muốn bỏ thì hủy (lập phiếu hủy).
    """
    doc = _load(db, doc_id, user, "delete")
    code = doc.code
    doc_service.delete_doc(db, doc)
    db.commit()
    record(db, user.id, ENTITY, doc_id, "delete", doc_code=code)
    return success(None, "Đã xóa phiếu nháp")


def _blocked(result) -> object:
    """Lỗi chặn của hàm xác nhận: 400, câu báo là lỗi đầu tiên, `details` mang đủ danh sách lỗi và cảnh báo."""
    return error(result.errors[0].message, "stock_doc_blocked", 400, result.as_dict(show_value=False))


@router.post("/docs/{doc_id}/preview")
def preview_stock_doc(doc_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Xem trước một phiếu nháp: tồn trước, tồn sau từng dòng, lỗi chặn và cảnh báo. Không ghi gì.

    Quyền `stock_doc.read` trong phạm vi. Chạy cùng phép tính với đường xác nhận. Dòng ở kho ngoài phạm vi `stock.read` của
    người xem: `qty_before` / `qty_after` / `qty_change` là null, câu báo thiếu tồn của kho đó bỏ số tồn.
    Phiếu nhập ở kho vật lý (plan 261216 mục 7 điểm 1): máy xếp dòng ảo vào kho con rồi xem trước từng nhóm; mỗi dòng kết quả
    mang `warehouse_id` là kho con máy sẽ đưa vào; dòng không xếp được (thiếu kho con) là lỗi chặn luật 3.
    """
    doc = _load(db, doc_id, user, "read")
    if receipt_split_service.needs_split(db, doc):
        result = receipt_split_service.preview_split(db, doc, user.id, may_backdate=_may_backdate(db, user))
    else:
        result = posting_service.preview_stock_doc(db, doc, user.id, may_backdate=_may_backdate(db, user))
    _hide_stock(db, user, doc.company_id, result)
    return success(result.as_dict(show_value=_can_see_value(db, user, doc_id)))


@router.get("/docs/{doc_id}/posted-stock")
def posted_stock(doc_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Tồn trước, tồn sau từng dòng của phiếu ĐÃ vào sổ (đã xác nhận, đã hủy, phiếu hủy), tính lại từ sổ kho theo thứ tự vào sổ.

    Quyền `stock_doc.read` trong phạm vi. Ra `{lines, cancelled}`; `lines` cùng dạng `lines` của đường xem trước (`line_id`,
    `warehouse_id`, `qty_before`, `qty_change`, `qty_after`...), phiếu chuyển có hai mục một dòng. Phiếu đã hủy: số tại lúc xác
    nhận, `cancelled = true`. Phiếu nháp: `lines` rỗng. Che như xem trước: dòng ở kho ngoài phạm vi `stock.read` của người xem
    có ba số là null. Soát dev 21/12, A1 duyệt; cách tính ở `posted_stock.py`.
    """
    from .posted_stock import posted_stock_lines

    doc = _load(db, doc_id, user, "read")
    status = int(doc.status)
    lines = posted_stock_lines(db, doc) if status != int(StockDocStatus.DRAFT) else []
    result = _hide_stock(db, user, doc.company_id, posting_service.PostResult(posted=True, lines=lines))
    return success({"lines": result.lines, "cancelled": status == int(StockDocStatus.CANCELLED)})


@router.post("/docs/{doc_id}/confirm")
def confirm_stock_doc(doc_id: int, data: StockDocConfirm, background_tasks: BackgroundTasks, db: Session = Depends(get_db),
                      user=Depends(require(ENTITY, "approve"))):
    """Xác nhận phiếu kho: ghi sổ kho, đổi tồn; số phiếu giữ nguyên.

    Quyền `stock_doc.approve` trong phạm vi. Có lỗi chặn: 400 kèm danh sách ở `details`, phiếu vẫn là nháp. Có cảnh báo mà
    chưa gửi `acknowledged`: 200 với `posted = false` và danh sách cảnh báo, phiếu vẫn là nháp. Xác nhận xong thì báo chuông
    người lập (nếu người lập khác người xác nhận); phiếu gửi thì báo thêm người nhận hàng ở kho đến.
    `lines` (ô *Thực xuất*, luật 37): phiếu xuất, phiếu chuyển do kho đi xác nhận; ghi số trong cùng giao dịch xác nhận,
    không cần `stock_doc.write`; bấm lại sau cảnh báo phải gửi lại `lines`.
    Phiếu nhập nháp ở kho vật lý (plan 261216 mục 2.3): máy xếp từng dòng vào kho con, tách thành nhiều phiếu (phiếu gốc giữ nhóm
    của dòng đầu) và xác nhận cả nhóm trong một giao dịch; một phiếu bị chặn thì không phiếu nào vào sổ, phiếu gốc giữ nguyên.
    Trả thêm `group_doc_ids` (phiếu gốc đứng đầu) khi đã xác nhận.
    Lô máy chọn (08 mục 4.1): lô không còn đủ thì máy chia lại trước khi xác nhận. Đã chia lại thì `acknowledged` không tính (R3):
    còn cảnh báo thì 200 `posted = false`, `warnings` mới, `lots_reassigned = true`; bấm lại lần nữa mới ghi sổ.
    """
    doc = _load(db, doc_id, user, "approve")
    code, company_id = doc.code, doc.company_id
    split = receipt_split_service.needs_split(db, doc)
    actual = {ln.line_id: (ln.qty, ln.entry_qty) for ln in data.lines} if data.lines else None
    #  Đọc người dùng TRƯỚC commit (bản rà phần A, C1): sau commit đọc `user.id` là một câu SELECT, ở MySQL lập ảnh đọc trước khóa.
    actor_id, may_backdate = user.id, _may_backdate(db, user)
    relotted = False
    if actual is None:
        #  08 mục 4.1 (luật tạm): dòng máy chọn lô mà lô không còn đủ thì chia lại theo tồn mới nhất, ghi cùng lần commit dưới
        #  đây (phiếu vẫn là nháp nếu xác nhận bị chặn). Có ô *Thực xuất* thì không chia lại: số gửi lên trỏ đúng id dòng đang có.
        relotted = lot_service.refresh_auto_lots(db, doc_id)
    #  R3 (rà mã lô cụm A, B): máy vừa chia lại thì lô đã khác lúc người xác nhận đọc cảnh báo; không coi là đã đọc, để cảnh báo
    #  mới (vd luật 14 lô hết hạn) trả về hỏi lại. Không có cảnh báo nào thì vẫn ghi sổ như thường.
    acknowledged = data.acknowledged and not relotted
    db.commit()      # đóng giao dịch đọc: hàm xác nhận phải bắt đầu ở một giao dịch mới để thấy dữ liệu mới nhất
    if split:
        result = receipt_split_service.split_and_post(db, doc_id, actor_id, acknowledged=acknowledged,
                                                      may_backdate=may_backdate, actual_qty=actual)
    else:
        result = posting_service.post_stock_doc(db, doc_id, actor_id, acknowledged=acknowledged,
                                                may_backdate=may_backdate, actual_qty=actual)
    _hide_stock(db, user, company_id, result)
    if result.errors:
        return _blocked(result)
    if not result.posted:
        body = {**result.as_dict(show_value=_can_see_value(db, user, doc_id)), "lots_reassigned": relotted}
        return success(body, "Máy vừa chia lại lô theo tồn mới; đọc cảnh báo rồi xác nhận lại" if relotted
                       else "Phiếu có cảnh báo, đọc rồi xác nhận lại")
    group_ids = list(result.doc_ids) if split else [doc_id]
    db.commit()
    #  bao-CR-810 (tài liệu Kho 03 mục 8.3, 8.7): phiếu theo ĐMH vừa cộng số nhận trong cùng giao dịch; sau commit chạy việc phụ
    #  của đơn và phần chờ. Nhóm phiếu nhập: mọi phiếu của nhóm.
    po_receipt_sync.after_doc_saved(db, po_receipt_sync.doc_po_ids(db, group_ids), user.id)
    #  phase-02 mục 12.3: phiếu một bước mở phiên duyệt sau khi đã commit; phiếu gửi đợi chuyến xong. Lỗi chỉ ghi log. Nhóm phiếu
    #  nhập: một phiên ở phiếu gốc (plan 261216 mục 7 điểm 8).
    approval_bridge.start_review(db, doc_id, actor_id)
    doc = _load(db, doc_id, user, "read")
    record(db, user.id, ENTITY, doc.id, "approve", f"Xác nhận phiếu, số chính thức {doc.doc_no}", doc_code=code)
    for child_id in group_ids[1:]:
        child = db.get(StockDoc, child_id)
        record(db, user.id, ENTITY, child_id, "approve", f"Tách từ phiếu {doc.doc_no} theo ngăn và xác nhận",
               doc_code=child.code if child is not None else "")
    show_value = _can_see_value(db, user, doc.id)
    payload = {**result.as_dict(show_value=show_value), "doc": _serialize(db, doc, user, show_value)}
    notify_service.notify_confirmed(db, doc_id, user, background_tasks)
    if transit_service.is_send_doc(doc):
        notify_service.notify_transit_incoming(db, doc_id, user, background_tasks)
    return success(payload, "Đã xác nhận phiếu")


@router.post("/docs/{doc_id}/cancel")
def cancel_stock_doc(doc_id: int, data: StockDocCancel, background_tasks: BackgroundTasks, db: Session = Depends(get_db),
                     user=Depends(require(ENTITY, "cancel"))):
    """Hủy một phiếu đã xác nhận: lập phiếu hủy ngược lại, xác nhận ngay; phiếu gốc chuyển đã hủy.

    Quyền `stock_doc.cancel` trong phạm vi; bắt buộc ghi lý do. Tồn sẽ âm hoặc tháng đã chốt: 400, phiếu gốc giữ nguyên.
    Hủy xong thì báo chuông người lập và người xác nhận phiếu gốc (trừ người hủy). Phiếu thuộc nhóm phiếu nhập tách theo kho con
    (plan 261216 mục 7 điểm 7): hủy cả nhóm trong một giao dịch; một phiếu không hủy được thì cả nhóm giữ nguyên.
    """
    doc = _load(db, doc_id, user, "cancel")
    code, on_date = doc.doc_no or doc.code, (doc.doc_date if data.use_original_date else None)
    company_id = doc.company_id
    #  phase-02 mục 11.5: phiếu đã đưa hàng vào kho con Hủy thì cần thêm `stock_scrap.cancel` theo công ty của phiếu.
    from_scrap = doc_service.needs_scrap_cancel(db, doc)
    if from_scrap and not (user_has_permission(db, user, "stock_scrap", "cancel") and get_scoped(
            db, StockDoc, "stock_scrap", doc.id, user, get_perm_profile(db, user), "cancel") is not None):
        raise HTTPException(403, "Phiếu đã đưa hàng vào kho Chờ hủy; chỉ người có quyền hủy phiếu chuyển hủy mới hủy được")
    actor_id = user.id           # trước commit (bản rà phần A, C1)
    group_ids = receipt_split_service.group_doc_ids(db, doc)
    db.commit()
    result = posting_service.cancel_stock_doc(db, doc_id, actor_id, data.reason, on_date)
    _hide_stock(db, user, company_id, result)
    if not result.posted:
        return _blocked(result)
    reversal_id, reversal_no = result.doc.id, result.doc.doc_no
    db.commit()
    po_receipt_sync.after_doc_saved(db, po_receipt_sync.doc_po_ids(db, group_ids), user.id)   # bao-CR-810: ĐMH trừ lại
    approval_bridge.close_review(db, doc_id, data.reason, actor_id)     # phase-02 mục 12.4: phiên đang chạy đóng bằng hàm hệ thống
    text = f"Hủy phiếu bằng phiếu hủy {reversal_no}" + (", đưa hàng ra khỏi kho Chờ hủy" if from_scrap else "")
    record(db, user.id, ENTITY, doc_id, "cancel", f"{text}: {data.reason}", doc_code=code)
    for member_id in group_ids:
        if member_id != doc_id:
            member = db.get(StockDoc, member_id)
            record(db, user.id, ENTITY, member_id, "cancel", f"Hủy cả nhóm theo phiếu {code}: {data.reason}"[:500],
                   doc_code=(member.doc_no or member.code) if member is not None else "")
    show_value = _can_see_value(db, user, reversal_id)
    reversal = _load(db, reversal_id, user, "read")
    payload = {**result.as_dict(show_value=show_value), "doc": _serialize(db, reversal, user, show_value)}
    notify_service.notify_cancelled(db, doc_id, user, reversal_no, data.reason, background_tasks)
    return success(payload, "Đã hủy phiếu")


@router.post("/receipt-route", response_model=None, responses={200: {"model": list[ReceiptRouteLineOut]}})
def route_receipt_lines(data: ReceiptRouteIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Kho con máy sẽ đưa từng dòng nhập vào, khi phiếu nhập đặt ở kho vật lý (plan 261216 mục 2.2). Không ghi gì.

    Quyền `stock_doc.create` (màn lập phiếu dùng để điền cột chỉ xem *Loại mã* và dòng gom trước khi lưu). Vào `ReceiptRouteIn
    {site_id, lines: [{product_id, condition, owner_type}]}`; ra danh sách `ReceiptRouteLineOut` cùng thứ tự dòng gửi lên:
    `warehouse_id`, tên, `sub_kind`, `uses_stock_ledger`, cùng `item_role`, `item_role_label`, `item_group` của mã (plan 261216
    rút gọn kho con mục 3.2: dòng dùng được mọi loại mã vào một ngăn); dòng không xếp được (kho vật lý thiếu kho con Lỗi / Chờ kiểm / Giữ hộ / Dùng được, mã không
    có) mang `error`, các ô kho null. `site_id` không phải kho vật lý (cấp 1, không phải Đang vận chuyển): 400. Phạm vi: grant
    rộng theo `company_id` (không gửi thì công ty của kho vật lý), grant *của mình* chỉ kho mình được giao; ngoài: 403.
    """
    from app.core.product_codes import ITEM_ROLE_LABELS, ItemRole
    from app.modules.catalog.model import Warehouse
    from app.modules.product.model import Product

    from .warehouse_tree import is_physical_site, route_receipt_line

    from .scope_guard import is_warehouse_allowed

    site = db.get(Warehouse, data.site_id)
    if not is_physical_site(site):
        raise HTTPException(400, "Kho chọn không phải kho vật lý")
    company_id = data.company_id if data.company_id is not None else int(site.company_id or 0)
    if not is_warehouse_allowed(db, user, company_id, site.id, "create"):
        #  Bản rà gói A mục 2: cùng luật lập phiếu và *Lần nhận mới*; phạm vi *của mình* chỉ hỏi kho mình.
        raise HTTPException(403, "Kho nhận không thuộc kho bạn được giao")
    ids = {line.product_id for line in data.lines}
    products = {p.id: p for p in db.query(Product).filter(Product.id.in_(ids)).all()} if ids else {}
    out = []
    for index, line in enumerate(data.lines):
        row = {"index": index, "product_id": line.product_id}
        product = products.get(line.product_id)
        if product is not None:
            role = int(product.item_role or 0)
            try:
                role_label = ITEM_ROLE_LABELS.get(ItemRole(role), "")
            except ValueError:
                role_label = ""
            row.update({"item_role": role, "item_role_label": role_label, "item_group": (product.item_group or "").strip()})
        if product is None:
            out.append({**row, "error": "Mã hàng không tồn tại"})
            continue
        try:
            sub = route_receipt_line(db, site.id, product, line.condition, line.owner_type)
        except HTTPException as exc:
            out.append({**row, "error": str(exc.detail)})
            continue
        out.append({**row, "warehouse_id": sub.id, "warehouse_code": sub.code or "", "warehouse_name": sub.name or "",
                    "sub_kind": int(sub.sub_kind or 0), "uses_stock_ledger": bool(sub.uses_stock_ledger)})
    return success([ReceiptRouteLineOut(**r).model_dump() for r in out])


# ════════════════ phase-02 (bao-CR-810): khung đường của bước 0 — đúng quyền, đúng phạm vi, đúng kiểu vào / ra; chưa logic ════════════════

@router.post("/docs/scrap-draft", response_model=None)
def create_scrap_draft(data: ScrapDraftIn, background_tasks: BackgroundTasks, db: Session = Depends(get_db),
                       user=Depends(require(ENTITY, "create"))):
    """Chuyển hủy nhanh: lập một phiếu chuyển dạng hủy NHÁP từ các dòng tồn đã chọn của một kho con (phase-02 mục 11.3).

    Quyền `stock_doc.create` trong phạm vi (thủ kho chỉ ở kho mình). Vào `ScrapDraftIn`; ra phiếu nháp vừa lập (dạng
    `GET /docs/{id}`), loại nhập xuất *Chuyển chờ hủy* (`CHUYEN_HUY`), kho nhận là kho con Hủy cùng kho vật lý. Không tự xác
    nhận: chuông báo người xác nhận. Lỗi 400: kho con đi là Hủy, Giữ hộ hoặc kho hệ thống; kho vật lý không có kho con Hủy;
    `to_sub_id` không phải kho con Hủy cùng kho vật lý; hàng không phải của mình; vượt tồn (kiểm sau khi tra phạm vi); thiếu lý
    do: 422.
    """
    from . import scrap_service

    try:
        doc = scrap_service.create_draft(db, data, user.id)
    except HTTPException:
        db.rollback()
        raise
    _ensure_in_scope(db, doc, user, "create")
    try:
        scrap_service.check_stock(db, doc)
    except HTTPException:
        db.rollback()
        raise
    db.commit()
    db.refresh(doc)
    record(db, user.id, ENTITY, doc.id, "create", f"Chuyển hủy nhanh: {data.note}"[:500], doc_code=doc.code)
    payload = _serialize(db, doc, user, _can_see_value(db, user, doc.id))
    notify_service.notify_pending_confirmation(db, payload["id"], user, background_tasks)
    return success(payload, "Đã lập phiếu chuyển hủy nháp", 201)


@router.post("/docs/{doc_id}/receive", response_model=None,
             responses={200: {"model": TransitReceiveOut}})
def receive_transit_doc(doc_id: int, data: TransitReceiveIn, background_tasks: BackgroundTasks, db: Session = Depends(get_db),
                        user=Depends(require(ENTITY, "approve"))):
    """Nhận hàng của một phiếu gửi đã xác nhận (chuyển hai bước, phase-02 mục 6, 8).

    Quyền `stock_doc.approve`; thủ kho kho đến hoặc grant rộng thấy phiếu gửi. Vào `TransitReceiveIn`: mỗi dòng gửi số nhận
    dùng được (vào `to_sub_id`), số nhận lỗi (vào kho con Lỗi của kho đến) và cách xử lý phần còn thiếu (`TransitShortageAction`,
    bắt buộc khi còn thiếu). Máy lập phiếu nhận (mã 4), phiếu xuất hao hụt và xác nhận ngay trong một giao dịch. Ra
    `TransitReceiveOut {docs[], warnings[], send}`. Lỗi 400 / 403 / 409 theo bảng mục 6.
    """
    from . import transit_receive_service

    send = _load(db, doc_id, user, "read")
    chain = rules.production_chain_block(db, send)    # phiếu gửi do Sản xuất sinh: Sản xuất tự nhận (receipt_sync)
    if chain:
        raise HTTPException(400, chain)
    why = scope_guard.get_receive_error(db, send, user)
    if why:
        raise HTTPException(403, why)
    code, company_id = send.doc_no or send.code, send.company_id
    actor_id, may_backdate = user.id, _may_backdate(db, user)     # trước commit (bản rà phần A, C1)
    db.commit()      # giao dịch mới: câu đầu tiên là khóa đầu phiếu gửi (mục 6 bước 2)
    result = transit_receive_service.receive(db, doc_id, data, actor_id, may_backdate=may_backdate)
    if not result.posted:
        blocked = posting_service.PostResult(posted=False, errors=result.errors, warnings=result.warnings)
        _hide_stock(db, user, company_id, blocked)
        return _blocked(blocked)
    created = [(d.id, d.doc_no or d.code, int(d.doc_type), int(d.transfer_kind or 0)) for d in result.docs]
    db.commit()
    if result.finished:      # phase-02 mục 12.2: chuyến xong thì mở một phiên gắn vào phiếu gửi; người nộp = người nhận lần cuối
        approval_bridge.start_review(db, doc_id, actor_id)
    record(db, user.id, ENTITY, doc_id, "approve", result.summary[:500], doc_code=code)
    for doc_id_new, number, _, _ in created:
        record(db, user.id, ENTITY, doc_id_new, "approve", f"Nhận hàng của phiếu gửi {code}", doc_code=number)
    if result.has_shortage:
        notify_service.notify_transit_shortage(db, doc_id, user, result.summary, background_tasks)
    send = db.get(StockDoc, doc_id)
    show_value = _can_see_value(db, user, doc_id)
    payload = {"docs": [{"id": i, "doc_no": n, "doc_type": t, "transfer_kind": k} for i, n, t, k in created],
               "warnings": [i.as_dict(show_value=show_value) for i in result.warnings],   # D18: câu có tiền
               "send": transit_service.transit_block(db, send, user)}
    return success(payload, "Đã nhận hàng")


@router.post("/docs/{doc_id}/start-review", response_model=None, responses={200: {"model": ReviewBlockOut}})
def start_stock_doc_review(doc_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Gửi kiểm duyệt lại: mở phiên duyệt cho phiếu đã xác nhận khi phiên mới nhất không còn chạy (phase-02 mục 12.3).

    Quyền `stock_doc.read`, phiếu được gọi phải đọc được; quyền gửi lại do `approval_bridge.may_restart` quyết. Phiếu nhận / phiếu hao hụt của chuyến mở phiên của phiếu gửi.
    Luật chung với nút (`approval_bridge.may_restart`, xét trên phiếu mang phiên): người nộp phiên mới nhất hoặc người có
    `stock_doc.approve` phủ phiếu mang phiên; không đạt: 403. Ra khối `review` mới (`ReviewBlockOut`) dựng theo phiếu được
    gọi (giữ `send_doc_id`). Lỗi 400: công tắc duyệt phiếu kho đang tắt; phiếu chưa xác nhận hoặc đã hủy; phiếu ghi nhận nội
    bộ, phiếu hủy; chuyến chưa nhận xong; đã có phiên đang chạy; phiên mới nhất đã duyệt / từ chối mà dữ liệu chưa đổi; không
    luồng nào khớp.
    """
    doc = _load(db, doc_id, user, "read")
    target = approval_bridge.review_target(db, doc)
    if not approval_bridge.may_restart(db, target, user):
        raise HTTPException(403, approval_bridge.NOT_RESTARTER)
    actor_id = user.id
    approval_bridge.open_review(db, target, actor_id)
    record(db, actor_id, ENTITY, target.id, "approve", "Gửi kiểm duyệt lại", doc_code=target.doc_no or target.code)
    return success(approval_bridge.review_block(db, doc, user), "Đã gửi kiểm duyệt")


@router.get("/docs/{doc_id}/print", response_model=None, responses={200: {"model": StockDocPrintOut}})
def get_stock_doc_print(doc_id: int,
                        template: int | None = Query(None, description="`StockPrintTemplate`; trống: mẫu mở sẵn theo loại phiếu",
                                                     json_schema_extra={"enum": [int(t) for t in StockPrintTemplate]}),
                        show_value: bool | None = None, db: Session = Depends(get_db),
                        user=Depends(require(ENTITY, "print"))):
    """Dữ liệu in một phiếu kho theo mẫu (phase-02 mục 13.9).

    Quyền `stock_doc.print`, phiếu trong phạm vi (ngoài phạm vi: 404). `template` là `StockPrintTemplate` (trống: mẫu mở sẵn
    theo loại phiếu, mục 13.2; mẫu không được đổi sang: 400); `show_value` theo công tắc *In giá* (người thiếu `stock_value.read`
    không bao giờ có ô tiền). Ra `StockDocPrintOut`; máy chủ luôn gửi đủ tên, ảnh, giờ, chế độ in do giao diện áp. Dựng ở
    `print_service.build_print`.
    """
    doc = _load(db, doc_id, user, "print")     # tra phạm vi trước (bản rà hợp đồng G5): ngoài phạm vi luôn 404
    if template is not None and template not in {int(t) for t in StockPrintTemplate}:
        raise HTTPException(400, "Mẫu in không có")
    from . import print_service

    data = print_service.build_print(db, doc, template, show_value, value_allowed=_can_see_value(db, user, doc.id))
    return success(StockDocPrintOut(**data).model_dump(mode="json"))

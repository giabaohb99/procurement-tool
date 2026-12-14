"""Đường API kho lõi (QLSX đợt đầu, kế hoạch 261128 P3): loại giao dịch kho và phiếu kho.

- Loại giao dịch: danh mục dùng chung, gác bằng khóa `warehouse` (danh mục Kho, PUBLIC) — xem bằng `read`, thêm / sửa bằng
  `create` / `write`; loại đã có dòng sổ hay phiếu thì không xóa, chỉ ngưng dùng.
- Phiếu kho: khóa `stock_doc`, phạm vi công ty / phòng ban / người lập. Lập + sửa nháp (`create` / `write`), trình (người lập),
  duyệt / trả lại / từ chối (`approve` — người duyệt được chọn, kể cả người lập tự chọn mình khi có quyền duyệt, hoặc người có quyền
  duyệt mà phạm vi phủ phiếu), ghi sổ phiếu đã duyệt (`write` trong phạm vi — Điều phối kho), hủy phiếu chưa ghi sổ (`cancel` hoặc người lập). Đọc
  một phiếu qua `get_scoped`; người duyệt được chọn đọc được phiếu mình được giao dù phạm vi không phủ.
- Thiếu tồn theo công ty: `GET /{id}/availability` (gợi ý công ty cùng kho có hàng), `POST /{id}/company-transfer` lập phiếu
  chuyển công ty nháp cho phần thiếu.
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import case
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require, user_has_permission
from app.core.base_controller import apply_filters, apply_sort_from_request, pagination
from app.core.crud import make_crud_router
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped
from app.core.stock_codes import DOC_STATUS_RANK
from app.modules.decision_log.service import list_decisions

from . import service
from .model import StockDoc, StockTxnType
from . import approval_bridge, approver_picker
from .schema import (CancelIn, CompanyTransferIn, ReasonIn, StockDocCreate, StockDocUpdate, StockTxnTypeCreate,
                     StockTxnTypeOut, StockTxnTypeUpdate)

ENTITY = service.ENTITY


def _block_delete_txn_type(db: Session, obj: StockTxnType) -> None:
    from app.modules.inventory.model import InventoryMove

    used = (db.query(InventoryMove.id).filter(InventoryMove.txn_type_id == obj.id).first()
            or db.query(StockDoc.id).filter(StockDoc.txn_type_id == obj.id).first())
    if used:
        raise HTTPException(400, f"Loại giao dịch {obj.name} đã có phiếu / dòng sổ dùng, chỉ ngưng dùng được, không xóa")


txn_type_router = make_crud_router(
    "/api/stock-txn-types", "warehouse", StockTxnType, StockTxnTypeCreate, StockTxnTypeUpdate, StockTxnTypeOut,
    ["code", "name", "direction", "bucket", "txn_group", "is_active", "is_company_transfer"], unique_field="code", code_prefix=None,
    audit_entity="stock_txn_type", csv_import=False, before_delete=_block_delete_txn_type,
    csv_headers={"id": "ID", "code": "Mã", "name": "Loại giao dịch", "direction": "Chiều", "bucket": "Nhóm tồn",
                 "txn_group": "Nhóm", "description": "Diễn giải", "source": "Nguồn"})

router = APIRouter(prefix="/api/stock-docs", tags=["stock_doc"])
#  Cột Trạng thái xếp theo DÒNG ĐỜI (luật duoc-CR-744): số mã 4–6 cấp sau nên xếp theo số là sai thứ tự.
_SORT_ALLOW = {"status": case(*[(StockDoc.status == int(k), rank) for k, rank in DOC_STATUS_RANK.items()], else_=99)}
FILTERABLE = ["status", "txn_type_id", "company_id", "from_warehouse_code", "to_warehouse_code", "brand_code",
              "created_by"]


def _load(db: Session, doc_id: int, user, action: str = "read") -> StockDoc:
    doc = get_scoped(db, StockDoc, ENTITY, doc_id, user, get_perm_profile(db, user), action)
    if doc is None and action in ("read", "approve"):
        #  Người duyệt được chọn đọc / duyệt được phiếu mình được giao dù phạm vi không phủ (như đặt xe).
        picked = db.get(StockDoc, doc_id)
        if picked is not None and not picked.is_deleted and picked.approver_user_id == user.id:
            doc = picked
    if doc is None:
        raise HTTPException(404, "Không tìm thấy phiếu kho")
    return doc


def _ensure_requester(db: Session, doc: StockDoc, user) -> None:
    if doc.created_by != user.id and not user_has_permission(db, user, ENTITY, "write"):
        raise HTTPException(403, "Chỉ người lập phiếu mới trình duyệt được")


def _done(db: Session, doc: StockDoc, user, action: str, message: str):
    record(db, user.id, ENTITY, doc.id, action, message, doc_code=doc.code, commit=False)
    db.commit()
    db.refresh(doc)
    return success(service.serialize(db, [doc], with_lines=True)[0], message)


@router.get("")
def list_stock_docs(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                    user=Depends(require(ENTITY, "read"))):
    """Danh sách phiếu kho trong phạm vi, mới nhất trước. `search` tìm theo số phiếu, lý do, người nhận."""
    query = db.query(StockDoc).filter(StockDoc.is_deleted.is_(False))
    query = apply_filters(query, StockDoc, request, FILTERABLE)
    keyword = (request.query_params.get("search") or "").strip()
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(StockDoc.code.like(like) | StockDoc.reason.like(like) | StockDoc.receiver.like(like))
    query = apply_scope(query, StockDoc, ENTITY, user, get_perm_profile(db, user))
    query = apply_sort_from_request(query, StockDoc, request, default=StockDoc.id.desc(), allow=_SORT_ALLOW)
    total = query.count()
    return success({"total": total, "items": service.serialize(db, query.offset(pg["offset"]).limit(pg["limit"]).all())})


@router.get("/pick-options")
def get_stock_doc_pick_options(db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Dữ liệu phần đầu phiếu kho: người lập (chụp từ tài khoản: họ tên, chức vụ, bộ phận, trưởng phòng), danh sách công ty,
    trưởng bộ phận / người liên hệ chọn được, người có quyền duyệt phiếu kho."""
    return success(approver_picker.pick_options(db, user))


@router.get("/{doc_id}")
def get_stock_doc(doc_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Một phiếu kho kèm dòng hàng. 404 khi không có hoặc ngoài phạm vi."""
    return success(service.serialize(db, [_load(db, doc_id, user)], with_lines=True)[0])


@router.post("")
def create_stock_doc(body: StockDocCreate, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Lập phiếu nháp. 400 khi loại giao dịch ngưng / là xuất theo đơn, thiếu kho theo chiều, kho hoặc mã không có trong danh
    mục, mã chi phí, sai phạm vi NL / BTP."""
    doc = service.create(db, body, user)
    return _done(db, doc, user, "create", f"Lập phiếu kho {doc.code}")


@router.patch("/{doc_id}")
def update_stock_doc(doc_id: int, body: StockDocUpdate, db: Session = Depends(get_db),
                     user=Depends(require(ENTITY, "write"))):
    """Sửa phiếu nháp (gửi `lines` là thay cả bộ dòng). 400 khi phiếu đã ghi sổ / đã hủy."""
    doc = _load(db, doc_id, user, "write")
    if "approver_user_id" in body.model_fields_set and body.approver_user_id:
        approver_picker.check_approver(db, body.approver_user_id)
    service.update(db, doc, body, user)
    return _done(db, doc, user, "update", f"Sửa phiếu kho {doc.code}")


@router.get("/{doc_id}/availability")
def get_stock_doc_availability(doc_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Tồn của công ty sở hữu ở kho xuất so với số cần xuất theo từng mã; mã thiếu kèm công ty cùng kho đang có hàng (gợi ý
    chuyển công ty). Phiếu không có chiều xuất trả `checked = false`."""
    return success(service.check_availability(db, _load(db, doc_id, user)))


@router.post("/{doc_id}/company-transfer")
def create_company_transfer(doc_id: int, body: CompanyTransferIn, db: Session = Depends(get_db),
                            user=Depends(require(ENTITY, "create"))):
    """Lập phiếu chuyển công ty NHÁP cho phần thiếu của phiếu xuất này, lấy từ `source_company_id` cùng kho; đơn giá mặc định
    bằng giá vốn công ty chuyển đi. 400 khi công ty đó không có hàng cho phần thiếu."""
    doc = _load(db, doc_id, user)
    new = service.create_company_transfer(db, doc, body.source_company_id, user)
    return _done(db, new, user, "create", f"Lập phiếu chuyển công ty {new.code} cho phiếu {doc.code}")


@router.post("/{doc_id}/submit")
def submit_stock_doc(doc_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Trình phiếu cho Trưởng bộ phận duyệt. 422 khi chưa chọn công ty / người duyệt, người duyệt không có quyền; 409 khi công ty sở hữu
    không đủ tồn để xuất (kèm gợi ý công ty cùng kho có hàng); 400 khi sửa giá chuyển công ty mà không ghi lý do."""
    doc = _load(db, doc_id, user, "write")
    _ensure_requester(db, doc, user)
    service.submit(db, doc, user)
    return _done(db, doc, user, "submit", f"Trình duyệt phiếu kho {doc.code}")


@router.post("/{doc_id}/approve")
def approve_stock_doc(doc_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "approve"))):
    """Duyệt một bước (khi chưa có luồng nhiều bước): người duyệt được chọn hoặc người có quyền duyệt trong phạm vi."""
    doc = _load(db, doc_id, user, "approve")
    approval_bridge.block_legacy_path(db, doc)
    service.approve(db, doc, user)
    return _done(db, doc, user, "approve", f"Duyệt phiếu kho {doc.code}")


@router.post("/{doc_id}/return")
def return_stock_doc(doc_id: int, body: ReasonIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "approve"))):
    """Trả lại người lập để sửa (bắt buộc lý do)."""
    doc = _load(db, doc_id, user, "approve")
    approval_bridge.block_legacy_path(db, doc)
    service.return_to_requester(db, doc, user, body.reason)
    return _done(db, doc, user, "return", f"Trả lại phiếu kho {doc.code}: {body.reason}")


@router.post("/{doc_id}/reject")
def reject_stock_doc(doc_id: int, body: ReasonIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "approve"))):
    """Từ chối: phiếu thành Đã hủy (bắt buộc lý do)."""
    doc = _load(db, doc_id, user, "approve")
    approval_bridge.block_legacy_path(db, doc)
    service.reject(db, doc, user, body.reason)
    return _done(db, doc, user, "reject", f"Từ chối phiếu kho {doc.code}: {body.reason}")


@router.post("/{doc_id}/post")
def post_stock_doc(doc_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Ghi sổ phiếu đã duyệt: ghi dòng sổ theo công ty, tính lại tồn, ghi sổ vết. 409 kèm danh sách dòng khi làm tồn âm của
    công ty xuất (không ghi gì)."""
    doc = _load(db, doc_id, user, "write")
    service.post(db, doc, user)
    return _done(db, doc, user, "post_stock_doc", f"Ghi sổ phiếu kho {doc.code}")


@router.post("/{doc_id}/cancel")
def cancel_stock_doc(doc_id: int, body: CancelIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Hủy phiếu chưa ghi sổ (nháp, trả lại, chờ duyệt, đã duyệt): người lập, hoặc người có quyền `cancel`."""
    doc = _load(db, doc_id, user)
    if doc.created_by != user.id and not user_has_permission(db, user, ENTITY, "cancel"):
        raise HTTPException(403, "Chỉ người lập hoặc người có quyền hủy mới hủy được phiếu")
    service.cancel(db, doc, user, body.reason)
    return _done(db, doc, user, "cancel", f"Hủy phiếu kho {doc.code}: {body.reason}")


@router.get("/{doc_id}/decisions")
def list_stock_doc_decisions(doc_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Sổ vết quyết định của phiếu kho: trình, duyệt, trả lại, từ chối, ghi sổ, hủy — kèm căn cứ."""
    _load(db, doc_id, user)
    return success(list_decisions(db, ENTITY, doc_id))


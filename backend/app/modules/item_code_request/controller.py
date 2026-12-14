"""Đường API phiếu khai mã mới có duyệt (QLSX đợt đầu, kế hoạch 261128 P2, CN-SX-03).

Khóa quyền `item_code_request`; phạm vi theo công ty / phòng ban / người khai (`SCOPE_FIELDS`). Đọc một phiếu luôn qua
`get_scoped`. Người khai sửa phiếu nháp của mình; người có `approve` duyệt / trả lại (không tự duyệt phiếu mình khai);
Kế toán (`write`) ghi mã MISA cho phiếu đã duyệt, hệ kích hoạt mã ngay lúc đó. Mỗi bước ghi sổ vết quyết định.
"""
import io

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require
from app.core.base_controller import apply_filters, apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.item_master_codes import ItemCodeRequestStatus as S
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped
from app.modules.decision_log.service import list_decisions

from . import service
from .model import ItemCodeRequest
from .schema import ItemCodeRequestCreate, ItemCodeRequestOut, ItemCodeRequestUpdate, MisaCodeIn, ReasonIn

ENTITY = service.ENTITY
FILTERABLE = ["status", "code_type_id", "reason_kind", "department_id", "company_id", "created_by"]

router = APIRouter(prefix="/api/item-code-requests", tags=["item_code_request"])


def _out(db: Session, obj: ItemCodeRequest) -> dict:
    return service.enrich(db, [ItemCodeRequestOut.model_validate(obj).model_dump()])[0]


def _load(db: Session, rid: int, user, action: str = "read") -> ItemCodeRequest:
    obj = get_scoped(db, ItemCodeRequest, ENTITY, rid, user, get_perm_profile(db, user), action)
    if obj is None:
        raise HTTPException(404, "Không tìm thấy phiếu khai mã")
    return obj


def _done(db: Session, obj: ItemCodeRequest, user, action: str, message: str):
    record(db, user.id, ENTITY, obj.id, action, message, doc_code=obj.code, commit=False)
    db.commit()
    db.refresh(obj)
    return success(_out(db, obj), message)


@router.get("")
def list_item_code_requests(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                            user=Depends(require(ENTITY, "read"))):
    """Danh sách phiếu khai mã mới trong phạm vi người xem, mới nhất trước.

    Lọc trần theo `status`, `code_type_id`, `reason_kind`, `department_id`, `company_id`, `created_by`; `search` tìm theo số
    phiếu, tên, mã MISA, mã gợi ý.
    """
    query = db.query(ItemCodeRequest).filter(ItemCodeRequest.is_deleted.is_(False))
    query = apply_filters(query, ItemCodeRequest, request, FILTERABLE)
    keyword = (request.query_params.get("search") or "").strip()
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(ItemCodeRequest.code.like(like) | ItemCodeRequest.name.like(like)
                             | ItemCodeRequest.misa_code.like(like) | ItemCodeRequest.proposed_code.like(like))
    query = apply_scope(query, ItemCodeRequest, ENTITY, user, get_perm_profile(db, user))
    query = apply_sort_from_request(query, ItemCodeRequest, request, default=ItemCodeRequest.id.desc())
    total = query.count()
    rows = [ItemCodeRequestOut.model_validate(o).model_dump() for o in query.offset(pg["offset"]).limit(pg["limit"])]
    return success({"total": total, "items": service.enrich(db, rows)})


@router.get("/export/misa")
def export_for_misa(request: Request, db: Session = Depends(get_db), user=Depends(require(ENTITY, "export"))):
    """Xuất Excel các phiếu Chờ mã MISA trong phạm vi để Kế toán tạo mã trên MISA (mã gợi ý, tên, tên hóa đơn, ĐVT)."""
    from openpyxl import Workbook

    query = (db.query(ItemCodeRequest).filter(ItemCodeRequest.is_deleted.is_(False),
                                              ItemCodeRequest.status == int(S.APPROVED)))
    query = apply_scope(query, ItemCodeRequest, ENTITY, user, get_perm_profile(db, user))
    rows = service.enrich(db, [ItemCodeRequestOut.model_validate(o).model_dump()
                               for o in query.order_by(ItemCodeRequest.id).limit(2000)])
    wb = Workbook()
    ws = wb.active
    ws.title = "Cho ma MISA"
    ws.append(["Số phiếu", "Loại mã", "Mã gợi ý", "Tên", "Tên trên hóa đơn", "ĐVT", "Mã HH", "Người khai"])
    for r in rows:
        ws.append([r["code"], r["code_type_code"], r["proposed_code"], r["name"], r["invoice_name"], r["unit"],
                   r["hh_code"], r["requester_name"]])
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    record(db, user.id, ENTITY, 0, "export", f"Xuất {len(rows)} phiếu chờ mã MISA")
    return StreamingResponse(buf, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                             headers={"Content-Disposition": "attachment; filename=phieu-cho-ma-misa.xlsx"})


@router.get("/{rid}")
def get_item_code_request(rid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Một phiếu khai mã mới. 404 khi không có hoặc ngoài phạm vi."""
    return success(_out(db, _load(db, rid, user)))


@router.post("")
def create_item_code_request(body: ItemCodeRequestCreate, db: Session = Depends(get_db),
                             user=Depends(require(ENTITY, "create"))):
    """Lập phiếu nháp. 400 khi loại mã đã ngưng / quá hạn tạo mã; 422 khi giá trị thuộc tính sai kiểu."""
    obj = service.create(db, body, user)
    return _done(db, obj, user, "create", f"Lập phiếu khai mã {obj.code}: {obj.name}")


@router.patch("/{rid}")
def update_item_code_request(rid: int, body: ItemCodeRequestUpdate, db: Session = Depends(get_db),
                             user=Depends(require(ENTITY, "create"))):
    """Sửa phiếu nháp / bị trả lại — chỉ người khai (403 người khác, 400 phiếu đã gửi)."""
    obj = _load(db, rid, user)
    changed = service.update(db, obj, body, user)
    return _done(db, obj, user, "update", f"Sửa phiếu khai mã {obj.code}" + (f": {', '.join(changed)}" if changed else ""))


@router.post("/{rid}/submit")
def submit_item_code_request(rid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Gửi duyệt. 422 thiếu thuộc tính bắt buộc; 409 trùng bộ định danh với mã đã có."""
    obj = _load(db, rid, user)
    service.submit(db, obj, user)
    return _done(db, obj, user, "submit", f"Gửi duyệt phiếu khai mã {obj.code}")


@router.post("/{rid}/approve")
def approve_item_code_request(rid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "approve"))):
    """Duyệt một bước (khi chưa khai luồng duyệt). 400 khi phiếu đang chạy luồng nhiều bước hoặc người duyệt là người khai."""
    obj = _load(db, rid, user)
    service.approve(db, obj, user)
    return _done(db, obj, user, "approve", f"Duyệt phiếu khai mã {obj.code}")


@router.post("/{rid}/return")
def return_item_code_request(rid: int, body: ReasonIn, db: Session = Depends(get_db),
                             user=Depends(require(ENTITY, "approve"))):
    """Trả lại người khai để sửa. Bắt buộc lý do (400)."""
    obj = _load(db, rid, user)
    service.return_to_requester(db, obj, user, body.reason)
    return _done(db, obj, user, "return", f"Trả lại phiếu khai mã {obj.code}: {body.reason}")


@router.post("/{rid}/cancel")
def cancel_item_code_request(rid: int, body: ReasonIn, db: Session = Depends(get_db),
                             user=Depends(require(ENTITY, "read"))):
    """Hủy phiếu chưa kích hoạt: người khai hủy phiếu của mình, người khác cần quyền `cancel`. Bắt buộc lý do."""
    from app.core.auth import user_has_permission

    obj = _load(db, rid, user)
    if obj.created_by != user.id and not user_has_permission(db, user, ENTITY, "cancel"):
        raise HTTPException(403, "Chỉ người khai hoặc người có quyền hủy mới hủy được phiếu")
    service.cancel(db, obj, user, body.reason)
    return _done(db, obj, user, "cancel", f"Hủy phiếu khai mã {obj.code}: {body.reason}")


@router.post("/{rid}/misa")
def record_misa_code(rid: int, body: MisaCodeIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Kế toán ghi mã đã tạo trên MISA; hệ kích hoạt ngay (tạo mã hàng + thuộc tính).

    400 khi phiếu chưa duyệt hoặc mã sai tiền tố / mẫu của loại; 409 khi mã đã có trong danh mục hoặc trùng định danh.
    """
    obj = _load(db, rid, user, "write")
    product = service.record_misa_and_activate(db, obj, body.misa_code, user)
    record(db, user.id, "product", product.id, "create", f"Kích hoạt mã {product.code} từ phiếu {obj.code}",
           doc_code=product.code, commit=False)
    return _done(db, obj, user, "activate_item_code", f"Ghi mã MISA {product.code} và kích hoạt phiếu {obj.code}")


@router.get("/{rid}/decisions")
def list_item_code_request_decisions(rid: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Sổ vết quyết định của một phiếu khai mã: gửi duyệt, duyệt, trả lại, hủy, kích hoạt — kèm căn cứ và lý do."""
    _load(db, rid, user)
    return success(list_decisions(db, ENTITY, rid))

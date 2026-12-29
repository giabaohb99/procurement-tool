"""Đường API lô (bao-CR-810), thiết kế `doc/erp/kho/tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md` mục 4 và 7.2.

- `GET /lots`: gợi ý số lô, KHÔNG có số tồn. Chỉ lô đã có dòng sổ kho, hoặc lô do chính người gọi tạo (lô tạo dở của người khác
  không lộ ra). Quyền `stock_doc.read` hoặc `goods_receipt.write` (thủ kho ở màn Nhận hàng).
- `GET /lots/{id}`: một lô cho hộp chi tiết lô của KB05. Quyền `stock.read`.
- `POST /lots`: tìm hoặc tạo bằng `lot_service.ensure_lots`. Quyền `stock_doc.create` hoặc `goods_receipt.write`.
- `PATCH /lots/{id}`: sửa thông tin lô. Quyền `stock.write`, phạm vi phải phủ MỌI pháp nhân đang giữ tồn của lô (lô không có
  cột công ty, biên bản rà N9). Ghi nhật ký thao tác.
"""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict
from sqlalchemy import exists, func, not_, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require, require_any
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import scope_condition
from app.modules.company.model import Company
from app.modules.employee.field_limits import Str50, Str255
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from . import lot_service
from .model import StockBalance, StockLedger, StockLot
from .schema import DocDate, RefId

router = APIRouter(prefix="/api/stock", tags=["stock"])

LIST_LIMIT = 50


class LotCreateIn(BaseModel):
    product_id: RefId
    supplier_id: RefId | None = None
    lot_no: Str50
    mfg_date: DocDate | None = None
    exp_date: DocDate | None = None


class LotPatchIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    lot_no: Str50 | None = None
    supplier_id: RefId | None = None
    mfg_date: DocDate | None = None
    exp_date: DocDate | None = None
    cas_no: Str50 | None = None
    lab_note: Str255 | None = None
    is_usable: bool | None = None
    note: Str255 | None = None


def _out(lot: StockLot, supplier_names: dict | None = None) -> dict:
    return {"id": lot.id, "product_id": lot.product_id, "product_code": lot.product_code, "lot_no": lot.lot_no,
            "supplier_id": lot.supplier_id, "supplier_name": (supplier_names or {}).get(lot.supplier_id, ""),
            "mfg_date": lot.mfg_date, "exp_date": lot.exp_date, "cas_no": lot.cas_no, "lab_note": lot.lab_note,
            "is_usable": bool(lot.is_usable), "note": lot.note}


def _supplier_names(db: Session, lots: list[StockLot]) -> dict:
    ids = {lot.supplier_id for lot in lots if lot.supplier_id}
    return dict(db.query(Supplier.id, Supplier.name).filter(Supplier.id.in_(ids)).all()) if ids else {}


@router.get("/lots")
def list_lots(request: Request, db: Session = Depends(get_db),
              user=Depends(require_any(("stock_doc", "read"), ("goods_receipt", "write")))):
    """Gợi ý số lô của một mã (`product_id`, bắt buộc), lọc `q` theo số lô. Không có số tồn. Xếp hạn dùng gần trước, lô không hạn
    sau cùng. Tối đa 50 lô.

    `supplier_code` (tùy chọn, màn Nhận hàng theo ĐMH, G1 rà lô 21/12): chỉ lô của nhà cung cấp đó, đúng khóa lô của lần nhận
    (mã + nhà cung cấp của đơn + số lô); mã không có trong danh mục nhà cung cấp hoặc để trống thì lô không ghi nhà cung cấp."""
    raw = (request.query_params.get("product_id") or "").strip()
    if not raw.isdigit():
        raise HTTPException(400, "Thiếu mã hàng (product_id)")
    used = exists().where(StockLedger.lot_id == StockLot.id)
    query = db.query(StockLot).filter(StockLot.product_id == int(raw), or_(used, StockLot.created_by == user.id))
    if "supplier_code" in request.query_params:
        code = request.query_params["supplier_code"].strip()
        supplier_id = db.query(Supplier.id).filter(Supplier.code == code).scalar() if code else None
        query = query.filter(func.coalesce(StockLot.supplier_id, 0) == int(supplier_id or 0))
    keyword = (request.query_params.get("q") or "").strip()
    if keyword:
        from .search_text import contains

        query = query.filter(contains(StockLot.lot_no, keyword))
    lots = (query.order_by(StockLot.exp_date.is_(None), StockLot.exp_date, StockLot.id).limit(LIST_LIMIT).all())
    names = _supplier_names(db, lots)
    return success([_out(lot, names) for lot in lots])


@router.get("/lots/match")
def match_lots(request: Request, db: Session = Depends(get_db),
               user=Depends(require_any(("stock_doc", "create"), ("stock_doc", "write"), ("goods_receipt", "write")))):
    """Màn Lô hàng đợt 1 (Agent 3, plan mục 6): số lô vừa gõ ở ô Lô của dòng phiếu (`product_id`, `lot_no`, bắt buộc;
    `supplier_id` để màn biết lô nào đúng nơi làm ra của phiếu). Trả `exact[]` (cùng số, mọi nơi làm ra) và `similar[]` (gần
    giống, chỉ để nhắc), mỗi mục `{id, lot_no, supplier, exp_date, mfg_date}`. Màn gọi khi rời ô, không gọi từng phím. Cùng
    luật thấy lô với gợi ý số lô (`GET /lots`). A1 chọn A 29/12: liệt kê lô mọi kho nhưng chỉ cho người lập phiếu kho hoặc nhận
    hàng: ai nhập được số lô (`stock_doc.create`, `stock_doc.write`, `goods_receipt.write`); chỉ số lô, ngày, nơi làm ra,
    không thêm kho, công ty, số lượng."""
    from . import lot_service

    raw = (request.query_params.get("product_id") or "").strip()
    if not raw.isdigit():
        raise HTTPException(400, "Thiếu mã hàng (product_id)")
    visible = or_(exists().where(StockLedger.lot_id == StockLot.id), StockLot.created_by == user.id)
    return success(lot_service.match_lots(db, int(raw), request.query_params.get("lot_no") or "", visible))


@router.get("/lots/{lot_id}")
def get_lot(lot_id: int, db: Session = Depends(get_db), user=Depends(require("stock", "read"))):
    """Một lô cho hộp chi tiết lô mở từ KB05 (08 mục 3.5): đủ ô sửa được kèm tên mã, tên nơi làm ra. Quyền `stock.read` như KB05;
    lô không có công ty nên phạm vi theo dòng tồn / dòng sổ của lô (`visible_lot`, màn Lô hàng plan mục 9 chốt 4). 404: không có
    lô hoặc lô ngoài phạm vi.

    `first_doc_date` (quản theo lô đợt 1 M2): ngày phiếu sớm nhất của lô trong sổ kho, chỉ tính dòng sổ trong phạm vi `stock.read`
    của người gọi, để nút *Xem mọi phiếu của lô* mở KB02 từ đúng ngày đó; chưa có dòng nào người này thấy thì null."""
    from . import lot_list_service

    lot = lot_list_service.visible_lot(db, user, lot_id)
    name = db.query(Product.name).filter(Product.id == lot.product_id).scalar() or ""
    first = db.query(func.min(StockLedger.doc_date)).filter(StockLedger.lot_id == lot.id)
    cond = scope_condition(StockLedger, "stock", user, get_perm_profile(db, user), "read")
    if cond is not None:
        first = first.filter(cond)
    return success({**_out(lot, _supplier_names(db, [lot])), "product_name": name, "first_doc_date": first.scalar()})


# ── Màn Lô hàng đợt 1 (plan 261229-man-lo-hang-dot-1, hợp đồng mục 6): chỉ đọc, không tiền ─────────────────────────────


def _int(raw) -> int | None:
    raw = (raw or "").strip()
    return int(raw) if raw.isdigit() else None


def _date(params, key: str):
    raw = (params.get(key) or "").strip()
    if not raw:
        return None
    try:
        return date.fromisoformat(raw)
    except ValueError:
        raise HTTPException(400, f"Ngày {key} không hợp lệ, dạng YYYY-MM-DD") from None


@router.get("/lot-list")
def lot_list(request: Request, db: Session = Depends(get_db), user=Depends(require("stock", "read"))):
    """Danh sách lô: mỗi lô một dòng, bốn ô tổng theo đúng bộ lọc, phân trang ở máy chủ. Cùng phạm vi và cách tính tồn với KB05."""
    from . import lot_list_service

    p = request.query_params
    state = (p.get("state") or "").strip() or None
    if state is not None and state not in lot_list_service.STATES:
        raise HTTPException(400, "Tình trạng lọc không hợp lệ")
    return success(lot_list_service.lot_list(
        db, user, q=p.get("q") or "", warehouse_id=_int(p.get("warehouse_id")), company_id=_int(p.get("company_id")),
        supplier_id=_int(p.get("supplier_id")), product_id=_int(p.get("product_id")), state=state,
        include_empty=(p.get("include_empty") or "").lower() in ("1", "true", "yes"), sort=p.get("sort") or "exp_date",
        page=_int(p.get("page")) or 1, page_size=_int(p.get("page_size")) or 20,
        exp_from=_date(p, "exp_from"), exp_to=_date(p, "exp_to"), mfg_from=_date(p, "mfg_from"), mfg_to=_date(p, "mfg_to")))


@router.get("/lots/{lot_id}/detail")
def lot_detail(lot_id: int, db: Session = Depends(get_db), user=Depends(require("stock", "read"))):
    """Chi tiết một lô (thẻ Thông tin lô, Đang ở đâu). Lô ngoài phạm vi: 404."""
    from . import lot_list_service

    return success(lot_list_service.lot_detail(db, user, lot_list_service.visible_lot(db, user, lot_id)))


@router.get("/lots/{lot_id}/moves")
def lot_moves(lot_id: int, request: Request, db: Session = Depends(get_db), user=Depends(require("stock", "read"))):
    """Phiếu kho của lô, mặc định mới nhất trước, phân trang ở máy chủ, *Tồn sau* theo thứ tự thời gian đúng ở mọi trang. `sort`
    doc_date / doc_code / qty_in / qty_out (dấu trừ là giảm), `date_from`, `date_to`. Lô ngoài phạm vi: 404."""
    from . import lot_list_service

    lot = lot_list_service.visible_lot(db, user, lot_id)
    p = request.query_params
    return success(lot_list_service.lot_moves(db, user, lot, page=_int(p.get("page")) or 1,
                                              page_size=_int(p.get("page_size")) or 10, sort=p.get("sort") or "-doc_date",
                                              date_from=_date(p, "date_from"), date_to=_date(p, "date_to")))


@router.post("/lots")
def create_lot(data: LotCreateIn, db: Session = Depends(get_db),
               user=Depends(require_any(("stock_doc", "create"), ("goods_receipt", "write")))):
    """Tìm hoặc tạo một lô (cắt khoảng trắng, so không phân biệt hoa thường). Lô đã có thì chỉ điền ngày đang trống. Hạn dùng trống
    mà có ngày sản xuất và số ngày hạn dùng của mã thì máy tính. 404: mã hoặc nơi làm ra không có. 409: trùng khóa hai lần."""
    actor_id = user.id
    product = db.query(Product).filter(Product.id == data.product_id).first()
    if product is None:
        raise HTTPException(404, "Không tìm thấy mã hàng")
    if data.supplier_id is not None and db.query(Supplier.id).filter(Supplier.id == data.supplier_id).first() is None:
        raise HTTPException(404, "Không tìm thấy nơi làm ra lô")
    [lot] = lot_service.ensure_lots(db, product, data.supplier_id, [data.model_dump(include={"lot_no", "mfg_date", "exp_date"})],
                                    actor_id)
    return success(_out(lot, _supplier_names(db, [lot])), "Đã lưu lô")


def _check_lot_scope(db: Session, lot_id: int, user) -> None:
    """N9: lô không có công ty; người sửa phải có `stock.write` phủ mọi pháp nhân đang giữ tồn của lô."""
    cond = scope_condition(StockBalance, "stock", user, get_perm_profile(db, user), "write")
    if cond is None:
        return
    outside = (db.query(StockBalance.company_id)
               .filter(StockBalance.lot_id == lot_id, StockBalance.qty != 0, not_(cond)).first())
    if outside is not None:
        name = db.query(Company.name).filter(Company.id == outside[0]).scalar() or f"#{outside[0]}"
        raise HTTPException(403, f"Lô đang có hàng ở pháp nhân {name} ngoài phạm vi của bạn")


def _text(value) -> str:
    return "trống" if value in (None, "") else str(value)


@router.patch("/lots/{lot_id}")
def update_lot(lot_id: int, data: LotPatchIn, db: Session = Depends(get_db), user=Depends(require("stock", "write"))):
    """Sửa số lô, ngày sản xuất, hạn dùng, nơi làm ra, số CAS, ghi chú Lab, *dùng được*, ghi chú (08 mục 3.5).

    Đổi số lô thành số đã có (cùng mã, cùng nơi làm ra) thì 409 kèm hướng gộp bằng phiếu *Đổi lô, gộp lô*. Ghi một dòng nhật ký
    liệt kê từng ô đổi. 404: không có lô. 403: lô có hàng ở pháp nhân ngoài phạm vi `stock.write`.
    """
    actor_id = user.id
    lot = db.query(StockLot).filter(StockLot.id == lot_id).first()
    if lot is None:
        raise HTTPException(404, "Không tìm thấy lô")
    _check_lot_scope(db, lot.id, user)
    values = data.model_dump(exclude_unset=True)
    if "lot_no" in values:
        values["lot_no"] = lot_service.normalize_lot_no(values["lot_no"])
        if not values["lot_no"]:
            raise HTTPException(400, "Số lô không được để trống")
    if values.get("supplier_id") is not None and db.query(Supplier.id).filter(Supplier.id == values["supplier_id"]).first() is None:
        raise HTTPException(404, "Không tìm thấy nơi làm ra lô")
    new_no, new_supplier = values.get("lot_no", lot.lot_no), values.get("supplier_id", lot.supplier_id)
    if (new_no.lower(), new_supplier) != (lot.lot_no.lower(), lot.supplier_id):
        taken = (db.query(StockLot.id)
                 .filter(StockLot.product_id == lot.product_id, StockLot.id != lot.id,
                         func.coalesce(StockLot.supplier_id, 0) == int(new_supplier or 0),
                         func.lower(StockLot.lot_no) == new_no.lower()).first())
        if taken:
            raise HTTPException(409, f"Lô {new_no} đã có; gộp bằng phiếu Đổi lô, gộp lô")
    changes = []
    for key, value in values.items():
        if key in ("cas_no", "lab_note", "note") and value is None:
            value = ""
        if key == "is_usable" and value is None:
            continue
        old = getattr(lot, key)
        if old != value:
            changes.append(f"{key} {_text(old)} → {_text(value)}")
            setattr(lot, key, value)
    if changes:
        lot.updated_by = actor_id
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            raise HTTPException(409, f"Lô {new_no} đã có; gộp bằng phiếu Đổi lô, gộp lô") from None
        record(db, actor_id, "stock_lot", lot.id, "update", f"Sửa lô {lot.lot_no}: " + ", ".join(changes),
               doc_code=lot.lot_no)
    return success(_out(lot, _supplier_names(db, [lot])), "Đã lưu lô")

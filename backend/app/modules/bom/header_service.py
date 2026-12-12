"""Lập bản, sửa đầu phiếu, xóa nháp của định mức (duoc-CR-814, phase-01 mục 3.2; luật 6, 9, 11, 13, 15; plan quyết 12, 16).

Dữ liệu vào là `dict` các cột đã gửi (đường API đợt B gọi `model_dump(exclude_unset=True)`): khóa lạ thì 400. Mọi hàm ghi chạy
trong `bom_write_guard` (khóa tên), đọc khóa dòng cha, `flush_or_conflict`, `commit_or_conflict`, nhật ký SAU commit.
Kiểm *đang dùng* (nơi làm, công ty, đơn vị) CHỈ khi đặt mới / đổi giá trị (gửi lại nguyên giá trị cũ thì không kiểm, bẫy N2 của P2).
Bản đang hiệu lực không sửa tại chỗ: chỉ `note`, `valid_to`; bản hết hiệu lực: chỉ `note`. Bản thay (có `replaces_bom_id`) giữ nguyên
BỘ của bản bị thay (nơi làm, mục đích, công ty), đổi là 400 (quyết 12).
"""
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.crud import commit_or_conflict, flush_or_conflict
from app.core.row_locking import lock_row
from app.modules.catalog.model import Unit
from app.modules.company.model import Company
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from .common import NOT_FOUND, fresh_rows, lock_rows_exist, to_decimal, to_int
from .model import Bom, BomLine
from .write_guard import bom_write_guard, safe_record

CREATE_FIELDS = frozenset({"product_id", "code", "processor_id", "carton_qty", "box_qty", "base_qty", "base_unit_id", "density",
                           "purpose", "company_id", "valid_from", "valid_to", "note"})
EDIT_FIELDS = CREATE_FIELDS - {"product_id"}
ACTIVE_EDITABLE = frozenset({"note", "valid_to"})
RETIRED_EDITABLE = frozenset({"note"})
SET_COLUMNS = frozenset({"processor_id", "purpose", "company_id"})      # bộ của bản thay không đổi
MAX_CODE_TRIES = 20
LABELS = {"code": "mã định mức", "processor_id": "nơi làm", "carton_qty": "quy cách thùng", "box_qty": "quy cách hộp",
          "base_qty": "định mức cho bao nhiêu đơn vị", "base_unit_id": "đơn vị của định mức", "density": "tỷ trọng",
          "purpose": "mục đích", "company_id": "công ty", "valid_from": "ngày bắt đầu", "valid_to": "ngày kết thúc", "note": "ghi chú"}


def _normalize(fields: dict) -> dict:
    """Ép kiểu và kiểm dải từng cột có mặt (400 nêu tên cột)."""
    out = dict(fields)
    if "code" in out:
        code = (out["code"] or "").strip()
        if len(code) > 64:
            raise HTTPException(400, "Mã định mức tối đa 64 ký tự")
        out["code"] = code
    if "note" in out:
        out["note"] = (out["note"] or "").strip()
        if len(out["note"]) > 500:
            raise HTTPException(400, "Ghi chú tối đa 500 ký tự")
    for key in ("carton_qty", "box_qty"):
        if key in out:
            out[key] = to_int(out[key] if out[key] is not None else 0, LABELS[key], 0, 1_000_000)
    if "base_qty" in out:
        out["base_qty"] = to_decimal(out["base_qty"], LABELS["base_qty"], low=0, high=Decimal("99999999999999.9999"), places=4, strict_low=True)
        if out["base_qty"] is None:
            raise HTTPException(400, "Định mức phải cho một lượng đầu ra lớn hơn 0")
    if "density" in out:
        out["density"] = to_decimal(out["density"], "Tỷ trọng", low=0, high=Decimal("999999.9999"), places=4, strict_low=True)
    if "purpose" in out:
        out["purpose"] = to_int(out["purpose"], "Mục đích", 1, 2)
    if out.get("valid_from") and out.get("valid_to") and out["valid_to"] < out["valid_from"]:
        raise HTTPException(400, "Ngày kết thúc không được trước ngày bắt đầu")
    return out


def _check_references(db: Session, bom: Bom, changed: set[str], product: Product) -> None:
    """Kiểm các giá trị vừa đặt (nơi làm, công ty, đơn vị) và quan hệ mục đích - công ty trên TRẠNG THÁI SAU CÙNG."""
    if "processor_id" in changed and bom.processor_id is not None:
        sup = (fresh_rows(db, Supplier, Supplier.id == bom.processor_id) or [None])[0]
        if sup is None or not sup.is_processor:
            raise HTTPException(400, "Nơi làm phải là nhà cung cấp được đánh dấu nơi gia công")
        if not sup.is_active:
            raise HTTPException(400, "Nơi làm đã ngưng dùng")
    if "company_id" in changed and bom.company_id is not None:
        co = (fresh_rows(db, Company, Company.id == bom.company_id) or [None])[0]
        if co is None or not co.is_active:
            raise HTTPException(400, "Công ty không có hoặc đã ngưng dùng")
    if bom.purpose == bc.BomPurpose.TAX and bom.company_id is None:
        raise HTTPException(400, "Bản định mức thuế phải có công ty")
    if bom.purpose == bc.BomPurpose.INTERNAL and bom.company_id is not None:
        raise HTTPException(400, "Bản định mức nội bộ không có công ty")
    if "base_unit_id" in changed:
        unit = (fresh_rows(db, Unit, Unit.id == bom.base_unit_id) or [None])[0]
        if unit is None:
            raise HTTPException(400, "Đơn vị của định mức không có")
        if product.stock_unit_id:
            stock = (fresh_rows(db, Unit, Unit.id == product.stock_unit_id) or [None])[0]
            if stock is not None and stock.category != unit.category:
                raise HTTPException(400, "Đơn vị của định mức phải cùng nhóm với đơn vị tồn của mã được làm ra")


def _code_taken(db: Session, code: str, exclude_id: int | None = None) -> bool:
    #  MySQL: collation `utf8mb4_unicode_ci` đã không phân biệt hoa thường nên so thẳng để dùng được chỉ mục `uq_tab_bom_code`;
    #  SQLite (bộ kiểm) so phân biệt hoa thường nên phải `lower()`.
    same = Bom.code == code if db.get_bind().dialect.name == "mysql" else func.lower(Bom.code) == code.lower()
    stmt = select(Bom.id).where(same)
    if exclude_id:
        stmt = stmt.where(Bom.id != exclude_id)
    return db.execute(stmt.with_for_update(read=True)).first() is not None


def _next_code(db: Session, product_code: str, version_no: int) -> str:
    """`BDM_<mã>_<NN>`; trùng một mã đã có (gõ tay, mã cũ nạp vào) thì thử NN + 1, tối đa 20 lần rồi 409."""
    for step in range(MAX_CODE_TRIES):
        code = f"BDM_{product_code}_{version_no + step:02d}"
        if not _code_taken(db, code):
            return code
    raise HTTPException(409, "Không sinh được mã định mức không trùng, hãy nhập mã tay")


def next_version_no(db: Session, product_id: int) -> int:
    last = db.execute(select(func.max(Bom.version_no)).where(Bom.product_id == product_id).with_for_update()).scalar() or 0
    return int(last) + 1


def create_bom(db: Session, fields: dict, user_id: int) -> Bom:
    """Lập bản định mức NHÁP mới hẳn. Trả bản đã commit."""
    unknown = set(fields) - CREATE_FIELDS
    if unknown:
        raise HTTPException(400, "Cột không nhận: " + ", ".join(sorted(unknown)))
    if not fields.get("product_id"):
        raise HTTPException(400, "Thiếu mã được làm ra")
    data = _normalize(fields)
    with bom_write_guard(db):
        product = lock_row(db, Product, int(data["product_id"]), "Không tìm thấy mã được làm ra")
        if not product.is_active:
            raise HTTPException(400, "Mã được làm ra đã ngưng dùng")
        base_unit_id = data.get("base_unit_id") or product.stock_unit_id
        if not base_unit_id:
            raise HTTPException(400, "Mã chưa có đơn vị tồn, hãy chọn đơn vị của định mức")
        version_no = next_version_no(db, product.id)
        code = data.get("code") or ""
        if code and _code_taken(db, code):
            raise HTTPException(400, f"Mã định mức \"{code}\" đã có")
        bom = Bom(product_id=product.id, product_code=product.code, version_no=version_no, status=bc.BomStatus.DRAFT,
                  is_default=False, created_by=user_id, updated_by=user_id, base_unit_id=base_unit_id,
                  code=code or _next_code(db, product.code, version_no),
                  **{k: v for k, v in data.items() if k in EDIT_FIELDS and k not in ("code", "base_unit_id")})
        bom.purpose = data.get("purpose", bc.BomPurpose.INTERNAL)
        bom.base_qty = data.get("base_qty", 1)
        db.add(bom)
        _check_references(db, bom, set(data) | {"base_unit_id", "processor_id", "company_id"}, product)
        flush_or_conflict(db, "Mã định mức đã có hoặc mã sản phẩm vừa bị xóa")
        commit_or_conflict(db, "Mã định mức đã có hoặc mã sản phẩm vừa bị xóa")
    safe_record(db, user_id, bom.id, "bom_status", f"Lập bản định mức nháp {bom.code}")
    return bom


def update_header(db: Session, bom_id: int, fields: dict, user_id: int) -> Bom:
    """Sửa đầu phiếu theo trạng thái (xem docstring tệp). Chỉ cột THAY ĐỔI THẬT mới tính vào luật khóa."""
    unknown = set(fields) - EDIT_FIELDS
    if unknown:
        raise HTTPException(400, "Cột không nhận hoặc không đổi được: " + ", ".join(sorted(unknown)))
    data = _normalize(fields)
    with bom_write_guard(db):
        bom = lock_row(db, Bom, bom_id, NOT_FOUND)
        changed = {k for k, v in data.items() if getattr(bom, k) != v}
        allowed = (ACTIVE_EDITABLE if bom.status == bc.BomStatus.ACTIVE else RETIRED_EDITABLE
                   if bom.status == bc.BomStatus.RETIRED else EDIT_FIELDS)
        blocked = sorted(changed - allowed)
        if blocked:
            names = ", ".join(LABELS[k] for k in blocked)
            raise HTTPException(400, f"Bản đang {'hiệu lực' if bom.status == bc.BomStatus.ACTIVE else 'hết hiệu lực'} "
                                     f"không sửa được: {names} (hãy lập bản thay)")
        if bom.replaces_bom_id and changed & SET_COLUMNS:
            raise HTTPException(400, "Bản thay giữ nguyên nơi làm, mục đích, công ty của bản bị thay; muốn đổi hãy lập bản mới hẳn")
        if not changed:
            db.rollback()
            return bom
        if "code" in changed and (not data["code"] or _code_taken(db, data["code"], bom.id)):
            raise HTTPException(400, "Mã định mức trống hoặc đã có")
        for key in changed:
            setattr(bom, key, data[key])
        bom.updated_by = user_id
        if bom.valid_from and bom.valid_to and bom.valid_to < bom.valid_from:
            raise HTTPException(400, "Ngày kết thúc không được trước ngày bắt đầu")
        product = lock_row(db, Product, bom.product_id, "Không tìm thấy mã được làm ra")
        _check_references(db, bom, changed, product)
        flush_or_conflict(db, "Mã định mức đã có hoặc dữ liệu vừa bị người khác đổi")
        commit_or_conflict(db, "Mã định mức đã có hoặc dữ liệu vừa bị người khác đổi")
    safe_record(db, user_id, bom.id, "bom_change", "Sửa đầu phiếu: " + ", ".join(LABELS[k] for k in sorted(changed)))
    return bom


def delete_draft(db: Session, bom_id: int, user_id: int) -> None:
    """Xóa bản NHÁP (1, 2); còn dòng nơi khác ghim bản này thì 400 nêu số dòng. Dòng của bản đi theo (ORM)."""
    with bom_write_guard(db):
        bom = lock_row(db, Bom, bom_id, NOT_FOUND)
        if bom.status not in (bc.BomStatus.DRAFT, bc.BomStatus.PENDING):
            raise HTTPException(400, "Chỉ xóa được bản nháp; bản đã hiệu lực thì cho hết hiệu lực")
        pinned = lock_rows_exist(db, BomLine, BomLine.component_bom_id == bom.id, BomLine.bom_id != bom.id)
        if pinned:
            raise HTTPException(400, f"Bản định mức đang được {pinned} dòng định mức ở nơi khác ghim, không xóa được")
        code = bom.code
        db.delete(bom)
        flush_or_conflict(db, "Bản định mức vừa được dùng ở nơi khác, không xóa được")
        commit_or_conflict(db, "Bản định mức vừa được dùng ở nơi khác, không xóa được")
    safe_record(db, user_id, bom_id, "bom_status", f"Xóa bản định mức nháp {code}")

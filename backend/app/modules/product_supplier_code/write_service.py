"""Thêm, sửa, xóa, đặt mặc định, ngưng, mở lại cặp mã nhà cung cấp (duoc-CR-815, tệp 01 mục 4.7, luật 22; plan mục 4.2, 4.3).

Thứ tự mọi đường ghi: khóa BỘ của cặp (`lock_pair_and_set`, mọi luồng cùng chiều theo `id`) -> kiểm -> ghi -> `flush_or_conflict` ->
`commit_or_conflict` -> `safe_record` (nhật ký SAU commit). Cấm `db.flush()` / `db.commit()` trần và `query.delete()` trong module.
Vòng đời: thêm = 1; duyệt 1 -> 2 (`approve_service`); ngưng 1 / 2 -> 3; mở lại 3 -> 1 (phải duyệt lại); xóa được ở mọi trạng thái.
Quyền (`product.write`, `product.approve`) và phạm vi do controller (đợt B) gác; service không đọc người dùng.
"""
from dataclasses import dataclass, field
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core import supplier_code_codes as sc
from app.core.crud import commit_or_conflict, flush_or_conflict
from app.modules.bom.common import fresh_rows
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from . import write_rules as wr
from .journal import safe_record, write_tx
from .model import ProductSupplierCode as Pair
from .unit_factor import collect_pair_warnings

MAX_STOP_NOTE = 200
PAIR_CLASH = "Cặp mã vừa bị người khác đổi hoặc trùng cặp khác, tải lại rồi thử lại"


@dataclass
class PairResult:
    """Kết quả một lần ghi: cặp, cảnh báo lúc ghi (không lưu), câu trả, có ghi gì không."""

    pair: Pair
    warnings: list[dict] = field(default_factory=list)
    message: str = ""
    changed: bool = True


def _label(db: Session, pair: Pair) -> str:
    sup = db.get(Supplier, pair.supplier_id)
    return f"{sup.code if sup else pair.supplier_id}: {pair.supplier_item_code or '(không mã)'}"


def _finish(db: Session, pair: Pair, user_id: int, summary: str, message: str = "") -> PairResult:
    """Sau commit: cảnh báo của cặp, nhật ký cấp mã. `summary` dựng TRƯỚC commit (xóa xong không đọc lại được)."""
    product_id = pair.product_id
    warnings = collect_pair_warnings(db, [pair]).get(pair.id, [])
    safe_record(db, user_id, product_id, summary)
    return PairResult(pair, warnings, message)


def create_pair(db: Session, fields: dict, user_id: int) -> PairResult:
    """Thêm cặp (trạng thái chờ duyệt). Dòng đầu chưa ngưng của bộ tự thành mặc định; trùng mã bên họ trong bộ thì 400."""
    data = wr.normalize_fields(fields, wr.CREATE_FIELDS)
    wr.require_item_code(data.get("supplier_item_code", ""))
    for key in ("product_id", "supplier_id"):
        if key not in data:
            raise HTTPException(400, "Thiếu mã sản phẩm hoặc nhà cung cấp")
    condition = data.get("stock_condition", 1)
    with write_tx(db):
        product = wr.get_usable_product(db, data["product_id"])
        supplier = wr.get_usable_supplier(db, data["supplier_id"])
        unit_id = data.get("supplier_unit_id")
        wr.check_unit_exists(db, unit_id)
        rows = wr.lock_set(db, product.id, supplier.id, condition)
        code = data.get("supplier_item_code", "")
        dup = wr.find_duplicate(rows, code)
        if dup is not None:
            raise HTTPException(400, f"Cặp mã này đã có (id {dup.id}): cùng mã bên họ, mã và tình trạng hàng")
        factor = wr.decide_factor(db, product.stock_unit_id, unit_id, data.get("conversion_factor"))
        pair = Pair(product_id=product.id, supplier_id=supplier.id, supplier_item_code=code,
                    supplier_item_name=data.get("supplier_item_name", ""), supplier_unit_id=unit_id, conversion_factor=factor,
                    stock_condition=condition, is_default=not any(r.status in sc.NOT_STOPPED for r in rows),
                    status=int(sc.SupplierCodeStatus.PENDING), note=data.get("note", ""), created_by=user_id, updated_by=user_id)
        db.add(pair)
        flush_or_conflict(db, PAIR_CLASH)
        summary = f"Thêm cặp mã {_label(db, pair)}"
        commit_or_conflict(db, PAIR_CLASH)
    return _finish(db, pair, user_id, summary)


def update_pair(db: Session, pair_id: int, fields: dict, user_id: int) -> PairResult:
    """Sửa cặp. Ô then chốt (mã bên họ, đơn vị, hệ số) đổi ở cặp ĐÃ DUYỆT thì cặp về chờ duyệt (quyết 6). Gửi y nguyên: không ghi."""
    data = wr.normalize_fields(fields, wr.EDIT_FIELDS)
    with write_tx(db):
        pair, rows = wr.lock_pair_and_set(db, pair_id)
        changed = {k for k, v in data.items() if getattr(pair, k) != v}
        if "supplier_unit_id" in changed and "conversion_factor" not in data:
            product = (fresh_rows(db, Product, Product.id == pair.product_id) or [None])[0]
            new_factor = wr.decide_factor(db, product.stock_unit_id if product else None, data["supplier_unit_id"], None,
                                          fallback=Decimal(pair.conversion_factor))
            data["conversion_factor"] = new_factor
            if pair.conversion_factor != new_factor:
                changed.add("conversion_factor")
        if not changed:
            db.rollback()
            return PairResult(pair, collect_pair_warnings(db, [pair]).get(pair.id, []), "Không có gì thay đổi", changed=False)
        if pair.status == sc.SupplierCodeStatus.STOPPED and changed & wr.KEY_FIELDS:
            raise HTTPException(400, "Cặp đã ngưng dùng: mở lại rồi mới sửa mã bên họ, đơn vị hay hệ số (chỉ sửa được tên bên họ, ghi chú)")
        if "supplier_unit_id" in changed:
            wr.check_unit_exists(db, data["supplier_unit_id"])
        if "supplier_item_code" in changed:
            wr.require_item_code(data["supplier_item_code"])      # cặp cũ đang trống mà không đụng ô này thì vẫn sửa ô khác được
            dup = wr.find_duplicate(rows, data["supplier_item_code"], exclude_id=pair.id)
            if dup is not None:
                raise HTTPException(400, f"Cặp mã này đã có (id {dup.id}): cùng mã bên họ, mã và tình trạng hàng")
        reset = pair.status == sc.SupplierCodeStatus.APPROVED and bool(changed & wr.KEY_FIELDS)
        for key in changed:
            setattr(pair, key, data[key])
        message = ""
        if reset:
            pair.status, pair.approved_at, pair.approved_by = int(sc.SupplierCodeStatus.PENDING), None, None
            message = "Cặp đã về chờ duyệt vì đổi mã bên họ, đơn vị hoặc hệ số"
        pair.updated_by = user_id
        flush_or_conflict(db, PAIR_CLASH)
        summary = f"Sửa cặp mã {_label(db, pair)}" + (" (về chờ duyệt)" if reset else "")
        commit_or_conflict(db, PAIR_CLASH)
    return _finish(db, pair, user_id, summary, message)


def delete_pair(db: Session, pair_id: int, user_id: int) -> None:
    """Xóa cặp ở mọi trạng thái (không bảng nào trỏ vào). Dòng mặc định bị xóa thì dòng kế tiếp của bộ nhận cờ."""
    with write_tx(db):
        pair, _rows = wr.lock_pair_and_set(db, pair_id)
        product_id, supplier_id, condition, was_default = pair.product_id, pair.supplier_id, pair.stock_condition, pair.is_default
        summary = f"Xóa cặp mã {_label(db, pair)}"
        db.delete(pair)
        flush_or_conflict(db, PAIR_CLASH)
        if was_default:
            wr.promote_next_default(db, product_id, supplier_id, condition)
        commit_or_conflict(db, PAIR_CLASH)
    safe_record(db, user_id, product_id, summary)


def set_default(db: Session, pair_id: int, user_id: int) -> PairResult:
    """Đặt cặp chưa ngưng làm mặc định của bộ: cờ cũ bỏ trước và `flush`, rồi mới đặt cờ mới (khóa duy nhất)."""
    with write_tx(db):
        pair, rows = wr.lock_pair_and_set(db, pair_id)
        if pair.status == sc.SupplierCodeStatus.STOPPED:
            raise HTTPException(400, "Cặp đã ngưng dùng, không đặt làm mặc định được")
        if pair.is_default:
            db.rollback()
            return PairResult(pair, message="Cặp đã là mặc định", changed=False)
        for other in rows:
            if other.id != pair.id and other.is_default:
                other.is_default, other.updated_by = False, user_id
        flush_or_conflict(db, PAIR_CLASH)
        pair.is_default, pair.updated_by = True, user_id
        flush_or_conflict(db, PAIR_CLASH)
        summary = f"Đặt mặc định cặp mã {_label(db, pair)}"
        commit_or_conflict(db, PAIR_CLASH)
    return _finish(db, pair, user_id, summary)


def stop_pair(db: Session, pair_id: int, user_id: int, note: str = "") -> PairResult:
    """Ngưng cặp (1 hoặc 2 -> 3). Ghi chú ngưng tối đa 200 ký tự, chép vào ĐẦU `note`; ghép xong quá 500 thì 400, không tự cắt."""
    note = (note or "").strip()
    if len(note) > MAX_STOP_NOTE:
        raise HTTPException(400, f"Ghi chú ngưng tối đa {MAX_STOP_NOTE} ký tự")
    with write_tx(db):
        pair, _rows = wr.lock_pair_and_set(db, pair_id)                 # TRƯỚC khi sửa: đọc khóa làm mới đối tượng
        if pair.status == sc.SupplierCodeStatus.STOPPED:
            raise HTTPException(400, "Cặp đã ngưng dùng")
        if note:
            merged = f"Ngưng: {note}" + (f"\n{pair.note}" if pair.note else "")
            if len(merged) > wr.MAX_NOTE:
                raise HTTPException(400, f"Ghi chú sau khi ghép dài quá {wr.MAX_NOTE} ký tự, rút gọn ghi chú cũ hay ghi chú ngưng")
            pair.note = merged
        was_default = pair.is_default
        pair.status, pair.is_default, pair.updated_by = int(sc.SupplierCodeStatus.STOPPED), False, user_id
        flush_or_conflict(db, PAIR_CLASH)
        if was_default:
            wr.promote_next_default(db, pair.product_id, pair.supplier_id, pair.stock_condition)
        summary = f"Ngưng cặp mã {_label(db, pair)}"
        commit_or_conflict(db, PAIR_CLASH)
    return _finish(db, pair, user_id, summary)


def reopen_pair(db: Session, pair_id: int, user_id: int) -> PairResult:
    """Mở lại cặp ngưng (3 -> 1, phải duyệt lại). Mã ngưng hay nhà cung cấp ngưng thì 400 (như đặt mới). Bộ chưa có mặc định thì nhận cờ."""
    with write_tx(db):
        pair, rows = wr.lock_pair_and_set(db, pair_id)
        if pair.status != sc.SupplierCodeStatus.STOPPED:
            raise HTTPException(400, "Chỉ mở lại được cặp đã ngưng")
        wr.get_usable_product(db, pair.product_id)
        wr.get_usable_supplier(db, pair.supplier_id)
        pair.status, pair.approved_at, pair.approved_by, pair.updated_by = int(sc.SupplierCodeStatus.PENDING), None, None, user_id
        pair.is_default = not any(r.is_default and r.id != pair.id for r in rows)
        flush_or_conflict(db, PAIR_CLASH)
        summary = f"Mở lại cặp mã {_label(db, pair)}"
        commit_or_conflict(db, PAIR_CLASH)
    return _finish(db, pair, user_id, summary, "Cặp về chờ duyệt")

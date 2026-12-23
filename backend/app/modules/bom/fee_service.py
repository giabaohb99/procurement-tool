"""Đọc, ghi, chép phí gia công của bản định mức (duoc-CR-876). Quyền `bom_cost` do đường API gác; ở đây chỉ có luật dữ liệu."""
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.crud import commit_or_conflict, flush_or_conflict
from app.core.row_locking import lock_row, lock_rows

from .common import NOT_FOUND
from .model import Bom, BomFee
from .write_guard import bom_write_guard, safe_record


def load_fees(db: Session, bom_ids) -> dict[int, dict[int, Decimal]]:
    """`{id bản: {vai phí: tiền}}`, một truy vấn."""
    out: dict[int, dict[int, Decimal]] = {int(i): {} for i in bom_ids}
    if out:
        for r in db.execute(select(BomFee.bom_id, BomFee.fee_role, BomFee.amount).where(BomFee.bom_id.in_(sorted(out)))):
            out[r.bom_id][int(r.fee_role)] = Decimal(r.amount)
    return out


def save_fees(db: Session, bom_id: int, amounts: dict[int, Decimal | None], user_id: int) -> None:
    """Đặt phí theo vai; None là xóa (chưa nhập), 0 là khai rõ không có phí. Vai không gửi thì giữ nguyên."""
    with bom_write_guard(db):
        bom = lock_row(db, Bom, bom_id, NOT_FOUND)
        if bom.status == bc.BomStatus.RETIRED:
            raise HTTPException(400, "Bản đã hết hiệu lực, không sửa phí gia công")
        current = {int(f.fee_role): f for f in lock_rows(db, BomFee, BomFee.bom_id == bom.id)}
        changed: list[int] = []
        for role, amount in sorted(amounts.items()):
            old = current.get(role)
            if amount is None and old is not None:
                db.delete(old)
            elif amount is not None and old is None:
                db.add(BomFee(bom_id=bom.id, fee_role=role, amount=amount, created_by=user_id, updated_by=user_id))
            elif amount is not None and old.amount != amount:
                old.amount, old.updated_by = amount, user_id
            else:
                continue
            changed.append(role)
        if not changed:
            db.rollback()
            return
        flush_or_conflict(db, "Phí gia công vừa bị người khác đổi, tải lại rồi thử lại")
        commit_or_conflict(db, "Phí gia công vừa bị người khác đổi, tải lại rồi thử lại")
    #  Câu nhật ký KHÔNG nêu số tiền: người có `bom.read` đọc được câu này mà không có quyền xem giá.
    names = ", ".join(bc.BOM_LINE_ROLE_LABELS[bc.BomLineRole(r)] for r in changed)
    safe_record(db, user_id, bom_id, "bom_change", f"Sửa phí gia công: {names}")


def copy_fees(db: Session, source_bom_id: int, target_bom_id: int, user_id: int) -> None:
    """Chép phí sang bản thay (trong giao dịch của người gọi, không commit)."""
    for fee in lock_rows(db, BomFee, BomFee.bom_id == source_bom_id):
        db.add(BomFee(bom_id=target_bom_id, fee_role=fee.fee_role, amount=fee.amount, created_by=user_id, updated_by=user_id))

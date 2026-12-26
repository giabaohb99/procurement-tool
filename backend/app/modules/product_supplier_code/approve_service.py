"""Duyệt một hay nhiều cặp mã nhà cung cấp (duoc-CR-815, plan quyết 3, 17, 18; tệp 01 mục 4.7 luật *đổi ngược không mơ hồ*).

Tối đa 500 id, CẢ LÔ HOẶC KHÔNG GÌ: id đã duyệt thì bỏ qua (đếm), id đã ngưng hay không có thì 400; xung đột với cặp đã duyệt
hay giữa hai cặp trong cùng lô thì 400 liệt kê tối đa 20 dòng, không ghi gì.

Khóa (rà N1 đo trên MySQL 8.0: khóa dải cả nhà cung cấp làm hai người duyệt hai mã KHÁC nhau vẫn ra 1213): MỘT câu `lock_rows`
theo `id` tăng, khóa đúng các dòng của lô cộng các cặp ĐÃ DUYỆT cùng mã bên họ (lọc theo chữ mã thô, collation đã ghim gộp
hoa thường, dấu). Tập khóa có thể thừa (tích chéo nhà cung cấp và mã), so đúng ở bước kiểm. Lưới cuối là khóa duy nhất
`uq_tab_psc_resolve`: hai người duyệt cùng lúc hai cặp xung đột thì người sau ăn 400.
Số truy vấn cố định theo lô (một câu đọc thường, một câu đọc khóa, `UPDATE` từng dòng).
"""
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.core import supplier_code_codes as sc
from app.core.product_codes import STOCK_CONDITION_SET
from app.core.crud import commit_or_conflict, flush_or_conflict
from app.core.row_locking import lock_rows
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from .journal import safe_record, write_tx
from .model import ProductSupplierCode as Pair
from .normalize import normalize_item_code

MAX_APPROVE = 500
MAX_ERRORS = 20
CLASH = "Mã bên họ vừa được duyệt cho mã khác, tải lại rồi thử lại"


@dataclass
class ApproveResult:
    approved: list[int] = field(default_factory=list)
    skipped: list[int] = field(default_factory=list)      # đã duyệt từ trước, bỏ qua


def _fail(errors: list[str]) -> None:
    extra = f" (và {len(errors) - MAX_ERRORS} lỗi nữa)" if len(errors) > MAX_ERRORS else ""
    raise HTTPException(400, "; ".join(errors[:MAX_ERRORS]) + extra)


def approve_pairs(db: Session, ids: list[int], user_id: int, allowed: set[int] | None = None) -> ApproveResult:
    """Duyệt cả lô hoặc không gì. Trả danh sách id đã duyệt và id bỏ qua.

    `allowed` (tùy chọn): các id nằm trong phạm vi người duyệt. Id không có HOẶC ngoài phạm vi cùng một câu *Không có cặp mã id N*
    (không lộ id có thật hay không) và làm hỏng cả lô.
    """
    unique_ids = list(dict.fromkeys(int(i) for i in ids or []))
    if not unique_ids or len(unique_ids) > MAX_APPROVE:
        raise HTTPException(400, f"Duyệt từ 1 đến {MAX_APPROVE} cặp mỗi lần")
    with write_tx(db):
        pre = list(db.execute(select(Pair).where(Pair.id.in_(unique_ids))).scalars())      # chỉ để dựng câu khóa
        conds = {p.stock_condition for p in pre}
        suppliers = {p.supplier_id for p in pre}
        codes = {p.supplier_item_code for p in pre if p.supplier_item_code}
        clause = Pair.id.in_(unique_ids)
        if codes:
            same = [Pair.supplier_id.in_(suppliers), Pair.stock_condition.in_(conds), Pair.status == sc.SupplierCodeStatus.APPROVED]
            if db.get_bind().dialect.name == "mysql":
                same.append(Pair.supplier_item_code.in_(codes))        # collation đã ghim gộp hoa thường, dấu; SQLite thì khóa cả nhà cung cấp
            clause = or_(clause, and_(*same))
        locked = lock_rows(db, Pair, clause)
        by_id = {r.id: r for r in locked if allowed is None or r.id in allowed}
        errors = [f"Không có cặp mã id {i}" for i in unique_ids if i not in by_id]
        batch = [by_id[i] for i in unique_ids if i in by_id]
        stopped = [r for r in batch if r.status == sc.SupplierCodeStatus.STOPPED]
        pending = [r for r in batch if r.status == sc.SupplierCodeStatus.PENDING]
        skipped = [r.id for r in batch if r.status == sc.SupplierCodeStatus.APPROVED]
        approved_map: dict[tuple, list[Pair]] = defaultdict(list)
        for r in locked:
            if r.status == sc.SupplierCodeStatus.APPROVED and r.supplier_item_code:
                approved_map[(r.supplier_id, normalize_item_code(r.supplier_item_code), r.stock_condition)].append(r)
        names = {s.id: s.code for s in db.execute(select(Supplier).where(Supplier.id.in_({r.supplier_id for r in pending}))).scalars()} if pending else {}
        #  Câu lỗi gọi cặp bằng mã bên họ và mã của mình: màn không hiện id nên ghi id thì người duyệt không biết dòng nào (duoc-CR-917).
        code_ids = {r.product_id for r in stopped} | {r.product_id for r in pending} | {a.product_id for rows in approved_map.values() for a in rows}
        codes_of = dict(db.execute(select(Product.id, Product.code).where(Product.id.in_(code_ids))).tuples().all()) if code_ids else {}
        errors += [f"Mã bên họ {r.supplier_item_code or '(trống)'} của mã {codes_of.get(r.product_id, r.product_id)} đã ngưng dùng, mở lại rồi mới duyệt"
                   for r in stopped]
        in_batch: dict[tuple, Pair] = {}
        for r in pending:
            key = (r.supplier_id, normalize_item_code(r.supplier_item_code), r.stock_condition)
            if not key[1]:
                continue                                    # mã rỗng không dùng để đổi ngược: duyệt được, không đụng ai
            holder = next((a for a in approved_map.get(key, []) if a.product_id != r.product_id), None)
            if holder is not None:
                errors.append(f"Mã bên họ {r.supplier_item_code} của {names.get(r.supplier_id, r.supplier_id)} "
                              f"({STOCK_CONDITION_SET.label_of(str(r.stock_condition))}) đang dùng cho mã {codes_of.get(holder.product_id, holder.product_id)}, "
                              f"ngưng cặp đó trước rồi mới duyệt cho mã {codes_of.get(r.product_id, r.product_id)}")
                continue
            other = in_batch.get(key)
            if other is not None and other.product_id != r.product_id:
                errors.append(f"Mã bên họ {r.supplier_item_code} của {names.get(r.supplier_id, r.supplier_id)} đang chọn cho cả hai mã "
                              f"{codes_of.get(other.product_id, other.product_id)} và {codes_of.get(r.product_id, r.product_id)}, chỉ duyệt được một")
            in_batch.setdefault(key, r)
        if errors:
            _fail(errors)
        now = datetime.now()
        for r in pending:
            r.status, r.approved_at, r.approved_by, r.updated_by = int(sc.SupplierCodeStatus.APPROVED), now, user_id, user_id
        if pending:
            flush_or_conflict(db, CLASH)
        per_product: dict[int, list[str]] = defaultdict(list)
        for r in pending:
            per_product[r.product_id].append(f"{names.get(r.supplier_id, r.supplier_id)}: {r.supplier_item_code or '(không mã)'}")
        approved_ids = [r.id for r in pending]         # đọc TRƯỚC commit (sau commit đối tượng hết hạn, mỗi `.id` là một truy vấn)
        commit_or_conflict(db, CLASH)
    for product_id, labels in per_product.items():
        safe_record(db, user_id, product_id, "Duyệt cặp mã " + ", ".join(labels[:10]) + (" ..." if len(labels) > 10 else ""))
    return ApproveResult(approved=approved_ids, skipped=skipped)

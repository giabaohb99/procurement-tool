"""Hàm đổi mã bên nhà cung cấp sang mã của mình (duoc-CR-815, tệp 01 mục 4.7 và 11.6; plan quyết 10, 11). Kho K3 gọi hàm này.

  resolve_supplier_items(db, supplier_id, items)  -> {(mã thô, tình trạng): SupplierItemMatch | SupplierItemMiss}
  resolve_supplier_item(db, supplier_id, supplier_item_code, stock_condition=1) -> SupplierItemMatch | None

CÔNG THỨC: `lượng của mình (đơn vị tồn của mã) = lượng bên họ x conversion_factor`. Mã chưa có đơn vị tồn thì `stock_unit_id`
là `None`: NƠI GỌI tự báo. Chỉ dùng cặp ĐÃ DUYỆT, mã bên họ khác rỗng. Tình trạng 4 (chờ kiểm) tra như 1; 1, 2, 3 tra ĐÚNG
tình trạng, không lùi về 1 khi không có cặp riêng.
Đọc thường: không khóa, không ghi, không commit, nên chạy được trong giao dịch của người gọi. MỘT truy vấn cho cả lô (hỏi tới
500 mã thì thêm `supplier_item_code IN (...)` trên MySQL, collation đã ghim gộp hoa thường và dấu; SQLite phân biệt hoa thường nên
bỏ lọc đó). Khớp trong Python bằng `normalize_item_code`: nhiều cặp đã duyệt cùng khớp mà trỏ từ hai `product_id` trở lên thì
`ambiguous` (đếm theo mã của mình, không theo số dòng).
"""
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session, aliased

from app.core import supplier_code_codes as sc
from app.modules.catalog.model import Unit
from app.modules.product.model import Product

from .model import ProductSupplierCode as Pair
from .normalize import clean_item_code, normalize_item_code

IN_FILTER_LIMIT = 500
CHECKING = 4                    # `StockCondition.CHECKING`: tra như 1

R_EMPTY, R_PENDING, R_NOT_FOUND, R_AMBIGUOUS, R_BAD_CONDITION = "empty_code", "pending_only", "not_found", "ambiguous", "bad_condition"
_MESSAGES = {
    R_EMPTY: "Mã bên họ để trống",
    R_PENDING: "Cặp mã mới có bản chờ duyệt, chưa dùng để đổi mã được",
    R_NOT_FOUND: "Chưa có cặp mã đã duyệt cho mã bên họ này",
    R_AMBIGUOUS: "Mã bên họ này trỏ về nhiều mã của mình, cần ngưng bớt cặp",
    R_BAD_CONDITION: "Tình trạng hàng không hợp lệ",
}


@dataclass(frozen=True)
class SupplierItemMatch:
    """Đổi được. `conversion_factor`: lượng của mình = lượng bên họ x hệ số."""

    pair_id: int
    product_id: int
    product_code: str
    product_name: str
    product_biz_status: int
    stock_unit_id: int | None
    stock_unit_name: str
    supplier_unit_id: int | None
    supplier_unit_name: str
    conversion_factor: Decimal
    stock_condition: int                 # tình trạng ĐÃ TRA (4 tra thành 1)


@dataclass(frozen=True)
class SupplierItemMiss:
    """Không đổi được: `reason` thuộc `empty_code | pending_only | not_found | ambiguous | bad_condition`."""

    reason: str
    message: str


def _miss(reason: str) -> SupplierItemMiss:
    return SupplierItemMiss(reason, _MESSAGES[reason])


def _effective(condition: object) -> int | None:
    if isinstance(condition, bool) or not isinstance(condition, int):
        return None
    if condition == CHECKING:
        return 1
    return condition if condition in sc.PAIR_CONDITIONS else None


def _load(db: Session, supplier_id: int, conditions: set[int], raw_codes: set[str]) -> list:
    stock_unit, supplier_unit = aliased(Unit), aliased(Unit)
    stmt = (select(Pair.id, Pair.product_id, Pair.supplier_item_code, Pair.stock_condition, Pair.status, Pair.conversion_factor,
                   Pair.supplier_unit_id, Product.code, Product.name, Product.biz_status, Product.stock_unit_id,
                   stock_unit.name, supplier_unit.name)
            .join(Product, Product.id == Pair.product_id)
            .outerjoin(stock_unit, stock_unit.id == Product.stock_unit_id)
            .outerjoin(supplier_unit, supplier_unit.id == Pair.supplier_unit_id)
            .where(Pair.supplier_id == supplier_id, Pair.stock_condition.in_(conditions), Pair.status.in_(sc.NOT_STOPPED),
                   Pair.supplier_item_code != "")
            .order_by(Pair.id))
    if len(raw_codes) <= IN_FILTER_LIMIT and db.get_bind().dialect.name == "mysql":
        stmt = stmt.where(Pair.supplier_item_code.in_(raw_codes))
    return list(db.execute(stmt).all())


def resolve_supplier_items(db: Session, supplier_id: int, items: Iterable[tuple[str, int]]) -> dict[tuple[str, int], SupplierItemMatch | SupplierItemMiss]:
    """Đổi nhiều mã của MỘT nhà cung cấp trong một truy vấn. Khóa kết quả là đúng chuỗi và tình trạng người gọi đưa vào."""
    result: dict[tuple[str, int], SupplierItemMatch | SupplierItemMiss] = {}
    wanted: dict[tuple[str, int], tuple[str, int]] = {}          # khóa người gọi -> (khóa chuẩn hóa, tình trạng tra)
    for raw_code, condition in items:
        key = (raw_code, condition)
        if key in result or key in wanted:
            continue
        eff = _effective(condition)
        norm = normalize_item_code(raw_code)
        if eff is None:
            result[key] = _miss(R_BAD_CONDITION)
        elif not norm:
            result[key] = _miss(R_EMPTY)
        else:
            wanted[key] = (norm, eff)
    if not wanted:
        return result
    rows = _load(db, supplier_id, {eff for _, eff in wanted.values()}, {clean_item_code(k[0]) for k in wanted})
    index: dict[tuple[str, int], list] = defaultdict(list)
    for row in rows:
        index[(normalize_item_code(row[2]), row[3])].append(row)
    for key, (norm, eff) in wanted.items():
        hits = index.get((norm, eff), [])
        approved = [r for r in hits if r[4] == sc.SupplierCodeStatus.APPROVED]
        if len({r[1] for r in approved}) > 1:
            result[key] = _miss(R_AMBIGUOUS)
        elif approved:
            r = approved[0]
            result[key] = SupplierItemMatch(
                pair_id=r[0], product_id=r[1], product_code=r[7], product_name=r[8], product_biz_status=int(r[9]),
                stock_unit_id=r[10], stock_unit_name=r[11] or "", supplier_unit_id=r[6], supplier_unit_name=r[12] or "",
                conversion_factor=Decimal(r[5]), stock_condition=eff)
        else:
            result[key] = _miss(R_PENDING if hits else R_NOT_FOUND)
    return result


def resolve_supplier_item(db: Session, supplier_id: int, supplier_item_code: str, stock_condition: int = 1) -> SupplierItemMatch | None:
    """Vỏ một mã (chữ ký của tệp 01 mục 4.7): `SupplierItemMatch` hoặc `None` khi không đổi được (lý do: dùng bản nhiều mã)."""
    hit = resolve_supplier_items(db, supplier_id, [(supplier_item_code, stock_condition)])[(supplier_item_code, stock_condition)]
    return hit if isinstance(hit, SupplierItemMatch) else None

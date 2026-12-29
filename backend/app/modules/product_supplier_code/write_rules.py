"""Luật đặt mới, trùng cặp, mặc định của cặp mã nhà cung cấp (duoc-CR-815, plan quyết 5, 8, 9, 12, 14, 22).

Dữ liệu vào là `dict` các cột đã gửi (đường API đợt B gọi `model_dump(exclude_unset=True)`): khóa lạ thì 400. Thân KHÔNG có
`status`, `is_default`, `approved_*` (service gán), `product_id` / `supplier_id` / `stock_condition` chỉ nhận lúc thêm (quyết 5).
Kiểm *đang dùng* (mã không ngưng, nhà cung cấp `is_active`, đơn vị có thật) CHỈ khi đặt mới / đổi giá trị: gửi lại nguyên giá trị
cũ trỏ thứ nay đã ngưng không bị chặn (bẫy N2 của P2). Mọi câu đọc để quyết ghi là đọc khóa.
"""
from decimal import Decimal, InvalidOperation

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import supplier_code_codes as sc
from app.core.crud import flush_or_conflict
from app.core.product_codes import ProductBizStatus
from app.core.row_locking import lock_rows
from app.modules.bom.common import fresh_rows  # đọc KHÓA CHIA SẺ dùng chung, không viết lại
from app.modules.catalog.model import Unit
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from .model import ProductSupplierCode as Pair
from .normalize import clean_item_code, normalize_item_code
from .unit_factor import auto_factor, check_factor_range

CREATE_FIELDS = frozenset({"product_id", "supplier_id", "supplier_item_code", "supplier_item_name", "supplier_unit_id",
                           "conversion_factor", "stock_condition", "note"})
EDIT_FIELDS = CREATE_FIELDS - {"product_id", "supplier_id", "stock_condition"}
KEY_FIELDS = frozenset({"supplier_item_code", "supplier_unit_id", "conversion_factor"})   # đổi thì kiểm lại trùng mã; cặp ngưng không sửa được
NOT_FOUND = "Không tìm thấy cặp mã nhà cung cấp"
MAX_CODE, MAX_NAME, MAX_NOTE = 100, 255, 500


def _to_id(value, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, str)) or (isinstance(value, str) and not value.strip().isdigit()):
        raise HTTPException(400, f"{label}: không hợp lệ")
    num = int(value)
    if num <= 0:
        raise HTTPException(400, f"{label}: không hợp lệ")
    return num


def _to_factor(value) -> Decimal:
    if isinstance(value, bool):
        raise HTTPException(400, "Hệ số quy đổi: không phải số")
    try:
        num = Decimal(str(value))
    except InvalidOperation:
        raise HTTPException(400, "Hệ số quy đổi: không phải số") from None
    return check_factor_range(num)


def _text(value, label: str, limit: int, *, clean=False) -> str:
    if value is not None and not isinstance(value, str):
        raise HTTPException(400, f"{label}: không phải chữ")
    out = clean_item_code(value) if clean else (value or "").strip()
    if len(out) > limit:
        raise HTTPException(400, f"{label} tối đa {limit} ký tự")
    return out


def require_item_code(code: str) -> None:
    """duoc-CR-914: cặp không có mã bên họ thì không bao giờ đổi được mã của họ ra mã mình, nên chặn lúc thêm và lúc xóa trắng ô."""
    if not code:
        raise HTTPException(400, "Mã bên họ không được để trống")


def normalize_fields(fields: dict, allowed: frozenset[str]) -> dict:
    """Ép kiểu và kiểm từng cột có mặt (400 nêu tên cột); khóa ngoài danh sách cho phép thì 400."""
    unknown = set(fields) - allowed
    if unknown:
        raise HTTPException(400, "Không sửa được cột: " + ", ".join(sorted(unknown)))
    out: dict = {}
    for key, value in fields.items():
        if key in ("product_id", "supplier_id"):
            out[key] = _to_id(value, "Mã sản phẩm" if key == "product_id" else "Nhà cung cấp")
        elif key == "supplier_unit_id":
            out[key] = None if value is None else _to_id(value, "Đơn vị bên họ")
        elif key == "supplier_item_code":
            out[key] = _text(value, "Mã bên họ", MAX_CODE, clean=True)
        elif key == "supplier_item_name":
            out[key] = _text(value, "Tên bên họ", MAX_NAME)
        elif key == "note":
            out[key] = _text(value, "Ghi chú", MAX_NOTE)
        elif key == "conversion_factor":
            out[key] = _to_factor(value)
        elif key == "stock_condition":
            if isinstance(value, bool) or value not in sc.PAIR_CONDITIONS:
                raise HTTPException(400, "Tình trạng hàng của cặp mã chỉ nhận 1 (thường), 2 (lỗi), 3 (thu hồi)")
            out[key] = int(value)
    return out


def get_usable_product(db: Session, product_id: int) -> Product:
    """Đặt mới: mã có thật và chưa ngưng (đọc khóa chia sẻ: người khác đang xóa / ngưng mã thì đợi)."""
    prod = (fresh_rows(db, Product, Product.id == product_id) or [None])[0]
    if prod is None:
        raise HTTPException(400, "Không có mã sản phẩm này")
    if prod.biz_status == int(ProductBizStatus.STOPPED):
        raise HTTPException(400, f"Mã {prod.code} đã ngưng dùng, không thêm cặp mã mới")
    return prod


def get_usable_supplier(db: Session, supplier_id: int) -> Supplier:
    """Đặt mới: nhà cung cấp có thật và đang dùng. Không cần cờ nơi gia công (cặp mã áp cho cả nhà cung cấp vật tư bao bì)."""
    sup = (fresh_rows(db, Supplier, Supplier.id == supplier_id) or [None])[0]
    if sup is None:
        raise HTTPException(400, "Không có nhà cung cấp này")
    if not sup.is_active:
        raise HTTPException(400, f"Nhà cung cấp {sup.code} đã ngưng dùng, không thêm cặp mã mới")
    return sup


def check_unit_exists(db: Session, unit_id: int | None) -> None:
    if unit_id is not None and (fresh_rows(db, Unit, Unit.id == unit_id) or [None])[0] is None:
        raise HTTPException(400, "Không có đơn vị bên họ này")


def decide_factor(db: Session, stock_unit_id: int | None, supplier_unit_id: int | None, given: Decimal | None,
                  fallback: Decimal = Decimal(1)) -> Decimal:
    """Hệ số lưu: người nhập thắng; không nhập thì số tự tính (cùng nhóm vật lý), không tính được thì `fallback`."""
    if given is not None:
        return given
    if supplier_unit_id and stock_unit_id:
        units = {u.id: u for u in db.execute(select(Unit).where(Unit.id.in_({supplier_unit_id, stock_unit_id}))).scalars()}
        expected = auto_factor(units.get(supplier_unit_id), units.get(stock_unit_id))
        if expected is not None:
            return expected
    return fallback


def lock_set(db: Session, product_id: int, supplier_id: int, condition: int) -> list[Pair]:
    """Mọi cặp (mọi trạng thái) của bộ *mã, nhà cung cấp, tình trạng*, đọc khóa theo `id` tăng."""
    return lock_rows(db, Pair, Pair.product_id == product_id, Pair.supplier_id == supplier_id, Pair.stock_condition == condition)


def find_duplicate(rows: list[Pair], code: str, exclude_id: int | None = None) -> Pair | None:
    """Cặp cùng mã bên họ sau chuẩn hóa trong bộ (rỗng cũng là một giá trị: hai cặp rỗng cùng bộ là trùng)."""
    key = normalize_item_code(code)
    return next((r for r in rows if r.id != exclude_id and normalize_item_code(r.supplier_item_code) == key), None)


def promote_next_default(db: Session, product_id: int, supplier_id: int, condition: int) -> Pair | None:
    """Bộ chưa có mặc định thì cặp chưa ngưng kế tiếp nhận cờ: ưu tiên ĐANG HIỆU LỰC, rồi chờ duyệt, mỗi nhóm `id` nhỏ nhất (quyết 8).

    Gọi SAU khi dòng cũ đã mất cờ và đã `flush` (SQLAlchemy xếp `UPDATE` theo khóa chính trong một lần đẩy nên đổi hai cờ trong
    một lần sẽ vấp khóa duy nhất, bẫy của P4). Trả cặp nhận cờ, hoặc `None` khi bộ đã có mặc định / hết cặp chưa ngưng.
    """
    rows = lock_set(db, product_id, supplier_id, condition)
    if any(r.is_default and r.status != sc.SupplierCodeStatus.STOPPED for r in rows):
        return None
    live = [r for r in rows if r.status in sc.NOT_STOPPED]
    if not live:
        return None
    chosen = min(live, key=lambda r: (r.status != sc.SupplierCodeStatus.APPROVED, r.id))
    chosen.is_default = True
    flush_or_conflict(db, "Bộ này vừa có mặc định khác, tải lại rồi thử lại")
    return chosen


def lock_pair_and_set(db: Session, pair_id: int) -> tuple[Pair, list[Pair]]:
    """Khóa BỘ của một cặp (mọi cặp cùng mã, nhà cung cấp, tình trạng) theo `id` tăng rồi lấy cặp ra từ tập đã khóa.

    Không khóa riêng dòng cặp trước rồi mới khóa bộ: hai luồng khóa hai dòng khác nhau của cùng bộ sẽ chờ nhau (khóa chết 1213, đo ở
    ca đồng thời 3). Mọi luồng khóa bộ cùng chiều. Trả `(cặp, cả bộ)`; không có thì 404.
    """
    head = db.execute(select(Pair.product_id, Pair.supplier_id, Pair.stock_condition).where(Pair.id == pair_id)).first()
    if head is None:
        db.rollback()
        raise HTTPException(404, NOT_FOUND)
    rows = lock_set(db, *head)
    pair = next((r for r in rows if r.id == pair_id), None)
    if pair is None:
        db.rollback()
        raise HTTPException(404, NOT_FOUND)
    return pair, rows

"""Chọn bản định mức của một hay nhiều mã (duoc-CR-814, tệp 01 mục 6.6, plan quyết 8). MỘT hàm, mọi nơi cùng gọi.

`pick_boms(db, product_ids, processor_id, purpose, company_id, pins, mode)` -> `{product_id: BomPick}`; `pick_bom` là vỏ một mã.
Chỉ ĐỌC (không khóa, không commit): chạy được trong giao dịch của Kho.

Một truy vấn nạp mọi bản (mọi trạng thái) của các mã, chọn trong Python (mỗi mã chỉ vài bản). Bốn bước:
  1. bản GHIM (`pins[product_id]`): trạng thái 3 thì lấy; không thì đi theo chuỗi bản thay (`replaces_bom_id` trỏ tới nó) trong cùng
     mã tới bản 3, tối đa 20 bước nhảy; đứt thì cảnh báo rồi sang bước 2;
  2. (`exact`) bản mặc định đang hiệu lực đúng bộ (nơi làm, mục đích, công ty); 3. bản mặc định nơi làm DÙNG CHUNG (trống), cùng
     mục đích, công ty; nơi làm trống đi thẳng bước 3; 4. không có, kèm lý do, KHÔNG đoán.
  `card` (thẻ sản phẩm, chưa biết nơi làm): mọi bản mặc định đang hiệu lực cùng mục đích, công ty; một bản thì lấy, nhiều thì
  `bom_id = None`, kèm `reason` và `candidates` xếp `version_no` tăng (P8 lấy bản đầu theo mục 11.2).
Chỉ bản trạng thái 3 có `is_default` được chọn (khóa duy nhất bảo đảm một bản mỗi bộ).
"""
from dataclasses import dataclass, field
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.bom_codes import BomStatus

from .model import Bom

MAX_PIN_HOPS = 20
MODES = ("exact", "card")
MANY_DEFAULTS_REASON = "Mã có nhiều bản định mức mặc định; chọn nơi gia công để lấy đúng bản"


@dataclass(frozen=True)
class BomRow:
    """Đầu phiếu một bản, đủ cho chọn bản và bung lượng (không nạp dòng)."""

    id: int
    product_id: int
    status: int
    is_default: bool
    processor_id: int | None
    purpose: int
    company_id: int | None
    replaces_bom_id: int | None
    version_no: int
    density: Decimal | None
    carton_qty: int
    box_qty: int
    base_qty: Decimal
    base_unit_id: int


@dataclass
class BomPick:
    bom_id: int | None = None
    candidates: list[int] = field(default_factory=list)   # chỉ chế độ `card`, xếp version_no tăng
    warnings: list[str] = field(default_factory=list)     # bản ghim đứt chuỗi
    reason: str = ""                                      # lý do không chọn được bản (khi `bom_id` trống)
    row: BomRow | None = None


_COLS = (Bom.id, Bom.product_id, Bom.status, Bom.is_default, Bom.processor_id, Bom.purpose, Bom.company_id,
         Bom.replaces_bom_id, Bom.version_no, Bom.density, Bom.carton_qty, Bom.box_qty, Bom.base_qty, Bom.base_unit_id)


def row_from(r) -> BomRow:
    """Dựng `BomRow` từ một dòng kết quả có đủ cột của `_COLS`."""
    return BomRow(
        id=r.id, product_id=r.product_id, status=r.status, is_default=bool(r.is_default), processor_id=r.processor_id,
        purpose=r.purpose, company_id=r.company_id, replaces_bom_id=r.replaces_bom_id, version_no=r.version_no,
        density=r.density, carton_qty=r.carton_qty, box_qty=r.box_qty, base_qty=r.base_qty, base_unit_id=r.base_unit_id)


def load_bom_rows(db: Session, product_ids) -> dict[int, list[BomRow]]:
    """Một truy vấn: mọi bản của các mã, nhóm theo mã, xếp `version_no`."""
    ids = sorted({int(i) for i in product_ids})
    out: dict[int, list[BomRow]] = {i: [] for i in ids}
    if not ids:
        return out
    for r in db.execute(select(*_COLS).where(Bom.product_id.in_(ids)).order_by(Bom.product_id, Bom.version_no, Bom.id)):
        out[int(r.product_id)].append(row_from(r))
    return out


def _follow_pin(rows: list[BomRow], pin_id: int) -> BomRow | None:
    """Bản 3 ở cuối chuỗi thay thế của bản ghim, hoặc None nếu chuỗi đứt."""
    by_id = {r.id: r for r in rows}
    by_replaces = {r.replaces_bom_id: r for r in rows if r.replaces_bom_id is not None}
    cur = by_id.get(pin_id)
    hops = 0
    while cur is not None and cur.status != BomStatus.ACTIVE and hops < MAX_PIN_HOPS:
        cur = by_replaces.get(cur.id)
        hops += 1
    return cur if cur is not None and cur.status == BomStatus.ACTIVE else None


def select_bom(rows: list[BomRow], processor_id: int | None = None, purpose: int = 1, company_id: int | None = None,
               pin: int | None = None, mode: str = "exact") -> BomPick:
    """Chọn thuần Python trên các bản đã nạp của MỘT mã (explode dùng riêng cho từng dòng có ghim khác nhau)."""
    if mode not in MODES:
        raise ValueError(f"mode phải là một trong {MODES}")
    pick = BomPick()
    if pin:
        hit = _follow_pin(rows, pin)
        if hit is not None:
            pick.bom_id, pick.row = hit.id, hit
            return pick
        pick.warnings.append("Bản ghim đã hết hiệu lực và chuỗi thay thế bị đứt")
    defaults = [r for r in rows if r.status == BomStatus.ACTIVE and r.is_default
                and r.purpose == purpose and r.company_id == company_id]
    if mode == "exact":
        wanted = ([processor_id] if processor_id else []) + [None]
        for target in wanted:
            for r in defaults:
                if r.processor_id == target:
                    pick.bom_id, pick.row = r.id, r
                    return pick
        pick.reason = "Không có bản định mức mặc định đang hiệu lực cho bộ này (nơi làm, mục đích, công ty)"
        return pick
    defaults.sort(key=lambda r: (r.version_no, r.id))
    if len(defaults) == 1:
        pick.bom_id, pick.row = defaults[0].id, defaults[0]
    elif defaults:
        pick.candidates = [r.id for r in defaults]
        pick.reason = MANY_DEFAULTS_REASON
    else:
        pick.reason = "Không có bản định mức mặc định đang hiệu lực"
    return pick


def pick_boms(db: Session, product_ids, processor_id: int | None = None, purpose: int = 1, company_id: int | None = None,
              pins: dict[int, int | None] | None = None, mode: str = "exact") -> dict[int, BomPick]:
    """Chọn bản cho nhiều mã bằng MỘT truy vấn. Mã không có bản nào vẫn có mặt trong kết quả (kèm `reason`)."""
    rows = load_bom_rows(db, product_ids)
    pins = pins or {}
    return {pid: select_bom(r, processor_id, purpose, company_id, pins.get(pid), mode) for pid, r in rows.items()}


def pick_bom(db: Session, product_id: int, processor_id: int | None = None, purpose: int = 1, company_id: int | None = None,
             pin: int | None = None, mode: str = "exact") -> BomPick:
    return pick_boms(db, [product_id], processor_id, purpose, company_id, {product_id: pin}, mode)[int(product_id)]

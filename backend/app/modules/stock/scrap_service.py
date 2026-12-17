"""Chuyển hủy nhanh (bao-CR-810 phase-02 mục 11.3): từ các dòng tồn đã chọn của MỘT kho con, lập MỘT phiếu chuyển dạng hủy NHÁP
vào kho con Hủy cùng kho vật lý. Không tự xác nhận; thủ kho kho đi xác nhận như mọi phiếu chuyển (luật 21 vẫn áp).

Hai bước để không lộ tồn ngoài phạm vi: `create_draft` kiểm kho, dòng, lập phiếu (chưa commit); nơi gọi tra phạm vi tạo rồi mới gọi
`check_stock` (vượt tồn: 400 có số còn). Hàm không tự commit.
"""
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.stock_codes import StockDocType, StockOwner, SubWarehouseKind, WarehouseLevel, WarehouseType
from app.modules.catalog.model import Warehouse

from . import doc_service
from .model import StockBalance, StockDoc, StockDocLine, StockReason
from .reason_seed import REASON_SCRAP_TRANSFER
from .warehouse_tree import parent_site, sub_of_kind

ZERO = Decimal("0")
_SYSTEM_SITE_TYPES = (int(WarehouseType.TRANSIT), int(WarehouseType.PORT))


def _fmt(value: Decimal) -> str:
    text = f"{Decimal(value).normalize():f}"
    return text if text not in ("-0", "") else "0"


def _source_and_target(db: Session, data) -> tuple[Warehouse, Warehouse]:
    source = db.get(Warehouse, data.from_sub_id)
    if source is None or int(source.level if source.level is not None else -1) != int(WarehouseLevel.SUB):
        raise HTTPException(400, "Kho con đi không có hoặc không phải kho con")
    site = parent_site(db, source)
    if site is None or int(site.warehouse_type or 0) in _SYSTEM_SITE_TYPES:
        raise HTTPException(400, "Chuyển hủy chỉ từ kho con của một kho vật lý thường (không từ Đang vận chuyển, Kho cảng, kho cũ "
                                 "chưa xếp)")
    if int(source.sub_kind or 0) in (int(SubWarehouseKind.SCRAP), int(SubWarehouseKind.HELD)):
        raise HTTPException(400, "Kho con đi là kho con Chờ hủy hoặc Giữ hộ: không chuyển hủy được")
    if data.to_sub_id:
        target = db.get(Warehouse, data.to_sub_id)
        if (target is None or target.parent_id != site.id or int(target.sub_kind or 0) != int(SubWarehouseKind.SCRAP)
                or not target.is_active):
            raise HTTPException(400, f"Kho con đến phải là kho con Chờ hủy đang dùng của {site.name}")
    else:
        target = sub_of_kind(db, site.id, int(SubWarehouseKind.SCRAP))
        if target is None:
            raise HTTPException(400, f"{site.name} chưa có kho con Chờ hủy; thêm ở màn Danh mục kho")
    return source, target


def create_draft(db: Session, data, actor_id: int) -> StockDoc:
    """Lập phiếu nháp (chưa commit). Lỗi kho, dòng: 400."""
    source, target = _source_and_target(db, data)
    reason_id = db.query(StockReason.id).filter(StockReason.code == REASON_SCRAP_TRANSFER).scalar()
    if not reason_id:
        raise HTTPException(400, "Chưa có loại nhập xuất Chuyển chờ hủy; chạy seed loại nhập xuất")
    lines = []
    for no, line in enumerate(data.lines, start=1):
        if int(line.owner_type) != int(StockOwner.OWN):
            raise HTTPException(400, f"Dòng {no}: hàng không phải của mình (giữ hộ) không chuyển hủy được")
        lines.append({"product_id": line.product_id, "brand_id": line.brand_id, "condition": line.condition,
                      "lot_id": line.lot_id, "owner_type": line.owner_type, "owner_id": line.owner_id,
                      "to_brand_id": line.brand_id, "to_lot_id": line.lot_id, "qty": line.qty})
    payload = {"doc_type": int(StockDocType.TRANSFER), "company_id": data.company_id, "warehouse_id": source.id,
               "to_warehouse_id": target.id, "reason_id": reason_id, "doc_date": data.doc_date, "note": data.note, "lines": lines}
    return doc_service.create_doc(db, payload, actor_id)


def check_stock(db: Session, doc: StockDoc) -> None:
    """Số đưa vào Hủy không vượt tồn của đúng dòng tồn ở kho con đi (cộng các dòng trùng khóa). Vượt: 400 kèm số còn."""
    need: dict[tuple, Decimal] = {}
    first_line: dict[tuple, StockDocLine] = {}
    for line in db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).all():
        key = (line.product_id, line.brand_id, int(line.condition or 1), line.lot_id, int(line.owner_type or 1),
               int(line.owner_id or 0))
        need[key] = need.get(key, ZERO) + Decimal(str(line.qty or 0))
        first_line.setdefault(key, line)
    for key, qty in need.items():
        product_id, brand_id, condition, lot_id, owner_type, owner_id = key
        query = db.query(StockBalance.qty).filter(
            StockBalance.company_id == doc.company_id, StockBalance.warehouse_id == doc.warehouse_id,
            StockBalance.product_id == product_id, StockBalance.condition == condition, StockBalance.owner_type == owner_type,
            StockBalance.owner_id == owner_id)
        query = query.filter(StockBalance.brand_id.is_(None) if brand_id is None else StockBalance.brand_id == brand_id)
        query = query.filter(StockBalance.lot_id.is_(None) if lot_id is None else StockBalance.lot_id == lot_id)
        have = Decimal(str(query.scalar() or 0))
        if qty > have:
            line = first_line[key]
            raise HTTPException(400, f"Dòng {line.line_no}: mã {line.product_code} chuyển hủy {_fmt(qty)} vượt tồn của dòng tồn "
                                     f"({_fmt(have)})")

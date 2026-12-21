"""Tồn trước / tồn sau của một phiếu kho ĐÃ vào sổ, đọc lại từ sổ kho (bao-CR-810, soát dev 21/12, A1 duyệt).

Xem trước (`posting_service.preview_stock_doc`) chỉ chạy cho phiếu nháp; phiếu đã xác nhận không lưu số tồn lúc xác nhận. Số
tính lại ở đây từ `tab_stock_ledger`: tồn sau của một dòng sổ = tổng `qty` của mọi dòng sổ CÙNG khóa dòng tồn (tám thông tin)
đứng trước hoặc chính nó theo thứ tự vào sổ (`posted_at` rồi `id`); tồn trước = tồn sau trừ `qty` của chính dòng đó. Thứ tự
vào sổ là thứ tự máy tính tồn lúc xác nhận, nên phiếu ghi lùi ngày (`doc_date` cũ) vẫn ra đúng số người xác nhận thấy, không
xếp theo ngày phiếu.

Phiếu đã hủy giữ nguyên các dòng sổ của nó (phiếu hủy là một phiếu khác, `reverses_doc_id`), nên số trả về là số tại lúc xác
nhận. Chỉ đọc; một truy vấn gom cho mọi dòng sổ của phiếu.
"""
from decimal import Decimal

from sqlalchemy import and_, func, or_
from sqlalchemy.orm import Session, aliased

from .model import StockDoc, StockLedger


def posted_stock_lines(db: Session, doc: StockDoc) -> list[dict]:
    """Mỗi dòng sổ của phiếu một mục, cùng dạng `lines` của kết quả xem trước: `line_id`, `warehouse_id`, khóa dòng tồn,
    `qty_before`, `qty_change`, `qty_after`. Phiếu chuyển có hai mục cho một dòng (bên giao, bên nhận). Phiếu chưa vào sổ: rỗng."""
    own, prior = aliased(StockLedger), aliased(StockLedger)
    same_key = and_(
        prior.company_id == own.company_id, prior.warehouse_id == own.warehouse_id, prior.product_id == own.product_id,
        prior.brand_id.is_not_distinct_from(own.brand_id), prior.condition == own.condition,
        prior.lot_id.is_not_distinct_from(own.lot_id), prior.owner_type == own.owner_type, prior.owner_id == own.owner_id,
    )
    up_to_own = or_(prior.posted_at < own.posted_at, and_(prior.posted_at == own.posted_at, prior.id <= own.id))
    rows = (db.query(own.id, own.doc_line_id, own.warehouse_id, own.product_id, own.brand_id, own.condition, own.lot_id,
                     own.owner_type, own.qty, func.sum(prior.qty))
            .join(prior, and_(same_key, up_to_own))
            .filter(own.doc_id == doc.id)
            .group_by(own.id, own.doc_line_id, own.warehouse_id, own.product_id, own.brand_id, own.condition, own.lot_id,
                      own.owner_type, own.qty)
            .order_by(own.id)
            .all())
    out = []
    for _id, line_id, warehouse_id, product_id, brand_id, condition, lot_id, owner_type, qty, after in rows:
        change, after = Decimal(str(qty)), Decimal(str(after))
        out.append({"line_id": line_id, "warehouse_id": warehouse_id, "product_id": product_id, "brand_id": brand_id,
                    "condition": condition, "lot_id": lot_id, "owner_type": owner_type,
                    "qty_before": after - change, "qty_change": change, "qty_after": after})
    return out

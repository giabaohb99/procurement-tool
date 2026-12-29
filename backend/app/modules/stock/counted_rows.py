"""Dòng tồn, dòng sổ nào CỘNG VÀO TỒN, viết được thành điều kiện SQL (màn Lô hàng đợt 1, plan 261229 mục 9 chốt 2 và 7).

Cùng luật `warehouse_tree.balance_bucket` + `COUNTED_BUCKETS` (ô *Tồn tại kho* / *Kho tổng* của chi tiết mã): chỉ ngăn Dùng được,
Chờ kiểm, Lỗi; KHÔNG gồm Chờ hủy, Giữ hộ (kể cả hàng giữ hộ ở Đang vận chuyển). Viết theo kho và chủ hàng thay cho từng dòng để
cộng, đếm, phân trang, tổng chạy (*Tồn sau*) ngay trong SQL trên dữ liệu lớn:

- kho Đang vận chuyển và kho con chưa xếp loại: ngăn theo tình trạng hàng (`condition_bucket`), không ra Chờ hủy, nên hàng của mình
  luôn được tính;
- kho con loại Giữ hộ, Chờ hủy: không tính; loại khác (kể cả loại chưa biết, như `_KIND_BUCKET.get(..., USABLE)`): tính;
- hàng của người khác (`owner_type` khác của mình) ở mọi kho: Giữ hộ, không tính;
- kho tổng, kho không xếp được vào cột nào (`column_of` trả None): không tính.

Dùng chung cho danh sách lô, chi tiết lô, phiếu kho của lô (`lot_list_service`) và phiếu kho của mã (Agent 3, `item_moves`).
"""
from sqlalchemy import and_, func

from app.core.stock_codes import StockOwner, SubWarehouseKind

_NOT_COUNTED_KINDS = (int(SubWarehouseKind.HELD), int(SubWarehouseKind.SCRAP))


def counted_warehouse_ids(tree) -> set[int]:
    """Các kho mà dòng hàng của mình ở đó được cộng vào tồn. `tree`: `warehouse_tree.load_tree(db)`."""
    from .stock_matrix import column_of

    out = set()
    for wid, warehouse in tree.by_id.items():
        located = column_of(tree, wid)
        if located is None:
            continue
        kind = int(warehouse.sub_kind or 0)
        if located[1] == "transit" or kind == int(SubWarehouseKind.NONE) or kind not in _NOT_COUNTED_KINDS:
            out.add(wid)
    return out


def counted_cond(model, ids: set[int]):
    """Điều kiện SQL *dòng này cộng vào tồn* cho bảng có `warehouse_id`, `owner_type` (`StockBalance`, `StockLedger`, ...)."""
    return and_(model.warehouse_id.in_(ids or {0}),
                func.coalesce(model.owner_type, int(StockOwner.OWN)) == int(StockOwner.OWN))


def is_counted(warehouse_id: int, owner_type, ids: set[int]) -> bool:
    """Như `counted_cond` cho một dòng đã nạp."""
    return warehouse_id in ids and int(owner_type or int(StockOwner.OWN)) == int(StockOwner.OWN)

"""Ghi sổ kho do MÁY lập trong chuỗi sản xuất gia công (kế hoạch 261207 P14, P15).

Hai bút toán không đi qua phiếu kho có Trưởng bộ phận duyệt, vì chúng là hệ quả trực tiếp của một chứng từ đã có người chịu:

- **Trừ vật tư theo định mức** khi NCC báo có hàng (backflush, như MISA tự trừ NVL theo BOM): xuất ở **kho tại NCC** của công ty
  sở hữu lệnh, loại `DON_XUAT_SAN_XUAT`, đơn giá = bình quân hiện tại.
- **Nhập kho thành phẩm** sau KTCL: phần đạt vào tồn thực tế (`NHAP_THANH_PHAM`), phần không đạt vào tồn lỗi (`NHAP_LOI`).

Cùng luật với phiếu kho: khóa dòng tồn, **chặn âm** trước khi ghi bất cứ gì, ghi `tab_inventory_move` có `ref_type` / `ref_id`
trỏ về chứng từ gốc, tính lại `tab_inventory`. Không commit.
"""
from collections import defaultdict
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.stock_codes import StockBucket

_BUCKET_COLUMN = {StockBucket.ACTUAL: "qty", StockBucket.TEMP: "qty_temp", StockBucket.DEFECT: "qty_defect"}


def txn_type_id(db: Session, code: str) -> int:
    from app.modules.stock_doc.model import StockTxnType

    row = db.query(StockTxnType.id).filter(StockTxnType.code == code).first()
    if row is None:
        raise HTTPException(500, f"Chưa nạp loại giao dịch kho {code} (chạy scripts/nap_loai_giao_dich_kho.py)")
    return int(row[0])


def post_moves(db: Session, *, company_id: int, moves: list[dict], txn_code: str, ref_type: str, ref_id: int, note: str,
               user_id: int) -> None:
    """`moves`: [{warehouse_code, product_code, product_name, unit, qty (+ nhập / − xuất), bucket, unit_price?,
    lot_id? (lô thành phẩm)}].
    409 kèm danh sách khi một bộ (kho, mã, nhóm tồn) xuống âm — khi đó không ghi gì."""
    from app.modules.inventory.model import InventoryMove
    from app.modules.inventory.service import _find_row, _recompute

    tt_id = txn_type_id(db, txn_code)
    out_need: dict[tuple, Decimal] = defaultdict(Decimal)
    for m in moves:
        if Decimal(m["qty"]) < 0:
            out_need[(m["warehouse_code"], m["product_code"], int(m.get("bucket", StockBucket.ACTUAL)))] -= Decimal(m["qty"])
    avg: dict[tuple, float] = {}
    errors = []
    for (wh, code, bucket), need in out_need.items():
        row = _find_row(db, company_id, wh, code, lock=True)
        have = Decimal(str(getattr(row, _BUCKET_COLUMN[StockBucket(bucket)]) or 0)) if row else Decimal(0)
        avg[(wh, code)] = float(row.avg_cost or 0) if row else 0.0
        if have < need:
            errors.append(f"mã {code} kho {wh}: còn {have.normalize():f}, cần {need.normalize():f}")
    if errors:
        raise HTTPException(409, "Không đủ tồn, chưa ghi gì: " + "; ".join(errors[:20]))
    touched = set()
    for m in moves:
        wh, code = m["warehouse_code"], m["product_code"]
        price = m.get("unit_price")
        if price is None:
            if (wh, code) not in avg:
                cur = _find_row(db, company_id, wh, code, lock=False)
                avg[(wh, code)] = float(cur.avg_cost or 0) if cur else 0.0
            price = avg[(wh, code)]
        db.add(InventoryMove(company_id=company_id, warehouse_code=wh, product_code=code, qty=Decimal(m["qty"]),
                             unit_price=price, bucket=int(m.get("bucket", StockBucket.ACTUAL)), txn_type_id=tt_id,
                             lot_id=int(m.get("lot_id") or 0), ref_type=ref_type, ref_id=ref_id, note=note[:1000], created_by=user_id, updated_by=user_id))
        touched.add((wh, code, m.get("product_name", ""), m.get("unit", "")))
    db.flush()
    for wh, code, name, unit in touched:
        _recompute(db, company_id, wh, code, name, unit)

"""Tính lại hai thứ của đơn hàng sản xuất đã ghi theo luật cũ (A1 29/12):

1. *NCC nhập kho gần nhất* (`tab_production_order.last_receipt_date`): ngày lớn nhất của lần nhập thành phẩm, mẫu, dư đang có số
   trong sổ (`posted_qty > 0`); lần nhận về kho, trả hàng không tính.
2. Trạng thái tự đặt *Đã có lịch SX* mà chưa có ngày gửi đơn (plan điều 73: cần cả ngày gửi và ngày dự kiến): đặt lại theo luật
   tự động (`refresh_order`, có ghi nhật ký trạng thái). Đơn đặt tay, đã hủy, đã đóng không đụng.

Dùng một lần sau khi dựng mã có bản sửa ở `order_status.apply_receipt_totals`, cho các đơn đã ghi theo luật cũ (lấy cả ngày nhận
về). Mặc định chỉ đếm, không ghi; thêm `--ghi` để ghi. Phần 1 không đổi trạng thái, số trên dòng hay công nợ. Chạy lại được: lần
sau không còn đơn nào lệch.

    docker exec <api> python scripts/tinh_lai_ngay_nhap_san_xuat.py          # đếm
    docker exec <api> python scripts/tinh_lai_ngay_nhap_san_xuat.py --ghi    # ghi
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

PRODUCED_KINDS = (1, 2, 3)   # nhập thành phẩm, nhập mẫu, nhập dư (order_status._PRODUCED_KINDS)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ghi", action="store_true", help="ghi vào cơ sở dữ liệu (mặc định chỉ đếm)")
    args = ap.parse_args()

    import app.core.all_models  # noqa: F401
    from sqlalchemy import func, or_, select

    from app.core.database import SessionLocal
    from app.modules.production.model import ProductionOrder, ProductionReceipt

    newest = (select(func.max(ProductionReceipt.doc_date))
              .where(ProductionReceipt.order_id == ProductionOrder.id, ProductionReceipt.posted_qty > 0,
                     ProductionReceipt.kind.in_(PRODUCED_KINDS))
              .correlate(ProductionOrder).scalar_subquery())
    differs = or_(ProductionOrder.last_receipt_date != newest,
                  ProductionOrder.last_receipt_date.is_(None) & newest.isnot(None),
                  ProductionOrder.last_receipt_date.isnot(None) & newest.is_(None))
    db = SessionLocal()
    try:
        rows = db.query(ProductionOrder.code, ProductionOrder.last_receipt_date, newest).filter(differs).all()
        print(f"Đơn lệch ngày NCC nhập kho gần nhất: {len(rows)}")
        for code, old, new in rows[:20]:
            print(f"  {code}: {old} -> {new}")
        if args.ghi and rows:
            changed = (db.query(ProductionOrder).filter(differs)
                       .update({ProductionOrder.last_receipt_date: newest}, synchronize_session=False))
            db.commit()
            print(f"Đã ghi {changed} đơn")
        elif rows:
            print("Chưa ghi gì; chạy lại với --ghi để ghi")
        fix_scheduled_without_sent(db, args.ghi)
    finally:
        db.close()


def fix_scheduled_without_sent(db, write: bool) -> None:
    """Phần 2 (plan điều 73): đơn tự đặt *Đã có lịch SX* mà chưa có ngày gửi đơn."""
    from app.core.production_codes import ProductionOrderStatus, StatusChangeMode
    from app.modules.production.model import ProductionOrder
    from app.modules.production.order_status import refresh_order, status_label

    rows = (db.query(ProductionOrder)
            .filter(ProductionOrder.status_mode == int(StatusChangeMode.AUTO),
                    ProductionOrder.status == int(ProductionOrderStatus.SCHEDULED),
                    ProductionOrder.sent_date.is_(None), ProductionOrder.closed_at.is_(None),
                    ProductionOrder.is_deleted.is_(False))
            .order_by(ProductionOrder.id).all())
    print(f"Đơn tự đặt Đã có lịch SX mà chưa có ngày gửi: {len(rows)}")
    if not write:
        for order in rows[:20]:
            print(f"  {order.code}")
        if rows:
            print("Chưa ghi gì; chạy lại với --ghi để ghi")
        return
    for order in rows:
        changed = refresh_order(db, order)
        print(f"  {order.code}: {changed['from_label'] + ' -> ' + changed['to_label'] if changed else 'không đổi'}"
              f" ({status_label(order.status)})")
    db.commit()
    print(f"Đã đặt lại {len(rows)} đơn")


if __name__ == "__main__":
    main()

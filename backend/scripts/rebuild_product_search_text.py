"""Dựng lại `tab_product.search_text` cho mọi mã (duoc-CR-809).

Chạy sau `update_invoice_name.py` (script đó sinh SQL thô sửa `invoice_name`, không đi qua bộ đồng bộ `before_flush`),
hoặc khi đổi công thức dựng chuỗi tìm kiếm. Chỉ ghi dòng có giá trị khác; lô 1.000 mã.

  docker compose exec api python -m scripts.rebuild_product_search_text --dry-run   # chỉ đếm
  docker compose exec api python -m scripts.rebuild_product_search_text
"""
import argparse

import app.core.all_models  # noqa: F401
from app.core.database import SessionLocal
from app.modules.product.model import Product
from app.modules.product.search_text import build_product_search_text

BATCH = 1000


def rebuild(db, dry_run: bool = False) -> dict:
    """Trả `{"products": tổng, "changed": số mã đổi chuỗi}`; không dry-run thì commit từng lô."""
    total = changed = 0
    last_id = 0
    while True:
        rows = (db.query(Product).filter(Product.id > last_id).order_by(Product.id).limit(BATCH).all())
        if not rows:
            break
        for p in rows:
            total += 1
            text = build_product_search_text(p.code, p.name, p.trade_name, p.invoice_name, p.hh_code, p.hh_name)
            if text != (p.search_text or ""):
                changed += 1
                if not dry_run:
                    p.search_text = text
        last_id = rows[-1].id
        if dry_run:
            db.rollback()
        else:
            db.commit()
        db.expunge_all()
    return {"products": total, "changed": changed}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="chỉ đếm, không ghi")
    args = ap.parse_args()
    db = SessionLocal()
    try:
        res = rebuild(db, args.dry_run)
    finally:
        db.close()
    print(f"{'[dry-run] ' if args.dry_run else ''}Tổng {res['products']} mã, {'sẽ đổi' if args.dry_run else 'đã đổi'} {res['changed']} chuỗi tìm kiếm.")


if __name__ == "__main__":
    main()

"""Soát giá trị tính chất mồ côi (duoc-CR-811, dòng nghiệm thu C26): dòng `tab_attribute_value` nguồn sản phẩm mà mã không còn.

    docker compose exec -T api python -m scripts.scan_orphan_attribute_values            # chỉ đếm, không ghi
    docker compose exec -T api python -m scripts.scan_orphan_attribute_values --delete   # xóa đúng các dòng mồ côi

`source_id` không có khóa ngoài (khóa đa hình) nên toàn vẹn giữ bằng `delete_product_links`; lệnh này bắt phần lọt (ghi thẳng SQL,
nạp sai). Chỉ in SỐ ĐẾM. Exit 0 khi sạch hoặc đã xóa, 1 khi còn mồ côi mà không có `--delete`.
"""
import argparse
import sys

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

import app.core.all_models  # noqa: F401 — nạp đủ model
from app.core.database import SessionLocal
from app.core.product_codes import AttributeSourceType
from app.modules.product.model import Product
from app.modules.product_attribute.model import AttributeValue


def orphan_condition():
    """Dòng nguồn sản phẩm mà không còn mã có id đó."""
    return (AttributeValue.source_type == AttributeSourceType.PRODUCT,
            ~select(Product.id).where(Product.id == AttributeValue.source_id).exists())


def scan(db: Session, delete_rows: bool = False) -> int:
    """Số dòng mồ côi tìm thấy; `delete_rows` thì xóa (commit) đúng các dòng đó."""
    cond = orphan_condition()
    found = db.execute(select(func.count()).select_from(AttributeValue).where(*cond)).scalar() or 0
    if found and delete_rows:
        db.execute(delete(AttributeValue).where(*cond).execution_options(synchronize_session=False))
        db.commit()
    return int(found)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--delete", action="store_true", help="xóa các dòng mồ côi (mặc định chỉ đếm)")
    args = ap.parse_args()
    with SessionLocal() as db:
        found = scan(db, args.delete)
    print(f"giá trị tính chất mồ côi: {found}" + (" (đã xóa)" if found and args.delete else ""))
    return 1 if found and not args.delete else 0


if __name__ == "__main__":
    sys.exit(main())

"""Thương hiệu của dòng nhập kho (bao-CR-810, luật chủ dự án chốt 11/12/2026; A1 chốt lại L3 sau bản rà D18/D19 vòng 3 C4).

MỌI lối nhập (nhận theo ĐMH, màn thủ kho, phiếu nhập lập tay bỏ trống thương hiệu, nạp tồn ban đầu, gộp tồn Thu mua) lấy thương hiệu
của mã; mã chưa có thương hiệu thì **DEGO**. Một luật cho mọi lối để cùng mã ở cùng kho không tách hai dòng tồn theo đường vào.
Danh mục chưa có thương hiệu DEGO thì trả trống (dòng tồn không thương hiệu, nhãn *Chưa có thương hiệu*); đường nạp tồn ban đầu tự
khai DEGO khi ghi.
"""
from sqlalchemy import func
from sqlalchemy.orm import Session

DEFAULT_BRAND_CODE = "DEGO"
NO_BRAND_LABEL = "Chưa có thương hiệu"
#  Dòng nhận hàng (chưa nhập) của mã chưa có thương hiệu: nói trước nhập kho sẽ lấy DEGO (A1 chốt 14/12).
NO_BRAND_RECEIPT_LABEL = "Chưa có thương hiệu (nhập kho là DEGO)"


def find_default_brand_id(db: Session) -> int | None:
    """Id thương hiệu DEGO trong danh mục (so mã không phân biệt hoa thường); chưa có thì None."""
    from app.modules.product.model import ProductBrand

    return db.query(ProductBrand.id).filter(func.upper(ProductBrand.code) == DEFAULT_BRAND_CODE).order_by(ProductBrand.id).limit(1).scalar()


def resolve_receipt_brand(db: Session, product, default_id: int | None = None) -> int | None:
    """Thương hiệu của dòng nhập: thương hiệu của mã, không có thì DEGO. `default_id`: id DEGO đã tra sẵn cho vòng lặp nhiều dòng
    (0 = đã tra, danh mục chưa có DEGO)."""
    if product is not None and product.brand_id:
        return product.brand_id
    if default_id is None:
        default_id = find_default_brand_id(db)
    return default_id or None

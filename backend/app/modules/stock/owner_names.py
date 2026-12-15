"""Tên chủ hàng của dòng tồn / dòng phiếu kho (bao-CR-810, A1 chốt 15/12/2026).

`owner_type` (`StockOwner`) quyết bảng tra (tài liệu Kho 01, cột `owner_id` không có khóa ngoài vì trỏ nhiều loại bảng):

- 1 của mình: tên công ty của dòng (`company_id`), `owner_id` là 0;
- 3 của nơi gia công: tên nhà cung cấp (nơi gia công là nhà cung cấp gia công) theo `owner_id`;
- 2 của khách: chưa có danh mục khách hàng, để trống.

Không tra được (id 0, đã xóa, loại lạ) thì để trống. Một hàm dùng chung, gom mỗi bảng một truy vấn cho cả trang.
"""
from collections.abc import Iterable

from sqlalchemy.orm import Session

from app.core.stock_codes import StockOwner

OwnerKey = tuple[int, int, int | None]      # (owner_type, owner_id, company_id của dòng)


def list_owner_names(db: Session, keys: Iterable[OwnerKey]) -> dict[OwnerKey, str]:
    """Tên chủ hàng cho từng khóa (loại chủ hàng, id chủ hàng, công ty của dòng)."""
    from app.modules.company.model import Company
    from app.modules.supplier.model import Supplier

    keys = {(int(t or StockOwner.OWN), int(o or 0), c) for t, o, c in keys}
    company_ids = {c for t, _, c in keys if t == StockOwner.OWN and c}
    supplier_ids = {o for t, o, _ in keys if t == StockOwner.PROCESSOR and o}
    companies = dict(db.query(Company.id, Company.name).filter(Company.id.in_(company_ids)).all()) if company_ids else {}
    suppliers = dict(db.query(Supplier.id, Supplier.name).filter(Supplier.id.in_(supplier_ids)).all()) if supplier_ids else {}
    out: dict[OwnerKey, str] = {}
    for t, o, c in keys:
        if t == StockOwner.OWN:
            out[(t, o, c)] = companies.get(c, "") or ""
        elif t == StockOwner.PROCESSOR:
            out[(t, o, c)] = suppliers.get(o, "") or ""
        else:
            out[(t, o, c)] = ""
    return out

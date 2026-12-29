"""Dụng cụ dùng chung cho bài kiểm P5 phần Sản phẩm: mã theo nhà cung cấp (duoc-CR-815).

Dữ liệu GIẢ: mã số 9 của `03-truy-xuat.py` (CHT9001, NAP9001 Cái; NLT9001 Kg; HH9036 Chai), VTK9001 (trống đơn vị tồn), HH9099 (ngưng);
nhà cung cấp *Nơi gia công A (giả)* `NGC9001`, *Nhà cung cấp B (giả)* `NCC9002`, `NCC9003` (đã ngưng); mã bên họ `A-001`, `A-001-L`,
`A-002`. Không chép mã, tên, mã bên họ nào của dữ liệu thật.
"""
from types import SimpleNamespace
from unittest.mock import patch

from app.core import supplier_code_codes as sc
from app.modules.product_supplier_code import approve_service as ap
from app.modules.product_supplier_code import write_service as ws
from app.modules.product_supplier_code.model import ProductSupplierCode
from app.modules.supplier.model import Supplier
from san_pham_p1_factory_cr809 import add_product, add_unit, fk_db, no_sync  # noqa: F401

USER = 1
PENDING, APPROVED, STOPPED = (int(x) for x in sc.SupplierCodeStatus)


def make_world(db) -> SimpleNamespace:
    """Đơn vị (Cái, Thùng đếm / đóng gói; Gram, Kg, Tấn khối lượng; ML, Lít thể tích), sáu mã, ba nhà cung cấp."""
    u = SimpleNamespace(
        cai=add_unit(db, "Cái", category=1, must_be_whole=True),
        thung=add_unit(db, "Thùng", category=6),
        gram=add_unit(db, "Gram", category=2, is_base=True, factor_to_base=1),
        kg=add_unit(db, "Kg", category=2, factor_to_base=1000),
        tan=add_unit(db, "Tấn", category=2, factor_to_base=1_000_000),
        ml=add_unit(db, "ML", category=3, is_base=True, factor_to_base=1),
        lit=add_unit(db, "Lít", category=3, factor_to_base=1000),
        chai=add_unit(db, "Chai", category=1, must_be_whole=True),
    )

    def prod(code, unit=None, **kw):
        extra = {"stock_unit_id": unit.id, "unit": unit.name} if unit is not None else {}
        return add_product(db, code, name=f"{code} (giả)", **extra, **kw)

    p = SimpleNamespace(cht=prod("CHT9001", u.cai), nap=prod("NAP9001", u.cai), nlt=prod("NLT9001", u.kg),
                        hh=prod("HH9036", u.chai), vtk=prod("VTK9001"), old=prod("HH9099", u.cai, is_active=False, biz_status=3))
    s = SimpleNamespace(
        a=_supplier(db, "NGC9001", "Nơi gia công A (giả)"),
        b=_supplier(db, "NCC9002", "Nhà cung cấp B (giả)"),
        off=_supplier(db, "NCC9003", "Nhà cung cấp C (giả)", is_active=False))
    return SimpleNamespace(db=db, u=u, p=p, s=s)


def _supplier(db, code, name, **kw) -> Supplier:
    row = Supplier(code=code, name=name, **kw)
    db.add(row)
    db.commit()
    return row


def add_pair(db, product, supplier, code="A-001", *, approve=False, condition=1, **fields) -> ProductSupplierCode:
    """Thêm cặp qua SERVICE rồi duyệt; `approve=False` dựng cặp CHỜ DUYỆT như dữ liệu trước duoc-CR-922 (nay thêm là hiệu lực ngay). Mã trống (dữ liệu cũ, duoc-CR-914 đã chặn thêm mới) thì chèn thẳng."""
    if not code:
        return raw_pair(db, product, supplier, code, status=1, condition=condition, **fields)
    body = {"product_id": product.id, "supplier_id": supplier.id, "supplier_item_code": code, "stock_condition": condition, **fields}
    with patch.object(ws, "make_effective"):
        pair = ws.create_pair(db, body, USER).pair
    if approve:
        ap.approve_pairs(db, [pair.id], USER)
        db.refresh(pair)
    return pair


def raw_pair(db, product, supplier, code, *, status=APPROVED, condition=1, **kw) -> ProductSupplierCode:
    """Chèn ORM THẲNG (qua mặt service): dựng dữ liệu cũ mơ hồ, hai cặp trùng chuẩn hóa..."""
    row = ProductSupplierCode(product_id=product.id, supplier_id=supplier.id, supplier_item_code=code, status=status,
                              stock_condition=condition, **kw)
    db.add(row)
    db.commit()
    return row

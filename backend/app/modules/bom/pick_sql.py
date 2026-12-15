"""Bộ chọn bản và chọn dòng định mức dạng SQL, chỉ đọc (duoc-CR-825, P8 phần Sản phẩm, phase 01 mục 3, 4).

Vì sao có bản SQL bên cạnh `pick.py`: cụm Giá nguyên vật liệu cần NỐI kết quả chọn với sổ giá ngay trong SQL (CR-784 đo 6,7 s xuống 0,24 s),
còn `pick_boms` chọn trong Python nên không nối được. Hai truy vấn con dưới đây là MỘT chỗ duy nhất định nghĩa "bản nào" và "dòng nào";
sáu hàm đọc của cụm đều đi qua đó để số sản phẩm dùng, số cặp Lịch sử và chi phí không lệch nhau.

  * `chosen_internal_boms(product_codes)`: mỗi mã một bản. Tương đương `pick_boms(mode="exact", processor_id=None, purpose=1,
    company_id=None)` rơi sang `mode="card"` lấy `candidates[0]`: chỉ bản trạng thái 3, mặc định, nội bộ, không công ty; nơi làm dùng chung
    đứng trước, rồi `version_no`, rồi `id`. Khóa duy nhất `uq_tab_bom_default` bảo đảm tối đa một bản mỗi bộ nên thứ tự đó đúng cả ba nhánh.
    Cụm Giá nguyên vật liệu không có ghim nên bỏ ghim. Bài T-01 so từng mã với `pick_boms` (SQLite và MySQL).
  * `chosen_packaging_lines(product_codes, component_codes)`: mỗi (bản, vai) một dòng, chỉ vai 1 đến 5 (`PACKAGING_ROLES`, bài canh
    soi điều kiện `line_role BETWEEN 1 AND 5` trong tệp này), chỉ dòng có `component_id`. LỌC trước, CHỌN sau; bên lo quyết theo dòng đã chọn.

KHÔNG import `pick_boms` / `select_bom` từ đây sang `packaging_cost/`: bài canh P6 đòi mọi nơi gọi chúng phải ghi dấu xem công thức.
"""
from collections.abc import Iterable

from sqlalchemy import Subquery, case, func, select
from sqlalchemy.orm import aliased

from app.core.bom_codes import PACKAGING_ROLES, BomPurpose, BomStatus, BomSupplier
from app.modules.product.model import Product

from .model import Bom, BomLine

#  Bên khác lo (khách, nơi gia công): vai đó không tính tiền, không vào tập mã (Q2, Q13).
OUTSOURCED_SUPPLIERS = (int(BomSupplier.CLIENT), int(BomSupplier.PROCESSOR))
ROLE_MIN, ROLE_MAX = min(PACKAGING_ROLES), max(PACKAGING_ROLES)


def _codes(values: Iterable[str]) -> list[str]:
    return [str(v) for v in values]


def chosen_internal_boms(product_codes: Iterable[str] | None = None) -> Subquery:
    """Truy vấn con `(id, product_id, carton_qty, box_qty, base_qty, base_unit_id)`: đúng một bản nội bộ hiệu lực mỗi mã.

    `product_codes` (không None) lọc ở WHERE BÊN TRONG, trước `ROW_NUMBER`, để MySQL không vật chất hóa cả `tab_bom`.
    """
    order = (case((Bom.processor_id.is_(None), 0), else_=1), Bom.version_no, Bom.id)
    inner = select(Bom.id, Bom.product_id, Bom.carton_qty, Bom.box_qty, Bom.base_qty, Bom.base_unit_id,
                   func.row_number().over(partition_by=Bom.product_id, order_by=order).label("rn")
                   ).where(Bom.status == int(BomStatus.ACTIVE), Bom.is_default.is_(True),
                           Bom.purpose == int(BomPurpose.INTERNAL), Bom.company_id.is_(None))
    if product_codes is not None:
        inner = inner.where(Bom.product_id.in_(select(Product.id).where(Product.code.in_(_codes(product_codes)))))
    sub = inner.subquery("chosen_boms")
    return (select(sub.c.id, sub.c.product_id, sub.c.carton_qty, sub.c.box_qty, sub.c.base_qty, sub.c.base_unit_id)
            .where(sub.c.rn == 1).subquery("chosen_internal_boms"))


def chosen_packaging_lines(product_codes: Iterable[str] | None = None,
                           component_codes: Iterable[str] | None = None) -> Subquery:
    """Truy vấn con một dòng mỗi (bản, vai) cho vai 1 đến 5, CỘNG cả dòng do bên khác lo (cột `supplied_by` để nơi dùng tự lọc).

    Cột: `bom_id, product_id, fg_code, fg_name, legal_name, stock_unit_id, carton_qty, box_qty, base_qty, base_unit_id, line_role,
    component_id, code, comp_unit_id, qty, qty_basis, unit_id, supplied_by, loss_pct, line_count`. `legal_name` là cột CHỮ của
    `tab_product` (C2: không nối `tab_legal_name`). `component_codes` (không None) chỉ giữ bản có ít nhất một dòng vai 1 đến 5 mang
    mã đó (đi theo chỉ mục `ix_tab_bom_line_component`) nhưng vẫn trả đủ dòng đã chọn của bản giữ lại; nơi gọi tự lọc `code` ở ngoài.
    """
    boms = chosen_internal_boms(product_codes)
    in_role = BomLine.line_role.between(ROLE_MIN, ROLE_MAX)
    inner = (select(BomLine.bom_id, BomLine.line_role, BomLine.component_id, BomLine.qty, BomLine.qty_basis, BomLine.unit_id,
                    BomLine.supplied_by, BomLine.loss_pct,
                    func.row_number().over(partition_by=(BomLine.bom_id, BomLine.line_role),
                                           order_by=(BomLine.line_no, BomLine.id)).label("rn"),
                    func.count().over(partition_by=(BomLine.bom_id, BomLine.line_role)).label("line_count"))
             .join(boms, BomLine.bom_id == boms.c.id).where(in_role, BomLine.component_id.is_not(None)))
    if component_codes is not None:
        has_code = (select(BomLine.bom_id).join(Product, Product.id == BomLine.component_id)
                    .where(in_role, Product.code.in_(_codes(component_codes))))
        inner = inner.where(BomLine.bom_id.in_(has_code))
    sub = inner.subquery("packaging_lines")
    maker, comp = aliased(Product), aliased(Product)
    return (select(sub.c.bom_id, boms.c.product_id, maker.code.label("fg_code"), maker.name.label("fg_name"),
                   maker.legal_name.label("legal_name"), maker.stock_unit_id.label("stock_unit_id"), boms.c.carton_qty,
                   boms.c.box_qty, boms.c.base_qty, boms.c.base_unit_id, sub.c.line_role, sub.c.component_id,
                   comp.code.label("code"), comp.stock_unit_id.label("comp_unit_id"), sub.c.qty, sub.c.qty_basis,
                   sub.c.unit_id, sub.c.supplied_by, sub.c.loss_pct, sub.c.line_count)
            .select_from(sub).join(boms, boms.c.id == sub.c.bom_id)
            .join(maker, maker.id == boms.c.product_id).join(comp, comp.id == sub.c.component_id)
            .where(sub.c.rn == 1, comp.code != "").subquery("chosen_packaging_lines"))

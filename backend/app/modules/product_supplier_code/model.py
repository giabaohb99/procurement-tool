"""Bảng cặp mã nhà cung cấp của phần Sản phẩm (duoc-CR-815, tệp 01 mục 4.7).

`tab_product_supplier_code`: mã của mình với mã bên nhà cung cấp (kèm tên, đơn vị, hệ số bên họ) theo tình trạng hàng.

CÔNG THỨC HỆ SỐ: `lượng của mình (tính theo đơn vị tồn của mã) = lượng bên họ x conversion_factor`, tức 1 đơn vị bên họ bằng
`conversion_factor` đơn vị tồn của mình.

Chỉ import `core.base_model` (khuôn `bom/model.py`): khóa ngoài sang bảng khác viết bằng chuỗi, nên `product/service.py`,
`supplier/service.py` đếm tham chiếu import được model này mà không tạo vòng import. Hai cột sinh (`default_slot`, `resolve_slot`)
là KIỂU ẢO, KHÔNG BAO GIỜ gán; `NULL` không đụng khóa duy nhất nên chỉ dòng mặc định / dòng đã duyệt có mã bị so:
  * `uq_tab_psc_default`  mỗi bộ (mã, nhà cung cấp, tình trạng) tối đa một dòng mặc định (luật 22);
  * `uq_tab_psc_resolve`  mỗi bộ (nhà cung cấp, mã bên họ, tình trạng) chỉ MỘT cặp đã duyệt có mã (đổi ngược không mơ hồ).
Bảng GHIM collation `utf8mb4_unicode_ci` (không kế thừa mặc định của máy chủ `utf8mb4_0900_ai_ci`): so mã không phân biệt hoa
thường, dấu, khoảng trắng cuối; `Đ` khác `D`. Tùy chọn này chỉ MySQL hiểu, SQLite bỏ qua (nên service chuẩn hóa trước khi so).
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (BigInteger, Boolean, Computed, DateTime, ForeignKey, Index, Numeric, SmallInteger, String, UniqueConstraint,
                        text)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base
from app.core import supplier_code_codes  # noqa: F401  (đăng ký bộ mã)


class ProductSupplierCode(Base, AuditMixin):
    """Một cặp mã: mã của mình <-> mã bên nhà cung cấp, theo tình trạng hàng."""

    __tablename__ = "tab_product_supplier_code"
    __table_args__ = (
        UniqueConstraint("supplier_id", "supplier_item_code", "product_id", "stock_condition", name="uq_tab_psc_pair"),
        UniqueConstraint("product_id", "supplier_id", "stock_condition", "default_slot", name="uq_tab_psc_default"),
        UniqueConstraint("supplier_id", "supplier_item_code", "stock_condition", "resolve_slot", name="uq_tab_psc_resolve"),
        Index("ix_tab_psc_status", "status"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_product.id", ondelete="RESTRICT"))
    supplier_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_supplier.id", ondelete="RESTRICT"))
    supplier_item_code: Mapped[str] = mapped_column(String(100), default="", server_default="")     # rỗng được: họ chỉ có tên
    supplier_item_name: Mapped[str] = mapped_column(String(255), default="", server_default="")
    supplier_unit_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_unit.id", ondelete="RESTRICT"), nullable=True)
    conversion_factor: Mapped[Decimal] = mapped_column(Numeric(18, 6), default=Decimal(1), server_default="1")
    stock_condition: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")       # `StockCondition` 1, 2, 3
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))
    status: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")                # `SupplierCodeStatus`
    approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    approved_by: Mapped[int | None] = mapped_column(BigInteger, nullable=True)                      # như `created_by`: không khóa ngoài
    note: Mapped[str] = mapped_column(String(500), default="", server_default="")
    default_slot: Mapped[int | None] = mapped_column(
        SmallInteger, Computed("CASE WHEN is_default = 1 THEN 1 END", persisted=False), nullable=True)
    resolve_slot: Mapped[int | None] = mapped_column(
        SmallInteger, Computed("CASE WHEN status = 2 AND supplier_item_code <> '' THEN 1 END", persisted=False), nullable=True)

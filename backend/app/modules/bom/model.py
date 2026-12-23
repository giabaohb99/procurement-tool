"""Hai bảng định mức của phần Sản phẩm (duoc-CR-814, tệp 01 mục 4.4, 4.5).

  * `tab_bom`       một bản định mức của một mã (nhiều bản: nhiều nơi làm, nhiều quy cách, dòng dõi `replaces_bom_id`)
  * `tab_bom_line`  thành phần của một bản; `component_id` trỏ MÃ BẤT KỲ nên định mức nhiều tầng

Chỉ import `core.base_model` (khuôn `legal_name/model.py`): khóa ngoài sang bảng khác viết bằng chuỗi, nên `product/service.py` đếm
tham chiếu import được model này mà không tạo vòng import. Ba cột sinh (`default_slot`, `processor_key`, `company_key`) là KIỂU ẢO,
KHÔNG BAO GIỜ gán; khóa duy nhất `uq_tab_bom_default` trên chúng để cơ sở dữ liệu tự chặn hai bản mặc định cùng bộ.
Xóa bản kéo theo dòng: khai CẢ `ondelete="CASCADE"` lẫn `relationship(cascade=...)`; luôn xóa qua ORM để bộ theo dõi ghi từng dòng
con, CẤM `query.delete()` trên hai bảng này.
"""
from datetime import date
from decimal import Decimal

from sqlalchemy import (BigInteger, Boolean, Computed, Date, ForeignKey, Index, Integer, Numeric, SmallInteger, String,
                        UniqueConstraint, text)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base_model import AuditMixin, Base
from app.core import bom_codes  # noqa: F401  (đăng ký bộ mã)


class Bom(Base, AuditMixin):
    """Một bản định mức của một mã được làm ra."""

    __tablename__ = "tab_bom"
    __table_args__ = (
        UniqueConstraint("code", name="uq_tab_bom_code"),
        UniqueConstraint("product_id", "version_no", name="uq_tab_bom_product_version"),
        UniqueConstraint("replaces_bom_id", name="uq_tab_bom_replaces"),
        UniqueConstraint("default_slot", "processor_key", "purpose", "company_key", name="uq_tab_bom_default"),
        Index("ix_tab_bom_processor_status", "processor_id", "status"),
        Index("ix_tab_bom_updated_at", "updated_at"),
    )

    code: Mapped[str] = mapped_column(String(64))
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_product.id", ondelete="RESTRICT"))
    product_code: Mapped[str] = mapped_column(String(50), default="", server_default="")
    version_no: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    replaces_bom_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_bom.id", ondelete="RESTRICT"), nullable=True)
    status: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")             # `BomStatus`
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))
    processor_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_supplier.id", ondelete="RESTRICT"), nullable=True)           # NULL = dùng chung
    carton_qty: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    box_qty: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    base_qty: Mapped[Decimal] = mapped_column(Numeric(18, 4), default=Decimal(1), server_default="1")
    base_unit_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_unit.id", ondelete="RESTRICT"))
    density: Mapped[Decimal | None] = mapped_column(Numeric(10, 4), nullable=True)
    purpose: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")             # `BomPurpose`
    company_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_company.id", ondelete="RESTRICT"), nullable=True)
    valid_from: Mapped[date | None] = mapped_column(Date, nullable=True)
    valid_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    note: Mapped[str] = mapped_column(String(500), default="", server_default="")
    import_batch_id: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")      # ngoại lệ mục 4.0: không khóa ngoài
    default_slot: Mapped[int | None] = mapped_column(
        BigInteger, Computed("CASE WHEN status = 3 AND is_default = 1 THEN product_id END", persisted=False), nullable=True)
    processor_key: Mapped[int] = mapped_column(BigInteger, Computed("COALESCE(processor_id, 0)", persisted=False))
    company_key: Mapped[int] = mapped_column(BigInteger, Computed("COALESCE(company_id, 0)", persisted=False))

    lines: Mapped[list["BomLine"]] = relationship(
        back_populates="bom", cascade="all, delete-orphan", order_by="BomLine.line_no, BomLine.id",
        foreign_keys="BomLine.bom_id")


class BomLine(Base, AuditMixin):
    """Một thành phần của bản định mức."""

    __tablename__ = "tab_bom_line"
    __table_args__ = (
        Index("ix_tab_bom_line_bom_no", "bom_id", "line_no"),                   # KHÔNG unique: đổi chỗ hai dòng không vướng
        Index("ix_tab_bom_line_component", "component_id", "line_role", "bom_id"),
        Index("ix_tab_bom_line_pinned", "component_bom_id"),
        Index("ix_tab_bom_line_same_as", "same_as_product_id"),
    )

    bom_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_bom.id", ondelete="CASCADE"))
    line_no: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")
    line_role: Mapped[int] = mapped_column(SmallInteger, default=7, server_default="7")          # `BomLineRole`
    component_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_product.id", ondelete="RESTRICT"), nullable=True)
    component_code: Mapped[str] = mapped_column(String(50), default="", server_default="")
    component_text: Mapped[str] = mapped_column(String(255), default="", server_default="")
    component_bom_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_bom.id", ondelete="RESTRICT"), nullable=True)               # ghim bản của thành phần
    qty: Mapped[Decimal | None] = mapped_column(Numeric(18, 6), nullable=True)
    qty_basis: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")         # `BomQtyBasis`
    unit_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tab_unit.id", ondelete="RESTRICT"), nullable=True)
    density: Mapped[Decimal | None] = mapped_column(Numeric(10, 4), nullable=True)
    loss_pct: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    supplied_by: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")        # `BomSupplier`
    same_as_product_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_product.id", ondelete="RESTRICT"), nullable=True)
    note: Mapped[str] = mapped_column(String(255), default="", server_default="")

    bom: Mapped[Bom] = relationship(back_populates="lines", foreign_keys=[bom_id])


class BomFee(Base, AuditMixin):
    """Phí gia công của một bản (duoc-CR-876): tiền cho 1 `base_unit` đầu ra, chưa VAT.

    Tách khỏi `tab_bom_line` có chủ ý: người có `bom.read` thấy dòng, lịch sử, tệp xuất nhưng KHÔNG được thấy tiền (khóa `bom_cost`);
    phí đổi theo thời giá nên bản đang hiệu lực vẫn sửa được mà không phải lập bản thay.
    """

    __tablename__ = "tab_bom_fee"
    __table_args__ = (UniqueConstraint("bom_id", "fee_role", name="uq_tab_bom_fee_role"),)

    bom_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_bom.id", ondelete="CASCADE"))
    fee_role: Mapped[int] = mapped_column(SmallInteger)                                          # `BomLineRole` 11, 12, 13
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2))

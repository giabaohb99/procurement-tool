"""Bảng `tab_supplier_license`: giấy phép của nhà cung cấp, dùng cho nơi gia công (bao-CR-818, phase-01 mục 2.2).

Gia hạn = thêm giấy mới có `replaces_id` trỏ giấy cũ, giấy cũ `is_active = false` trong cùng giao dịch (cùng khuôn giấy pháp lý P3).
`ux_supplier_license_replaces` duy nhất: một giấy chỉ bị thay một lần (MySQL cho nhiều NULL). Khóa ngoài sang nhà cung cấp giữ
`RESTRICT`: xóa nhà cung cấp còn giấy thì bộ đếm `supplier/service.count_references` báo trước, không 500.
"""
from datetime import date

from sqlalchemy import BigInteger, Boolean, Date, ForeignKey, Index, SmallInteger, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base


class SupplierLicense(Base, AuditMixin):
    """Một giấy phép của một nhà cung cấp."""

    __tablename__ = "tab_supplier_license"
    __table_args__ = (
        Index("ix_supplier_license_supplier", "supplier_id", "is_active"),
        Index("ix_supplier_license_valid_to", "valid_to"),
        UniqueConstraint("replaces_id", name="ux_supplier_license_replaces"),
    )

    supplier_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_supplier.id", ondelete="RESTRICT"))
    license_type: Mapped[int] = mapped_column(SmallInteger)                         # `SupplierLicenseType`
    license_name: Mapped[str] = mapped_column(String(255), default="", server_default="")
    license_no: Mapped[str] = mapped_column(String(100), default="", server_default="")
    issuer: Mapped[str] = mapped_column(String(255), default="", server_default="")
    issued_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    valid_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_perpetual: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))
    is_renewing: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))
    renewal_note: Mapped[str] = mapped_column(String(255), default="", server_default="")
    replaces_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_supplier_license.id", ondelete="SET NULL"), nullable=True)
    note: Mapped[str] = mapped_column(String(500), default="", server_default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("1"))

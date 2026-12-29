"""Sáu bảng pháp lý của phần Sản phẩm (duoc-CR-812, tệp 01 mục 4.8): nhiều với nhiều, chỉ cảnh báo.

  * `tab_legal_name`          pháp lý dùng chung (một pháp lý nhiều mã). Hai pháp lý được trùng tên, phân biệt bằng mã và bên thuê
  * `tab_legal_name_product`  mã nào gắn pháp lý nào (một mã nhiều pháp lý, duoc-CR-919)
  * `tab_legal_record`        hồ sơ: mỗi pháp lý đúng MỘT hồ sơ (duoc-CR-919)
  * `tab_legal_record_party`  các bên của hồ sơ
  * `tab_legal_document`      giấy tờ của hồ sơ (gia hạn = thêm giấy mới, ngưng giấy cũ)
  * `tab_legal_record_scope`  hồ sơ áp cho ai: mỗi dòng đúng MỘT trong thương hiệu / công ty / nơi gia công / mã

Chỉ import `core.base_model` (khuôn `product/model.py`): khóa ngoài sang bảng khác viết bằng chuỗi, nên
`product/legal_name_sync.py` import được `LegalName` ở đầu tệp mà không tạo vòng import.

Xóa tên kéo theo con: khai CẢ `ondelete="CASCADE"` lẫn `relationship(cascade="all, delete-orphan")`. Mã luôn xóa qua ORM để bộ theo
dõi ghi từng dòng con; CẤM `query.delete()` trên các bảng này. Bốn khóa ngoài của `tab_legal_record_scope` PHẢI giữ `RESTRICT`:
MySQL cấm cột nằm trong `CHECK` mang hành động tham chiếu (lỗi 3823).
"""
from datetime import date

from sqlalchemy import (BigInteger, Boolean, CheckConstraint, Date, ForeignKey, Index, Integer, SmallInteger, String,
                        UniqueConstraint, event, text)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base_model import AuditMixin, Base
from app.core.text_fold import fold
from app.core import legal_codes  # noqa: F401  (đăng ký bộ mã)

SEARCH_TEXT_MAX = 800


class LegalName(Base, AuditMixin):
    """Pháp lý dùng chung; `tab_product.legal_name_id` trỏ tới pháp lý CHÍNH của mã, đủ bộ nằm ở `LegalNameProduct`."""

    __tablename__ = "tab_legal_name"
    __table_args__ = (
        UniqueConstraint("code", name="uq_tab_legal_name_code"),
        Index("ix_tab_legal_name_name", "name"),              # KHÔNG duy nhất: mỗi bên thuê một pháp lý cùng tên
        Index("ix_tab_legal_name_category", "category"),
    )

    code: Mapped[str] = mapped_column(String(50))
    name: Mapped[str] = mapped_column(String(255))
    category: Mapped[int] = mapped_column(SmallInteger, default=9, server_default="9")           # `LegalCategory`
    active_ingredient: Mapped[str] = mapped_column(String(500), default="", server_default="")
    search_text: Mapped[str] = mapped_column(String(SEARCH_TEXT_MAX), default="", server_default="")  # hệ thống dựng
    note: Mapped[str] = mapped_column(String(500), default="", server_default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("1"))

    records: Mapped[list["LegalRecord"]] = relationship(
        back_populates="legal_name", cascade="all, delete-orphan", order_by="LegalRecord.record_no, LegalRecord.id")


class LegalNameProduct(Base, AuditMixin):
    """Một mã gắn một pháp lý. Ghi qua `product_link_service`; bộ `before_flush` của mã tự thêm dòng cho pháp lý chính."""

    __tablename__ = "tab_legal_name_product"
    __table_args__ = (
        UniqueConstraint("product_id", "legal_name_id", name="uq_tab_legal_name_product"),
        Index("ix_tab_legal_name_product_name", "legal_name_id"),
    )

    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_product.id", ondelete="CASCADE"))
    legal_name_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_legal_name.id", ondelete="RESTRICT"))

    product: Mapped["Product"] = relationship("Product")  # noqa: F821  (chuỗi: tránh vòng import)


class LegalRecord(Base, AuditMixin):
    """Hồ sơ của một pháp lý, đúng một dòng mỗi pháp lý; `record_no` luôn là 1 (giữ cột cho dữ liệu cũ)."""

    __tablename__ = "tab_legal_record"
    __table_args__ = (
        UniqueConstraint("legal_name_id", name="uq_tab_legal_record_name"),
        UniqueConstraint("source_ref", name="uq_tab_legal_record_source_ref"),
        Index("ix_tab_legal_record_biz", "biz_status"),
        Index("ix_tab_legal_record_invoice_company", "invoice_in_company_id"),
    )

    legal_name_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_legal_name.id", ondelete="CASCADE"))
    record_no: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    biz_status: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")         # `LegalBizStatus`
    ownership_type: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")     # `LegalOwnership`
    supply_mode: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")        # `LegalSupplyMode`
    invoice_in_company_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_company.id", ondelete="RESTRICT"), nullable=True)
    document_url: Mapped[str] = mapped_column(String(500), default="", server_default="")
    source_ref: Mapped[str | None] = mapped_column(String(100), nullable=True)                   # dấu vết script nạp; NULL được
    note: Mapped[str] = mapped_column(String(500), default="", server_default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("1"))

    legal_name: Mapped[LegalName] = relationship(back_populates="records")
    parties: Mapped[list["LegalRecordParty"]] = relationship(
        back_populates="record", cascade="all, delete-orphan", order_by="LegalRecordParty.id")
    documents: Mapped[list["LegalDocument"]] = relationship(
        back_populates="record", cascade="all, delete-orphan", order_by="LegalDocument.id")
    scopes: Mapped[list["LegalRecordScope"]] = relationship(
        back_populates="record", cascade="all, delete-orphan", order_by="LegalRecordScope.id")


class LegalRecordParty(Base, AuditMixin):
    """Một bên của hồ sơ (cho thuê, nhận thuê tên, đứng tên đăng ký...)."""

    __tablename__ = "tab_legal_record_party"
    __table_args__ = (
        Index("ix_tab_legal_record_party_role", "legal_record_id", "party_role"),
        Index("ix_tab_legal_record_party_company", "company_id"),
        Index("ix_tab_legal_record_party_supplier", "supplier_id"),
    )

    legal_record_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_legal_record.id", ondelete="CASCADE"))
    party_role: Mapped[int] = mapped_column(SmallInteger, default=9, server_default="9")         # `LegalPartyRole`
    party_name: Mapped[str] = mapped_column(String(255), default="", server_default="")
    company_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tab_company.id", ondelete="RESTRICT"), nullable=True)
    supplier_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tab_supplier.id", ondelete="RESTRICT"), nullable=True)
    note: Mapped[str] = mapped_column(String(255), default="", server_default="")

    record: Mapped[LegalRecord] = relationship(back_populates="parties")


class LegalDocument(Base, AuditMixin):
    """Giấy tờ của hồ sơ. Gia hạn xong = thêm dòng mới, ngưng dòng cũ (`is_active = false`)."""

    __tablename__ = "tab_legal_document"
    __table_args__ = (
        Index("ix_tab_legal_document_type", "legal_record_id", "doc_type"),
        Index("ix_tab_legal_document_valid_to", "valid_to"),
        Index("ix_tab_legal_document_supplier", "supplier_id"),
    )

    legal_record_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_legal_record.id", ondelete="CASCADE"))
    doc_type: Mapped[int] = mapped_column(SmallInteger)                                          # `LegalDocType`
    doc_no: Mapped[str] = mapped_column(String(100), default="", server_default="")
    issued_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    valid_from: Mapped[date | None] = mapped_column(Date, nullable=True)
    valid_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_perpetual: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))
    is_renewing: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))
    renewal_note: Mapped[str] = mapped_column(String(255), default="", server_default="")
    supplier_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tab_supplier.id", ondelete="RESTRICT"), nullable=True)
    note: Mapped[str] = mapped_column(String(500), default="", server_default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("1"))

    record: Mapped[LegalRecord] = relationship(back_populates="documents")


class LegalRecordScope(Base, AuditMixin):
    """Hồ sơ áp cho ai: mỗi dòng trỏ ĐÚNG một đối tượng (`ck_legal_scope_one`)."""

    __tablename__ = "tab_legal_record_scope"
    __table_args__ = (
        Index("ix_tab_legal_record_scope_record", "legal_record_id"),
        Index("ix_tab_legal_record_scope_brand", "brand_id"),
        Index("ix_tab_legal_record_scope_company", "company_id"),
        Index("ix_tab_legal_record_scope_supplier", "supplier_id"),
        Index("ix_tab_legal_record_scope_product", "product_id"),
        CheckConstraint(
            "(brand_id IS NOT NULL) + (company_id IS NOT NULL) + (supplier_id IS NOT NULL) + (product_id IS NOT NULL) = 1",
            name="ck_legal_scope_one"),
    )

    legal_record_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_legal_record.id", ondelete="CASCADE"))
    brand_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tab_product_brand.id", ondelete="RESTRICT"), nullable=True)
    company_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tab_company.id", ondelete="RESTRICT"), nullable=True)
    supplier_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tab_supplier.id", ondelete="RESTRICT"), nullable=True)
    product_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tab_product.id", ondelete="RESTRICT"), nullable=True)
    relation_type: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")     # `LegalRelation`
    note: Mapped[str] = mapped_column(String(255), default="", server_default="")

    record: Mapped[LegalRecord] = relationship(back_populates="scopes")


def build_search_text(name: str | None, active_ingredient: str | None) -> str:
    """`fold(tên + " " + hoạt chất)` cắt 800 ký tự."""
    return fold(f"{name or ''} {active_ingredient or ''}".strip())[:SEARCH_TEXT_MAX]


@event.listens_for(LegalName, "before_insert")
@event.listens_for(LegalName, "before_update")
def _build_legal_name_search_text(mapper, connection, target: LegalName) -> None:
    """Quyết 12: dựng `search_text` ở sự kiện mapper của RIÊNG lớp này, nên script nạp (P7) đi qua cũng được."""
    target.search_text = build_search_text(target.name, target.active_ingredient)

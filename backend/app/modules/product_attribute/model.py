"""Năm bảng thuộc tính của mã sản phẩm (duoc-CR-811, tệp 01 mục 4.6).

Trên màn đây là các ô thuộc tính của mã (cổ chai, dung tích, màu...).

  * `tab_attribute`            từ điển thuộc tính
  * `tab_attribute_option`     lựa chọn của thuộc tính kiểu chọn (xóa theo thuộc tính)
  * `tab_attribute_value`      giá trị của một mã (hay thương hiệu, nhà cung cấp, phân loại về sau); `source_id` KHÔNG có khóa
                               ngoài (khóa đa hình), `value_option_id = 0` thay NULL để nằm được trong khóa duy nhất
  * `tab_item_group_attribute` bộ ô của một phân loại
  * `tab_attribute_template`   mẫu điền sẵn khi thêm mã (duoc-CR-890)

Tên chỉ mục và ràng buộc khai tường minh; migration `sanpham811` tạo đúng các tên này. Chỉ mục đỡ khóa ngoài khai ngay
trong model để MySQL không tự đẻ chỉ mục ẩn lệch với model.
"""
from decimal import Decimal

from sqlalchemy import (JSON, BigInteger, Boolean, ForeignKey, Index, Integer, Numeric, SmallInteger, String,
                        UniqueConstraint, text)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base_model import AuditMixin, Base
from app.core.product_codes import ATTRIBUTE_DATA_TYPE_SET, ATTRIBUTE_SOURCE_TYPE_SET  # noqa: F401  (đăng ký bộ mã)


class AttributeSection(Base, AuditMixin):
    """Nhóm hiển thị của thuộc tính (duoc-CR-895), ví dụ *Kích thước*: mỗi nhóm là một thẻ ở trang sản phẩm. KHÁC phân loại hàng."""

    __tablename__ = "tab_attribute_section"
    __table_args__ = (UniqueConstraint("name_key", name="uq_tab_attribute_section_name_key"),)

    name: Mapped[str] = mapped_column(String(100))
    name_key: Mapped[str] = mapped_column(String(100))
    sort_order: Mapped[int] = mapped_column(Integer, default=0, server_default="0")   # nhóm nhỏ hơn hiện trước


class Attribute(Base, AuditMixin):
    """Một thuộc tính trong từ điển."""

    __tablename__ = "tab_attribute"
    __table_args__ = (
        UniqueConstraint("code", name="uq_tab_attribute_code"),
        UniqueConstraint("name_key", name="uq_tab_attribute_name_key"),
        Index("ix_tab_attribute_unit", "unit_id"),
        Index("ix_tab_attribute_section", "section_id"),
    )

    code: Mapped[str] = mapped_column(String(50))                      # tự sinh từ tên: co_chai, mau, mau_2
    name: Mapped[str] = mapped_column(String(100))
    name_key: Mapped[str] = mapped_column(String(100))                 # `normalize_name_key(name)`: chặn trùng tên
    data_type: Mapped[int] = mapped_column(SmallInteger)               # `AttributeDataType`
    #  Đơn vị gốc để lưu số (chỉ kiểu số); số đếm thuần thì NULL.
    unit_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tab_unit.id", ondelete="RESTRICT"), nullable=True)
    #  Nhóm hiển thị; NULL là chưa xếp nhóm, giao diện bày ở thẻ *Khác*.
    section_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_attribute_section.id", ondelete="SET NULL"), nullable=True)
    is_system: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))
    sort_order: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("1"))

    options: Mapped[list["AttributeOption"]] = relationship(
        back_populates="attribute", cascade="all, delete-orphan", order_by="AttributeOption.sort_order, AttributeOption.id")
    group_links: Mapped[list["ItemGroupAttribute"]] = relationship(
        back_populates="attribute", cascade="all, delete-orphan")


class AttributeOption(Base, AuditMixin):
    """Một lựa chọn của thuộc tính kiểu chọn."""

    __tablename__ = "tab_attribute_option"
    __table_args__ = (
        UniqueConstraint("attribute_id", "code", name="uq_tab_attribute_option_code"),
        UniqueConstraint("attribute_id", "label_key", name="uq_tab_attribute_option_label"),
    )

    attribute_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_attribute.id", ondelete="CASCADE"))
    code: Mapped[str] = mapped_column(String(50))
    label: Mapped[str] = mapped_column(String(100))
    label_key: Mapped[str] = mapped_column(String(100))
    sort_order: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("1"))

    attribute: Mapped[Attribute] = relationship(back_populates="options")


class AttributeValue(Base, AuditMixin):
    """Giá trị của một thuộc tính cho một mã. Cách ghi và đổi đơn vị là việc của đợt ghi giá trị (service giá trị)."""

    __tablename__ = "tab_attribute_value"
    __table_args__ = (
        UniqueConstraint("source_type", "source_id", "attribute_id", "value_option_id", name="uq_tab_attribute_value_key"),
        Index("ix_tab_attribute_value_opt", "attribute_id", "value_option_id", "source_type", "source_id"),
        Index("ix_tab_attribute_value_num", "attribute_id", "value_num", "source_type", "source_id"),
        Index("ix_tab_attribute_value_unit", "value_unit_id"),
    )

    source_type: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")   # `AttributeSourceType`
    source_id: Mapped[int] = mapped_column(BigInteger)                 # id của mã; KHÔNG khóa ngoài (đa hình)
    attribute_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_attribute.id", ondelete="RESTRICT"))
    value_text: Mapped[str] = mapped_column(String(500), default="", server_default="")
    #  Kiểu số luôn theo đơn vị gốc; kiểu có / không ghi 0 hoặc 1.
    value_num: Mapped[Decimal | None] = mapped_column(Numeric(18, 4), nullable=True)
    #  Đơn vị NGƯỜI NHẬP đã chọn; phải trống khi thuộc tính không có đơn vị.
    value_unit_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_unit.id", ondelete="RESTRICT"), nullable=True)
    value_option_id: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")   # 0 khi không phải kiểu chọn


class ItemGroupAttribute(Base, AuditMixin):
    """Bộ ô của một phân loại: phân loại nào thì có sẵn các ô nào khi tạo mã."""

    __tablename__ = "tab_item_group_attribute"
    __table_args__ = (
        UniqueConstraint("item_group_id", "attribute_id", name="uq_tab_item_group_attribute"),
        Index("ix_tab_item_group_attribute_attr", "attribute_id"),
    )

    #  RESTRICT: phân loại đang có bộ ô thì không xóa được (bộ ô là cấu hình người quản lý đã dựng; plan P2 quyết 14).
    item_group_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_item_group.id", ondelete="RESTRICT"))
    attribute_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_attribute.id", ondelete="CASCADE"))
    sort_order: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    #  duoc-CR-888: ô phải nhập khi tạo mã mới. Chỉ giao diện chặn lúc TẠO; mã cũ còn thiếu vẫn lưu được.
    is_required: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))

    attribute: Mapped[Attribute] = relationship(back_populates="group_links")


class AttributeTemplate(Base, AuditMixin):
    """Mẫu thuộc tính (duoc-CR-890): bộ ô và giá trị điền sẵn, chọn một lần khi thêm mã. Mã tạo ra không giữ liên hệ với mẫu."""

    __tablename__ = "tab_attribute_template"
    __table_args__ = (
        UniqueConstraint("name_key", name="uq_tab_attribute_template_name_key"),
        Index("ix_tab_attribute_template_group", "item_group_id"),
    )

    name: Mapped[str] = mapped_column(String(100))
    name_key: Mapped[str] = mapped_column(String(100))
    item_role: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")   # `ItemRole`; 0 là không điền
    #  Phân loại bị xóa thì mẫu vẫn dùng được, chỉ thôi điền ô phân loại.
    item_group_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_item_group.id", ondelete="SET NULL"), nullable=True)
    #  `[{attribute_id, value | option_id, unit_id}]` như `AttributeValueInput`; chỉ có `attribute_id` là ô để trống cho người dùng điền.
    #  Để JSON vì chỉ đọc, ghi cả bộ; nằm ở `tab_attribute_value` thì thuộc tính, lựa chọn chỉ có mẫu dùng cũng bị khóa sửa, khóa xóa.
    items: Mapped[list] = mapped_column(JSON, default=list)

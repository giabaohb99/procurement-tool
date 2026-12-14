"""Danh mục mã hàng sản xuất: loại mã, thuộc tính theo loại, giá trị thuộc tính của từng mã (QLSX đợt đầu, kế hoạch 261128 P1).

Vì sao có **loại mã** riêng mà không gắn thuộc tính vào danh mục Phân loại (`tab_item_group`) như bản thiết kế
`doc/erp/mat-hang/tai-lieu-ky-thuat/mo-hinh-du-lieu-san-pham.md` mục 5.3 dự tính: Phân loại là danh mục của Thu mua (73 dòng
như *Chai Pet*, *Nhãn Decal*, kèm số ngày mua quy định), còn quy tắc mã và bộ thuộc tính của phòng Sản xuất đi theo **tiền tố
mã** (QT khai báo sản xuất 09.07: NHG, NDT, CPT, NAP, NLT, BTPR...). 6.803 mã đang có đều mang đúng tiền tố đó nên gắn ngược
được; ô phân loại dạng chữ trên `tab_product` thì không khớp danh mục Phân loại. Bốn bảng thuộc tính giữ đúng khuôn của tài
liệu mô hình, chỉ đổi chỗ gắn từ phân loại sang loại mã.

`tab_product` chỉ thêm một cột `code_type_id` (khai ở `modules/product/model.py`). Mã hàng nối nhau bằng chuỗi `product_code`,
không khóa ngoại — giữ nguyên luật đó.
"""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (BigInteger, Boolean, Date, DateTime, Index, Integer, Numeric, SmallInteger, String, Text,
                        UniqueConstraint)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base


class ItemCodeType(Base, AuditMixin):
    """Loại mã: một tiền tố mã của phòng Sản xuất (CPT = chai PET tròn, NHG = nhãn giấy, NAP = nắp...)."""

    __tablename__ = "tab_item_code_type"
    code: Mapped[str] = mapped_column(String(20), unique=True)           # tiền tố mã, cũng là mã của loại: "CPT", "NHG", "PĐG"
    name: Mapped[str] = mapped_column(String(100))
    item_kind: Mapped[int] = mapped_column(SmallInteger, default=0)      # ItemKind; 0 = chưa xếp nhóm
    code_rule: Mapped[int] = mapped_column(SmallInteger, default=1)      # ItemCodeRule
    number_width: Mapped[int] = mapped_column(SmallInteger, default=4)   # số chữ số phần số chạy
    is_stocked: Mapped[bool] = mapped_column(Boolean, default=True)      # mã chi phí = False: không nhập kho
    name_pattern: Mapped[str] = mapped_column(String(255), default="")   # mẫu tên nội bộ (ghi để người khai đọc; sinh tên tự động làm sau)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    note: Mapped[str] = mapped_column(Text, default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    #  Tạo mã MỚI tới hết ngày này; sau đó loại mã chỉ còn dùng cho mã cũ (câu 12, chốt 30/11/2026: BTPM tới 31/12/2026).
    #  None = không hạn. Không ảnh hưởng mã đã có và chứng từ cũ.
    create_until: Mapped[date | None] = mapped_column(Date, nullable=True)


class Attribute(Base, AuditMixin):
    """Từ điển thuộc tính dùng chung cho mọi loại mã (Chất liệu, Cổ chai, Thể tích, Hàm lượng...)."""

    __tablename__ = "tab_attribute"
    code: Mapped[str] = mapped_column(String(50), unique=True)           # slug ASCII: "co_chai", "the_tich"
    name: Mapped[str] = mapped_column(String(100))
    data_type: Mapped[int] = mapped_column(SmallInteger, default=1)      # AttributeDataType
    unit_label: Mapped[str] = mapped_column(String(20), default="")      # "ml", "g", "%" — chỉ để hiển thị, không quy đổi
    is_filterable: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    note: Mapped[str] = mapped_column(String(255), default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class AttributeOption(Base, AuditMixin):
    """Giá trị chọn sẵn của thuộc tính kiểu chọn (màu, chất liệu, hình dạng...). Chọn từ đây thay vì gõ tự do."""

    __tablename__ = "tab_attribute_option"
    attribute_id: Mapped[int] = mapped_column(BigInteger, index=True)
    value: Mapped[str] = mapped_column(String(100))
    short_code: Mapped[str] = mapped_column(String(10), default="")      # mã viết tắt (màu 2 ký tự, chất liệu dùng trong tiền tố)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    __table_args__ = (UniqueConstraint("attribute_id", "value", name="uq_attribute_option_value"),)


class CodeTypeAttribute(Base, AuditMixin):
    """Loại mã nào hiện thuộc tính nào trên form, có bắt buộc không, có là thuộc tính định danh (dùng kiểm trùng) không."""

    __tablename__ = "tab_code_type_attribute"
    code_type_id: Mapped[int] = mapped_column(BigInteger)
    attribute_id: Mapped[int] = mapped_column(BigInteger)
    is_required: Mapped[bool] = mapped_column(Boolean, default=False)
    is_identity: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    #  Nhóm hiển thị trên trang sản phẩm (kế hoạch 261207, 08/12/2026), vd "Thương hiệu và pháp lý". Rỗng = không chia nhóm.
    #  Đặt ở liên kết chứ không ở thuộc tính: cùng một thuộc tính (Màu) nằm ở nhóm khác nhau tùy loại mã.
    section: Mapped[str] = mapped_column(String(50), default="")
    __table_args__ = (
        UniqueConstraint("code_type_id", "attribute_id", name="uq_code_type_attribute"),
        Index("ix_code_type_attribute_sort", "code_type_id", "sort_order"),
    )


class SupplierItemMap(Base, AuditMixin):
    """Một dòng đối chiếu mã NCC gia công → mã DEGO (SX-SP-14 / SX-KHO-04).

    Một mã NCC có thể ứng **nhiều** mã DEGO — một BỘ: dữ liệu thật của Hà Long có 128 mã `CHIDA…` mỗi mã là chai + nắp
    (`CHIDA00119` = 1 `CPT0114` + 1 `NAP0048`), phát hiện khi nạp thử 30/11/2026. Mỗi thành phần một dòng, `qty_per_unit` = số
    mã DEGO trong một đơn vị của mã NCC. Một mã DEGO cũng có thể ứng mã ở nhiều NCC khác nhau.

    Nối bằng chuỗi như mọi bảng khác: `supplier_code` → `tab_supplier.code`, `product_code` → `tab_product.code`.
    """

    __tablename__ = "tab_supplier_item_map"
    supplier_code: Mapped[str] = mapped_column(String(50), index=True)
    supplier_item_code: Mapped[str] = mapped_column(String(50))
    supplier_item_name: Mapped[str] = mapped_column(String(255), default="")
    product_code: Mapped[str] = mapped_column(String(50), index=True)
    qty_per_unit: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=1)   # số mã DEGO trong 1 đơn vị mã NCC (bộ chai + nắp = 1 + 1)
    item_kind: Mapped[int] = mapped_column(SmallInteger, default=0)     # ItemKind theo cột "Phân loại" của sheet (VTBB, NL/BTP)
    status: Mapped[int] = mapped_column(SmallInteger, default=1)        # SupplierItemMapStatus
    confirmed_by: Mapped[int] = mapped_column(BigInteger, default=0)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    note: Mapped[str] = mapped_column(String(500), default="")
    __table_args__ = (UniqueConstraint("supplier_code", "supplier_item_code", "product_code", name="uq_supplier_item_map"),)


class ProductAttribute(Base, AuditMixin):
    """Giá trị một thuộc tính trên một mã hàng. `value_text` luôn có (bản hiển thị của mọi kiểu)."""

    __tablename__ = "tab_product_attribute"
    product_id: Mapped[int] = mapped_column(BigInteger)
    attribute_id: Mapped[int] = mapped_column(BigInteger, index=True)
    value_text: Mapped[str] = mapped_column(String(255), default="")
    value_num: Mapped[Decimal | None] = mapped_column(Numeric(18, 4), nullable=True)
    value_option_id: Mapped[int] = mapped_column(BigInteger, default=0)
    __table_args__ = (UniqueConstraint("product_id", "attribute_id", name="uq_product_attribute"),)

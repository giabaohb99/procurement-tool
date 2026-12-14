"""Mã hàng (bảng VARIANT `tab_product`) và các bảng đi kèm trang thông tin sản phẩm theo mẫu MISA (kế hoạch 261207).

`tab_product` là bảng VARIANT: mỗi dòng là một quy cách, nối với chứng từ bằng CHUỖI `product_code`, không FK (xem
`doc/erp/mat-hang/tai-lieu-ky-thuat/mo-hinh-du-lieu-san-pham.md`). Vì vậy:
- **giá KHÔNG đặt lên `tab_product`** (§11 của tài liệu đó) — đơn giá mua cố định nằm ở `tab_product_fixed_price`, nối bằng mã;
- **Nhóm VTHH** là danh mục riêng, một mã gắn nhiều nhóm qua bảng nối `tab_product_group_link`;
- **trạng thái** là danh mục người dùng tự khai (`tab_product_status`), mỗi lần đổi ghi một dòng `tab_product_status_change`.
  `is_active` vẫn giữ và luôn bằng cờ `allow_use` của trạng thái hiện tại — mọi ô chọn mã trên chứng từ đang lọc theo cột đó.
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Boolean, DateTime, Index, Integer, Numeric, SmallInteger, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import Base, AuditMixin


class Product(Base, AuditMixin):
    """Hàng hóa / Nguyên liệu / VTBB."""

    __tablename__ = "tab_product"

    code: Mapped[str] = mapped_column(String(50), unique=True)        # Mã sản phẩm
    name: Mapped[str] = mapped_column(String(255))                   # Tên sản phẩm
    invoice_name: Mapped[str] = mapped_column(String(255), default="")  # tên trên hóa đơn
    legal_name: Mapped[str] = mapped_column(String(255), default="")    # tên pháp lý HH (col45)
    item_group: Mapped[str] = mapped_column(String(50), default="")     # Phân loại (Thùng, Nhãn...)
    unit: Mapped[str] = mapped_column(String(25), default="")           # ĐVT
    hh_code: Mapped[str] = mapped_column(String(50), default="", index=True)  # Mã HH (sản phẩm/hàng hóa) — liên kết
    hh_name: Mapped[str] = mapped_column(String(255), default="")       # Tên Sản phẩm (HH)
    # Thông số kỹ thuật — tự điền vào ô "Xuất xứ / TSKT / chất liệu" của dòng hàng ĐMH khi chọn SP.
    # Giới hạn 255 khớp POItem.spec để không bị cắt cụt khi copy sang đơn.
    specs: Mapped[str] = mapped_column(String(255), default="")
    #  Luôn bằng `allow_use` của trạng thái hiện tại (`status_id`); chỉ đổi qua `status_service`, không sửa thẳng.
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    #  Loại mã (tiền tố CPT, NHG, NAP...) — `tab_item_code_type.id`; 0 = chưa gắn. Quyết định bộ thuộc tính và mẫu mã
    #  (QLSX đợt đầu, kế hoạch 261128 P1; xem `modules/item_master/model.py` vì sao không gắn vào Phân loại).
    code_type_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)

    #  ---- Trang thông tin theo mẫu MISA (kế hoạch 261207). Ô số để NULL = chưa khai, khác với 0.
    production_unit: Mapped[str] = mapped_column(String(25), default="")    # ĐVT sản xuất (danh mục Đơn vị tính)
    min_stock: Mapped[Decimal | None] = mapped_column(Numeric(18, 3), nullable=True)   # tồn tối thiểu, theo ĐVT
    max_stock: Mapped[Decimal | None] = mapped_column(Numeric(18, 3), nullable=True)   # tồn tối đa, theo ĐVT
    loss_rate: Mapped[Decimal | None] = mapped_column(Numeric(7, 3), nullable=True)    # tỷ lệ hao hụt, PHẦN TRĂM (2.5 = 2,5%)
    vat_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)     # thuế suất GTGT, PHẦN TRĂM (8 = 8%)
    description: Mapped[str | None] = mapped_column(Text, nullable=True, default="")   # mô tả (TEXT không có mặc định ở MySQL)
    status_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)   # `tab_product_status.id`


class ProductStatus(Base, AuditMixin):
    """Danh mục trạng thái mã hàng: Đang hoạt động, Tạm ngưng, Ngưng sử dụng, Khác, và trạng thái người dùng khai thêm.

    `allow_use` quyết định mã còn chọn được trên chứng từ mới không (đồng bộ xuống `tab_product.is_active`).
    `requires_approval` quyết định chuyển SANG trạng thái này có phải chờ duyệt không.
    """

    __tablename__ = "tab_product_status"

    code: Mapped[str] = mapped_column(String(30), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    allow_use: Mapped[bool] = mapped_column(Boolean, default=True)
    requires_approval: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    note: Mapped[str] = mapped_column(String(255), default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class ProductStatusChange(Base, AuditMixin):
    """Một lần đổi trạng thái mã hàng: từ đâu sang đâu, lý do, ai gửi (`created_by`/`created_at`), ai duyệt, kết quả."""

    __tablename__ = "tab_product_status_change"
    __table_args__ = (Index("ix_psc_product_state", "product_id", "state"),)

    product_id: Mapped[int] = mapped_column(BigInteger)
    from_status_id: Mapped[int] = mapped_column(BigInteger, default=0)
    to_status_id: Mapped[int] = mapped_column(BigInteger)
    reason: Mapped[str] = mapped_column(String(500), default="")
    state: Mapped[int] = mapped_column(SmallInteger)                     # ProductStatusChangeState
    source: Mapped[int] = mapped_column(SmallInteger, default=1)         # ProductStatusChangeSource
    decided_by: Mapped[int] = mapped_column(BigInteger, default=0)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    decision_note: Mapped[str] = mapped_column(String(500), default="")


class ProductGroup(Base, AuditMixin):
    """Danh mục Nhóm VTHH (theo mẫu danh mục thuộc tính VTHH của MISA). Một mã hàng gắn được nhiều nhóm."""

    __tablename__ = "tab_product_group"

    code: Mapped[str] = mapped_column(String(30), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    note: Mapped[str] = mapped_column(String(255), default="")
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class ProductGroupLink(Base):
    """Mã hàng nào thuộc Nhóm VTHH nào. Bảng nối nên không mang cột kiểm toán — vết sửa nằm ở nhật ký của mã hàng."""

    __tablename__ = "tab_product_group_link"
    __table_args__ = (
        UniqueConstraint("product_id", "group_id", name="uq_product_group_link"),
        Index("ix_product_group_link_group", "group_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(BigInteger)
    group_id: Mapped[int] = mapped_column(BigInteger)


class ProductFixedPrice(Base, AuditMixin):
    """Đơn giá mua cố định của một mã, nối bằng CHUỖI mã. Mỗi lần đổi giá thêm MỘT dòng; dòng `id` lớn nhất là giá hiện hành.

    Không phải giá đã giao dịch (đó là `tab_product_price_ledger`) và không phải báo giá NCC (`tab_product_price_quote`):
    đây là giá quy định để tạm tính trên chứng từ khi chưa có báo giá.
    """

    __tablename__ = "tab_product_fixed_price"
    __table_args__ = (Index("ix_product_fixed_price_code", "product_code", "id"),)

    product_code: Mapped[str] = mapped_column(String(50))
    price: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)    # NULL = bỏ giá cố định từ lúc này

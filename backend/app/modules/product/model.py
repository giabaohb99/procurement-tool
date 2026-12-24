from sqlalchemy import BigInteger, Boolean, ForeignKey, Index, Integer, SmallInteger, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import Base, AuditMixin
from app.core.product_codes import (
    ITEM_ROLE_SET, PRODUCT_BIZ_STATUS_SET, PRODUCT_DESIGN_STATUS_SET, PRODUCT_LEGAL_STATUS_SET,
)


class ProductBrand(Base, AuditMixin):
    """Thương hiệu hàng hóa (DEGO, ABA, IDA...) — KHÁC `tab_brand` là bộ phận đặt hàng của Thu mua.

    bao-CR-810 tạo trước vì phần Kho cần khóa ngoài thật tới bảng này; cột theo kế hoạch duoc-CR-809 mục 3.4, thêm
    `default_company_id` của Kho. Đường API thêm sửa thương hiệu: `product/brand_controller.py` (duoc-CR-809).
    """

    __tablename__ = "tab_product_brand"

    code: Mapped[str] = mapped_column(String(25), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    order_dept_code: Mapped[str] = mapped_column(String(25), default="")   # mã bộ phận đặt hàng tương ứng ở `tab_brand`
    #  Công ty mặc định của thương hiệu: điền sẵn công ty trên phiếu kho. NULL là chưa khai.
    default_company_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_company.id", ondelete="RESTRICT"), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Product(Base, AuditMixin):
    """Hàng hóa / Nguyên liệu / VTBB. Là bảng MÃ (SKU), xem `doc/erp/mat-hang/.../mo-hinh-du-lieu-san-pham.md`."""

    __tablename__ = "tab_product"
    # Tên chỉ mục tường minh; ba chỉ mục có cột đầu là cột khóa ngoài làm chỉ mục đỡ khóa ngoài
    # (migration tạo chỉ mục TRƯỚC, khóa ngoài SAU để MySQL không tự đẻ chỉ mục ẩn).
    __table_args__ = (
        Index("ix_tab_product_role_active_code", "item_role", "is_active", "code"),
        Index("ix_tab_product_group_active_code", "item_group_id", "is_active", "code"),
        Index("ix_tab_product_brand_role", "brand_id", "item_role"),
        Index("ix_tab_product_stock_unit", "stock_unit_id"),
        Index("ix_tab_product_legal_name", "legal_name_id"),
        Index("ix_tab_product_biz_design", "biz_status", "design_status"),
    )

    code: Mapped[str] = mapped_column(String(50), unique=True)        # Mã VTBB/NL
    name: Mapped[str] = mapped_column(String(255))                   # Tên VTBB/NL
    invoice_name: Mapped[str] = mapped_column(String(255), default="")  # tên trên hóa đơn
    legal_name: Mapped[str] = mapped_column(String(255), default="")    # tên pháp lý HH (col45)
    item_group: Mapped[str] = mapped_column(String(100), default="")     # Phân loại (Thùng, Nhãn...)
    unit: Mapped[str] = mapped_column(String(100), default="")           # ĐVT
    hh_code: Mapped[str] = mapped_column(String(50), default="", index=True)  # Mã HH (sản phẩm/hàng hóa) — liên kết
    hh_name: Mapped[str] = mapped_column(String(255), default="")       # Tên Sản phẩm (HH)
    # Thông số kỹ thuật — tự điền vào ô "Xuất xứ / TSKT / chất liệu" của dòng hàng ĐMH khi chọn SP.
    # Giới hạn 255 khớp POItem.spec để không bị cắt cụt khi copy sang đơn.
    specs: Mapped[str] = mapped_column(String(255), default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # ---- duoc-CR-809 (P1): cột nền cho Sản xuất / Kho; mã nào cũng dùng được ----
    item_role: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")   # `ItemRole`
    item_group_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tab_item_group.id", ondelete="RESTRICT"), nullable=True)
    stock_unit_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tab_unit.id", ondelete="RESTRICT"), nullable=True)
    brand_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tab_product_brand.id", ondelete="RESTRICT"), nullable=True)  # NULL = dùng chung
    # duoc-CR-812 (P3): khóa ngoài tới `tab_legal_name`; chỉ gắn qua `PUT /api/products/legal-name`, PATCH sản phẩm không nhận.
    legal_name_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tab_legal_name.id", ondelete="RESTRICT"), nullable=True)
    trade_name: Mapped[str] = mapped_column(String(255), default="")
    tax_code: Mapped[str] = mapped_column(String(50), default="")
    biz_status: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")       # `ProductBizStatus`
    design_status: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")    # `ProductDesignStatus`
    legal_status: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")     # `ProductLegalStatus`
    is_stock_item: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("1"))
    track_lot: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))
    shelf_life_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    design_note: Mapped[str] = mapped_column(String(500), default="")
    # duoc-CR-889: mã vạch in sẵn trên hàng (EAN / UPC của nhà sản xuất). NULL là chưa có; hàng chưa có mã vạch thì in tem theo `code`.
    barcode: Mapped[str | None] = mapped_column(String(50), unique=True, nullable=True)
    # Chuỗi tìm kiếm đã bỏ dấu; hệ thống tự dựng, không nhận từ API, không trả ra.
    search_text: Mapped[str] = mapped_column(String(1200), default="")

    @property
    def item_role_label(self) -> str:
        return ITEM_ROLE_SET.label_of(str(self.item_role))

    @property
    def biz_status_label(self) -> str:
        return PRODUCT_BIZ_STATUS_SET.label_of(str(self.biz_status))

    @property
    def design_status_label(self) -> str:
        return PRODUCT_DESIGN_STATUS_SET.label_of(str(self.design_status))

    @property
    def legal_status_label(self) -> str:
        return PRODUCT_LEGAL_STATUS_SET.label_of(str(self.legal_status))

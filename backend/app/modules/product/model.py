from sqlalchemy import BigInteger, Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import Base, AuditMixin


class Product(Base, AuditMixin):
    """Hàng hóa / Nguyên liệu / VTBB."""

    __tablename__ = "tab_product"

    code: Mapped[str] = mapped_column(String(50), unique=True)        # Mã VTBB/NL
    name: Mapped[str] = mapped_column(String(255))                   # Tên VTBB/NL
    invoice_name: Mapped[str] = mapped_column(String(255), default="")  # tên trên hóa đơn
    legal_name: Mapped[str] = mapped_column(String(255), default="")    # tên pháp lý HH (col45)
    item_group: Mapped[str] = mapped_column(String(50), default="")     # Phân loại (Thùng, Nhãn...)
    unit: Mapped[str] = mapped_column(String(25), default="")           # ĐVT
    hh_code: Mapped[str] = mapped_column(String(50), default="", index=True)  # Mã HH (sản phẩm/hàng hóa) — liên kết
    hh_name: Mapped[str] = mapped_column(String(255), default="")       # Tên Sản phẩm (HH)
    # Thông số kỹ thuật — tự điền vào ô "Xuất xứ / TSKT / chất liệu" của dòng hàng ĐMH khi chọn SP.
    # Giới hạn 255 khớp POItem.spec để không bị cắt cụt khi copy sang đơn.
    specs: Mapped[str] = mapped_column(String(255), default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class ProductBrand(Base, AuditMixin):
    """Thương hiệu hàng hóa (DEGO, ABA, IDA...) — KHÁC `tab_brand` là bộ phận đặt hàng của Thu mua.

    bao-CR-810 tạo trước vì phần Kho cần khóa ngoài thật tới bảng này; cột theo kế hoạch duoc-CR-809 mục 3.4, thêm
    `default_company_id` của Kho. Màn và đường API thêm sửa thương hiệu thuộc duoc-CR-809.
    """

    __tablename__ = "tab_product_brand"

    code: Mapped[str] = mapped_column(String(25), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    order_dept_code: Mapped[str] = mapped_column(String(25), default="")   # mã bộ phận đặt hàng tương ứng ở `tab_brand`
    #  Công ty mặc định của thương hiệu: điền sẵn công ty trên phiếu kho. NULL là chưa khai.
    default_company_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_company.id", ondelete="RESTRICT"), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

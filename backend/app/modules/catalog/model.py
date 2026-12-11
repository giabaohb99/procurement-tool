from sqlalchemy import BigInteger, Boolean, ForeignKey, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base_model import Base, AuditMixin


class Warehouse(Base, AuditMixin):
    __tablename__ = "tab_warehouse"
    code: Mapped[str] = mapped_column(String(25), unique=True)
    name: Mapped[str] = mapped_column(String(255))
    address: Mapped[str] = mapped_column(Text, default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    #  ── bao-CR-810: mười cột của phần Kho cho Sản xuất (thiết kế `doc/erp/kho/tai-lieu-ky-thuat/01-...md` mục 4.1) ──
    warehouse_type: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")   # `WarehouseType`
    #  Pháp nhân quản kho; để trống với kho của nơi gia công.
    company_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_company.id", ondelete="RESTRICT"), nullable=True)
    #  Nơi gia công (hoặc nhà cung cấp) đang giữ kho này.
    supplier_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_supplier.id", ondelete="RESTRICT"), nullable=True)
    #  Kho tổng chứa kho này. NULL là không thuộc kho tổng nào.
    parent_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_warehouse.id", ondelete="RESTRICT"), nullable=True, index=True)
    #  Kho tổng: chỉ gom kho con để xem số gộp, không lập phiếu thẳng vào.
    is_group: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    #  Kho đi theo sổ kho mới; chỉ kho bật cờ mới chọn được trên phiếu kho.
    uses_stock_ledger: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    misa_code: Mapped[str] = mapped_column(String(50), default="", server_default="")       # mã kho bên phần mềm kế toán
    contact_name: Mapped[str] = mapped_column(String(100), default="", server_default="")   # người nhận hàng tại kho
    contact_phone: Mapped[str] = mapped_column(String(30), default="", server_default="")
    note: Mapped[str] = mapped_column(String(500), default="", server_default="")


class Unit(Base, AuditMixin):
    __tablename__ = "tab_unit"
    code: Mapped[str] = mapped_column(String(25), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class ItemGroup(Base, AuditMixin):
    """Phân loại VTBB/NL + thời gian quy định (Sheet phân loại)."""
    __tablename__ = "tab_item_group"
    code: Mapped[str] = mapped_column(String(25), unique=True, default="")
    name: Mapped[str] = mapped_column(String(100), unique=True)
    std_days: Mapped[str] = mapped_column(String(20), default="")          # số ngày QĐ khi NCC CÓ sẵn hàng
    std_days_unavail: Mapped[str] = mapped_column(String(20), default="")  # số ngày QĐ khi KHÔNG sẵn hàng
    note: Mapped[str] = mapped_column(Text, default="")
    apply_date: Mapped[str] = mapped_column(String(20), default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Brand(Base, AuditMixin):
    """Thương hiệu / bộ phận đặt hàng."""
    __tablename__ = "tab_brand"
    code: Mapped[str] = mapped_column(String(25), unique=True)
    department: Mapped[str] = mapped_column(String(255), default="")
    manager_id: Mapped[int] = mapped_column(BigInteger, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    manager = relationship(
        "Employee",
        primaryjoin="foreign(Brand.manager_id) == Employee.id",
        uselist=False,
        viewonly=True
    )

    @property
    def manager_name(self) -> str | None:
        return self.manager.full_name if self.manager else None

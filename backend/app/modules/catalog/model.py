from decimal import Decimal

from sqlalchemy import (BigInteger, Boolean, Computed, ForeignKey, Index, Integer, Numeric, SmallInteger, String, Text,
                        UniqueConstraint, text)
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
    #  bao-CR-810 (thủ kho nhận hàng theo ĐMH, `doc/erp/kho/chuc-nang/03-...md` mục 3): kho lỗi của một nơi gia công. Hàng lỗi
    #  nhập vào kho này; kho lỗi cùng kho tổng với kho được giao cũng là *kho mình* của thủ kho.
    is_defect: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    #  bao-CR-810 (`04-gop-ton-thu-mua-vao-so-kho.md` mục 3): *Mã liên kết* — các mã cũ, tên gọi khác, cách nhau dấu phẩy. Chỉ để
    #  ĐỌC VÀO (tra kho trong tệp nhập, form cũ); mã gửi kế toán vẫn là `misa_code`.
    alias: Mapped[str] = mapped_column(String(255), default="", server_default="")
    #  ── bao-CR-810 phần A (mô hình ba cấp, `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/plan.md` mục 2) ──
    #  Cấp kho `WarehouseLevel`: 0 kho tổng (một dòng), 1 kho vật lý (cha là kho tổng), 2 kho con (cha là kho vật lý, chỉ cấp này
    #  có tồn). Dòng có trước migration `stock815` mặc định là 2 cho tới khi script chuyển dữ liệu cũ xếp lại.
    level: Mapped[int] = mapped_column(SmallInteger, default=2, server_default="2")
    #  Loại kho con `SubWarehouseKind`; 0 ở kho tổng, kho vật lý (và kho cũ chưa xếp).
    sub_kind: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")
    #  Địa chỉ và liên hệ của kho vật lý (plan mục 2.5); ghi chú giao hàng dùng `note`.
    ward: Mapped[str] = mapped_column(String(100), default="", server_default="")
    province: Mapped[str] = mapped_column(String(100), default="", server_default="")
    contact_email: Mapped[str] = mapped_column(String(255), default="", server_default="")
    receiving_hours: Mapped[str] = mapped_column(String(100), default="", server_default="")
    #  Thứ tự cột kho con trong kho vật lý (nhỏ đứng trước).
    sort_order: Mapped[int] = mapped_column(Integer, default=0, server_default="0")


class WarehouseItemGroup(Base, AuditMixin):
    """Kho con nhận phân loại hàng nào (bao-CR-810 phần A, plan bản 0.4 mục 2.3, điểm M1). Nhiều với nhiều.

    Máy dùng để chọn kho con nhận mặc định khi ĐMH ghi kho vật lý: phân loại của mã thuộc nhiều kho con cùng kho vật lý thì lấy kho
    con đứng trước (`sort_order`); không khớp kho con nào thì để trống, thủ kho chọn lúc nhận. Xóa kho con hay phân loại thì dòng
    liên kết đi theo (CASCADE).
    """

    __tablename__ = "tab_warehouse_item_group"
    __table_args__ = (
        UniqueConstraint("warehouse_id", "item_group_id", name="uq_tab_warehouse_item_group_pair"),
        Index("ix_tab_warehouse_item_group_group", "item_group_id"),
    )

    warehouse_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_warehouse.id", ondelete="CASCADE"))
    item_group_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_item_group.id", ondelete="CASCADE"))


class WarehouseKeeper(Base, AuditMixin):
    """Thủ kho được giao kho nào (bao-CR-810, `doc/erp/kho/chuc-nang/03-...md` mục 4.1). Nhiều với nhiều.

    Gán kho tổng là gồm mọi kho con. `company_id` trống là nhận hàng của mọi công ty. Xóa kho thì hàm xóa kho xóa tường minh các
    dòng gán trước (không khai vào `reference_guard`).
    """

    __tablename__ = "tab_warehouse_keeper"
    __table_args__ = (
        UniqueConstraint("warehouse_id", "user_id", "company_key", name="uq_tab_warehouse_keeper_wh_user_company"),
        Index("ix_tab_warehouse_keeper_user", "user_id"),
    )

    warehouse_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_warehouse.id", ondelete="CASCADE"))
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_user.id", ondelete="CASCADE"))
    company_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tab_company.id", ondelete="CASCADE"), nullable=True)
    note: Mapped[str] = mapped_column(String(255), default="", server_default="")
    #  MySQL không chặn trùng khi khóa duy nhất có NULL: so theo `COALESCE(company_id, 0)`.
    company_key: Mapped[int] = mapped_column(BigInteger, Computed("COALESCE(company_id, 0)", persisted=False))


class Unit(Base, AuditMixin):
    __tablename__ = "tab_unit"
    __table_args__ = (
        UniqueConstraint("name", name="uq_tab_unit_name"),
        Index("ix_tab_unit_category_base", "category", "is_base"),
    )
    code: Mapped[str] = mapped_column(String(25), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    # duoc-CR-809 (P1): nhóm và quy đổi vật lý. Chứng từ cũ vẫn nối đơn vị bằng TÊN.
    category: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")   # `UnitCategory`
    symbol: Mapped[str] = mapped_column(String(25), default="")
    # 1 đơn vị này bằng bao nhiêu đơn vị gốc của nhóm; trống với nhóm đếm, đóng gói, chưa phân nhóm.
    factor_to_base: Mapped[Decimal | None] = mapped_column(Numeric(24, 10), nullable=True)
    is_base: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))
    must_be_whole: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))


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

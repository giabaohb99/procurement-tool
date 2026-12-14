"""Định mức thành phẩm (BĐM) — kế hoạch 261207, đợt 08/12/2026.

Một mã hàng hóa thành phẩm có MỘT bảng định mức: BTP ruột + mọi vật tư bao bì (chai / túi, nắp, nhãn, nhãn thùng, thùng, thùng
con / hộp, vật tư khác), mỗi dòng mang số dùng cho 1 thành phẩm và bên cấp (công ty / NCC / khách). Khác định mức bao bì
(`tab_packaging_bom`, duoc-CR-784) chỉ có 5 ô cố định để tính giá bao bì: bảng này là nguồn kế hoạch NVL và vật tư của lệnh gia
công khi đã duyệt. Nối về mã bằng chuỗi (`fg_code`, `material_code`), không FK — đúng luật mô hình dữ liệu sản phẩm.
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, Numeric, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base


class FinishedBom(Base, AuditMixin):
    __tablename__ = "tab_finished_bom"

    fg_code: Mapped[str] = mapped_column(String(50), unique=True)                  # mã hàng hóa thành phẩm
    status: Mapped[int] = mapped_column(SmallInteger, default=1)                   # FinishedBomStatus
    note: Mapped[str] = mapped_column(String(500), default="")
    approved_by: Mapped[int] = mapped_column(BigInteger, default=0)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class FinishedBomLine(Base):
    __tablename__ = "tab_finished_bom_line"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    bom_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_finished_bom.id", ondelete="CASCADE"), index=True)
    line_no: Mapped[int] = mapped_column(Integer, default=0)
    material_code: Mapped[str] = mapped_column(String(50))
    role: Mapped[int] = mapped_column(SmallInteger, default=8)                     # FinishedBomRole
    qty_per_unit: Mapped[Decimal] = mapped_column(Numeric(18, 6), default=0)       # số dùng cho 1 thành phẩm, theo `unit`
    unit: Mapped[str] = mapped_column(String(25), default="")
    supply_source: Mapped[int] = mapped_column(SmallInteger, default=1)            # SupplySource
    note: Mapped[str] = mapped_column(String(255), default="")

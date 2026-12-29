"""Hao hụt của một bản định mức (duoc-CR-920, 924), ngoài *Hao hụt %* đã có ở từng dòng.

Mỗi khoản là số thành phẩm phải làm bù.

  * `tab_bom_waste_item`   các khoản của MỘT bản, mỗi dòng tự mang đủ tên, số lượng, cách tính.
  * `tab_waste_set`        bộ hao hụt đặt sẵn, `tab_waste_set_item` là các khoản trong bộ. Chọn bộ cho một bản là CHÉP các khoản của bộ
    sang bản đó: sửa hay xóa bộ KHÔNG đổi khoản ở định mức. Dòng đã chép chỉ nhớ nó đến từ bộ nào để biết bộ đang được dùng ở đâu.

Khoản nằm NGOÀI dòng định mức nên sửa được cả khi bản đang hiệu lực. Chỉ phần *Tính vật tư* dùng các khoản này: bung định mức cho yêu
cầu, đơn hàng sản xuất và kho không đổi.
"""
from decimal import Decimal

from sqlalchemy import BigInteger, Boolean, ForeignKey, Integer, Numeric, SmallInteger, String, UniqueConstraint, false
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base
from app.core.bom_codes import BomWasteBasis


class WasteLineColumns:
    """Ba cột của một khoản, giống nhau ở định mức và ở bộ nên chép qua lại được."""

    name: Mapped[str] = mapped_column(String(60))
    #  Số thành phẩm làm bù, theo đơn vị thành phẩm.
    qty: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=Decimal(0), server_default="0")
    basis: Mapped[int] = mapped_column(SmallInteger, default=int(BomWasteBasis.PER_RUN), server_default="1")


class WasteSet(Base, AuditMixin):
    """Bộ hao hụt đặt sẵn, dùng chung cả công ty."""

    __tablename__ = "tab_waste_set"
    __table_args__ = (UniqueConstraint("name", name="uq_tab_waste_set_name"),)

    name: Mapped[str] = mapped_column(String(100))
    is_favorite: Mapped[bool] = mapped_column(Boolean, default=False, server_default=false())
    note: Mapped[str] = mapped_column(String(255), default="", server_default="")


class WasteSetItem(WasteLineColumns, Base, AuditMixin):
    """Một khoản của bộ. Tên không trùng trong cùng bộ (kiểm ở `waste_set_service`, dưới khóa dòng của bộ)."""

    __tablename__ = "tab_waste_set_item"

    set_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_waste_set.id", ondelete="CASCADE"), index=True)
    line_no: Mapped[int] = mapped_column(Integer, default=0, server_default="0")


class BomWasteItem(WasteLineColumns, Base, AuditMixin):
    """Một khoản hao hụt của một bản. Tên không trùng trong cùng bản (kiểm ở `waste_item_service`, dưới khóa dòng của bản)."""

    __tablename__ = "tab_bom_waste_item"

    bom_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tab_bom.id", ondelete="CASCADE"), index=True)
    #  Bộ mà dòng được chép từ đó; gõ tay hay bộ đã xóa thì trống.
    waste_set_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("tab_waste_set.id", ondelete="SET NULL"), index=True)

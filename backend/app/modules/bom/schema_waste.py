"""Schema hao hụt theo định mức và bộ hao hụt (duoc-CR-920, 924). Độ dài khớp cột ở `waste_model.py`."""
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints, model_validator

from app.core.bom_codes import COST_ROLES, BomLineRole, BomWasteBasis

from .schema import MAX_EXPLODE_QTY

MAX_SETS = 200
MAX_ITEMS = 50                # khoản của một định mức, cũng là của một bộ
MAX_WASTE_QTY = Decimal("1e9")
Name60 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]
SetName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
SetNote = Annotated[str, StringConstraints(strip_whitespace=True, max_length=255)]
WasteQty = Annotated[Decimal, Field(ge=0, le=MAX_WASTE_QTY, max_digits=18, decimal_places=3)]
QTY_HELP = "Số thành phẩm làm bù; cách tính 5 thì là phần trăm, 0 đến 100"
BASIS_HELP = "Cách tính: 1 cố định mỗi đợt, 2 mỗi đơn vị thành phẩm, 3 mỗi thùng, 4 mỗi hộp, 5 phần trăm số lượng sản xuất"


class WasteSetCreate(BaseModel):
    """Lập một bộ hao hụt trống; các khoản thêm sau."""

    name: SetName
    note: SetNote = ""


class WasteSetUpdate(BaseModel):
    """Sửa một bộ: trường nào không gửi thì giữ như cũ."""

    name: SetName | None = None
    note: SetNote | None = None
    is_favorite: bool | None = Field(None, description="Dấu sao bộ hay dùng, chung cả công ty")


class BomWasteItemSave(BaseModel):
    """Một khoản hao hụt của định mức hay của bộ; `qty` 0 là chưa tính gì."""

    name: Name60
    qty: WasteQty = Field(Decimal(0), description=QTY_HELP)
    basis: BomWasteBasis = Field(BomWasteBasis.PER_RUN, description=BASIS_HELP)


class BomWasteItemAdd(BomWasteItemSave):
    """Một khoản thêm vào định mức."""

    waste_set_id: int | None = Field(None, description="Bộ mà khoản này từng được chép từ đó, chỉ gửi khi Hoàn tác việc xóa; gõ tay thì để trống")


class WasteSetItemSave(BomWasteItemSave):
    """Một khoản thêm vào bộ hao hụt."""

    line_no: int | None = Field(None, ge=0, le=1_000_000, description="Vị trí trong bộ; trống là xuống cuối (Hoàn tác gửi lại vị trí cũ)")


class BomWasteItemUpdate(BaseModel):
    """Sửa một khoản của định mức hay của bộ; trường nào không gửi thì giữ như cũ."""

    name: Name60 | None = None
    qty: WasteQty | None = Field(None, description=QTY_HELP)
    basis: BomWasteBasis | None = Field(None, description=BASIS_HELP)


class BomWasteCopyRequest(BaseModel):
    """Chép các khoản từ bản khác."""

    source_bom_id: int


class BomWasteSetRequest(BaseModel):
    """Chép các khoản của một bộ hao hụt."""

    set_id: int


class BomWasteRemoveRequest(BaseModel):
    """Gỡ nhiều khoản một lúc (Hoàn tác lần chép)."""

    item_ids: list[int] = Field(min_length=1, max_length=MAX_ITEMS)


class MaterialExtraItem(BomWasteItemSave):
    """Một khoản cộng thêm chỉ dùng cho lần tính này (khuyến mãi bằng hàng, hao hụt, mẫu Lab), không lưu vào định mức."""

    line_role: BomLineRole | None = Field(None, description="Chỉ cộng cho vật tư loại này (ví dụ 3 là nhãn); trống là làm thêm thành phẩm nên mọi vật tư cùng tăng")

    @model_validator(mode="after")
    def check_item(self):
        if self.basis == BomWasteBasis.PERCENT and self.qty > 100:
            raise ValueError("Phần trăm cộng thêm phải từ 0 đến 100")
        if self.line_role is not None:
            if self.basis not in (BomWasteBasis.PERCENT, BomWasteBasis.PER_RUN):
                raise ValueError("Khoản riêng cho một loại vật tư chỉ tính theo phần trăm hoặc số cố định")
            if self.line_role in COST_ROLES:
                raise ValueError("Loại này là chi phí, không phải vật tư")
        return self


class BomMaterialRequest(BaseModel):
    """Tính vật tư phải cấp cho `qty` đơn vị tồn của mã đầu ra."""

    qty: Decimal = Field(gt=0, le=MAX_EXPLODE_QTY, max_digits=20, decimal_places=6)
    extras: list[MaterialExtraItem] = Field(default_factory=list, max_length=MAX_ITEMS, description="Khoản cộng thêm của riêng lần tính này, cộng với các khoản đã khai ở định mức")

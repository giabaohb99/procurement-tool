"""Lọc mã theo thuộc tính (duoc-CR-811, T3, tệp 01 mục 10): `apply_attribute_filters(query, conditions)`.

Đường gọi: màn *Tra theo thuộc tính* (`finder_controller.py`, duoc-CR-915) và công cụ `product_attributes` của Trợ lý. Mỗi điều kiện là một `EXISTS` tương quan với `tab_attribute_value` đi
bằng khóa duy nhất / chỉ mục theo mục 10.2; nhiều điều kiện nối AND. Không nối bảng giá trị vào truy vấn chính (tránh nhân dòng).

Ba loại điều kiện:
  * `option_in`: kiểu chọn một, mã có một trong các lựa chọn `option_ids`.
  * `num_between`: kiểu số, `min` / `max` (một đầu để trống cũng được) tính theo `unit_id` người gõ (mặc định đơn vị gốc),
    đổi về đơn vị gốc rồi `value_num BETWEEN`: 0,5 Lít là 500 ML.
  * `bool`: kiểu có / không, `state` là `yes` (dòng 1), `no` (dòng 0) hay `unset` (chưa ghi, `NOT EXISTS`).
"""
from decimal import Decimal
from typing import Annotated, Literal

from fastapi import HTTPException
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import exists, not_
from sqlalchemy.orm import Query, Session

from app.core.product_codes import AttributeDataType, AttributeSourceType
from app.modules.catalog.model import Unit
from app.modules.product.model import Product

from .model import Attribute, AttributeValue
from .schema import MAX_INPUT_NUMBER
from .unit_conversion import to_base_value


MAX_ID = 2 ** 63 - 1                       # BIGINT; số lớn hơn làm trình điều khiển CSDL báo lỗi 500
RowId = Annotated[int, Field(ge=0, le=MAX_ID)]


class AttributeFilter(BaseModel):
    attribute_id: RowId
    kind: Literal["option_in", "num_between", "bool"]
    option_ids: list[RowId] = Field(default_factory=list, max_length=300)
    # Trần như số người nhập (`MAX_INPUT_NUMBER`), không NaN / Infinity: số lớn hơn làm `round_half_up` ném `InvalidOperation`.
    min: Decimal | None = Field(None, ge=0, le=MAX_INPUT_NUMBER, allow_inf_nan=False)
    max: Decimal | None = Field(None, ge=0, le=MAX_INPUT_NUMBER, allow_inf_nan=False)
    unit_id: RowId | None = None
    state: Literal["yes", "no", "unset"] | None = None

    @model_validator(mode="after")
    def _shape(self):
        if self.kind == "option_in" and not self.option_ids:
            raise ValueError("Điều kiện chọn một phải có ít nhất một lựa chọn")
        if self.kind == "num_between" and self.min is None and self.max is None:
            raise ValueError("Điều kiện khoảng số phải có min hoặc max")
        if self.kind == "bool" and self.state is None:
            raise ValueError("Điều kiện có / không phải có state")
        return self


_KIND_TYPE = {"option_in": AttributeDataType.CHOICE, "num_between": AttributeDataType.NUMBER, "bool": AttributeDataType.BOOLEAN}


def _value_exists(attribute_id: int, *extra):
    return exists().where(AttributeValue.source_type == AttributeSourceType.PRODUCT, AttributeValue.source_id == Product.id,
                          AttributeValue.attribute_id == attribute_id, *extra)


def _bound(units: dict[int, Unit], cond: AttributeFilter, attr: Attribute, value: Decimal | None) -> Decimal | None:
    if value is None:
        return None
    base = units.get(attr.unit_id) if attr.unit_id else None
    given = units.get(cond.unit_id) if cond.unit_id else base
    if cond.unit_id and given is None:
        raise HTTPException(400, "Không tìm thấy đơn vị")
    if base is None and cond.unit_id:
        raise HTTPException(400, f"Thuộc tính \"{attr.name}\" là số đếm, không có đơn vị")
    return to_base_value(value, given if base is not None else None, base, attr.name)


def apply_attribute_filters(db: Session, query: Query, conditions: list[AttributeFilter | dict]) -> Query:
    """Gắn các điều kiện lên `query` (truy vấn trên `Product`). Sai kiểu thuộc tính hay đơn vị: 400."""
    parsed = [c if isinstance(c, AttributeFilter) else AttributeFilter(**c) for c in conditions]
    attrs = {a.id: a for a in db.query(Attribute).filter(Attribute.id.in_([c.attribute_id for c in parsed]))} if parsed else {}
    #  Đơn vị của mọi điều kiện lấy một lượt, để số truy vấn không tăng theo số điều kiện.
    unit_ids = {i for c in parsed if c.kind == "num_between" for i in (c.unit_id, getattr(attrs.get(c.attribute_id), "unit_id", None)) if i}
    units = {u.id: u for u in db.query(Unit).filter(Unit.id.in_(unit_ids))} if unit_ids else {}
    for cond in parsed:
        attr = attrs.get(cond.attribute_id)
        if attr is None:
            raise HTTPException(400, f"Không tìm thấy thuộc tính số {cond.attribute_id}")
        if attr.data_type != _KIND_TYPE[cond.kind]:
            raise HTTPException(400, f"Thuộc tính \"{attr.name}\" không dùng được cho điều kiện {cond.kind}")
        if cond.kind == "option_in":
            query = query.filter(_value_exists(attr.id, AttributeValue.value_option_id.in_(cond.option_ids)))
        elif cond.kind == "num_between":
            lo, hi = _bound(units, cond, attr, cond.min), _bound(units, cond, attr, cond.max)
            parts = [AttributeValue.value_num >= lo] if lo is not None else []
            parts += [AttributeValue.value_num <= hi] if hi is not None else []
            query = query.filter(_value_exists(attr.id, *parts))
        elif cond.state == "unset":
            query = query.filter(not_(_value_exists(attr.id)))
        else:
            query = query.filter(_value_exists(attr.id, AttributeValue.value_num == (1 if cond.state == "yes" else 0)))
    return query

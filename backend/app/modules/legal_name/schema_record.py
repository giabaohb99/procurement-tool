"""Schema hồ sơ, bên, phạm vi, giấy tờ pháp lý (duoc-CR-812). Độ dài khớp cột ở `model.py`.

`document_url` chỉ nhận rỗng hoặc bắt đầu `http://` / `https://` (chặn `javascript:`; P9 hiện thành liên kết). Ngày nằm trong
dải 1950 đến 2100 (MySQL nhận tới năm 9999). Danh sách bên tối đa 50, phạm vi tối đa 200 (`sort_order` và truy vấn gom không tràn).
"""
from datetime import date
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints, field_validator

Str255 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=255)]
Str500 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]
Str100 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=100)]

MAX_PARTIES = 50
MAX_SCOPES = 200
_MIN_DATE, _MAX_DATE = date(1950, 1, 1), date(2100, 12, 31)


def _check_url(value: str | None) -> str | None:
    if value is None or value == "":
        return value
    if not value.lower().startswith(("http://", "https://")):
        raise ValueError("Link thư mục hồ sơ gốc phải bắt đầu bằng http:// hoặc https://")
    return value


def _blank_to_none(value: str | None) -> str | None:
    """`source_ref` rỗng hay toàn khoảng trắng lưu NULL (cột có ràng buộc duy nhất; chuỗi rỗng thứ hai sẽ đập ràng buộc)."""
    return value or None


def _check_date(value: date | None) -> date | None:
    if value is not None and not (_MIN_DATE <= value <= _MAX_DATE):
        raise ValueError("Ngày phải nằm trong khoảng năm 1950 đến 2100")
    return value


class LegalRecordCreate(BaseModel):
    biz_status: int = 1
    ownership_type: int = 0
    supply_mode: int = 0
    invoice_in_company_id: int | None = None
    document_url: Str500 = ""
    source_ref: Str100 | None = None
    note: Str500 = ""

    _url = field_validator("document_url")(_check_url)
    _source = field_validator("source_ref")(_blank_to_none)


class LegalRecordUpdate(BaseModel):
    biz_status: int | None = None
    ownership_type: int | None = None
    supply_mode: int | None = None
    invoice_in_company_id: int | None = None
    document_url: Str500 | None = None
    note: Str500 | None = None
    is_active: bool | None = None

    _url = field_validator("document_url")(_check_url)


class PartyItem(BaseModel):
    """Một dòng bên. Có `id` là sửa dòng đó, không `id` là thêm mới."""

    id: int | None = None
    party_role: int = 9
    party_name: Str255 = ""
    company_id: int | None = None
    supplier_id: int | None = None
    note: Str255 = ""


class PartiesSet(BaseModel):
    items: list[PartyItem] = Field(max_length=MAX_PARTIES)


class ScopeItem(BaseModel):
    """Một dòng phạm vi: ĐÚNG một trong `brand_id`, `company_id`, `supplier_id`, `product_id`."""

    id: int | None = None
    brand_id: int | None = None
    company_id: int | None = None
    supplier_id: int | None = None
    product_id: int | None = None
    relation_type: int = 0
    note: Str255 = ""


class ScopesSet(BaseModel):
    items: list[ScopeItem] = Field(max_length=MAX_SCOPES)


class _DocumentBase(BaseModel):
    doc_no: Str100 | None = None
    issued_date: date | None = None
    valid_from: date | None = None
    valid_to: date | None = None
    is_perpetual: bool | None = None
    is_renewing: bool | None = None
    renewal_note: Str255 | None = None
    supplier_id: int | None = None
    note: Str500 | None = None

    _dates = field_validator("issued_date", "valid_from", "valid_to")(_check_date)


class LegalDocumentCreate(_DocumentBase):
    doc_type: int
    #  Gia hạn: giấy cũ (cùng hồ sơ, đang dùng) ngưng trong cùng giao dịch.
    replaces_id: int | None = None


class LegalDocumentUpdate(_DocumentBase):
    doc_type: int | None = None
    is_active: bool | None = None

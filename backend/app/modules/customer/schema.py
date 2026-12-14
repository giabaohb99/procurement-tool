from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.core.production_codes import CustomerGroup, CustomerType
from app.modules.employee.field_limits import Str30, Str100, Str255, Str500

MAX_CHILDREN = 50
_MONEY_MAX = Decimal("1e15")


class CustomerContactIn(BaseModel):
    id: int | None = None
    name: Str255
    position: Str100 = ""
    phone: Str30 = ""
    email: Str255 = ""
    is_primary: bool = False
    note: Str500 = ""

    @field_validator("name")
    @classmethod
    def _name_required(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Tên người liên hệ không được trống")
        return v.strip()


class CustomerAddressIn(BaseModel):
    id: int | None = None
    label: Str100 = ""
    receiver: Str255 = ""
    phone: Str30 = ""
    address: Str500
    is_default: bool = False


class CustomerCreate(BaseModel):
    name: Str255
    short_name: Str100 = ""
    customer_type: CustomerType = CustomerType.ORGANIZATION
    customer_group: CustomerGroup = CustomerGroup.AGENT
    internal_company_id: int = Field(0, ge=0)
    tax_code: Str30 = ""
    address: Str500 = ""
    phone: Str30 = ""
    email: Str255 = ""
    owner_user_id: int = Field(0, ge=0)
    company_id: int = Field(0, ge=0)
    brand: Str100 = ""
    credit_limit: Decimal = Field(Decimal(0), ge=0, lt=_MONEY_MAX)
    payment_days: int = Field(0, ge=0, le=3650)
    note: Str500 = ""
    is_active: bool = True
    contacts: list[CustomerContactIn] = Field(default_factory=list, max_length=MAX_CHILDREN)
    addresses: list[CustomerAddressIn] = Field(default_factory=list, max_length=MAX_CHILDREN)

    @field_validator("name")
    @classmethod
    def _name_required(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Tên khách hàng không được trống")
        return v.strip()


class CustomerUpdate(BaseModel):
    name: Str255 | None = None
    short_name: Str100 | None = None
    customer_type: CustomerType | None = None
    customer_group: CustomerGroup | None = None
    internal_company_id: int | None = Field(None, ge=0)
    tax_code: Str30 | None = None
    address: Str500 | None = None
    phone: Str30 | None = None
    email: Str255 | None = None
    owner_user_id: int | None = Field(None, ge=0)
    company_id: int | None = Field(None, ge=0)
    brand: Str100 | None = None
    credit_limit: Decimal | None = Field(None, ge=0, lt=_MONEY_MAX)
    payment_days: int | None = Field(None, ge=0, le=3650)
    note: Str500 | None = None
    is_active: bool | None = None
    contacts: list[CustomerContactIn] | None = Field(None, max_length=MAX_CHILDREN)
    addresses: list[CustomerAddressIn] | None = Field(None, max_length=MAX_CHILDREN)

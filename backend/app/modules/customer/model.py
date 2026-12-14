"""Khách hàng của Kinh doanh (kế hoạch doc/plans/261207 P8, tính năng SX-DH-01…07) — nền CRM-1 rút gọn.

Chốt 07/12/2026: khách ngoài (đại lý, chuỗi, khách lẻ) và **thương hiệu nội bộ** đặt thành phẩm đi cùng một luồng; khách nội bộ
mang nhóm `INTERNAL` và nối `internal_company_id` với `tab_company`. Liên hệ và địa chỉ giao tách bảng (một khách nhiều người,
nhiều nơi nhận). Điện thoại / email là dữ liệu cá nhân: chỉ người xem được khách mới thấy (phạm vi theo người phụ trách).
"""
from decimal import Decimal

from sqlalchemy import BigInteger, Boolean, Integer, Numeric, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base, SoftDeleteMixin


class Customer(Base, AuditMixin, SoftDeleteMixin):
    __tablename__ = "tab_customer"

    code: Mapped[str] = mapped_column(String(30), unique=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    short_name: Mapped[str] = mapped_column(String(100), default="")
    customer_type: Mapped[int] = mapped_column(SmallInteger, default=1)       # CustomerType
    customer_group: Mapped[int] = mapped_column(SmallInteger, default=1)      # CustomerGroup
    internal_company_id: Mapped[int] = mapped_column(BigInteger, default=0)   # khách nội bộ: công ty trong tập đoàn
    tax_code: Mapped[str] = mapped_column(String(30), default="", index=True)
    address: Mapped[str] = mapped_column(String(500), default="")
    phone: Mapped[str] = mapped_column(String(30), default="", index=True)
    email: Mapped[str] = mapped_column(String(255), default="")
    #  Phạm vi: người phụ trách (id TÀI KHOẢN), phòng ban và công ty (pháp nhân DEGO phụ trách khách).
    owner_user_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    department_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    company_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    brand: Mapped[str] = mapped_column(String(100), default="")               # thương hiệu phụ trách (chữ, như sổ KD)
    credit_limit: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)  # hạn mức nợ, 0 = không giới hạn
    payment_days: Mapped[int] = mapped_column(Integer, default=0)             # số ngày được nợ mặc định
    note: Mapped[str] = mapped_column(String(500), default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class CustomerContact(Base, AuditMixin):
    __tablename__ = "tab_customer_contact"

    customer_id: Mapped[int] = mapped_column(BigInteger, index=True)
    name: Mapped[str] = mapped_column(String(255))
    position: Mapped[str] = mapped_column(String(100), default="")
    phone: Mapped[str] = mapped_column(String(30), default="")
    email: Mapped[str] = mapped_column(String(255), default="")
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    note: Mapped[str] = mapped_column(String(500), default="")


class CustomerAddress(Base, AuditMixin):
    __tablename__ = "tab_customer_address"

    customer_id: Mapped[int] = mapped_column(BigInteger, index=True)
    label: Mapped[str] = mapped_column(String(100), default="")
    receiver: Mapped[str] = mapped_column(String(255), default="")
    phone: Mapped[str] = mapped_column(String(30), default="")
    address: Mapped[str] = mapped_column(String(500), default="")
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)

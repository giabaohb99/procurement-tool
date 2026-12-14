"""Bộ mã loại giấy phép của nơi gia công (bao-CR-818, phase-01 mục 2.3).

R2/QĐ-11: cột `tab_supplier_license.license_type` là SMALLINT + IntEnum, API trả số kèm nhãn. Số đã cấp giữ nguyên nghĩa mãi mãi,
không tái dùng. Đây là bộ TẠM: loại phòng theo dõi mà chưa có thì chọn *Khác* kèm tên; thấy nhiều dòng *Khác* cùng tên thì thêm số mới.
Thuần stdlib để `scripts/gen_status_ts.py` nạp được.
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class SupplierLicenseType(IntEnum):
    """Loại giấy phép, cột `tab_supplier_license.license_type`."""

    BUSINESS_REGISTRATION = 1      # đăng ký doanh nghiệp (mặc định không thời hạn)
    FERTILIZER_PRODUCTION = 2      # đủ điều kiện sản xuất phân bón
    PESTICIDE_PRODUCTION = 3       # đủ điều kiện sản xuất thuốc bảo vệ thực vật
    QUALITY_SYSTEM = 4             # hệ thống quản lý chất lượng (ISO, GMP)
    ENVIRONMENT = 5                # giấy phép môi trường
    FIRE_SAFETY = 6                # phòng cháy chữa cháy
    OTHER = 9                      # khác (tên ghi ở `license_name`)


SUPPLIER_LICENSE_TYPE_LABELS: dict[SupplierLicenseType, str] = {
    SupplierLicenseType.BUSINESS_REGISTRATION: "Giấy chứng nhận đăng ký doanh nghiệp",
    SupplierLicenseType.FERTILIZER_PRODUCTION: "Giấy chứng nhận đủ điều kiện sản xuất phân bón",
    SupplierLicenseType.PESTICIDE_PRODUCTION: "Giấy chứng nhận đủ điều kiện sản xuất thuốc bảo vệ thực vật",
    SupplierLicenseType.QUALITY_SYSTEM: "Giấy chứng nhận hệ thống quản lý chất lượng (ISO, GMP)",
    SupplierLicenseType.ENVIRONMENT: "Giấy phép môi trường",
    SupplierLicenseType.FIRE_SAFETY: "Giấy chứng nhận phòng cháy chữa cháy",
    SupplierLicenseType.OTHER: "Khác",
}

#  Loại không xét hạn: tạo mới thì đặt sẵn `is_perpetual = true` (người dùng sửa được).
NO_EXPIRY_LICENSE_TYPES = frozenset({SupplierLicenseType.BUSINESS_REGISTRATION})

SUPPLIER_LICENSE_TYPE_SET = register(CodeSet(
    "supplier_license_type", "Loại giấy phép của nơi gia công",
    [Code(str(int(k)), v, sort_order=int(k), key=k.name) for k, v in SUPPLIER_LICENSE_TYPE_LABELS.items()]))


def license_label(license_type: int, license_name: str = "") -> str:
    """Tên hiện của một giấy: loại *Khác* thì dùng tên ghi tay, có tên ghi tay thì thêm sau nhãn loại."""
    base = SUPPLIER_LICENSE_TYPE_SET.label_of(str(int(license_type))) or "Giấy phép"
    if int(license_type) == SupplierLicenseType.OTHER:
        return license_name or base
    return base

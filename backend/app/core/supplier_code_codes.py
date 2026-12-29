"""Bộ mã trạng thái cặp mã nhà cung cấp của phần Sản phẩm (duoc-CR-815, tệp 01 mục 5).

R2/QĐ-11: cột trạng thái là SMALLINT + IntEnum, API trả số kèm nhãn. Số đã cấp giữ nguyên nghĩa mãi mãi, không tái dùng.
Thuần stdlib để `scripts/gen_status_ts.py` nạp được. Tình trạng hàng của cặp dùng `StockCondition` (`product_codes.py`).
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class SupplierCodeStatus(IntEnum):
    """Trạng thái cặp mã, cột `tab_product_supplier_code.status`. Chỉ cặp HIỆU LỰC mới dùng để đổi mã."""

    PENDING = 1     # chờ duyệt (chỉ còn ở dữ liệu trước duoc-CR-922)
    APPROVED = 2    # hiệu lực (tạo xong là vào đây)
    STOPPED = 3     # ngưng dùng


#  Cặp mã chỉ nhận tình trạng thường, lỗi, thu hồi (số 4 "chờ kiểm" là của phần Kho).
PAIR_CONDITIONS: tuple[int, ...] = (1, 2, 3)
#  Trạng thái chưa ngưng.
NOT_STOPPED: tuple[int, ...] = (int(SupplierCodeStatus.PENDING), int(SupplierCodeStatus.APPROVED))

SUPPLIER_CODE_STATUS_LABELS: dict[SupplierCodeStatus, str] = {
    SupplierCodeStatus.PENDING: "Chờ duyệt",
    SupplierCodeStatus.APPROVED: "Hiệu lực",
    SupplierCodeStatus.STOPPED: "Ngưng dùng",
}

SUPPLIER_CODE_STATUS_SET = register(CodeSet(
    "supplier_code_status", "Trạng thái cặp mã nhà cung cấp",
    [Code(str(int(k)), v, sort_order=int(k), key=k.name) for k, v in SUPPLIER_CODE_STATUS_LABELS.items()]))

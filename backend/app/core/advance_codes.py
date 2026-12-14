"""Bộ mã của phiếu đề nghị tạm ứng thu mua (PĐNTU).

Thuần stdlib: `code_sets.py` phải nạp được khi chạy `scripts/gen_status_ts.py`. Số đã cấp KHÔNG ĐỔI, KHÔNG TÁI DÙNG (luật R2).
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class AdvanceStatus(IntEnum):
    """Trạng thái phiếu đề nghị tạm ứng — `tab_advance_request.status`.

    Dòng đời: Nháp → Chờ duyệt → Đã duyệt → Đã thanh toán (đã chi tiền tạm ứng cho người đề nghị).
    Từ chối ở bước Chờ duyệt trả phiếu về Nháp kèm lý do, không có trạng thái riêng.
    """

    DRAFT = 1
    SUBMITTED = 2
    APPROVED = 3
    PAID = 4


class AdvancePaymentMethod(IntEnum):
    """Hình thức tạm ứng — `tab_advance_request.payment_method`."""

    CASH = 1
    TRANSFER = 2


ADVANCE_STATUS_LABELS = {
    AdvanceStatus.DRAFT: "Nháp",
    AdvanceStatus.SUBMITTED: "Chờ duyệt",
    AdvanceStatus.APPROVED: "Đã duyệt",
    AdvanceStatus.PAID: "Đã thanh toán",
}
ADVANCE_PAYMENT_METHOD_LABELS = {
    AdvancePaymentMethod.CASH: "Tiền mặt",
    AdvancePaymentMethod.TRANSFER: "Chuyển khoản",
}


def _set(name: str, title: str, labels: dict) -> CodeSet:
    return register(CodeSet(name, title, [Code(str(int(k)), v, sort_order=int(k), key=k.name) for k, v in labels.items()]))


ADVANCE_STATUS_SET = _set("advance_status", "Trạng thái phiếu đề nghị tạm ứng", ADVANCE_STATUS_LABELS)
ADVANCE_PAYMENT_METHOD_SET = _set("advance_payment_method", "Hình thức tạm ứng", ADVANCE_PAYMENT_METHOD_LABELS)

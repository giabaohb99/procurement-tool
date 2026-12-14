"""Bộ mã của trang thông tin sản phẩm theo mẫu MISA AMIS (kế hoạch 261207 form sản phẩm).

Thuần stdlib: `code_sets.py` phải nạp được khi chạy `scripts/gen_status_ts.py`. Số đã cấp KHÔNG ĐỔI, KHÔNG TÁI DÙNG
(luật R2, QĐ-11).

Trạng thái của MÃ HÀNG (Đang hoạt động, Tạm ngưng...) KHÔNG nằm ở đây: người dùng tự khai thêm trạng thái ở danh mục
`tab_product_status`, nên nó là bảng chứ không phải bộ mã cố định. Ở đây chỉ có trạng thái của một YÊU CẦU đổi trạng thái.
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class ProductStatusChangeState(IntEnum):
    """Tình trạng một lần đổi trạng thái mã hàng — cột `tab_product_status_change.state` (SMALLINT)."""

    PENDING = 1     # chờ duyệt (trạng thái đích có cờ cần duyệt)
    APPLIED = 2     # đã áp dụng (đổi ngay, hoặc đã được duyệt)
    REJECTED = 3    # người duyệt hủy bỏ, mã giữ trạng thái cũ (nhãn "Hủy bỏ" từ 08/12/2026, trước là "Từ chối")
    CANCELLED = 4   # người gửi tự hủy bỏ trước khi duyệt
    RETURNED = 5    # người duyệt yêu cầu chỉnh sửa: người gửi sửa trạng thái đích / lý do rồi gửi lại (08/12/2026)


#  Yêu cầu còn MỞ: chặn gửi yêu cầu mới của người khác cho cùng mã. Chỉ dòng MỚI NHẤT của mã mới tính (gửi lại sau khi bị trả
#  về là một dòng mới, dòng trả về cũ tự thành lịch sử).
OPEN_CHANGE_STATES = (ProductStatusChangeState.PENDING, ProductStatusChangeState.RETURNED)


class ProductStatusChangeSource(IntEnum):
    """Lần đổi trạng thái sinh ra từ đâu — cột `tab_product_status_change.source` (SMALLINT)."""

    MANUAL = 1      # người dùng bấm Đổi trạng thái trên trang sản phẩm
    CREATE = 2      # trạng thái ban đầu lúc tạo mã
    IMPORT = 3      # nạp tệp danh mục (cột Đang dùng)


PRODUCT_STATUS_CHANGE_STATE_LABELS = {
    ProductStatusChangeState.PENDING: "Chờ duyệt",
    ProductStatusChangeState.APPLIED: "Đã duyệt",      # nhãn cũ "Đã áp dụng", đổi 08/12/2026
    ProductStatusChangeState.REJECTED: "Đã hủy bỏ",
    #  08/12/2026 thống nhất một chữ "Hủy bỏ" cho cả trưởng bộ phận hủy lẫn người gửi tự hủy (nhãn cũ "Từ chối", "Đã rút lại");
    #  phân biệt ai hủy bằng dòng "<người> đã Hủy bỏ" trong lịch sử. Hai mã vẫn tách riêng.
    ProductStatusChangeState.CANCELLED: "Đã hủy bỏ",
    ProductStatusChangeState.RETURNED: "Yêu cầu chỉnh sửa",
}
PRODUCT_STATUS_CHANGE_SOURCE_LABELS = {
    ProductStatusChangeSource.MANUAL: "Đổi trên trang sản phẩm",
    ProductStatusChangeSource.CREATE: "Tạo mã",
    ProductStatusChangeSource.IMPORT: "Nạp tệp danh mục",
}


def _set(name: str, title: str, labels: dict) -> CodeSet:
    return register(CodeSet(name, title, [Code(str(int(k)), v, sort_order=int(k), key=k.name) for k, v in labels.items()]))


PRODUCT_STATUS_CHANGE_STATE_SET = _set("product_status_change_state", "Tình trạng yêu cầu đổi trạng thái mã hàng",
                                       PRODUCT_STATUS_CHANGE_STATE_LABELS)
PRODUCT_STATUS_CHANGE_SOURCE_SET = _set("product_status_change_source", "Nguồn đổi trạng thái mã hàng",
                                        PRODUCT_STATUS_CHANGE_SOURCE_LABELS)

#  Mã của bốn trạng thái dựng sẵn ở `tab_product_status` (migration). Mã cố định để mã nguồn tìm được trạng thái mặc định
#  lúc tạo mã / nạp tệp; tên và cờ của chúng người dùng vẫn sửa được ở danh mục.
STATUS_CODE_ACTIVE = "ACTIVE"
STATUS_CODE_PAUSED = "PAUSED"
STATUS_CODE_DISCONTINUED = "DISCONTINUED"
STATUS_CODE_OTHER = "OTHER"
SYSTEM_STATUS_CODES = (STATUS_CODE_ACTIVE, STATUS_CODE_PAUSED, STATUS_CODE_DISCONTINUED, STATUS_CODE_OTHER)

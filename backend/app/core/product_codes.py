"""Bộ mã của phần Sản phẩm dùng chung với Kho.

bao-CR-810 (11/12/2026) khai TRƯỚC bộ `StockCondition` vì phần Kho làm song song với phần Sản phẩm. Tệp này là chỗ kế hoạch
duoc-CR-809 đã định cho sáu bộ mã của phần Sản phẩm: năm bộ còn lại (`ItemRole`, `ProductBizStatus`, `ProductDesignStatus`,
`ProductLegalStatus`, `UnitCategory`) thêm vào đây, KHÔNG khai lại `StockCondition` ở tệp khác.

Thuần stdlib: `code_sets.py` phải nạp được khi chạy `scripts/gen_status_ts.py`. Số đã cấp KHÔNG ĐỔI, KHÔNG TÁI DÙNG (luật R2).
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class StockCondition(IntEnum):
    """Tình trạng hàng — cột `condition` của dòng phiếu kho, sổ kho, dòng tồn (SMALLINT).

    Cặp mã nhà cung cấp của phần Sản phẩm chỉ dùng 1, 2, 3; số 4 chỉ có ở Kho.
    """

    NORMAL = 1      # thường: dùng được, tính vào tồn có thể sản xuất
    DEFECT = 2      # lỗi
    RECOVERED = 3   # thu hồi: ruột lấy lại từ hàng lỗi, chờ kiểm lại (phòng gọi là đổ thu)
    PENDING_QC = 4  # chờ kiểm: hàng mới về chưa kiểm (nhập tạm trên sheet)


STOCK_CONDITION_LABELS = {
    StockCondition.NORMAL: "Dùng được",
    StockCondition.DEFECT: "Lỗi",
    StockCondition.RECOVERED: "Thu hồi",
    StockCondition.PENDING_QC: "Chờ kiểm",
}


def _set(name: str, title: str, labels: dict) -> CodeSet:
    return register(CodeSet(name, title, [Code(str(int(k)), v, sort_order=int(k), key=k.name) for k, v in labels.items()]))


STOCK_CONDITION_SET = _set("stock_condition", "Tình trạng hàng", STOCK_CONDITION_LABELS)

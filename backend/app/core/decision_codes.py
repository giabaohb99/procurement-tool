"""Bộ mã của sổ vết quyết định (QLSX đợt đầu, kế hoạch 261128 P1 mục 1.6, CN-SX-13).

Thuần stdlib: `code_sets.py` phải nạp được khi chạy `scripts/gen_status_ts.py`. Số đã cấp KHÔNG ĐỔI, KHÔNG TÁI DÙNG
(luật R2, QĐ-11).
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class DecisionAction(IntEnum):
    """Việc được quyết trên một phiếu — cột `tab_decision_log.action` (SMALLINT)."""

    SUBMIT = 1            # gửi duyệt
    APPROVE = 2           # duyệt
    RETURN = 3            # trả lại người lập
    REJECT = 4            # từ chối
    CANCEL = 5            # hủy
    CONFIRM = 6           # chốt (vd cặp mã NCC gia công)
    UNCONFIRM = 7         # bỏ chốt
    ACTIVATE = 8          # kích hoạt (mã mới đã có mã MISA)
    CHANGE_SUPPLIER = 9   # đổi nơi gia công / NCC
    CHANGE_BOM = 10       # đổi định mức
    CORRECT = 11          # sửa sai một dòng vết trước (dòng mới trỏ `corrects_id`, không sửa đè)
    POST = 12             # ghi sổ (phiếu kho, kế hoạch 261128 P3)


DECISION_ACTION_LABELS = {
    DecisionAction.SUBMIT: "Gửi duyệt",
    DecisionAction.APPROVE: "Duyệt",
    DecisionAction.RETURN: "Trả lại",
    DecisionAction.REJECT: "Từ chối",
    DecisionAction.CANCEL: "Hủy",
    DecisionAction.CONFIRM: "Chốt",
    DecisionAction.UNCONFIRM: "Bỏ chốt",
    DecisionAction.ACTIVATE: "Kích hoạt",
    DecisionAction.CHANGE_SUPPLIER: "Đổi nơi gia công",
    DecisionAction.CHANGE_BOM: "Đổi định mức",
    DecisionAction.CORRECT: "Sửa sai",
    DecisionAction.POST: "Ghi sổ",
}

#  Việc bắt buộc ghi lý do: người đọc vết sau này phải biết vì sao phiếu bị trả, bị hủy, hay vì sao dòng trước sai.
REASON_REQUIRED = frozenset({DecisionAction.RETURN, DecisionAction.REJECT, DecisionAction.CANCEL, DecisionAction.CORRECT})

DECISION_ACTION_SET = register(CodeSet(
    "decision_action", "Việc trong sổ vết quyết định",
    [Code(str(int(k)), v, sort_order=int(k), key=k.name) for k, v in DECISION_ACTION_LABELS.items()]))

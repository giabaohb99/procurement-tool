"""Hợp đồng — biểu thức SQL xếp các cột danh sách KHÔNG xếp thẳng theo cột lưu (duoc-CR-744 lượt d).

Mỗi biểu thức xếp theo đúng chữ đang hiện trên bảng (`contract-crud.tsx`):
- `party_type` (cột "Bên ký kết"): dòng đậm là TÊN đối tượng nên xếp theo `party_name`.
- `contract_type`: lưu mã tiếng Anh, bảng hiện nhãn -> xếp theo chữ cái của NHÃN.
- `expiry` ("Hiệu lực"): giá trị TÍNH từ `end_date` (`controller.expiry_state`) -> xếp theo
  Đã hết hạn < (Hết hạn, đang gia hạn) < Sắp hết hạn < Còn hiệu lực < Không thời hạn; dòng gia công theo ngưỡng riêng (bao-CR-818).
- `signed` ("Trạng thái ký"): cờ đúng / sai, Chưa ký < Đã ký.
"""
from datetime import datetime, timedelta

from sqlalchemy import and_, case, false, or_

from app.core.code_rank_sql import build_value_rank_expression
from app.modules.processor_check.expiry import (EXPIRED, NO_DATE, RENEWING, SOON, VALID, contract_expiry_state_expr,
                                                contract_state_filter)

from .model import Contract

#  Mã loại hợp đồng theo chữ cái của NHÃN (`core/contract_types.py`): Hợp đồng dịch vụ <
#  khuôn mẫu < kinh tế < mua bán < nguyên tắc < vận chuyển < Khác.
CONTRACT_TYPE_LABEL_ORDER = ("service", "template", "economic", "purchase", "principle", "transport",
                             "other")


def _old_expiry_parts():
    """Bốn tình trạng của hợp đồng THƯỜNG, đúng luật cũ (giờ máy chủ, mốc 30, so chuỗi)."""
    today = datetime.now().date()
    tstr = today.strftime("%Y-%m-%d")
    t30 = (today + timedelta(days=30)).strftime("%Y-%m-%d")
    end = Contract.end_date
    no_end = (end.is_(None)) | (end == "")
    return {
        "no_end": no_end,                                   # bảng hiện "Không thời hạn"
        "expired": and_(end != "", end < tstr),
        "expiring_soon": and_(end >= tstr, end <= t30),
        "valid": end > t30,
    }


#  bao-CR-818: mã lọc `expiry` -> các số `LegalExpiryState` của dòng gia công. `expired` gồm cả *Hết hạn, đang gia hạn*: cột
#  `expiry` của dòng đó trả `expired` (giao diện cũ `thumua` hiện *Hết hạn*), nên lọc *Hết hạn* phải ra nó (rà cụm 1 vòng 2, M2).
_PROCESSING_STATE = {"valid": [VALID], "expiring_soon": [SOON], "expired": [EXPIRED, RENEWING], "renewing": [RENEWING],
                     "no_end": [NO_DATE]}


def expiry_code_condition(code: str, window: tuple):
    """Điều kiện lọc `expiry=<mã>` theo ĐÚNG NHÃN ĐANG HIỆN ở cột Hiệu lực (bao-CR-818, N1).

    Dòng gia công tính theo ngưỡng của gia công (`window` = hôm nay, hôm nay + ngưỡng), dòng thường theo luật cũ; không phụ thuộc
    chip lọc *Gia công*. `renewing` chỉ có ở dòng gia công. Mã lạ trả None (bỏ qua như cũ).
    """
    if code not in _PROCESSING_STATE:
        return None
    day, warn_until = window
    processing = contract_state_filter(Contract.end_date, Contract.is_renewing, _PROCESSING_STATE[code], day, warn_until)
    old = _old_expiry_parts().get(code)
    normal = and_(Contract.is_processing.is_(False), old) if old is not None else false()
    return or_(and_(Contract.is_processing.is_(True), processing), normal)


def _expiry_rank(window: tuple):
    """Hạng cột Hiệu lực: Đã hết hạn < Hết hạn, đang gia hạn < Sắp hết hạn < Còn hiệu lực < Không thời hạn.

    Dòng gia công xếp theo nhãn gia công (bao-CR-818, N1); dòng thường giữ đúng thứ tự cũ.
    """
    day, warn_until = window
    old = _old_expiry_parts()
    rank_of_state = {EXPIRED: 1, RENEWING: 2, SOON: 3, VALID: 4, NO_DATE: 5}
    state = contract_expiry_state_expr(Contract.end_date, Contract.is_renewing, day, warn_until)
    return case(
        (Contract.is_processing.is_(True), case(*[(state == s, r) for s, r in rank_of_state.items()], else_=5)),
        (old["no_end"], 5),
        (old["expired"], 1),
        (old["expiring_soon"], 3),
        else_=4,
    )


def list_sort_allow(window: tuple | None = None) -> dict:
    if window is None:
        from app.modules.contract.controller import processing_window
        window = processing_window()
    return {
        "party_type": Contract.party_name,
        "contract_type": build_value_rank_expression(Contract.contract_type, CONTRACT_TYPE_LABEL_ORDER),
        "expiry": _expiry_rank(window),
        "signed": Contract.signed,
    }

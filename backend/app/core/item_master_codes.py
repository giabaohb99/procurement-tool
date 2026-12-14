"""Bộ mã của danh mục mã hàng sản xuất (công cụ QLSX đợt đầu, kế hoạch 261128 bước P1).

Thuần stdlib: `code_sets.py` phải nạp được khi chạy `scripts/gen_status_ts.py`. Số đã cấp KHÔNG ĐỔI, KHÔNG TÁI DÙNG
(luật R2, QĐ-11). Mô tả chức năng: `doc/erp/san-xuat/chuc-nang/13-cong-cu-qlsx-dot-dau.md` (CN-SX-01, 02).
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class ItemKind(IntEnum):
    """Nhóm lớn của một loại mã — cột `tab_item_code_type.item_kind` (SMALLINT). Theo QT khai báo sản xuất 09.07."""

    RAW_MATERIAL = 1     # nguyên liệu: NLNK, NLT, NA
    SEMI_FINISHED = 2    # bán thành phẩm: BTPR, BTPM, BTPNK, BTPCT, BTP R&D
    PACKAGING = 3        # vật tư bao bì: chai, nắp, nhãn, túi, thùng, hộp, xô, can, lon, cốc, seal, NDT
    FINISHED_GOOD = 4    # hàng hóa thành phẩm: HH
    COST = 5             # mã chi phí: CPNK, PPT, PĐG — không nhập kho, không có tồn


class ItemCodeRule(IntEnum):
    """Cách hệ gợi ý mã mới của một loại mã — cột `tab_item_code_type.code_rule` (SMALLINT)."""

    SEQUENCE = 1     # tiền tố + số chạy (mặc định 4 chữ số): NAP0188, CPT0256, NLT0335
    HH_SUFFIX = 2    # tiền tố + 4 số cuối mã hàng hóa, trùng thì thêm .1, .2: NHG4995, NDT4995.1
    MANUAL = 3       # người khai tự gõ (mã theo quy tắc Lab, mã cũ không theo luật)


class AttributeDataType(IntEnum):
    """Kiểu giá trị của một thuộc tính — cột `tab_attribute.data_type` (SMALLINT)."""

    TEXT = 1
    NUMBER = 2
    SELECT = 3    # chọn từ `tab_attribute_option`
    BOOL = 4
    DATE = 5


class SupplierItemMapStatus(IntEnum):
    """Trạng thái một cặp mã DEGO ↔ mã NCC gia công — cột `tab_supplier_item_map.status` (SMALLINT).

    Câu 11 (chốt 30/11/2026): QLDL bấm Chốt, NCC không cần xác nhận. Chỉ cặp ĐÃ CHỐT dùng để tự đổi mã khi nạp tồn / công
    nợ NCC gửi. Sửa mã của cặp đã chốt thì cặp quay về CHƯA CHỐT.
    """

    DRAFT = 1       # chưa chốt (mọi dòng nạp từ sheet Data đồng bộ NCC GC)
    CONFIRMED = 2   # QLDL đã chốt
    INACTIVE = 3    # ngưng dùng (NCC đổi mã, mã DEGO ngưng) — giữ lại để tra lịch sử


class ItemCodeRequestStatus(IntEnum):
    """Trạng thái phiếu khai mã mới — cột `tab_item_code_request.status` (SMALLINT). Kế hoạch 261128 P2, CN-SX-03.

    Tạm chốt A2: MISA tạo mã trước, ERP lấy mã về. Phiếu duyệt xong thì Kế toán tạo mã trên MISA rồi ghi mã MISA vào phiếu;
    lúc ghi, hệ kích hoạt luôn (tạo dòng mã hàng + thuộc tính). Mã chưa kích hoạt không có trong danh mục nên không chọn được
    trên YCMH, ĐMH, định mức.
    """

    DRAFT = 1       # nháp, người khai sửa được
    PENDING = 2     # chờ duyệt
    APPROVED = 3    # đã duyệt, chờ Kế toán tạo mã trên MISA
    ACTIVATED = 4   # đã có mã MISA và đã kích hoạt trên ERP
    RETURNED = 5    # bị trả lại để sửa rồi gửi lại
    CANCELLED = 6   # hủy hoặc bị từ chối


class ItemCodeRequestReason(IntEnum):
    """Vì sao cần mã mới — cột `tab_item_code_request.reason_kind` (SMALLINT)."""

    NEW_ITEM = 1          # vật tư / hàng hóa mới hoàn toàn
    CHANGED_ATTRIBUTE = 2  # đổi chất liệu, kích thước, màu, hàm lượng... của mã cũ (mã đã cấp không đổi, phải khai mã mới)
    SUPPLIER_QUOTE = 3    # theo báo giá của NCC
    ORDER = 4             # theo đơn hàng


ITEM_KIND_LABELS = {
    ItemKind.RAW_MATERIAL: "Nguyên liệu",
    ItemKind.SEMI_FINISHED: "Bán thành phẩm",
    ItemKind.PACKAGING: "Vật tư bao bì",
    ItemKind.FINISHED_GOOD: "Hàng hóa thành phẩm",
    ItemKind.COST: "Chi phí",
}
ITEM_CODE_RULE_LABELS = {
    ItemCodeRule.SEQUENCE: "Tiền tố + số chạy",
    ItemCodeRule.HH_SUFFIX: "Tiền tố + 4 số cuối mã hàng hóa",
    ItemCodeRule.MANUAL: "Nhập tay",
}
ATTRIBUTE_DATA_TYPE_LABELS = {
    AttributeDataType.TEXT: "Chữ",
    AttributeDataType.NUMBER: "Số",
    AttributeDataType.SELECT: "Chọn từ danh sách",
    AttributeDataType.BOOL: "Có / không",
    AttributeDataType.DATE: "Ngày",
}


SUPPLIER_ITEM_MAP_STATUS_LABELS = {
    SupplierItemMapStatus.DRAFT: "Chưa chốt",
    SupplierItemMapStatus.CONFIRMED: "Đã chốt",
    SupplierItemMapStatus.INACTIVE: "Ngưng dùng",
}


ITEM_CODE_REQUEST_STATUS_LABELS = {
    ItemCodeRequestStatus.DRAFT: "Nháp",
    ItemCodeRequestStatus.PENDING: "Chờ duyệt",
    ItemCodeRequestStatus.APPROVED: "Chờ mã MISA",
    ItemCodeRequestStatus.ACTIVATED: "Đã kích hoạt",
    ItemCodeRequestStatus.RETURNED: "Trả lại",
    ItemCodeRequestStatus.CANCELLED: "Đã hủy",
}
ITEM_CODE_REQUEST_REASON_LABELS = {
    ItemCodeRequestReason.NEW_ITEM: "Mặt hàng mới",
    ItemCodeRequestReason.CHANGED_ATTRIBUTE: "Đổi thuộc tính mã cũ",
    ItemCodeRequestReason.SUPPLIER_QUOTE: "Theo báo giá NCC",
    ItemCodeRequestReason.ORDER: "Theo đơn hàng",
}


def _set(name: str, title: str, labels: dict) -> CodeSet:
    return register(CodeSet(name, title, [Code(str(int(k)), v, sort_order=int(k), key=k.name) for k, v in labels.items()]))


ITEM_KIND_SET = _set("item_kind", "Nhóm mã hàng", ITEM_KIND_LABELS)
ITEM_CODE_RULE_SET = _set("item_code_rule", "Quy tắc sinh mã", ITEM_CODE_RULE_LABELS)
ATTRIBUTE_DATA_TYPE_SET = _set("attribute_data_type", "Kiểu thuộc tính", ATTRIBUTE_DATA_TYPE_LABELS)
SUPPLIER_ITEM_MAP_STATUS_SET = _set("supplier_item_map_status", "Trạng thái mã NCC gia công",
                                    SUPPLIER_ITEM_MAP_STATUS_LABELS)
ITEM_CODE_REQUEST_STATUS_SET = _set("item_code_request_status", "Trạng thái phiếu khai mã mới",
                                    ITEM_CODE_REQUEST_STATUS_LABELS)
ITEM_CODE_REQUEST_REASON_SET = _set("item_code_request_reason", "Lý do khai mã mới", ITEM_CODE_REQUEST_REASON_LABELS)

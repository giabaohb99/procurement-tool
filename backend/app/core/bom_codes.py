"""Các bộ mã định mức của phần Sản phẩm (duoc-CR-814, tệp 01 mục 5; khoản hao hụt ở duoc-CR-924).

R2/QĐ-11: cột trạng thái là SMALLINT + IntEnum, API trả số kèm nhãn. Số đã cấp giữ nguyên nghĩa mãi mãi, không tái dùng.
Thuần stdlib để `scripts/gen_status_ts.py` nạp được. `BomLineRole` 1 đến 5 trùng số với `PackagingRole` của định mức bao bì cũ
(`packaging_price_codes.py`): bài canh giữ hai bên khớp nhau.
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class BomStatus(IntEnum):
    """Trạng thái bản định mức, cột `tab_bom.status`. Cột này quyết định bản có đang dùng được không."""

    DRAFT = 1
    PENDING = 2        # chờ duyệt: chưa có đường chuyển ở P4 nhưng mọi luật vẫn hiểu đúng (kế hoạch quyết 3)
    ACTIVE = 3
    RETIRED = 4


class BomPurpose(IntEnum):
    """Mục đích bản định mức, cột `tab_bom.purpose`."""

    INTERNAL = 1
    TAX = 2


class BomLineRole(IntEnum):
    """Vai của dòng định mức, cột `tab_bom_line.line_role`."""

    CONTAINER = 1          # bao bì chứa (chai, can, xô, túi)
    CAP = 2
    LABEL = 3
    CARTON_LABEL = 4
    CARTON = 5
    BOX = 6
    OTHER_MATERIAL = 7     # vật tư khác
    INTERMEDIATE = 8       # ruột (bán thành phẩm)
    RAW_MATERIAL = 9       # nguyên liệu
    ADDITIVE = 10          # phụ gia
    MIXING_FEE = 11        # phí phối
    PACKING_FEE = 12       # phí đóng gói
    OTHER_COST = 13        # chi phí khác


class BomQtyBasis(IntEnum):
    """Lượng của dòng tính theo gì, cột `tab_bom_line.qty_basis`."""

    PER_OUTPUT = 1         # theo `base_qty` đơn vị đầu ra
    PER_CARTON = 2
    PER_BOX = 3


class BomSupplier(IntEnum):
    """Bên lo thành phần, cột `tab_bom_line.supplied_by`."""

    UNSET = 0
    OWN = 1                # bên mình
    CLIENT = 2             # khách
    PROCESSOR = 3          # nơi gia công


class BomWasteBasis(IntEnum):
    """Số lượng của khoản hao hụt tính theo gì, cột `basis` của `tab_waste_set_item` và `tab_bom_waste_item` (duoc-CR-924)."""

    PER_RUN = 1            # một lần cho cả đợt, làm bao nhiêu cũng vậy
    PER_UNIT = 2           # nhân số lượng thành phẩm
    PER_CARTON = 3         # nhân số thùng (quy cách thùng của bản), làm tròn lên
    PER_BOX = 4            # nhân số hộp (quy cách hộp của bản), làm tròn lên
    PERCENT = 5            # phần trăm của số lượng thành phẩm, 0 đến 100


class FormulaViewEndReason(IntEnum):
    """Lý do kết thúc phiên xem công thức, cột `tab_formula_view_session.end_reason` (duoc-CR-818). Số đã cấp không đổi, không tái dùng."""

    OPEN = 0               # đang mở
    CLIENT = 1             # người xem đóng (đổi bản, rời trang)
    TIMEOUT = 2            # hết nhịp: im quá hạn, máy chủ hoặc việc đêm đóng
    CAP = 3                # chạm trần thời lượng một phiên


NOT_RETIRED: tuple[int, ...] = (BomStatus.DRAFT, BomStatus.PENDING, BomStatus.ACTIVE)
PACKAGING_ROLES: tuple[int, ...] = (1, 2, 3, 4, 5)        # trùng `PackagingRole`
COST_ROLES: tuple[int, ...] = (BomLineRole.MIXING_FEE, BomLineRole.PACKING_FEE, BomLineRole.OTHER_COST)

BOM_STATUS_LABELS: dict[BomStatus, str] = {
    BomStatus.DRAFT: "Nháp",
    BomStatus.PENDING: "Chờ duyệt",
    BomStatus.ACTIVE: "Hiệu lực",
    BomStatus.RETIRED: "Hết hiệu lực",
}
BOM_PURPOSE_LABELS: dict[BomPurpose, str] = {BomPurpose.INTERNAL: "Nội bộ", BomPurpose.TAX: "Thuế"}
BOM_LINE_ROLE_LABELS: dict[BomLineRole, str] = {
    BomLineRole.CONTAINER: "Bao bì chứa",
    BomLineRole.CAP: "Nắp",
    BomLineRole.LABEL: "Nhãn",
    BomLineRole.CARTON_LABEL: "Nhãn dán thùng",
    BomLineRole.CARTON: "Thùng",
    BomLineRole.BOX: "Hộp",
    BomLineRole.OTHER_MATERIAL: "Vật tư khác",
    BomLineRole.INTERMEDIATE: "Ruột (bán thành phẩm)",
    BomLineRole.RAW_MATERIAL: "Nguyên liệu",
    BomLineRole.ADDITIVE: "Phụ gia",
    BomLineRole.MIXING_FEE: "Phí phối",
    BomLineRole.PACKING_FEE: "Phí đóng gói",
    BomLineRole.OTHER_COST: "Chi phí khác",
}
BOM_QTY_BASIS_LABELS: dict[BomQtyBasis, str] = {
    BomQtyBasis.PER_OUTPUT: "Theo đơn vị đầu ra",
    BomQtyBasis.PER_CARTON: "Theo một thùng",
    BomQtyBasis.PER_BOX: "Theo một hộp",
}
BOM_SUPPLIER_LABELS: dict[BomSupplier, str] = {
    BomSupplier.UNSET: "Chưa ghi",
    BomSupplier.OWN: "Bên mình",
    BomSupplier.CLIENT: "Khách",
    BomSupplier.PROCESSOR: "Nơi gia công",
}
BOM_WASTE_BASIS_LABELS: dict[BomWasteBasis, str] = {
    BomWasteBasis.PER_RUN: "Cố định mỗi đợt",
    BomWasteBasis.PER_UNIT: "Mỗi đơn vị thành phẩm",
    BomWasteBasis.PER_CARTON: "Mỗi thùng",
    BomWasteBasis.PER_BOX: "Mỗi hộp",
    BomWasteBasis.PERCENT: "% số lượng sản xuất",
}
FORMULA_VIEW_END_REASON_LABELS: dict[FormulaViewEndReason, str] = {
    FormulaViewEndReason.OPEN: "Đang mở",
    FormulaViewEndReason.CLIENT: "Người xem đóng",
    FormulaViewEndReason.TIMEOUT: "Hết nhịp",
    FormulaViewEndReason.CAP: "Chạm trần phiên",
}


def _codes(labels: dict) -> list[Code]:
    return [Code(str(int(k)), v, sort_order=int(k), key=k.name) for k, v in labels.items()]


BOM_STATUS_SET = register(CodeSet("bom_status", "Trạng thái bản định mức", _codes(BOM_STATUS_LABELS)))
BOM_PURPOSE_SET = register(CodeSet("bom_purpose", "Mục đích bản định mức", _codes(BOM_PURPOSE_LABELS)))
BOM_LINE_ROLE_SET = register(CodeSet("bom_line_role", "Vai của dòng định mức", _codes(BOM_LINE_ROLE_LABELS)))
BOM_QTY_BASIS_SET = register(CodeSet("bom_qty_basis", "Cách tính lượng của dòng định mức", _codes(BOM_QTY_BASIS_LABELS)))
BOM_SUPPLIER_SET = register(CodeSet("bom_supplier", "Bên lo thành phần của dòng định mức", _codes(BOM_SUPPLIER_LABELS)))
BOM_WASTE_BASIS_SET = register(CodeSet("bom_waste_basis", "Cách tính khoản hao hụt", _codes(BOM_WASTE_BASIS_LABELS)))
FORMULA_VIEW_END_REASON_SET = register(CodeSet("formula_view_end_reason", "Lý do kết thúc phiên xem công thức",
                                               _codes(FORMULA_VIEW_END_REASON_LABELS)))

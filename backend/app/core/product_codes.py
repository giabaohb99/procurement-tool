"""Bộ mã phần Sản phẩm P1 (duoc-CR-809): loại mã, ba trạng thái của mã, nhóm đơn vị, tình trạng tồn.

R2/QĐ-11: cột trạng thái là SMALLINT + IntEnum, API trả số kèm nhãn. Thuần stdlib để
`scripts/gen_status_ts.py` nạp được. Luật bất biến: số đã cấp giữ nguyên nghĩa mãi mãi, không tái dùng.
`StockCondition` khai đủ 4 số ngay từ P1 vì phần Kho dùng (số 4 chỉ của Kho, cặp mã nhà cung cấp không dùng).
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class ItemRole(IntEnum):
    """Loại mã, cột `tab_product.item_role`; chỉ là nhãn."""

    UNCLASSIFIED = 0
    PACKAGING = 1        # vật tư bao bì
    MATERIAL = 2         # nguyên liệu
    SEMI_FINISHED = 3    # bán thành phẩm
    FINISHED = 4         # thành phẩm
    FEE_SERVICE = 5      # phí, dịch vụ


class ProductBizStatus(IntEnum):
    """Trạng thái sử dụng, cột `tab_product.biz_status`. Số 3 tương ứng `is_active = false`."""

    IN_USE = 1
    SUSPENDED = 2
    STOPPED = 3


class ProductDesignStatus(IntEnum):
    """Trạng thái thiết kế, in ấn, cột `tab_product.design_status`; 0 là không áp dụng."""

    NOT_APPLICABLE = 0
    DESIGNING = 1
    WAIT_PROCESSOR_APPROVAL = 2
    APPROVED = 3
    PRINTED = 4
    REPRINT_NEEDED = 5
    DROPPED = 6


class ProductLegalStatus(IntEnum):
    """Trạng thái pháp lý do người phụ trách chuyển tay, cột `tab_product.legal_status`."""

    NOT_APPLICABLE = 0
    MISSING_DOCS = 1
    COMPLETE = 2


class UnitCategory(IntEnum):
    """Nhóm đơn vị, cột `tab_unit.category`."""

    UNCATEGORIZED = 0
    COUNT = 1
    MASS = 2
    VOLUME = 3
    LENGTH = 4
    AREA = 5
    PACKAGING = 6


class StockCondition(IntEnum):
    """Tình trạng hàng — cột `condition` của dòng phiếu kho, sổ kho, dòng tồn (SMALLINT).

    bao-CR-810 khai trước bộ này cho phần Kho; duoc-CR-809 gộp chung tệp, GIỮ NGUYÊN tên khóa và nhãn của Kho.
    Cặp mã nhà cung cấp của phần Sản phẩm chỉ dùng 1, 2, 3; số 4 chỉ có ở Kho.
    """

    NORMAL = 1      # thường: dùng được, tính vào tồn có thể sản xuất
    DEFECT = 2      # lỗi
    RECOVERED = 3   # thu hồi: ruột lấy lại từ hàng lỗi, chờ kiểm lại (phòng gọi là đổ thu)
    PENDING_QC = 4  # chờ kiểm: hàng mới về chưa kiểm (nhập tạm trên sheet)


class AttributeDataType(IntEnum):
    """Kiểu dữ liệu của thuộc tính, cột `tab_attribute.data_type` (duoc-CR-811, tệp 01 mục 4.6).

    P2 chỉ cho tạo kiểu 1, 2, 4, 6 (`ATTRIBUTE_CREATABLE_TYPES`); 3, 5, 7, 8 giữ chỗ cho đợt sau, API từ chối.
    """

    TEXT = 1
    NUMBER = 2
    RANGE = 3
    CHOICE = 4
    MULTI_CHOICE = 5
    BOOLEAN = 6
    LINK = 7
    DATE = 8


class AttributeSourceType(IntEnum):
    """Nguồn của giá trị thuộc tính, cột `tab_attribute_value.source_type`. Chỉ số 1 dùng ở P2; 2, 3, 4 giữ chỗ."""

    PRODUCT = 1
    BRAND = 2
    SUPPLIER = 3
    ITEM_GROUP = 4


# Hằng dùng chung (luật 4 và đường đọc Thu mua).
PURCHASING_ITEM_ROLES: tuple[int, ...] = (0, 1, 2)   # loại mã Thu mua nhìn thấy mặc định
WORSE_BIZ: frozenset[int] = frozenset({ProductBizStatus.SUSPENDED, ProductBizStatus.STOPPED})   # rời Đang dùng thì ghi lý do (duoc-CR-881)
WORSE_DESIGN: frozenset[int] = frozenset({ProductDesignStatus.REPRINT_NEEDED, ProductDesignStatus.DROPPED})
WORSE_LEGAL: frozenset[int] = frozenset({ProductLegalStatus.MISSING_DOCS})
PHYSICAL_UNIT_CATEGORIES: frozenset[int] = frozenset(
    {UnitCategory.MASS, UnitCategory.VOLUME, UnitCategory.LENGTH, UnitCategory.AREA}
)

ATTRIBUTE_CREATABLE_TYPES: frozenset[int] = frozenset(
    {AttributeDataType.TEXT, AttributeDataType.NUMBER, AttributeDataType.CHOICE, AttributeDataType.BOOLEAN}
)
ATTRIBUTE_USABLE_SOURCES: frozenset[int] = frozenset({AttributeSourceType.PRODUCT})
MAX_ATTRIBUTE_OPTIONS = 300       # trần lựa chọn của một thuộc tính kiểu chọn
MAX_ATTRIBUTES_PER_PRODUCT = 60   # trần giá trị thuộc tính của một mã (đợt ghi giá trị dùng)

ITEM_ROLE_LABELS: dict[ItemRole, str] = {
    ItemRole.UNCLASSIFIED: "Chưa phân loại",
    ItemRole.PACKAGING: "Vật tư bao bì",
    ItemRole.MATERIAL: "Nguyên liệu",
    ItemRole.SEMI_FINISHED: "Bán thành phẩm",
    ItemRole.FINISHED: "Thành phẩm",
    ItemRole.FEE_SERVICE: "Phí, dịch vụ",
}
PRODUCT_BIZ_STATUS_LABELS: dict[ProductBizStatus, str] = {
    ProductBizStatus.IN_USE: "Đang dùng",
    ProductBizStatus.SUSPENDED: "Tạm ngưng",
    ProductBizStatus.STOPPED: "Ngưng",
}
PRODUCT_DESIGN_STATUS_LABELS: dict[ProductDesignStatus, str] = {
    ProductDesignStatus.NOT_APPLICABLE: "Không áp dụng",
    ProductDesignStatus.DESIGNING: "Đang thiết kế",
    ProductDesignStatus.WAIT_PROCESSOR_APPROVAL: "Chờ nơi gia công duyệt",
    ProductDesignStatus.APPROVED: "Đã duyệt",
    ProductDesignStatus.PRINTED: "Đã in",
    ProductDesignStatus.REPRINT_NEEDED: "Cần in lại",
    ProductDesignStatus.DROPPED: "Bỏ",
}
PRODUCT_LEGAL_STATUS_LABELS: dict[ProductLegalStatus, str] = {
    ProductLegalStatus.NOT_APPLICABLE: "Không áp dụng",
    ProductLegalStatus.MISSING_DOCS: "Thiếu giấy tờ",
    ProductLegalStatus.COMPLETE: "Đủ",
}
UNIT_CATEGORY_LABELS: dict[UnitCategory, str] = {
    UnitCategory.UNCATEGORIZED: "Chưa phân nhóm",
    UnitCategory.COUNT: "Đếm",
    UnitCategory.MASS: "Khối lượng",
    UnitCategory.VOLUME: "Thể tích",
    UnitCategory.LENGTH: "Chiều dài",
    UnitCategory.AREA: "Diện tích",
    UnitCategory.PACKAGING: "Đóng gói",
}
STOCK_CONDITION_LABELS: dict[StockCondition, str] = {
    StockCondition.NORMAL: "Dùng được",
    StockCondition.DEFECT: "Lỗi",
    StockCondition.RECOVERED: "Thu hồi",
    StockCondition.PENDING_QC: "Chờ kiểm",
}
ATTRIBUTE_DATA_TYPE_LABELS: dict[AttributeDataType, str] = {
    AttributeDataType.TEXT: "Chữ",
    AttributeDataType.NUMBER: "Số",
    AttributeDataType.RANGE: "Khoảng",
    AttributeDataType.CHOICE: "Chọn một",
    AttributeDataType.MULTI_CHOICE: "Chọn nhiều",
    AttributeDataType.BOOLEAN: "Có / không",
    AttributeDataType.LINK: "Liên kết",
    AttributeDataType.DATE: "Ngày",
}
ATTRIBUTE_SOURCE_TYPE_LABELS: dict[AttributeSourceType, str] = {
    AttributeSourceType.PRODUCT: "Sản phẩm",
    AttributeSourceType.BRAND: "Thương hiệu",
    AttributeSourceType.SUPPLIER: "Nhà cung cấp",
    AttributeSourceType.ITEM_GROUP: "Phân loại",
}


def _codes(labels: dict) -> list[Code]:
    return [Code(str(int(k)), v, sort_order=int(k), key=k.name) for k, v in labels.items()]


ITEM_ROLE_SET = register(CodeSet("item_role", "Loại mã sản phẩm", _codes(ITEM_ROLE_LABELS)))
PRODUCT_BIZ_STATUS_SET = register(CodeSet("product_biz_status", "Trạng thái sử dụng của mã", _codes(PRODUCT_BIZ_STATUS_LABELS)))
PRODUCT_DESIGN_STATUS_SET = register(CodeSet("product_design_status", "Trạng thái thiết kế của mã", _codes(PRODUCT_DESIGN_STATUS_LABELS)))
PRODUCT_LEGAL_STATUS_SET = register(CodeSet("product_legal_status", "Trạng thái pháp lý của mã", _codes(PRODUCT_LEGAL_STATUS_LABELS)))
UNIT_CATEGORY_SET = register(CodeSet("unit_category", "Nhóm đơn vị tính", _codes(UNIT_CATEGORY_LABELS)))
STOCK_CONDITION_SET = register(CodeSet("stock_condition", "Tình trạng hàng", _codes(STOCK_CONDITION_LABELS)))
ATTRIBUTE_DATA_TYPE_SET = register(CodeSet("attribute_data_type", "Kiểu dữ liệu của thuộc tính", _codes(ATTRIBUTE_DATA_TYPE_LABELS)))
ATTRIBUTE_SOURCE_TYPE_SET = register(CodeSet("attribute_source_type", "Nguồn của giá trị thuộc tính", _codes(ATTRIBUTE_SOURCE_TYPE_LABELS)))

"""Chín bộ mã pháp lý của phần Sản phẩm (duoc-CR-812, tệp 01 mục 5).

R2/QĐ-11: cột trạng thái là SMALLINT + IntEnum, API trả số kèm nhãn. Số đã cấp giữ nguyên nghĩa mãi mãi, không tái dùng.
Thuần stdlib để `scripts/gen_status_ts.py` nạp được. `ProductLegalStatus` (0, 1, 2) đã có ở `product_codes.py` từ P1.
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class LegalCategory(IntEnum):
    """Loại tên pháp lý, cột `tab_legal_name.category`."""

    PESTICIDE = 1          # thuốc bảo vệ thực vật
    FERTILIZER = 2         # phân bón
    PREPARATION = 3        # chế phẩm
    BIO_PREPARATION = 4    # chế phẩm sinh học
    INSECTICIDE_PREP = 5   # chế phẩm diệt côn trùng
    OTHER = 9              # khác


class LegalBizStatus(IntEnum):
    """Tình trạng kinh doanh của hồ sơ, cột `tab_legal_record.biz_status`."""

    IN_BUSINESS = 1        # đang kinh doanh
    NOT_YET = 2            # chưa kinh doanh
    BUSINESS_STOPPED = 3   # ngưng kinh doanh (sau 6 tháng không có đơn)
    USE_STOPPED = 4        # ngưng sử dụng
    UPDATE_ON_DEMAND = 5   # cập nhật khi có nhu cầu


class LegalOwnership(IntEnum):
    """Hình thức sở hữu của hồ sơ, cột `tab_legal_record.ownership_type`."""

    UNSET = 0
    OWNED = 1
    EXCLUSIVE_NAME_RENT = 2
    MASS_NAME_RENT = 3
    EXCLUSIVE_DISTRIBUTION = 4
    BOUGHT_FINISHED = 5
    CLIENT_AUTHORIZED = 6
    CLIENT_AUTHORIZED_RENEWING = 7


class LegalSupplyMode(IntEnum):
    """Cách có hàng của hồ sơ, cột `tab_legal_record.supply_mode`."""

    UNSET = 0
    SELF_MADE = 1
    BOUGHT_FINISHED = 2


class LegalDocType(IntEnum):
    """Loại giấy tờ, cột `tab_legal_document.doc_type`."""

    AUTHORIZATION = 1
    REGISTRATION = 2           # giấy đăng ký, lưu hành
    CONFORMITY_CERT = 3        # chứng nhận hợp quy
    CONFORMITY_DECLARATION = 4  # công bố hợp quy
    CONFORMITY_NOTICE = 5      # thông báo tiếp nhận hợp quy (CÓ xét hạn)
    INTERNAL_CONTRACT = 6
    PROCESSOR_CONTRACT = 7     # hợp đồng với nơi gia công


class LegalRelation(IntEnum):
    """Quan hệ của nơi gia công / đối tượng với hồ sơ, cột `tab_legal_record_scope.relation_type`."""

    UNSET = 0
    OWNER = 1
    DISTRIBUTOR = 2
    NAME_RENTER = 3
    AUTHORIZED = 4


class LegalPartyRole(IntEnum):
    """Vai của bên trong hồ sơ, cột `tab_legal_record_party.party_role`."""

    LESSOR = 1        # bên cho thuê, ủy quyền
    LESSEE = 2        # bên nhận thuê tên
    REGISTRANT = 3    # đơn vị đứng tên đăng ký
    OTHER = 9


class LegalExpiryState(IntEnum):
    """Tình trạng hạn của giấy / hồ sơ, tính lúc đọc, không lưu. Số lớn hơn là xấu hơn."""

    NO_DOCUMENT = 0
    VALID = 1
    EXPIRING_SOON = 2
    MISSING_DATE = 3
    EXPIRED_RENEWING = 4
    EXPIRED = 5


class ProductLegalDisplay(IntEnum):
    """Giá trị pháp lý hiện trên mã, tính lúc đọc: 0 đến 2 là `legal_status` chuyển tay, 3 đến 8 tính từ hồ sơ."""

    NOT_APPLICABLE = 0
    MISSING_DOCS = 1
    COMPLETE = 2
    VALID = 3
    EXPIRING_SOON = 4
    MISSING_DATE = 5
    EXPIRED_RENEWING = 6
    EXPIRED = 7
    NO_APPLICABLE_RECORD = 8


# Chứng nhận, công bố hợp quy sheet chỉ ghi ngày cấp: không có `valid_to` vẫn là còn hạn. Số 5 CÓ xét hạn (chốt 10/12/2026).
NO_EXPIRY_DOC_TYPES: frozenset[int] = frozenset({LegalDocType.CONFORMITY_CERT, LegalDocType.CONFORMITY_DECLARATION})

LEGAL_CATEGORY_LABELS: dict[LegalCategory, str] = {
    LegalCategory.PESTICIDE: "Thuốc bảo vệ thực vật",
    LegalCategory.FERTILIZER: "Phân bón",
    LegalCategory.PREPARATION: "Chế phẩm",
    LegalCategory.BIO_PREPARATION: "Chế phẩm sinh học",
    LegalCategory.INSECTICIDE_PREP: "Chế phẩm diệt côn trùng",
    LegalCategory.OTHER: "Khác",
}
LEGAL_BIZ_STATUS_LABELS: dict[LegalBizStatus, str] = {
    LegalBizStatus.IN_BUSINESS: "Đang kinh doanh",
    LegalBizStatus.NOT_YET: "Chưa kinh doanh",
    LegalBizStatus.BUSINESS_STOPPED: "Ngưng kinh doanh",
    LegalBizStatus.USE_STOPPED: "Ngưng sử dụng",
    LegalBizStatus.UPDATE_ON_DEMAND: "Cập nhật khi có nhu cầu",
}
LEGAL_OWNERSHIP_LABELS: dict[LegalOwnership, str] = {
    LegalOwnership.UNSET: "Chưa ghi",
    LegalOwnership.OWNED: "Sở hữu",
    LegalOwnership.EXCLUSIVE_NAME_RENT: "Thuê tên độc quyền",
    LegalOwnership.MASS_NAME_RENT: "Thuê tên đại trà",
    LegalOwnership.EXCLUSIVE_DISTRIBUTION: "Độc quyền phân phối",
    LegalOwnership.BOUGHT_FINISHED: "Mua hàng thành phẩm",
    LegalOwnership.CLIENT_AUTHORIZED: "Nhận ủy quyền từ khách",
    LegalOwnership.CLIENT_AUTHORIZED_RENEWING: "Nhận ủy quyền từ khách có gia hạn pháp lý",
}
LEGAL_SUPPLY_MODE_LABELS: dict[LegalSupplyMode, str] = {
    LegalSupplyMode.UNSET: "Chưa ghi",
    LegalSupplyMode.SELF_MADE: "Tự cấu thành",
    LegalSupplyMode.BOUGHT_FINISHED: "Mua thành phẩm",
}
LEGAL_DOC_TYPE_LABELS: dict[LegalDocType, str] = {
    LegalDocType.AUTHORIZATION: "Ủy quyền",
    LegalDocType.REGISTRATION: "Giấy đăng ký, lưu hành",
    LegalDocType.CONFORMITY_CERT: "Chứng nhận hợp quy",
    LegalDocType.CONFORMITY_DECLARATION: "Công bố hợp quy",
    LegalDocType.CONFORMITY_NOTICE: "Thông báo tiếp nhận hợp quy",
    LegalDocType.INTERNAL_CONTRACT: "Hợp đồng nội bộ",
    LegalDocType.PROCESSOR_CONTRACT: "Hợp đồng với nơi gia công",
}
LEGAL_RELATION_LABELS: dict[LegalRelation, str] = {
    LegalRelation.UNSET: "Chưa ghi",
    LegalRelation.OWNER: "Sở hữu",
    LegalRelation.DISTRIBUTOR: "Phân phối",
    LegalRelation.NAME_RENTER: "Thuê tên",
    LegalRelation.AUTHORIZED: "Nhận ủy quyền",
}
LEGAL_PARTY_ROLE_LABELS: dict[LegalPartyRole, str] = {
    LegalPartyRole.LESSOR: "Bên cho thuê, ủy quyền",
    LegalPartyRole.LESSEE: "Bên nhận thuê tên",
    LegalPartyRole.REGISTRANT: "Đơn vị đứng tên đăng ký",
    LegalPartyRole.OTHER: "Khác",
}
LEGAL_EXPIRY_STATE_LABELS: dict[LegalExpiryState, str] = {
    LegalExpiryState.NO_DOCUMENT: "Không có giấy tờ",
    LegalExpiryState.VALID: "Còn hạn",
    LegalExpiryState.EXPIRING_SOON: "Sắp hết hạn",
    LegalExpiryState.MISSING_DATE: "Thiếu ngày",
    LegalExpiryState.EXPIRED_RENEWING: "Hết hạn, đang gia hạn",
    LegalExpiryState.EXPIRED: "Hết hạn",
}
PRODUCT_LEGAL_DISPLAY_LABELS: dict[ProductLegalDisplay, str] = {
    ProductLegalDisplay.NOT_APPLICABLE: "Không áp dụng",
    ProductLegalDisplay.MISSING_DOCS: "Thiếu giấy tờ",
    ProductLegalDisplay.COMPLETE: "Đủ",
    ProductLegalDisplay.VALID: "Còn hạn",
    ProductLegalDisplay.EXPIRING_SOON: "Sắp hết hạn",
    ProductLegalDisplay.MISSING_DATE: "Thiếu ngày",
    ProductLegalDisplay.EXPIRED_RENEWING: "Hết hạn, đang gia hạn",
    ProductLegalDisplay.EXPIRED: "Hết hạn",
    ProductLegalDisplay.NO_APPLICABLE_RECORD: "Chưa có hồ sơ áp dụng",
}


def _codes(labels: dict) -> list[Code]:
    return [Code(str(int(k)), v, sort_order=int(k), key=k.name) for k, v in labels.items()]


LEGAL_CATEGORY_SET = register(CodeSet("legal_category", "Loại tên pháp lý", _codes(LEGAL_CATEGORY_LABELS)))
LEGAL_BIZ_STATUS_SET = register(CodeSet("legal_biz_status", "Tình trạng kinh doanh của hồ sơ pháp lý", _codes(LEGAL_BIZ_STATUS_LABELS)))
LEGAL_OWNERSHIP_SET = register(CodeSet("legal_ownership", "Hình thức sở hữu của hồ sơ pháp lý", _codes(LEGAL_OWNERSHIP_LABELS)))
LEGAL_SUPPLY_MODE_SET = register(CodeSet("legal_supply_mode", "Cách có hàng của hồ sơ pháp lý", _codes(LEGAL_SUPPLY_MODE_LABELS)))
LEGAL_DOC_TYPE_SET = register(CodeSet("legal_doc_type", "Loại giấy tờ pháp lý", _codes(LEGAL_DOC_TYPE_LABELS)))
LEGAL_RELATION_SET = register(CodeSet("legal_relation", "Quan hệ trong phạm vi hồ sơ pháp lý", _codes(LEGAL_RELATION_LABELS)))
LEGAL_PARTY_ROLE_SET = register(CodeSet("legal_party_role", "Vai của bên trong hồ sơ pháp lý", _codes(LEGAL_PARTY_ROLE_LABELS)))
LEGAL_EXPIRY_STATE_SET = register(CodeSet("legal_expiry_state", "Tình trạng hạn của giấy tờ pháp lý", _codes(LEGAL_EXPIRY_STATE_LABELS)))
PRODUCT_LEGAL_DISPLAY_SET = register(CodeSet("product_legal_display", "Tình trạng pháp lý hiện trên mã", _codes(PRODUCT_LEGAL_DISPLAY_LABELS)))

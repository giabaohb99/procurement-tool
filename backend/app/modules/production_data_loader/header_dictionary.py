"""Từ điển tiêu đề: vai nguồn, gợi ý tên sheet, tên gọi trường, khối neo của sheet pháp lý (duoc-CR-822, phase 01 mục 3).

CHỈ chứa TÊN CỘT và hằng cấu trúc, không có mã / tên hàng hóa hay công ty. Tên gọi viết ở dạng đã chuẩn hóa (bỏ dấu, chữ thường,
gộp khoảng trắng); đuôi `*` là khớp tiền tố. Tệp ánh xạ ngoài repo (khối `headers`, `sheet_hints`) thêm / ghi đè được.
"""
from dataclasses import dataclass, field

NHAN_MAC, PHAP_LY = "nhan_mac", "phap_ly"       # hai tệp nguồn


@dataclass(frozen=True)
class BlockField:
    """Trường của khối neo: cột = cột neo + `offset`; ô tiêu đề con phải bắt đầu bằng `expect` (rỗng = không kiểm)."""

    name: str
    offset: int
    expect: str = ""


@dataclass(frozen=True)
class RoleSpec:
    role: str
    file_kind: str
    sheet_hints: tuple[str, ...]                       # chuỗi đã chuẩn hóa mà tên sheet phải chứa; rỗng = chỉ theo chữ ký
    fields: dict[str, tuple[str, ...]]                 # trường -> các tên gọi
    required: tuple[str, ...]                          # chữ ký: đủ các trường này mới nhận sheet
    blocks: dict[str, tuple[tuple[str, ...], tuple[BlockField, ...]]] = field(default_factory=dict)   # tên khối -> (neo, trường)
    sub_rows: int = 0                                  # số dòng tiêu đề con dưới dòng khóa


def _blocks(**kw: tuple[tuple[str, ...], tuple[BlockField, ...]]) -> dict:
    return kw


ROLES: dict[str, RoleSpec] = {
    "master_list": RoleSpec(
        "master_list", NHAN_MAC, ("danh sach tong",),
        {"code": ("ma hh",), "biz_text": ("tinh trang sp",), "brand_text": ("dai dien phap ly/ hoa don*",),
         "legal_name_text": ("ten dang ky",), "trade_name": ("ten nhan hieu (nb)",), "line": ("dong san pham",),
         "name": ("ten san pham",), "unit": ("dvt chinh",)},
        required=("code", "name", "trade_name", "unit")),
    "bottle_catalog": RoleSpec(
        "bottle_catalog", NHAN_MAC, ("dm chai",),
        {"code": ("ma vtbb",), "name": ("ten vat tu",), "group": ("phan loai",), "unit": ("don vi tinh",),
         "capacity": ("dung tich",), "weight_size": ("kich thuoc / trong luong",), "neck": ("co chai",),
         "color": ("mau sac",), "material": ("chat lieu",)},
        required=("code", "name", "capacity")),
    "carton_catalog": RoleSpec(
        "carton_catalog", NHAN_MAC, ("dm thung",),
        {"code": ("ma vtbb",), "name": ("ten thung",), "group": ("phan loai",), "unit": ("don vi tinh",),
         "dims": ("kich thuoc thung",), "weight_size": ("kich thuoc / trong luong",), "color": ("mau sac",),
         "material": ("chat lieu",)},
        required=("code", "name", "dims")),
    "label_catalog": RoleSpec(
        "label_catalog", NHAN_MAC, ("dm tuinhan",),
        {"code": ("ma vtbb",), "name": ("ten",), "group": ("phan loai",), "unit": ("don vi tinh",),
         "material": ("chat lieu",), "line": ("dong san pham",), "measure": ("the tich/ trong luong",)},
        required=("code", "name", "measure")),
    "processor_list": RoleSpec(
        "processor_list", NHAN_MAC, ("dm nsx",),
        {"full_name": ("don vi sx-gc-dg",), "short_name": ("ten viet tat",), "address": ("dia chi",)},
        required=("full_name", "short_name")),
    "legal_records": RoleSpec(
        "legal_records", PHAP_LY, ("30.10",),
        {"category": ("phan loai",), "name": ("ten phap ly",), "formula": ("cong thuc phap ly",),
         "biz_text": ("hien trang kd",), "link": ("link phap ly",), "supply": ("hinh thuc",),
         "invoice_company": ("don vi nhan hoa don dau vao",), "ncc1": ("ncc1",), "ncc2": ("ncc2",), "ncc3": ("ncc3",)},
        required=("category", "name", "formula"), sub_rows=1,
        blocks=_blocks(
            auth=(("uy quyen",), (BlockField("auth_no", -1, "so"), BlockField("auth_from", 0, "ngay hieu luc"),
                                  BlockField("auth_to", 1, "ngay het han"), BlockField("lessor", 2, "ben cho thue"),
                                  BlockField("lessee", 3, "ben nhan thue ten"), BlockField("ownership", 4, "hinh thuc so huu"))),
            reg=(("giay dang ky/ giay luu hanh",), (BlockField("reg_no", -1, "so"), BlockField("reg_from", 0, "ngay hieu luc"),
                                                    BlockField("reg_to", 1, "ngay het han"), BlockField("reg_party", 2, "don vi"))),
            cert=(("giay chung nhan phu hop quy chuan*",), (BlockField("cert_no", 0, "so"), BlockField("cert_date", 1, "ngay danh gia"),
                                                            BlockField("cert_party", 2, "don vi"))),
            decl=(("cong bo hop quy",), (BlockField("decl_no", 0, "so"), BlockField("decl_date", 1, "ngay cong bo"),
                                         BlockField("decl_party", 2, "don vi cong bo"))),
            notice=(("thong bao tiep nhan hop quy*",), (BlockField("notice_no", -1, "so"), BlockField("notice_from", 0, "ngay hieu luc"),
                                                        BlockField("notice_to", 1, "ngay het han"), BlockField("notice_party", 2, "don vi"))),
            rel1=(("ncc1",), (BlockField("rel1", 1, "phan loai so huu"),)),
            rel2=(("ncc2",), (BlockField("rel2", 1, "phan loai so huu"),)),
            rel3=(("ncc3",), (BlockField("rel3", 1, "phan loai so huu"),)),
            internal_contract=(("hop dong noi bo*",), tuple(BlockField(f"internal_{i}", i) for i in range(6))),
            brand_use=(("cac thuong hieu dang su dung ten phap ly*",), tuple(BlockField(f"brand_use_{i}", i) for i in range(6))),
        )),
}

# khối giá trị của tệp ánh xạ ngoài repo (phase 01 mục 3.3)
MAPPING_BLOCKS = ("sheet_hints", "headers", "brand", "processor_alias", "internal_processors", "role_by_group", "role_by_prefix",
                  "unit_alias", "status_text", "legal_category", "ownership", "relation", "biz_text", "supply_mode")

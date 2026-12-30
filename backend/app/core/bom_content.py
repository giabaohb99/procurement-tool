"""Các LOẠI NỘI DUNG của định mức sản phẩm, mỗi loại một khóa quyền riêng (duoc-CR-933).

Đây là chỗ DUY NHẤT khai loại. Thêm một loại là thêm một phần tử vào `BOM_CONTENT_TYPES`: danh sách khóa quyền, nhãn, phạm vi theo người
lập, lọc danh sách, giấu dòng, chặn sửa và bản hằng số cho giao diện đều đọc từ đây. Giao diện còn phải ghi tên khóa vào `permission-types.ts`
(bài `test_dong_bo_giao_dien_v2.py` đỏ nếu quên) và cấp quyền cho vai trò bằng một migration.

Loại đầu tiên (`bom`) là loại GỐC: không xem được nó thì không mở được bản, các loại khác chỉ mở thêm. Vai dòng hay loại mã chưa khai ở đâu
thì đòi ĐỦ mọi loại mới thấy, tức là mặc định bị giấu. Thuần stdlib để `scripts/gen_status_ts.py` nạp được.
"""
from dataclasses import dataclass

from app.core.bom_codes import BomLineRole as Line
from app.core.product_codes import ItemRole as Item


@dataclass(frozen=True)
class BomContentType:
    entity: str                                # khóa quyền: `read` xem, `write` sửa; phạm vi theo người lập bản
    label: str
    line_roles: frozenset[int]                 # dòng mang vai này thuộc loại này
    item_roles: frozenset[int]                 # dòng trỏ mã loại này, và bản định mức CỦA mã loại này, thuộc loại này
    header_fields: tuple[str, ...] = ()        # cột đầu phiếu chỉ người xem được loại này mới thấy


BOM_CONTENT_TYPES: tuple[BomContentType, ...] = (
    BomContentType("bom", "vật tư bao bì",
                   frozenset({Line.CONTAINER, Line.CAP, Line.LABEL, Line.CARTON_LABEL, Line.CARTON, Line.BOX, Line.OTHER_MATERIAL,
                              Line.MIXING_FEE, Line.PACKING_FEE, Line.OTHER_COST}),
                   frozenset({Item.UNCLASSIFIED, Item.PACKAGING, Item.FINISHED, Item.FEE_SERVICE})),
    BomContentType("bom_material", "nguyên liệu, phụ gia", frozenset({Line.RAW_MATERIAL, Line.ADDITIVE}), frozenset({Item.MATERIAL})),
    BomContentType("bom_formula", "bán thành phẩm", frozenset({Line.INTERMEDIATE}), frozenset({Item.SEMI_FINISHED}), ("density",)),
)
BASE_ENTITY = BOM_CONTENT_TYPES[0].entity
EXTRA_TYPES = BOM_CONTENT_TYPES[1:]
CONTENT_ENTITIES = tuple(t.entity for t in BOM_CONTENT_TYPES)
EXTRA_ENTITIES = CONTENT_ENTITIES[1:]
ALL_CONTENT = frozenset(CONTENT_ENTITIES)
CONTENT_LABELS = {t.entity: t.label for t in BOM_CONTENT_TYPES}
_OF_LINE = {int(role): t.entity for t in BOM_CONTENT_TYPES for role in t.line_roles}
_OF_ITEM = {int(role): t.entity for t in BOM_CONTENT_TYPES for role in t.item_roles}


def list_product_entities(item_role: int | None) -> frozenset[str]:
    """Các khóa phải có để mở bản định mức CỦA một mã."""
    entity = _OF_ITEM.get(int(item_role or 0))
    return frozenset({BASE_ENTITY, entity}) if entity else ALL_CONTENT


def list_line_entities(line_role: int | None, item_role: int | None) -> frozenset[str]:
    """Các khóa phải có để thấy một dòng: xét cả vai của dòng lẫn loại của mã thành phần, nên đặt sai vai không làm lộ."""
    by_line = _OF_LINE.get(int(line_role or 0))
    return list_product_entities(item_role) | {by_line} if by_line else ALL_CONTENT


def describe_content(entities) -> str:
    """Tên các loại theo thứ tự khai, để ghép vào câu báo."""
    return ", ".join(t.label for t in BOM_CONTENT_TYPES if t.entity in entities)

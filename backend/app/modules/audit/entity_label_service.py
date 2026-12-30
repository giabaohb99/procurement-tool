"""Mã / tên của bản ghi được nhắc trong nhật ký (duoc-CR-915), để màn *Nhật ký sản phẩm* không chỉ ghi số id.

Mỗi loại đối tượng một truy vấn IN cho cả trang. Chỉ tra bản ghi người xem đọc được: người xem toàn hệ nhờ `setting.read` nhưng
thiếu quyền của đối tượng thì không nhận nhãn. Bản ghi đã xóa hay ngoài phạm vi không có trong kết quả.
"""
from importlib import import_module

from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, user_has_permission
from app.core.scoping import scope_condition
from app.modules.bom.content_access import resolve_access

#  Đối tượng -> (module, model, các cột ghép thành nhãn, khóa quyền xem).
_LABEL_SOURCES: dict[str, tuple[str, str, tuple[str, ...], str]] = {
    "product": ("app.modules.product.model", "Product", ("code", "name"), "product"),
    "product_brand": ("app.modules.product.model", "ProductBrand", ("code", "name"), "product"),
    "bom": ("app.modules.bom.model", "Bom", ("code",), "bom"),
    "legal_name": ("app.modules.legal_name.model", "LegalName", ("name",), "legal_name"),
    "attribute": ("app.modules.product_attribute.model", "Attribute", ("name",), "product"),
    "attribute_template": ("app.modules.product_attribute.model", "AttributeTemplate", ("name",), "product"),
    "attribute_section": ("app.modules.product_attribute.model", "AttributeSection", ("name",), "product"),
    "item_group": ("app.modules.catalog.model", "ItemGroup", ("name",), "item_group"),
    "unit": ("app.modules.catalog.model", "Unit", ("name",), "unit"),
}


def load_entity_labels(db: Session, user, logs) -> dict[tuple[str, int], str]:
    """`{(đối tượng, id): nhãn}` cho các dòng nhật ký của một trang."""
    ids: dict[str, set[int]] = {}
    for log in logs:
        if log.entity in _LABEL_SOURCES and log.entity_id:
            ids.setdefault(log.entity, set()).add(log.entity_id)
    labels: dict[tuple[str, int], str] = {}
    for entity, wanted in ids.items():
        module, name, columns, perm_key = _LABEL_SOURCES[entity]
        if not user_has_permission(db, user, perm_key, "read"):
            continue
        model = getattr(import_module(module), name)
        query = db.query(model.id, *(getattr(model, c) for c in columns)).filter(model.id.in_(wanted))
        if entity == "bom":              # bản của mã nguyên liệu, bán thành phẩm cần thêm quyền loại đó
            scope = resolve_access(db, user).bom_condition()
        else:
            scope = scope_condition(model, perm_key, user, get_perm_profile(db, user), "read")
        if scope is not None:
            query = query.filter(scope)
        for row_id, *parts in query:
            labels[(entity, row_id)] = " · ".join(dict.fromkeys(p for p in parts if p))
    return labels

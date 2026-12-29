from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.crud import commit_or_conflict
from app.modules.catalog.model import Unit
from app.modules.catalog.name_key import normalize_name_key

from .code_rules import find_product_by_code
from .model import Product
from .references import describe_references, list_reference_columns
from .schema import ProductCreate, ProductUpdate

# Tham số TRẦN do `apply_filters` lo (chữ -> LIKE, `is_*` -> bool). Cột số + `item_group` do `list_filters.py` lo (duoc-CR-823).
FILTERABLE = ["code", "name", "unit", "hh_code", "hh_name", "is_active"]
# Bộ lọc điều kiện `<cột>__<toán tử>`: thêm cột số / nhóm để `brand_id__in`, `item_role__in`... chạy như trước.
OPERATOR_FILTERABLE = [*FILTERABLE, "item_group", "item_role", "brand_id", "item_group_id", "legal_name_id",
                       "biz_status", "design_status", "legal_status"]
ENTITY = "product"
#  duoc-CR-812: ba loại tệp gắn vào MÃ — ảnh (`product`), tệp thiết kế, tệp chứng nhận; xóa mã xóa dây cả ba.
#  Ảnh đại diện ở danh sách mã vẫn chỉ đọc loại `product` (`product/controller.py`).
LINK_ENTITIES = ("product", "product_artwork", "product_certificate")
# duoc-CR-809: cột P1 cho phép NULL; mọi cột khác của schema cập nhật là NOT NULL nên `null` gửi lên thì bỏ qua
# (tránh lỗi 500 từ MySQL).
_NULLABLE_UPDATE_FIELDS = frozenset({"item_group_id", "stock_unit_id", "brand_id", "shelf_life_days", "barcode"})

_CONFLICT_MESSAGE = "Mã hàng hoặc mã vạch vừa được người khác dùng, hãy tải lại rồi thử lại"


def list_products(db: Session, base_query, pg: dict, with_total: bool = True):
    """Trả `(total, items)`. `with_total=False` bỏ câu đếm (ô chọn mã không dùng tổng), khi đó `total` là None.

    "Nối hoãn" (duoc-CR-823): chọn `id` đã xếp + LIMIT trước, rồi lấy dòng rộng theo `id`. Cùng ORDER BY nên cùng thứ tự
    (ô trống cuối, khóa phụ `id` do `apply_sort` gắn); sắp xếp theo cột chữ không phải kéo cả dòng rộng
    (`search_text` 1.200 ký tự) qua filesort: 84 xuống 47 ms ở 60.000 mã.
    """
    total = base_query.count() if with_total else None
    if not base_query._order_by_clauses:
        base_query = base_query.order_by(Product.id.desc())
    ids = [row[0] for row in base_query.with_entities(Product.id).offset(pg["offset"]).limit(pg["limit"]).all()]
    if not ids:
        return total, []
    by_id = {p.id: p for p in db.query(Product).filter(Product.id.in_(ids)).all()}
    return total, [by_id[i] for i in ids if i in by_id]


def get_product(db: Session, pid: int) -> Product:
    obj = db.get(Product, pid)
    if not obj:
        raise HTTPException(404, "Không tìm thấy sản phẩm")
    return obj


class DuplicateProductCodeError(HTTPException):
    """bao-CR-810 (N3): mã đã có. Vẫn là `HTTPException(400)` để bộ nạp dữ liệu, script bắt như cũ; đường HTTP tạo mã bắt riêng
    để trả kèm mã, tên, id của mã có sẵn (giao diện hiện liên kết *Mở mã này*)."""

    def __init__(self, existing: Product):
        super().__init__(400, f"Mã hàng {existing.code} đã có: {existing.name}. Mở mã đó để dùng lại, hoặc đặt mã khác.")
        self.existing = existing


def ensure_stock_unit(db: Session, data: ProductCreate) -> None:
    """Mã tạo tay phải có đơn vị tính nằm trong danh mục (duoc-CR-917). `stock_unit_id` lạ do `sync_rules` tự chặn."""
    if data.stock_unit_id is not None:
        return
    text = data.unit.strip()
    if not text:
        raise HTTPException(400, "Đơn vị tính là bắt buộc")
    key = normalize_name_key(text)          # cùng khóa so với `sync_rules`: *kg* khớp *Kg*
    if not any(normalize_name_key(name) == key for (name,) in db.query(Unit.name)):
        raise HTTPException(400, f'Danh mục không có đơn vị tính "{text}"')


def create_product(db: Session, data: ProductCreate, user_id: int) -> Product:
    existing = find_product_by_code(db, data.code)
    if existing is not None:
        raise DuplicateProductCodeError(existing)
    obj = Product(**data.model_dump(exclude_unset=True), created_by=user_id, updated_by=user_id)
    db.add(obj)
    commit_or_conflict(db, _CONFLICT_MESSAGE)
    db.refresh(obj)
    record(db, user_id, ENTITY, obj.id, "create")
    return obj


def update_product(db: Session, pid: int, data: ProductUpdate, user_id: int) -> Product:
    obj = get_product(db, pid)
    for key, value in data.model_dump(exclude_unset=True).items():
        if value is None and key not in _NULLABLE_UPDATE_FIELDS:
            continue
        setattr(obj, key, value)
    obj.updated_by = user_id
    commit_or_conflict(db, _CONFLICT_MESSAGE)
    db.refresh(obj)
    record(db, user_id, ENTITY, obj.id, "update")
    return obj


def count_references(db: Session, code: str) -> list[tuple[str, int]]:
    """ai-CR-169: số chứng từ đang trỏ tới một mã. Bảng nào được đếm khai ở `references.list_reference_columns`."""
    if not code:
        return []
    product_id = db.query(Product.id).filter(Product.code == code).scalar()
    keys = {"code": code, "id": product_id}
    return [(label, n) for label, column, kind in list_reference_columns() if keys[kind]
            and (n := db.query(func.count()).filter(column == keys[kind]).scalar())]


def ensure_deletable(db: Session, obj: Product) -> None:
    """Còn chứng từ tham chiếu thì KHÔNG xóa — chỉ có thể bỏ tick "Đang dùng" (`is_active`)."""
    refs = count_references(db, obj.code)
    if refs:
        raise HTTPException(400, describe_references(obj.code, refs))


def delete_product_links(db: Session, obj: Product) -> int:
    """duoc-CR-809: xóa dây ảnh (`FileLink` có `entity = "product"`) của mã sắp xóa; trả số dây đã xóa.

    duoc-CR-812: xóa thêm dây tệp thiết kế (`product_artwork`) và tệp chứng nhận (`product_certificate`).

    duoc-CR-811: xóa luôn giá trị tính chất của mã (`tab_attribute_value`, nguồn sản phẩm).

    Không `db.delete(obj)`, không commit: nơi gọi tự quyết. `tab_file_link` không có khóa ngoài tới mã nên bỏ qua bước này
    là để lại dây mồ côi, và id mã được cấp lại sau này sẽ nhặt nhầm ảnh cũ.
    """
    from app.modules.attachment.model import FileLink
    from app.modules.legal_name.model import LegalNameProduct
    from app.modules.product_attribute.model import AttributeValue

    # duoc-CR-811: giá trị tính chất của mã (`source_id` không có khóa ngoài). Xóa bằng vòng ORM (tối đa 60 dòng mỗi mã) để
    # bộ theo dõi thay đổi ghi từng dòng; cả năm đường xóa đi qua hàm này nên một chỗ là đủ.
    # `FOR UPDATE`: MySQL repeatable-read, đọc thường sẽ không thấy dòng giá trị người khác vừa commit sau khi khóa mã.
    for value_row in (db.query(AttributeValue).filter(AttributeValue.source_type == 1, AttributeValue.source_id == obj.id)
                      .with_for_update().all()):
        db.delete(value_row)
    for link_row in db.query(LegalNameProduct).filter(LegalNameProduct.product_id == obj.id).with_for_update().all():
        db.delete(link_row)                       # duoc-CR-919: gỡ mã khỏi các pháp lý
    return (db.query(FileLink)
            .filter(FileLink.entity.in_(LINK_ENTITIES), FileLink.entity_id == obj.id)
            .delete(synchronize_session=False))


def delete_product_with_links(db: Session, obj: Product) -> None:
    """Kiểm còn chứng từ (400 nếu có) rồi xóa mã cùng dây ảnh. Không commit: nơi gọi commit và ghi nhật ký."""
    ensure_deletable(db, obj)
    delete_product_links(db, obj)
    db.delete(obj)


def delete_product(db: Session, pid: int, user_id: int) -> None:
    obj = get_product(db, pid)
    delete_product_with_links(db, obj)
    # duoc-CR-812: lỗi khóa ngoài lọt bộ đếm (chạy đua với thêm dòng phạm vi) thành 400, không 500.
    commit_or_conflict(db, "Sản phẩm vừa được dùng ở nơi khác (hồ sơ pháp lý), không xóa được; hãy tải lại rồi thử lại")
    record(db, user_id, ENTITY, pid, "delete")


def load_thumbnails(db: Session, product_ids: list[int]) -> dict[int, tuple[str, int]]:
    """Ảnh đại diện của từng mã (ảnh có `sort_order` nhỏ nhất): `{id mã: (đường ảnh, id liên kết tệp)}`, một câu hỏi cho cả lô."""
    from app.modules.attachment.model import FileLink, StoredFile

    if not product_ids:
        return {}
    query = (db.query(FileLink.entity_id, StoredFile.url, FileLink.id)
             .join(StoredFile, StoredFile.id == FileLink.file_id)
             .filter(FileLink.entity == "product", FileLink.entity_id.in_(product_ids))
             .order_by(FileLink.entity_id, FileLink.sort_order.asc(), FileLink.id.desc()))
    found: dict[int, tuple[str, int]] = {}
    for product_id, url, link_id in query:
        found.setdefault(product_id, (url, link_id))
    return found

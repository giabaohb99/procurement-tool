from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.crud import commit_or_conflict

from .code_rules import find_product_by_code
from .model import Product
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
    """ai-CR-169: số chứng từ đang trỏ tới sản phẩm theo chuỗi `product_code`.

    `tab_product` là bảng SKU, không có FK nào trỏ vào — 7 bảng nối bằng chuỗi mã (xem
    `doc/erp/mat-hang/tai-lieu-ky-thuat/mo-hinh-du-lieu-san-pham.md`). ⚠️ KHÔNG lọc theo phạm vi dữ liệu,
    cố ý: chốt toàn vẹn phải đếm hết.
    """
    from app.modules.goods_receipt.model import GoodsReceipt
    from app.modules.inventory.model import Inventory, InventoryMove
    from app.modules.purchase_history.model import PurchaseHistory
    from app.modules.purchase_order.model import POItem
    from app.modules.purchase_request.model import PurchaseRequestItem
    from app.modules.survey_request.model import SurveyRequestOption

    if not code:
        return []
    checks = [
        ("dòng yêu cầu mua hàng", db.query(PurchaseRequestItem).filter(PurchaseRequestItem.product_code == code)),
        ("dòng đơn mua hàng", db.query(POItem).filter(POItem.product_code == code)),
        ("phiếu nhập kho", db.query(GoodsReceipt).filter(GoodsReceipt.product_code == code)),
        ("dòng tồn kho", db.query(Inventory).filter(Inventory.product_code == code)),
        ("phát sinh kho", db.query(InventoryMove).filter(InventoryMove.product_code == code)),
        ("lịch sử mua hàng", db.query(PurchaseHistory).filter(PurchaseHistory.product_code == code)),
        ("phương án yêu cầu báo giá",
         db.query(SurveyRequestOption).filter(SurveyRequestOption.system_product_code == code)),
    ]
    #  bao-CR-810: Kho sản xuất trỏ sản phẩm bằng id có khóa ngoài thật; bảng nào cũng chép `product_code` nên đếm theo mã.
    from app.modules.stock.model import StockBalance, StockDocLine, StockLevel, StockLot

    checks += [
        ("dòng phiếu kho sản xuất", db.query(StockDocLine).filter(StockDocLine.product_code == code)),
        ("dòng tồn kho sản xuất", db.query(StockBalance).filter(StockBalance.product_code == code)),
        ("lô hàng", db.query(StockLot).filter(StockLot.product_code == code)),
        ("mức tồn tối thiểu", db.query(StockLevel).filter(StockLevel.product_code == code)),
    ]
    #  duoc-CR-812: hồ sơ pháp lý trỏ mã bằng id có khóa ngoài thật (phạm vi theo mã).
    from app.modules.legal_name.model import LegalRecordScope

    product_id = db.query(Product.id).filter(Product.code == code).scalar()
    if product_id:
        checks.append(("phạm vi hồ sơ pháp lý",
                       db.query(LegalRecordScope).filter(LegalRecordScope.product_id == product_id)))
        #  duoc-CR-814: định mức trỏ mã bằng id có khóa ngoài thật, MỌI trạng thái kể cả nháp (mã được làm ra, thành phần, mã cùng ruột).
        from app.modules.bom.model import Bom, BomLine

        checks += [
            ("bản định mức", db.query(Bom).filter(Bom.product_id == product_id)),
            ("dòng định mức", db.query(BomLine).filter(BomLine.component_id == product_id)),
            ("dòng định mức cùng ruột", db.query(BomLine).filter(BomLine.same_as_product_id == product_id)),
        ]
        #  duoc-CR-815: cặp mã nhà cung cấp trỏ mã bằng id có khóa ngoài thật, MỌI trạng thái (xóa cặp trước rồi mới xóa mã).
        from app.modules.product_supplier_code.model import ProductSupplierCode

        checks.append(("cặp mã nhà cung cấp", db.query(ProductSupplierCode).filter(ProductSupplierCode.product_id == product_id)))
    return [(label, n) for label, q in checks if (n := q.count())]


def ensure_deletable(db: Session, obj: Product) -> None:
    """Còn chứng từ tham chiếu thì KHÔNG xóa — chỉ có thể bỏ tick "Đang dùng" (`is_active`)."""
    refs = count_references(db, obj.code)
    if refs:
        total = sum(n for _, n in refs)
        detail = ", ".join(f"{n} {label}" for label, n in refs)
        raise HTTPException(
            400, f"Sản phẩm \"{obj.code}\" đang được dùng ở {total} chứng từ ({detail}), "
                 "chỉ có thể ngưng dùng (bỏ tick \"Đang dùng\") chứ không xóa được.")


def delete_product_links(db: Session, obj: Product) -> int:
    """duoc-CR-809: xóa dây ảnh (`FileLink` có `entity = "product"`) của mã sắp xóa; trả số dây đã xóa.

    duoc-CR-812: xóa thêm dây tệp thiết kế (`product_artwork`) và tệp chứng nhận (`product_certificate`).

    duoc-CR-811: xóa luôn giá trị tính chất của mã (`tab_attribute_value`, nguồn sản phẩm).

    Không `db.delete(obj)`, không commit: nơi gọi tự quyết. `tab_file_link` không có khóa ngoài tới mã nên bỏ qua bước này
    là để lại dây mồ côi, và id mã được cấp lại sau này sẽ nhặt nhầm ảnh cũ.
    """
    from app.modules.attachment.model import FileLink
    from app.modules.product_attribute.model import AttributeValue

    # duoc-CR-811: giá trị tính chất của mã (`source_id` không có khóa ngoài). Xóa bằng vòng ORM (tối đa 60 dòng mỗi mã) để
    # bộ theo dõi thay đổi ghi từng dòng; cả năm đường xóa đi qua hàm này nên một chỗ là đủ.
    # `FOR UPDATE`: MySQL repeatable-read, đọc thường sẽ không thấy dòng giá trị người khác vừa commit sau khi khóa mã.
    for value_row in (db.query(AttributeValue).filter(AttributeValue.source_type == 1, AttributeValue.source_id == obj.id)
                      .with_for_update().all()):
        db.delete(value_row)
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

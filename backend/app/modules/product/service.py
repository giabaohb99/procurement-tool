from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record

from .model import Product, ProductFixedPrice, ProductGroup, ProductGroupLink, ProductStatus
from .schema import VIRTUAL_FIELDS, ProductCreate, ProductUpdate

FILTERABLE = ["code", "name", "item_group", "unit", "hh_code", "hh_name", "is_active", "code_type_id", "status_id"]
ENTITY = "product"
NULLABLE_FIELDS = ("min_stock", "max_stock", "loss_rate", "vat_rate", "description")


def list_products(db: Session, base_query, pg: dict):
    total = base_query.count()
    if not base_query._order_by_clauses:
        base_query = base_query.order_by(Product.id.desc())
    items = base_query.offset(pg["offset"]).limit(pg["limit"]).all()
    return total, items


def get_product(db: Session, pid: int) -> Product:
    obj = db.get(Product, pid)
    if not obj:
        raise HTTPException(404, "Không tìm thấy sản phẩm")
    return obj


def create_product(db: Session, data: ProductCreate, user_id: int) -> Product:
    if db.query(Product).filter(Product.code == data.code).first():
        raise HTTPException(400, "Mã sản phẩm đã tồn tại")
    #  QLSX đợt đầu: có loại mã thì mã phải đúng tiền tố và đúng mẫu số của loại.
    from app.modules.item_master.service import check_code_matches_type
    check_code_matches_type(db, data.code, data.code_type_id, creating=True)
    values = data.model_dump()
    group_ids = values.pop("group_ids", None)
    fixed_price = values.pop("fixed_purchase_price", None)
    #  Ô số / chữ để trống của trang thông tin = chưa khai: bỏ khỏi dict để cột nhận mặc định.
    values = {k: v for k, v in values.items() if v is not None}
    obj = Product(**values, created_by=user_id, updated_by=user_id)
    db.add(obj)
    db.flush()
    from app.core.product_codes import ProductStatusChangeSource
    from .status_service import set_initial_status
    set_initial_status(db, obj, user_id, ProductStatusChangeSource.CREATE, active=data.is_active)
    if group_ids:
        set_groups(db, obj, group_ids)
    if fixed_price is not None:
        set_fixed_price(db, obj, fixed_price, user_id)
    db.commit()
    db.refresh(obj)
    record(db, user_id, ENTITY, obj.id, "create")
    return obj


def update_product(db: Session, pid: int, data: ProductUpdate, user_id: int) -> Product:
    obj = get_product(db, pid)
    values = data.model_dump(exclude_unset=True)
    group_ids = values.pop("group_ids", None) if "group_ids" in values else None
    has_price = "fixed_purchase_price" in values
    fixed_price = values.pop("fixed_purchase_price", None)
    for key in VIRTUAL_FIELDS:
        values.pop(key, None)
    #  Ô số / Mô tả nhận NULL (= xóa trắng); ô chữ khác gửi null thì coi như không gửi, kẻo ghi NULL vào cột NOT NULL.
    values = {k: v for k, v in values.items() if v is not None or k in NULLABLE_FIELDS}
    new_code = (values.pop("code", None) or "").strip()
    old_code, moved = "", 0
    if new_code and new_code != obj.code:
        from .code_service import rename_code
        old_code, moved = rename_code(db, obj, new_code, values.get("code_type_id", obj.code_type_id), user_id)
    if values.get("code_type_id"):
        #  Gắn loại cho mã cũ: chỉ xét tiền tố (mã cũ không đổi được nên không ép mẫu số).
        from app.modules.item_master.service import check_code_matches_type
        check_code_matches_type(db, obj.code, values["code_type_id"], creating=False)
    _check_stock_range(values.get("min_stock", obj.min_stock), values.get("max_stock", obj.max_stock))
    for key, value in values.items():
        setattr(obj, key, value)
    if group_ids is not None:
        set_groups(db, obj, group_ids)
    if has_price:
        set_fixed_price(db, obj, fixed_price, user_id)
    obj.updated_by = user_id
    db.commit()
    db.refresh(obj)
    record(db, user_id, ENTITY, obj.id, "update",
           f"Đổi mã sản phẩm {old_code} thành {obj.code}, kéo theo {moved} dòng ở chứng từ và danh mục liên quan"
           if old_code else "")
    return obj


def _check_stock_range(min_stock, max_stock) -> None:
    """Sửa một trong hai ô tồn thì so với giá trị đang lưu của ô kia (schema chỉ so được khi gửi cả hai)."""
    if min_stock is not None and max_stock is not None and float(min_stock) > float(max_stock):
        raise HTTPException(400, "Tồn tối thiểu không được lớn hơn tồn tối đa")


def set_groups(db: Session, product: Product, group_ids: list[int]) -> None:
    """Thay bộ Nhóm VTHH của mã. Nhóm mới gắn phải đang dùng; nhóm đã gắn từ trước mà nay ngưng thì vẫn giữ được."""
    wanted = {int(g) for g in group_ids if g}
    current = {gid for (gid,) in db.query(ProductGroupLink.group_id).filter(ProductGroupLink.product_id == product.id)}
    added = wanted - current
    if added:
        ok = {gid for (gid,) in db.query(ProductGroup.id).filter(ProductGroup.id.in_(added),
                                                                  ProductGroup.is_active == True)}  # noqa: E712
        if ok != added:
            raise HTTPException(400, "Có Nhóm VTHH không tồn tại hoặc đã ngưng dùng")
    removed = current - wanted
    if removed:
        db.query(ProductGroupLink).filter(ProductGroupLink.product_id == product.id,
                                          ProductGroupLink.group_id.in_(removed)).delete(synchronize_session=False)
    for gid in sorted(added):
        db.add(ProductGroupLink(product_id=product.id, group_id=gid))


def current_fixed_prices(db: Session, codes: list[str]) -> dict[str, float | None]:
    """Đơn giá mua cố định HIỆN HÀNH theo mã: dòng `id` lớn nhất của mỗi mã. Mã chưa từng khai không có khóa."""
    if not codes:
        return {}
    from sqlalchemy import func
    latest = (db.query(func.max(ProductFixedPrice.id)).filter(ProductFixedPrice.product_code.in_(codes))
              .group_by(ProductFixedPrice.product_code))
    rows = db.query(ProductFixedPrice.product_code, ProductFixedPrice.price).filter(ProductFixedPrice.id.in_(latest))
    return {code: (float(price) if price is not None else None) for code, price in rows}


def set_fixed_price(db: Session, product: Product, price: float | None, user_id: int) -> None:
    """Ghi giá mới thành MỘT dòng mới (giữ lịch sử); giá không đổi thì không ghi."""
    current = current_fixed_prices(db, [product.code]).get(product.code)
    if current == price or (current is None and price is None):
        return
    db.add(ProductFixedPrice(product_code=product.code, price=price, created_by=user_id, updated_by=user_id))


def enrich_products(db: Session, rows: list[dict]) -> list[dict]:
    """Gắn tên trạng thái, Nhóm VTHH, đơn giá cố định và yêu cầu đổi trạng thái đang chờ — mỗi loại MỘT truy vấn cho cả trang."""
    if not rows:
        return rows
    from .model import ProductStatusChange
    from .status_service import serialize_changes

    ids = [r["id"] for r in rows]
    statuses = {s.id: s for s in db.query(ProductStatus).filter(
        ProductStatus.id.in_({r.get("status_id") or 0 for r in rows})).all()}
    links: dict[int, list[dict]] = {}
    for pid, gid, gname in (db.query(ProductGroupLink.product_id, ProductGroup.id, ProductGroup.name)
                            .join(ProductGroup, ProductGroup.id == ProductGroupLink.group_id)
                            .filter(ProductGroupLink.product_id.in_(ids))
                            .order_by(ProductGroup.sort_order, ProductGroup.name)):
        links.setdefault(pid, []).append({"id": gid, "name": gname})
    prices = current_fixed_prices(db, [r["code"] for r in rows])
    #  Yêu cầu còn mở = dòng MỚI NHẤT của mỗi mã, nếu đang chờ duyệt hoặc đang chờ người gửi chỉnh sửa.
    from sqlalchemy import func
    from app.core.product_codes import OPEN_CHANGE_STATES
    latest = (db.query(func.max(ProductStatusChange.id)).filter(ProductStatusChange.product_id.in_(ids))
              .group_by(ProductStatusChange.product_id))
    pending = db.query(ProductStatusChange).filter(ProductStatusChange.id.in_(latest),
                                                   ProductStatusChange.state.in_(OPEN_CHANGE_STATES)).all()
    pending_by_product = {p["product_id"]: p for p in serialize_changes(db, pending)}
    for r in rows:
        status = statuses.get(r.get("status_id") or 0)
        #  Mã do đường khác tạo (khai mã mới, nạp VTBB) có thể chưa gắn trạng thái: suy từ `is_active`.
        r["status_name"] = status.name if status else ("Đang hoạt động" if r.get("is_active") else "Ngưng sử dụng")
        r["status_allow_use"] = bool(status.allow_use) if status else bool(r.get("is_active"))
        r["status_code"] = status.code if status else ""     # giao diện tô màu trạng thái theo mã (sổ `/ui` C-07)
        r["groups"] = links.get(r["id"], [])
        r["group_ids"] = [g["id"] for g in r["groups"]]
        r["fixed_purchase_price"] = prices.get(r["code"])
        r["pending_status_change"] = pending_by_product.get(r["id"])
    return rows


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


def delete_product(db: Session, pid: int, user_id: int) -> None:
    obj = get_product(db, pid)
    ensure_deletable(db, obj)
    delete_side_rows(db, obj)
    db.delete(obj)
    db.commit()
    record(db, user_id, ENTITY, pid, "delete")


def delete_side_rows(db: Session, obj: Product) -> None:
    """Xóa mã thì xóa luôn bảng nối nhóm, lịch sử trạng thái và giá cố định của nó (không có FK nên phải tự dọn)."""
    from .model import ProductStatusChange
    db.query(ProductGroupLink).filter(ProductGroupLink.product_id == obj.id).delete(synchronize_session=False)
    db.query(ProductStatusChange).filter(ProductStatusChange.product_id == obj.id).delete(synchronize_session=False)
    db.query(ProductFixedPrice).filter(ProductFixedPrice.product_code == obj.code).delete(synchronize_session=False)

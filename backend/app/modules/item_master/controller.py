"""Đường API của danh mục mã hàng sản xuất (QLSX đợt đầu, kế hoạch 261128 P1).

Quyền: loại mã và thuộc tính là danh mục cấu hình mã hàng, gác bằng khóa `item_group` (Phân loại VTBB/NL) đang có — không mở
khóa mới cho tới khi phòng Sản xuất chốt ai giữ danh mục (câu 1). Giá trị thuộc tính của một mã gác bằng khóa `product`.
Cả hai khóa đang khai phạm vi PUBLIC nên không cần lọc phạm vi theo dòng.

Mã NCC gia công (DEGO ↔ NCC) có khóa riêng `supplier_item_map` (PUBLIC — danh mục dùng chung, mọi nhân sự xem): QLDL khai,
một người KHÁC **chốt** (quyền `approve`; câu 11 chốt 30/11/2026: NCC không cần xác nhận, người nhập không tự chốt).
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require
from app.core.crud import make_crud_router
from app.core.database import get_db
from app.core.decision_codes import DecisionAction
from app.core.response import success
from app.core.scoping import get_scoped
from app.modules.decision_log.service import list_decisions, record_decision

from . import service
from .model import Attribute, AttributeOption, CodeTypeAttribute, ItemCodeType, ProductAttribute, SupplierItemMap
from .schema import (AttributeCreate, AttributeOptionsPut, AttributeOut, AttributeUpdate, CodeTypeAttributesPut,
                     DuplicateCheckIn, ItemCodeTypeCreate, ItemCodeTypeOut, ItemCodeTypeUpdate, ProductAttributesPut,
                     SupplierItemMapCreate, SupplierItemMapIdsIn, SupplierItemMapOut, SupplierItemMapUpdate)


# ---------------------------------------------------------------- loại mã

def _enrich_code_types(db: Session, rows: list[dict]) -> None:
    counts = service.count_products_by_type(db, [r["id"] for r in rows])
    for r in rows:
        r["product_count"] = counts.get(r["id"], 0)
        r["display_name"] = f"{r['code']} · {r['name']}"   # nhãn ô chọn "Loại mã" ở form mã hàng


def _block_delete_code_type(db: Session, obj: ItemCodeType) -> None:
    n = service.count_products_by_type(db, [obj.id]).get(obj.id, 0)
    if n:
        raise HTTPException(400, f"Loại mã {obj.code} đang gắn {n} mã hàng, chỉ ngưng dùng được, không xóa")
    db.query(CodeTypeAttribute).filter(CodeTypeAttribute.code_type_id == obj.id).delete()


code_type_router = make_crud_router(
    "/api/item-code-types", "item_group", ItemCodeType,
    ItemCodeTypeCreate, ItemCodeTypeUpdate, ItemCodeTypeOut,
    ["code", "name", "item_kind", "code_rule", "is_stocked", "is_active"],
    unique_field="code", code_prefix=None, audit_entity="item_code_type",
    csv_headers={"id": "ID", "code": "Tiền tố", "name": "Loại mã", "item_kind": "Nhóm", "code_rule": "Quy tắc sinh mã",
                 "number_width": "Số chữ số", "name_pattern": "Mẫu tên", "note": "Ghi chú"},
    enrich_out=_enrich_code_types, before_delete=_block_delete_code_type)


# ---------------------------------------------------------------- thuộc tính

def _enrich_attributes(db: Session, rows: list[dict]) -> None:
    ids = [r["id"] for r in rows]
    counts = dict(db.query(AttributeOption.attribute_id, func.count(AttributeOption.id))
                  .filter(AttributeOption.attribute_id.in_(ids), AttributeOption.is_active == True)  # noqa: E712
                  .group_by(AttributeOption.attribute_id).all()) if ids else {}
    for r in rows:
        r["option_count"] = counts.get(r["id"], 0)


def _block_delete_attribute(db: Session, obj: Attribute) -> None:
    used = db.query(func.count(ProductAttribute.id)).filter(ProductAttribute.attribute_id == obj.id).scalar() or 0
    if used:
        raise HTTPException(400, f"Thuộc tính {obj.name} đang có giá trị trên {used} mã hàng, chỉ ngưng dùng được")
    db.query(CodeTypeAttribute).filter(CodeTypeAttribute.attribute_id == obj.id).delete()
    db.query(AttributeOption).filter(AttributeOption.attribute_id == obj.id).delete()


attribute_router = make_crud_router(
    "/api/attributes", "item_group", Attribute,
    AttributeCreate, AttributeUpdate, AttributeOut,
    ["code", "name", "data_type", "is_filterable", "is_active"],
    unique_field="code", code_prefix=None, audit_entity="attribute",
    csv_headers={"id": "ID", "code": "Mã", "name": "Thuộc tính", "data_type": "Kiểu", "unit_label": "Đơn vị",
                 "note": "Ghi chú"},
    enrich_out=_enrich_attributes, before_delete=_block_delete_attribute)


# ---------------------------------------------------------------- đường riêng

router = APIRouter(tags=["item_master"])


@router.get("/api/item-code-types/{type_id}/attributes")
def get_code_type_attributes(type_id: int, db: Session = Depends(get_db), user=Depends(require("item_group", "read"))):
    """Bộ thuộc tính của một loại mã: ô nào hiện trên form mã hàng, bắt buộc, định danh (dùng kiểm trùng), giá trị chọn."""
    service.get_code_type(db, type_id)
    return success({"items": service.list_type_attributes(db, type_id, with_inactive_options=True)})


@router.put("/api/item-code-types/{type_id}/attributes")
def put_code_type_attributes(type_id: int, body: CodeTypeAttributesPut, db: Session = Depends(get_db),
                             user=Depends(require("item_group", "write"))):
    """Thay bộ thuộc tính của một loại mã. Bỏ thuộc tính khỏi loại không xóa giá trị đã lưu trên mã hàng."""
    ct = service.get_code_type(db, type_id)
    service.set_type_attributes(db, type_id, body.items)
    db.commit()
    record(db, user.id, "item_code_type", type_id, "update", f"Cập nhật bộ thuộc tính của loại mã {ct.code}")
    return success({"items": service.list_type_attributes(db, type_id, with_inactive_options=True)}, "Đã lưu bộ thuộc tính")


@router.get("/api/attributes/{attribute_id}/options")
def get_attribute_options(attribute_id: int, db: Session = Depends(get_db),
                          user=Depends(require("item_group", "read"))):
    """Danh sách giá trị chọn của một thuộc tính kiểu chọn (kể cả giá trị đã ngưng dùng)."""
    if not db.query(Attribute.id).filter(Attribute.id == attribute_id).first():   # danh mục PUBLIC, chỉ dò có hay không
        raise HTTPException(404, "Không tìm thấy thuộc tính")
    rows = (db.query(AttributeOption).filter(AttributeOption.attribute_id == attribute_id)
            .order_by(AttributeOption.sort_order, AttributeOption.value).all())
    return success({"items": [{"id": o.id, "value": o.value, "short_code": o.short_code, "sort_order": o.sort_order,
                               "is_active": bool(o.is_active)} for o in rows]})


@router.put("/api/attributes/{attribute_id}/options")
def put_attribute_options(attribute_id: int, body: AttributeOptionsPut, db: Session = Depends(get_db),
                          user=Depends(require("item_group", "write"))):
    """Thay danh sách giá trị chọn. Giá trị đã có mã hàng dùng thì chỉ chuyển sang ngưng dùng, không xóa."""
    service.set_attribute_options(db, attribute_id, body.options)
    db.commit()
    record(db, user.id, "attribute", attribute_id, "update", "Cập nhật giá trị chọn")
    return get_attribute_options(attribute_id, db, user)


@router.get("/api/products/meta/suggest-code")
def suggest_product_code(code_type_id: int = Query(..., gt=0), hh_code: str = Query("", max_length=50),
                         db: Session = Depends(get_db), user=Depends(require("product", "create"))):
    """Gợi ý mã kế tiếp theo loại mã (tiền tố + số chạy, hoặc tiền tố + 4 số cuối mã HH). Chỉ gợi ý, không giữ chỗ."""
    ct = service.get_code_type(db, code_type_id)
    return success({"code": service.suggest_code(db, ct, hh_code), "code_rule": int(ct.code_rule), "prefix": ct.code})


@router.post("/api/products/meta/check-duplicate")
def check_product_duplicate(body: DuplicateCheckIn, db: Session = Depends(get_db),
                            user=Depends(require("product", "read"))):
    """Tìm mã cùng loại có đủ mọi thuộc tính định danh trùng bộ giá trị gửi lên (khi khai mã mới, trước khi lưu)."""
    service.get_code_type(db, body.code_type_id)
    codes = service.check_duplicate(db, body.code_type_id, body.values, body.exclude_product_id)
    return success({"duplicates": codes})


def _get_product(db: Session, pid: int):
    from app.modules.product.service import get_product
    return get_product(db, pid)


@router.get("/api/products/{pid}/attributes")
def get_product_attributes(pid: int, db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Ô thuộc tính theo loại mã của một mã hàng, kèm giá trị đã lưu."""
    return success(service.get_product_attributes(db, _get_product(db, pid)))


@router.get("/api/products/{pid}/attributes/addable")
def get_addable_product_attributes(pid: int, db: Session = Depends(get_db), user=Depends(require("product", "write"))):
    """Thuộc tính trong từ điển còn thêm được vào trang của mã này (đang dùng, chưa thuộc loại mã, mã chưa có giá trị)."""
    return success({"items": service.list_addable_attributes(db, _get_product(db, pid))})


@router.put("/api/products/{pid}/attributes")
def put_product_attributes(pid: int, body: ProductAttributesPut, db: Session = Depends(get_db),
                           user=Depends(require("product", "write"))):
    """Ghi giá trị thuộc tính của một mã hàng, gồm cả thuộc tính riêng thêm ngay trên trang (giá trị rỗng = gỡ).

    422 nếu thiếu ô bắt buộc / sai kiểu / thuộc tính đã ngưng dùng; 409 nếu trùng bộ định danh với mã khác cùng loại.
    """
    product = _get_product(db, pid)
    changed = service.set_product_attributes(db, product, body.values, allow_extra=True)
    db.commit()
    if changed:
        record(db, user.id, "product", pid, "update", "Cập nhật thuộc tính: " + ", ".join(changed[:20]),
               doc_code=product.code)
    return success(service.get_product_attributes(db, product), "Đã lưu thuộc tính")


# ---------------------------------------------------------------- mã NCC gia công (DEGO ↔ NCC)

def _before_create_map(db: Session, data: SupplierItemMapCreate) -> None:
    service.check_map_references(db, data.supplier_code, data.product_code)


def _before_update_map(db: Session, obj: SupplierItemMap, values: dict) -> None:
    service.check_map_references(db, values.get("supplier_code"), values.get("product_code"))
    service.reset_if_key_changed(obj, values)


supplier_item_map_router = make_crud_router(
    "/api/supplier-item-maps", "supplier_item_map", SupplierItemMap,
    SupplierItemMapCreate, SupplierItemMapUpdate, SupplierItemMapOut,
    ["supplier_code", "supplier_item_code", "supplier_item_name", "product_code", "item_kind", "status"],
    unique_field=None, code_prefix=None, csv_import=False,
    conflict_message="Cặp mã NCC ↔ mã DEGO này đã được khai cho nhà cung cấp đó", conflict_status=409,
    before_create=_before_create_map, before_update=_before_update_map, enrich_out=service.enrich_maps)

map_action_router = APIRouter(tags=["item_master"])


def _change_status(body: SupplierItemMapIdsIn, db: Session, user, confirm: bool):
    """Đổi trạng thái, ghi nhật ký thao tác và sổ vết quyết định trong CÙNG một giao dịch (rollback thì không còn vết ma)."""
    rows = service.set_map_status(db, body.ids, confirm, user.id)
    action = DecisionAction.CONFIRM if confirm else DecisionAction.UNCONFIRM
    for r in rows:
        pair = f"mã NCC {r.supplier_item_code} ↔ {r.product_code}"
        log = record(db, user.id, "supplier_item_map", r.id, "approve" if confirm else "update",
                     f"{'Chốt' if confirm else 'Bỏ chốt'} {pair}", doc_code=r.supplier_item_code, commit=False)
        record_decision(db, user.id, "supplier_item_map", r.id, action, doc_code=r.supplier_item_code,
                        evidence=service.build_map_decision_evidence(db, r), reason=body.reason, audit_log_id=log.id)
    db.commit()
    verb = "Đã chốt" if confirm else "Đã bỏ chốt"
    return success({"changed": len(rows), "ids": [r.id for r in rows]}, f"{verb} {len(rows)} cặp mã")


@map_action_router.post("/api/supplier-item-maps/confirm")
def confirm_supplier_item_maps(body: SupplierItemMapIdsIn, db: Session = Depends(get_db),
                               user=Depends(require("supplier_item_map", "approve"))):
    """Chốt các cặp mã DEGO ↔ mã NCC (QLDL). Chỉ cặp đã chốt dùng để tự đổi mã khi nạp tồn / công nợ NCC gửi.

    Quyền `supplier_item_map.approve`. 400 nếu có cặp ngưng dùng, mã DEGO không có trong danh mục, hoặc người gọi đã tạo / sửa
    cặp đó (người nhập không tự chốt); cặp đã chốt bỏ qua.
    """
    return _change_status(body, db, user, True)


@map_action_router.post("/api/supplier-item-maps/unconfirm")
def unconfirm_supplier_item_maps(body: SupplierItemMapIdsIn, db: Session = Depends(get_db),
                                 user=Depends(require("supplier_item_map", "approve"))):
    """Bỏ chốt các cặp mã (về Chưa chốt). Quyền `supplier_item_map.approve`; cặp chưa chốt bỏ qua."""
    return _change_status(body, db, user, False)


@map_action_router.get("/api/supplier-item-maps/{map_id}/decisions")
def list_supplier_item_map_decisions(map_id: int, db: Session = Depends(get_db),
                                     user=Depends(require("supplier_item_map", "read"))):
    """Sổ vết quyết định của một cặp mã NCC gia công: ai chốt / bỏ chốt, vai trò lúc đó, lúc nào, căn cứ, lý do, tệp.

    Quyền `supplier_item_map.read` + phạm vi của chính cặp mã (đi qua `get_scoped`); 404 khi không có hoặc ngoài phạm vi.
    Sổ chỉ thêm, không có đường sửa / xóa.
    """
    if get_scoped(db, SupplierItemMap, "supplier_item_map", map_id, user, get_perm_profile(db, user)) is None:
        raise HTTPException(404, "Không tìm thấy cặp mã")
    return success(list_decisions(db, "supplier_item_map", map_id))

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require
from app.core.base_controller import apply_filters, apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from . import service
from .model import Supplier
from .schema import SupplierCreate, SupplierOut, SupplierUpdate

router = APIRouter(prefix="/api/suppliers", tags=["supplier"])


@router.get("")
def list_suppliers(
    request: Request,
    pg: dict = Depends(pagination),
    db: Session = Depends(get_db),
    user=Depends(require("supplier", "read")),
):
    """Danh sách nhà cung cấp, có lọc, sắp xếp và phân trang."""
    def compute():
        query = apply_filters(db.query(Supplier), Supplier, request, service.FILTERABLE)
        query = apply_sort_from_request(query, Supplier, request)
        total, items = service.list_suppliers(db, query, pg)
        return {"total": total, "items": [SupplierOut.model_validate(i).model_dump() for i in items]}

    # duoc-CR-823: đệm đọc có phiên bản (ô chọn nhà cung cấp); `supplier` khai PUBLIC nên dùng chung được.
    from app.core.catalog_read_cache import cached_list
    return success(cached_list(db, "supplier", "supplier", request, compute, tuple(service.FILTERABLE)))


@router.get("/{sid}")
def get_supplier(sid: int, db: Session = Depends(get_db), user=Depends(require("supplier", "read"))):
    """Xem một nhà cung cấp theo id; `license_count` là số giấy phép nơi gia công (kể cả giấy đã thay) để màn biết hiện tab Giấy phép."""
    out = SupplierOut.model_validate(service.get_supplier(db, sid)).model_dump()
    return success({**out, "license_count": service.count_licenses(db, sid)})


@router.post("")
def create_supplier(
    data: SupplierCreate, db: Session = Depends(get_db),
    user=Depends(require("supplier", "create")),
):
    """Thêm nhà cung cấp."""
    obj = service.create_supplier(db, data, user.id)
    return success(SupplierOut.model_validate(obj).model_dump(), "Đã tạo NCC", 201)


@router.patch("/{sid}")
def update_supplier(
    sid: int, data: SupplierUpdate, db: Session = Depends(get_db),
    user=Depends(require("supplier", "write")),
):
    """Sửa nhà cung cấp; chỉ ghi các ô gửi lên."""
    obj = service.update_supplier(db, sid, data, user.id)
    return success(SupplierOut.model_validate(obj).model_dump(), "Đã cập nhật")


@router.delete("/{sid}")
def delete_supplier(
    sid: int, db: Session = Depends(get_db), user=Depends(require("supplier", "delete"))
):
    # ai-CR-169: lấy một dòng phải qua phạm vi (`get_scoped`), như mọi controller khác.
    """Xóa một nhà cung cấp trong phạm vi được xóa."""
    obj = get_scoped(db, Supplier, "supplier", sid, user, get_perm_profile(db, user), "delete")
    if not obj:
        raise HTTPException(404, "Không tìm thấy nhà cung cấp")
    service.delete_supplier(db, obj.id, user.id)
    return success(None, "Đã xóa")


@router.delete("")
def bulk_delete_suppliers(ids: str, db: Session = Depends(get_db), user=Depends(require("supplier", "delete"))):
    """Xóa nhiều nhà cung cấp theo danh sách id (tham số `ids` cách nhau dấu phẩy)."""
    id_list = [int(i.strip()) for i in ids.split(",") if i.strip().isdigit()]
    if not id_list:
        raise HTTPException(400, "Không có ID hợp lệ")
    # ai-CR-169: lọc phạm vi TRƯỚC, rồi kiểm từng NCC còn chứng từ tham chiếu không —
    # có một NCC đang dùng là từ chối cả lô, không xóa dòng nào.
    rows = apply_scope(db.query(Supplier).filter(Supplier.id.in_(id_list)),
                       Supplier, "supplier", user, get_perm_profile(db, user), "delete").all()
    if not rows:
        raise HTTPException(403, "Ngoài phạm vi được phép xóa")
    for obj in rows:
        service.ensure_deletable(db, obj)
    deleted_ids = [obj.id for obj in rows]
    for obj in rows:
        db.delete(obj)
    db.commit()
    for oid in deleted_ids:
        record(db, user.id, "supplier", oid, "delete")
    return success(None, f"Đã xóa {len(deleted_ids)} bản ghi")


@router.get("/export/csv")
def export_suppliers_csv(
    ids: str | None = None,
    request: Request = None,
    db: Session = Depends(get_db),
    user=Depends(require("supplier", "export")),
):
    """Xuất nhà cung cấp ra tệp CSV theo bộ lọc hoặc theo các id đã chọn."""
    from app.core.csv_utils import export_csv_response

    query = apply_filters(db.query(Supplier), Supplier, request, service.FILTERABLE)
    # duoc-CR-660: xuất file phải cùng phạm vi với danh sách (hôm nay khai PUBLIC; sau này đổi phạm vi là tự theo)
    query = apply_scope(query, Supplier, "supplier", user, get_perm_profile(db, user), "export")
    if ids:
        id_list = [int(i.strip()) for i in ids.split(",") if i.strip().isdigit()]
        if id_list:
            query = query.filter(Supplier.id.in_(id_list))
    items = query.order_by(Supplier.id.desc()).all()

    headers_map = {
        "id": "ID",
        "code": "Mã",
        "name": "Tên pháp lý",
        "tax_code": "MST",
        "address": "Địa chỉ",
        "supplier_type": "Loại (goods/transport)",
        "payment_terms": "Thanh toán",
        "vat": "VAT",
        "bank_account_name": "Tên TK thụ hưởng",
        "bank_account": "Số TK thụ hưởng",
        "bank_name": "Ngân hàng/Chi nhánh",
    }
    return export_csv_response(items, headers_map, "suppliers")


@router.post("/import/csv")
def import_suppliers_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user=Depends(require("supplier", "import")),
):
    """Nhập nhà cung cấp hàng loạt từ tệp CSV; mã trống thì hệ tự sinh."""
    import csv
    from io import StringIO
    from app.core.csv_utils import unescape_row
    from fastapi import HTTPException
    from app.core.utils import generate_code
    from .model import Supplier
    
    content = file.file.read().decode("utf-8")
    reader = csv.DictReader(StringIO(content))
    if not reader.fieldnames:
        raise HTTPException(400, "File CSV trống")
        
    created, updated, deleted = 0, 0, 0
    for row in map(unescape_row, reader):   # bao-CR-726: gỡ dấu ' chống công thức của tệp xuất
        action = row.get("Hành động", "").strip().lower()
        is_active = action not in ["xóa", "delete", "ngừng"]
        
        db_id = row.get("ID", "").strip()
        code = row.get("Mã", "").strip()
        name = row.get("Tên pháp lý", "").strip()
        tax_code = row.get("MST", "").strip()
        address = row.get("Địa chỉ", "").strip()
        stype = row.get("Loại (goods/transport)", "").strip() or "goods"
        terms = row.get("Thanh toán", "").strip()
        vat_str = row.get("VAT", "").strip()
        bank_account_name = row.get("Tên TK thụ hưởng", "").strip()
        bank_account = row.get("Số TK thụ hưởng", "").strip()
        bank_name = row.get("Ngân hàng/Chi nhánh", "").strip()
        
        if not db_id and not code and not name:
            continue
            
        existing = None
        if db_id and db_id.isdigit():
            existing = db.query(Supplier).filter(Supplier.id == int(db_id)).first()
        if not existing and code:
            existing = db.query(Supplier).filter(Supplier.code == code).first()
        
        try:
            vat = float(vat_str) if vat_str else 0.08
        except ValueError:
            vat = 0.08
        # Cột VAT trong file là TỈ LỆ (0.08 = 8%). Người dùng hay gõ nhầm theo % (8) — số đó
        # nghĩa là 800%, lọt vào là mọi ĐMH prefill từ NCC này sai tiền. Import đi thẳng vào
        # model nên không có schema chặn giúp (CR-058).
        if vat < 0 or vat >= 1:
            raise HTTPException(400, f"VAT của NCC phải là tỉ lệ từ 0 đến dưới 1 (0.08 = 8%), nhận được: {vat_str}")

        if existing:
            if action in ["xóa", "delete"]:
                # ai-CR-169: nhập file cũng không được xóa NCC còn chứng từ — hạ xuống
                # "ngưng dùng" (đếm vào cột ẩn), không chặn cả file vì một dòng.
                if service.count_references(db, existing.code):
                    existing.is_active = False
                    existing.updated_by = user.id
                else:
                    db.delete(existing)
                deleted += 1
            else:
                existing.name = name
                existing.tax_code = tax_code
                existing.address = address
                existing.supplier_type = stype
                existing.payment_terms = terms
                existing.vat = vat
                existing.is_active = is_active
                existing.updated_by = user.id
                existing.bank_account_name = bank_account_name
                existing.bank_account = bank_account
                existing.bank_name = bank_name
                if not is_active:
                    deleted += 1
                else:
                    updated += 1
        else:
            if not is_active or not name: continue
            if not code: code = generate_code(db, Supplier, "NCC")
            new_sup = Supplier(
                code=code, name=name, tax_code=tax_code, address=address,
                supplier_type=stype, payment_terms=terms,
                vat=vat, is_active=is_active, created_by=user.id, updated_by=user.id,
                bank_account_name=bank_account_name, bank_account=bank_account, bank_name=bank_name,
            )
            db.add(new_sup)
            created += 1

    db.commit()
    return success(None, f"Nhập file thành công. Thêm mới {created}, cập nhật {updated}, ẩn {deleted}.")

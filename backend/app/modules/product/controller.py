from fastapi import APIRouter, Depends, HTTPException, Request, Query, UploadFile, File
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require
from app.core.base_controller import apply_filters, apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from app.core.product_codes import STATUS_CODE_ACTIVE, SYSTEM_STATUS_CODES, ProductStatusChangeSource, ProductStatusChangeState
from app.core.crud import make_crud_router

from . import code_service, service, status_service
from .model import Product, ProductGroup, ProductGroupLink, ProductStatus, ProductStatusChange
from .schema import (ProductCreate, ProductGroupCreate, ProductGroupOut, ProductGroupUpdate, ProductOut, ProductStatusCreate,
                     ProductStatusOut, ProductStatusUpdate, ProductUpdate, StatusChangeIn, StatusDecisionIn)
from .status_service import set_initial_status, sync_active_flag

router = APIRouter(prefix="/api/products", tags=["product"])
#  Duyệt / yêu cầu chỉnh sửa / hủy bỏ một yêu cầu đổi trạng thái — đi theo id của yêu cầu, không theo id mã hàng.
status_change_router = APIRouter(prefix="/api/product-status-changes", tags=["product"])


@router.get("")
def list_products(
    request: Request,
    search: str = Query("", description="Tìm theo Mã hoặc Tên (LIKE)"),
    item_kind: int = Query(0, ge=0, le=99, description="Lọc theo nhóm mã hàng (ItemKind) của loại mã; 0 = không lọc"),
    group_id: int = Query(0, ge=0, description="Lọc mã thuộc Nhóm VTHH này; 0 = không lọc"),
    pending_status: bool = Query(False, description="Chỉ mã đang có yêu cầu đổi trạng thái chờ duyệt"),
    pg: dict = Depends(pagination),
    db: Session = Depends(get_db),
    user=Depends(require("product", "read")),
):
    """Danh sách sản phẩm / vật tư, lọc theo cột, nhóm mã hàng, Nhóm VTHH, yêu cầu chờ duyệt; tìm theo mã hoặc tên.

    Mỗi dòng kèm ảnh đại diện, loại mã, tên trạng thái, Nhóm VTHH, đơn giá mua cố định và yêu cầu đổi trạng thái đang chờ.
    """
    query = _build_filtered_query(db, request, search, item_kind, group_id, pending_status)
    query = apply_sort_from_request(query, Product, request)
    total, items = service.list_products(db, query, pg)
    rows = [ProductOut.model_validate(i).model_dump() for i in items]
    # Gắn thumbnail_url = ảnh sort_order nhỏ nhất mỗi SP (batch 1 query/trang, không N+1)
    from app.modules.attachment.model import FileLink, StoredFile
    ids = [r["id"] for r in rows]
    thumb: dict[int, str] = {}
    if ids:
        q = (db.query(FileLink.entity_id, StoredFile.url)
             .join(StoredFile, StoredFile.id == FileLink.file_id)
             .filter(FileLink.entity == "product", FileLink.entity_id.in_(ids))
             .order_by(FileLink.entity_id, FileLink.sort_order.asc(), FileLink.id.desc()))
        for eid, url in q:
            thumb.setdefault(eid, url)   # dòng đầu mỗi SP = ảnh sort_order nhỏ nhất
    for r in rows:
        r["thumbnail_url"] = thumb.get(r["id"], "")
    from app.modules.item_master.service import attach_code_types
    return success({"total": total, "items": service.enrich_products(db, attach_code_types(db, rows))})


def _build_filtered_query(db: Session, request: Request, search: str, item_kind: int, group_id: int,
                          pending_status: bool):
    """Bộ lọc của màn Sản phẩm & Vật tư — danh sách và Xuất Excel dùng chung để file khớp đúng bảng đang lọc."""
    query = apply_filters(db.query(Product), Product, request, service.FILTERABLE)
    if item_kind:
        from app.modules.item_master.model import ItemCodeType
        query = query.filter(Product.code_type_id.in_(
            db.query(ItemCodeType.id).filter(ItemCodeType.item_kind == item_kind)))
    if group_id:
        query = query.filter(Product.id.in_(
            db.query(ProductGroupLink.product_id).filter(ProductGroupLink.group_id == group_id)))
    if pending_status:
        query = query.filter(Product.id.in_(
            db.query(ProductStatusChange.product_id).filter(
                ProductStatusChange.state == ProductStatusChangeState.PENDING)))
    if search.strip():
        from sqlalchemy import or_
        kw = f"%{search.strip()}%"
        query = query.filter(or_(Product.code.like(kw), Product.name.like(kw),
                                 Product.hh_code.like(kw), Product.hh_name.like(kw)))
    return query


#  Danh mục chỉ có vài chục cột chữ ngắn nên cho xuất trọn (~7.000 mã) — trần chung 5.000 của chứng từ là quá chật.
PRODUCT_EXPORT_MAX_ROWS = 20000


@router.get("/export/xlsx")
def export_products_xlsx(
    request: Request,
    search: str = Query("", description="Tìm theo Mã hoặc Tên (LIKE)"),
    item_kind: int = Query(0, ge=0, le=99),
    group_id: int = Query(0, ge=0),
    pending_status: bool = Query(False),
    ids: str | None = Query(None, max_length=20000, description="Chỉ xuất các id này (phân cách dấu phẩy)"),
    db: Session = Depends(get_db),
    user=Depends(require("product", "export")),
):
    """Xuất Excel danh sách sản phẩm / vật tư theo đúng bộ lọc, ô tìm và thứ tự đang áp trên màn danh sách.

    Quyền `product.export`, áp phạm vi dữ liệu của hành động xuất. Quá 20.000 dòng thì 400, bắt lọc bớt.
    """
    from fastapi import HTTPException as _HTTPException

    from app.core.export_xlsx import Col, parse_ids, xlsx_response
    from app.modules.item_master.service import attach_code_types

    query = _build_filtered_query(db, request, search, item_kind, group_id, pending_status)
    query = apply_scope(query, Product, "product", user, get_perm_profile(db, user), "export")
    id_list = parse_ids(ids)
    if id_list:
        query = query.filter(Product.id.in_(id_list))
    total = query.count()
    if total > PRODUCT_EXPORT_MAX_ROWS:
        raise _HTTPException(400, f"Kết quả {total:,} dòng, vượt mức {PRODUCT_EXPORT_MAX_ROWS:,} dòng cho một lần xuất — "
                                  "hãy lọc bớt")
    items = apply_sort_from_request(query, Product, request).all()
    rows = service.enrich_products(db, attach_code_types(db, [ProductOut.model_validate(i).model_dump() for i in items]))
    for r in rows:
        r["group_names"] = ", ".join(g["name"] for g in r.get("groups") or [])
        r["code_type_label"] = " · ".join(x for x in (r.get("code_type_code"), r.get("code_type_name")) if x)
    columns = [
        Col("code", "Mã sản phẩm", width=16), Col("name", "Tên sản phẩm", width=48),
        Col("legal_name", "Tên pháp lý", width=24), Col("code_type_label", "Loại mã", width=24),
        Col("group_names", "Nhóm VTHH", width=20), Col("item_group", "Phân loại", width=18),
        Col("unit", "ĐVT", width=10), Col("production_unit", "ĐVT sản xuất", width=12),
        Col("hh_code", "Mã HH", width=12), Col("hh_name", "Tên SP (HH)", width=40),
        Col("invoice_name", "Tên trên hóa đơn", width=32), Col("specs", "Thông số kỹ thuật", width=32),
        Col("fixed_purchase_price", "Đơn giá mua cố định", "price", 16),
        Col("min_stock", "Tồn tối thiểu", "decimal", 12), Col("max_stock", "Tồn tối đa", "decimal", 12),
        Col("loss_rate", "Tỷ lệ hao hụt (%)", "decimal", 12), Col("vat_rate", "Thuế suất GTGT (%)", "decimal", 12),
        Col("status_name", "Trạng thái", width=18), Col("updated_at", "Ngày cập nhật", "datetime", 18),
    ]
    return xlsx_response("san-pham-vat-tu", columns, rows, "San pham")


def _out(db: Session, obj: Product, user=None) -> dict:
    """Một mã hàng kèm loại mã, nhóm, giá cố định, trạng thái. Có `user` thì kèm `code_edit` (người này sửa được mã không)."""
    from app.modules.item_master.service import attach_code_types
    row = service.enrich_products(db, attach_code_types(db, [ProductOut.model_validate(obj).model_dump()]))[0]
    if user is not None:
        row["code_edit"] = code_service.get_code_edit_state(db, obj, user.id)
        #  Quản trị hệ thống chạy trọn luồng duyệt, kể cả phiếu của chính mình (người chủ chốt 08/12/2026, để kiểm thử).
        row["can_decide_own"] = status_service.can_decide_own(db, user.id)
    return row


@router.get("/meta/code-available")
def check_code_available(code: str = Query(..., min_length=1, max_length=50),
                         exclude_id: int = Query(0, ge=0, description="Mã hàng đang sửa, không tính là trùng"),
                         db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Kiểm mã sản phẩm còn trống không (so không phân biệt hoa thường) — ô Mã sản phẩm gọi khi rời ô, trước khi lưu."""
    return success({"code": code.strip(), "available": not code_service.is_code_taken(db, code, exclude_id)})


@router.get("/{pid}")
def get_product(pid: int, db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Chi tiết một sản phẩm / vật tư, kèm loại mã và `code_edit` (chỉ Quản trị hệ thống sửa được mã; kèm nơi mã đang dùng)."""
    return success(_out(db, service.get_product(db, pid), user))


@router.post("")
def create_product(
    data: ProductCreate, db: Session = Depends(get_db), user=Depends(require("product", "create"))
):
    """Tạo sản phẩm / vật tư. Có loại mã thì mã phải đúng tiền tố và mẫu số của loại (400 nếu sai)."""
    obj = service.create_product(db, data, user.id)
    return success(_out(db, obj), "Đã tạo sản phẩm", 201)


def _scoped_product(db: Session, pid: int, user, action: str) -> Product:
    obj = get_scoped(db, Product, "product", pid, user, get_perm_profile(db, user), action)
    if not obj:
        raise HTTPException(404, "Không tìm thấy sản phẩm")
    return obj


@router.get("/{pid}/status-changes")
def list_status_changes(pid: int, db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Lịch sử đổi trạng thái của một mã: từ, sang, lý do, người gửi, người duyệt, kết quả; mới nhất trước."""
    obj = _scoped_product(db, pid, user, "read")
    return success(status_service.list_changes(db, obj.id))


@router.post("/{pid}/status-changes")
def request_status_change(pid: int, data: StatusChangeIn, db: Session = Depends(get_db),
                          user=Depends(require("product", "write"))):
    """Gửi đổi trạng thái kèm lý do.

    Trạng thái đích có cờ cần duyệt thì tạo yêu cầu chờ duyệt (mã giữ trạng thái cũ); không thì đổi ngay. Người gửi có yêu cầu
    bị trả về (Yêu cầu chỉnh sửa) gửi lại cũng qua đường này. 409 khi mã đang có yêu cầu mở của người khác hoặc đang chờ
    duyệt; 400 khi trùng trạng thái hiện tại hoặc thiếu lý do.
    """
    obj = _scoped_product(db, pid, user, "write")
    change = status_service.request_change(db, obj, data.to_status_id, data.reason, user.id)
    pending = change.state == ProductStatusChangeState.PENDING
    return success(status_service.serialize_changes(db, [change])[0],
                   "Đã gửi duyệt đổi trạng thái" if pending else "Đã đổi trạng thái")


@router.patch("/{pid}")
def update_product(
    pid: int, data: ProductUpdate, db: Session = Depends(get_db),
    user=Depends(require("product", "write")),
):
    """Sửa sản phẩm / vật tư (không đổi trạng thái).

    Đổi mã: chỉ Quản trị hệ thống (403); mã mới không trùng mã khác và không còn dữ liệu sót (400). Mọi bảng nối về mã cũ
    (chứng từ, tồn kho, giá...) đổi theo trong cùng giao dịch.
    Gắn loại mã cho mã cũ thì mã phải mang đúng tiền tố của loại. `group_ids` thay cả bộ Nhóm VTHH; `fixed_purchase_price`
    khác giá hiện hành thì ghi thêm một dòng giá. Trạng thái đổi qua `POST /api/products/{pid}/status-changes`.
    """
    obj = service.update_product(db, pid, data, user.id)
    return success(_out(db, obj, user), "Đã cập nhật")


@router.delete("/{pid}")
def delete_product(
    pid: int, db: Session = Depends(get_db), user=Depends(require("product", "delete"))
):
    # ai-CR-169: lấy một dòng phải qua phạm vi (`get_scoped`), như mọi controller khác.
    obj = get_scoped(db, Product, "product", pid, user, get_perm_profile(db, user), "delete")
    if not obj:
        raise HTTPException(404, "Không tìm thấy sản phẩm")
    service.delete_product(db, obj.id, user.id)
    return success(None, "Đã xóa")


@router.delete("")
def bulk_delete_products(ids: str, db: Session = Depends(get_db), user=Depends(require("product", "delete"))):
    id_list = [int(i.strip()) for i in ids.split(",") if i.strip().isdigit()]
    if not id_list:
        raise HTTPException(400, "Không có ID hợp lệ")
    # ai-CR-169: lọc phạm vi TRƯỚC, rồi kiểm từng sản phẩm còn chứng từ tham chiếu không —
    # có một mã đang dùng là từ chối cả lô, không xóa dòng nào.
    rows = apply_scope(db.query(Product).filter(Product.id.in_(id_list)),
                       Product, "product", user, get_perm_profile(db, user), "delete").all()
    if not rows:
        raise HTTPException(403, "Ngoài phạm vi được phép xóa")
    for obj in rows:
        service.ensure_deletable(db, obj)
    deleted_ids = [obj.id for obj in rows]
    for obj in rows:
        service.delete_side_rows(db, obj)
        db.delete(obj)
    db.commit()
    for oid in deleted_ids:
        record(db, user.id, "product", oid, "delete")
    return success(None, f"Đã xóa {len(deleted_ids)} bản ghi")

@router.get("/export/csv")
def export_products_csv(
    ids: str | None = Query(None),
    request: Request = None,
    db: Session = Depends(get_db),
    user=Depends(require("product", "export")),
):
    from app.core.csv_utils import export_csv_response
    from .model import Product
    
    query = apply_filters(db.query(Product), Product, request, service.FILTERABLE)
    # duoc-CR-660: xuất file phải cùng phạm vi với danh sách (hôm nay khai PUBLIC; sau này đổi phạm vi là tự theo)
    query = apply_scope(query, Product, "product", user, get_perm_profile(db, user), "export")
    if ids:
        id_list = [int(i.strip()) for i in ids.split(",") if i.strip().isdigit()]
        if id_list:
            query = query.filter(Product.id.in_(id_list))
            
    items = query.order_by(Product.id.desc()).all()
    headers_map = {
        "id": "ID",
        "item_group": "Phân Loại",
        "code": "Mã VTBB/NL",
        "name": "Tên VTBB/NL",
        "invoice_name": "Tên Trên Hóa Đơn VTBB/NL",
        "legal_name": "Tên pháp lý",
        "unit": "ĐVT",
        "hh_code": "Mã HH",
        "hh_name": "Tên Sản phẩm (HH)",
        "specs": "Thông số kỹ thuật",
    }
    return export_csv_response(items, headers_map, "products")

@router.post("/import/csv")
def import_products_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user=Depends(require("product", "import")),
):
    import csv
    from io import StringIO
    from app.core.csv_utils import unescape_row
    from fastapi import HTTPException
    from .model import Product

    content = file.file.read().decode("utf-8-sig")   # bỏ BOM nếu có
    lines = content.splitlines()
    # Bỏ qua dòng tiêu đề/ghi chú phía trên của sheet — tìm đúng DÒNG HEADER
    hdr_idx = 0
    for i, ln in enumerate(lines):
        low = ln.lower()
        if ("mã vtbb" in low) or ("mã hh" in low) or ("phân loại" in low) or ln.strip().startswith("Mã") or (",Mã," in ln):
            hdr_idx = i
            break
    reader = csv.DictReader(StringIO("\n".join(lines[hdr_idx:])))
    if not reader.fieldnames:
        raise HTTPException(400, "File CSV trống hoặc không tìm thấy dòng tiêu đề")

    def clean(v):
        s = (v or "").strip()
        return "" if s.upper() in ("#N/A", "N/A", "NA", "-", "NULL") else s

    # Chuẩn hóa Phân loại: bỏ ngoặc vuông + gộp hoa/thường về 1 nhóm chuẩn
    import re
    _GROUP_CANON = {
        "thùng": "Thùng", "hộp": "Hộp", "chai": "Chai", "nắp": "Nắp", "túi": "Túi",
        "xô": "Xô", "can": "Can", "bao": "Bao", "cóc": "Cóc", "lon": "Lon",
        "seal": "Seal", "băng keo": "Băng keo", "tem": "Tem", "nhãn": "Nhãn",
        "nhãn thùng": "Nhãn thùng", "nhãn phụ": "Nhãn phụ",
        "nl": "NL", "nguyên liệu": "NL", "vt": "VT", "ndt": "NDT", "icare": "ICARE",
    }

    def norm_group(v):
        s = clean(v)
        if s.startswith("[") and s.endswith("]"):
            s = s[1:-1].strip()           # bỏ ngoặc vuông [Nhãn] -> Nhãn
        s = re.sub(r"\s+", " ", s).strip()
        return _GROUP_CANON.get(s.lower(), s)  # gộp biến thể hoa/thường; acronym (NL, VT...) giữ nguyên

    def pick(row, *keys):
        for k in keys:                       # khớp header chính xác trước
            if k in row and clean(row[k]):
                return clean(row[k])
        return ""

    def pick_has(row, *frags):
        for k, v in row.items():             # fallback: header CHỨA các từ khóa
            kl = (k or "").lower()
            if all(f in kl for f in frags) and clean(v):
                return clean(v)
        return ""

    # Nạp sẵn toàn bộ mã hiện có -> tránh query từng dòng (nhanh) + gộp mã trùng trong file
    by_code = {p.code: p for p in db.query(Product).all()}
    by_id = {p.id: p for p in by_code.values()}

    created = updated = deleted = skipped = 0
    seen = set()                              # mã đã xử lý trong lần chạy này (chống đếm trùng)
    for raw in map(unescape_row, reader):   # bao-CR-726: gỡ dấu ' chống công thức của tệp xuất
        row = {(k or "").strip(): v for k, v in raw.items()}
        action = clean(row.get("Hành động", "")).lower()
        is_active = action not in ["xóa", "delete", "ngừng", "ẩn"]

        db_id = pick(row, "ID")
        code = pick(row, "Mã VTBB/NL", "Mã VTBB", "Mã") or pick_has(row, "mã", "vtbb")
        name = pick(row, "Tên VTBB/NL", "Tên") or pick_has(row, "tên", "vtbb")
        invoice_name = pick(row, "Tên Trên Hóa Đơn VTBB/NL", "Tên trên HĐ") or pick_has(row, "hóa đơn")
        legal_name = pick(row, "Tên pháp lý") or pick_has(row, "pháp lý")
        item_group = norm_group(pick(row, "Phân Loại", "Phân loại"))
        unit = pick(row, "ĐVT", "Đơn vị tính")
        hh_code = pick(row, "Mã HH") or pick_has(row, "mã", "hh")
        hh_name = pick(row, "Tên Sản phẩm (HH)", "Tên Sản phẩm HH", "Tên HH") or pick_has(row, "sản phẩm", "hh")
        specs = pick(row, "Thông số kỹ thuật", "TSKT") or pick_has(row, "thông số")

        if not db_id and not code:
            continue                          # dòng rỗng
        if code.upper().startswith("TEST") or name.lower() in ("kiểm tra hệ thống", "kiem tra he thong"):
            skipped += 1
            continue                          # dòng test

        dup_in_file = code in seen            # dòng trùng mã trong cùng file -> không đếm lại
        if code:
            seen.add(code)

        existing = None
        if db_id and db_id.isdigit():
            existing = by_id.get(int(db_id))
        if not existing and code:
            existing = by_code.get(code)      # gồm cả bản ghi vừa tạo trong lần chạy này -> gộp dòng trùng

        if existing:
            if action in ["xóa", "delete"]:
                # ai-CR-169: nhập file cũng không được xóa sản phẩm còn chứng từ — hạ xuống
                # "ngưng dùng" (đếm vào cột ẩn), không chặn cả file vì một dòng.
                if service.count_references(db, existing.code):
                    sync_active_flag(db, existing, False, user.id, "Nạp tệp danh mục: dòng ghi xóa nhưng mã còn chứng từ",
                                     ProductStatusChangeSource.IMPORT)
                    existing.updated_by = user.id
                else:
                    db.delete(existing)
                    by_code.pop(existing.code, None)
                if not dup_in_file: deleted += 1
            else:
                # chỉ ghi đè cột có trong file (tránh xóa nhầm dữ liệu cột không sync)
                if name: existing.name = name
                if invoice_name: existing.invoice_name = invoice_name
                if legal_name: existing.legal_name = legal_name
                if item_group: existing.item_group = item_group
                if unit: existing.unit = unit
                if hh_code: existing.hh_code = hh_code
                if hh_name: existing.hh_name = hh_name
                if specs: existing.specs = specs
                sync_active_flag(db, existing, is_active, user.id, "Nạp tệp danh mục", ProductStatusChangeSource.IMPORT)
                existing.updated_by = user.id
                if dup_in_file:
                    pass                       # đã đếm ở lần xuất hiện đầu
                elif not is_active:
                    deleted += 1
                else:
                    updated += 1
        else:
            if not is_active or not name or not code:
                continue
            obj = Product(
                code=code, name=name, invoice_name=invoice_name, legal_name=legal_name,
                item_group=item_group, unit=unit, hh_code=hh_code, hh_name=hh_name,
                specs=specs, is_active=is_active, created_by=user.id, updated_by=user.id)
            db.add(obj)
            db.flush()
            set_initial_status(db, obj, user.id, ProductStatusChangeSource.IMPORT, active=is_active)
            by_code[code] = obj               # đăng ký để dòng trùng sau gộp vào đây
            created += 1

    db.commit()
    return success(None, f"Đồng bộ xong. Thêm {created}, cập nhật {updated}, ẩn/xóa {deleted}, bỏ qua {skipped} dòng test/rỗng.")


# ---------------------------------------------------------------- duyệt đổi trạng thái

def _change_product_scoped(db: Session, change_id: int, user, action: str) -> None:
    change = db.query(ProductStatusChange).filter(ProductStatusChange.id == change_id).first()
    if change is None:
        raise HTTPException(404, "Không tìm thấy yêu cầu đổi trạng thái")
    _scoped_product(db, change.product_id, user, action)


@status_change_router.post("/{change_id}/approve")
def approve_status_change(change_id: int, data: StatusDecisionIn, db: Session = Depends(get_db),
                          user=Depends(require("product", "approve"))):
    """Duyệt yêu cầu đổi trạng thái: mã chuyển sang trạng thái đích. Người gửi không tự duyệt (403); đã xử lý rồi là 409."""
    _change_product_scoped(db, change_id, user, "approve")
    change = status_service.approve_change(db, change_id, data.note, user.id)
    return success(status_service.serialize_changes(db, [change])[0], "Đã duyệt đổi trạng thái")


@status_change_router.post("/{change_id}/return")
def return_status_change(change_id: int, data: StatusDecisionIn, db: Session = Depends(get_db),
                         user=Depends(require("product", "approve"))):
    """Yêu cầu chỉnh sửa (bắt buộc ghi chú): trả về người gửi, mã giữ trạng thái cũ; người gửi sửa rồi gửi lại."""
    _change_product_scoped(db, change_id, user, "approve")
    change = status_service.return_change(db, change_id, data.note, user.id)
    return success(status_service.serialize_changes(db, [change])[0], "Đã yêu cầu chỉnh sửa")


@status_change_router.post("/{change_id}/reject")
def reject_status_change(change_id: int, data: StatusDecisionIn, db: Session = Depends(get_db),
                         user=Depends(require("product", "approve"))):
    """Hủy bỏ yêu cầu đổi trạng thái (bắt buộc ghi chú), kể cả yêu cầu đang chờ người gửi chỉnh sửa: mã giữ trạng thái cũ."""
    _change_product_scoped(db, change_id, user, "approve")
    change = status_service.reject_change(db, change_id, data.note, user.id)
    return success(status_service.serialize_changes(db, [change])[0], "Đã hủy bỏ yêu cầu")


@status_change_router.post("/{change_id}/cancel")
def cancel_status_change(change_id: int, db: Session = Depends(get_db), user=Depends(require("product", "write"))):
    """Người gửi tự hủy bỏ yêu cầu đổi trạng thái còn mở (chờ duyệt, hoặc đang được yêu cầu chỉnh sửa)."""
    _change_product_scoped(db, change_id, user, "write")
    change = status_service.cancel_change(db, change_id, user.id)
    return success(status_service.serialize_changes(db, [change])[0], "Đã hủy bỏ yêu cầu")


# ---------------------------------------------------------------- danh mục trạng thái + Nhóm VTHH
#  Gác bằng khóa `item_group` như Loại mã / Thuộc tính mã hàng (cụm Cấu hình mã hàng, danh mục dùng chung, phạm vi PUBLIC).

def _count_by(db: Session, column, ids: list[int]) -> dict[int, int]:
    from sqlalchemy import func
    if not ids:
        return {}
    return dict(db.query(column, func.count()).filter(column.in_(ids)).group_by(column).all())


def _enrich_statuses(db: Session, rows: list[dict]) -> None:
    counts = _count_by(db, Product.status_id, [r["id"] for r in rows])
    for r in rows:
        r["product_count"] = counts.get(r["id"], 0)
        r["is_system"] = r["code"] in SYSTEM_STATUS_CODES


def _guard_status_update(db: Session, obj: ProductStatus, values: dict) -> None:
    if obj.code == STATUS_CODE_ACTIVE and (values.get("allow_use") is False or values.get("is_active") is False):
        raise HTTPException(400, "Trạng thái Đang hoạt động là trạng thái mặc định của mã mới, không tắt được")


def _resync_active_flag(db: Session, obj: ProductStatus, before: dict, user) -> None:
    """Đổi cờ "còn dùng trên chứng từ" của một trạng thái thì mọi mã đang ở trạng thái đó đổi theo `is_active`."""
    if "allow_use" in before and bool(before["allow_use"]) != bool(obj.allow_use):
        db.query(Product).filter(Product.status_id == obj.id).update({"is_active": bool(obj.allow_use)},
                                                                     synchronize_session=False)


def _block_delete_status(db: Session, obj: ProductStatus) -> None:
    if obj.code in SYSTEM_STATUS_CODES:
        raise HTTPException(400, f"Trạng thái {obj.name} là trạng thái dựng sẵn, chỉ sửa tên hoặc cờ được, không xóa")
    used = _count_by(db, Product.status_id, [obj.id]).get(obj.id, 0)
    if used or db.query(ProductStatusChange.id).filter(
            (ProductStatusChange.to_status_id == obj.id) | (ProductStatusChange.from_status_id == obj.id)).first():
        raise HTTPException(400, f"Trạng thái {obj.name} đã có mã dùng hoặc có trong lịch sử, chỉ ngưng dùng được")


product_status_router = make_crud_router(
    "/api/product-statuses", "item_group", ProductStatus,
    ProductStatusCreate, ProductStatusUpdate, ProductStatusOut,
    ["code", "name", "allow_use", "requires_approval", "is_active"],
    unique_field="code", code_prefix=None, audit_entity="product_status", csv_import=False,
    csv_headers={"id": "ID", "code": "Mã", "name": "Trạng thái", "allow_use": "Còn dùng trên chứng từ",
                 "requires_approval": "Cần duyệt", "note": "Ghi chú"},
    enrich_out=_enrich_statuses, before_update=_guard_status_update, after_update=_resync_active_flag,
    before_delete=_block_delete_status)


def _enrich_groups(db: Session, rows: list[dict]) -> None:
    counts = _count_by(db, ProductGroupLink.group_id, [r["id"] for r in rows])
    for r in rows:
        r["product_count"] = counts.get(r["id"], 0)


def _block_delete_group(db: Session, obj: ProductGroup) -> None:
    used = _count_by(db, ProductGroupLink.group_id, [obj.id]).get(obj.id, 0)
    if used:
        raise HTTPException(400, f"Nhóm {obj.name} đang gắn {used} mã hàng, chỉ ngưng dùng được, không xóa")


product_group_router = make_crud_router(
    "/api/product-groups", "item_group", ProductGroup,
    ProductGroupCreate, ProductGroupUpdate, ProductGroupOut,
    ["code", "name", "is_active"],
    unique_field="code", code_prefix=None, audit_entity="product_group",
    csv_headers={"id": "ID", "code": "Mã nhóm", "name": "Nhóm VTHH", "note": "Ghi chú"},
    enrich_out=_enrich_groups, before_delete=_block_delete_group)

from fastapi import APIRouter, Depends, HTTPException, Request, Query, UploadFile, File
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require
from app.core.crud import commit_or_conflict
from app.core.base_controller import apply_filters, apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.export_xlsx import parse_ids
from app.core.item_role_limit import ensure_item_role_allowed, ensure_no_item_role_limit
from app.core.product_codes import ItemRole
from app.core.response import error, success
from app.core.scoping import apply_scope, get_scoped

from . import export_service, service
from .barcode_rules import find_scanned_product
from .code_rules import find_product_by_code, normalize_product_code, suggest_product_code
from .list_include import INCLUDE_MAX_LENGTH, apply_has_active_bom_filter, attach_includes, parse_include
from .list_filters import apply_product_list_filters
from .item_role_filter import apply_default_item_role_filter, build_search_condition, validate_item_role_params
from .model import Product
from .references import describe_references, load_reference_counts
from .schema import (ProductCodeCheckOut, ProductCodeSuggestionOut, ProductCreateRequest, ProductOut,
                     ProductScanOut, ProductUpdate)

router = APIRouter(prefix="/api/products", tags=["product"])


def _filtered_query(db: Session, request: Request):
    """Truy vấn `tab_product` đã áp lọc chữ, lọc số / nhóm và lọc điều kiện — dùng chung cho danh sách và xuất CSV."""
    query = apply_filters(db.query(Product), Product, request, service.FILTERABLE, service.OPERATOR_FILTERABLE)
    return apply_product_list_filters(query, request)


def _get_scoped_product(db: Session, user, pid: int, action: str) -> Product:
    """Một mã trong phạm vi người gọi, ngoài phạm vi là 404."""
    obj = get_scoped(db, Product, "product", pid, user, get_perm_profile(db, user), action)
    if obj is None:
        raise HTTPException(404, "Không tìm thấy sản phẩm")
    return obj


@router.get("")
def list_products(
    request: Request,
    search: str = Query("", description="Tìm theo Mã hoặc Tên (LIKE)"),
    pg: dict = Depends(pagination),
    with_total: bool = Query(True, description="false: bỏ câu đếm, `total` trả null (ô chọn mã không dùng tổng)"),
    include: str = Query("", max_length=INCLUDE_MAX_LENGTH, description="Trường tùy chọn, cách nhau dấu phẩy: `bom` (has_active_bom), `legal` (legal_display, cần legal_name.read)"),
    has_active_bom: bool | None = Query(None, description="true: chỉ mã có bản định mức hiệu lực; false: chỉ mã chưa có"),
    db: Session = Depends(get_db),
    user=Depends(require("product", "read")),
):
    """Danh sách mã sản phẩm, có lọc, tìm chữ, sắp xếp và phân trang.

    Quyền `product.read`. Lọc số chính xác (một giá trị, danh sách `1,2` hoặc tham số lặp): `brand_id`, `item_group_id`,
    `legal_name_id` (`-1` = chưa gắn), `biz_status`, `design_status`, `legal_status`, `item_role`; sai kiểu thì 422.

    Chú ý hai nhãn pháp lý (duoc-CR-829, anh Được chốt giữ cả hai nguồn 16/12/2026): `legal_status` chỉ là nhãn TAY do
    người phụ trách đặt, KHÔNG đổi theo giấy tờ; vì vậy lọc `legal_status` có thể bỏ sót mã có giấy đã hết hạn. Nhãn máy tính
    từ giấy tờ (Hết hạn, Sắp hết hạn...) lấy qua đường kiểm pháp lý của từng mã, không có bộ lọc ở danh sách này.
    `item_group` (chữ) so khớp bằng. Không gửi `item_role` thì chỉ hiện loại mã 0, 1, 2 (Thu mua).

    Trường tùy chọn (duoc-CR-824): `include=bom` thêm `has_active_bom` (mã có bản định mức hiệu lực, chỉ có / không);
    `include=legal` thêm `legal_display` + `legal_display_label` (chín giá trị tính từ giấy tờ) CHỈ khi người gọi có
    `legal_name.read`, thiếu quyền thì hai khóa là null. Tính theo lô cho cả trang. Lọc `has_active_bom=true|false` độc lập với `include`.
    """
    validate_item_role_params(request)
    include_keys = parse_include(include)
    query = apply_has_active_bom_filter(_filtered_query(db, request), has_active_bom)
    # duoc-CR-809: Thu mua chỉ thấy loại mã 0, 1, 2 trừ khi người gọi tự chọn loại mã
    query = apply_default_item_role_filter(query, request)
    query = apply_scope(query, Product, "product", user, get_perm_profile(db, user))      # duoc-CR-934: giới hạn loại hàng
    if search.strip():
        query = query.filter(build_search_condition(search))
    query = apply_sort_from_request(query, Product, request)
    total, items = service.list_products(db, query, pg, with_total)
    rows = [ProductOut.model_validate(i).model_dump() for i in items]
    attach_includes(db, user, rows, include_keys)
    # Gắn thumbnail_url = ảnh sort_order nhỏ nhất mỗi SP (batch 1 query/trang, không N+1)
    thumb = service.load_thumbnails(db, [r["id"] for r in rows])
    for r in rows:
        r["thumbnail_url"], r["thumbnail_link_id"] = thumb.get(r["id"], ("", None))
    return success({"total": total, "items": rows})


#  ⚠️ `/export` khai TRƯỚC `/{pid}`: khai sau thì FastAPI bắt `export` làm `pid` (kiểu int) và trả 422.
@router.get("/export")
def export_products_xlsx(
    request: Request,
    search: str = Query("", description="Như danh sách"),
    has_active_bom: bool | None = Query(None, description="Như danh sách"),
    ids: str = Query("", max_length=8000, description="Mã đã tick, vd 12,15; có thì chỉ xuất các mã này, bỏ qua bộ lọc"),
    db: Session = Depends(get_db),
    user=Depends(require("product", "export")),
):
    """Xuất Excel danh mục Sản phẩm theo đúng bộ lọc và thứ tự của danh sách (kể cả `item_role`, `has_active_bom`).

    Quyền `product.export`; phạm vi theo hành động `export`. Tối đa 30.000 dòng (quá thì 400, hãy thu hẹp bộ lọc). Cột *Pháp lý*
    chỉ có khi người xuất có `legal_name.read`. Không gửi `item_role` thì chỉ loại mã 0, 1, 2 như danh sách. Ghi `tab_export_log`.
    `ids` là các mã người dùng tick: chỉ xuất đúng các mã đó (đủ loại mã), vẫn qua phạm vi quyền (duoc-CR-909).
    Đang có 2 lượt xuất lớn khác chạy thì 429, chờ ít giây rồi bấm lại (duoc-CR-908).
    """
    validate_item_role_params(request)
    if ids.strip():
        id_list = parse_ids(ids)
        if not id_list:      # toàn chữ lạ: không được âm thầm xuất cả danh mục
            raise HTTPException(400, "Danh sách mã đã chọn không hợp lệ")
        query = db.query(Product).filter(Product.id.in_(id_list))
    else:
        query = apply_has_active_bom_filter(_filtered_query(db, request), has_active_bom)
        query = apply_default_item_role_filter(query, request)
    query = apply_scope(query, Product, "product", user, get_perm_profile(db, user), "export")
    if search.strip() and not ids.strip():
        query = query.filter(build_search_condition(search))
    query = apply_sort_from_request(query, Product, request)
    filters = {k: v for k, v in request.query_params.items() if k not in ("page", "page_size")}
    return export_service.export_products(db, user, query, filters)


#  bao-CR-810: hai đường hỗ trợ trang Thêm sản phẩm, khai TRÊN `/{pid}` vì cùng lý do với `/export`.
@router.get("/code-check")
def check_product_code(
    code: str = Query(..., max_length=200, description="Mã người dùng gõ; máy bỏ khoảng trắng và viết hoa trước khi so"),
    db: Session = Depends(get_db),
    user=Depends(require("product", "create")),
):
    """Kiểm một mã hàng sắp tạo: trả mã sau chuẩn hóa và mã đã có nếu trùng (kèm id, tên).

    Quyền `product.create` (chỉ trang Thêm sản phẩm gọi, khi rời ô Mã hàng). So không phân biệt hoa thường, không lọc loại
    mã, không lọc phạm vi: mã là duy nhất cả bảng. Chỉ đọc, không giữ chỗ.
    """
    normalized = normalize_product_code(code)
    existing = find_product_by_code(db, normalized)
    out = ProductCodeCheckOut(code=normalized, exists=existing is not None)
    if existing is not None:
        out.product_id, out.product_code, out.product_name = existing.id, existing.code, existing.name
    return success(out.model_dump())


@router.get("/code-suggestion")
def suggest_product_code_route(
    item_group: str = Query("", max_length=100, description="Tên phân loại hàng đang chọn"),
    item_role: int | None = Query(None, ge=0, le=5, description="Loại mã đang chọn (1 đến 5); dùng khi chưa chọn phân loại"),
    db: Session = Depends(get_db),
    user=Depends(require("product", "create")),
):
    """Gợi ý mã kế tiếp theo tiền tố trội của các mã cùng phân loại (hoặc cùng loại mã); không suy ra được thì `code` null.

    Quyền `product.create`. Tiền tố là phần chữ đứng đầu chiếm từ 60% số mã trong phạm vi (ít nhất ba mã đúng khuôn chữ rồi
    số); mã gợi ý nhảy qua mọi mã đã có. Không giữ chỗ: hai người cùng tạo thì người lưu sau bị báo trùng.
    """
    return success(ProductCodeSuggestionOut(**suggest_product_code(db, item_group, item_role)).model_dump())


@router.get("/scan")
def scan_product(
    value: str = Query(..., min_length=1, max_length=200, description="Chuỗi máy quét hoặc camera đọc được"),
    db: Session = Depends(get_db),
    user=Depends(require("product", "read")),
):
    """Tìm đúng một mã hàng theo chuỗi vừa quét: khớp mã hàng trước (tem công ty in), rồi tới mã vạch của nhà sản xuất.

    Quyền `product.read`, chỉ mã trong phạm vi người gọi. So bằng, không tìm gần đúng, mọi loại mã. Không có thì `data` là null (không
    phải lỗi: giao diện mời gắn mã vạch vào mã có sẵn hoặc tạo mã mới).
    """
    found = find_scanned_product(apply_scope(db.query(Product), Product, "product", user, get_perm_profile(db, user)), value)
    if found is None:
        return success(None)
    product, matched_by = found
    thumbnail_url, thumbnail_link_id = service.load_thumbnails(db, [product.id]).get(product.id, ("", None))
    return success(ProductScanOut(
        id=product.id, code=product.code, name=product.name, matched_by=matched_by, biz_status=product.biz_status,
        biz_status_label=product.biz_status_label, thumbnail_url=thumbnail_url, thumbnail_link_id=thumbnail_link_id,
        barcode=product.barcode or "", specs=product.specs, shelf_life_days=product.shelf_life_days).model_dump())


@router.get("/{pid}")
def get_product(pid: int, db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Một mã sản phẩm. Quyền `product.read`; mã thuộc loại hàng người gọi không được xem trả 404 như mã không có."""
    return success(ProductOut.model_validate(_get_scoped_product(db, user, pid, "read")).model_dump())


@router.post("")
def create_product(
    data: ProductCreateRequest, db: Session = Depends(get_db), user=Depends(require("product", "create"))
):
    """Tạo một mã sản phẩm mới: mã tự bỏ khoảng trắng và viết hoa, loại mã bắt buộc (1 đến 5).

    Quyền `product.create`. Mã trùng (không phân biệt hoa thường) trả 400 mã lỗi `product_code_exists`, `details` có `id`,
    `code`, `name` của mã có sẵn. Thiếu loại mã hoặc gửi 0 (chưa phân loại) là 422. Phân loại bắt đầu bằng chữ NL thì máy
    đặt loại mã Nguyên liệu (bao-CR-810). Mã không sửa được sau khi tạo.

    Mã có ký tự ngoài chữ không dấu, số và `. - _ /` là 422. Có chọn loại mã mà thiếu đơn vị tính, hoặc đơn vị không có trong
    danh mục, là 400; giao diện cũ không gửi loại mã nên không bị xét đơn vị (duoc-CR-917).
    """
    ensure_item_role_allowed(get_perm_profile(db, user), "create", data.item_role)
    if data.item_role != ItemRole.UNCLASSIFIED:
        service.ensure_stock_unit(db, data)
    try:
        obj = service.create_product(db, data, user.id)
    except service.DuplicateProductCodeError as exc:
        found = exc.existing
        return error(exc.detail, code="product_code_exists", status_code=400,
                     details={"id": found.id, "code": found.code, "name": found.name})
    return success(ProductOut.model_validate(obj).model_dump(), "Đã tạo sản phẩm", 201)


@router.patch("/{pid}")
def update_product(
    pid: int, data: ProductUpdate, db: Session = Depends(get_db),
    user=Depends(require("product", "write")),
):
    """Sửa một mã, chỉ đổi các ô có gửi. Quyền `product.write`; ngoài loại hàng được xem: 404, đổi sang loại hàng ngoài giới hạn: 403."""
    _get_scoped_product(db, user, pid, "write")
    if data.item_role is not None:
        ensure_item_role_allowed(get_perm_profile(db, user), "write", data.item_role)
    obj = service.update_product(db, pid, data, user.id)
    return success(ProductOut.model_validate(obj).model_dump(), "Đã cập nhật")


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
    refs_by_id = load_reference_counts(db, [obj.id for obj in rows])     # duoc-CR-909: đếm cả lô, số truy vấn cố định
    for obj in rows:
        if refs_by_id.get(obj.id):
            raise HTTPException(400, describe_references(obj.code, refs_by_id[obj.id]))
    deleted_ids = [obj.id for obj in rows]
    for obj in rows:
        service.delete_product_links(db, obj)        # duoc-CR-809: dây ảnh đi theo mã
        db.delete(obj)
    # duoc-CR-812: lỗi khóa ngoài lọt bộ đếm (chạy đua với thêm dòng phạm vi) thành 400, không 500.
    commit_or_conflict(db, "Có sản phẩm vừa được dùng ở nơi khác (hồ sơ pháp lý), không xóa được; hãy tải lại rồi thử lại")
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
    
    validate_item_role_params(request)
    query = _filtered_query(db, request)
    query = apply_default_item_role_filter(query, request)   # duoc-CR-809: cùng tập với danh sách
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
    from sqlalchemy.exc import IntegrityError
    from .model import Product

    ensure_no_item_role_limit(get_perm_profile(db, user))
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

    # duoc-CR-809: tệp KHÔNG có cột "Hành động" thì không đụng `is_active` của mã có sẵn (trước đây nhập lại tệp
    # sẽ bật lại mọi mã đã ngưng). Có cột thì ô trống vẫn nghĩa là "đang dùng", như trước.
    has_action_col = any((k or "").strip() == "Hành động" for k in reader.fieldnames)

    created = updated = deleted = skipped = 0
    rejected: list[str] = []                  # dòng bị bộ đồng bộ / khóa ngoài từ chối (duoc-CR-809)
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

        if not existing and (not is_active or not name or not code):
            continue

        # duoc-CR-809: mỗi dòng ghi trong một savepoint như nhập Excel — dòng vi phạm luật của bộ đồng bộ (đổi đơn vị tồn của
        # mã có tồn, thương hiệu không có thật...) hoặc khóa ngoài chỉ bị TỪ CHỐI RIÊNG, các dòng khác vẫn ghi.
        # Đếm và đăng ký `by_code` chỉ làm SAU khi savepoint thành công.
        outcome = ""
        register: Product | None = None
        drop_code: str | None = None
        try:
            with db.begin_nested():
                if existing:
                    if action in ["xóa", "delete"]:
                        # ai-CR-169: nhập file cũng không được xóa sản phẩm còn chứng từ — hạ xuống
                        # "ngưng dùng" (đếm vào cột ẩn), không chặn cả file vì một dòng.
                        if service.count_references(db, existing.code):
                            existing.is_active = False
                            existing.updated_by = user.id
                        else:
                            service.delete_product_links(db, existing)   # duoc-CR-809: dây ảnh đi theo mã
                            db.delete(existing)
                            drop_code = existing.code
                        outcome = "" if dup_in_file else "deleted"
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
                        if has_action_col:
                            existing.is_active = is_active
                        existing.updated_by = user.id
                        if dup_in_file:
                            outcome = ""               # đã đếm ở lần xuất hiện đầu
                        elif has_action_col and not is_active:
                            outcome = "deleted"
                        else:
                            outcome = "updated"
                else:
                    register = Product(
                        code=code, name=name, invoice_name=invoice_name, legal_name=legal_name,
                        item_group=item_group, unit=unit, hh_code=hh_code, hh_name=hh_name,
                        specs=specs, is_active=is_active, created_by=user.id, updated_by=user.id)
                    db.add(register)
                    outcome = "created"
                db.flush()
        except (HTTPException, IntegrityError) as exc:
            detail = exc.detail if isinstance(exc, HTTPException) else "vi phạm ràng buộc dữ liệu"
            rejected.append(f"{code or db_id}: {detail}")
            continue
        if drop_code is not None:
            by_code.pop(drop_code, None)
        if register is not None:
            by_code[code] = register          # đăng ký để dòng trùng sau gộp vào đây
        if outcome == "created":
            created += 1
        elif outcome == "updated":
            updated += 1
        elif outcome == "deleted":
            deleted += 1

    db.commit()
    msg = f"Đồng bộ xong. Thêm {created}, cập nhật {updated}, ẩn/xóa {deleted}, bỏ qua {skipped} dòng test/rỗng."
    if rejected:
        shown = "; ".join(rejected[:10]) + (f"; … và {len(rejected) - 10} dòng nữa" if len(rejected) > 10 else "")
        msg += f" Từ chối {len(rejected)} dòng: {shown}"
    return success(None, msg)

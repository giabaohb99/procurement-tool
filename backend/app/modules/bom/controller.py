"""Đường API định mức sản phẩm (duoc-CR-814): danh sách, tra ngược, chi tiết, lập, sửa đầu phiếu, xóa nháp, lưu dòng.

Khóa quyền `bom` (PUBLIC ở phạm vi: công thức gốc dùng chung, giấu bằng quyền); phần bán thành phẩm cần thêm `bom_formula`
(`formula_access.py`), tra ngược cần `bom_where_used`. Vòng đời ở `lifecycle_controller.py`, bung lượng ở
`explode_controller.py`, thẻ sản phẩm ở `card_controller.py`. Mọi đường ghi chạy trong khóa tên `<database>:bom_write` (xem
`write_guard.py`); lỗi khóa duy nhất / khóa ngoài lọt thành 400, hết chờ khóa 409.

⚠️ `GET /export` và `GET /where-used` khai TRƯỚC `GET /{bom_id}` để không bị bắt làm id.
"""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, user_has_permission
from app.core.base_controller import pagination
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, scope_condition

from . import header_service, line_service, list_export_service, where_used_service
from .formula_access import (can_read_formula, combine_bom_conditions, ensure_product_bom_allowed, filter_visible_boms,
                             get_visible_bom, visible_bom_condition)
from .formula_view_log import log_detail_views, log_lines_views
from .list_service import apply_filters, list_boms
from .model import Bom
from .schema import BomCreate, BomUpdate
from .schema_line import BomLinesSave
from .serializer import serialize_bom_detail

router = APIRouter(prefix="/api/boms", tags=["bom"])


@router.get("")
def list_bom_headers(
    product_id: int | None = Query(None, description="Chỉ các bản của mã này"),
    status: list[int] | None = Query(None, max_length=4, description="Lọc theo trạng thái (1 nháp, 2 chờ duyệt, 3 hiệu lực, 4 hết hiệu lực), nhiều giá trị"),
    processor_id: int | None = Query(None, description="Nơi làm; 0 là dùng chung"),
    purpose: int | None = Query(None, ge=1, le=2, description="1 nội bộ, 2 thuế"),
    company_id: int | None = Query(None, description="Công ty của bản thuế"),
    is_default: bool | None = Query(None, description="Chỉ bản mặc định / không mặc định"),
    q: str = Query("", max_length=100, description="Tìm theo mã định mức hoặc mã sản phẩm (đầu chuỗi), dưới 2 ký tự bỏ qua; kèm `product_id` thì tìm giữa mã định mức và theo tên nơi làm"),
    item_role: int | None = Query(None, ge=0, le=5, description="Loại mã của sản phẩm được làm ra (0 đến 5, như `ITEM_ROLE`)"),
    has_unnamed_lines: bool | None = Query(None, description="true: chỉ bản còn dòng chưa có mã thành phần; false: chỉ bản không còn"),
    is_revision: bool | None = Query(None, description="true: chỉ bản thay của bản khác; false: chỉ bản gốc"),
    updated_from: date | None = Query(None, description="Sửa từ ngày này (gồm ngày đó), YYYY-MM-DD"),
    updated_to: date | None = Query(None, description="Sửa đến hết ngày này, YYYY-MM-DD; sau updated_from"),
    waste_set_id: int | None = Query(None, description="Chỉ bản đang dùng bộ hao hụt này"),
    sort_by: str | None = Query(None, description="updated_at (mặc định, giảm dần), code, product_code, status, valid_from, version_no"),
    sort_dir: str | None = Query(None, description="asc hoặc desc"),
    pg: dict = Depends(pagination),
    db: Session = Depends(get_db), user=Depends(require("bom", "read")),
):
    """Danh sách bản định mức kèm số dòng và số dòng chưa có mã (lõi báo cáo B05).

    Quyền `bom.read`. Xếp tại máy chủ (ô trống xuống cuối, khóa phụ id); khóa xếp lạ là 422. Số truy vấn cố định bất kể số dòng.
    Bốn lọc nâng cao (duoc-CR-824): `item_role` (loại mã của sản phẩm), `has_unnamed_lines`, `is_revision`, khoảng ngày sửa
    `updated_from` / `updated_to` (khoảng ngược là 422). Không gửi thì không lọc.
    `in_production` của mỗi dòng cùng nghĩa với chi tiết: bản hiệu lực còn đơn hàng sản xuất chưa đóng dùng tới (duoc-CR-926).
    """
    query = filter_visible_boms(db, user, apply_scope(db.query(Bom), Bom, "bom", user, get_perm_profile(db, user), "read"))
    query = apply_filters(query, product_id=product_id, statuses=status, processor_id=processor_id, purpose=purpose,
                          company_id=company_id, is_default=is_default, q=q, item_role=item_role,
                          has_unnamed_lines=has_unnamed_lines, is_revision=is_revision, updated_from=updated_from,
                          updated_to=updated_to, waste_set_id=waste_set_id)
    return success(list_boms(db, query, sort_by, sort_dir, pg["offset"], pg["limit"], with_formula=can_read_formula(db, user)))


@router.get("/export")
def export_bom_list(
    product_id: int | None = Query(None, description="Như danh sách"),
    status: list[int] | None = Query(None, max_length=4, description="Như danh sách"),
    processor_id: int | None = Query(None, description="Như danh sách"),
    purpose: int | None = Query(None, ge=1, le=2, description="Như danh sách"),
    company_id: int | None = Query(None, description="Như danh sách"),
    is_default: bool | None = Query(None, description="Như danh sách"),
    q: str = Query("", max_length=100, description="Như danh sách"),
    item_role: int | None = Query(None, ge=0, le=5, description="Như danh sách"),
    has_unnamed_lines: bool | None = Query(None, description="Như danh sách"),
    is_revision: bool | None = Query(None, description="Như danh sách"),
    updated_from: date | None = Query(None, description="Như danh sách"),
    updated_to: date | None = Query(None, description="Như danh sách"),
    sort_by: str | None = Query(None, description="Như danh sách"),
    sort_dir: str | None = Query(None, description="Như danh sách"),
    db: Session = Depends(get_db), user=Depends(require("bom", "export")),
):
    """Xuất Excel danh sách bản định mức (B05) theo đúng bộ lọc và thứ tự của danh sách.

    Quyền `bom.export` VÀ `bom.read`. Chỉ đầu phiếu kèm số dòng và số dòng chưa có mã, không xuất công thức. Tối đa 5.000 dòng
    (quá thì 400, hãy thu hẹp bộ lọc). Ghi `tab_export_log` kèm bộ lọc.
    """
    if not user_has_permission(db, user, "bom", "read"):
        raise HTTPException(403, "Không có quyền: read bom")
    query = filter_visible_boms(db, user, apply_scope(db.query(Bom), Bom, "bom", user, get_perm_profile(db, user), "export"))
    query = apply_filters(query, product_id=product_id, statuses=status, processor_id=processor_id, purpose=purpose,
                          company_id=company_id, is_default=is_default, q=q, item_role=item_role,
                          has_unnamed_lines=has_unnamed_lines, is_revision=is_revision, updated_from=updated_from,
                          updated_to=updated_to)
    filters = {"product_id": product_id, "status": ",".join(map(str, status or [])), "processor_id": processor_id,
               "purpose": purpose, "company_id": company_id, "is_default": is_default, "q": q.strip(), "item_role": item_role,
               "has_unnamed_lines": has_unnamed_lines, "is_revision": is_revision, "updated_from": updated_from,
               "updated_to": updated_to, "sort_by": sort_by, "sort_dir": sort_dir}
    return list_export_service.export_boms(db, user, query, sort_by, sort_dir, filters)


@router.get("/where-used")
def where_used(
    component_id: int = Query(..., description="Mã cần tra: đang nằm trong định mức nào"),
    status: list[int] | None = Query(None, max_length=4, description="Trạng thái bản; mặc định chỉ bản đang hiệu lực (3)"),
    default_only: bool = Query(False, description="Chỉ bản mặc định"),
    processor_id: int | None = Query(None, description="Chỉ một nơi làm; 0 là dùng chung"),
    page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db), user=Depends(require("bom_where_used", "read")),
):
    """Tra ngược một tầng: mã này là thành phần của những bản định mức nào (báo cáo B06).

    Quyền `bom_where_used.read`; thiếu `bom_formula.read` thì không trả chỗ dùng nằm ở phần công thức. Ghi dấu *Xem công thức* cho bản cha có dòng nguyên liệu, phụ gia. Phân trang 50 mỗi trang, xếp theo mã sản phẩm rồi id; trả tổng số. Nhiều tầng là việc của màn P9.
    """
    cond = combine_bom_conditions(scope_condition(Bom, "bom_where_used", user, get_perm_profile(db, user), "read"), visible_bom_condition(db, user))
    result = where_used_service.where_used(db, component_id, scope_cond=cond, statuses=status, default_only=default_only,
                                           processor_id=processor_id, offset=(page - 1) * page_size, limit=page_size,
                                           with_formula=can_read_formula(db, user))
    log_lines_views(db, user.id, [(i["bom_id"], i["line_role"]) for i in result["items"]], "tra ngược")
    return success(result)


@router.get("/{bom_id}")
def get_bom(bom_id: int, db: Session = Depends(get_db), user=Depends(require("bom", "read"))):
    """Chi tiết một bản kèm dòng (công thức một tầng) và cảnh báo tính lúc đọc.

    Quyền `bom.read`. Ghi dấu *Xem công thức* khi bản có dòng nguyên liệu, phụ gia. Cảnh báo không lưu, không chặn: thiếu bao bì chứa, quy cách bằng 0, lệch đơn vị, thiếu tỷ trọng, lệch cổ chai...
    Số truy vấn cố định bất kể số dòng.
    """
    detail = serialize_bom_detail(db, get_visible_bom(db, user, bom_id, "read"), with_formula=can_read_formula(db, user))
    log_detail_views(db, user.id, detail, "mở chi tiết")      # duoc-CR-816: dấu "xem công thức" (chống lặp 10 phút)
    return success(detail)


@router.post("")
def create_bom(data: BomCreate, db: Session = Depends(get_db), user=Depends(require("bom", "create"))):
    """Lập bản định mức NHÁP mới hẳn cho một mã (số bản tự tăng, mã `BDM_<mã>_<NN>` nếu không gõ tay).

    Quyền `bom.create`. Mã được làm ra phải đang dùng; nơi làm phải là nhà cung cấp có cờ nơi gia công; bản thuế bắt buộc có công ty,
    bản nội bộ không có. Mã định mức trùng (không phân biệt hoa thường) là 400. Chờ khóa ghi quá 10 giây là 409.
    """
    ensure_product_bom_allowed(db, user, data.product_id)
    bom = header_service.create_bom(db, data.model_dump(exclude_unset=True), user.id)
    return success(serialize_bom_detail(db, bom, with_formula=can_read_formula(db, user)), "Đã lập bản định mức nháp", 201)


@router.patch("/{bom_id}")
def update_bom(bom_id: int, data: BomUpdate, db: Session = Depends(get_db), user=Depends(require("bom", "write"))):
    """Sửa đầu phiếu theo trạng thái: nháp sửa mọi cột (trừ mã, số bản); hết hiệu lực chỉ `note`.

    Quyền `bom.write`. Bản đang hiệu lực: `note`, `valid_to` sửa được luôn; cột khác cần thêm `bom.approve` (thiếu là 403) và không còn
    đơn hàng sản xuất chưa đóng nào dùng mã này hay thành phẩm chứa nó (còn thì 400, hãy lập bản thay), cùng điều kiện với sửa dòng.
    Bản hiệu lực và bản thay không đổi được nơi làm, mục đích, công ty (400, lập bản mới hẳn nếu cần).
    """
    get_visible_bom(db, user, bom_id, "write")
    with_formula = can_read_formula(db, user)
    #  Người không xem được công thức nhận tỷ trọng trống; bỏ khóa đó để lưu đầu phiếu không xóa mất số thật.
    changes = data.model_dump(exclude_unset=True, exclude=None if with_formula else {"density"})
    bom = header_service.update_header(db, bom_id, changes, user.id,
                                       can_edit_active=user_has_permission(db, user, "bom", "approve"))
    return success(serialize_bom_detail(db, bom, with_formula=with_formula), "Đã cập nhật")


@router.delete("/{bom_id}")
def delete_bom(bom_id: int, db: Session = Depends(get_db), user=Depends(require("bom", "delete"))):
    """Xóa bản NHÁP (dòng đi theo). Bản đã hiệu lực hoặc đang bị bản khác ghim là 400, hãy cho hết hiệu lực.

    Quyền `bom.delete`.
    """
    get_visible_bom(db, user, bom_id, "delete")
    header_service.delete_draft(db, bom_id, user.id)
    return success(None, "Đã xóa")


@router.put("/{bom_id}/lines")
def save_bom_lines(bom_id: int, data: BomLinesSave, db: Session = Depends(get_db), user=Depends(require("bom", "write"))):
    """Lưu CẢ BỘ dòng của một bản theo phần chênh: có `id` thì sửa, không `id` thì thêm, dòng cũ vắng mặt thì bỏ.

    Quyền `bom.write`. Tối đa 200 dòng. Chặn vòng lặp (mã chứa chính nó, trực tiếp hay qua nhiều tầng) và chuỗi quá 10 tầng: 400
    nêu chuỗi mã. Bản đang hiệu lực sửa được khi có thêm quyền `bom.approve` (thiếu là 403) và không còn đơn hàng sản xuất chưa đóng nào
    dùng mã này hay thành phẩm chứa nó (còn thì 400, hãy lập bản thay). Bản hết hiệu lực là 400. Gửi lại y nguyên thì không ghi gì.
    Thiếu `bom_formula.read`: các dòng công thức đang giấu được giữ nguyên, gửi dòng công thức là 403.
    `expected_signature` (tùy chọn) = `lines_signature` của chi tiết lúc mở bản: dòng đã bị người khác sửa từ đó thì 409 câu mở đầu
    *Nháp này vừa được <người> sửa lúc <HH:MM dd/MM>…* (khác 409 *Đang có người khác lưu*); không gửi thì không kiểm.
    """
    bom_row = get_visible_bom(db, user, bom_id, "write")
    with_formula = can_read_formula(db, user)
    changes = line_service.save_lines(db, bom_id, [i.model_dump(exclude_unset=True) for i in data.items], user.id,
                                     data.expected_signature, can_edit_active=user_has_permission(db, user, "bom", "approve"),
                                     with_formula=with_formula)
    db.refresh(bom_row)
    detail = serialize_bom_detail(db, bom_row, with_formula=with_formula)
    detail["changes"] = {"added": changes.added, "updated": changes.updated, "removed": changes.removed}
    return success(detail, "Đã lưu dòng")

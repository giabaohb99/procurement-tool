"""Đường *nơi gia công được phép* (duoc-CR-816, quyết 8, 9): ô chọn nơi gia công và ma trận B12 lõi.

Ma trận gác `allowed_processor.read` (duoc-CR-939). Ô chọn còn mở cho người lập định mức và người nhập hồ sơ pháp lý vì họ phải chọn nơi làm.
Nhà cung cấp và tên pháp lý đều là dữ liệu dùng chung (PUBLIC ở phạm vi), cổng là quyền hành động; ma trận có số hồ sơ,
quan hệ, hạn nên KHÔNG mở bằng `supplier.read` (nằm trong `_CATALOG_READ` của mọi vai danh mục).
"""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth import require, require_any
from app.core.database import get_db
from app.core.response import success

from app.modules.legal_name.legal_state import read_legal_warn_days

from .matrix_service import SORT_KEYS, list_allowed_matrix, list_processor_options

router = APIRouter(tags=["allowed-processor"])
_OPTIONS_GATE = require_any(("allowed_processor", "read"), ("bom", "read"), ("legal_name", "create"), ("legal_name", "write"))


@router.get("/api/processors/options")
def processor_options(q: str = Query("", max_length=100, description="Khớp mã (đầu chuỗi) hoặc tên"),
                      limit: int = Query(50, ge=1, le=50), db: Session = Depends(get_db), user=Depends(_OPTIONS_GATE)):
    """Ô chọn nơi gia công rút gọn: chỉ `id`, `code`, `name` của nhà cung cấp đang dùng có cờ nơi gia công.

    Quyền `allowed_processor.read` hoặc một trong `bom.read`, `legal_name.create`, `legal_name.write`. Xếp theo tên rồi id; tối đa 50 dòng.
    """
    return success(list_processor_options(db, q, limit))


@router.get("/api/allowed-processors")
def allowed_processors(
    q: str = Query("", max_length=100, description="Tìm mã, tên nơi gia công; mã, tên pháp lý; ghi chú"),
    processor_id: int | None = Query(None, ge=1, description="Chỉ một nơi gia công"),
    legal_name_id: int | None = Query(None, ge=1, description="Chỉ một tên pháp lý (kèm nhóm hồ sơ không giới hạn nơi làm)"),
    relation_type: int | None = Query(None, ge=0, le=100, description="Loại quan hệ của nơi gia công với hồ sơ"),
    name_type: int | None = Query(None, ge=0, le=100, description="Loại tên pháp lý"),
    biz_status: int | None = Query(None, ge=0, le=100, description="Trạng thái nghiệp vụ của hồ sơ"),
    page: int = Query(1, ge=1, le=100000), page_size: int = Query(50, ge=1, le=200),
    sort_by: str | None = Query(None, description="processor_name (mặc định), legal_name, record_no"),
    sort_dir: Literal["asc", "desc"] = Query("asc"),
    db: Session = Depends(get_db), user=Depends(require("allowed_processor", "read")),
):
    """Ma trận B12: nơi gia công nào được làm tên pháp lý nào, theo hồ sơ đang dùng (số hồ sơ, quan hệ, tình trạng hạn, ghi chú).

    Quyền `allowed_processor.read`. Xếp tại máy chủ (ô trống xuống cuối, khóa phụ id); khóa xếp lạ là 422. `q` tìm một
    phần chữ trong nơi gia công, tên pháp lý, ghi chú, cộng dồn với các ô lọc. Lọc theo tên pháp lý
    thì trả thêm `unrestricted_records`: hồ sơ của tên đó không giới hạn nơi làm. Chỉ thông tin, không chặn việc nào.
    """
    if sort_by is not None and sort_by not in SORT_KEYS:
        raise HTTPException(422, f"sort_by không hợp lệ, chọn một trong: {', '.join(SORT_KEYS)}")
    return success(list_allowed_matrix(db, q=q, processor_id=processor_id, legal_name_id=legal_name_id, relation_type=relation_type,
                                       name_type=name_type, biz_status=biz_status, page=page, page_size=page_size,
                                       sort_by=sort_by, sort_dir=sort_dir, warn_days=read_legal_warn_days()))

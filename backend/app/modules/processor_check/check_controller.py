"""Đường API hàm kiểm nơi gia công và màn hạn gộp (bao-CR-818, phase-01 mục 4, 5.1)."""
from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.auth import require, require_any
from app.core.database import get_db
from app.core.response import success

from . import check_service, due_service
from .schema import ProcessorCheckIn

router = APIRouter(prefix="/api", tags=["processor_check"])


@router.post("/processor-checks")
def check_processor(data: ProcessorCheckIn, db: Session = Depends(get_db), user=Depends(require("supplier", "read"))):
    """Kiểm một nơi gia công trước khi gửi làm: hợp đồng gia công, giấy phép, pháp lý và nơi được phép của các mã.

    Quyền `supplier.read`. KHÔNG chặn: luôn 200 khi đầu vào hợp lệ, trả `level` (ok, info, warn, danger) và các dòng cảnh báo.
    Pháp lý chi tiết chỉ khi có `legal_name.read`; nơi được phép chỉ khi có `bom.read` hoặc `legal_name.read`; hợp đồng ngoài phạm
    vi đọc thì câu không kèm mã hợp đồng. Mã ngoài phạm vi `product` bị bỏ. Tối đa 200 mã; nhà cung cấp không tồn tại là 404.
    """
    return success(check_service.check_processor(db, user, data.supplier_id, data.product_ids, data.company_id, data.on_date))


@router.get("/processor-documents/due")
def list_processor_documents_due(
    q: str = Query("", max_length=100, description="Tìm theo mã hợp đồng, số giấy, tên hoặc mã nơi gia công"),
    state: list[Literal["valid", "soon", "missing_date", "renewing", "expired"]] | None = Query(
        None, description="Lọc tình trạng (lặp được); bỏ trống = cần chú ý (sắp hết, thiếu ngày, đang gia hạn, hết hạn)"),
    kind: str | None = Query(None, max_length=20, description="contract | license | license:<số loại giấy>; bỏ trống = tất cả"),
    supplier_id: int | None = Query(None, description="Lọc một nơi gia công"),
    company_id: int | None = Query(None, description="Công ty ký (chỉ áp dòng hợp đồng)"),
    within_days: int | None = Query(None, ge=1, le=3650, description="Mốc nhắc; bỏ trống = ô cấu hình (mặc định 90)"),
    page: int = Query(1, ge=1), size: int = Query(50, ge=1, le=200),
    sort_by: Literal["end_date", "supplier", "kind", "state"] = Query("end_date"),
    sort_dir: Literal["asc", "desc"] = Query("asc"),
    db: Session = Depends(get_db), user=Depends(require_any(("supplier_license", "read"), ("contract", "read"))),
):
    """Hạn giấy tờ nơi gia công: hợp đồng gia công và giấy phép, kèm bốn số đếm cho bốn ô đầu màn.

    Quyền `supplier_license.read` hoặc `contract.read`; phần hợp đồng chỉ khi có `contract.read` (lọc theo phạm vi), phần giấy phép
    chỉ khi có `supplier_license.read`. Xếp mặc định ngày hết hạn tăng dần, ô trống cuối. Không có xuất Excel.
    """
    return success(due_service.list_due(db, user, q=q, states=state, kind=kind, supplier_id=supplier_id, company_id=company_id,
                                        within_days=within_days, page=page, size=size, sort_by=sort_by, sort_dir=sort_dir))

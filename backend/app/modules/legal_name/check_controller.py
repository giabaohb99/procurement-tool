"""`POST /api/legal-checks` (duoc-CR-812, quyết 7): tình trạng pháp lý của nhiều mã một lượt. CHỈ cảnh báo, không bao giờ chặn."""
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope
from app.modules.product.model import Product

from .legal_check import check_product_legal
from .legal_state import read_legal_warn_days

router = APIRouter(prefix="/api", tags=["legal-name"])
MAX_CHECK_PRODUCTS = 200


class LegalCheckRequest(BaseModel):
    product_ids: list[int] = Field(min_length=1, max_length=MAX_CHECK_PRODUCTS)
    company_id: int | None = None
    processor_id: int | None = None
    detail: bool = False


@router.post("/legal-checks")
def check_legal_status(data: LegalCheckRequest, db: Session = Depends(get_db), user=Depends(require("legal_name", "read"))):
    """Kiểm pháp lý của tối đa 200 mã: nhãn, câu cảnh báo nói rõ giấy nào, kèm từng hồ sơ khi `detail`.

    Quyền `legal_name.read`; mã ngoài phạm vi hoặc không có thì vắng trong kết quả. KHÔNG bao giờ trả lỗi chặn vì pháp lý.
    Ngưỡng sắp hết hạn đọc MỘT lần từ màn Cấu hình hệ thống (1–3650, mặc định 180). Một truy vấn gom cho mọi mã.
    """
    ids = [i for (i,) in apply_scope(db.query(Product.id).filter(Product.id.in_(set(data.product_ids))), Product, "product",
                                     user, get_perm_profile(db, user), "read")]
    #  id không dương (0, âm) là trống, không phải giá trị thật (rà mã G1): nếu không, chiều đó loại mọi hồ sơ có dòng phạm vi.
    company_id = data.company_id if data.company_id and data.company_id > 0 else None
    processor_id = data.processor_id if data.processor_id and data.processor_id > 0 else None
    result = check_product_legal(db, ids, company_id, processor_id, warn_days=read_legal_warn_days(), detail=data.detail)
    return success({str(pid): chk.to_dict() for pid, chk in result.items()})

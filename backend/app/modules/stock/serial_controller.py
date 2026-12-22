"""Đường API số seri (bao-CR-810), hợp đồng `doc/erp/kho/plans/261221-lo-han-dung-so-seri/hop-dong-api-seri.md`.

- `POST /serials/parse`: tách chữ dán, sinh dải số cho hộp nhập seri; mỗi số kèm cờ trùng trong danh sách, trạng thái trong sổ
  seri và chỗ đứng (chỉ khi người gọi có `stock.read` phủ dòng đó). Quyền `stock_doc.read` hoặc `goods_receipt.write` (thủ kho
  ở màn Nhận hàng). Không ghi gì.
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.auth import require_any
from app.core.database import get_db
from app.core.response import success

from . import serial_service
from .schema import RefId

router = APIRouter(prefix="/api/stock", tags=["stock"])


class SerialParseIn(BaseModel):
    product_id: RefId | None = None
    text: str | None = Field(None, max_length=serial_service.MAX_PARSE_TEXT)
    range_from: str | None = Field(None, max_length=200)
    range_to: str | None = Field(None, max_length=200)


@router.post("/serials/parse")
def parse_serials(data: SerialParseIn, db: Session = Depends(get_db),
                  user=Depends(require_any(("stock_doc", "read"), ("goods_receipt", "write")))):
    """Tách chữ dán (xuống dòng, phẩy, chấm phẩy, tab, khoảng trắng; mẩu `A..B` là một dải) và dải `range_from`..`range_to`.

    Trả `{serial_nos, items: [{serial_no, duplicate, location, status}], errors}`. Lỗi không chặn: phần hợp lệ vẫn trả về.
    Chữ dán quá 200 KB: 422.
    """
    if len((data.text or "").encode("utf-8")) > serial_service.MAX_PARSE_TEXT:
        raise HTTPException(422, "Chữ dán quá 200 KB; chia làm nhiều lần")
    return success(serial_service.parse(db, user, product_id=data.product_id, text=data.text, range_from=data.range_from,
                                        range_to=data.range_to))

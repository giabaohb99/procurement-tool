"""Đường API số seri (bao-CR-810), hợp đồng `doc/erp/kho/plans/261221-lo-han-dung-so-seri/hop-dong-api-seri.md`.

- `POST /serials/parse`: tách chữ dán, sinh dải số cho hộp nhập seri; mỗi số kèm cờ trùng trong danh sách, trạng thái trong sổ
  seri và chỗ đứng (chỉ khi người gọi có `stock.read` phủ dòng đó). Quyền `stock_doc.read` hoặc `goods_receipt.write` (thủ kho
  ở màn Nhận hàng). Không ghi gì.
- `GET /serials`, `GET /serials/{id}/history`: tra sổ seri, quyền `stock.read`, phạm vi như bảng tồn (`serial_lookup`).
"""
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.auth import require, require_any
from app.core.database import get_db
from app.core.response import success

from . import serial_lookup, serial_service
from .schema import RefId

router = APIRouter(prefix="/api/stock", tags=["stock"])
IdOrZero = Annotated[int, Field(ge=0, le=2**63 - 1)]        # 0: dòng không có giá trị ở cột đó


class SerialParseIn(BaseModel):
    product_id: RefId | None = None
    text: str | None = Field(None, max_length=serial_service.MAX_PARSE_TEXT)
    range_from: str | None = Field(None, max_length=200)
    range_to: str | None = Field(None, max_length=200)


@router.get("/serials")
def list_serials(q: str = Query("", max_length=serial_service.MAX_SERIAL_LEN), product_id: RefId | None = None,
                 company_id: RefId | None = None, warehouse_id: RefId | None = None, brand_id: IdOrZero | None = None,
                 condition: int | None = Query(None, ge=1, le=99), lot_id: IdOrZero | None = None,
                 owner_type: int | None = Query(None, ge=1, le=99), owner_id: IdOrZero | None = None,
                 status: int | None = Query(None, ge=1, le=3), sort: str = Query("", max_length=20),
                 date_from: date | None = None, date_to: date | None = None, page: int = Query(1, ge=1, le=100000),
                 page_size: int = Query(20, ge=1, le=serial_lookup.MAX_PAGE_SIZE), db: Session = Depends(get_db),
                 user=Depends(require("stock", "read"))):
    """Tra số seri, xếp theo số. `q` đúng số hoặc đầu chuỗi; `warehouse_id` gồm mọi kho bên dưới; `brand_id=0`, `lot_id=0` là hàng
    chưa có thương hiệu, hàng không lô. Không lọc `status` thì không gồm số *Chưa nhập*. Hộp chọn seri khi xuất gửi `status=1` kèm các
    khóa của dòng tồn. `sort`: serial_no (mặc định), lot_no, last_date, dấu trừ là giảm; `date_from`, `date_to`: ngày phiếu của
    lần đi gần nhất, tính cả hai đầu (màn Lô hàng đợt 1)."""
    return success(serial_lookup.list_serials(
        db, user, page=page, page_size=page_size, q=q, warehouse_id=warehouse_id, brand_id=brand_id, lot_id=lot_id,
        product_id=product_id, company_id=company_id, condition=condition, owner_type=owner_type, owner_id=owner_id, status=status,
        sort=sort, date_from=date_from, date_to=date_to))


@router.get("/serials/{serial_id}/history")
def get_serial_history(serial_id: RefId, db: Session = Depends(get_db), user=Depends(require("stock", "read"))):
    """Các phiếu đã xác nhận có số seri này, mới nhất trước; `in_scope = false` là phiếu ngoài phạm vi xem của người gọi."""
    return success(serial_lookup.serial_history(db, user, serial_id))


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

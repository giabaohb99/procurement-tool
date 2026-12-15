"""Nền chung của bộ nạp THỬ lịch sử mua hàng và tồn kho cho tab sản phẩm (duoc-CR-825). Không chạy riêng.

Dùng lại `Ctx` (khách API TestClient + phiên quản trị thật) của bộ nạp thử giao diện phần Sản phẩm; thêm các hằng nhãn và hàm tra dòng
đã nạp để chạy lại không đẻ trùng. Nhãn: ghi chú mang `[THU UI]`, mã kho vật lý mang tiền tố `THUUI`.
"""
from sqlalchemy import text

from .nap_thu_ui_san_pham_local_cr825_chung import MARK, Ctx

SITE_PREFIX = "THUUI"
# (mã kho vật lý, tên, loại địa điểm 1 nhà máy / 3 thương mại, công ty: 1 DEGO / 2 IDA)
SITES = (
    ("THUUIA", f"{MARK} Nhà máy Cần Thơ", 1, 1),
    ("THUUIB", f"{MARK} Kho thương mại TP.HCM", 3, 1),
    ("THUUIC", f"{MARK} Nhà máy IDA", 1, 2),
)
# Kho con nhận hàng mua theo công ty: mã kho con Dùng được của kho vật lý mà đơn của công ty đó nhận vào
RECEIVE_SITE = {1: "THUUIA", 2: "THUUIC"}


def one(ctx: Ctx, sql: str, **params):
    """Một giá trị đầu tiên của truy vấn, kết thúc giao dịch đọc trước để thấy dòng API vừa ghi."""
    ctx.db.commit()
    return ctx.db.scalar(text(sql), params)


def rows(ctx: Ctx, sql: str, **params) -> list:
    ctx.db.commit()
    return list(ctx.db.execute(text(sql), params))


def sub_code(ctx: Ctx, site_code: str, sub_kind: int) -> str:
    """Mã kho con đầu tiên của kho vật lý theo loại (1 Dùng được, 2 Chờ kiểm, 3 Lỗi...)."""
    code = one(ctx, "select s.code from tab_warehouse s join tab_warehouse p on p.id = s.parent_id "
                    "where p.code = :c and s.sub_kind = :k order by s.id limit 1", c=site_code, k=sub_kind)
    if not code:
        raise RuntimeError(f"Chưa có kho con loại {sub_kind} của {site_code}")
    return code

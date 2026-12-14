"""Mã đơn hàng theo sổ đặt hàng: `<chữ của công ty đặt hàng>TP` + ddmmyy ngày đặt + số thứ tự 2 chữ số.

Chữ lấy ở `tab_company.order_letter` của công ty đặt hàng (ABA = A, IDA = I, nội bộ DEGO = N, Dr.Xanh = X, N2SBIO = S,
quy tắc 3.1 sheet "2.1 QT KHAI BÁO MÃ YÊU CẦU ĐẶT"); công ty chưa khai chữ thì lấy chữ đầu mã công ty.

Ví dụ `ATP20012605` = công ty ABA, đặt ngày 20/01/2026, đơn thứ 5 trong ngày (cột *Mã đơn đặt hàng* của sổ "ABA - YÊU CẦU
ĐẶT HÀNG TP": "ATP/ ITP theo thương hiệu + ddmmyy + stt"). Đơn hàng CRM mang mã này từ lúc lập; đơn sản xuất sinh ra từ nó
dùng LẠI đúng mã đó, nên một mã đi suốt từ kinh doanh, điều phối tới lệnh gia công như trên sổ giấy (chốt 09/12/2026).

Số thứ tự đếm chung trên đơn hàng, đơn sản xuất và mã YC của dòng hàng, kể cả dòng đã xóa mềm: đơn sản xuất cũ (trước 09/12/2026)
mang mã theo ngày tiếp nhận, nên chỉ đếm một bảng là có thể cấp trùng mã đã có ở bảng kia.
"""
from datetime import date

from sqlalchemy.orm import Session

ORDER_CODE_MID = "TP"
_FALLBACK_LETTER = "I"


def order_letter(db: Session, company_id: int) -> str:
    """Chữ đầu mã: chữ công ty đã khai, không thì chữ đầu mã công ty, không có công ty thì `I`."""
    from app.modules.company.model import Company

    company = db.get(Company, company_id) if company_id else None
    if company is None:
        return _FALLBACK_LETTER
    if (company.order_letter or "").strip():
        return company.order_letter.strip().upper()
    return (company.code or company.name or _FALLBACK_LETTER)[:1].upper()


def build_order_code_prefix(db: Session, company_id: int, day: date) -> str:
    """Phần đầu mã của một công ty trong một ngày, ví dụ `ATP200126`."""
    return f"{order_letter(db, company_id)}{ORDER_CODE_MID}{day:%d%m%y}"


def generate_order_code(db: Session, company_id: int, day: date) -> str:
    """Mã kế tiếp cho tiền tố + ngày; khóa các dòng cùng tiền tố khi chạy MySQL để hai người lập cùng lúc không trùng."""
    from app.modules.production_order.model import ProductionOrder

    from .model import SalesOrder, SalesOrderLine

    prefix = build_order_code_prefix(db, company_id, day)
    lock = db.bind is not None and db.bind.dialect.name == "mysql"
    codes: list[str] = []
    #  Đếm cả mã YC của dòng hàng: đơn gộp nhiều dòng sổ cũ giữ mã từng dòng (ATP09042601…10), mã đơn mới không được trùng.
    for column in (SalesOrder.code, ProductionOrder.code, SalesOrderLine.line_code):
        q = db.query(column).filter(column.like(f"{prefix}%"))
        if lock:
            q = q.with_for_update()
        codes += [c for (c,) in q.all()]
    seqs = [int(c[len(prefix):]) for c in codes if c[len(prefix):].isdigit()]
    return f"{prefix}{(max(seqs) + 1) if seqs else 1:02d}"


def code_matches(db: Session, code: str, company_id: int, day: date) -> bool:
    """Mã hiện tại còn khớp công ty + ngày đặt không (đơn nháp đổi công ty / ngày thì cấp lại mã)."""
    prefix = build_order_code_prefix(db, company_id, day)
    return code.startswith(prefix) and code[len(prefix):].isdigit()

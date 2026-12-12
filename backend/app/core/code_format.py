"""bao-CR-810 — luật MÃ của các danh mục lập tay: chỉ chữ cái không dấu và chữ số, viết liền (vd `NLDEGO`, `KHO1`).

Chủ dự án chốt 12/12/2026: mã danh mục không dùng gạch dưới `_`, gạch ngang `-`, khoảng trắng. Áp cho mã MỚI của Kho,
Đơn vị tính, Nhóm hàng, Bộ phận đặt hàng (`tab_brand`), Thương hiệu hàng hóa — ở cả ô tạo mới lẫn đường nhập tệp.
KHÔNG áp cho mã sản phẩm (mã đến từ phần mềm kế toán) và không đổi mã cũ: mã cũ có gạch vẫn sửa được các ô khác.
Không tự viết hoa: các danh mục xưa nay giữ nguyên mã người nhập (`kho1` lưu là `kho1`).
"""
import re
import unicodedata
from typing import Annotated

from pydantic import AfterValidator, StringConstraints

PLAIN_CODE_MESSAGE = "Mã chỉ gồm chữ không dấu và số viết liền, không dùng dấu gạch, khoảng trắng"

_PLAIN_CODE_RE = re.compile(r"[A-Za-z0-9]+")


def is_plain_code(value: str) -> bool:
    """Mã hợp luật: một hoặc nhiều chữ cái không dấu / chữ số, không ký tự nào khác."""
    return bool(_PLAIN_CODE_RE.fullmatch(value or ""))


def check_plain_code(value: str, *, allow_empty: bool = False) -> str:
    """Dùng trong `field_validator` của schema Create: sai luật thì ném `ValueError` (FastAPI trả 422).

    `allow_empty=True` cho danh mục có tiền tố tự sinh mã (`code_prefix` của `make_crud_router`): bỏ trống là để máy
    sinh `DVT001`, `PLO001`... — mã sinh ra vốn đã viết liền. Danh mục không tự sinh mã (Kho, Thương hiệu hàng hóa) thì
    mã rỗng cũng bị chặn.
    """
    if allow_empty and value == "":
        return value
    if not is_plain_code(value):
        raise ValueError(PLAIN_CODE_MESSAGE)
    return value


def to_plain_code(text: str) -> str:
    """Dựng mã hợp luật từ một tên (máy tự đặt mã): bỏ dấu, bỏ ký tự không phải chữ số, viết hoa — `Thùng` -> `THUNG`.

    Có thể ra chuỗi rỗng (tên toàn ký tự lạ); nơi gọi tự lo mã dự phòng và chuyện trùng mã.
    """
    text = unicodedata.normalize("NFD", (text or "").replace("đ", "d").replace("Đ", "D"))
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^A-Za-z0-9]", "", text).upper()


#  Kiểu ô `code` của schema TẠO MỚI. Trần 25 khớp `String(25)` của cả năm bảng. Schema đọc ra (`*Out`) kế thừa schema tạo
#  mới thì phải khai lại `code: str` — không thì đọc một mã CŨ có gạch ra cũng hỏng.
NewCode = Annotated[str, StringConstraints(max_length=25), AfterValidator(check_plain_code)]
NewCodeOrAuto = Annotated[str, StringConstraints(max_length=25),
                          AfterValidator(lambda v: check_plain_code(v, allow_empty=True))]

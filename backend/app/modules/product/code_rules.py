"""bao-CR-810 (biên bản 21/12/2026, N2 + N3) — luật MÃ HÀNG khi tạo mới trên màn Sản phẩm.

Ba việc, đều chỉ cho mã TẠO MỚI qua `POST /api/products` (mã cũ trong DB không đổi, `product_code` là hạt của cả hệ):
1. Chuẩn hóa: bỏ mọi khoảng trắng (đầu, cuối, giữa) rồi viết hoa — `nap 0190 ` thành `NAP0190`. Không cấm gạch ngang: mã hàng
   đến từ phần mềm kế toán, nhiều mã cũ có gạch (`code_format.py` cố ý không áp cho sản phẩm).
2. Tìm mã đã có (so bằng, MySQL `utf8mb4_unicode_ci` không phân biệt hoa thường) để báo trùng kèm mã, tên, id.
3. Gợi ý mã kế tiếp theo TIỀN TỐ CHỮ trội của các mã cùng phân loại (hoặc cùng loại mã): Nắp Hdpe có `NAP0001..NAP0189` thì
   gợi ý `NAP0190`. Không suy ra được (ít mẫu, tiền tố lẫn lộn) thì trả None, không bịa.
"""
import re
from collections import Counter
from collections.abc import Iterable

from sqlalchemy.orm import Session

from app.core.product_codes import ItemRole

from .model import Product

_WHITESPACE_RE = re.compile(r"\s+")
#  Mã đúng khuôn để gợi ý: chữ cái liền rồi chữ số liền (`NAP0189`, `VT12`). Mã có gạch, có hậu tố chữ thì không tính.
_PREFIX_NUMBER_RE = re.compile(r"([A-Z]+)(\d+)")
SUGGEST_MIN_SAMPLES = 3          # ít hơn ba mã đúng khuôn thì chưa đủ căn cứ
SUGGEST_MIN_SHARE = 0.6          # tiền tố trội phải chiếm từ 60% số mã trong phạm vi
_SUGGEST_MAX_TRIES = 200         # số lần nhảy qua mã đã có trước khi bỏ gợi ý


def normalize_product_code(text: str | None) -> str:
    """Bỏ mọi khoảng trắng (kể cả ở giữa) và viết hoa. Chuỗi rỗng vẫn trả rỗng; nơi gọi tự báo bắt buộc."""
    return _WHITESPACE_RE.sub("", text or "").upper()


def find_product_by_code(db: Session, code: str) -> Product | None:
    """Mã đã có trong danh mục (so bằng; MySQL không phân biệt hoa thường). Không lọc loại mã, không lọc phạm vi."""
    if not code:
        return None
    return db.query(Product).filter(Product.code == code).first()


def pick_next_code(codes: Iterable[str], taken: set[str]) -> str | None:
    """Mã kế tiếp theo tiền tố trội của `codes`; nhảy qua mã nằm trong `taken` (viết hoa). Không đủ căn cứ thì None.

    Độ rộng phần số lấy theo mã đang lớn nhất (`NAP0189` thì 4 chữ số); vượt độ rộng thì để số tự dài ra.
    """
    all_codes = [(c or "").strip().upper() for c in codes if (c or "").strip()]
    parsed = [m for c in all_codes if (m := _PREFIX_NUMBER_RE.fullmatch(c))]
    if len(parsed) < SUGGEST_MIN_SAMPLES:
        return None
    prefix, count = Counter(m.group(1) for m in parsed).most_common(1)[0]
    if count < SUGGEST_MIN_SAMPLES or count < SUGGEST_MIN_SHARE * len(all_codes):
        return None
    digits = [m.group(2) for m in parsed if m.group(1) == prefix]
    largest = max(digits, key=lambda d: (int(d), len(d)))
    width, number = len(largest), int(largest)
    for _ in range(_SUGGEST_MAX_TRIES):
        number += 1
        candidate = f"{prefix}{number:0{width}d}"
        if candidate not in taken:
            return candidate
    return None


def suggest_product_code(db: Session, item_group: str = "", item_role: int | None = None, count: int = 1) -> dict:
    """Gợi ý mã kế tiếp: theo phân loại (chữ) nếu có, không thì theo loại mã 1 đến 5. Trả `{code, codes, prefix, basis}`;
    `codes` là `count` mã liền nhau còn trống (duoc-CR-888, tạo nhiều mã một lượt), `code` là mã đầu.

    `basis` là `item_group` / `item_role` / None. Mã gợi ý chưa giữ chỗ: hai người cùng mở thì người lưu sau bị báo trùng.
    """
    empty = {"code": None, "codes": [], "prefix": None, "basis": None}
    group = (item_group or "").strip()
    if group:
        scope, basis = Product.item_group == group, "item_group"
    elif item_role is not None and int(item_role) != int(ItemRole.UNCLASSIFIED):
        scope, basis = Product.item_role == int(item_role), "item_role"
    else:
        return empty
    codes = [code for (code,) in db.query(Product.code).filter(scope).all()]
    #  Mã đã có ở MỌI phân loại cũng phải nhảy qua: mã là duy nhất cả bảng.
    first = pick_next_code(codes, set())
    if first is None:
        return empty
    prefix = _PREFIX_NUMBER_RE.fullmatch(first).group(1)
    taken = {(code or "").upper() for (code,) in db.query(Product.code).filter(Product.code.like(f"{prefix}%")).all()}
    picked: list[str] = []
    while len(picked) < count and (code := pick_next_code([*codes, *picked], taken)):
        picked.append(code)
    return {"code": picked[0], "codes": picked, "prefix": prefix, "basis": basis} if picked else empty

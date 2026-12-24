"""Dựng `tab_product.search_text` (duoc-CR-809): chuỗi tìm kiếm đã bỏ dấu, chữ thường. Thuần stdlib + `core/text_fold`."""
from app.core.text_fold import fold

SEARCH_TEXT_MAX = 1200   # khớp String(1200) của cột


def build_product_search_text(code: str | None, name: str | None, trade_name: str | None,
                             invoice_name: str | None, hh_code: str | None, hh_name: str | None,
                             barcode: str | None = None) -> str:
    """Nối các phần khác rỗng, bỏ dấu, gộp khoảng trắng, cắt ở 1.200 ký tự."""
    parts = [p for p in (code, name, trade_name, invoice_name, hh_code, hh_name, barcode) if p and p.strip()]
    return " ".join(fold(" ".join(parts)).split())[:SEARCH_TEXT_MAX]


def fold_search_keyword(keyword: str | None) -> str:
    """Chữ người dùng gõ ở ô tìm, đưa về cùng dạng với `search_text` (bỏ dấu, chữ thường, gộp khoảng trắng)."""
    return " ".join(fold(keyword or "").split())

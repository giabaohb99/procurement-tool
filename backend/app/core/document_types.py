# Loại chứng từ (CỐ ĐỊNH trong code). value = lưu DB, label = hiển thị.
# Dùng cho đính kèm theo loại ở Đơn mua hàng và toàn chuỗi chứng từ.
DOCUMENT_TYPES = [
    {"value": "quotation", "label": "Báo giá"},
    {"value": "contract", "label": "Hợp đồng / Phụ lục"},
    {"value": "signed_po", "label": "Đơn đặt hàng (PO ký)"},
    {"value": "vat_invoice", "label": "Hóa đơn GTGT"},
    {"value": "delivery_note", "label": "Biên bản giao nhận / Phiếu giao hàng"},
    {"value": "acceptance_report", "label": "Biên bản nghiệm thu"},
    {"value": "goods_receipt", "label": "Phiếu nhập kho"},
    {"value": "payment_document", "label": "Chứng từ thanh toán"},
    {"value": "co_cq", "label": "CO/CQ (Chứng nhận xuất xứ / chất lượng)"},
    # Duyệt dấu: chứng từ CÓ CHỮ KÝ SỐNG mà NSYC đính kèm để Văn thư đối chiếu. Thiếu value
    # này thì mọi lần tải tệp (ảnh/PDF/Word/Excel) cho phiếu đóng dấu bị 400 "loại chứng từ
    # không hợp lệ" — chính là lỗi không upload được ở Duyệt dấu.
    {"value": "signed_doc", "label": "Chứng từ đã ký"},
    {"value": "other", "label": "Khác"},
]

# Loại riêng của tệp trên trang sản phẩm: chỉ hiện và chỉ nhận ở hai mục tệp của mã, không lẫn sang chứng từ mua hàng.
PRODUCT_FILE_TYPES = [
    {"value": "product_design", "label": "Tệp thiết kế"},
    {"value": "product_certification", "label": "Tệp chứng nhận"},
]
PRODUCT_FILE_ENTITIES = ("product_artwork", "product_certificate")

DOC_TYPE_LABEL = {t["value"]: t["label"] for t in DOCUMENT_TYPES + PRODUCT_FILE_TYPES}


def get_document_types(entity: str = "") -> list[dict]:
    """Danh sách loại được chọn cho một loại bản ghi; mục tệp của sản phẩm có thêm hai loại riêng, xếp đầu."""
    return PRODUCT_FILE_TYPES + DOCUMENT_TYPES if entity in PRODUCT_FILE_ENTITIES else DOCUMENT_TYPES

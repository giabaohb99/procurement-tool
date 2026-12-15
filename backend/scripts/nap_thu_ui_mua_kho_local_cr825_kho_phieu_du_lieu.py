"""Bảng dữ liệu của bước phiếu kho thử (xem `..._kho_phieu.py`).

Phiếu: `type` 1 nhập / 2 xuất / 3 chuyển; `sub` mã kho con; dòng `(mã sản phẩm, số lượng, tình trạng 1 thường / 2 lỗi / 3 thu hồi / 4 chờ kiểm[, khóa lô])`.
Kho con: A1 nguyên liệu, A2 bao bì, A3 bán thành phẩm, A4 thành phẩm, AQ chờ kiểm, AL lỗi; B1 thành phẩm thương mại; C1 / C2 của công ty IDA.
"""
T = "THUUI-"
# (khóa lô, mã sản phẩm, số lô, ngày sản xuất, hạn dùng)
LOTS = (
    ("NL1A", T + "NL1", "NL1-2611A", "2026-11-03", "2027-11-02"),
    ("NL1B", T + "NL1", "NL1-2612B", "2026-12-01", "2027-02-01"),
    ("NL2A", T + "NL2", "NL2-2610A", "2026-10-15", "2028-10-14"),
    ("TP1A", T + "TP1", "TP1-2612A", "2026-12-02", "2028-12-01"),
)


def _d(key, type_, reason, sub, date, lines, to=None):
    return {"key": key, "type": type_, "reason": reason, "sub": sub, "date": date, "lines": lines, "to": to}


DOCS = [
    _d("KHO-01", 1, "NHAP_DAU", "THUUIB1", "2026-01-05", [(T + "TP1", 12000, 1), (T + "TP2", 3000, 1), (T + "TP3", 800, 1),
                                                          (T + "TP4", 1500, 1), (T + "TP5", 700, 1), (T + "TP6", 400, 1)]),
    _d("KHO-02", 1, "NHAP_KHAC", "THUUIAQ", "2026-12-10", [(T + "TP1", 2000, 4), (T + "NL1", 300, 4), (T + "PK1", 5000, 4)]),
    _d("KHO-03", 1, "NHAP_KHAC", "THUUIAL", "2026-12-11", [(T + "TP1", 150, 2), (T + "TP2", 40, 2), (T + "PK1", 800, 2)]),
    _d("KHO-04", 1, "NHAP_KHAC", "THUUIA3", "2026-12-11", [(T + "BTP1", 120, 3)]),
    _d("KHO-05", 1, "NHAP_KHAC", "THUUIA1", "2026-12-12", [(T + "NL1", 600, 1, "NL1A"), (T + "NL1", 400, 1, "NL1B"), (T + "NL2", 250, 1, "NL2A")]),
    _d("KHO-06", 1, "NHAP_KHAC", "THUUIA4", "2026-12-12", [(T + "TP1", 4000, 1, "TP1A")]),
    _d("KHO-07", 2, "XUAT_KHAC", "THUUIA4", "2026-12-13", [(T + "TP1", 8000, 1)]),
    _d("KHO-08", 2, "XUAT_KHAC", "THUUIA2", "2026-12-13", [(T + "PK1", 50000, 1)]),
    _d("KHO-09", 2, "XUAT_KHAC", "THUUIA1", "2026-12-13", [(T + "NL1", 8000, 1)]),
    _d("KHO-10", 1, "NHAP_DAU", "THUUIC2", "2026-02-02", [(T + "PK1", 6000, 1), (T + "PK1", 300, 2)]),
    _d("KHO-11", 1, "NHAP_KHAC", "THUUIAQ", "2026-12-13", [(T + "NL2", 100, 1)]),
    _d("KHO-12", 2, "XUAT_KHAC", "THUUIAQ", "2026-12-14", [(T + "NL2", 100, 1)]),
    _d("KHO-13", 3, "CHUYEN_KHO", "THUUIA4", "2026-12-14", [(T + "TP1", 3000, 1)], to="THUUIB1"),
    # Mã thật có sẵn: đối chiếu hiển thị bình thường (mã này đã có lịch sử mua từ dữ liệu cũ, chỉ thiếu tồn)
    _d("KHO-14", 1, "NHAP_DAU", "THUUIA2", "2026-03-01", [("NAP0136", 50000, 1), ("COC0004", 12000, 1)]),
    _d("KHO-15", 1, "NHAP_KHAC", "THUUIAL", "2026-12-09", [("NAP0136", 800, 2)]),
    _d("KHO-16", 1, "NHAP_DAU", "THUUIA1", "2026-03-01", [("NLT0017", 250000, 1), ("NLT0015", 90000, 1)]),
    _d("KHO-17", 1, "NHAP_KHAC", "THUUIC2", "2026-03-02", [("COC0004", 3000, 1)]),
    _d("KHO-18", 1, "NHAP_DAU", "THUUIC1", "2026-03-02", [("NLT0015", 40000, 1)]),
]

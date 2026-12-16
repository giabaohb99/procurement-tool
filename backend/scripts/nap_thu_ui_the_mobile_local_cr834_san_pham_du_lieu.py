"""Bảng dữ liệu 30 mã thử của lô `THUUI2-` (xem `..._san_pham.py`): phủ mọi nhánh hiển thị của THẺ sản phẩm và các mục lưới / chip / chân thẻ.

Khóa `key` là phần sau `THUUI2-`. Loại mã: 0 chưa phân loại, 1 bao bì, 2 nguyên liệu, 3 bán thành phẩm, 4 thành phẩm. Phân loại (id `tab_item_group`):
8 NL (ép loại mã 2), 12 Nắp, 33 Chai Pet, 44 Nhãn giấy, 45 Nhãn Decal, 56 Thùng carton 5 lớp, 62 Màng co nhiệt, 67 tên rất dài (43 chữ), 70 NL Nhập khẩu, 72 Hàng sẵn kho ncc.
"""
from .nap_thu_ui_the_mobile_local_cr834_chung import BRAND as B, MARK, UNIT as U

LONG_NAME = (f"{MARK} Thuốc trừ sâu sinh học dạng nhũ dầu chứa hoạt chất kép đóng chai nhựa HDPE nắp seal an toàn có tem chống hàng giả " * 3)[:200]
LONG_SPECS = ("Quy cách đóng gói: chai 500 ml, 20 chai một thùng carton 5 lớp, kèm tem truy xuất nguồn gốc, hướng dẫn sử dụng, hạn dùng in trên nắp. "
              "Bảo quản nơi khô ráo, thoáng mát, tránh ánh nắng trực tiếp, xa tầm tay trẻ em và vật nuôi. Lắc kỹ trước khi dùng, không dùng chai đã rách nhãn.")[:255]
LONG_INVOICE = "Chế phẩm bảo vệ thực vật nhập khẩu đóng chai nhựa theo tiêu chuẩn cơ sở, dùng cho lúa, cây ăn trái, rau màu và cây công nghiệp các loại"


def P(key, name, role, unit, group=None, brand=None, **kw):
    """Một mã thử: tên được gắn nhãn `[THU UI 2]` trừ khi `raw=True` (tên dài đã gắn sẵn)."""
    full = name if kw.pop("raw", False) else f"{MARK} {name}"
    return {"key": key, "name": full, "role": role, "unit": U[unit], "group": group, "brand": B.get(brand) if brand else None, **kw}


PRODUCTS = [
    # Loại 0: chưa phân loại; không thương hiệu; ngưng hẳn kèm phân loại lạ
    P("U01", "Vật tư chưa phân loại", 0, "cai"),
    P("U02", "Hàng gửi kho nhà cung cấp chưa xếp loại", 0, "goi", 72, "AGRICARE", biz=3, note="nhà cung cấp ngừng giao mã này"),
    # Loại 1: bao bì, đủ trạng thái thiết kế 1 đến 6
    P("B01", "Chai nhựa PET 500 ml trắng trong", 1, "cai", 33, "DEGO", invoice="Chai PET 500 ml dùng cho thuốc BVTV", trade="Chai PET 500", specs="Cổ 28 mm, nặng 28 g",
      tax="3923", design=3, thumb=(30, 120, 200)),
    P("B02", "Nắp nhôm vặn 28 mm có seal", 1, "cai", 12, "IDA", biz=2, design=5, legal=1, note="tạm ngưng chờ in lại nắp", design_note="Sai màu logo, in lại lô nắp"),
    P("B03", LONG_NAME, 1, "cai", 67, None, raw=True, invoice=LONG_INVOICE, trade=LONG_INVOICE, specs=LONG_SPECS, design=1, design_note="Đang thiết kế lại bao bì theo mẫu mới của khách"),
    P("B04", "Thùng carton 5 lớp 12 chai", 1, "cai", 56, "AGRICARE", design=2, specs="Kích thước 40 x 30 x 25 cm"),
    P("B05", "Màng co nhiệt cuộn", 1, "cuon", 62, None, biz=3, design=6, stock=False, note="bỏ mã, dùng màng co mới", design_note="Bỏ thiết kế"),
    P("B06", "Nhãn decal 100 x 150", 1, "cuon", 45, "DEGO", design=4, shelf=365, specs="Giấy decal bóng, keo vĩnh viễn"),
    # Loại 2: nguyên liệu
    P("N01", "Hoạt chất Abamectin 95%", 2, "kg", 8, "DEGO", invoice="Abamectin kỹ thuật 95% (nhập khẩu)", specs="Dạng bột, đóng bao 25 kg", tax="2933", shelf=730, lot=True,
      hh=("HH-AB95", "Hoạt chất Abamectin 95%"), thumb=(190, 90, 40)),
    P("N02", "Phụ gia bám dính", 2, "kg", 8, "IDA", shelf=180, lot=True, specs="Dạng lỏng sệt"),
    P("N03", "Dung môi Xylen", 2, "lit", 70, None, shelf=30, lot=True, biz=2, note="chờ kiểm lại chất lượng dung môi"),
    P("N04", "Chất hoạt động bề mặt", 2, "kg", 8, "DEGO", shelf=730, legal=2),
    P("N05", "Chế phẩm sinh học vi sinh vật có ích Trichoderma dạng bột mật độ 10^9 CFU/g", 2, "kg", 8, "N2SBIO", shelf=180, lot=True, legal=1, note="thiếu giấy công bố hợp quy"),
    P("N06", "Phẩm màu", 2, "gram", 70, None),
    # Loại 3: bán thành phẩm
    P("S01", "Ruột thuốc Abamectin 3.6EC", 3, "lit", None, "DEGO", shelf=180, lot=True),
    P("S02", "Ruột phân bón lá hữu cơ", 3, "lit", None, "IDA", hh=("HH-RUOT2", "Ruột phân bón lá")),
    P("S03", "Ruột bột thấm nước WP", 3, "kg", None, None, biz=3, note="ngừng sản xuất ruột này"),
    # Loại 4: thành phẩm
    P("T01", "Thuốc trừ sâu Dego Abamectin 3.6EC chai 500 ml", 4, "chai", None, "DEGO", invoice="Thuốc BVTV Abamectin 3.6EC 500 ml", trade="Dego Abamectin", specs="Chai 500 ml",
      hh=("HH2101", "Thuốc trừ sâu Abamectin 3.6EC"), tax="3808", shelf=730, lot=True, design=4, legal=2, thumb=(40, 150, 90)),
    P("T02", "Phân bón lá IDA Grow chai 1 lít", 4, "chai", None, "IDA", trade="IDA Grow", shelf=730, lot=True, design=3, legal=1, note="thiếu giấy ủy quyền", thumb=(210, 160, 30)),
    P("T03", "Thuốc trừ cỏ can 5 lít", 4, "can", None, "DEGO", shelf=730, design=2, hh=("HH2150", "Thuốc trừ cỏ")),
    P("T04", "Thuốc trừ bệnh gói 20 g", 4, "goi", None, "AGRICARE", shelf=180, legal=2, design_note="Gói dán nhãn tiếng Anh cho xuất khẩu"),
    P("T05", "Chế phẩm sinh học Bamboo Bio bao 1 kg", 4, "bao", None, "BAMBOO", shelf=180, specs="Bao 1 kg"),
    P("T06", "Thuốc dưỡng thuần thùng 20 lít", 4, "thung", None, "DRXANH", stock=False),
    P("T07", LONG_NAME, 4, "chai", None, "PEST", raw=True, invoice=LONG_INVOICE, trade=LONG_INVOICE, specs=LONG_SPECS, hh=("HH2199", LONG_INVOICE[:120]), tax="3808", shelf=730,
      lot=True, thumb=(120, 60, 160)),
    P("T08", "Mẫu X", 4, "chai", None, None, biz=2, note="tạm ngưng chờ mẫu mới"),
    P("T09", "Thành phẩm chưa có định mức (bản nháp trống)", 4, "chai", None, "DEGO"),
    P("T10", "Thành phẩm định mức một dòng ruột", 4, "chai", None, "DEGO"),
    P("T11", "Thành phẩm định mức tám dòng ghim bản ruột", 4, "chai", None, "IDA"),
    P("T12", "Thành phẩm định mức nhiều bản, có bản nháp", 4, "chai", None, "DEGO", shelf=730),
    P("T13", "Thành phẩm định mức ba mươi hai dòng đủ vai", 4, "chai", None, "DEGO", lot=True, shelf=730),
]

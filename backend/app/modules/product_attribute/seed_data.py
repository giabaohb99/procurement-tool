"""Bộ dữ liệu ban đầu của thuộc tính (duoc-CR-811): 15 thuộc tính hệ thống, 31 lựa chọn, bộ ô theo họ tên phân loại.

Chép từ `doc/erp/san-xuat/san-pham/du-lieu/mau-san-pham.json` (khối `attributes`, `item_group_attributes`), BỎ `khoang_dung_tich` (ví dụ do
người dùng tự tạo, `is_system = false`) vì `seed_prod` cam kết không nạp dữ liệu mẫu. Thuần dữ liệu, không import model.

Thêm thuộc tính / lựa chọn / bộ ô mới vào đây thì TĂNG `SEED_VERSION` (hàm nạp chạy một lần cho mỗi phiên bản, nên người dùng đã bỏ gì
thì lần deploy sau không dựng lại).
"""
from typing import NamedTuple

SEED_VERSION = 1
SEED_VERSION_KEY = "product_attribute_seed_version"   # khóa trong `tab_setting`


class SeedAttribute(NamedTuple):
    code: str
    name: str
    data_type: int
    unit_name: str                     # tên đơn vị gốc, "" là số đếm / không có đơn vị
    options: tuple[tuple[str, str], ...]   # (mã, nhãn)


SEED_ATTRIBUTES: tuple[SeedAttribute, ...] = (
    SeedAttribute('chat_lieu', 'Chất liệu', 4, '',
                  (('hdpe', 'HDPE'), ('pet', 'PET'), ('nhom', 'Nhôm'), ('giay_can_bong', 'Giấy cán bóng'), ('decal_bong', 'Decal bóng'), ('carton', 'Carton'))),
    SeedAttribute('hinh_dang', 'Hình dạng', 4, '',
                  (('tron', 'Tròn'), ('vuong', 'Vuông'), ('det', 'Dẹt'))),
    SeedAttribute('co_chai', 'Cổ chai', 4, '',
                  (('35', '35'), ('43', '43'), ('45', '45'), ('50', '50'))),
    SeedAttribute('dung_tich', 'Dung tích', 2, 'ML',
                  ()),
    SeedAttribute('trong_luong', 'Trọng lượng', 2, 'Gram',
                  ()),
    SeedAttribute('mau_sac', 'Màu sắc', 4, '',
                  (('trang', 'Trắng'), ('vang', 'Vàng'), ('xanh_la', 'Xanh lá'), ('do', 'Đỏ'), ('cam', 'Cam'))),
    SeedAttribute('ganty', 'Có ganty', 6, '',
                  ()),
    SeedAttribute('dai', 'Dài', 2, 'mm',
                  ()),
    SeedAttribute('rong', 'Rộng', 2, 'mm',
                  ()),
    SeedAttribute('cao', 'Cao', 2, 'mm',
                  ()),
    SeedAttribute('mep_dan', 'Mép dán', 2, 'mm',
                  ()),
    SeedAttribute('so_chai_mot_thung', 'Số chai một thùng', 2, '',
                  ()),
    SeedAttribute('dong_san_pham', 'Dòng sản phẩm', 4, '',
                  (('thuoc_tru_benh', 'Thuốc trừ bệnh'), ('thuoc_tru_sau', 'Thuốc trừ sâu'), ('phan_bon', 'Phân bón'))),
    SeedAttribute('dang_ruot', 'Dạng ruột', 4, '',
                  (('nuoc', 'Nước'), ('bot', 'Bột'), ('hat', 'Hạt'), ('com', 'Cốm'), ('sua', 'Sữa'))),
    SeedAttribute('mau_ruot', 'Màu ruột', 4, '',
                  (('vang', 'Vàng'), ('trang_nga', 'Trắng ngà'), ('tim', 'Tím'), ('nau_den', 'Nâu đen'), ('xanh', 'Xanh'))),
)

#  Nhóm hiển thị theo thứ tự (duoc-CR-895). Migration `attrsec895` giữ một bản chụp của bảng này.
SECTION_ATTRIBUTE_CODES: dict[str, tuple[str, ...]] = {
    'Chung': ('dong_san_pham',),
    'Đặc điểm': ('chat_lieu', 'hinh_dang', 'mau_sac', 'co_chai', 'ganty', 'dang_ruot', 'mau_ruot'),
    'Kích thước': ('dung_tich', 'trong_luong', 'dai', 'rong', 'cao', 'mep_dan'),
    'Đóng gói': ('so_chai_mot_thung',),
}

#  Bộ ô gán theo HỌ TÊN phân loại (plan P2 quyết 11): phân loại thật rải thành nhiều nhóm nhỏ (Chai Pet, Chai Hdpe...), không có nhóm
#  tên đúng `Chai`. Tên phân loại (đã bỏ dấu, chữ thường) bằng họ hoặc bắt đầu bằng "<họ> " thì nhận bộ ô của họ đó.
FAMILY_ATTRIBUTE_CODES: dict[str, tuple[str, ...]] = {
    'Chai': ('chat_lieu', 'hinh_dang', 'co_chai', 'dung_tich', 'trong_luong', 'mau_sac', 'ganty'),
    'Nắp': ('chat_lieu', 'co_chai', 'mau_sac', 'ganty'),
    'Nhãn': ('chat_lieu', 'dai', 'rong', 'mep_dan'),
    'Thùng': ('dai', 'rong', 'cao', 'so_chai_mot_thung', 'co_chai', 'dung_tich', 'mau_sac'),
    'Thành phẩm': ('dong_san_pham', 'dang_ruot', 'mau_ruot'),
}

"""Nạp loại mã, thuộc tính, bộ thuộc tính theo loại cho danh mục mã hàng sản xuất; gắn loại mã cho mã đang có theo tiền tố.

QLSX đợt đầu, kế hoạch 261128 P1. Nguồn quy tắc: QT khai báo sản xuất 09.07 (sheet 2. QT KHAI BÁO SX) và sheet Admin của
DRIVE ĐẦU VÀO SX (danh sách màu, hình dạng, dạng NL/BTP, độ trong, phân loại, dòng V, ĐVT).

Chạy lại bao nhiêu lần cũng được:
- loại mã, thuộc tính, giá trị chọn: chỉ THÊM cái còn thiếu (theo mã / theo giá trị), không sửa cái quản trị đã đổi trên màn;
- bộ thuộc tính của loại: chỉ khai cho loại CHƯA có thuộc tính nào (loại quản trị đã chỉnh thì để yên);
- gắn loại mã: chỉ đụng mã có `code_type_id = 0`, khớp khi phần chữ đầu mã TRÙNG KHÍT tiền tố (NAP0001 → NAP, không → NA).

    docker compose exec -T api python scripts/nap_loai_ma_san_xuat.py            # chạy thử, không ghi
    docker compose exec -T api python scripts/nap_loai_ma_san_xuat.py --apply    # ghi thật
"""
import re
import sys
from collections import Counter
from datetime import date

sys.path.insert(0, ".")

from app.core import all_models  # noqa: F401,E402
from app.core.database import SessionLocal  # noqa: E402
from app.core.item_master_codes import AttributeDataType as T, ItemCodeRule as R, ItemKind as K  # noqa: E402
from app.modules.item_master.model import (Attribute, AttributeOption, CodeTypeAttribute,  # noqa: E402
                                           ItemCodeType)
from app.modules.product.model import Product  # noqa: E402

MAU = ["Trắng", "Trắng trong", "Đen", "Xám", "Đỏ", "Cam", "Vàng", "Hồng", "Xanh dương", "Xanh lá", "Tím"]

# (mã, tên, kiểu, đơn vị, [giá trị chọn (giá trị, mã viết tắt)])
ATTRIBUTES = [
    ("co_chai", "Cổ chai", T.NUMBER, "mm", []),
    ("the_tich", "Thể tích / khối lượng chứa", T.NUMBER, "", []),
    ("don_vi_the_tich", "Đơn vị thể tích", T.SELECT, "", [("ml", ""), ("L", ""), ("g", ""), ("kg", "")]),
    ("trong_luong", "Trọng lượng vật tư", T.NUMBER, "g", []),
    ("mau", "Màu", T.SELECT, "", [(m, "") for m in MAU]),
    ("nhan_dien_rieng", "Nhận diện riêng", T.TEXT, "", []),
    ("chat_lieu", "Chất liệu", T.SELECT, "", [("HDPE", "H"), ("PET", "P"), ("PAPE", "E"), ("PP", ""), ("Nhôm", "N"),
                                               ("Giấy", ""), ("Decal", ""), ("Carton", ""), ("PE", ""), ("PA", "")]),
    ("hinh_dang", "Hình dạng", T.SELECT, "", [("Tròn", "T"), ("Vuông", "V"), ("Tam giác", "G")]),
    ("kich_thuoc_nhan", "Kích thước nhãn (gồm mép dán)", T.TEXT, "cm", []),
    ("thuong_hieu", "Khách hàng / thương hiệu", T.TEXT, "", []),
    ("ncc_gc_nhan", "NCC gia công nhận vật tư", T.TEXT, "", []),
    ("so_nhan_tren_thung", "Số nhãn dán trên thùng", T.NUMBER, "", []),
    ("quy_cach_sp", "Quy cách sản phẩm (tham khảo)", T.TEXT, "", []),
    ("quy_cach_hop", "Quy cách hộp", T.TEXT, "", []),
    ("kich_thuoc_phu_bi", "Kích thước phủ bì (D x R x C)", T.TEXT, "cm", []),
    ("kich_thuoc_lot_long", "Kích thước lọt lòng (D x R x C)", T.TEXT, "cm", []),
    ("so_lop", "Số lớp", T.NUMBER, "", []),
    ("can_mang", "Cán màng", T.BOOL, "", []),
    ("ham_luong", "Hàm lượng", T.NUMBER, "", []),
    ("don_vi_ham_luong", "Đơn vị hàm lượng", T.SELECT, "", [("%", ""), ("g/l", ""), ("g/kg", "")]),
    ("hoat_chat", "Hoạt chất", T.TEXT, "", []),
    ("so_cas", "Số CAS", T.TEXT, "", []),
    ("xuat_xu", "Xuất xứ", T.TEXT, "", []),
    ("dang", "Dạng", T.SELECT, "", [("Viên", ""), ("Cốm", ""), ("Bột", ""), ("Gel", ""), ("Lỏng", "")]),
    ("phan_loai_sp", "Phân loại sản phẩm", T.SELECT, "", [("Thuốc trừ sâu", ""), ("Thuốc trừ bệnh", ""),
                                                          ("Thuốc trừ cỏ", ""), ("Thuốc diệt ốc", ""),
                                                          ("Phân bón", ""), ("Nguyên liệu", "")]),
    ("dong_v", "Dòng V", T.SELECT, "", [(f"V{i}", f"V{i}") for i in range(1, 7)]),
    ("dang_quy_dinh", "Dạng theo quy định (EC, SC, WP...)", T.TEXT, "", []),
    ("do_trong", "Độ trong", T.SELECT, "", [("Đục", ""), ("Trong", "")]),
    ("ty_trong", "Tỷ trọng", T.NUMBER, "", []),
    ("thanh_phan", "Thành phần", T.TEXT, "", []),
    ("ma_cong_thuc_lab", "Mã công thức Lab", T.TEXT, "", []),
    ("ncc", "Nhà cung cấp", T.TEXT, "", []),
    ("dai_the_tich", "Dải thể tích theo bảng giá NCC", T.TEXT, "", []),
    #  Trang hàng hóa thành phẩm (kế hoạch 261207, 08/12/2026): các cột của sổ Quản lý nhãn mác (DANH SÁCH TỔNG) và BĐM TP
    #  mà trang sản phẩm chưa có ô riêng. Xem bảng "Thông tin có trên trang Sản phẩm" ở bộ câu hỏi vòng 2.
    ("cty_phan_phoi", "Công ty phân phối", T.TEXT, "", []),
    ("dai_dien_phap_ly", "Đại diện pháp lý / hóa đơn", T.TEXT, "", []),
    ("dong_san_pham", "Dòng sản phẩm", T.TEXT, "", []),
    ("ten_dang_ky", "Tên đăng ký", T.TEXT, "", []),
    ("ten_nhan_hieu", "Tên nhãn hiệu (NB)", T.TEXT, "", []),
    ("cty_nhan_hoa_don", "Công ty nhận hóa đơn (đầu vào)", T.TEXT, "", []),
    ("ncc_san_xuat", "NCC sản xuất", T.TEXT, "", []),
    ("quy_cach_hang_hoa", "Quy cách sản phẩm", T.TEXT, "", []),
    ("quy_cach_bao", "Quy cách bao", T.TEXT, "", []),
    ("trong_luong_sp", "Trọng lượng", T.NUMBER, "g", []),
    ("the_tich_quy_doi", "Thể tích quy đổi", T.NUMBER, "g/ml", []),
    ("the_tich_tren_nhan", "Thể tích trên nhãn", T.TEXT, "", []),
    ("ma_sp_goc", "Mã SP gốc", T.TEXT, "", []),
    ("ma_btp_ruot", "Mã BTP ruột", T.TEXT, "", []),
    ("ma_bdm_tp", "Mã BĐM thành phẩm", T.TEXT, "", []),
    ("bdm_da_duyet", "Đã duyệt BĐM", T.BOOL, "", []),
    ("ngay_duyet_bdm", "Ngày duyệt BĐM", T.DATE, "", []),
    ("luu_y_sp", "Lưu ý sản phẩm", T.TEXT, "", []),
]

# Bộ thuộc tính: (mã thuộc tính, bắt buộc, định danh)
CHAI = [("co_chai", 1, 1), ("the_tich", 1, 1), ("don_vi_the_tich", 1, 1), ("trong_luong", 0, 1), ("mau", 1, 1),
        ("nhan_dien_rieng", 0, 1), ("kich_thuoc_nhan", 0, 0)]
CHUA_KHAC = [("chat_lieu", 1, 1), ("hinh_dang", 0, 1), ("the_tich", 1, 1), ("don_vi_the_tich", 1, 1),
             ("trong_luong", 0, 1), ("mau", 0, 1), ("nhan_dien_rieng", 0, 1)]
NHAN = [("kich_thuoc_nhan", 0, 0), ("thuong_hieu", 0, 0), ("ncc_gc_nhan", 0, 0)]
THUNG = [("kich_thuoc_phu_bi", 1, 1), ("kich_thuoc_lot_long", 0, 0), ("so_lop", 1, 1), ("can_mang", 0, 0),
         ("mau", 0, 1), ("quy_cach_sp", 0, 1), ("trong_luong", 0, 0), ("thuong_hieu", 0, 0)]
NL = [("hoat_chat", 1, 1), ("ham_luong", 1, 1), ("don_vi_ham_luong", 1, 1), ("dang", 0, 0), ("mau", 0, 0),
      ("so_cas", 0, 0), ("xuat_xu", 0, 0), ("phan_loai_sp", 0, 0)]
BTP = [("phan_loai_sp", 1, 0), ("thanh_phan", 1, 1), ("dong_v", 0, 1), ("mau", 0, 1), ("dang", 0, 1),
       ("dang_quy_dinh", 0, 1), ("do_trong", 0, 0), ("ty_trong", 0, 0), ("ma_cong_thuc_lab", 0, 0)]
PHI = [("ncc", 1, 1), ("dai_the_tich", 0, 1)]
#  Hàng hóa thành phẩm: (mã thuộc tính, bắt buộc, định danh, nhóm hiển thị). Ô đã có sẵn trên trang thì không lặp lại ở đây:
#  Mã, Tên, Tên pháp lý, Tên trên hóa đơn, Phân loại / Nhóm VTHH, Trạng thái (= Tình trạng SP), ĐVT chính, Tồn tối thiểu, Mô tả.
#  Mã chai / nhãn / thùng / nắp và Quy cách thùng lấy từ Định mức bao bì (khối Bao bì và định mức), tồn kho lấy từ sổ tồn.
HH_DINH_DANH, HH_PHAP_LY, HH_QUY_CACH, HH_DINH_MUC, HH_GHI_CHU = (
    "Định danh", "Thương hiệu và pháp lý", "Quy cách và đơn vị", "Định mức", "Ghi chú")
HH = [("the_tich", 0, 0, HH_DINH_DANH), ("don_vi_the_tich", 0, 0, HH_DINH_DANH),
      ("thuong_hieu", 0, 0, HH_PHAP_LY), ("cty_phan_phoi", 0, 0, HH_PHAP_LY), ("dai_dien_phap_ly", 0, 0, HH_PHAP_LY),
      ("dong_san_pham", 0, 0, HH_PHAP_LY), ("ten_dang_ky", 0, 0, HH_PHAP_LY), ("hoat_chat", 0, 0, HH_PHAP_LY),
      ("ten_nhan_hieu", 0, 0, HH_PHAP_LY), ("cty_nhan_hoa_don", 0, 0, HH_PHAP_LY), ("ncc_san_xuat", 0, 0, HH_PHAP_LY),
      ("quy_cach_hang_hoa", 0, 0, HH_QUY_CACH), ("quy_cach_bao", 0, 0, HH_QUY_CACH), ("trong_luong_sp", 0, 0, HH_QUY_CACH),
      ("the_tich_quy_doi", 0, 0, HH_QUY_CACH), ("the_tich_tren_nhan", 0, 0, HH_QUY_CACH),
      ("ma_sp_goc", 0, 0, HH_DINH_MUC), ("mau", 0, 0, HH_DINH_MUC), ("ma_btp_ruot", 0, 0, HH_DINH_MUC),
      ("ma_bdm_tp", 0, 0, HH_DINH_MUC), ("bdm_da_duyet", 0, 0, HH_DINH_MUC), ("ngay_duyet_bdm", 0, 0, HH_DINH_MUC),
      ("luu_y_sp", 0, 0, HH_GHI_CHU)]

# (tiền tố, tên, nhóm, quy tắc, số chữ số, mẫu tên, bộ thuộc tính)
CODE_TYPES = [
    ("NLNK", "Nguyên liệu nhập khẩu", K.RAW_MATERIAL, R.SEQUENCE, 4, "Nguyên liệu + tên + hàm lượng + đơn vị hàm lượng", NL),
    ("NLT", "Nguyên liệu kỹ thuật", K.RAW_MATERIAL, R.SEQUENCE, 4, "Nguyên liệu + tên + hàm lượng + đơn vị hàm lượng", NL),
    ("NA", "Nguyên liệu mã hóa", K.RAW_MATERIAL, R.SEQUENCE, 4, "Phụ gia + mã NL", NL),
    ("BTPR", "Bán thành phẩm ruột", K.SEMI_FINISHED, R.SEQUENCE, 4,
     "BTPR + loại + tên pháp lý + dòng V + dạng + màu + thành phần", BTP),
    ("BTPM", "Bán thành phẩm mua (dự kiến bỏ 2027)", K.SEMI_FINISHED, R.SEQUENCE, 4,
     "BTPM + loại + tên pháp lý + dòng V + dạng + màu + thành phần", BTP),
    ("BTPNK", "Bán thành phẩm nhập khẩu", K.SEMI_FINISHED, R.SEQUENCE, 4,
     "Tên pháp lý + thành phần hoạt chất + hàm lượng + đơn vị hàm lượng", BTP),
    ("BTPCT", "Bán thành phẩm cấu thành", K.SEMI_FINISHED, R.HH_SUFFIX, 4, "BTPCT + tên HH", BTP),
    ("CHT", "Chai HDPE tròn", K.PACKAGING, R.SEQUENCE, 4,
     "Chai + chất liệu + hình dạng + cổ + size cổ + thể tích + (trọng lượng g) + màu + (nhận diện riêng)", CHAI),
    ("CHV", "Chai HDPE vuông", K.PACKAGING, R.SEQUENCE, 4, "như chai", CHAI),
    ("CPT", "Chai PET tròn", K.PACKAGING, R.SEQUENCE, 4, "như chai", CHAI),
    ("CPV", "Chai PET vuông", K.PACKAGING, R.SEQUENCE, 4, "như chai", CHAI),
    ("CET", "Chai PAPE tròn", K.PACKAGING, R.SEQUENCE, 4, "như chai", CHAI),
    ("CEV", "Chai PAPE vuông", K.PACKAGING, R.SEQUENCE, 4, "như chai", CHAI),
    ("CNT", "Chai nhôm tròn", K.PACKAGING, R.SEQUENCE, 4, "như chai", CHAI),
    ("NAP", "Nắp chai, can, xô", K.PACKAGING, R.SEQUENCE, 4,
     "Nắp + chất liệu + cổ + size cổ + (trọng lượng g) + màu + logo + chữ trên logo + granty", CHUA_KHAC),
    ("COC", "Cốc đong", K.PACKAGING, R.SEQUENCE, 4, "Cốc đong + cổ + size cổ + thể tích + màu + nhận diện riêng", CHUA_KHAC),
    ("SEAL", "Seal nhiệt", K.PACKAGING, R.SEQUENCE, 4, "Seal nhiệt + chất liệu chai + cổ + size cổ + có in", CHUA_KHAC),
    ("XOT", "Xô trắng", K.PACKAGING, R.SEQUENCE, 4,
     "Xô + chất liệu + hình dạng + thể tích + đơn vị + (trọng lượng g) + màu + nhận diện riêng", CHUA_KHAC),
    ("CAN", "Can", K.PACKAGING, R.SEQUENCE, 4, "Can + chất liệu + hình dạng + thể tích + đơn vị + (trọng lượng g) + màu", CHUA_KHAC),
    ("LON", "Lon", K.PACKAGING, R.SEQUENCE, 4, "Lon + chất liệu + hình dạng + thể tích + đơn vị + (trọng lượng g) + màu", CHUA_KHAC),
    ("NHG", "Nhãn giấy", K.PACKAGING, R.HH_SUFFIX, 4, "Nhãn + tên hàng hóa thành phẩm đầy đủ", NHAN),
    ("NHD", "Nhãn decal", K.PACKAGING, R.HH_SUFFIX, 4, "Nhãn + tên hàng hóa thành phẩm đầy đủ", NHAN),
    ("NTG", "Túi giấy", K.PACKAGING, R.HH_SUFFIX, 4, "Túi + tên hàng hóa thành phẩm đầy đủ", NHAN),
    ("NTN", "Túi nhôm", K.PACKAGING, R.HH_SUFFIX, 4, "Túi + tên hàng hóa thành phẩm đầy đủ", NHAN),
    ("NHP", "Nhãn phụ", K.PACKAGING, R.HH_SUFFIX, 4, "Nhãn phụ + tên hàng hóa thành phẩm", NHAN),
    ("NDT", "Nhãn dán thùng", K.PACKAGING, R.HH_SUFFIX, 4, "Nhãn thùng + tên hàng hóa - số nhãn cần dán trên thùng",
     [("kich_thuoc_nhan", 0, 0), ("so_nhan_tren_thung", 0, 0)]),
    ("HOP", "Hộp", K.PACKAGING, R.HH_SUFFIX, 4, "Hộp + tên hàng hóa - quy cách hộp (hộp dùng chung: Hộp dùng chung + ...)",
     [("quy_cach_hop", 0, 1), ("kich_thuoc_phu_bi", 0, 1), ("thuong_hieu", 0, 0)]),
    ("THC", "Thùng dùng chung", K.PACKAGING, R.SEQUENCE, 4,
     "Thùng dùng chung + chai/túi gói + chất liệu + hình dạng + thể tích x quy cách thùng + (D x R x C x độ dày cm) + màu", THUNG),
    ("THI", "Thùng IDA", K.PACKAGING, R.SEQUENCE, 4,
     "Thùng IDA + chai/túi gói + chất liệu + hình dạng + thể tích x quy cách thùng + (D x R x C x độ dày cm) + màu", THUNG),
    ("BAO", "Bao", K.PACKAGING, R.SEQUENCE, 4, "", CHUA_KHAC),
    ("TEM", "Tem", K.PACKAGING, R.SEQUENCE, 4, "", [("kich_thuoc_nhan", 0, 1), ("nhan_dien_rieng", 0, 1)]),
    ("TUI", "Túi khác", K.PACKAGING, R.SEQUENCE, 4, "", CHUA_KHAC),
    ("HH", "Hàng hóa thành phẩm", K.FINISHED_GOOD, R.MANUAL, 4,
     "Thương hiệu - mã đơn vị xuất HĐ - mã hàng - khách hàng - nhãn hiệu - quy cách SP - quy cách thùng", HH),
    ("CPNK", "Chi phí nhập khẩu", K.COST, R.SEQUENCE, 4, "Tổng chi phí nhập khẩu", []),
    ("PPT", "Phí gia công phối trộn", K.COST, R.SEQUENCE, 4,
     "Phí gia công phối trộn + tên NCC + thuốc/phân + tên pháp lý + dòng V", PHI),
    ("PĐG", "Phí gia công sang chai đóng gói", K.COST, R.SEQUENCE, 4,
     "Phí sang chai đóng gói + tên NCC + loại VTBB + quy cách theo bảng giá NCC", PHI),
]

#  HH để nhập tay: mã HH thật (HH4611...) nằm ở sổ Quản lý nhãn mác, chưa có trên ERP; gợi ý số chạy lúc này sẽ cấp trùng.
#  Đổi sang SEQUENCE sau khi nạp sổ nhãn mác (câu 1: ai là chủ danh mục HH).

#  Hạn tạo mã MỚI theo loại (câu 12, chốt 30/11/2026): BTPM dự kiến bỏ năm 2027 → còn tạo tới hết 31/12/2026.
CREATE_UNTIL = {"BTPM": date(2026, 12, 31)}

LEAD = re.compile(r"^[A-Za-zĐđ]+")


def main(apply: bool) -> None:
    db = SessionLocal()
    try:
        attrs = {a.code: a for a in db.query(Attribute).all()}
        added_attr = added_opt = 0
        for order, (code, name, dtype, unit, options) in enumerate(ATTRIBUTES, start=1):
            a = attrs.get(code)
            if a is None:
                a = Attribute(code=code, name=name, data_type=int(dtype), unit_label=unit, sort_order=order * 10)
                db.add(a)
                db.flush()
                attrs[code] = a
                added_attr += 1
            have = {o.value for o in db.query(AttributeOption).filter(AttributeOption.attribute_id == a.id).all()}
            for i, (val, short) in enumerate(options, start=1):
                if val not in have:
                    db.add(AttributeOption(attribute_id=a.id, value=val, short_code=short, sort_order=i * 10))
                    added_opt += 1

        types = {t.code: t for t in db.query(ItemCodeType).all()}
        added_type = linked = 0
        for order, (code, name, kind, rule, width, pattern, attr_set) in enumerate(CODE_TYPES, start=1):
            t = types.get(code)
            if t is None:
                t = ItemCodeType(code=code, name=name, item_kind=int(kind), code_rule=int(rule), number_width=width,
                                 is_stocked=kind != K.COST, name_pattern=pattern[:255], sort_order=order * 10, note="")
                db.add(t)
                db.flush()
                types[code] = t
                added_type += 1
            if attr_set and not db.query(CodeTypeAttribute.id).filter(CodeTypeAttribute.code_type_id == t.id).first():
                for i, (acode, req, ident, *section) in enumerate(attr_set, start=1):
                    db.add(CodeTypeAttribute(code_type_id=t.id, attribute_id=attrs[acode].id, is_required=bool(req),
                                             is_identity=bool(ident), sort_order=i * 10,
                                             section=section[0] if section else ""))
                    linked += 1

        #  Hạn tạo mã mới (câu 12, chốt 30/11/2026). Chỉ gắn khi ô hạn còn trống — quản trị đã sửa trên màn thì để yên.
        set_until = []
        for code, until in CREATE_UNTIL.items():
            t = types.get(code)
            if t is not None and t.create_until is None:
                t.create_until = until
                set_until.append(f"{code} → {until:%d/%m/%Y}")

        by_code = {code: t.id for code, t in types.items()}
        hits: Counter = Counter()
        unmatched: Counter = Counter()
        for p in db.query(Product).filter(Product.code_type_id == 0).all():
            m = LEAD.match(p.code or "")
            tid = by_code.get(m.group(0).upper()) if m else None
            if tid:
                p.code_type_id = tid
                hits[m.group(0).upper()] += 1
            else:
                unmatched[m.group(0) if m else "(không chữ)"] += 1

        print(f"Thuộc tính thêm: {added_attr} · giá trị chọn thêm: {added_opt} · loại mã thêm: {added_type} · "
              f"dòng bộ thuộc tính thêm: {linked}")
        print(f"Gắn hạn tạo mã mới: {set_until or 'không có'}")
        print(f"Gắn loại mã cho {sum(hits.values())} mã: {dict(hits.most_common())}")
        print(f"Chưa gắn được {sum(unmatched.values())} mã (tiền tố chưa có loại): {dict(unmatched.most_common(20))}")
        if apply:
            db.commit()
            print("ĐÃ GHI.")
        else:
            db.rollback()
            print("Chạy thử, chưa ghi gì. Thêm --apply để ghi.")
    finally:
        db.close()


if __name__ == "__main__":
    main("--apply" in sys.argv)

"""Nạp 23 loại giao dịch kho của DRIVE ĐẦU VÀO SX › sheet Admin (kế hoạch 261128 P3; tạm chốt A3 ngày 30/11/2026) và 2 loại
chuyển công ty (chốt 01/12/2026).

Danh sách chép tay từ ba cột Nhập / Xuất ngoài / Xuất kho theo đơn hàng của sheet Admin (chỉ tên và diễn giải, không có dữ liệu
nội bộ). Có rồi thì để yên — quản trị sửa được trên màn Loại giao dịch kho nên script không ghi đè. Chạy lại bao nhiêu lần cũng được.

    docker compose exec -T api python scripts/nap_loai_giao_dich_kho.py
"""
import sys

sys.path.insert(0, ".")

from app.core import all_models  # noqa: F401,E402
from app.core.database import SessionLocal  # noqa: E402
from app.core.stock_codes import StockBucket as B, StockDirection as D, StockTxnGroup as G  # noqa: E402
from app.modules.stock_doc.model import StockTxnType  # noqa: E402

SOURCE = "DRIVE ĐẦU VÀO SX › Admin"
NL_BTP = "NL/BTP"

#  (mã, tên, chiều, nhóm tồn, nhóm, cờ, phạm vi, diễn giải)
TYPES = [
    ("NHAP_MUA", "Nhập mua", D.IN, B.ACTUAL, G.RECEIPT, {}, "", "Mua NL/BTP, VTBB đã kiểm duyệt hàng đúng chất lượng"),
    ("NHAP_SAU_PHOI", "Nhập sau phối", D.IN, B.ACTUAL, G.RECEIPT, {}, NL_BTP, "BTP sau khi đem NL đi phối BTP"),
    ("NHAP_CHUYEN_KHO", "Nhập chuyển kho", D.IN, B.ACTUAL, G.RECEIPT, {"is_transfer": True}, "",
     "Chuyển kho từ NCC GC này sang NCC GC khác (hệ tự sinh khi ghi sổ phiếu xuất chuyển kho)"),
    ("NHAP_CHO_TANG", "Nhập cho/tặng", D.IN, B.ACTUAL, G.RECEIPT, {}, "", "Nhận hàng cho tặng từ các NCC khác"),
    ("NHAP_TAM", "Nhập tạm", D.IN, B.TEMP, G.RECEIPT, {}, "", "Mua NL/BTP, VTBB chưa kiểm duyệt nhập tạm đợi xử lý"),
    ("NHAP_DO_THU", "Nhập đổ thu/ dư sau sản xuất", D.IN, B.ACTUAL, G.RECEIPT, {}, "",
     "VTBB, NL/BTP sau khi xuất sản xuất hoặc đổ thu lấy lại hàng"),
    ("NHAP_LOI", "Nhập lỗi/hư hỏng", D.IN, B.DEFECT, G.RECEIPT, {}, "", "VTBB, NL/BTP sau khi phát hiện hàng lỗi/hư hỏng"),
    ("NHAP_KHAC", "Nhập khác", D.IN, B.ACTUAL, G.RECEIPT, {}, "", "Phát sinh nhập khác không có trong các trường hợp còn lại"),
    ("NHAP_DAU_KY", "Nhập đầu kỳ", D.IN, B.ACTUAL, G.RECEIPT, {"is_opening": True}, "",
     "Chuyển hàng sử dụng được từ cuối kỳ sang đầu kỳ mới để theo dõi tồn"),
    ("NHAP_DAU_KY_LOI", "Nhập đầu kỳ lỗi", D.IN, B.DEFECT, G.RECEIPT, {"is_opening": True}, "",
     "Chuyển hàng không sử dụng được từ cuối kỳ sang đầu kỳ mới để theo dõi tồn"),
    ("XUAT_CHUYEN_KHO", "Xuất chuyển kho", D.OUT, B.ACTUAL, G.ISSUE_OTHER, {"is_transfer": True}, "",
     "Chuyển kho từ NCC GC này sang NCC GC khác"),
    ("XUAT_CHO_TANG", "Xuất cho/tặng", D.OUT, B.ACTUAL, G.ISSUE_OTHER, {}, "", "Xuất hàng cho tặng các NCC khác"),
    ("XUAT_MAU_THU", "Xuất mẫu thử", D.OUT, B.ACTUAL, G.ISSUE_OTHER, {}, "", "Xuất NL/BTP, VTBB để test thử hoặc làm mẫu"),
    ("XUAT_TAM", "Xuất tạm", D.OUT, B.TEMP, G.ISSUE_OTHER, {}, "", "Xuất NL/BTP, VTBB chưa kiểm duyệt xuất tạm đợi xử lý"),
    ("XUAT_XU_LY_LOI", "Xuất xử lý hàng lỗi/hư hỏng", D.OUT, B.DEFECT, G.ISSUE_OTHER, {}, "",
     "Xuất VTBB, NL/BTP sau khi phát hiện hàng lỗi/hư hỏng"),
    ("XUAT_HAO_HUT", "Xuất hao hụt / đổ bỏ", D.OUT, B.ACTUAL, G.ISSUE_OTHER, {"is_loss": True}, "",
     "Hao hụt trong mức cho phép khi đối chiếu tồn với NCC GC cuối tháng; đổ bỏ do sự cố đã tìm được nguyên nhân"),
    ("XUAT_KHAC", "Xuất khác", D.OUT, B.ACTUAL, G.ISSUE_OTHER, {}, "", "Phát sinh xuất khác không có trong các trường hợp còn lại"),
    ("XUAT_NL_PHOI", "Xuất NL phối BTP", D.OUT, B.ACTUAL, G.ISSUE_OTHER, {}, NL_BTP, "Đem nguyên liệu đi phối BTP ở NCC GC"),
    ("XUAT_BAN", "Xuất bán", D.OUT, B.ACTUAL, G.ISSUE_OTHER, {}, "",
     "Xuất bán giữa các thương hiệu, công ty thuế; xuất bán cho NCC GC khi họ làm lỗi hoặc làm mất hàng"),
    ("DON_CHUA_XUAT", "Chưa xuất", D.OUT, B.ACTUAL, G.ISSUE_ORDER, {}, "", "Đơn hàng đang chờ / thiếu hàng"),
    ("DON_XUAT_TAM", "Xuất tạm theo đơn", D.OUT, B.TEMP, G.ISSUE_ORDER, {}, "",
     "Xuất sản xuất tạm do chưa chốt được số lượng chính xác cho đơn hàng"),
    ("DON_XUAT_SAN_XUAT", "Xuất sản xuất", D.OUT, B.ACTUAL, G.ISSUE_ORDER, {}, "", "Xuất sản xuất khi đã xuất cho đơn hàng"),
    ("DON_HUY", "Hủy - không xuất", D.OUT, B.ACTUAL, G.ISSUE_ORDER, {}, "", "Đơn hàng kinh doanh cập nhật hủy đơn"),
    #  Chốt 01/12/2026: các công ty trong tập đoàn dùng chung kho; công ty thiếu hàng thì chuyển từ công ty có hàng. Phiếu lập
    #  bằng loại xuất, hệ tự sinh dòng nhập cho công ty nhận (giống chuyển kho).
    ("XUAT_CHUYEN_CTY", "Xuất chuyển công ty", D.OUT, B.ACTUAL, G.ISSUE_OTHER, {"is_company_transfer": True}, "",
     "Chuyển hàng từ công ty có tồn sang công ty thiếu tồn trong tập đoàn; giá chuyển mặc định bằng giá vốn công ty chuyển đi",
     "Chốt 01/12/2026"),
    ("NHAP_CHUYEN_CTY", "Nhập chuyển công ty", D.IN, B.ACTUAL, G.RECEIPT, {"is_company_transfer": True}, "",
     "Nửa nhập của phiếu chuyển công ty, hệ tự sinh khi ghi sổ", "Chốt 01/12/2026"),
    #  Kế hoạch 261207 P15: nhập thành phẩm gia công sau KTCL (phần đạt), hệ ghi khi bấm Nhập kho trên lần NCC báo có hàng.
    ("NHAP_THANH_PHAM", "Nhập thành phẩm gia công", D.IN, B.ACTUAL, G.RECEIPT, {}, "",
     "Thành phẩm NCC gia công làm xong, đã KTCL đạt, nhập kho theo lệnh gia công", "Kế hoạch 261207"),
]


def main() -> None:
    db = SessionLocal()
    try:
        have = {c for (c,) in db.query(StockTxnType.code).all()}
        added = 0
        for i, (code, name, direction, bucket, group, flags, scope, desc, *src) in enumerate(TYPES, start=1):
            if code in have:
                continue
            db.add(StockTxnType(code=code, name=name, direction=int(direction), bucket=int(bucket), txn_group=int(group),
                                is_transfer=flags.get("is_transfer", False), is_opening=flags.get("is_opening", False),
                                is_loss=flags.get("is_loss", False),
                                is_company_transfer=flags.get("is_company_transfer", False), item_scope=scope,
                                description=desc, source=src[0] if src else SOURCE,
                                sort_order=i * 10, is_active=True, created_by=0, updated_by=0))
            added += 1
        db.commit()
        print(f"Loại giao dịch kho: thêm {added}, đã có {len(have)} (tổng khai báo {len(TYPES)})")
    finally:
        db.close()


if __name__ == "__main__":
    main()

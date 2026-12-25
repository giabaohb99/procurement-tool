"""bao-CR-810 soát câu báo Kho nhóm C (A1 chốt 25/12): câu báo người dùng thấy không lộ chữ kỹ thuật (tên lớp lỗi, tên trường,
lệnh chạy seed / migration) và câu *Không đủ tồn* nêu lô, chủ hàng."""
import re
from pathlib import Path

from app.core.stock_codes import StockOwner

STOCK = Path(__file__).resolve().parents[2] / "backend" / "app" / "modules" / "stock"
if not STOCK.exists():                       # chạy trong container: mã ở /app
    STOCK = Path("/app/app/modules/stock")


def test_khong_dong_nao_bao_nguoi_dung_chay_seed_migration_hay_lo_ten_loi():
    """Mục 9, 10, 11: thiếu cấu hình thì bảo báo quản trị; lỗi lạ không in tên lớp Python; không nêu tên trường."""
    bad = re.compile(r"chạy seed|chạy migration|lỗi máy \(|giao dịch \(entry_qty\)|tồn \(qty\)")
    hits = [f"{f.name}:{n}" for f in sorted(STOCK.glob("*.py")) for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1)
            if bad.search(line) and not line.lstrip().startswith("#")]
    assert hits == []


def test_khong_du_ton_neu_lo_va_chu_hang():
    """Mục 13: tồn tách theo lô và chủ hàng; câu báo nêu cả hai để người dùng không tưởng máy sai."""
    from app.modules.stock.posting_service import BalanceKey, _describe

    names = {"products": {7: "CHT9001"}, "warehouses": {3: "Kho Hà Long"}, "brands": {}, "conditions": {}, "bins": {},
             "lots": {11: "L001"}, "companies": {}}
    own = BalanceKey(1, 3, 7, None, 1, 11, int(StockOwner.OWN), 0)
    text = _describe(own, names)
    assert "lô L001" in text and "hàng của" not in text
    processor = BalanceKey(1, 3, 7, None, 1, None, int(StockOwner.PROCESSOR), 5)
    text = _describe(processor, names)
    assert "lô" not in text and text.endswith("hàng của nơi gia công")


def test_seri_phieu_gui_cau_bao_dung_viec_may_lam():
    """Mục 12: phiếu gửi có seri thì máy bỏ seri; câu báo nói đúng việc đó, không nói ngược là phiếu chưa ghi seri."""
    text = (STOCK / "serial_posting.py").read_text(encoding="utf-8")
    assert "máy đã bỏ các số seri nhập ở phiếu này" in text and "chưa ghi số seri: máy bỏ" not in text

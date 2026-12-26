"""Điều kiện lọc dùng chung của danh sách theo hồ sơ (B10) và danh sách giấy sắp hết hạn (B11) — duoc-CR-915.

Lọc theo phạm vi là tìm hồ sơ GHI ĐÍCH DANH thương hiệu / công ty / nơi gia công đó. Hồ sơ không giới hạn (áp cho mọi mã mang tên) không
tính là khớp: tính vào thì chọn nơi nào cũng ra gần như cả danh sách.
"""
from dataclasses import asdict, dataclass

from sqlalchemy import exists, or_, select

from app.core.text_fold import fold
from app.modules.company.model import Company
from app.modules.supplier.model import Supplier

from .model import LegalName, LegalRecord, LegalRecordParty, LegalRecordScope

MAX_ID = 2**63 - 1
MIN_SEARCH_CHARS = 2


@dataclass(frozen=True)
class RecordFilters:
    """Bộ lọc B10; `None` hoặc chuỗi rỗng là không lọc."""

    q: str = ""
    category: int | None = None
    biz_status: int | None = None
    ownership_type: int | None = None
    supply_mode: int | None = None
    party: str = ""
    party_role: int | None = None
    brand_id: int | None = None
    company_id: int | None = None
    processor_id: int | None = None
    invoice_company_id: int | None = None
    state: int | None = None

    def as_log(self) -> dict:
        """Bộ lọc dạng khóa / giá trị cho nhật ký xuất."""
        return asdict(self)


def has_scope(column, value: int):
    """Hồ sơ có dòng phạm vi ghi đích danh đối tượng này (`column` là một cột id của `LegalRecordScope`)."""
    return exists().where(LegalRecordScope.legal_record_id == LegalRecord.id, column == value).correlate(LegalRecord)


def match_name_text(q: str):
    """Khớp mã tên (đầu chuỗi), hoặc tên / hoạt chất đã bỏ dấu. `%`, `_` trong chữ tìm được thoát."""
    text = q.strip()
    return or_(LegalName.code.startswith(text, autoescape=True), LegalName.search_text.contains(fold(text), autoescape=True))


def _has_party(text: str = "", role: int | None = None):
    """Hồ sơ có bên mang vai `role` và tên chứa `text` (tên tự gõ, tên công ty hoặc tên nhà cung cấp) trên CÙNG một dòng bên."""
    P = LegalRecordParty
    cond = exists().where(P.legal_record_id == LegalRecord.id)
    if role is not None:
        cond = cond.where(P.party_role == role)
    if text:
        cond = cond.where(or_(
            P.party_name.contains(text, autoescape=True),
            P.company_id.in_(select(Company.id).where(Company.name.contains(text, autoescape=True))),
            P.supplier_id.in_(select(Supplier.id).where(Supplier.name.contains(text, autoescape=True)))))
    return cond.correlate(LegalRecord)


def build_conditions(f: RecordFilters, state_column) -> list:
    """Danh sách điều kiện của truy vấn hồ sơ nối tên; `state_column` là tình trạng hạn gom theo hồ sơ (0 khi không có giấy)."""
    R = LegalRecord
    exact = ((LegalName.category, f.category), (R.biz_status, f.biz_status), (R.ownership_type, f.ownership_type),
             (R.supply_mode, f.supply_mode), (R.invoice_in_company_id, f.invoice_company_id), (state_column, f.state))
    out = [column == value for column, value in exact if value is not None]
    scopes = ((LegalRecordScope.brand_id, f.brand_id), (LegalRecordScope.company_id, f.company_id),
              (LegalRecordScope.supplier_id, f.processor_id))
    out += [has_scope(column, value) for column, value in scopes if value is not None]
    q, party = f.q.strip(), f.party.strip()
    party = party if len(party) >= MIN_SEARCH_CHARS else ""
    if len(q) >= MIN_SEARCH_CHARS:
        out.append(or_(match_name_text(q), _has_party(q)))
    if party or f.party_role is not None:
        out.append(_has_party(party, f.party_role))
    return out

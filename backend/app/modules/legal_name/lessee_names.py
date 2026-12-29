"""Bên được dùng tên (bên thuê) của từng pháp lý (duoc-CR-919): thứ để phân biệt hai pháp lý trùng tên. Một truy vấn cho cả lô."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.legal_codes import LegalPartyRole
from app.modules.company.model import Company
from app.modules.supplier.model import Supplier

from .model import LegalRecord, LegalRecordParty as Party


def load_lessee_names(db: Session, name_ids: list[int]) -> dict[int, str]:
    """`{id pháp lý: "Công ty A, Công ty B"}`; pháp lý chưa ghi bên thuê thì vắng mặt."""
    if not name_ids:
        return {}
    rows = db.execute(select(LegalRecord.legal_name_id, Company.name, Supplier.name, Party.party_name)
                      .join(LegalRecord, LegalRecord.id == Party.legal_record_id)
                      .outerjoin(Company, Company.id == Party.company_id).outerjoin(Supplier, Supplier.id == Party.supplier_id)
                      .where(Party.party_role == int(LegalPartyRole.LESSEE), LegalRecord.legal_name_id.in_(name_ids)).order_by(Party.id))
    out: dict[int, list[str]] = {}
    for name_id, company, supplier, text in rows:
        label = company or supplier or text
        if label and label not in out.setdefault(name_id, []):
            out[name_id].append(label)
    return {name_id: ", ".join(labels) for name_id, labels in out.items() if labels}

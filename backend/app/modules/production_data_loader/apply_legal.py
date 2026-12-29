"""Ghi bước 3, 4 (duoc-CR-822, phase 02 mục 3, 4): tên pháp lý, hồ sơ, bên, giấy tờ, phạm vi qua service P3.

Mỗi đối tượng một giao dịch: khóa dòng rồi ĐỌC LẠI (A5). Hồ sơ đã có theo `source_ref` thì không đụng; riêng hồ sơ do chính lô tạo,
còn nguyên (người chưa sửa) và THIẾU hẳn bảng con thì điền bảng con (tiến trình bị giết giữa chừng, nạp tiếp phần thiếu).
"""
from collections import Counter

from sqlalchemy import func, select

from app.modules.catalog.name_key import normalize_name_key
from app.modules.legal_name.document_service import create_document
from app.modules.legal_name.locking import lock_row
from app.modules.legal_name.model import LegalDocument, LegalName, LegalRecord, LegalRecordParty, LegalRecordScope
from app.modules.legal_name.name_service import create_name, update_name
from app.modules.legal_name.record_party_scope_service import set_parties, set_scopes
from app.modules.legal_name.record_service import create_record
from app.modules.legal_name.schema import LegalNameCreate, LegalNameUpdate
from app.modules.product_attribute.code_gen import make_unique_code
from app.modules.legal_name.schema_record import LegalDocumentCreate, LegalRecordCreate, PartyItem, ScopeItem

from .applier_core import Runner
from .db_snapshot import DbSnapshot
from .legal_items import NameItem, RecordItem
from .planner_catalogs import ProcessorIndex
from .value_mapping import ValueMapping


def apply_names(runner: Runner, names: dict[str, NameItem], user_id: int) -> dict[str, int]:
    """Tạo tên chưa có, chỉ điền ô trống của tên đã có. Trả {khóa tên: id}."""
    ids: dict[str, int] = {}
    with runner.session_factory() as db:     # một lần: khóa tên -> id, không đọc cả bảng trong từng giao dịch (rà mã N7)
        by_key: dict[str, int] = {}                 # trùng tên thì lấy pháp lý đầu
        for i, n in db.execute(select(LegalName.id, LegalName.name).order_by(LegalName.id)):
            by_key.setdefault(normalize_name_key(n), i)
    for item in names.values():
        def work(db, item=item):
            found = db.execute(select(LegalName).where(LegalName.code == item.code)).scalars().first()
            if found is None and item.key in by_key:
                found = db.get(LegalName, by_key[item.key])
            if found is None:
                obj = create_name(db, LegalNameCreate(name=item.raw_name, code=item.code, category=item.category,
                                                      active_ingredient=item.ingredient), user_id)
                ids[item.key] = obj.id
                by_key[item.key] = obj.id
                runner.entities[("tab_legal_name", "ADD")] += 1
                return "added"
            row = lock_row(db, LegalName, found.id, "Không tìm thấy tên pháp lý")
            ids[item.key] = row.id
            fills = {}
            if item.category != 9 and row.category in (0, 9):
                fills["category"] = item.category
            if item.ingredient and not (row.active_ingredient or ""):
                fills["active_ingredient"] = item.ingredient
            if not fills:
                db.rollback()
                return "skipped"
            update_name(db, row.id, LegalNameUpdate(**fills), user_id)
            runner.entities[("tab_legal_name", "UPDATE")] += 1
            return "updated"

        runner.run("legal_name", "legal_records", 0, "", work)
    return ids


def _pick_empty_name(runner: Runner, db, name_id: int, user_id: int) -> int:
    """Mỗi pháp lý một hồ sơ (duoc-CR-919): trả pháp lý cùng tên còn chưa có hồ sơ, không có thì tạo thêm một pháp lý cùng tên."""
    first = db.get(LegalName, name_id)
    empty = db.execute(select(LegalName.id).outerjoin(LegalRecord, LegalRecord.legal_name_id == LegalName.id)
                       .where(LegalName.name == first.name, LegalRecord.id.is_(None)).order_by(LegalName.id)).scalars().first()
    if empty is not None:
        return empty
    code = make_unique_code(first.code, {c for (c,) in db.execute(select(LegalName.code))}, "LN", 50, sep="-", upper=True)
    clone = create_name(db, LegalNameCreate(name=first.name, code=code, category=first.category, active_ingredient=first.active_ingredient,
                                            note=first.note), user_id)
    runner.entities[("tab_legal_name", "ADD")] += 1
    return clone.id


def _child_counts(db, record_id: int) -> tuple[int, int, int]:
    return tuple(db.execute(select(func.count()).select_from(m).where(m.legal_record_id == record_id)).scalar() or 0  # type: ignore[return-value]
                 for m in (LegalRecordParty, LegalDocument, LegalRecordScope))


def apply_records(runner: Runner, records: list[RecordItem], per_name: Counter, name_ids: dict[str, int], snapshot: DbSnapshot,
                  processors: ProcessorIndex, mapping: ValueMapping, user_id: int) -> None:
    for item in records:
        name_id = name_ids.get(item.key)
        if name_id is None:
            continue                                         # tên đã bị loại ở bước trước (đã ghi lệch)
        state: dict = {}

        def work(db, item=item, name_id=name_id, state=state):
            lock_row(db, LegalName, name_id, "Không tìm thấy tên pháp lý")      # hai lượt cùng tên xếp hàng
            existing = db.execute(select(LegalRecord).where(LegalRecord.source_ref == item.ref).execution_options(populate_existing=True)
                                  ).scalars().first()
            if existing is not None:
                untouched = existing.created_by == user_id and existing.updated_by == user_id
                have = _child_counts(db, existing.id)
                state.update(id=existing.id, fill=(untouched and not have[0], untouched and not have[1], untouched and not have[2]))
                db.rollback()
                return "skipped"
            same_name = select(LegalName.id).where(LegalName.name == db.get(LegalName, name_id).name)
            total = db.execute(select(func.count()).select_from(LegalRecord).where(LegalRecord.legal_name_id.in_(same_name))).scalar() or 0
            if total and total == per_name[item.key]:
                db.rollback()
                return "skipped"                              # có thể là số giấy đã sửa tay: không tạo (L11)
            company = snapshot.companies.get(normalize_name_key(item.invoice_company_text)) if item.invoice_company_text else None
            note = item.note if company or not item.invoice_company_text else f"{item.note}; Hóa đơn: {item.invoice_company_text}"[:500]
            obj = create_record(db, _pick_empty_name(runner, db, name_id, user_id), LegalRecordCreate(
                biz_status=item.biz_status, ownership_type=item.ownership_type, supply_mode=item.supply_mode,
                invoice_in_company_id=company, document_url=item.document_url, source_ref=item.ref, note=note.strip("; ")), user_id)
            state.update(id=obj.id, fill=(True, True, True))
            runner.entities[("tab_legal_record", "ADD")] += 1
            return "added"

        if runner.run("legal_record", "legal_records", item.row_no, "", work) is None or "id" not in state:
            continue
        _apply_children(runner, item, state, processors, mapping, user_id)


def _apply_children(runner: Runner, item: RecordItem, state: dict, processors: ProcessorIndex, mapping: ValueMapping, user_id: int) -> None:
    rec_id, (fill_parties, fill_docs, fill_scopes) = state["id"], state["fill"]
    if fill_parties and item.parties:
        def parties(db):
            set_parties(db, rec_id, [PartyItem(party_role=r, party_name=n) for r, n in item.parties], user_id)
            runner.entities[("tab_legal_record_party", "ADD")] += len(item.parties)
            return "added"
        runner.run("legal_party", "legal_records", item.row_no, "", parties)
    if fill_docs:
        for doc in item.documents:
            def document(db, doc=doc):
                create_document(db, rec_id, LegalDocumentCreate(
                    doc_type=doc.doc_type, doc_no=doc.doc_no or None, issued_date=doc.issued_date, valid_from=doc.valid_from,
                    valid_to=doc.valid_to, is_perpetual=doc.is_perpetual or None, note=doc.note or None), user_id)
                runner.entities[("tab_legal_document", "ADD")] += 1
                return "added"
            runner.run("legal_document", "legal_records", item.row_no, "", document)
    if fill_scopes and item.scopes:
        scopes, seen = [], set()
        for text, rel in item.scopes:
            supplier_id = processors.resolve(text)
            if supplier_id is None or supplier_id in seen:
                continue
            seen.add(supplier_id)
            relation = mapping.lookup("relation", rel) if rel else None
            scopes.append(ScopeItem(supplier_id=supplier_id, relation_type=int(relation) if relation is not None else 0))
        if scopes:
            def scope(db):
                set_scopes(db, rec_id, scopes, user_id)
                runner.entities[("tab_legal_record_scope", "ADD")] += len(scopes)
                return "added"
            runner.run("legal_scope", "legal_records", item.row_no, "", scope)

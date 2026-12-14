from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.utils import generate_code

from .model import Supplier
from .schema import SupplierCreate, SupplierUpdate

FILTERABLE = ["code", "name", "tax_code", "supplier_type", "is_active", "is_processor", "is_internal"]
ENTITY = "supplier"


def list_suppliers(db: Session, base_query, pg: dict):
    total = base_query.count()
    if not base_query._order_by_clauses:
        base_query = base_query.order_by(Supplier.id.desc())
    items = base_query.offset(pg["offset"]).limit(pg["limit"]).all()
    return total, items


def get_supplier(db: Session, sid: int) -> Supplier:
    obj = db.get(Supplier, sid)
    if not obj:
        raise HTTPException(404, "Không tìm thấy nhà cung cấp")
    return obj


def count_licenses(db: Session, sid: int) -> int:
    """Số giấy phép nơi gia công của nhà cung cấp, kể cả giấy đã thay hoặc đã ngưng (bao-CR-818)."""
    from app.modules.processor_check.model import SupplierLicense   # nhập trễ như `count_references`: tránh vòng nhập
    return db.query(SupplierLicense).filter(SupplierLicense.supplier_id == sid).count()


def create_supplier(db: Session, data: SupplierCreate, user_id: int) -> Supplier:
    if not data.code:
        data.code = generate_code(db, Supplier, "NCC")
    elif db.query(Supplier).filter(Supplier.code == data.code).first():
        raise HTTPException(400, "Mã NCC đã tồn tại")
    obj = Supplier(**data.model_dump(), created_by=user_id, updated_by=user_id)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    record(db, user_id, ENTITY, obj.id, "create")
    return obj


def update_supplier(db: Session, sid: int, data: SupplierUpdate, user_id: int) -> Supplier:
    obj = get_supplier(db, sid)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(obj, key, value)
    obj.updated_by = user_id
    db.commit()
    db.refresh(obj)
    record(db, user_id, ENTITY, obj.id, "update")
    return obj


def count_references(db: Session, code: str) -> list[tuple[str, int]]:
    """ai-CR-169: số chứng từ đang trỏ tới NCC theo chuỗi `supplier_code` (không có FK nào).

    ⚠️ KHÔNG lọc theo phạm vi dữ liệu, cố ý: đây là chốt TOÀN VẸN, người chỉ thấy phòng mình
    vẫn không được xóa NCC mà phòng khác đang có đơn.
    """
    from app.modules.contract.model import Contract
    from app.modules.payable.model import Payable
    from app.modules.payment_request.model import PaymentRequest
    from app.modules.purchase_history.model import PurchaseHistory
    from app.modules.purchase_order.model import POCost, PurchaseOrder
    from app.modules.purchase_request.model import PurchaseRequestItemOption
    from app.modules.survey.model import SurveyProductLine, SurveySupplierLine
    from app.modules.survey_request.model import SurveyRequestOption

    if not code:
        return []
    checks = [
        ("đơn mua hàng", db.query(PurchaseOrder).filter(PurchaseOrder.supplier_code == code)),
        ("dòng chi phí đơn mua hàng", db.query(POCost).filter(POCost.supplier_code == code)),
        ("khoản công nợ", db.query(Payable).filter(Payable.supplier_code == code)),
        ("yêu cầu thanh toán", db.query(PaymentRequest).filter(PaymentRequest.supplier_code == code)),
        ("lịch sử mua hàng", db.query(PurchaseHistory).filter(PurchaseHistory.supplier_code == code)),
        ("phương án yêu cầu mua hàng",
         db.query(PurchaseRequestItemOption).filter(PurchaseRequestItemOption.supplier_code == code)),
        ("phương án yêu cầu báo giá",
         db.query(SurveyRequestOption).filter(SurveyRequestOption.supplier_code == code)),
        ("dòng khảo sát", db.query(SurveySupplierLine).filter(SurveySupplierLine.supplier_code == code)),
        ("dòng khảo sát sản phẩm", db.query(SurveyProductLine).filter(SurveyProductLine.supplier_code == code)),
        ("hợp đồng", db.query(Contract).filter(Contract.party_type == "supplier", Contract.party_code == code,
                                                Contract.is_deleted == False)),   # noqa: E712 — ai-CR-177
    ]
    #  bao-CR-810: Kho sản xuất trỏ nhà cung cấp bằng id có khóa ngoài thật (xóa lọt là lỗi 500 trên MySQL).
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.model import StockDoc, StockLevel, StockLot

    supplier_id = db.query(Supplier.id).filter(Supplier.code == code).scalar()
    if supplier_id:
        checks += [
            ("kho tại nơi gia công", db.query(Warehouse).filter(Warehouse.supplier_id == supplier_id)),
            ("phiếu kho", db.query(StockDoc).filter(StockDoc.partner_id == supplier_id)),
            ("lô hàng", db.query(StockLot).filter(StockLot.supplier_id == supplier_id)),
            ("mức tồn tối thiểu", db.query(StockLevel).filter(StockLevel.supplier_id == supplier_id)),
        ]
        #  duoc-CR-812: hồ sơ pháp lý (bên, giấy tờ, phạm vi nơi gia công) trỏ nhà cung cấp bằng id có khóa ngoài thật.
        from app.modules.legal_name.model import LegalDocument, LegalRecordParty, LegalRecordScope

        checks += [
            ("bên của hồ sơ pháp lý", db.query(LegalRecordParty).filter(LegalRecordParty.supplier_id == supplier_id)),
            ("giấy tờ pháp lý", db.query(LegalDocument).filter(LegalDocument.supplier_id == supplier_id)),
            ("phạm vi hồ sơ pháp lý", db.query(LegalRecordScope).filter(LegalRecordScope.supplier_id == supplier_id)),
        ]
        #  duoc-CR-814: nơi làm của bản định mức (khóa ngoài thật, trỏ bằng id).
        from app.modules.bom.model import Bom

        checks.append(("bản định mức", db.query(Bom).filter(Bom.processor_id == supplier_id)))
        #  duoc-CR-815: cặp mã nhà cung cấp (khóa ngoài thật, mọi trạng thái).
        from app.modules.product_supplier_code.model import ProductSupplierCode

        checks.append(("cặp mã nhà cung cấp", db.query(ProductSupplierCode).filter(ProductSupplierCode.supplier_id == supplier_id)))
        #  bao-CR-818: giấy phép nơi gia công (khóa ngoài thật RESTRICT, mọi trạng thái kể cả giấy đã thay).
        from app.modules.processor_check.model import SupplierLicense

        checks.append(("giấy phép nơi gia công", db.query(SupplierLicense).filter(SupplierLicense.supplier_id == supplier_id)))
    return [(label, n) for label, q in checks if (n := q.count())]


def ensure_deletable(db: Session, obj: Supplier) -> None:
    """Còn chứng từ tham chiếu thì KHÔNG xóa — chỉ có thể bỏ tick "Đang dùng" (`is_active`)."""
    refs = count_references(db, obj.code)
    if refs:
        total = sum(n for _, n in refs)
        detail = ", ".join(f"{n} {label}" for label, n in refs)
        raise HTTPException(
            400, f"Nhà cung cấp \"{obj.code}\" đang được dùng ở {total} chứng từ ({detail}), "
                 "chỉ có thể ngưng dùng (bỏ tick \"Đang dùng\") chứ không xóa được.")


def delete_supplier(db: Session, sid: int, user_id: int) -> None:
    obj = get_supplier(db, sid)
    ensure_deletable(db, obj)
    db.delete(obj)
    db.commit()
    record(db, user_id, ENTITY, sid, "delete")

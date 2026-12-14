"""Đường API giấy phép nơi gia công (bao-CR-818, phase-01 mục 5): danh sách, thêm, sửa, gia hạn, ngưng, xóa. Khóa quyền `supplier_license`.

`supplier_license` là PUBLIC (không lọc dòng): giấy là hồ sơ của nhà cung cấp, mà nhà cung cấp cũng PUBLIC; giấu bằng quyền.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.auth import require
from app.core.database import get_db
from app.core.response import success

from app.modules.contract.controller import contract_out

from . import contract_flag_service, expiry, license_service
from .schema import DeactivateIn, ProcessingFlagsIn, ProcessorFlagIn, SupplierLicenseIn, SupplierLicenseUpdate

router = APIRouter(prefix="/api", tags=["processor_check"])


def _one(db: Session, lic) -> dict:
    day, warn_until = expiry.window(expiry.read_processor_warn_days())
    return license_service.serialize(lic, day, warn_until, license_service.file_counts(db, [lic.id]).get(lic.id, 0))


@router.get("/suppliers/{sid}/licenses")
def list_supplier_licenses(sid: int, include_inactive: bool = Query(False, description="Lấy cả giấy đã thay, đã ngưng"),
                           db: Session = Depends(get_db), user=Depends(require("supplier_license", "read"))):
    """Giấy phép của một nhà cung cấp, kèm tình trạng hạn và số ngày còn lại.

    Quyền `supplier_license.read`. Mặc định chỉ giấy đang dùng; `include_inactive=true` lấy cả giấy đã được thay (kèm số giấy thay
    nó) và giấy đã ngưng. Xếp theo loại giấy rồi ngày hết hạn (ô trống cuối).
    """
    return success(license_service.list_licenses(db, sid, include_inactive))


@router.post("/suppliers/{sid}/licenses")
def create_supplier_license(sid: int, data: SupplierLicenseIn, db: Session = Depends(get_db),
                            user=Depends(require("supplier_license", "create"))):
    """Thêm một giấy phép cho nhà cung cấp.

    Quyền `supplier_license.create`. Loại *Khác* bắt buộc tên giấy; ngày hết hạn trước ngày cấp là 422. Không gửi `is_perpetual`
    thì loại *đăng ký doanh nghiệp* tự là *không có hạn*.
    """
    lic = license_service.create_license(db, sid, data, user.id)
    return success(_one(db, lic), "Đã thêm giấy phép", 201)


@router.patch("/supplier-licenses/{lid}")
def update_supplier_license(lid: int, data: SupplierLicenseUpdate, db: Session = Depends(get_db),
                            user=Depends(require("supplier_license", "write"))):
    """Sửa giấy đang dùng; đánh dấu *đang gia hạn* (`is_renewing`, `renewal_note`) cũng đi đường này.

    Quyền `supplier_license.write`. Giấy đã thay hoặc đã ngưng là 409. Bỏ cờ *đang gia hạn* thì ghi chú gia hạn tự xóa.
    """
    lic = license_service.update_license(db, lid, data, user.id)
    return success(_one(db, lic), "Đã cập nhật giấy phép")


@router.post("/supplier-licenses/{lid}/renew")
def renew_supplier_license(lid: int, data: SupplierLicenseIn, db: Session = Depends(get_db),
                           user=Depends(require("supplier_license", "write"))):
    """Gia hạn: thêm giấy mới thay giấy cũ; giấy cũ ngưng trong cùng giao dịch.

    Quyền `supplier_license.write`. Giấy cũ đã được thay (kể cả hai người gia hạn cùng lúc) hoặc đã ngưng là 409.
    """
    lic = license_service.renew_license(db, lid, data, user.id)
    return success(_one(db, lic), "Đã gia hạn giấy phép", 201)


@router.post("/supplier-licenses/{lid}/deactivate")
def deactivate_supplier_license(lid: int, data: DeactivateIn, db: Session = Depends(get_db),
                                user=Depends(require("supplier_license", "write"))):
    """Ngưng một giấy (không xóa); lý do ghi nối vào ghi chú của giấy.

    Quyền `supplier_license.write`. Giấy đã thay hoặc đã ngưng là 409.
    """
    lic = license_service.deactivate_license(db, lid, data.reason, user.id)
    return success(_one(db, lic), "Đã ngưng giấy phép")


@router.delete("/supplier-licenses/{lid}")
def delete_supplier_license(lid: int, db: Session = Depends(get_db), user=Depends(require("supplier_license", "delete"))):
    """Xóa hẳn một giấy lẻ (chưa thay giấy nào, chưa bị thay), kèm dây tệp đính kèm.

    Quyền `supplier_license.delete`. Giấy nằm trong chuỗi gia hạn là 400 kèm hướng dẫn ngưng giấy.
    """
    license_service.delete_license(db, lid, user.id)
    return success(None, "Đã xóa giấy phép")


#  ── Ba đường riêng của phòng Sản xuất (phase-01 mục 2.4) ──────────────────────────────────────────────────────────────────

@router.patch("/contracts/{cid}/processing-flags")
def update_contract_processing_flags(cid: int, data: ProcessingFlagsIn, db: Session = Depends(get_db),
                                     user=Depends(require("supplier_license", "write"))):
    """Đổi cờ hợp đồng gia công, cờ đang gia hạn, ghi chú gia hạn và ngày hết hạn của một hợp đồng.

    Quyền `supplier_license.write` và hợp đồng nằm trong phạm vi ĐỌC hợp đồng của người gọi (ngoài phạm vi là 404). Chỉ bốn trường;
    trường khác là 422. `end_date` chỉ nhận ở hợp đồng đã có cờ gia công, không sớm hơn ngày bắt đầu; ghi ngày mới thì tự bỏ cờ đang
    gia hạn. Đang gia hạn trên hợp đồng không gia công là 422.
    """
    c = contract_flag_service.update_processing_flags(db, cid, data, user)
    return success(contract_out(c), "Đã cập nhật hợp đồng")


@router.post("/suppliers/{sid}/processing-contracts/mark")
def mark_processing_contracts(sid: int, db: Session = Depends(get_db), user=Depends(require("supplier_license", "write"))):
    """Đánh dấu gia công cả các hợp đồng chưa tích của một nhà cung cấp (nút *Đánh dấu cả N*); trả số đã đánh dấu.

    Quyền `supplier_license.write`; chỉ hợp đồng chưa xóa nằm trong phạm vi đọc hợp đồng của người gọi.
    """
    count = contract_flag_service.mark_supplier_contracts(db, sid, user)
    return success({"marked": count}, f"Đã đánh dấu {count} hợp đồng gia công")


@router.patch("/suppliers/{sid}/processor-flag")
def enable_supplier_processor_flag(sid: int, data: ProcessorFlagIn, db: Session = Depends(get_db),
                                   user=Depends(require("supplier_license", "write"))):
    """Bật cờ *nơi gia công* của nhà cung cấp; chỉ bật, không ghi trường nào khác.

    Quyền `supplier_license.write`. Gửi `false` là 422: tắt cờ đi biểu mẫu nhà cung cấp (cần `supplier.write`). Đã bật rồi gọi lại
    vẫn 200, không đổi gì.
    """
    supplier = contract_flag_service.enable_processor_flag(db, sid, user)
    return success({"id": supplier.id, "code": supplier.code, "is_processor": bool(supplier.is_processor)}, "Đã đánh dấu nơi gia công")

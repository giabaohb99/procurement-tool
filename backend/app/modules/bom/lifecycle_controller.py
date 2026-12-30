"""Vòng đời bản định mức (duoc-CR-814, 929, 930): bản thay, nhân bản, sửa nhãn, lên hiệu lực, đặt mặc định, cho hết hiệu lực. Khóa quyền `bom`.

Lập bản thay và nhân bản cần `bom.create`; mọi đường đổi trạng thái còn lại cần `bom.approve`. Mọi đường chạy trong khóa tên
`<database>:bom_write`; hết chờ là 409.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import require
from app.core.database import get_db
from app.core.response import success

from . import duplicate_service, label_fix_service, lifecycle_service
from .content_access import get_visible_bom, load_user_view, resolve_access
from .content_lines import ensure_nothing_hidden
from .schema import BomRetire
from .schema_line import BomLabelsFix
from .serializer import serialize_bom_detail

router = APIRouter(prefix="/api/boms", tags=["bom"])


def _result(db: Session, user, result: lifecycle_service.LifecycleResult, message: str, status_code: int = 200):
    return success(serialize_bom_detail(db, result.bom, result.warnings, view=load_user_view(db, user, result.bom.id)), message, status_code)


@router.post("/{bom_id}/revise")
def revise_bom(bom_id: int, db: Session = Depends(get_db), user=Depends(require("bom", "create"))):
    """Lập bản thay NHÁP từ một bản đang hiệu lực (chép đầu phiếu và mọi dòng, giữ ghim và mã cùng ruột).

    Quyền `bom.create`; bản còn phần người gọi chưa được xem là 403. Đã có bản thay đang mở thì TRẢ bản đó (200), không lập thêm; lập mới trả 201. Chỉ từ bản đang hiệu lực: bản nháp
    hoặc hết hiệu lực là 400. Bản nguồn đã từng có bản thay lên hiệu lực thì bản mới không ghi `replaces_bom_id`. Bản thay giữ nguyên nơi làm, mục đích, công ty của bản bị thay.
    """
    ensure_nothing_hidden(db, user, get_visible_bom(db, user, bom_id, "create"), "lập bản sửa")
    result = lifecycle_service.revise_bom(db, bom_id, user.id)
    if not load_user_view(db, user, result.bom.id).visible:
        raise HTTPException(409, "Bản này đã có bản sửa đang mở do người khác lập, bạn chưa được xem bản đó")
    return _result(db, user, result, "Đã lập bản sửa" if result.created else "Đã có bản sửa đang mở", 201 if result.created else 200)


@router.post("/{bom_id}/duplicate")
def duplicate_bom(bom_id: int, db: Session = Depends(get_db), user=Depends(require("bom", "create"))):
    """Nhân bản một bản định mức ở mọi trạng thái thành bản NHÁP mới của cùng mã, không thay cho bản nào (201).

    Quyền `bom.create`; bản còn phần người gọi chưa được xem là 403. Chép đầu phiếu, dòng, khoản hao hụt; nguồn đã quá hạn thì bản mới để trống thời hạn. Mã được làm ra đã ngưng dùng là 400.
    """
    ensure_nothing_hidden(db, user, get_visible_bom(db, user, bom_id, "create"), "nhân bản")
    result = lifecycle_service.LifecycleResult(duplicate_service.duplicate_bom(db, bom_id, user.id))
    return _result(db, user, result, "Đã nhân bản thành bản nháp mới", 201)


@router.put("/{bom_id}/labels")
def fix_bom_labels(bom_id: int, data: BomLabelsFix, db: Session = Depends(get_db), user=Depends(require("bom", "approve"))):
    """Đổi thẳng mã nhãn của bản ĐANG HIỆU LỰC bị sai hoặc thiếu nhãn, khi chưa có đơn hàng sản xuất nào dùng tới.

    Quyền `bom.approve` và `bom.write` (bản đang hiệu lực đổi ngay, không qua bản nháp). Chỉ dòng Nhãn đổi, mọi dòng khác giữ nguyên. Nhãn
    đã đúng tên, bản đã có đơn dùng, hoặc bản không ở trạng thái hiệu lực là 400.
    """
    get_visible_bom(db, user, bom_id, "approve")
    get_visible_bom(db, user, bom_id, "write")
    bom = label_fix_service.fix_labels(db, bom_id, [i.model_dump() for i in data.items], user.id, view=load_user_view(db, user, bom_id),
                                       name_chain=resolve_access(db, user).sees_all)
    return _result(db, user, lifecycle_service.LifecycleResult(bom), "Đã đổi nhãn")


@router.post("/{bom_id}/activate")
def activate_bom(bom_id: int, db: Session = Depends(get_db), user=Depends(require("bom", "approve"))):
    """Đổi bản nháp sang hiệu lực; chỉ thành mặc định khi bộ (nơi làm, mục đích, công ty) chưa có bản mặc định.

    Bản cũ mà nó thay vẫn còn hiệu lực, trừ khi bản cũ sai tên nhãn: khi đó bản cũ chuyển sang hết hiệu lực, nhường cờ mặc định, câu trả
    kèm cảnh báo `replaced_retired`. Bản đã quá *Hiệu lực đến* là 400.
    Quyền `bom.approve`; bản còn phần người gọi chưa được xem là 403. Kiểm lại vòng lặp và trần 10 tầng; thành phần đã ngưng chỉ cảnh báo, không chặn.
    """
    ensure_nothing_hidden(db, user, get_visible_bom(db, user, bom_id, "approve"), "đổi sang hiệu lực")
    return _result(db, user, lifecycle_service.activate_bom(db, bom_id, user.id, name_chain=resolve_access(db, user).sees_all), "Đã lên hiệu lực")


@router.post("/{bom_id}/set-default")
def set_default_bom(bom_id: int, db: Session = Depends(get_db), user=Depends(require("bom", "approve"))):
    """Đặt bản đang hiệu lực làm mặc định của bộ (mã, nơi làm, mục đích, công ty); bản mặc định cũ thôi mặc định.

    Quyền `bom.approve`. Bản chưa hiệu lực hoặc đã hết hiệu lực là 400. Đã là mặc định thì không làm gì.
    """
    get_visible_bom(db, user, bom_id, "approve")
    return _result(db, user, lifecycle_service.set_default_bom(db, bom_id, user.id, name_chain=resolve_access(db, user).sees_all), "Đã đặt mặc định")


@router.post("/{bom_id}/retire")
def retire_bom(bom_id: int, data: BomRetire, db: Session = Depends(get_db), user=Depends(require("bom", "approve"))):
    """Cho bản đang hiệu lực hết hiệu lực; BẮT BUỘC ghi chú lý do (chép vào đầu ghi chú của bản).

    Quyền `bom.approve`. Bản đang mặc định thì bộ đó không còn bản mặc định (không tự đôn bản khác), câu trả kèm cảnh báo `default_lost`.
    """
    get_visible_bom(db, user, bom_id, "approve")
    return _result(db, user, lifecycle_service.retire_bom(db, bom_id, data.note, user.id), "Đã cho hết hiệu lực")

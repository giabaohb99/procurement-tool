"""Đường API màn thủ kho nhận hàng theo ĐMH (bao-CR-810, `doc/erp/kho/chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md` mục 6.2).

Không thêm khóa quyền: đọc `goods_receipt.read`, ghi `goods_receipt.write`, bỏ qua phần chờ `stock_doc.approve`. Ai thấy đơn nào
theo mục 4.2 (kho được giao HỢP phạm vi `goods_receipt`); dữ liệu ra không có giá (mục 6.3).
"""
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.auth import require
from app.core.base_controller import pagination
from app.core.database import get_db
from app.core.response import error, success

from . import receiving_service as service
from .receiving_schema import CorrectIn, DeliveryPatch, DeltaPackIn, FillIn, ReasonIn, ReceiptIn
from .receiving_serializer import serialize_detail

router = APIRouter(prefix="/api/goods-receipt", tags=["goods-receipt"])
ENTITY = "goods_receipt"


@router.get("/purchase-orders")
def list_receiving_pos(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                       user=Depends(require(ENTITY, "read"))):
    """Danh sách ĐMH chờ thủ kho nhận, không có cột tiền.

    Quyền `goods_receipt.read`. Thấy đơn đã duyệt có dòng chưa hủy, thuộc kho được giao (công ty khớp dòng gán) hoặc nằm trong phạm
    vi `goods_receipt`. Lọc `warehouse_code`, `company_id`, `brand_id` (0 là mã chưa có thương hiệu), `receipt_state` (1 chờ nhận, 2 nhận một
    phần, 3 đã nhận đủ), `q` (số ĐMH, mã MISA, nhà cung cấp, mã hàng). Xếp tại máy chủ: `sort_by` = code, misa_code,
    supplier_name, company_name, order_date, progress. Chưa được giao kho nào và không có phạm vi rộng: danh sách rỗng kèm câu báo
    `message` (câu dài, giữ cho màn cũ) và `scope_message` = *Chưa được giao kho nào*; còn lại `scope_message` null.
    """
    access = service.load_access(db, user)
    from app.modules.catalog.warehouse_rules import NO_KEEPER_MESSAGE

    data = service.list_pos(db, access, request.query_params, pg)
    data["scope_message"] = None
    if not data["items"] and not access.keeper and not service.has_broad_read(access):
        data.setdefault("message", service.NO_ASSIGNMENT_MESSAGE)
        data["scope_message"] = NO_KEEPER_MESSAGE      # cùng chữ với các đường tồn, màn đọc chung một trường
    return success(data)


@router.get("/filter-options")
def get_receiving_filter_options(db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Kho của tôi và giá trị cho ô lọc của màn thủ kho (kho, công ty, thương hiệu), lấy từ chính các đơn người này thấy.

    Quyền `goods_receipt.read`, không cần `warehouse.read` / `company.read` / `product.read`. Trả `my_warehouses` (kho được gán qua
    nhóm Thủ kho, gồm kho con và kho lỗi cùng kho tổng; bỏ kho tổng), `warehouses` (kho có trên đơn thấy được cộng kho của tôi),
    `companies`, `brands` (`id` 0 là *Chưa có thương hiệu (nhập kho là DEGO)*). Mỗi kho: id, code, name, is_defect, parent_id, uses_stock_ledger, company_id.
    """
    return success(service.get_filter_options(db, service.load_access(db, user)))


@router.get("/purchase-orders/{po_id}")
def get_receiving_po(po_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Chi tiết một ĐMH ở màn thủ kho: dòng hàng, lần giao, lần nhận, ba số đối chiếu, phần chờ, kho chọn được.

    Quyền `goods_receipt.read`; không thấy đơn theo mục 4.2 thì 404. Thủ kho chỉ thấy dòng và lần giao thuộc kho mình. Mỗi dòng,
    lần giao có `can_write` kèm `write_reasons`; `unit_plan` báo đơn vị ĐMH khác đơn vị tồn (cần hệ số, hệ số gợi ý).
    `my_warehouses` (ô *Kho nhận*, plan 261216 mục 7 điểm 4): kho vật lý có kho con nhận được (`is_site` true, `subs` là các kho
    con đó, `uses_stock_ledger` true khi có kho con bật sổ) và kho cũ chưa xếp cây (`is_site` false).
    """
    access = service.load_access(db, user)
    po = service.get_visible_po(db, access, po_id)
    return success(serialize_detail(db, access, service.build_view(db, access, po)))


@router.post("/purchase-orders/{po_id}/receipts")
def record_receipt(po_id: int, data: ReceiptIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Ghi một lần nhận: kho đã bật sổ thì máy lập và xác nhận phiếu nhập (ĐMH cộng số); chưa bật thì cộng thẳng vào lần giao.

    Quyền `goods_receipt.write` và lần giao (dòng hàng khi thêm lần nhận mới) thuộc kho mình, kho nhận trong kho mình, hoặc đơn trong
    phạm vi ghi. `warehouse_code` là mã kho vật lý: máy xếp kho con theo mã của dòng ĐMH và `condition` (1 Bình thường, 4 Chờ
    kiểm, 2 Lỗi; trống là Bình thường), thiếu kho con cần thì 400; mã kho con như giao diện cũ vẫn nhận (plan 261216 mục 7
    điểm 4, 5). 404: đơn, dòng, lần giao không thấy. 400: đơn chưa duyệt hoặc hoàn thành, dòng hoàn thành hoặc hủy, kho không được
    giao, số lượng không dương, ngày ở tương lai, thiếu hệ số khi hai đơn vị khác nhau. Hàm xác nhận chặn: 400 `receipt_blocked`,
    `details` có `doc_id` phiếu nháp nằm lại (*Thử ghi lại sổ kho*). Vượt SL đặt, dòng chưa đặt hàng: chỉ cảnh báo (`warnings`).
    `lots` (tùy chọn, tối đa 50, thiết kế 08 mục 5): chia lần nhận theo lô, số theo đơn vị ĐMH; một phiếu, mỗi lô một dòng, phần
    còn lại là dòng không lô; tổng vượt `qty` thì 400. Lô chưa có thì máy tạo (nơi làm ra là NCC của đơn).
    Nhập theo quy cách (`entry_unit_id`, `entry_qty`, `entry_factor`, `stock_qty`, `qty_overridden`; hợp đồng API quy đổi đợt 2
    mục 2): máy tính số vào kho và số cộng vào đơn, so với `qty`; lô theo đơn vị tồn. Kho chưa bật sổ: 400.
    """
    result = service.record_receipt(db, user, po_id, data)
    if result.get("errors"):
        return error(f"Phiếu {result['doc_no']} chưa xác nhận được: {result['errors'][0]}", "receipt_blocked", 400, result)
    message = "Đã ghi lần nhận"
    notes = result["warnings"] + result["sync_errors"]
    return success(result, message + (". " + ". ".join(notes) if notes else ""))


@router.post("/receipts/{doc_id}/cancel")
def cancel_receipt(doc_id: int, data: ReasonIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Hủy một lần nhận: phiếu nhập theo ĐMH (mã 1, 2) ở kho mình; bắt buộc lý do. ĐMH trừ lại số trong cùng giao dịch.

    Thủ kho tự hủy được lần nhận mình ghi (phiếu mã 2 miễn luật người hủy khác người lập). 404: không phải lần nhận theo ĐMH. 400:
    phiếu chưa xác nhận hoặc đã hủy, kho không được giao, tồn sẽ âm, tháng đã chốt.
    """
    result = service.cancel_receipt(db, user, doc_id, data.reason)
    return success(result, "Đã hủy lần nhận" + (". " + ". ".join(result["warnings"]) if result["warnings"] else ""))


@router.post("/receipts/{doc_id}/correct")
def correct_receipt(doc_id: int, data: CorrectIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Sửa số nhận của một lần nhận: máy hủy phiếu nhập cũ rồi ghi lần nhận mới cùng lần giao, kho, ngày, quy cách; bắt buộc lý do.

    Người dùng không phải tự hủy rồi ghi lại. ĐMH trừ số cũ, cộng số mới theo đúng đường hủy và ghi lần nhận. Mọi điều kiện ghi
    được kiểm TRƯỚC khi hủy. 404: không phải lần nhận theo ĐMH. 400: phiếu chưa xác nhận hoặc đã hủy, phiếu nhiều lô mà không gửi `lots` (số từng dòng), số mới bằng
    số cũ hoặc không dương, kho không được giao, cùng các lỗi của hủy và ghi lần nhận. Hủy xong mà ghi mới hỏng: 400 nói rõ lần cũ
    đã hủy để ghi lại; hàm xác nhận chặn thì 400 `receipt_blocked` như ghi lần nhận. Vượt SL đặt: chỉ cảnh báo.
    """
    #  Quy cách (hợp đồng API quy đổi đợt 2 mục 3): `set` phân biệt không gửi `entry_unit_id` với gửi hẳn null.
    pack = {**data.model_dump(include={"entry_unit_id", "entry_qty", "entry_factor", "stock_qty", "qty_overridden"}),
            "set": "entry_unit_id" in data.model_fields_set}
    result = service.correct_receipt(db, user, doc_id, data.qty, data.reason, data.lots, pack)
    if result.get("errors"):
        return error(f"Đã hủy phiếu {result['cancelled_doc_no']}; phiếu mới {result['doc_no']} chưa xác nhận được: "
                     f"{result['errors'][0]}", "receipt_blocked", 400, result)
    notes = result["warnings"] + result["sync_errors"]
    return success(result, "Đã sửa số nhận" + (". " + ". ".join(notes) if notes else ""))


@router.patch("/deliveries/{delivery_id}")
def update_delivery(delivery_id: int, data: DeliveryPatch, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Sửa kết quả kiểm của lần giao; kho chưa bật sổ thì sửa cả số nhận, ngày nhận (gửi kèm `base` là số gốc lúc tải màn).

    Kho đã bật sổ mà gửi số nhận: 400 (bấm Sửa số nhận ở lần nhận đó). Số đang lưu đã đổi khác số gốc: cộng phần người sửa, `warnings`.
    """
    result = service.update_delivery(db, user, delivery_id, data)
    return success(result, "Đã lưu" + (". " + ". ".join(result["warnings"]) if result["warnings"] else ""))


@router.post("/deliveries/{delivery_id}/stock-fill")
def fill_stock_gap(delivery_id: int, data: FillIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Ghi vào sổ kho phần ĐMH đã nhận mà sổ kho chưa có (lần giao *Lệch*): máy lập phần chênh ĐMH sang sổ kho rồi sinh phiếu
    nhập *Từ ĐMH*; Đã nhận trên ĐMH giữ nguyên.

    `qty` theo đơn vị ĐMH, lớn hơn 0 và không vượt `stock_gap_qty` của lần giao (= Đã nhận − Sổ kho − Chờ ghi − Trước bật sổ − Đã
    bỏ qua). Quyền và phạm vi như sửa lần giao. 404: lần giao không thấy. 400: không có phần lệch, kho chưa bật sổ hoặc không nhận
    hàng mua, số ngoài khoảng, đơn hay dòng bị khóa. Đồng bộ hỏng: 200 kèm `sync_errors`, phần đó nằm ở *Chờ ghi*.
    """
    result = service.fill_stock_gap(db, user, delivery_id, data.qty)
    notes = result["sync_errors"]
    return success(result, "Đã ghi vào sổ kho" if not notes else "Chưa ghi được vào sổ kho: " + ". ".join(notes))


@router.get("/deliveries/{delivery_id}/log")
def get_delivery_log(delivery_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Nhật ký một lần giao: ai ghi lần nhận, ai hủy lần nhận, ai sửa kết quả kiểm (cũ → mới), ai bỏ qua phần chờ, lúc nào.

    Quyền `goods_receipt.read`; lần giao phải thấy được như ở màn chi tiết ĐMH (thủ kho: lần giao thuộc kho mình), không thì 404.
    Ra `{"items": [{id, at, by, message}]}`, mới nhất trước, tối đa 200 dòng. Câu không có giá.
    """
    return success(service.delivery_log(db, user, delivery_id))


@router.delete("/deliveries/{delivery_id}")
def delete_delivery(delivery_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Xóa lần nhận ngoài kế hoạch (nguồn 2) còn trống: số nhận 0, không còn phiếu kho nào trỏ tới. Không thì 400."""
    service.delete_delivery(db, user, delivery_id)
    return success(None, "Đã xóa lần nhận")


@router.post("/purchase-orders/{po_id}/stock-sync")
def retry_stock_sync(po_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """*Thử ghi lại sổ kho*: xác nhận phiếu nháp còn sót của màn thủ kho rồi chạy đồng bộ phần chờ của đơn.

    Trả `posted_drafts`, `errors` (lý do còn lại), `pending_count` (số phần chờ còn).
    """
    result = service.retry_sync(db, user, po_id)
    return success(result, "Đã ghi lại sổ kho" if not result["errors"] else "Còn phần chưa ghi được: " + result["errors"][0])


@router.post("/receipt-deltas/{row_id}/pack")
def set_receipt_delta_pack(row_id: int, data: DeltaPackIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """*Chọn quy cách* trên dòng chờ thiếu quy cách (`needs_pack` của dòng chờ): 1 đơn vị ĐMH = `entry_factor` đơn vị tồn.

    Quyền và phạm vi như sửa lần giao (thủ kho chỉ kho mình; đơn khóa: 400; lần giao ngoài phạm vi: 404). Dòng không còn chờ quy
    cách (đã ghi, đã bỏ qua, lỗi khác): 400. Máy chạy lại nhóm lần giao, kho với hệ số đó: sổ kho vào một lần, số nhận trên ĐMH
    không đổi, hệ số được nhớ cho nhà cung cấp. Trả `doc_id` (phiếu nhập tự sinh), `pending_count`, `errors` (còn lỗi khác thì 200
    kèm câu, phần đó vẫn chờ).
    """
    result = service.set_delta_pack(db, user, row_id, data.entry_factor)
    return success(result, "Đã ghi vào sổ kho" if not result["errors"] else "Chưa ghi được vào sổ kho: " + result["errors"][0])


@router.post("/receipt-deltas/{row_id}/skip")
def skip_receipt_delta(row_id: int, data: ReasonIn, db: Session = Depends(get_db),
                       user=Depends(require("stock_doc", "approve"))):
    """Bỏ qua một phần chờ giữa ĐMH và sổ kho (người có quyền duyệt phiếu kho), bắt buộc lý do.

    Quyền `stock_doc.approve` trong phạm vi theo công ty của đơn (ngoài phạm vi: 404). Dòng đang gắn phiếu nháp tự sinh thì xóa
    phiếu đó. Dòng không còn chờ: 400.
    """
    return success(service.skip_delta(db, user, row_id, data.reason), "Đã bỏ qua phần chờ")

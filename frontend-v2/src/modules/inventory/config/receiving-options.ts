/** Lựa chọn tĩnh của màn thủ kho nhận hàng theo ĐMH (bao-CR-810). Tình trạng nhận dùng bộ mã `RECEIPT_STATE` sinh tự động. */

/**
 * Gợi ý gõ nhanh cho ô *Kết quả kiểm* (mục 5.2). Cột `qc_result` của lần giao là chữ tự do tối đa 20 ký tự (giống màn ĐMH),
 * không phải bộ mã, nên đây chỉ là nút điền sẵn chữ; người dùng vẫn gõ được ghi chú ngắn.
 */
export const QC_RESULT_SUGGESTIONS = ['Đạt', 'Thiếu', 'Lỗi'] as const

/** Trần ô kết quả kiểm — khớp `Str20` của `ReceiptIn.qc_result` / `DeliveryPatch.qc_result`. */
export const QC_RESULT_MAX = 20

/** Trần lý do hủy lần nhận, bỏ qua phần chờ — khớp `ReasonIn.reason` (Str255). */
export const RECEIVING_REASON_MAX = 255

/** Lựa chọn tĩnh của màn thủ kho nhận hàng theo ĐMH (bao-CR-810). Tiến độ nhận dùng bộ mã `RECEIPT_STATE` sinh tự động. */

/**
 * Gợi ý gõ nhanh cho ô *Kiểm lúc giao* (mục 5.2; trước 25/12 tên là *Kết quả kiểm*, hợp đồng quản theo lô đợt 1 G1). Cột `qc_result` của lần giao là chữ tự do tối đa 20 ký tự (giống màn ĐMH),
 * không phải bộ mã, nên đây chỉ là nút điền sẵn chữ; người dùng vẫn gõ được ghi chú ngắn.
 */
export const QC_RESULT_SUGGESTIONS = ['Đạt', 'Thiếu', 'Lỗi'] as const

/**
 * Câu chữ xám dưới ô *Kiểm lúc giao*: ô này ghi lúc hàng tới, thủ kho từng hiểu nhầm là kết quả của Lab (hợp đồng quản theo lô đợt 1 G1).
 */
export const QC_FIELD_HINT = 'Chỉ nói về số lượng và bao bì khi hàng tới, không phải kết quả kiểm nghiệm của Lab.'

/** Trần ô kiểm lúc giao — khớp `Str20` của `ReceiptIn.qc_result` / `DeliveryPatch.qc_result`. */
export const QC_RESULT_MAX = 20

/** Trần lý do hủy lần nhận, bỏ qua phần chờ — khớp `ReasonIn.reason` (Str255). */
export const RECEIVING_REASON_MAX = 255

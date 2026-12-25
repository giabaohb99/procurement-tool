/**
 * Kết quả bấm thẻ đề xuất theo `confirm_token`, giữ trong suốt phiên của tab (R1 biên bản rà 24/12).
 *
 * Thẻ bị dựng lại khi đóng rồi mở bong bóng chat hoặc đổi trang; trạng thái nằm trong thẻ thì mất và nút sáng lại. Giữ kết quả ở
 * đây để thẻ dựng lại hiện ngay kết quả. Sau khi tải lại trang, bộ nhớ này trống: thẻ lấy lại từ máy chủ (`AssistantMessage.offers`)
 * hỏi `proposal-status`, máy trả `used` thì kết quả được ghi vào đây trước khi dựng thẻ. Chốt thật vẫn ở máy chủ: mã ký dùng lại thì
 * máy chủ trả phiếu cũ kèm `already_done`.
 */
const results = new Map<string, unknown>()

/**
 * Loại thẻ được dựng lại từ máy chủ sau khi tải trang (plan 261225 thẻ còn sau khi tải lại, mục 4.4). Cửa lọc này có từ bản vá
 * 2dcab661a: chỉ thẻ mà máy chủ chặn bấm lại, hoặc báo được đã đổi, mới được hiện nút lần nữa.
 */
const REBUILDABLE_KINDS = new Set([
  'stock_draft_proposal',
  'stock_confirm_proposal',
  //  Thẻ sửa, xóa phiếu và thẻ duyệt: không có dấu theo mã ký, nhưng máy chủ so dấu trạng thái phiếu, đổi rồi thì trả `changed`.
  'update_proposal',
  'approval_proposal',
  //  BM-037 (7fc49a227, đọc sau khóa 2a3c49551): máy chủ không ghi đè vai trò người khác vừa đổi; tài khoản đã đúng thì trả `used`.
  'account_setup_proposal',
  //  duoc-CR-902, 903, 904: cùng khuôn, nhớ kết quả theo mã ký và máy chủ chốt dùng một lần.
  'product_draft_proposal',
  'master_data_proposal',
  'product_batch_proposal',
])

export function isRebuildableKind(kind: string): boolean {
  return REBUILDABLE_KINDS.has(kind)
}

export function rememberProposalResult<T>(token: string, result: T): T {
  results.set(token, result)
  return result
}

export function recallProposalResult<T>(token: string): T | null {
  return (results.get(token) as T | undefined) ?? null
}

/** Chỉ cho bài kiểm: mỗi bài bắt đầu với bộ nhớ trống. */
export function clearProposalResults(): void {
  results.clear()
}

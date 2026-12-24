/**
 * Kết quả bấm thẻ phiếu kho theo `confirm_token`, giữ trong suốt phiên của tab (R1 biên bản rà 24/12).
 *
 * Thẻ bị dựng lại khi đóng rồi mở bong bóng chat hoặc đổi trang; trạng thái nằm trong thẻ thì mất và nút sáng lại. Giữ kết quả ở
 * đây để thẻ dựng lại hiện ngay kết quả. Chốt thật vẫn ở máy chủ: mã ký dùng lại thì máy chủ trả phiếu cũ kèm `already_done`.
 */
const results = new Map<string, unknown>()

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

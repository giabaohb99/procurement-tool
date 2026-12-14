/** Câu hướng dẫn kèm sau câu *Chưa được giao kho nào* của máy chủ. */
export const SCOPE_HINT = 'Liên hệ quản lý kho để được giao.'

/**
 * Dòng thông báo thay cho bảng trống khi máy chủ trả `scope_message` (bao-CR-810 cụm b, D13): người xem chỉ có phạm vi *của
 * mình* mà chưa được giao kho nào. Màn KHÔNG tự suy ra trường hợp này, chỉ hiện đúng chữ máy chủ gửi (kèm câu hướng dẫn).
 * `null` khi máy chủ không gửi.
 */
export function buildScopeNotice(message: string | null | undefined): string | null {
  const text = (message ?? '').trim()
  if (!text) return null
  return /[.!?]$/.test(text) ? `${text} ${SCOPE_HINT}` : `${text}. ${SCOPE_HINT}`
}

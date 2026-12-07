import type { VpnAccessBulkError, VpnAccessBulkResult } from '../types/vpn'

export const VPN_OUT_OF_SCOPE_CODE = 'out_of_scope_grant'
/** Số ô lỗi kể tên trong câu báo — còn lại gộp "và N ô khác". */
const NAMED_ERRORS = 3

export interface VpnBulkOutcome {
  tone: 'success' | 'warning' | 'error'
  message: string
}

/** Các ô webvpn từ chối vì người đó ngoài phạm vi pháp nhân / phòng ban của máy chủ — người có quyền duyệt gửi lại được. */
export function getOutOfScopeErrors(result: VpnAccessBulkResult): VpnAccessBulkError[] {
  return result.errors.filter((e) => e.status === 'rejected' && e.code === VPN_OUT_OF_SCOPE_CODE)
}

/**
 * Câu báo sau một lượt cấp / thu hàng loạt: đếm từng loại kết quả, kể tên tối đa 3 ô lỗi kèm lý do của webvpn. Xanh khi
 * không ô nào hỏng, vàng khi có ô hỏng xen ô được, đỏ khi không ô nào được mà vẫn có ô hỏng.
 */
export function summarizeVpnBulkResult(result: VpnAccessBulkResult, allowed: boolean): VpnBulkOutcome {
  const verb = allowed ? 'Đã cấp' : 'Đã thu'
  const parts = [`${verb} ${result.applied} ô`]
  if (result.unchanged) parts.push(`${result.unchanged} ô vốn đã ${allowed ? 'có quyền' : 'không có quyền'}`)
  if (result.not_found) parts.push(`${result.not_found} ô ngoài phạm vi được sửa, bỏ qua`)
  if (result.rejected) parts.push(`webvpn từ chối ${result.rejected} ô`)
  if (result.failed) parts.push(`${result.failed} ô chưa gửi được, hệ thống sẽ gửi lại`)
  let message = parts.join(' · ')

  const named = result.errors.slice(0, NAMED_ERRORS).map((e) => `${e.person} — ${e.server}: ${e.message || 'lỗi không rõ'}`)
  if (named.length) {
    const more = result.errors.length - named.length
    message += `. ${named.join('; ')}${more > 0 ? `; và ${more} ô khác` : ''}`
  }

  const broken = result.rejected + result.failed
  const tone = broken === 0 ? 'success' : result.applied > 0 ? 'warning' : 'error'
  return { tone, message }
}

import { Lock } from 'lucide-react'

import { REQUEST_STATUS } from '../config/request-status'
import type { ProductionRequestDetail } from '../types/production-request'

/**
 * Câu nói vì sao yêu cầu đang khóa và muốn sửa thì làm gì (plan điều 71; mẫu `lockNote` bản 2.6). Trả `''` khi không cần
 * dải: đang sửa được, đã hoàn thành, đã hủy.
 *
 * - `canWrite`: vai có quyền ghi yêu cầu (Kinh doanh, Trưởng phòng); vai khác chỉ xem.
 * - `canWithdraw`: người xem là người gửi duyệt và chưa ai duyệt, nên có nút *Rút lại để sửa*.
 */
export function requestLockText(
  request: Pick<ProductionRequestDetail, 'status' | 'actions' | 'lines'>,
  { canWrite, canWithdraw }: { canWrite: boolean; canWithdraw: boolean },
): string {
  const { status, actions } = request
  if (status === REQUEST_STATUS.COMPLETED || status === REQUEST_STATUS.CANCELLED) return ''
  if (actions.can_edit) return ''
  if (!canWrite) return 'Yêu cầu do Kinh doanh ghi, vai của bạn chỉ xem.'
  if (status === REQUEST_STATUS.PENDING) {
    if (actions.can_approve) return 'Yêu cầu đang chờ bạn duyệt.'
    return canWithdraw
      ? 'Đang chờ duyệt nên khóa. Cần sửa thì bấm Rút lại để sửa.'
      : 'Đang chờ duyệt nên khóa.'
  }
  const ordered = request.lines.some((line) => Number(line.qty_ordered) > 0)
  if (status === REQUEST_STATUS.WAITING_ORDER && !ordered) {
    return actions.can_return_approved
      ? 'Đã duyệt, chưa lên đơn. Cần sửa thì bấm Trả lại để sửa.'
      : 'Đã duyệt nên khóa. Chưa lên đơn nên Trưởng phòng Kinh doanh trả lại được để sửa.'
  }
  if (status === REQUEST_STATUS.WAITING_ORDER || status === REQUEST_STATUS.IN_PROGRESS) {
    return 'Đã lên đơn nên khóa. Cần đổi thì ghi ở phần Trao đổi, Sản xuất sửa trên đơn hàng.'
  }
  return ''
}

export function RequestLockNote({ text }: { text: string }) {
  if (!text) return null
  return (
    <div
      role="note"
      className="mb-3 flex items-start gap-2 rounded-md border border-sky-200 bg-sky-50 px-3 py-2 text-sm text-sky-900 dark:border-sky-800 dark:bg-sky-950/40 dark:text-sky-200"
    >
      <Lock className="mt-0.5 size-4 shrink-0" />
      <span>{text}</span>
    </div>
  )
}

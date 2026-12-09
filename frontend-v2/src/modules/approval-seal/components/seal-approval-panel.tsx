import { useQuery } from '@tanstack/react-query'

import { approvalApi } from '@/modules/approval/api/approval-api'
import { ApprovalTrailCard } from '@/modules/approval/components/approval-trail-card'
import { queryKeys } from '@/shared/constants/query-keys'

const ENTITY = 'seal_request'

/**
 * Thẻ LỊCH SỬ PHÊ DUYỆT của một phiếu đóng dấu — chỉ hiện khi phiếu có phiên duyệt
 * nhiều bước (kể cả đã xong, để còn dấu vết ai đã ký).
 *
 * ⚠️ duoc-CR-806 (09/12/2026): BỎ khối "Luồng duyệt nhiều bước" phía trên (tên luồng,
 * "đang ở bước N", câu "Đang chờ người duyệt…") và nút "Xử lý duyệt" — người dùng thấy
 * khối đó thừa. Ba nút Duyệt / Yêu cầu chỉnh sửa / Từ chối của người được giao duyệt nay
 * nằm trên dải nút đầu trang (`SealWorkflowActions`), đừng dựng lại ở đây.
 */
export function SealApprovalPanel({ requestId }: { requestId: number }) {
  const { data: instance } = useQuery({
    queryKey: queryKeys.approval.ofEntity(ENTITY, requestId),
    queryFn: () => approvalApi.ofEntity(ENTITY, requestId),
    enabled: requestId > 0,
  })

  if (!instance) return null
  return <ApprovalTrailCard instanceId={instance.id} />
}

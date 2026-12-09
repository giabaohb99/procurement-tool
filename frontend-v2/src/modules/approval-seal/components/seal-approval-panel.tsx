import { useQuery } from '@tanstack/react-query'

import { approvalApi } from '@/modules/approval/api/approval-api'
import { ApprovalTrailCard } from '@/modules/approval/components/approval-trail-card'
import { INSTANCE_STATUS } from '@/modules/approval/types/approval'
import { queryKeys } from '@/shared/constants/query-keys'
import type { SealRequest } from '../types/seal-request'
import { buildStampTrailEvents } from '../utils/build-stamp-trail-events'

const ENTITY = 'seal_request'

/**
 * Thẻ LỊCH SỬ PHÊ DUYỆT của một phiếu đóng dấu — chỉ hiện khi phiếu có phiên duyệt
 * nhiều bước (kể cả đã xong, để còn dấu vết ai đã ký).
 *
 * ⚠️ duoc-CR-806 (09/12/2026): BỎ khối "Luồng duyệt nhiều bước" phía trên (tên luồng,
 * "đang ở bước N", câu "Đang chờ người duyệt…") và nút "Xử lý duyệt" — người dùng thấy
 * khối đó thừa. Ba nút Duyệt / Yêu cầu chỉnh sửa / Từ chối của người được giao duyệt nay
 * nằm trên dải nút đầu trang (`SealWorkflowActions`), đừng dựng lại ở đây.
 *
 * Luồng duyệt chỉ gồm các chặng DUYỆT; văn thư đóng dấu nằm SAU luồng. Nên lịch sử phải
 * tự chèn bước văn thư lên đầu và đổi câu "đã kết thúc luồng" — không thì phiếu mới
 * Đã duyệt đã đọc ra "kết thúc", như thể xong hẳn (phản hồi deverp, phiếu DD869).
 */
export function SealApprovalPanel({ request }: { request: SealRequest }) {
  const { data: instance } = useQuery({
    queryKey: queryKeys.approval.ofEntity(ENTITY, request.id),
    queryFn: () => approvalApi.ofEntity(ENTITY, request.id),
    enabled: request.id > 0,
  })

  if (!instance) return null
  const flowApproved = instance.status === INSTANCE_STATUS.approved
  return (
    <ApprovalTrailCard
      instanceId={instance.id}
      extraEvents={flowApproved ? buildStampTrailEvents(request) : []}
      finishPhrase={flowApproved ? 'đã chuyển phiếu sang Văn thư đóng dấu' : undefined}
    />
  )
}

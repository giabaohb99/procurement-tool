import type { ProductionRequestDetail } from '../types/production-request'
import { REQUEST_STATUS } from '../config/request-status'
import { SharedApprovalCard, type MockApprovalEvent } from './shared-approval-card'
import { SharedAuditCard } from './shared-audit-card'
import { SharedCommentsCard } from './shared-comments-card'

/** Tên loại chứng từ ở các khối dùng chung của ERP (duyệt, trao đổi, nhật ký). */
export const REQUEST_ENTITY = 'production_request'

/** Mốc duyệt của dữ liệu mẫu, suy từ trạng thái vì kho mẫu không giữ lịch sử duyệt. */
function mockApprovalEvents(request: ProductionRequestDetail): MockApprovalEvent[] {
  const { status, approval_text, approved_at, decision_reason } = request
  if (status === REQUEST_STATUS.DRAFT) return []
  const sent: MockApprovalEvent = {
    at: request.request_date,
    by_name: request.requester_name,
    text: 'Gửi duyệt',
    tone: 'info',
  }
  if (approved_at) return [sent, { at: approved_at, by_name: '', text: approval_text, tone: 'ok' }]
  if (status === REQUEST_STATUS.PENDING) {
    return [
      sent,
      { at: null, by_name: '', text: approval_text, tone: 'wait', note: 'Đang chờ phản hồi' },
    ]
  }
  return [sent, { at: null, by_name: '', text: approval_text, tone: 'bad', note: decision_reason }]
}

/** Ba thẻ cuối trang chi tiết: Lịch sử phê duyệt, Trao đổi, Lịch sử thao tác. */
export function RequestActivityCards({ request }: { request: ProductionRequestDetail }) {
  const target = { entity: REQUEST_ENTITY, entityId: request.id, area: 'request' } as const
  return (
    <>
      <SharedApprovalCard
        {...target}
        showUpcoming
        withdrawInHeader
        mockEvents={mockApprovalEvents(request)}
      />
      <SharedCommentsCard {...target} />
      <SharedAuditCard
        {...target}
        mockEntries={[
          {
            at: request.request_date,
            by_name: request.requester_name,
            text: `lập yêu cầu ${request.code}`,
          },
        ]}
      />
    </>
  )
}

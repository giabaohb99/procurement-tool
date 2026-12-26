import { History, MessageSquareText, ShieldCheck } from 'lucide-react'

import { ApprovalTrailCard } from '@/modules/approval/components/approval-trail-card'
import { DocumentComments } from '@/modules/procurement/components/document-comments'
import { AuditTimeline } from '@/shared/audit'
import { FormCard } from '@/shared/ui/form-card'
import { isMock } from '../api/data-source'
import type { ProductionRequestDetail } from '../types/production-request'

/** Tên loại chứng từ ở các khối dùng chung của ERP (duyệt, trao đổi, nhật ký). */
export const REQUEST_ENTITY = 'production_request'

interface RequestActivityCardsProps {
  request: ProductionRequestDetail
  /** Phiên duyệt mới nhất; chưa gửi duyệt lần nào thì không có. */
  approvalInstanceId?: number
}

/** Ba thẻ cuối trang chi tiết: Lịch sử phê duyệt, Trao đổi, Lịch sử thao tác. */
export function RequestActivityCards({ request, approvalInstanceId }: RequestActivityCardsProps) {
  if (isMock('request')) {
    //  Mã của dữ liệu mẫu không có thật ở máy chủ: gọi các khối dùng chung sẽ ra lỗi hoặc ra dữ liệu của chứng từ khác.
    const pendingText = 'Đang dùng dữ liệu mẫu. Phần này có nội dung khi nối máy chủ.'
    return (
      <>
        <FormCard title="Lịch sử phê duyệt" icon={ShieldCheck}>
          <p className="text-sm">{request.approval_text}</p>
          <p className="text-sm text-muted-foreground">{pendingText}</p>
        </FormCard>
        <FormCard title="Trao đổi" icon={MessageSquareText}>
          <p className="text-sm text-muted-foreground">{pendingText}</p>
        </FormCard>
        <FormCard title="Lịch sử thao tác" icon={History}>
          <p className="text-sm text-muted-foreground">{pendingText}</p>
        </FormCard>
      </>
    )
  }
  return (
    <>
      {approvalInstanceId ? (
        <ApprovalTrailCard instanceId={approvalInstanceId} showUpcoming />
      ) : (
        <FormCard title="Lịch sử phê duyệt" icon={ShieldCheck}>
          <p className="text-sm text-muted-foreground">Chưa gửi duyệt.</p>
        </FormCard>
      )}
      <DocumentComments entity={REQUEST_ENTITY} entityId={request.id} />
      <AuditTimeline entity={REQUEST_ENTITY} entityId={request.id} dense />
    </>
  )
}

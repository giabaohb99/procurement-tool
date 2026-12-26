import { FileText } from 'lucide-react'
import type { ReactNode } from 'react'

import { FormCard } from '@/shared/ui/form-card'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { formatDate } from '@/shared/utils/format-date'
import { REQUEST_STATUS, requestStatusDef } from '../config/request-status'
import type { ProductionRequestDetail } from '../types/production-request'

/** Ô khóa có nhãn, dùng chung cho thẻ *Thông tin chung* của trang chi tiết và trang tạo, sửa. */
export function LockedInfoField({
  label,
  children,
  className,
  multiline,
}: {
  label: string
  children?: ReactNode
  className?: string
  multiline?: boolean
}) {
  return (
    <div className={className ?? 'min-w-0'}>
      <Label className="mb-1.5">{label}</Label>
      <ReadOnlyValue multiline={multiline}>{children}</ReadOnlyValue>
    </div>
  )
}

/** Dải lý do người duyệt trả lại hoặc người lập hủy. */
export function RequestReasonBanner({ status, reason }: { status: number; reason: string }) {
  const label =
    status === REQUEST_STATUS.RETURNED ? 'Lý do trả lại' : status === REQUEST_STATUS.CANCELLED ? 'Lý do hủy' : ''
  if (!label || !reason) return null
  return (
    <p className="mb-3 rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-sm">
      <span className="font-medium">{label}:</span> {reason}
    </p>
  )
}

/** Máy chủ chỉ có câu cho yêu cầu đang chờ duyệt; các trạng thái khác suy ra từ trạng thái của yêu cầu. */
function approvalSummary({ approval_text, approved_at, status }: ProductionRequestDetail): string {
  if (approval_text) return approval_text
  if (status === REQUEST_STATUS.DRAFT) return 'Chưa gửi duyệt'
  if (status === REQUEST_STATUS.RETURNED || status === REQUEST_STATUS.CANCELLED) return requestStatusDef(status).label
  return approved_at ? 'Đã duyệt' : ''
}

/** Thẻ *Thông tin chung* của trang chi tiết: chỉ xem. */
export function RequestInfoCard({ request }: { request: ProductionRequestDetail }) {
  const approval = [approvalSummary(request), request.approved_at && formatDate(request.approved_at)]
    .filter(Boolean)
    .join(', ')
  return (
    <FormCard title="Thông tin chung" icon={FileText}>
      <RequestReasonBanner status={request.status} reason={request.decision_reason} />
      <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2 lg:grid-cols-3">
        <LockedInfoField label="Số yêu cầu">{request.code}</LockedInfoField>
        <LockedInfoField label="Ngày lập">{formatDate(request.request_date)}</LockedInfoField>
        <LockedInfoField label="Công ty">{request.company_name}</LockedInfoField>
        <LockedInfoField label="Thương hiệu">{request.brand_name}</LockedInfoField>
        <LockedInfoField label="Người lập">{request.requester_name}</LockedInfoField>
        <LockedInfoField label="Duyệt">{approval}</LockedInfoField>
        <LockedInfoField label="Ghi chú" className="min-w-0 sm:col-span-2 lg:col-span-3" multiline>
          {request.note}
        </LockedInfoField>
      </div>
    </FormCard>
  )
}

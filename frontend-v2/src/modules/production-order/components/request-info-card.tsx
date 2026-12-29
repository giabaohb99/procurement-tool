import { FileText } from 'lucide-react'
import type { ReactNode } from 'react'

import { FormCard } from '@/shared/ui/form-card'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { REQUEST_STATUS } from '../config/request-status'
import type { ProductionRequestDetail } from '../types/production-request'
import { PlainField } from './detail-fields'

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
    status === REQUEST_STATUS.RETURNED
      ? 'Lý do trả lại'
      : status === REQUEST_STATUS.CANCELLED
        ? 'Lý do hủy'
        : ''
  if (!label || !reason) return null
  return (
    <p className="mb-3 rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-sm">
      <span className="font-medium">{label}:</span> {reason}
    </p>
  )
}

/** Thẻ *Thông tin chung* của trang chi tiết: chỉ xem. */
/**
 * Thẻ Thông tin chung khi chỉ xem (plan điều 63, mẫu `kv`): Công ty, Thương hiệu, Ghi chú là chữ thường. Mỗi thông tin
 * một chỗ: số yêu cầu, trạng thái, ngày giờ lập, người lập ở đầu trang; kết quả duyệt ở Lịch sử phê duyệt.
 */
export function RequestInfoCard({ request }: { request: ProductionRequestDetail }) {
  return (
    <FormCard title="Thông tin chung" icon={FileText}>
      <RequestReasonBanner status={request.status} reason={request.decision_reason} />
      <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2 lg:grid-cols-3">
        <PlainField label="Công ty">{request.company_name}</PlainField>
        <PlainField label="Thương hiệu">{request.brand_name}</PlainField>
        <PlainField label="Ghi chú" multiline>
          {request.note}
        </PlainField>
      </div>
    </FormCard>
  )
}

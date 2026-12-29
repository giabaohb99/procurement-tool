import { FileText } from 'lucide-react'
import type { ReactNode } from 'react'

import { FormCard } from '@/shared/ui/form-card'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { REQUEST_STATUS } from '../config/request-status'
import type { ProductionRequestDetail } from '../types/production-request'
import { formatDate, formatDateTimeSeconds } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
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
        <RequestFacts request={request} />
      </div>
    </FormCard>
  )
}

/**
 * Các chữ chỉ xem của thẻ Thông tin chung (plan điều 72), có ở mọi trạng thái, trống thì ghi *Chưa có*: người lập, phòng
 * ban, ngày giờ lập, yêu cầu sẵn kho sớm nhất, dự kiến có hàng muộn nhất, số đơn hàng đã lên, còn chờ lên đơn. Trang tạo
 * chưa có phiếu thì truyền `fallbackRequester` là người đang lập.
 */
export function RequestFacts({
  request,
  fallbackRequester,
}: {
  request: ProductionRequestDetail | null
  fallbackRequester?: string
}) {
  const lines = request?.lines ?? []
  const needDates = lines
    .map((line) => line.need_date)
    .filter((date): date is string => Boolean(date))
    .sort()
  const expectedDates = lines
    .map((line) => line.expected_date)
    .filter((date): date is string => Boolean(date))
    .sort()
  //  Số đơn: đếm mã đơn không trùng qua các dòng (một đơn gom nhiều dòng); máy chủ cũ chưa trả `orders[]` thì để trống.
  const orderCodes = lines.every((line) => line.orders !== undefined)
    ? new Set(lines.flatMap((line) => (line.orders ?? []).map((order) => order.order_code)))
    : null
  const remaining = lines.reduce((sum, line) => sum + (Number(line.qty_remaining) || 0), 0)
  const units = [...new Set(lines.map((line) => line.unit_name.toLowerCase()).filter(Boolean))]
  return (
    <>
      <PlainField label="Người lập" emptyText="Chưa có">
        {request?.requester_name ?? fallbackRequester}
      </PlainField>
      <PlainField label="Phòng ban" emptyText="Chưa có">
        {request?.department_name}
      </PlainField>
      <PlainField label="Ngày giờ lập" emptyText="Chưa có">
        {request && formatDateTimeSeconds(request.created_at ?? request.request_date)}
      </PlainField>
      <PlainField label="Yêu cầu sẵn kho sớm nhất" emptyText="Chưa có">
        {needDates[0] && formatDate(needDates[0])}
      </PlainField>
      <PlainField label="Dự kiến có hàng muộn nhất" emptyText="Chưa có">
        {expectedDates.at(-1) && formatDate(expectedDates.at(-1))}
      </PlainField>
      <PlainField label="Số đơn hàng đã lên" emptyText="Chưa có">
        {orderCodes && request?.approved_at ? `${orderCodes.size} đơn` : undefined}
      </PlainField>
      <PlainField label="Còn chờ lên đơn" emptyText="Chưa có">
        {request?.approved_at
          ? `${formatQuantity(remaining)}${units.length === 1 ? ` ${units[0]}` : ''}`
          : undefined}
      </PlainField>
    </>
  )
}

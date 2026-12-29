import { FileText } from 'lucide-react'
import type { ReactNode } from 'react'

import { FormCard } from '@/shared/ui/form-card'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { REQUEST_STATUS } from '../config/request-status'
import type { ProductionRequestDetail } from '../types/production-request'
import { formatDate, formatDateTimeSeconds } from '@/shared/utils/format-date'
import { cn } from '@/shared/utils/cn'
import { dueNote } from '../utils/due-note'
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

/** *Sớm 18 ngày*, *Đúng hẹn*, *Muộn 5 ngày* từ số ngày lệch (dương là muộn). */
function diffText(days: number): string {
  if (days === 0) return 'đúng hẹn'
  return days > 0 ? `muộn ${days} ngày` : `sớm ${-days} ngày`
}

/**
 * Các chữ chỉ xem của thẻ Thông tin chung (plan điều 72; mẫu `reqFacts` bản 2.7), có ở mọi trạng thái, trống thì ghi *Chưa
 * có*: người lập, phòng ban, ngày giờ lập, yêu cầu sẵn kho sớm nhất, dự kiến có hàng muộn nhất (kèm sớm / muộn), số đơn
 * hàng đã lên, còn chờ lên đơn (số dòng). Đọc số tóm tắt máy chủ trả ở đầu phiếu (hợp đồng 0.9); máy chủ cũ chưa trả thì
 * tự tính từ các dòng.
 *
 * - `draftNeedDates`: ngày yêu cầu sẵn kho của các dòng đang gõ (trang tạo, phiếu nháp), để ô sớm nhất đổi ngay khi gõ.
 * - `fallbackRequester`: người đang lập khi chưa có phiếu (trang tạo).
 */
export function RequestFacts({
  request,
  draftNeedDates,
  fallbackRequester,
}: {
  request: ProductionRequestDetail | null
  draftNeedDates?: string[]
  fallbackRequester?: { name?: string; department?: string }
}) {
  const lines = request?.lines ?? []
  const approved = Boolean(request?.approved_at)
  const needDates = (draftNeedDates ?? lines.map((line) => line.need_date ?? ''))
    .filter(Boolean)
    .sort()
  const earliestNeed = draftNeedDates ? needDates[0] : (request?.earliest_need_date ?? needDates[0])

  //  Dự kiến có hàng muộn nhất và độ lệch so với ngày yêu cầu của chính dòng đó.
  const latestLine = lines
    .filter((line) => line.expected_date)
    .sort((a, b) => String(a.expected_date).localeCompare(String(b.expected_date)))
    .at(-1)
  const expected = request?.expected_date ?? latestLine?.expected_date ?? null
  const diff =
    request?.expected_diff_days ??
    (latestLine ? (dueNote(latestLine.expected_date, latestLine.need_date)?.days ?? null) : null)

  //  Số đơn: số máy chủ; máy chủ cũ thì đếm mã đơn không trùng qua orders[] của các dòng.
  const orderCount =
    request?.order_count ??
    (lines.length > 0 && lines.every((line) => line.orders !== undefined)
      ? new Set(lines.flatMap((line) => (line.orders ?? []).map((order) => order.order_code))).size
      : undefined)
  const waitingLines =
    request?.waiting_line_count ?? lines.filter((line) => Number(line.qty_remaining) > 0).length

  return (
    <>
      <PlainField label="Người lập" emptyText="Chưa có">
        {request?.requester_name ?? fallbackRequester?.name}
      </PlainField>
      <PlainField label="Phòng ban" emptyText="Chưa có">
        {request?.department_name || fallbackRequester?.department}
      </PlainField>
      <PlainField label="Ngày giờ lập" emptyText="Chưa có">
        {request && formatDateTimeSeconds(request.created_at ?? request.request_date)}
      </PlainField>
      <PlainField label="Yêu cầu sẵn kho sớm nhất" emptyText="Chưa có">
        {earliestNeed && formatDate(earliestNeed)}
      </PlainField>
      <PlainField label="Dự kiến có hàng muộn nhất" emptyText="Chưa có">
        {expected && (
          <>
            {formatDate(expected)}
            {diff != null && (
              <span
                className={cn(
                  'ml-1.5 text-xs',
                  diff > 0 ? 'text-destructive' : 'text-emerald-700 dark:text-emerald-400',
                )}
              >
                {diffText(diff)}
              </span>
            )}
          </>
        )}
      </PlainField>
      <PlainField label="Số đơn hàng đã lên" emptyText="Chưa có">
        {approved && orderCount !== undefined ? `${orderCount} đơn` : undefined}
      </PlainField>
      <PlainField label="Còn chờ lên đơn" emptyText="Chưa có">
        {/*  A1 chốt: số dòng còn chờ trên tổng số dòng, ví dụ 1/2 dòng. */}
        {approved ? `${waitingLines}/${lines.length} dòng` : undefined}
      </PlainField>
    </>
  )
}

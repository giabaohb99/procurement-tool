import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS, type StatusTone } from '@/shared/ui/status-tone'
import { orderStatusDef } from '../config/order-status'
import { RECEIVE_STATE_DEFS } from '../config/receive-state'
import type { ProductionProgressRow, ReceiveState } from '../types/production-progress'

function ToneBadge({ tone, label }: { tone: StatusTone; label: string }) {
  return (
    <Badge variant="outline" className={TONE_CLASS[tone]}>
      {label}
    </Badge>
  )
}

/** Trạng thái đơn, chữ lấy của máy chủ, màu lấy ở bảng 18 trạng thái. */
export function OrderStateBadge({ status, label }: { status: number; label: string }) {
  return <ToneBadge tone={orderStatusDef(status).tone} label={label} />
}

/** *Trễ đơn* hoặc *Lưu ý*: gửi đơn cho nơi gia công chậm so với ngày lập đơn. */
export function OrderWarningBadge({ warning }: { warning: 'late' | 'notice' }) {
  return warning === 'late' ? (
    <ToneBadge tone="danger" label="Trễ đơn" />
  ) : (
    <ToneBadge tone="pending" label="Lưu ý" />
  )
}

export function ReceiveStateBadge({ state }: { state: ReceiveState }) {
  return <ToneBadge {...RECEIVE_STATE_DEFS[state]} />
}

/** Kết quả Lab của lần nhập. Chưa gửi mẫu thì không có gì để hiện. */
export function LabResultBadge({ row }: { row: Pick<ProductionProgressRow, 'lab_result' | 'lab_sent_date'> }) {
  if (row.lab_result === 1) return <ToneBadge tone="done" label="Đạt" />
  if (row.lab_result === 2) return <ToneBadge tone="danger" label="Không đạt" />
  return row.lab_sent_date ? <ToneBadge tone="pending" label="Chờ kết quả" /> : null
}

export function FileCountBadge({ count }: { count: number }) {
  return count > 0 ? (
    <ToneBadge tone="progress" label={`${count} tệp`} />
  ) : (
    <ToneBadge tone="neutral" label="Chưa có chứng từ" />
  )
}

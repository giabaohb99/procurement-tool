import type { ReactNode } from 'react'

import { Badge } from '@/shared/ui/badge'
import type { OrderDateKey } from '../config/order-dates'
import type { OrderDetailLine, ProductionOrderDetail } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { FieldGroup, PlainField } from './detail-fields'
import { MilestoneTimeline, type Milestone } from './milestone-timeline'
import { ProgressBar } from './progress-bars'

/**
 * Các phần chỉ xem của chi tiết dòng, dùng chung cho đơn nháp (kể cả dòng chưa lưu) và đơn đã gửi, để hai hộp luôn có cùng
 * bộ trường (plan điều 74): chưa có gì thì số là 0, ngày ghi *Chưa có ngày*.
 */

const PRODUCE_LABEL: Record<OrderDetailLine['produce_label'], string> = {
  under: 'Chưa SX hết',
  exact: 'SX đủ',
  over: 'SX vượt',
}

export function LineMilestones({
  order,
  needDate,
  lastReturn,
  receivedNote,
  control,
}: {
  /** Trang tạo thì chưa có đơn. */
  order?: ProductionOrderDetail
  needDate: string | null | undefined
  lastReturn: string | null | undefined
  receivedNote?: string
  /** Ô sửa ngày đặt ngay trên mốc; trả `undefined` là chỉ xem. */
  control?: (field: OrderDateKey) => ReactNode
}) {
  const items: Milestone[] = [
    { key: 'sent', label: 'Gửi NCC', date: order?.sent_date, kind: 'done', control: control?.('sent_date') },
    { key: 'material', label: 'NCC đủ NVL', date: order?.material_ready_date, kind: 'done', control: control?.('material_ready_date') },
    { key: 'received', label: 'Nhận gần nhất', date: lastReturn, kind: 'done', note: receivedNote },
    { key: 'expected', label: 'Dự kiến có hàng', date: order?.expected_date, kind: 'plan', control: control?.('expected_date') },
    { key: 'need', label: 'Yêu cầu sẵn kho', date: needDate, kind: 'target' },
  ]
  return <MilestoneTimeline items={items} />
}

/** Dòng đã lưu; dòng mới gõ thì không có. */
type SavedLine = OrderDetailLine | undefined

/** Ba thanh tiến độ; `sent` là số gửi nơi gia công (đặt cộng mẫu), `ordered` là số đặt đang có trên màn. */
export function LineProgress({ line, sent, ordered }: { line: SavedLine; sent: number; ordered: number }) {
  return (
    <FieldGroup
      title="Tiến độ"
      aside={Number(line?.qty_produced) > 0 && line && <Badge variant="outline">{PRODUCE_LABEL[line.produce_label]}</Badge>}
      className="sm:grid-cols-1"
    >
      <ProgressBar label="Đã sản xuất" value={line?.qty_produced ?? 0} max={sent} />
      <ProgressBar label="Có hóa đơn" value={line?.qty_invoiced ?? 0} max={sent} />
      <ProgressBar label="Đã nhận về" value={line?.qty_received ?? 0} max={ordered} />
    </FieldGroup>
  )
}

/** Bốn số máy tính cuối nhóm *Số lượng*. */
export function LineQtyFacts({ line, sent, unit }: { line: SavedLine; sent: number; unit: string }) {
  const received = Number(line?.qty_received ?? 0)
  return (
    <>
      <PlainField label="Gửi NCC">
        {formatQty(sent)} {unit}
        <span className="ml-2 text-xs font-normal text-muted-foreground">đặt cộng mẫu</span>
      </PlainField>
      <PlainField label="Còn lại chưa SX">{formatQty(Math.max(0, sent - Number(line?.qty_produced ?? 0)))}</PlainField>
      <PlainField label="Đã trả hàng">{formatQty(line?.qty_returned ?? 0)}</PlainField>
      <PlainField label="Hóa đơn chưa nhận về">{formatQty(Math.max(0, Number(line?.qty_invoiced ?? 0) - received))}</PlainField>
    </>
  )
}

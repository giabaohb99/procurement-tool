import type { ReactNode } from 'react'

import { Label } from '@/shared/ui/label'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import { LineBomField, type BomLineRef } from '../additions/line-bom'
import { LineDateInput } from '../additions/line-dates'
import type { OrderDatesPatch, OrderDetailLine, ProductionOrderDetail } from '../types/production-order'
import { canEditOrderDate } from '../config/order-dates'
import { formatQty } from '../utils/format-qty'
import { DateCellInput } from './date-cell-input'
import { FieldGroup, PlainField, READ_ONLY_BOX } from './detail-fields'
import { RemainingQty } from './order-lines-table'
import { ReceivedProgress } from './received-progress'

/**
 * Các nhóm của popup dòng lặp lại ĐỦ mọi cột của bảng Sản phẩm (luật của chủ dự án 31/12/2026: popup là bản chi tiết đầy đủ của
 * dòng ngoài bảng). Tên trường giữ đúng tên cột; ô nào ngoài bảng sửa được thì ở đây cũng sửa được. Bài kiểm
 * `production-order-field-parity.test.tsx` canh việc này.
 */

/** Ô có nhãn chứa ô nhập hoặc nội dung tự vẽ. */
export function FigureField({ label, boxed = false, children }: { label: string; /** Chỉ xem: nền xám như `PlainField`. */ boxed?: boolean; children: ReactNode }) {
  return (
    <div className="flex min-w-0 flex-col gap-1.5">
      <Label>{label}</Label>
      <div data-slot={boxed ? 'value-box' : undefined} className={boxed ? READ_ONLY_BOX : 'text-sm'}>{children}</div>
    </div>
  )
}

/** Yêu cầu sẵn kho, NCC đủ NVL, Dự kiến có hàng của riêng sản phẩm. Dòng chưa lưu thì hai ngày sau ghi được khi đã lưu đơn. */
export function LineDatesGroup({ order, lineId, needDate, onNeedDate, onPatchDates }: { /** Sản phẩm lên trực tiếp: ngày cần ghi ngay trên đơn. */ onNeedDate?: (value: string) => void; order?: ProductionOrderDetail; lineId: number | null; needDate?: string | null; onPatchDates?: (patch: OrderDatesPatch) => Promise<unknown> }) {
  const date = (field: 'ready' | 'expected', label: string) =>
    order && lineId ? (
      <FigureField label={label} boxed={!onPatchDates || !canEditOrderDate(order, field === 'ready' ? 'material_ready_date' : 'expected_date')}>
        <LineDateInput order={order} lineId={lineId} field={field} needDate={needDate} label={`${label} trong chi tiết`} onPatchDates={onPatchDates} />
      </FigureField>
    ) : (
      <PlainField label={label} emptyText="Ghi được sau khi lưu đơn">
        {null}
      </PlainField>
    )
  return (
    <FieldGroup title="Ngày" className="lg:grid-cols-3">
      {onNeedDate ? (
        <FigureField label="Yêu cầu sẵn kho">
          <DateCellInput size="sm" aria-label="Yêu cầu sẵn kho trong chi tiết" value={needDate ?? ''} onChange={onNeedDate} />
        </FigureField>
      ) : (
        <PlainField label="Yêu cầu sẵn kho">{formatDate(needDate)}</PlainField>
      )}
      {date('ready', 'NCC đủ NVL')}
      {date('expected', 'Dự kiến có hàng')}
    </FieldGroup>
  )
}

/** Định mức dùng cho sản phẩm; đơn còn nháp thì chọn được, đã gửi duyệt thì chỉ xem. */
export function BomField({ line, readOnly, label }: { line: BomLineRef; readOnly: boolean; label: string }) {
  return (
    <FigureField label="Định mức" boxed={readOnly}>
      <LineBomField line={line} readOnly={readOnly} label={label} className="h-9 w-full" />
    </FigureField>
  )
}

/** Tạm tính trước thuế theo số đang có trong hộp. */
export function SubtotalField({ price, qty }: { price: string | number | null | undefined; qty: number }) {
  return (
    <PlainField label="Tạm tính" emptyText="Chưa có đơn giá">
      {Number(price) > 0 && formatMoney(Number(price) * qty)}
    </PlainField>
  )
}

/** Đã SX, Có hóa đơn, Đã nhận về, Còn lại chưa SX và hai số chỉ có trong chi tiết. */
export function LineProgressGroup({ line, ordered, sample, unit }: { line?: OrderDetailLine; ordered: number; sample: number; unit: string }) {
  const invoiced = Number(line?.qty_invoiced ?? 0)
  const received = Number(line?.qty_received ?? 0)
  return (
    <FieldGroup title="Tiến độ" className="lg:grid-cols-3">
      <PlainField label="Đã SX">
        {formatQty(line?.qty_produced ?? 0)} {unit}
      </PlainField>
      <PlainField label="Có hóa đơn">
        {formatQty(invoiced)} {unit}
      </PlainField>
      <FigureField label="Đã nhận về" boxed>
        <ReceivedProgress received={received} total={ordered} />
      </FigureField>
      <FigureField label="Còn lại chưa SX" boxed>{line ? <RemainingQty line={line} /> : formatQty(ordered + sample)}</FigureField>
      <PlainField label="Hóa đơn chưa nhận hàng về">
        {formatQty(Math.max(0, invoiced - received))} {unit}
      </PlainField>
      <PlainField label="Đã trả hàng">
        {formatQty(line?.qty_returned ?? 0)} {unit}
      </PlainField>
    </FieldGroup>
  )
}

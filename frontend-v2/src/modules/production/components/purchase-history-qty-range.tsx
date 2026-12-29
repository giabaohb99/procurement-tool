import { ChevronDown } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { QuickFilterField } from '@/shared/ui/quick-filter-sheet'
import { cn } from '@/shared/utils/cn'
import { isQtyRangeReversed, type PurchaseHistoryQtyField } from '../hooks/use-purchase-history-filters'
import { FIELD, ON_FIELD } from './bom-list-filter-fields'

interface PurchaseHistoryQtyRangeProps {
  field: PurchaseHistoryQtyField
  /** 0 là chưa nhập. */
  from: number
  to: number
  onChange: (patch: { qtyField?: PurchaseHistoryQtyField; qtyFrom?: number; qtyTo?: number }) => void
  /** Trong tờ trượt khổ điện thoại: hiện thẳng các ô, không mở thêm một lớp nữa. */
  stacked?: boolean
}

/** Cột số lượng là số có 15 chữ số phần nguyên, lớn hơn là máy chủ từ chối. */
const MAX_QTY = 999_999_999_999_999
const FIELDS: { value: PurchaseHistoryQtyField; label: string }[] = [
  { value: 'order', label: 'SL đặt' },
  { value: 'received', label: 'SL nhận' },
]

/** Chữ trên nút: *Số lượng: tất cả*, *SL nhận: từ 1.000*, *SL đặt: 1.000 – 2.000*. */
function describeRange(field: PurchaseHistoryQtyField, from: number, to: number): string {
  if (!from && !to) return 'Số lượng: tất cả'
  const label = FIELDS.find((f) => f.value === field)?.label
  const format = (value: number) => value.toLocaleString('vi-VN')
  if (from && to) return `${label}: ${format(from)} – ${format(to)}`
  return from ? `${label}: từ ${format(from)}` : `${label}: đến ${format(to)}`
}

/** Lọc theo khoảng số lượng: bấm nút, chọn SL đặt hay SL nhận rồi nhập từ, đến. Khoảng ngược thì viền đỏ kèm câu nhắc, bảng chưa lọc theo ô này. */
export function PurchaseHistoryQtyRange({ field, from, to, onChange, stacked }: PurchaseHistoryQtyRangeProps) {
  const reversed = isQtyRangeReversed(from, to)
  const inputClass = cn(reversed && 'border-destructive')
  const fields = (
    <div className="space-y-3">
      <div role="group" aria-label="Loại số lượng" className="grid grid-cols-2 gap-1.5">
        {FIELDS.map((f) => (
          <Button key={f.value} type="button" size="sm" variant={field === f.value ? 'default' : 'outline'} aria-pressed={field === f.value} onClick={() => onChange({ qtyField: f.value })}>
            {f.label}
          </Button>
        ))}
      </div>
      <div className="grid grid-cols-2 gap-1.5">
        <Label className="flex-col items-start gap-1 text-xs font-normal text-muted-foreground">
          Từ
          <NumberInput groupWhileTyping value={from} onChange={(qtyFrom) => onChange({ qtyFrom })} max={MAX_QTY} aria-label="Số lượng từ" className={inputClass} />
        </Label>
        <Label className="flex-col items-start gap-1 text-xs font-normal text-muted-foreground">
          Đến
          <NumberInput groupWhileTyping value={to} onChange={(qtyTo) => onChange({ qtyTo })} max={MAX_QTY} aria-label="Số lượng đến" className={inputClass} />
        </Label>
      </div>
      {reversed && <p role="alert" className="text-xs text-destructive">Số từ lớn hơn số đến</p>}
    </div>
  )
  if (stacked) return <QuickFilterField label="Số lượng">{fields}</QuickFilterField>

  const isOn = from > 0 || to > 0
  return (
    <Popover>
      <PopoverTrigger asChild>
        <Button type="button" variant="outline" className={cn(FIELD, 'justify-between gap-2 px-3 font-normal', isOn && ON_FIELD, reversed && 'border-destructive text-destructive')}>
          {describeRange(field, from, to)}
          <ChevronDown className="size-4 opacity-50" aria-hidden />
        </Button>
      </PopoverTrigger>
      <PopoverContent align="start" className="w-64 space-y-3 p-3">
        {fields}
        {isOn && (
          <Button type="button" variant="ghost" size="sm" className="w-full" onClick={() => onChange({ qtyFrom: 0, qtyTo: 0 })}>Bỏ lọc số lượng</Button>
        )}
      </PopoverContent>
    </Popover>
  )
}

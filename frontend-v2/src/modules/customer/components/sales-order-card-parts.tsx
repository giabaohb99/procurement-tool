import type { ReactNode } from 'react'

import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { DatePicker } from '@/shared/ui/date-picker'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { RequiredMark } from '@/shared/ui/required-mark'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import type { SalesOrderDraft } from '../types/sales-order'

/**
 * Khung một khối trên trang đơn hàng — khuôn thẻ Thông tin chung của YCMH: tiêu đề gạch dưới cùng số đo thẻ Trao đổi (C-09),
 * nội dung lưới 2 cột.
 */
export function SalesOrderCard({ title, actions, children }: { title: string; actions?: ReactNode; children: ReactNode }) {
  return (
    <Card className="gap-4 py-4">
      <CardHeader className="min-h-9 flex flex-row items-center justify-between gap-3 border-b px-4 pb-3!">
        <CardTitle className="text-base text-navy dark:text-foreground">{title}</CardTitle>
        {actions}
      </CardHeader>
      <CardContent className="grid gap-x-4 gap-y-3 px-4 md:grid-cols-2">{children}</CardContent>
    </Card>
  )
}

/**
 * Dòng gợi ý nhỏ dưới ô đang TẠM ẨN (chốt 10/12/2026, cho trang gọn); bật lại thì đổi cờ này, chữ gợi ý vẫn giữ trong mã.
 */
const SHOW_FIELD_HINTS = false

/** Một ô của khối: nhãn (kèm sao đỏ khi bắt buộc), giá trị, dòng gợi ý. `wide` trải hết 2 cột. */
export function SalesOrderField({
  label,
  htmlFor,
  required,
  locked,
  hint,
  wide,
  children,
}: {
  label: string
  htmlFor?: string
  required?: string
  locked?: boolean
  hint?: ReactNode
  wide?: boolean
  children: ReactNode
}) {
  return (
    <div className={cn('space-y-1.5', wide && 'md:col-span-2')}>
      <Label htmlFor={htmlFor} className={cn(locked && 'text-muted-foreground')}>
        {label}
        {required && <RequiredMark hint={required} />}
      </Label>
      {children}
      {SHOW_FIELD_HINTS && hint && <p className="text-xs text-muted-foreground">{hint}</p>}
    </div>
  )
}

type DraftDateKey = 'order_date' | 'production_due'

interface DraftInputProps<K> {
  field: K
  draft: SalesOrderDraft
  editable: boolean
  onChange: (patch: Partial<SalesOrderDraft>) => void
}

export function DraftDateInput({
  field,
  draft,
  editable,
  onChange,
  clearable = true,
}: DraftInputProps<DraftDateKey> & { clearable?: boolean }) {
  if (!editable) return <ReadOnlyValue>{formatDate(draft[field])}</ReadOnlyValue>
  return (
    <DatePicker
      id={`so-${field}`}
      value={draft[field] ?? ''}
      clearable={clearable}
      onChange={(v) => onChange({ [field]: v || (clearable ? null : draft[field]) })}
    />
  )
}

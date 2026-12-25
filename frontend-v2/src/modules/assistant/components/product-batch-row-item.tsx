import { AlertTriangle, Check } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { cn } from '@/shared/utils/cn'
import type { BatchRowError } from '../hooks/use-product-batch-confirm'
import type { ConfirmProductDraftResult, ProductBatchRow } from '../types/assistant'

interface ProductBatchRowItemProps {
  row: ProductBatchRow
  checked: boolean
  selectable: boolean
  created?: ConfirmProductDraftResult
  error?: BatchRowError
  onToggle: (checked: boolean) => void
  onOpen: (url: string) => void
}

/** Một dòng của bảng nhiều mã: ô tick, mã + tên, đặc điểm, rồi cảnh báo / câu hỏi / kết quả. */
export function ProductBatchRowItem({ row, checked, selectable, created, error, onToggle, onOpen }: ProductBatchRowItemProps) {
  const facts = [row.item_group, row.unit, ...row.details].filter(Boolean).join(' · ')
  const notes = created ? created.save_warnings : [row.problem, error?.message ?? '', ...row.warnings].filter(Boolean)
  const inputId = `product-batch-${row.confirm_token.slice(-12)}-${row.line}`

  return (
    <li className={cn('flex items-start gap-2 px-2.5 py-2', row.problem && 'bg-warning/10')}>
      {created ? (
        <Check aria-label="Đã tạo" className="mt-0.5 size-4 shrink-0 text-success" />
      ) : (
        <Checkbox
          id={inputId}
          className="mt-0.5"
          checked={checked}
          disabled={!selectable}
          aria-label={`Chọn dòng ${row.line}`}
          onCheckedChange={(value) => onToggle(value === true)}
        />
      )}
      <div className="min-w-0 flex-1 text-xs">
        <label htmlFor={inputId} className={cn('block break-words', selectable && 'cursor-pointer')}>
          <span className="font-medium">{row.code || `Dòng ${row.line}`}</span> {row.name || 'Chưa có tên'}
        </label>
        {facts ? <p className="break-words text-muted-foreground">{facts}</p> : null}
        {notes.map((text) => (
          <p key={text} className="mt-0.5 flex items-start gap-1">
            <AlertTriangle className="mt-px size-3.5 shrink-0 text-warning" />
            <span className="min-w-0 break-words">{text}</span>
          </p>
        ))}
      </div>
      {created ? (
        <Button type="button" size="sm" variant="ghost" className="h-6 shrink-0 px-2 text-xs" onClick={() => onOpen(created.url)}>
          Mở mã
        </Button>
      ) : null}
    </li>
  )
}

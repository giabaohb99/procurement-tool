import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import type { StatusOption } from '@/shared/constants/statuses'
import { cn } from '@/shared/utils/cn'

interface BomOptionSelectProps {
  value: number
  options: readonly StatusOption[]
  onChange: (value: number) => void
  disabled?: boolean
  ariaLabel: string
  className?: string
}

/** Ô chọn một giá trị trong bộ mã cố định (vai, cách tính, bên lo, mục đích): mã số lên máy chủ, nhãn chỉ để hiện. */
export function BomOptionSelect({ value, options, onChange, disabled, ariaLabel, className }: BomOptionSelectProps) {
  return (
    <Select value={String(value)} onValueChange={(next) => onChange(Number(next))} disabled={disabled}>
      <SelectTrigger size="sm" aria-label={ariaLabel} className={cn('w-full', className)}>
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        {options.map((o) => (
          <SelectItem key={o.value} value={o.value}>
            {o.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}

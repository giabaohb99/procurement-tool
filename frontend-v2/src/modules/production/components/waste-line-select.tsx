import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'

export interface WasteLineOption {
  value: number
  label: string
  /** Chữ mờ đi kèm. */
  hint?: string
}

interface WasteLineSelectProps {
  value: number
  options: WasteLineOption[]
  onChange: (value: number) => void
  label: string
  onOpenChange?: (isOpen: boolean) => void
  className?: string
}

function OptionText({ option }: { option: WasteLineOption }) {
  return (
    <span className="truncate">
      {option.label}
      {option.hint && <span className="ml-1.5 text-xs text-muted-foreground">{option.hint}</span>}
    </span>
  )
}

/** Ô chọn *Cách tính* trong bảng khoản hao hụt (duoc-CR-924). */
export function WasteLineSelect({ value, options, onChange, label, onOpenChange, className }: WasteLineSelectProps) {
  const selected = options.find((o) => o.value === value)
  return (
    <Select value={String(value)} onValueChange={(next) => onChange(Number(next))} onOpenChange={onOpenChange}>
      <SelectTrigger size="sm" aria-label={label} className={cn('w-full px-2', className)}>
        <SelectValue>{selected && <OptionText option={selected} />}</SelectValue>
      </SelectTrigger>
      <SelectContent>
        {options.map((option) => (
          <SelectItem key={option.value} value={String(option.value)}><OptionText option={option} /></SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}

import type { ReactNode } from 'react'

import { cn } from '@/shared/utils/cn'

interface AttributeChoicePillsProps {
  id: string
  label: string
  options: readonly { value: string; label: string }[]
  /** `null` là chưa chọn; bấm lại thẻ đang chọn thì về chưa chọn. */
  value: string | null
  onChange: (value: string | null) => void
  /** Nút phụ cuối hàng (thêm lựa chọn). */
  children?: ReactNode
}

/** Dãy thẻ bấm chọn một, như chọn màu / cỡ ở trang bán hàng (duoc-CR-886). */
export function AttributeChoicePills({ id, label, options, value, onChange, children }: AttributeChoicePillsProps) {
  return (
    <div id={id} role="group" aria-label={label} className="flex min-h-9 flex-wrap items-center gap-1.5">
      {options.map((o) => {
        const selected = o.value === value
        return (
          <button key={o.value} type="button" aria-pressed={selected} onClick={() => onChange(selected ? null : o.value)}
            className={cn(
              'min-h-9 cursor-pointer rounded-lg border bg-background px-3 py-1 text-sm break-words transition-colors outline-none hover:border-primary focus-visible:ring-2 focus-visible:ring-ring',
              selected && 'border-primary bg-primary/10 font-medium text-primary',
            )}>
            {o.label}
          </button>
        )
      })}
      {children}
    </div>
  )
}

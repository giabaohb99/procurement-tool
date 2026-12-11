import { useState } from 'react'

import { formatNumberVn, parseNumberVn } from '@/shared/ui/number-input'
import { Input } from '@/shared/ui/input'
import { cn } from '@/shared/utils/cn'

interface SignedNumberInputProps {
  value: number
  onChange: (value: number) => void
  ariaLabel?: string
  className?: string
}

/**
 * Ô số NHẬN DẤU ÂM — cho số chênh của phiếu điều chỉnh (dương là thừa, âm là thiếu). `NumberInput` chung chỉ nhận số không
 * âm nên không dùng được. Cùng cách gõ kiểu Việt Nam (phẩy thập phân, chấm hàng nghìn); chỉ ghi khi rời ô sau khi đã gõ.
 */
export function SignedNumberInput({ value, onChange, ariaLabel, className }: SignedNumberInputProps) {
  const [raw, setRaw] = useState<string | null>(null)
  const shown = raw ?? (value < 0 ? `-${formatNumberVn(-value)}` : formatNumberVn(value))

  return (
    <Input
      type="text"
      inputMode="decimal"
      aria-label={ariaLabel}
      className={cn('tabular-nums', className)}
      value={shown}
      onChange={(event) => setRaw(event.target.value.replace(/[^\d.,-]/g, ''))}
      onBlur={() => {
        if (raw === null) return
        const negative = raw.trim().startsWith('-')
        const magnitude = parseNumberVn(raw.replace(/-/g, ''))
        onChange(negative && magnitude ? -magnitude : magnitude)
        setRaw(null)
      }}
    />
  )
}

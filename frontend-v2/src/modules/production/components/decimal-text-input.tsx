import { useState } from 'react'

import { Input } from '@/shared/ui/input'
import { cn } from '@/shared/utils/cn'
import { formatDecimalInput, looksLikeThousandsSeparator, parseDecimalInput } from '../utils/decimal-text'

interface DecimalTextInputProps {
  /** Chuỗi chuẩn (dấu chấm) hoặc `null` khi trống. */
  value: string | null
  /** Gọi khi người gõ đổi sang một giá trị HỢP LỆ (chuỗi chuẩn, `null` khi xóa trống). Giá trị sai chỉ hiện lỗi, không gọi. */
  onChange: (value: string | null) => void
  /** Số lẻ tối đa của cột: 6 lượng, 4 tỷ trọng / lượng gốc, 2 hao hụt. */
  maxDecimals: number
  disabled?: boolean
  placeholder?: string
  className?: string
  'aria-label'?: string
  id?: string
}

/**
 * Ô nhập số thập phân dạng chuỗi của định mức (duoc-CR-824): giữ nguyên chữ người gõ, nhận `,` và `.`, trần số lẻ theo cột, trống là
 * `null` và `0` là `'0'`. Khác `NumberInput` (coi 0 là trống, đi qua `Number`). Enter không làm gì (không gửi biểu mẫu cha).
 */
export function DecimalTextInput({
  value,
  onChange,
  maxDecimals,
  disabled,
  placeholder,
  className,
  id,
  'aria-label': ariaLabel,
}: DecimalTextInputProps) {
  const [text, setText] = useState(formatDecimalInput(value))
  const [error, setError] = useState<string | null>(null)
  const [seen, setSeen] = useState(value)

  //  Giá trị cha đổi từ bên ngoài (mở bản khác, hoàn tác) mà khác điều đang gõ thì ô theo giá trị cha; không đè lúc người gõ dở `1,`.
  if (value !== seen) {
    setSeen(value)
    const typed = parseDecimalInput(text, maxDecimals)
    if (typed.error !== undefined || typed.value !== value) {
      setText(formatDecimalInput(value))
      setError(null)
    }
  }

  const handleChange = (next: string) => {
    setText(next)
    const parsed = parseDecimalInput(next, maxDecimals)
    if (parsed.error !== undefined) {
      setError(parsed.error)
      return
    }
    setError(null)
    setSeen(parsed.value)
    if (parsed.value !== value) onChange(parsed.value)
  }

  return (
    <div className="flex flex-col gap-0.5">
      <Input
        id={id}
        inputMode="decimal"
        autoComplete="off"
        value={text}
        disabled={disabled}
        placeholder={placeholder}
        aria-label={ariaLabel}
        aria-invalid={error ? true : undefined}
        className={cn('tabular-nums', error && 'border-destructive', className)}
        onChange={(e) => handleChange(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === 'Enter') e.preventDefault()
        }}
      />
      {error ? <span className="text-xs text-destructive">{error}</span> : null}
      {!error && maxDecimals >= 3 && looksLikeThousandsSeparator(text) ? (
        <span className="text-xs text-warning">Dấu chấm là dấu thập phân: {text} là {formatDecimalInput(parseDecimalInput(text, maxDecimals).value ?? null)}, không phải một nghìn.</span>
      ) : null}
    </div>
  )
}

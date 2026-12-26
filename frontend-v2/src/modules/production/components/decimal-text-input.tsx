import { useEffect, useRef, useState } from 'react'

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
  /** Ô LƯỢNG: `1.000` là một nghìn (xem `parseDecimalInput`). Tỷ trọng, hao hụt để mặc định: dấu chấm là thập phân. */
  groupThousands?: boolean
  /**
   * Báo ô đang chứa chữ SAI (`true`) hay đã hợp lệ / bị gỡ khỏi màn (`false`). Ô sai KHÔNG gọi `onChange` nên bản nháp của cha vẫn giữ số cũ:
   * nếu cha không biết ô đang sai thì Lưu sẽ gửi số cũ và báo thành công (rà mã đợt 1b, B1). Gỡ ô khỏi màn cũng báo `false`.
   */
  onInvalidChange?: (invalid: boolean) => void
  disabled?: boolean
  placeholder?: string
  className?: string
  'aria-label'?: string
  id?: string
}

/**
 * Ô nhập số thập phân dạng chuỗi của định mức (duoc-CR-824): giữ nguyên chữ người gõ, nhận `,` và `.` (ô lượng hiểu `1.000` là một nghìn), trần số lẻ theo cột, trống là
 * `null` và `0` là `'0'`. Khác `NumberInput` (coi 0 là trống, đi qua `Number`). Enter không làm gì (không gửi biểu mẫu cha).
 */
export function DecimalTextInput({
  value,
  onChange,
  maxDecimals,
  groupThousands = false,
  onInvalidChange,
  disabled,
  placeholder,
  className,
  id,
  'aria-label': ariaLabel,
}: DecimalTextInputProps) {
  const [text, setText] = useState(formatDecimalInput(value))
  const [error, setError] = useState<string | null>(null)
  const [seen, setSeen] = useState(value)
  const invalid = error !== null
  const notify = useRef(onInvalidChange)
  useEffect(() => {
    notify.current = onInvalidChange
  })
  useEffect(() => {
    notify.current?.(invalid)
    return () => notify.current?.(false)
  }, [invalid])

  //  Giá trị cha đổi từ bên ngoài (mở bản khác, hoàn tác) mà khác điều đang gõ thì ô theo giá trị cha; không đè lúc người gõ dở `1,`.
  if (value !== seen) {
    setSeen(value)
    const typed = parseDecimalInput(text, maxDecimals, groupThousands)
    if (typed.error !== undefined || typed.value !== value) {
      setText(formatDecimalInput(value))
      setError(null)
    }
  }

  const handleChange = (next: string) => {
    setText(next)
    const parsed = parseDecimalInput(next, maxDecimals, groupThousands)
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
      {!error && groupThousands && looksLikeThousandsSeparator(text) ? (
        <span className="text-xs text-warning">Hiểu là {text.trim().replace('.', '')}. Muốn số lẻ thì gõ {text.trim().replace('.', ',')}</span>
      ) : null}
    </div>
  )
}

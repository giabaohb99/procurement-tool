import { useState } from 'react'

import { Input } from '@/shared/ui/input'
import { cn } from '@/shared/utils/cn'
import { formatCountedQty, parseCountedQty } from '../utils/stock-doc-form'

interface CountedQtyInputProps {
  value: number | null
  onChange: (value: number | null) => void
  ariaLabel?: string
  className?: string
  /** Chữ mờ khi ô trống; mặc định *Chưa đếm*. Ô số dùng ngoài kiểm kê (ô *Thực xuất*, hộp *Nhận hàng*) truyền chữ riêng. */
  placeholder?: string
  invalid?: boolean
}

/**
 * Ô SỐ ĐẾM của dòng đếm (kiểm kê bản nhẹ). Khác `NumberInput` chung ở chỗ phân biệt ô trống (chưa đếm, chặn xác nhận) với
 * số 0 (đếm được không cái nào): `NumberInput` hiện 0 thành ô trống nên không dùng được. Gõ kiểu Việt Nam.
 *
 * Ghi số NGAY KHI GÕ (không đợi rời ô): bấm Lưu ngay sau khi gõ, hay ô bị gỡ (đóng hộp dòng, đổi chế độ bảng) đều không mất
 * số. Chữ đang gõ giữ nguyên tới khi rời ô hoặc nhấn Enter mới hiện lại dạng định dạng; Enter không gửi biểu mẫu cha.
 */
export function CountedQtyInput({
  value,
  onChange,
  ariaLabel,
  className,
  placeholder = 'Chưa đếm',
  invalid = false,
}: CountedQtyInputProps) {
  const [raw, setRaw] = useState<string | null>(null)

  return (
    <Input
      type="text"
      inputMode="decimal"
      aria-label={ariaLabel}
      aria-invalid={invalid || undefined}
      placeholder={placeholder}
      className={cn('tabular-nums', className)}
      value={raw ?? formatCountedQty(value)}
      onChange={(event) => {
        const next = event.target.value.replace(/[^\d.,]/g, '')
        setRaw(next)
        onChange(parseCountedQty(next))
      }}
      onKeyDown={(event) => {
        if (event.key !== 'Enter') return
        event.preventDefault()
        setRaw(null)
      }}
      onBlur={() => setRaw(null)}
    />
  )
}

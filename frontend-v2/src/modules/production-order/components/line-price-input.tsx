import { useState } from 'react'

import { Input } from '@/shared/ui/input'
import { cn } from '@/shared/utils/cn'
import { formatUnitPrice } from '@/shared/utils/format-money'
import { usePatchLinePrice } from '../hooks/use-production-orders'
import { SaveError } from './detail-fields'

/** Chuỗi số người gõ (dấu chấm ngăn nghìn, dấu phẩy thập phân kiểu Việt) đổi về chuỗi máy chủ nhận; trống là null. */
function toDecimal(text: string): string | null {
  const cleaned = text.trim().replace(/\./g, '').replace(',', '.')
  if (cleaned === '') return null
  return Number.isFinite(Number(cleaned)) && Number(cleaned) >= 0 ? cleaned : 'NaN'
}

const NOT_SAVED = 'Chưa lưu được, số vẫn giữ trong ô'

/** Ô đơn giá gia công trong bảng sản phẩm (plan điều 64): tự lưu khi rời ô hoặc Enter; hỏng thì giữ số và báo tại ô. */
export function LinePriceInput({
  orderId,
  lineId,
  label,
  price,
}: {
  orderId: number
  lineId: number
  label: string
  /** null là chưa có đơn giá. */
  price: string | null
}) {
  const patch = usePatchLinePrice(orderId)
  const shown = price == null ? '' : formatUnitPrice(price)
  const [text, setText] = useState(shown)
  const [base, setBase] = useState(shown)
  const [error, setError] = useState('')
  if (shown !== base) {
    setBase(shown)
    setText(shown)
  }

  const save = () => {
    const unit_price = toDecimal(text)
    if (unit_price === 'NaN') return setError('Gõ số, ví dụ 1.250')
    if (unit_price === toDecimal(shown)) return
    setError('')
    patch.mutate({ lineId, unit_price }, { onError: () => setError(NOT_SAVED) })
  }

  return (
    //  Bấm vào ô giá không được mở popup dòng.
    <div onClick={(event) => event.stopPropagation()}>
      <Input
        aria-label={label}
        inputMode="decimal"
        placeholder="Chưa có"
        value={text}
        aria-invalid={Boolean(error)}
        className={cn('h-8 text-right tabular-nums', error && 'border-destructive')}
        onChange={(event) => {
          setText(event.target.value)
          setError('')
        }}
        onBlur={save}
        onKeyDown={(event) => {
          if (event.key !== 'Enter') return
          event.preventDefault()
          event.currentTarget.blur()
        }}
      />
      <SaveError text={error} onRetry={error === NOT_SAVED ? save : undefined} />
    </div>
  )
}

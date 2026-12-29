import { useState } from 'react'

import { Input } from '@/shared/ui/input'
import { cn } from '@/shared/utils/cn'
import { formatUnitPrice } from '@/shared/utils/format-money'
import { useAutoSave } from '../hooks/use-auto-save'
import { usePatchLinePrice } from '../hooks/use-production-orders'
import { AutoSaveError, AutoSaveMark } from './detail-fields'

/** Chuỗi số người gõ (dấu chấm ngăn nghìn, dấu phẩy thập phân kiểu Việt) đổi về chuỗi máy chủ nhận; trống là null. */
function toDecimal(text: string): string | null {
  const cleaned = text.trim().replace(/\./g, '').replace(',', '.')
  if (cleaned === '') return null
  return Number.isFinite(Number(cleaned)) && Number(cleaned) >= 0 ? cleaned : 'NaN'
}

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
  const [invalid, setInvalid] = useState(false)
  const state = useAutoSave((unit_price: string | null) => patch.mutateAsync({ lineId, unit_price }), 'unit_price')
  if (shown !== base) {
    setBase(shown)
    setText(shown)
  }

  const save = () => {
    const unit_price = toDecimal(text)
    setInvalid(unit_price === 'NaN')
    if (unit_price === 'NaN') return
    if (unit_price !== toDecimal(shown)) state.save(unit_price)
    else if (state.failed) state.clear()
  }

  return (
    //  Bấm vào ô giá không được mở popup dòng.
    <div onClick={(event) => event.stopPropagation()}>
      <Input
        aria-label={label}
        inputMode="decimal"
        placeholder="Chưa có"
        value={text}
        aria-invalid={invalid || Boolean(state.failed)}
        className={cn('h-8 text-right tabular-nums', (invalid || state.failed) && 'border-destructive')}
        onChange={(event) => {
          setText(event.target.value)
          setInvalid(false)
        }}
        onBlur={save}
        onKeyDown={(event) => {
          if (event.key !== 'Enter') return
          event.preventDefault()
          event.currentTarget.blur()
        }}
      />
      {invalid && <p className="mt-1 text-xs whitespace-normal text-destructive">Gõ số, ví dụ 1.250</p>}
      {state.failed && !invalid && (
        <>
          <AutoSaveMark state={state} />
          <AutoSaveError state={state} />
        </>
      )}
    </div>
  )
}

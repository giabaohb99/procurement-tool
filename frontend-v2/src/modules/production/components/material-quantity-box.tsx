import { useId } from 'react'

import { Button } from '@/shared/ui/button'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { cn } from '@/shared/utils/cn'
import { MAX_CALC_QTY } from '../utils/bom-calc-scope'
import { formatDecimal } from '../utils/decimal-format'

/** Số lượng tính sẵn khi mở định mức. */
export const DEFAULT_NEED_QTY = 500
const QUICK_QUANTITIES = [100, DEFAULT_NEED_QTY, 1000, 5000]

interface MaterialQuantityBoxProps {
  qty: number
  unit: string
  onChange: (qty: number) => void
}

/** Ô *Số lượng sản xuất* ở thẻ bên của phần tính vật tư (duoc-CR-920): gõ số hoặc bấm số chọn nhanh; bỏ trống rồi rời ô thì về số tính sẵn. */
export function MaterialQuantityBox({ qty, unit, onChange }: MaterialQuantityBoxProps) {
  const id = useId()
  return (
    <div className="space-y-2 px-4 py-4">
      <Label htmlFor={id} className="text-sm font-medium">Số lượng sản xuất</Label>
      <div className="relative" onBlur={() => qty <= 0 && onChange(DEFAULT_NEED_QTY)}>
        <NumberInput groupWhileTyping id={id} className="h-11 pr-20 text-xl font-semibold md:text-xl" value={qty} max={MAX_CALC_QTY} onChange={onChange} />
        <span className="pointer-events-none absolute inset-y-0 right-3 flex items-center text-sm text-muted-foreground">{unit}</span>
      </div>
      <div className="grid grid-cols-4 gap-1.5" role="group" aria-label="Chọn nhanh số lượng">
        {QUICK_QUANTITIES.map((value) => (
          <Button key={value} type="button" size="sm" className={cn('px-0 tabular-nums', value === qty && 'border-primary bg-primary/5 text-primary')} variant="outline" aria-pressed={value === qty} onClick={() => onChange(value)}>
            {formatDecimal(value)}
          </Button>
        ))}
      </div>
    </div>
  )
}

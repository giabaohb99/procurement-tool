import { useEffect, useRef, useState } from 'react'

import { SearchSelect } from '@/shared/ui/search-select'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { usePackFactors } from '../hooks/use-pack-factors'
import { NO_PACK_FACTOR, packFactorOptions, packFactorValue } from '../utils/pack-entry'

interface LinePackFactorCellProps {
  productId: number | null
  unitId: number | null
  unitName: string
  stockUnit: string
  /** Quy cách của dòng: `null` = không có quy cách, 0 = chưa chọn. */
  factor: number | null
  onChange: (factor: number | null) => void
  ariaLabel: string
  className?: string
}

/**
 * Ô *Quy cách* của dòng phiếu kho lập tay, mục *Nhập theo đơn vị khác* (quy đổi đơn vị đợt 2, plan mục 5.2): cùng danh sách với
 * hộp Ghi lần nhận, thay ô hệ số gõ tay. Chưa chọn thì tự chọn quy cách lần trước của mã; đơn vị đổi được bằng hệ số chung (Kg ra
 * Gram) thì ghi hệ số đó, không hỏi.
 */
export function LinePackFactorCell({
  productId,
  unitId,
  unitName,
  stockUnit,
  factor,
  onChange,
  ariaLabel,
  className,
}: LinePackFactorCellProps) {
  const [keyword, setKeyword] = useState('')
  const { units, suggestions, selectedFactor } = usePackFactors(productId, unitId, Boolean(productId && unitId))
  const autoFactor = units.find((u) => u.id === unitId)?.auto_factor ?? null
  //  Gọi lại hàm mới nhất mà không chạy lại hiệu ứng mỗi lần dòng đổi.
  const onChangeRef = useRef(onChange)
  useEffect(() => {
    onChangeRef.current = onChange
  })
  useEffect(() => {
    if (autoFactor && autoFactor > 0) {
      if (factor !== autoFactor) onChangeRef.current(autoFactor)
    } else if (factor === 0 && selectedFactor) {
      onChangeRef.current(selectedFactor)
    }
  }, [autoFactor, selectedFactor, factor])

  if (autoFactor && autoFactor > 0) {
    return (
      <span className={cn('text-muted-foreground', className)}>
        1 {unitName} = {formatQuantity(autoFactor)} {stockUnit}
      </span>
    )
  }
  const current = factor && factor > 0 ? factor : null
  return (
    <SearchSelect
      ariaLabel={ariaLabel}
      value={factor === 0 ? '' : packFactorValue(current)}
      onChange={(value) => {
        onChange(value === NO_PACK_FACTOR ? null : Number(value))
        setKeyword('')
      }}
      options={packFactorOptions(suggestions, keyword, unitName, stockUnit, current)}
      placeholder={unitId ? 'Gõ số để tìm' : 'Chọn đơn vị trước'}
      disabled={!unitId || !productId}
      searchInTrigger
      onSearchChange={setKeyword}
      emptyMessage="Gõ số, ví dụ 36"
      className={className}
    />
  )
}

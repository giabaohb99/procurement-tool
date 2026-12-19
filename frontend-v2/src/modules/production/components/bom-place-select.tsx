import { useMemo, useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { cn } from '@/shared/utils/cn'
import { useLegalProcessorOptions } from '../hooks/use-legal-ref-options'

/** Giá trị của mục *làm trong nhà* (`processor_id = 0`). */
export const PLACE_IN_HOUSE = '0'

interface BomPlaceSelectProps {
  /** `allValue` (chưa lọc), `'0'` (làm trong nhà) hoặc id nơi gia công. */
  value: string
  onChange: (value: string) => void
  /** Giá trị và chữ của mục *tất cả* ở đầu danh sách (mỗi màn một tên giá trị riêng). */
  allValue: string
  allLabel: string
  stacked?: boolean
  compact?: boolean
  className?: string
}

/**
 * Ô lọc *Làm tại* của danh sách định mức và tab *Dùng trong sản phẩm* (duoc-CR-824, rà mã 2a N3): gõ để tìm nơi gia công tại máy chủ
 * (`GET /api/processors/options?q=`, tối đa 50 dòng mỗi lần tìm) thay vì chỉ có 50 nơi đầu tiên. Nơi đang chọn luôn nằm trong danh
 * sách dù kết quả tìm hiện tại không có nó (nhớ chữ đã thấy; chưa từng thấy thì hiện *Nơi gia công số N*).
 */
export function BomPlaceSelect({ value, onChange, allValue, allLabel, stacked, compact, className }: BomPlaceSelectProps) {
  const { can } = usePermission()
  const [keyword, setKeyword] = useState('')
  const [seen, setSeen] = useState<Record<string, string>>({})
  const found = useLegalProcessorOptions(keyword, can('bom', 'read') || can('legal_name', 'read')).options
  const options = useMemo<SearchSelectOption[]>(() => {
    const head: SearchSelectOption[] = [{ value: allValue, label: allLabel }, { value: PLACE_IN_HOUSE, label: 'Làm trong nhà' }]
    const known = found.some((o) => o.value === value) || value === allValue || value === PLACE_IN_HOUSE
    const current = known ? [] : [{ value, label: seen[value] ?? `Nơi gia công số ${value}` }]
    return [...head, ...current, ...found]
  }, [found, value, allValue, allLabel, seen])
  const pick = (next: string) => {
    const label = found.find((o) => o.value === next)?.label
    if (label) setSeen((s) => ({ ...s, [next]: label }))
    onChange(next === '' ? allValue : next)
  }
  return (
    <SearchSelect
      ariaLabel="Làm tại"
      size={compact || stacked ? 'default' : 'sm'}
      value={value}
      options={options}
      onChange={pick}
      onSearchChange={setKeyword}
      searchPlaceholder="Gõ mã hoặc tên nơi gia công"
      className={cn(stacked ? 'w-full' : 'w-full md:w-52', className)}
    />
  )
}

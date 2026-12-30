import { X } from 'lucide-react'

import { BOM_PURPOSE, BOM_STATUS, ITEM_ROLE } from '@/shared/constants/statuses'
import { formatDate } from '@/shared/utils/format-date'
import { ALL, BOM_LIST_KEYS as K, BOM_VALIDITY_CHOICES, type BomListFilterValues } from '../hooks/use-bom-list-filters'
import { useBomFilterProduct } from '../hooks/use-bom-filter-product'
import { useLegalProcessorOptions } from '../hooks/use-legal-ref-options'
import { useWasteSets } from '../hooks/use-waste-sets'
import { PLACE_IN_HOUSE } from './bom-place-select'

interface BomActiveFilterChipsProps {
  values: BomListFilterValues
  setFilter: (patch: Record<string, string | null>) => void
  /** Điện thoại: mọi ô lọc nằm trong tờ trượt nên bày thẻ của cả các ô thường dùng, thành một dải cuộn ngang. */
  mobile?: boolean
}

const describeRange = (label: string, from: string, to: string) =>
  from && to ? `${label}: ${formatDate(from)} – ${formatDate(to)}` : from ? `${label}: từ ${formatDate(from)}` : `${label}: đến ${formatDate(to)}`

/** Thẻ của từng bộ lọc đang bật: thấy ngay đang lọc gì mà không phải mở hộp, bấm thẻ là bỏ lọc đó. */
export function BomActiveFilterChips({ values: v, setFilter, mobile = false }: BomActiveFilterChipsProps) {
  const { product } = useBomFilterProduct(v.component === ALL ? null : Number(v.component))
  const { data: wasteSets } = useWasteSets(v.wasteSet !== ALL)
  const needsPlace = mobile && v.processor !== ALL && v.processor !== PLACE_IN_HOUSE
  const { options: places } = useLegalProcessorOptions('', needsPlace)
  const chips: { text: string; keys: string[] }[] = []
  if (mobile) {
    const labelOf = (options: readonly { value: string; label: string }[], value: string) => options.find((o) => o.value === value)?.label ?? value
    if (v.statuses.length) chips.push({ text: v.statuses.map((s) => labelOf(BOM_STATUS, s)).join(', '), keys: [K.status] })
    if (v.processor !== ALL) chips.push({ text: needsPlace ? `Làm tại: ${places.find((p) => p.value === v.processor)?.label ?? `nơi số ${v.processor}`}` : 'Làm trong nhà', keys: [K.processor] })
    if (v.purpose !== ALL) chips.push({ text: `Mục đích: ${labelOf(BOM_PURPOSE, v.purpose)}`, keys: [K.purpose] })
    if (v.isDefault !== ALL) chips.push({ text: v.isDefault === 'true' ? 'Bản mặc định' : 'Không phải mặc định', keys: [K.isDefault] })
    if (v.validity !== ALL) chips.push({ text: labelOf(BOM_VALIDITY_CHOICES, v.validity), keys: [K.validity] })
  }
  if (v.component !== ALL) chips.push({ text: `Có vật tư: ${product?.code ?? `mã số ${v.component}`}`, keys: [K.component] })
  if (v.role !== ALL) chips.push({ text: `Loại mã: ${ITEM_ROLE.find((o) => o.value === v.role)?.label ?? v.role}`, keys: [K.role] })
  if (v.carton !== ALL) chips.push({ text: `Quy cách thùng: ${Number(v.carton).toLocaleString('vi-VN')}`, keys: [K.carton] })
  if (v.wasteSet !== ALL) chips.push({ text: `Bộ hao hụt: ${wasteSets?.find((s) => String(s.id) === v.wasteSet)?.name ?? `số ${v.wasteSet}`}`, keys: [K.wasteSet] })
  if (v.unnamed !== ALL) chips.push({ text: v.unnamed === 'true' ? 'Còn dòng thiếu mã' : 'Các dòng đã đủ mã', keys: [K.unnamed] })
  if (v.revision !== ALL) chips.push({ text: v.revision === 'true' ? 'Bản thay' : 'Bản gốc', keys: [K.revision] })
  if (v.validFrom || v.validTo) chips.push({ text: describeRange('Hiệu lực', v.validFrom, v.validTo), keys: [K.validFrom, K.validTo] })
  if (v.from || v.to) chips.push({ text: describeRange('Cập nhật', v.from, v.to), keys: [K.from, K.to] })

  if (chips.length === 0) return null
  const buttons = chips.map((c) => (
    <button key={c.keys[0]} type="button" aria-label={`Bỏ lọc ${c.text}`} onClick={() => setFilter(Object.fromEntries(c.keys.map((k) => [k, null])))}
      className="inline-flex h-7 max-w-full shrink-0 items-center gap-1 rounded-full bg-primary/10 pr-2 pl-3 text-xs font-medium text-primary transition-colors outline-none hover:bg-primary/20 focus-visible:ring-[3px] focus-visible:ring-ring/50">
      <span className="truncate">{c.text}</span>
      <X className="size-3.5 shrink-0" aria-hidden />
    </button>
  ))
  if (!mobile) return buttons
  return (
    <div role="group" aria-label="Bộ lọc đang bật" className="flex items-center gap-1.5 overflow-x-auto [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
      {buttons}
    </div>
  )
}

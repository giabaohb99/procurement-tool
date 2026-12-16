import { X } from 'lucide-react'
import { useEffect, useRef } from 'react'

import { OPERATOR_LABELS, useOptionalFilterContext } from '@/shared/conditional-filter'
import type { FilterRow, FilterValue } from '@/shared/conditional-filter/types'
import { cn } from '@/shared/utils/cn'
import type { QuickFilterConfig } from './types'
import { useCrudSourceOptions } from './use-crud'

/** Một chip bộ lọc đang bật: chữ + nút xóa riêng. */
function FilterChip({ label, onRemove }: { label: string; onRemove: () => void }) {
  return (
    <span className="inline-flex h-7 max-w-[14rem] shrink-0 items-center gap-1 rounded-full border bg-primary/5 pr-1 pl-3 text-xs text-foreground">
      <span className="truncate">{label}</span>
      <button
        type="button"
        aria-label={`Bỏ lọc ${label}`}
        className="flex size-6 shrink-0 items-center justify-center rounded-full text-muted-foreground hover:bg-muted hover:text-foreground"
        onClick={onRemove}
      >
        <X className="size-3.5" aria-hidden />
      </button>
    </span>
  )
}

/** Chip của một ô lọc nhanh: nhãn giá trị lấy từ `options` tĩnh, hoặc từ máy chủ (cùng khóa cache với ô chọn trong tờ trượt). */
function QuickFilterChip({
  filter,
  value,
  onRemove,
}: {
  filter: QuickFilterConfig
  value: string
  onRemove: () => void
}) {
  const { data: remote } = useCrudSourceOptions(
    filter.sourceUrl && !filter.options ? { url: filter.sourceUrl } : undefined,
  )
  const hit = (filter.options ?? remote ?? []).find((o) => String(o.value) === value)
  return <FilterChip label={`${filter.label}: ${hit?.label ?? value}`} onRemove={onRemove} />
}

/** Giá trị điều kiện nâng cao thành chữ ngắn: nhãn lựa chọn nếu có, không thì chính giá trị. */
function formatConditionValue(row: FilterRow): string {
  const labelOf = (v: string) => row.field?.options?.find((o) => o.value === v)?.label ?? v
  const value: FilterValue = row.value
  if (value === null || value === undefined) return ''
  if (typeof value === 'boolean') return value ? 'có' : 'không'
  if (Array.isArray(value)) return value.map((v) => labelOf(String(v))).join(' – ')
  return labelOf(String(value))
}

interface CrudMobileFilterChipsProps {
  quickFilters: QuickFilterConfig[]
  getQuickValue: (key: string) => string
  onClearQuick: (key: string) => void
  onClearAll: () => void
}

/**
 * Dải chip các bộ lọc ĐANG BẬT ở khổ điện thoại (duoc-CR-833): cuộn ngang một hàng, bỏ từng chip, cuối dải có Xóa lọc.
 * Không có bộ lọc nào bật thì không dựng gì (không để lại khoảng trống).
 */
export function CrudMobileFilterChips({
  quickFilters,
  getQuickValue,
  onClearQuick,
  onClearAll,
}: CrudMobileFilterChipsProps) {
  const filter = useOptionalFilterContext()
  //  `removeRow` chỉ sửa bản NHÁP, `apply` đọc bản nháp lúc gọi — gọi liền nhau thì `apply` còn thấy state cũ. Đặt cờ rồi
  //  áp dụng ở lần dựng sau, khi `apply` đã là bản mới.
  const applyPending = useRef(false)
  const apply = filter?.apply
  useEffect(() => {
    if (applyPending.current && apply) {
      applyPending.current = false
      apply()
    }
  }, [apply])

  const quick = quickFilters.filter((qf) => {
    const v = getQuickValue(qf.key)
    return v !== '' && v !== 'all'
  })
  const conditions = (filter?.appliedState.rows ?? []).filter((r) => r.field && r.operator)
  if (quick.length + conditions.length === 0) return null

  return (
    <div
      role="group"
      aria-label="Bộ lọc đang bật"
      className={cn('-mx-3 flex items-center gap-1.5 overflow-x-auto px-3 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden')}
    >
      <button
        type="button"
        className="h-7 shrink-0 rounded-full px-3 text-xs font-medium text-primary hover:bg-primary/10"
        onClick={onClearAll}
      >
        Xóa lọc
      </button>
      {quick.map((qf) => (
        <QuickFilterChip
          key={qf.key}
          filter={qf}
          value={getQuickValue(qf.key)}
          onRemove={() => onClearQuick(qf.key)}
        />
      ))}
      {conditions.map((row) => (
        <FilterChip
          key={row.id}
          label={`${row.field?.label} ${OPERATOR_LABELS[row.operator!]} ${formatConditionValue(row)}`.trim()}
          onRemove={() => {
            filter?.removeRow(row.id)
            applyPending.current = true
          }}
        />
      ))}
    </div>
  )
}

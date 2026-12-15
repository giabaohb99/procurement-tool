import { useMemo, useState } from 'react'
import { useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { BOM_STATUS_CODE } from '@/shared/constants/statuses'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { bomApi } from '../api/bom-api'

interface BomPinSelectProps {
  /** Mã thành phần của dòng; chưa có mã thì không ghim được. */
  componentId: number | null
  /** Bản đang ghim (id) và mã của nó (BE-10), có thể đã không còn hiệu lực. */
  pinnedId: number | null
  pinnedCode: string
  onChange: (id: number | null, code: string) => void
  disabled?: boolean
}

/**
 * Ô chọn bản của bán thành phẩm để GHIM (phase 02 mục 4.6): chỉ liệt kê bản đang hiệu lực của mã thành phần. Bản đang ghim luôn
 * có trong danh sách dù không còn hiệu lực (ô Radix không hiện trống); thiếu mã bản thì ghi *bản #id*.
 */
export function BomPinSelect({ componentId, pinnedId, pinnedCode, onChange, disabled }: BomPinSelectProps) {
  //  Bảng 200 dòng mà dòng nào cũng gọi `GET /api/boms` lúc mở là 200 lượt thừa: chỉ tải khi chuột rê vào hoặc ô nhận tiêu điểm.
  const [wanted, setWanted] = useState(false)
  const params = { product_id: componentId ?? 0, status: [BOM_STATUS_CODE.ACTIVE], page_size: 50 }
  const { data, isLoading } = useQuery({
    queryKey: queryKeys.production.boms(params),
    queryFn: () => bomApi.list({ product_id: componentId as number, status: [BOM_STATUS_CODE.ACTIVE], page_size: 50 }),
    enabled: wanted && componentId !== null && !disabled,
    staleTime: 60 * 1000,
  })

  const options = useMemo<SearchSelectOption[]>(() => {
    const list: SearchSelectOption[] = (data?.items ?? []).map((b) => ({ value: String(b.id), label: b.code, hint: `bản ${b.version_no}` }))
    if (pinnedId !== null && !list.some((o) => o.value === String(pinnedId))) {
      list.unshift({ value: String(pinnedId), label: pinnedCode || `bản #${pinnedId}` })
    }
    return list
  }, [data, pinnedId, pinnedCode])

  if (componentId === null) return <span className="text-muted-foreground">—</span>
  return (
    <div onPointerEnter={() => setWanted(true)} onFocusCapture={() => setWanted(true)}>
    <SearchSelect
      value={pinnedId === null ? '' : String(pinnedId)}
      options={options}
      onChange={(next) => {
        if (next === (pinnedId === null ? '' : String(pinnedId))) return
        onChange(next === '' ? null : Number(next), options.find((o) => o.value === next)?.label ?? '')
      }}
      disabled={disabled}
      clearable
      wrap
      size="sm"
      ariaLabel="Ghim bản"
      placeholder="Không ghim"
      emptyMessage={isLoading ? 'Đang tải…' : 'Mã này chưa có định mức'}
    />
    </div>
  )
}

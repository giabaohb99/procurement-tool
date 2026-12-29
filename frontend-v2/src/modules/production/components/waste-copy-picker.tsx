import { useState } from 'react'

import { SearchSelect } from '@/shared/ui/search-select'
import { useBomWasteSources } from '../hooks/use-bom-waste'

/** Ô chọn định mức khác để chép khoản hao hụt. */
export function WasteCopyPicker({ bomId, onPick }: { bomId: number; onPick: (sourceId: number, code: string) => void }) {
  const [keyword, setKeyword] = useState('')
  const sources = useBomWasteSources(keyword)
  const items = (sources.data?.items ?? []).filter((b) => b.id !== bomId)
  return (
    <SearchSelect
      ariaLabel="Chép từ định mức khác"
      size="sm"
      value=""
      options={items.map((b) => ({ value: String(b.id), label: b.code, hint: b.product_name, keywords: `${b.product_code} ${b.product_name}` }))}
      placeholder="Chép từ định mức khác"
      searchPlaceholder="Tìm mã sản phẩm…"
      emptyMessage={sources.isFetching ? 'Đang tìm…' : 'Không có định mức nào khớp'}
      onSearchChange={setKeyword}
      onChange={(value) => {
        const source = items.find((b) => String(b.id) === value)
        if (source) onPick(source.id, source.code)
      }}
    />
  )
}

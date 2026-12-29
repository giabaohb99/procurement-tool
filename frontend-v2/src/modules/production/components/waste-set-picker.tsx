import { SearchSelect } from '@/shared/ui/search-select'
import { useWasteSets } from '../hooks/use-waste-sets'
import { summarizeItemNames } from '../utils/waste-set-text'

/** Ô *Chọn bộ hao hụt* của định mức: bộ hay dùng lên trước, dưới tên là các khoản sẽ thêm. */
export function WasteSetPicker({ onPick }: { onPick: (setId: number, name: string) => void }) {
  const { data = [], isLoading, isError } = useWasteSets()
  const hasFavorite = data.some((s) => s.is_favorite)
  const readGroup = (isFavorite: boolean) => (isFavorite ? 'Hay dùng' : 'Bộ khác')
  return (
    <SearchSelect
      ariaLabel="Chọn bộ hao hụt"
      size="sm"
      value=""
      options={data.map((s) => ({
        value: String(s.id),
        label: s.name,
        hint: summarizeItemNames(s.item_names),
        keywords: s.item_names.join(' '),
        group: hasFavorite ? readGroup(s.is_favorite) : undefined,
      }))}
      placeholder="Chọn bộ hao hụt"
      searchPlaceholder="Tìm bộ hoặc khoản…"
      emptyMessage={isLoading ? 'Đang tải…' : isError ? 'Không tải được bộ hao hụt' : 'Chưa có bộ nào khớp'}
      onChange={(value) => {
        const picked = data.find((s) => String(s.id) === value)
        if (picked) onPick(picked.id, picked.name)
      }}
    />
  )
}

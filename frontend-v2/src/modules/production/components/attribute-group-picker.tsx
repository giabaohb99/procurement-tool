import { useMemo, useState } from 'react'

import { Checkbox } from '@/shared/ui/checkbox'
import { SearchField } from '@/shared/ui/search-field'
import { stripDiacritics } from '@/shared/utils/vn-text'
import { useItemGroupRefs } from '../hooks/use-attributes'

interface AttributeGroupPickerProps {
  picked: ReadonlySet<number>
  onChange: (next: Set<number>) => void
  /** Phân loại đứng trên cùng: tập đang gắn LÚC MỞ, để dòng không nhảy chỗ khi vừa tích. */
  pinned?: ReadonlySet<number>
  disabled?: boolean
}

/** Danh sách phân loại có ô tích và ô tìm (duoc-CR-886), dùng ở hộp *Chọn phân loại*. */
export function AttributeGroupPicker({ picked, onChange, pinned, disabled }: AttributeGroupPickerProps) {
  const { data: groups = [], isLoading } = useItemGroupRefs()
  const [keyword, setKeyword] = useState('')
  const shown = useMemo(() => {
    const needle = stripDiacritics(keyword.trim())
    const rank = (id: number) => Number(!pinned?.has(id))
    return groups
      .filter((g) => stripDiacritics(g.name).includes(needle))
      .sort((a, b) => rank(a.id) - rank(b.id) || a.name.localeCompare(b.name, 'vi') || a.id - b.id)
  }, [groups, keyword, pinned])
  const allShownPicked = shown.length > 0 && shown.every((g) => picked.has(g.id))

  const toggle = (id: number) => {
    const next = new Set(picked)
    if (!next.delete(id)) next.add(id)
    onChange(next)
  }
  const toggleShown = () => {
    const next = new Set(picked)
    for (const g of shown) {
      if (allShownPicked) next.delete(g.id)
      else next.add(g.id)
    }
    onChange(next)
  }

  return (
    <div className="space-y-2">
      <SearchField value={keyword} onChange={setKeyword} aria-label="Tìm phân loại" placeholder="Tìm phân loại, ví dụ chai…" />
      {/*  `relative` là bắt buộc: ô tích của Radix kèm một ô ẩn định vị tuyệt đối, thiếu nó thì các ô ẩn tràn khỏi khung cuộn, kéo dài cả hộp thoại. */}
      <ul className="relative h-72 overflow-y-auto rounded-md border">
        {/*  Chọn cả nhóm chỉ có nghĩa khi đã lọc (gõ "chai" rồi tích hết các loại chai). */}
        {keyword.trim() !== '' && shown.length > 1 && (
          <li className="border-b">
            <label className="flex min-h-10 cursor-pointer items-center gap-3 px-3 py-1.5 text-sm font-medium hover:bg-muted/50">
              <Checkbox checked={allShownPicked} disabled={disabled} onCheckedChange={toggleShown} />
              Tất cả {shown.length} phân loại đang hiện
            </label>
          </li>
        )}
        {shown.map((g) => (
          <li key={g.id}>
            <label className="flex min-h-10 cursor-pointer items-center gap-3 px-3 py-1.5 text-sm hover:bg-muted/50">
              <Checkbox checked={picked.has(g.id)} disabled={disabled} onCheckedChange={() => toggle(g.id)} />
              <span className="min-w-0 break-words">{g.name}</span>
            </label>
          </li>
        ))}
        {shown.length === 0 && <li className="p-3 text-sm text-muted-foreground">{isLoading ? 'Đang tải…' : 'Không có phân loại nào khớp.'}</li>}
      </ul>
    </div>
  )
}

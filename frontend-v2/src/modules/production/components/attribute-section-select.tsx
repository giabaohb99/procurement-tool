import { SearchSelect } from '@/shared/ui/search-select'
import { useAttributeSections } from '../hooks/use-attribute-sections'
import { REST_SECTION_NAME } from '../utils/attribute-section'

interface AttributeSectionSelectProps {
  id: string
  value: number | null
  onChange: (sectionId: number | null) => void
}

/** Ô chọn nhóm cho một thuộc tính (duoc-CR-895); để trống là nằm ở *Khác*. */
export function AttributeSectionSelect({ id, value, onChange }: AttributeSectionSelectProps) {
  const { data: sections = [] } = useAttributeSections()
  return (
    <SearchSelect id={id} clearable value={value === null ? '' : String(value)} onChange={(next) => onChange(next ? Number(next) : null)}
      placeholder={REST_SECTION_NAME} searchPlaceholder="Tìm nhóm…" options={sections.map((s) => ({ value: String(s.id), label: s.name }))} />
  )
}

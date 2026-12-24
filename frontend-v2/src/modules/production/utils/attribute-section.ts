import type { AttributeSection } from '../types/attribute'

/** Tên chỗ của thuộc tính chưa xếp nhóm; máy chủ không cho đặt nhóm trùng tên này. */
export const REST_SECTION_NAME = 'Khác'

type SectionCard<T> = { key: string; title: string; items: T[] }

/** Chia thành các thẻ theo nhóm, đúng thứ tự nhóm, *Khác* đứng cuối; nhóm không có gì thì không ra thẻ. Trong thẻ giữ thứ tự đưa vào. */
export function groupBySection<T>(items: readonly T[], getSection: (item: T) => AttributeSection | null | undefined): SectionCard<T>[] {
  const cards = new Map<number, SectionCard<T> & { order: number }>()
  for (const item of items) {
    const section = getSection(item)
    const id = section?.id ?? 0
    const card = cards.get(id)
    if (card) card.items.push(item)
    else cards.set(id, { key: String(id), title: section?.name ?? REST_SECTION_NAME, order: section?.sort_order ?? Infinity, items: [item] })
  }
  const sorted = [...cards.values()].sort((a, b) => (a.order === b.order ? Number(a.key) - Number(b.key) : a.order - b.order))
  //  Chưa dùng nhóm nào thì gọi là *Khác* chẳng khác với cái gì cả.
  if (sorted.length === 1 && sorted[0].key === '0') return [{ ...sorted[0], title: 'Thông tin' }]
  return sorted
}

/** Danh sách id sau khi dời một mục lên (-1) hoặc xuống (1). */
export function moveId(ids: readonly number[], id: number, step: -1 | 1): number[] {
  const from = ids.indexOf(id)
  const to = from + step
  if (from < 0 || to < 0 || to >= ids.length) return [...ids]
  const next = [...ids]
  next.splice(from, 1)
  next.splice(to, 0, id)
  return next
}

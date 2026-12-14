import type { ProductAttributeField } from '../types/item-master'

export interface AttributeSection {
  /** Tiêu đề nhóm; rỗng = nhóm không tên (không vẽ tiêu đề). */
  title: string
  fields: ProductAttributeField[]
}

/** Tiêu đề nhóm gom các thuộc tính riêng của mã khi khối Thuộc tính có chia nhóm. */
export const EXTRA_SECTION_TITLE = 'Thuộc tính riêng'

/**
 * Chia ô thuộc tính của một mã thành từng nhóm theo `section` khai ở bộ thuộc tính của loại mã (kế hoạch 261207, 08/12/2026).
 *
 * - Không ô nào có nhóm: trả MỘT nhóm không tên gồm mọi ô, giữ đúng giao diện cũ của các loại mã chưa chia nhóm.
 * - Có nhóm: nhóm xếp theo thứ tự ô đầu tiên của nhóm xuất hiện; ô không khai nhóm gom vào nhóm không tên đứng đầu; thuộc tính
 *   riêng của mã (không thuộc loại mã) gom vào nhóm *Thuộc tính riêng* đứng cuối.
 */
export function groupAttributeSections(
  typeFields: ProductAttributeField[],
  extras: ProductAttributeField[],
): AttributeSection[] {
  const hasSections = typeFields.some((f) => (f.section ?? '').trim() !== '')
  if (!hasSections) {
    const all = [...typeFields, ...extras]
    return all.length ? [{ title: '', fields: all }] : []
  }
  const order: string[] = []
  const byTitle = new Map<string, ProductAttributeField[]>()
  for (const f of typeFields) {
    const title = (f.section ?? '').trim()
    if (!byTitle.has(title)) {
      byTitle.set(title, [])
      order.push(title)
    }
    byTitle.get(title)!.push(f)
  }
  //  Nhóm không tên đứng đầu: đó là các ô chung của loại mã chưa được xếp vào nhóm nào.
  const titles = [...order.filter((t) => t === ''), ...order.filter((t) => t !== '')]
  const sections = titles.map((title) => ({ title, fields: byTitle.get(title)! }))
  if (extras.length) sections.push({ title: EXTRA_SECTION_TITLE, fields: extras })
  return sections
}

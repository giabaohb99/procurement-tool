import { stripDiacritics } from '@/shared/utils/vn-text'

/** Thêm các dòng vừa gõ / dán vào danh sách lựa chọn; bỏ dòng trống và dòng trùng (không phân biệt hoa thường, dấu, như máy chủ). */
export function addOptionTags(current: readonly string[], text: string): string[] {
  const next = [...current]
  const seen = new Set(current.map((label) => stripDiacritics(label)))
  for (const line of text.split(/\r?\n/)) {
    const label = line.trim().slice(0, 100)
    if (!label || seen.has(stripDiacritics(label))) continue
    seen.add(stripDiacritics(label))
    next.push(label)
  }
  return next
}

/** Số khóa tối đa bày ra một ô — dữ liệu nhóm kiểm có trần 4 KB, đổ hết vào ô bảng thì một dòng cao cả màn. */
const MAX_PAIRS = 4

/**
 * Tóm tắt dữ liệu riêng của một nhóm kiểm (JSON tự do, máy chủ trần 4 KB) thành một dòng chữ "khóa: giá trị · …" để bày trong
 * ô bảng. Bỏ giá trị rỗng; mảng ghép bằng dấu phẩy; đối tượng lồng nhau chỉ ghi "…" (không bung cả cây vào ô); quá
 * `MAX_PAIRS` khóa thì thêm "+n".
 */
export function summarizeCheckData(data: Record<string, unknown> | null | undefined): string {
  if (!data || typeof data !== 'object' || Array.isArray(data)) return ''
  const pairs: string[] = []
  for (const [key, value] of Object.entries(data)) {
    if (value === null || value === undefined || value === '') continue
    let text: string
    if (Array.isArray(value)) text = value.map((v) => (typeof v === 'object' && v !== null ? '…' : String(v))).join(', ')
    else if (typeof value === 'object') text = '…'
    else if (typeof value === 'boolean') text = value ? 'Có' : 'Không'
    else text = String(value)
    if (!text) continue
    pairs.push(`${key}: ${text}`)
  }
  if (pairs.length <= MAX_PAIRS) return pairs.join(' · ')
  return `${pairs.slice(0, MAX_PAIRS).join(' · ')} +${pairs.length - MAX_PAIRS}`
}

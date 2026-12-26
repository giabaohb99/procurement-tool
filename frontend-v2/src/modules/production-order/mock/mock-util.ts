import type { ApiFieldError, PageResult } from '../types/common'
import { getMockDb } from './mock-db'

/** Chờ giả như gọi mạng, để màn hiện được khung chờ. Bài kiểm (Vitest) không chờ. */
export function mockDelay(ms = 250): Promise<void> {
  if (import.meta.env.MODE === 'test') return Promise.resolve()
  return new Promise((resolve) => setTimeout(resolve, ms))
}

/**
 * Lỗi giả mang đúng hình của lỗi máy chủ (`response.data.error.message` + `errors[]`) để
 * `extractErrorMessage` và chỗ tô đỏ ô đọc được như thật.
 */
export class MockApiError extends Error {
  response: { status: number; data: { success: false; error: { message: string }; errors: ApiFieldError[] } }

  constructor(message: string, status = 400, errors: ApiFieldError[] = []) {
    super(message)
    this.name = 'MockApiError'
    this.response = { status, data: { success: false, error: { message }, errors } }
  }
}

export function mockNotFound(what = 'chứng từ'): MockApiError {
  return new MockApiError(`Không tìm thấy ${what} hoặc bạn không có quyền xem`, 404)
}

/** Chia trang như máy chủ: trang từ 1, mặc định 20 dòng, tối đa 200. */
export function paginate<T>(rows: T[], page = 1, pageSize = 20): PageResult<T> {
  const size = Math.min(Math.max(1, pageSize), 200)
  const current = Math.max(1, page)
  return { items: rows.slice((current - 1) * size, current * size), total: rows.length, page: current, page_size: size }
}

/** Sắp theo một trường; giá trị rỗng luôn nằm cuối. */
export function sortRows<T>(rows: T[], key: keyof T | undefined, order: 'asc' | 'desc' = 'desc'): T[] {
  if (!key) return rows
  const sign = order === 'asc' ? 1 : -1
  return [...rows].sort((a, b) => {
    const x = a[key]
    const y = b[key]
    if (x == null || x === '') return 1
    if (y == null || y === '') return -1
    return x < y ? -sign : x > y ? sign : 0
  })
}

/** So khớp chuỗi tìm kiếm không phân biệt hoa thường và dấu. */
export function matchesQuery(q: string | undefined, ...fields: (string | null | undefined)[]): boolean {
  if (!q?.trim()) return true
  const fold = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/gi, 'd').toLowerCase()
  const needle = fold(q.trim())
  return fields.some((field) => field && fold(field).includes(needle))
}

/** Cấp mã mới: `nextCode('dh', 'ĐHSX-', 4)` trả `ĐHSX-0053`. */
export function nextCode(seqKey: string, prefix: string, width: number): string {
  const db = getMockDb()
  db.seq[seqKey] = (db.seq[seqKey] ?? 0) + 1
  return `${prefix}${String(db.seq[seqKey]).padStart(width, '0')}`
}

/** Số lượng dạng chuỗi thập phân như máy chủ trả (`"3000.000"`). */
export function qty(n: number): string {
  return n.toFixed(3)
}

import { toServerSort } from './lot-list'

/** Chiều xếp của một bảng ở trang chi tiết, dạng `useUrlSort` trả về. */
export interface TableSort {
  sortBy: string
  sortDir: 'asc' | 'desc'
  handleSortChange: (sortBy: string, sortDir: 'asc' | 'desc') => void
}

/**
 * Tham số `sort` gửi máy chủ (plan 261229 mục 5.2): tên cột, có dấu trừ là giảm. Trống, hoặc tên lạ gõ trên đường dẫn, thì vắng để
 * máy chủ xếp theo mặc định (tên lạ gửi đi là lỗi 400).
 */
export function sortParam({ sortBy, sortDir }: Pick<TableSort, 'sortBy' | 'sortDir'>, allowed: readonly string[]): string | undefined {
  return allowed.includes(sortBy) ? toServerSort(sortBy, sortDir) : undefined
}

/** Xếp tại màn một bảng đã có đủ dòng: ổn định, ô trống luôn nằm cuối ở cả hai chiều. `read` trống thì giữ nguyên thứ tự. */
export function sortRows<T>(
  rows: readonly T[],
  dir: 'asc' | 'desc',
  read: ((row: T) => string | number | null | undefined) | undefined,
): readonly T[] {
  if (!read) return rows
  const isBlank = (value: ReturnType<typeof read>) => value === null || value === undefined || value === ''
  const sign = dir === 'desc' ? -1 : 1
  return [...rows].sort((a, b) => {
    const [x, y] = [read(a), read(b)]
    if (isBlank(x) || isBlank(y)) return Number(isBlank(x)) - Number(isBlank(y))
    return sign * (typeof x === 'number' && typeof y === 'number' ? x - y : String(x).localeCompare(String(y), 'vi', { numeric: true }))
  })
}

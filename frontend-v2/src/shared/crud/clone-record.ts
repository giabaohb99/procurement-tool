import type { CrudRecord } from './types'

/** Tham số URL của trang Thêm khi mở từ nút Nhân bản: `/production/products/new?copyFrom=12065`. */
export const CLONE_FROM_PARAM = 'copyFrom'

/** Đường trang Thêm kèm id bản ghi gốc để điền sẵn. */
export function buildCloneRoute(createRoute: string, sourceId: string | number): string {
  const joiner = createRoute.includes('?') ? '&' : '?'
  return `${createRoute}${joiner}${CLONE_FROM_PARAM}=${encodeURIComponent(String(sourceId))}`
}

/** Chỉ nhận id số dương: chuỗi lạ trên URL không được gọi API. */
export function parseCloneSourceId(raw: string | null): string | undefined {
  const value = (raw ?? '').trim()
  return /^[1-9]\d*$/.test(value) ? value : undefined
}

/**
 * Giá trị điền sẵn cho bản ghi MỚI chép từ bản gốc: bỏ khóa chính, mốc thời gian, người tạo / sửa và các ô khai trong
 * `omitFields` (mã phải gõ mới, giá...). XÓA khóa chứ không gán rỗng, để ô đó rơi về `defaultValue` của cấu hình.
 */
export function buildCloneValues(source: CrudRecord, omitFields: readonly string[], idKey = 'id'): CrudRecord {
  const dropped = new Set([idKey, 'created_at', 'created_by', 'updated_at', 'updated_by', ...omitFields])
  return Object.fromEntries(Object.entries(source).filter(([key]) => !dropped.has(key)))
}

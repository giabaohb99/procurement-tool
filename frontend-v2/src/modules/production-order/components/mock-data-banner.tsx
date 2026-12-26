import { FlaskConical } from 'lucide-react'

import { isMock, type DataSourceArea } from '../api/data-source'

/**
 * Dải nhắc ở đầu màn còn chạy dữ liệu mẫu (A1 yêu cầu trước lần dựng dev đầu). Đọc công tắc từng khu ở
 * `api/data-source.ts`: mọi khu trong `areas` đã sang `'api'` thì dải tự mất, không phải sửa màn.
 */
export function MockDataBanner({ areas }: { areas: DataSourceArea[] }) {
  if (!areas.some(isMock)) return null
  return (
    <div
      role="note"
      className="mb-3 flex items-start gap-2 rounded-md border border-sky-300 bg-sky-50 px-3 py-2 text-sm text-sky-900 dark:border-sky-800 dark:bg-sky-950/40 dark:text-sky-200"
    >
      <FlaskConical className="mt-0.5 size-4 shrink-0" />
      <span>
        Màn này đang dùng dữ liệu mẫu, chưa nối máy chủ. Thao tác ở đây không lưu vào hệ thống và mất khi tải lại trang.
      </span>
    </div>
  )
}

import { FlaskConical } from 'lucide-react'

import { isMock, type DataSourceArea } from '../api/data-source'
import { Notice } from './notice'

/**
 * Dải nhắc ở đầu màn còn chạy dữ liệu mẫu (A1 yêu cầu trước lần dựng dev đầu). Đọc công tắc từng khu ở
 * `api/data-source.ts`: mọi khu trong `areas` đã sang `'api'` thì dải tự mất, không phải sửa màn.
 */
export function MockDataBanner({ areas }: { areas: DataSourceArea[] }) {
  if (!areas.some(isMock)) return null
  return (
    <Notice icon={FlaskConical} role="note" className="mb-4">
      Màn này đang dùng dữ liệu mẫu, chưa nối máy chủ. Thao tác ở đây không lưu vào hệ thống và mất khi tải lại trang.
    </Notice>
  )
}

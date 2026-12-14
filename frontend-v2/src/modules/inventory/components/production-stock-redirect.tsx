import { Navigate, useLocation } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'

/**
 * Đường cũ `/inventory/production-stock` (màn Tồn kho sản xuất đã gỡ, bao-CR-810 phần C) chuyển sang màn 8 Tồn kho. Giữ ô tìm
 * `q` để link, dấu trang cũ vẫn ra đúng mã; các tham số khác của màn cũ (vd `warehouse_id`) không còn nghĩa ở màn mới nên bỏ.
 */
export function ProductionStockRedirect() {
  const { search } = useLocation()
  const keyword = new URLSearchParams(search).get('q')?.trim()
  const to = keyword
    ? `${appRoutes.inventory.stockLookup}?${new URLSearchParams({ q: keyword }).toString()}`
    : appRoutes.inventory.stockLookup
  return <Navigate to={to} replace />
}

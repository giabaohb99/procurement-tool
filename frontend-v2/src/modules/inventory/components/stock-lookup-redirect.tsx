import { Navigate, useLocation } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'

/**
 * Đường của các màn tồn đã gỡ chuyển sang màn 8 Tồn kho (bao-CR-810):
 * - `/inventory/production-stock` — màn Tồn kho sản xuất cũ (phần C);
 * - `/inventory/stock` — màn Tồn kho theo Thu mua cũ (gỡ 21/12/2026, tồn nạp lại từ lịch sử nhập kho).
 *
 * Giữ ô tìm `q` để link, dấu trang cũ vẫn ra đúng mã; các tham số khác của màn cũ (vd `warehouse_id`, `company_id`,
 * `qty_status`) không còn nghĩa ở màn mới nên bỏ.
 */
export function StockLookupRedirect() {
  const { search } = useLocation()
  const keyword = new URLSearchParams(search).get('q')?.trim()
  const to = keyword
    ? `${appRoutes.inventory.stockLookup}?${new URLSearchParams({ q: keyword }).toString()}`
    : appRoutes.inventory.stockLookup
  return <Navigate to={to} replace />
}

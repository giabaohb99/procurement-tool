import { Navigate } from 'react-router-dom'

import { useNavContext, usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { firstAccessibleNavPath } from './module-visibility'
import { useActiveModule } from './use-active-module'

/**
 * Trang gốc của một phân hệ KHÔNG có trang riêng: chuyển ngay tới màn đầu tiên người này xem được
 * (`firstAccessibleNavPath`), cùng luật với lúc `ModuleLayout` gạt người không xem được trang gốc.
 *
 * Sinh ra khi Kho gỡ trang Tổng quan cũ (bao-CR-810, 21/12/2026): phân hệ mở cho năm khóa khác nhau nên không có một
 * màn cố định nào hợp với mọi người — thủ kho chỉ có `goods_receipt` phải đáp xuống Nhận hàng, người chỉ giữ danh mục
 * kho đáp xuống Danh mục kho. Không còn màn nào thì về màn chọn phân hệ (thực tế `ModuleLayout` đã chặn trước đó).
 *
 * Route nạp bằng `lazy` (import động), không import tĩnh từ `routes.tsx` của phân hệ: tệp này đọc `module-registry`,
 * mà sổ đó lại import `routes.tsx` — import tĩnh là vòng lặp, sổ phân hệ có thể nạp ra `undefined`.
 */
export function ModuleLandingRedirect() {
  const activeModule = useActiveModule()
  const { can } = usePermission()
  const navCtx = useNavContext()
  const target = activeModule ? firstAccessibleNavPath(activeModule, can, navCtx) : null
  return <Navigate to={target ?? appRoutes.launcher} replace />
}

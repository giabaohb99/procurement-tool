import { Navigate } from 'react-router-dom'

import { firstAccessibleNavPath } from '@/app/router/module-visibility'
import { useNavContext, usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { customerModule } from '../routes'

/**
 * Trang gốc `/customer`: đáp xuống màn ĐẦU TIÊN người này xem được theo thứ tự menu (Đơn hàng → Khách hàng → Hạn mức duyệt
 * đơn). Chuyển cứng sang Đơn hàng thì người chỉ giữ khách hàng bấm thẻ CRM là gặp trang cấm, đọc ra "không vào được CRM".
 */
export function CrmLandingPage() {
  const { can } = usePermission()
  const ctx = useNavContext()
  return <Navigate to={firstAccessibleNavPath(customerModule, can, ctx) ?? appRoutes.customer.orders} replace />
}

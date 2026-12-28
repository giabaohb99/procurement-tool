import { Fragment } from 'react'
import { Navigate, Outlet, useLocation } from 'react-router-dom'

import { useAuth } from '@/core/auth/use-auth'
import { useAuthSync } from '@/core/auth/use-auth-sync'
import { RouteTelemetry } from '@/core/telemetry/route-telemetry'
import { appRoutes } from '@/shared/constants/app-routes'

/**
 * Route layout chặn khách chưa đăng nhập.
 * Cũng là nơi gắn `useAuthSync` — cần nằm trong router để điều hướng được,
 * và mọi màn hình cần đăng nhập đều đi qua đây.
 *
 * ⚠️ Chỉ là trải nghiệm người dùng. Dữ liệu được bảo vệ ở backend.
 */
export function ProtectedRoute() {
  const { user } = useAuth()
  const location = useLocation()

  useAuthSync()

  if (!user) {
    // Nhớ trang đang định vào để đăng nhập xong quay lại đúng chỗ.
    return <Navigate to={appRoutes.login} replace state={{ from: location }} />
  }

  return (
    <>
      <RouteTelemetry />
      {/*  Đổi người dùng (Đổi tài khoản nhanh, tab khác đăng nhập người khác) thì dựng lại cả cây màn hình: mọi truy vấn và
       *  trạng thái cục bộ bắt đầu lại theo người mới, vẫn đứng nguyên trang. Không có key thì trang chi tiết giữ dữ liệu
       *  và nút của người cũ dù lượt đọc lại đã 404 (A1 28/12). */}
      <Fragment key={user.id}>
        <Outlet />
      </Fragment>
    </>
  )
}

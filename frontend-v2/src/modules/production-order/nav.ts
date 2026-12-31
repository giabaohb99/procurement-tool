import { Activity, ClipboardList, PackageCheck } from 'lucide-react'
import { redirect, type RouteObject } from 'react-router-dom'

import type { ModuleNavItem } from '@/app/router/module-definition'
import { appRoutes } from '@/shared/constants/app-routes'

import { PRODUCTION_ENTITY } from './config/permission-keys'
import { additionsNav, additionsRoutes } from './additions/nav'

/**
 * Menu và route của Yêu cầu sản xuất, Đơn hàng sản xuất, Tiến độ sản xuất, gắn vào phân hệ Sản xuất bằng
 * hai dòng trải ở `modules/production/routes.tsx`. Mỗi mục menu cũng là cái GÁC cho mọi trang con cùng tiền
 * tố (gác điều hướng khớp tiền tố dài nhất): thiếu quyền đọc thì không có mục và gõ thẳng URL bị chặn.
 */
export const productionOrderNav: ModuleNavItem[] = [
  {
    label: 'Yêu cầu sản xuất',
    path: appRoutes.production.requests,
    icon: ClipboardList,
    entity: PRODUCTION_ENTITY.request,
    group: 'Đơn hàng',
  },
  {
    label: 'Đơn hàng sản xuất',
    path: appRoutes.production.orders,
    icon: PackageCheck,
    entity: PRODUCTION_ENTITY.order,
    group: 'Đơn hàng',
  },
  {
    label: 'Tiến độ sản xuất',
    path: appRoutes.production.progress,
    icon: Activity,
    //  Kinh doanh xem Tiến độ qua production_request (chỉ dòng thuộc yêu cầu trong phạm vi, máy chủ 6e176fc8a).
    entities: [PRODUCTION_ENTITY.order, PRODUCTION_ENTITY.request],
    group: 'Đơn hàng',
  },
  ...additionsNav,
]

export const productionOrderRoutes: RouteObject[] = [
  //  Yêu cầu sản xuất: chủ tệp trang là Agent 6.
  {
    path: appRoutes.production.requests,
    lazy: async () => ({ Component: (await import('./pages/production-request-list-page')).ProductionRequestListPage }),
  },
  {
    path: appRoutes.production.requestNew,
    lazy: async () => ({ Component: (await import('./pages/production-request-form-page')).ProductionRequestFormPage }),
  },
  {
    //  Không còn trang sửa riêng (plan điều 60): đường cũ mở thẳng trang chi tiết để link đã gửi không hỏng.
    path: `${appRoutes.production.requests}/:id/edit`,
    loader: ({ params }) => redirect(appRoutes.production.requestDetail(params.id ?? '')),
  },
  {
    path: `${appRoutes.production.requests}/:id`,
    lazy: async () => ({ Component: (await import('./pages/production-request-detail-page')).ProductionRequestDetailPage }),
  },
  //  Đơn hàng sản xuất: chủ tệp trang là Agent 2.
  {
    path: appRoutes.production.orders,
    lazy: async () => ({ Component: (await import('./pages/production-order-list-page')).ProductionOrderListPage }),
  },
  {
    path: appRoutes.production.orderNew,
    lazy: async () => ({ Component: (await import('./pages/production-order-form-page')).ProductionOrderFormPage }),
  },
  {
    //  Không còn trang sửa riêng (plan điều 60): đường cũ mở thẳng trang chi tiết để link đã gửi không hỏng.
    path: `${appRoutes.production.orders}/:id/edit`,
    loader: ({ params }) => redirect(appRoutes.production.orderDetail(params.id ?? '')),
  },
  {
    path: `${appRoutes.production.orders}/:id`,
    lazy: async () => ({ Component: (await import('./pages/production-order-detail-page')).ProductionOrderDetailPage }),
  },
  //  Tiến độ sản xuất: chủ tệp trang là Agent 6.
  {
    path: appRoutes.production.progress,
    lazy: async () => ({ Component: (await import('./pages/production-progress-page')).ProductionProgressPage }),
  },
  ...additionsRoutes,
]

import { Calculator, FlaskConical } from 'lucide-react'
import type { RouteObject } from 'react-router-dom'

import type { ModuleNavItem } from '@/app/router/module-definition'
import { PRODUCTION_ENTITY } from '../config/permission-keys'

/** Màn phụ gom dòng theo nơi gia công, mở từ Yêu cầu sản xuất; nằm dưới đường của Yêu cầu nên không có mục menu riêng. */
export const BUILD_ORDERS_PATH = '/production/requests/to-orders'
const TESTS = '/production/test-requests'
const NEED = '/production/material-need'
const entities = [PRODUCTION_ENTITY.order, PRODUCTION_ENTITY.request]

export const additionsNav: ModuleNavItem[] = [
  { label: 'Yêu cầu test mẫu', path: TESTS, icon: FlaskConical, entities, group: 'Đơn hàng' },
  { label: 'Tính vật tư', path: NEED, icon: Calculator, entities, group: 'Đơn hàng' },
]
export const additionsRoutes: RouteObject[] = [
  { path: BUILD_ORDERS_PATH, lazy: async () => ({ Component: (await import('./build-orders-page')).BuildOrdersPage }) },
  { path: TESTS, lazy: async () => ({ Component: (await import('./sample-test')).SampleTestListPage }) },
  { path: `${TESTS}/:id`, lazy: async () => ({ Component: (await import('./sample-test')).SampleTestDetailPage }) },
  { path: NEED, lazy: async () => ({ Component: (await import('./material-pages')).MaterialNeedListPage }) },
  { path: `${NEED}/:productId`, lazy: async () => ({ Component: (await import('./material-pages')).MaterialNeedDetailPage }) },
]

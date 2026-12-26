import { describe, expect, it } from 'vitest'

import { canAccessRoute, visibleNavItems, type CanFn } from '@/app/router/module-visibility'
import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import { productionModule } from '@/modules/production/routes'
import { appRoutes } from '@/shared/constants/app-routes'

import { PRODUCTION_ENTITY } from './config/permission-keys'

function allow(...grants: Array<[PermissionEntity, PermissionAction]>): CanFn {
  return (entity, action) => grants.some(([e, a]) => e === entity && a === action)
}

const LABELS = ['Yêu cầu sản xuất', 'Đơn hàng sản xuất', 'Tiến độ sản xuất']

describe('menu Yêu cầu / Đơn hàng / Tiến độ sản xuất', () => {
  it('đọc được khóa gác thì hiện ba mục trong nhóm Đơn hàng', () => {
    const items = visibleNavItems(productionModule, allow([PRODUCTION_ENTITY.order, 'read'], [PRODUCTION_ENTITY.request, 'read']))
    const ours = items.filter((item) => LABELS.includes(item.label))
    expect(ours.map((item) => item.label)).toEqual(LABELS)
    expect(ours.every((item) => item.group === 'Đơn hàng')).toBe(true)
  })

  it('không có quyền thì không thấy mục và gõ thẳng URL trang con bị chặn', () => {
    const can = allow(['supplier', 'read'])
    expect(visibleNavItems(productionModule, can).map((item) => item.label)).not.toContain('Đơn hàng sản xuất')
    for (const path of [appRoutes.production.orderDetail(31), appRoutes.production.orderNew, appRoutes.production.requestEdit(12), appRoutes.production.progress]) {
      expect(canAccessRoute(productionModule, path, can)).toBe(false)
    }
  })

  it('Kinh doanh (chỉ production_request) thấy Yêu cầu và Tiến độ, không thấy Đơn hàng sản xuất', () => {
    const can = allow([PRODUCTION_ENTITY.request, 'read'])
    const labels = visibleNavItems(productionModule, can).map((item) => item.label)
    expect(labels).toContain('Yêu cầu sản xuất')
    expect(labels).toContain('Tiến độ sản xuất')
    expect(labels).not.toContain('Đơn hàng sản xuất')
    expect(canAccessRoute(productionModule, appRoutes.production.progress, can)).toBe(true)
    expect(canAccessRoute(productionModule, appRoutes.production.orderDetail(31), can)).toBe(false)
  })

  it('đăng ký đủ route của chín trang', () => {
    const paths = productionModule.routes.map((route) => route.path)
    for (const path of [
      appRoutes.production.requests,
      appRoutes.production.requestNew,
      '/production/requests/:id',
      '/production/requests/:id/edit',
      appRoutes.production.orders,
      appRoutes.production.orderNew,
      '/production/orders/:id',
      '/production/orders/:id/edit',
      appRoutes.production.progress,
    ]) {
      expect(paths).toContain(path)
    }
  })
})

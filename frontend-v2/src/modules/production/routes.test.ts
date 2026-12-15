import { describe, expect, it } from 'vitest'

import { canAccessRoute, canOpenModule, visibleNavItems, type CanFn } from '@/app/router/module-visibility'
import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import { appRoutes } from '@/shared/constants/app-routes'
import { productionModule } from './routes'

function allow(...grants: Array<[PermissionEntity, PermissionAction]>): CanFn {
  return (entity, action) => grants.some(([e, a]) => e === entity && a === action)
}

const APPROVAL_LABEL = 'Duyệt mã nhà cung cấp'
const labels = (can: CanFn) => visibleNavItems(productionModule, can).map((item) => item.label)

describe('production module menu (duoc-CR-817)', () => {
  it('hides the supplier code approval entry from someone without product.approve', () => {
    const can = allow(['product', 'read'], ['product', 'write'])
    expect(labels(can)).not.toContain(APPROVAL_LABEL)
  })

  it('shows the approval entry to someone holding product.approve and opens the route', () => {
    const can = allow(['product', 'read'], ['product', 'approve'])
    expect(labels(can)).toContain(APPROVAL_LABEL)
    expect(canAccessRoute(productionModule, appRoutes.production.supplierCodeApproval, can)).toBe(true)
  })

  it('blocks a typed-in URL of the approval screen for someone without product.approve (nav gating fails open without the entry)', () => {
    const can = allow(['product', 'read'], ['supplier', 'read'])
    expect(canAccessRoute(productionModule, appRoutes.production.supplierCodeApproval, can)).toBe(false)
    expect(canAccessRoute(productionModule, appRoutes.production.products, can)).toBe(true)
  })

  it('registers a route for the approval screen and keeps the module closed with no related key', () => {
    expect(productionModule.routes.map((route) => route.path)).toContain(appRoutes.production.supplierCodeApproval)
    expect(canOpenModule(productionModule, allow(['stock', 'read']))).toBe(false)
  })
})

describe('production module: trang bản định mức (duoc-CR-824)', () => {
  const bomUrl = appRoutes.production.bomDetail(1)

  it('gõ thẳng /production/boms/1 không có bom.read thì bị chặn, dù có product.read', () => {
    const can = allow(['product', 'read'], ['legal_name', 'read'])
    expect(canAccessRoute(productionModule, bomUrl, can)).toBe(false)
  })

  it('có bom.read thì vào được; mục gác là mục ẩn (không vẽ trên menu)', () => {
    const can = allow(['bom', 'read'])
    expect(canAccessRoute(productionModule, bomUrl, can)).toBe(true)
    expect(productionModule.nav.find((n) => n.path === appRoutes.production.boms)?.hidden).toBe(true)
  })

  it('đã đăng ký route /production/boms/:id', () => {
    expect(productionModule.routes.map((r) => r.path)).toContain(`${appRoutes.production.boms}/:id`)
  })

  it('người chỉ có bom.read hoặc chỉ legal_name.read vẫn thấy mục Tổng quan', () => {
    expect(labels(allow(['bom', 'read']))).toContain('Tổng quan')
    expect(labels(allow(['legal_name', 'read']))).toContain('Tổng quan')
  })
})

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

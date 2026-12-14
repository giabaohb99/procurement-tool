import { describe, expect, it } from 'vitest'

import {
  canAccessRoute,
  canOpenModule,
  firstAccessibleNavPath,
  visibleNavItems,
} from '@/app/router/module-visibility'
import { moduleRegistry } from '@/app/router/module-registry'
import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import { appRoutes } from '@/shared/constants/app-routes'
import { customerModule } from './routes'

type Grants = Partial<Record<PermissionEntity, PermissionAction[]>>

function canFrom(grants: Grants) {
  return (entity: PermissionEntity, action: PermissionAction) => grants[entity]?.includes(action) ?? false
}

/** Nhãn menu như người dùng thấy (mục ẩn bỏ đi). */
function menuOf(grants: Grants): string[] {
  return visibleNavItems(customerModule, canFrom(grants))
    .filter((i) => !i.hidden)
    .map((i) => i.label)
}

const SALES_STAFF: Grants = { sales_order: ['read', 'create', 'write'], customer: ['read', 'create', 'write'] }

describe('customerModule (CRM) menu by permission', () => {
  it('is registered and enabled — the router only mounts modules in the registry', () => {
    expect(moduleRegistry.map((m) => m.id)).toContain('customer')
    expect(customerModule.enabled).toBe(true)
  })

  it('stays closed to someone with no CRM key, even with unrelated keys', () => {
    expect(canOpenModule(customerModule, canFrom({}))).toBe(false)
    //  Người giữ quyền duyệt ở phân hệ KHÁC không được mở CRM — `approve` phải là của đơn hàng.
    expect(canOpenModule(customerModule, canFrom({ purchase_request: ['read', 'approve'] }))).toBe(false)
    //  Người đọc được Cấu hình mở được Hạn mức duyệt (máy chủ cho xem bằng `setting.read`).
    expect(canOpenModule(customerModule, canFrom({ setting: ['read', 'write'] }))).toBe(true)
  })

  it('gives a sales staff orders and customers, but not the approval limits', () => {
    expect(menuOf(SALES_STAFF)).toEqual(['Đơn hàng', 'Khách hàng'])
  })

  it('shows the approval limits to an order approver and to a settings reader, never to someone who only reads orders', () => {
    expect(menuOf({ sales_order: ['read', 'approve'] })).toContain('Hạn mức duyệt đơn')
    expect(menuOf({ setting: ['read', 'write'] })).toEqual(['Hạn mức duyệt đơn'])
    expect(menuOf({ sales_order: ['read', 'write', 'create', 'cancel'] })).not.toContain('Hạn mức duyệt đơn')
  })

  it('a customer-only user sees customers only; the first screen they can open is the customer list', () => {
    const can = canFrom({ customer: ['read'] })
    expect(menuOf({ customer: ['read'] })).toEqual(['Khách hàng'])
    expect(firstAccessibleNavPath(customerModule, can)).toBe(appRoutes.customer.customers)
  })

  it('the module root is open (the landing page picks the screen) and lights no menu item', () => {
    expect(canAccessRoute(customerModule, appRoutes.customer.root, canFrom({ customer: ['read'] }))).toBe(true)
    expect(customerModule.nav.some((i) => i.path === appRoutes.customer.root)).toBe(false)
  })
})

describe('customerModule typed-URL fences', () => {
  it('the new-order page needs create, not just read', () => {
    expect(canAccessRoute(customerModule, appRoutes.customer.orderNew, canFrom({ sales_order: ['read'] }))).toBe(false)
    expect(canAccessRoute(customerModule, appRoutes.customer.orderNew, canFrom({ sales_order: ['read', 'create'] }))).toBe(
      true,
    )
  })

  it('an order detail page follows the orders list (read), so an approver from outside the scope can still open it', () => {
    expect(canAccessRoute(customerModule, appRoutes.customer.orderDetail(12), canFrom({ sales_order: ['read'] }))).toBe(true)
    expect(canAccessRoute(customerModule, appRoutes.customer.orderDetail(12), canFrom({ customer: ['read'] }))).toBe(false)
  })

  it('the new-customer page needs customer.create; a customer detail page needs customer.read', () => {
    expect(canAccessRoute(customerModule, appRoutes.customer.customerNew, canFrom({ customer: ['read'] }))).toBe(false)
    expect(canAccessRoute(customerModule, appRoutes.customer.customerNew, canFrom({ customer: ['create'] }))).toBe(true)
    expect(canAccessRoute(customerModule, appRoutes.customer.customerDetail(5), canFrom({ customer: ['read'] }))).toBe(true)
    expect(canAccessRoute(customerModule, appRoutes.customer.customerDetail(5), canFrom({ sales_order: ['read'] }))).toBe(false)
  })

  it('the approval limits page is closed to a plain order reader typing the URL', () => {
    expect(canAccessRoute(customerModule, appRoutes.customer.approvalLimits, canFrom({ sales_order: ['read'] }))).toBe(false)
    expect(canAccessRoute(customerModule, appRoutes.customer.approvalLimits, canFrom({ sales_order: ['approve'] }))).toBe(true)
  })

  it('every screen of the module (all but the landing root) sits under a nav item with a permission key', () => {
    const deny = () => false
    for (const route of customerModule.routes) {
      if (route.path === appRoutes.customer.root) continue
      const path = String(route.path).replace(':id', '7')
      expect(canAccessRoute(customerModule, path, deny), path).toBe(false)
    }
  })
})

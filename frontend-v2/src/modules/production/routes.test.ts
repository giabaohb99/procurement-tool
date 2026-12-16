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

  it('có bom.read thì vào được trang bản', () => {
    expect(canAccessRoute(productionModule, bomUrl, allow(['bom', 'read']))).toBe(true)
  })

  it('đã đăng ký route /production/boms/:id', () => {
    expect(productionModule.routes.map((r) => r.path)).toContain(`${appRoutes.production.boms}/:id`)
  })

  it('người chỉ có bom.read hoặc chỉ legal_name.read vẫn thấy mục Tổng quan', () => {
    expect(labels(allow(['bom', 'read']))).toContain('Tổng quan')
    expect(labels(allow(['legal_name', 'read']))).toContain('Tổng quan')
  })
})

describe('production module: màn Tên pháp lý (duoc-CR-824, đợt 1c)', () => {
  const listUrl = appRoutes.production.legalNames
  const detailUrl = appRoutes.production.legalNameDetail(1)

  it('mục menu Tên pháp lý chỉ hiện với legal_name.read', () => {
    expect(labels(allow(['legal_name', 'read']))).toContain('Tên pháp lý')
    expect(labels(allow(['product', 'read'], ['bom', 'read']))).not.toContain('Tên pháp lý')
  })

  it('gõ thẳng /production/legal-names và /production/legal-names/1 không có legal_name.read thì bị chặn (gác điều hướng mặc định mở)', () => {
    const can = allow(['product', 'read'], ['bom', 'read'], ['legal_name', 'create'])
    expect(canAccessRoute(productionModule, listUrl, can)).toBe(false)
    expect(canAccessRoute(productionModule, detailUrl, can)).toBe(false)
  })

  it('có legal_name.read thì vào được cả danh sách lẫn trang một tên', () => {
    const can = allow(['legal_name', 'read'])
    expect(canAccessRoute(productionModule, listUrl, can)).toBe(true)
    expect(canAccessRoute(productionModule, detailUrl, can)).toBe(true)
  })

  it('đã đăng ký cả hai route và quyền sửa / xuất không thay quyền đọc', () => {
    const paths = productionModule.routes.map((r) => r.path)
    expect(paths).toContain(listUrl)
    expect(paths).toContain(`${listUrl}/:id`)
    expect(canAccessRoute(productionModule, listUrl, allow(['legal_name', 'write'], ['legal_name', 'export']))).toBe(false)
  })

  it('người chỉ có product.read không thấy mục Tên pháp lý (dù mở được trang mã)', () => {
    const can = allow(['product', 'read'])
    expect(labels(can)).not.toContain('Tên pháp lý')
    expect(canAccessRoute(productionModule, appRoutes.production.products, can)).toBe(true)
  })
})

describe('production module: màn Định mức (duoc-CR-824, đợt 2a, B05)', () => {
  const listUrl = appRoutes.production.boms

  it('mục menu Định mức hiện (không ẩn) và chỉ với bom.read', () => {
    expect(labels(allow(['bom', 'read']))).toContain('Định mức')
    expect(labels(allow(['product', 'read'], ['legal_name', 'read']))).not.toContain('Định mức')
    expect(productionModule.nav.find((n) => n.path === listUrl)?.hidden).toBeFalsy()
  })

  it('gõ thẳng /production/boms không có bom.read thì bị chặn (gác điều hướng mặc định mở), có quyền ghi / xuất cũng không thay quyền đọc', () => {
    expect(canAccessRoute(productionModule, listUrl, allow(['product', 'read'], ['bom', 'write'], ['bom', 'export']))).toBe(false)
    expect(canAccessRoute(productionModule, listUrl, allow(['bom', 'read']))).toBe(true)
  })

  it('đã đăng ký route danh sách cạnh route trang bản; mục Sản phẩm & Vật tư không còn giành đường /production/boms', () => {
    const paths = productionModule.routes.map((r) => r.path)
    expect(paths).toContain(listUrl)
    expect(paths).toContain(`${listUrl}/:id`)
    expect(productionModule.nav.find((n) => n.path === appRoutes.production.products)?.matchPaths ?? []).not.toContain(listUrl)
  })
})

describe('production module: So hai bản, Nơi được phép (duoc-CR-824, đợt 2b)', () => {
  const compareUrl = appRoutes.production.bomCompareOf(1, 2)
  const allowedUrl = appRoutes.production.allowedProcessors

  it('gõ thẳng /production/boms/compare không có bom.read thì bị chặn (cùng gác tiền tố với mục Định mức), có bom.print cũng không thay quyền đọc', () => {
    expect(canAccessRoute(productionModule, compareUrl, allow(['product', 'read'], ['bom', 'print']))).toBe(false)
    expect(canAccessRoute(productionModule, compareUrl, allow(['bom', 'read']))).toBe(true)
  })

  it('mục Nơi được phép hiện với bom.read HOẶC legal_name.read, ẩn khi thiếu cả hai', () => {
    expect(labels(allow(['bom', 'read']))).toContain('Nơi được phép')
    expect(labels(allow(['legal_name', 'read']))).toContain('Nơi được phép')
    expect(labels(allow(['product', 'read'], ['bom', 'write'], ['legal_name', 'write']))).not.toContain('Nơi được phép')
  })

  it('gõ thẳng /production/allowed-processors không có quyền nào trong hai thì bị chặn', () => {
    expect(canAccessRoute(productionModule, allowedUrl, allow(['product', 'read'], ['supplier', 'read']))).toBe(false)
    expect(canAccessRoute(productionModule, allowedUrl, allow(['legal_name', 'read']))).toBe(true)
    expect(canAccessRoute(productionModule, allowedUrl, allow(['bom', 'read']))).toBe(true)
  })

  it('đã đăng ký route so hai bản và route nơi được phép', () => {
    const paths = productionModule.routes.map((r) => r.path)
    expect(paths).toContain(appRoutes.production.bomCompare)
    expect(paths).toContain(allowedUrl)
  })
})


import { describe, expect, it } from 'vitest'

import { canAccessRoute, canOpenModule, isNavItemHidden, visibleNavItems, type CanFn } from '@/app/router/module-visibility'
import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import { appRoutes } from '@/shared/constants/app-routes'
import { productionModule } from './routes'

function allow(...grants: Array<[PermissionEntity, PermissionAction]>): CanFn {
  return (entity, action) => grants.some(([e, a]) => e === entity && a === action)
}

const SUPPLIER_CODE_LABEL = 'Mã nhà cung cấp'
const labels = (can: CanFn) => visibleNavItems(productionModule, can).map((item) => item.label)

describe('production module menu: Mã nhà cung cấp (duoc-CR-817, gộp màn duyệt ở duoc-CR-824 đợt 3b)', () => {
  it('không vẽ trên menu với mọi người, chỉ còn là chốt gác quyền của đường dẫn', () => {
    const item = productionModule.nav.find((n) => n.label === SUPPLIER_CODE_LABEL)!
    expect(isNavItemHidden(item, () => true)).toBe(true)
  })

  it('ẩn mục khỏi người chỉ có product.approve hay product.read (không có product_supplier_code.read)', () => {
    expect(labels(allow(['product', 'read'], ['product', 'write']))).not.toContain(SUPPLIER_CODE_LABEL)
    expect(labels(allow(['product', 'approve']))).not.toContain(SUPPLIER_CODE_LABEL)
  })

  it('cho qua chốt quyền với product_supplier_code.read, kể cả người không có product_supplier_code.approve', () => {
    expect(labels(allow(['bom', 'read'], ['supplier', 'read']))).not.toContain(SUPPLIER_CODE_LABEL)
    expect(labels(allow(['product_supplier_code', 'read']))).toContain(SUPPLIER_CODE_LABEL)
  })

  it('gõ thẳng màn gộp hay đường cũ /pending không có quyền thì bị chặn (gác điều hướng mặc định mở)', () => {
    const can = allow(['product', 'read'], ['product', 'approve'])
    expect(canAccessRoute(productionModule, appRoutes.production.supplierCodes, can)).toBe(false)
    expect(canAccessRoute(productionModule, appRoutes.production.supplierCodeApproval, can)).toBe(false)
    expect(canAccessRoute(productionModule, appRoutes.production.products, can)).toBe(true)
  })

  it('có quyền đọc thì vào được cả màn gộp lẫn đường cũ', () => {
    const can = allow(['product_supplier_code', 'read'])
    expect(canAccessRoute(productionModule, appRoutes.production.supplierCodes, can)).toBe(true)
    expect(canAccessRoute(productionModule, appRoutes.production.supplierCodeApproval, can)).toBe(true)
  })

  it('đăng ký route màn gộp và đường cũ; mô-đun vẫn đóng với người không có khóa liên quan', () => {
    const paths = productionModule.routes.map((route) => route.path)
    expect(paths).toContain(appRoutes.production.supplierCodes)
    expect(paths).toContain(appRoutes.production.supplierCodeApproval)
    expect(canOpenModule(productionModule, allow(['stock', 'read']))).toBe(false)
  })

  it('không còn mục Duyệt mã nhà cung cấp riêng', () => {
    expect(productionModule.nav.map((n) => n.label)).not.toContain('Duyệt mã nhà cung cấp')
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

describe('production module: So hai bản, Nơi gia công được phép (duoc-CR-824, đợt 2b)', () => {
  const compareUrl = appRoutes.production.bomCompareOf(1, 2)
  const allowedUrl = appRoutes.production.allowedProcessors

  it('gõ thẳng /production/boms/compare không có bom.read thì bị chặn (cùng gác tiền tố với mục Định mức), có bom.print cũng không thay quyền đọc', () => {
    expect(canAccessRoute(productionModule, compareUrl, allow(['product', 'read'], ['bom', 'print']))).toBe(false)
    expect(canAccessRoute(productionModule, compareUrl, allow(['bom', 'read']))).toBe(true)
  })

  it('mục Nơi gia công được phép hiện với bom.read HOẶC legal_name.read, ẩn khi thiếu cả hai', () => {
    expect(labels(allow(['bom', 'read']))).toContain('Nơi gia công được phép')
    expect(labels(allow(['legal_name', 'read']))).toContain('Nơi gia công được phép')
    expect(labels(allow(['product', 'read'], ['bom', 'write'], ['legal_name', 'write']))).not.toContain('Nơi gia công được phép')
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


describe('production module: Thuộc tính sản phẩm (duoc-CR-886)', () => {
  it('chặn gõ thẳng danh sách và trang một thuộc tính khi thiếu product.read', () => {
    const without = allow(['item_group', 'read'], ['supplier', 'read'])
    const withRead = allow(['product', 'read'])
    for (const url of [appRoutes.production.attributes, appRoutes.production.attributeDetail(3)]) {
      expect(canAccessRoute(productionModule, url, without)).toBe(false)
      expect(canAccessRoute(productionModule, url, withRead)).toBe(true)
    }
    expect(labels(withRead)).toContain('Thuộc tính sản phẩm')
  })
})

import { describe, expect, it } from 'vitest'

import {
  canAccessRoute,
  canOpenModule,
  firstAccessibleNavPath,
  isNavItemHidden,
  visibleNavItems,
  type CanFn,
} from '@/app/router/module-visibility'
import type { PermissionEntity } from '@/core/authorization/permission-types'
import { inventoryModule } from './routes'

function allowRead(...entities: PermissionEntity[]): CanFn {
  return (entity, action) => action === 'read' && entities.includes(entity)
}

describe('inventory module menu (bao-CR-810)', () => {
  it('opens the module for someone who only holds stock_doc, landing on the stock doc list', () => {
    const can = allowRead('stock_doc')
    expect(canOpenModule(inventoryModule, can)).toBe(true)
    expect(visibleNavItems(inventoryModule, can).map((item) => item.path)).toEqual(['/inventory/docs'])
    expect(firstAccessibleNavPath(inventoryModule, can)).toBe('/inventory/docs')
  })

  it('guards the doc pages by stock_doc and the production stock page by stock', () => {
    const can = allowRead('stock_doc')
    expect(canAccessRoute(inventoryModule, '/inventory/docs/new', can)).toBe(true)
    expect(canAccessRoute(inventoryModule, '/inventory/docs/12', can)).toBe(true)
    expect(canAccessRoute(inventoryModule, '/inventory/production-stock', can)).toBe(false)
    expect(canAccessRoute(inventoryModule, '/inventory/stock', can)).toBe(false)
  })

  it('keeps the old purchasing stock screens behind the inventory key only', () => {
    const can = allowRead('stock')
    expect(visibleNavItems(inventoryModule, can).map((item) => item.path)).toEqual([
      '/inventory/total',
      '/inventory/lookup',
      '/inventory/items',
      '/inventory/reports',
      '/inventory/ledger',
    ])
    expect(canAccessRoute(inventoryModule, '/inventory', can)).toBe(false)
  })

  it('guards the ledger and every report page by stock, not by stock_doc', () => {
    const docOnly = allowRead('stock_doc')
    const stockOnly = allowRead('stock')
    for (const path of ['/inventory/ledger', '/inventory/reports', '/inventory/reports/KB03', '/inventory/reports/KB14']) {
      expect(canAccessRoute(inventoryModule, path, docOnly)).toBe(false)
      expect(canAccessRoute(inventoryModule, path, stockOnly)).toBe(true)
    }
  })

  it('registers a route for the ledger, the report list and a single report', () => {
    const paths = inventoryModule.routes.map((route) => route.path)
    expect(paths).toEqual(expect.arrayContaining(['/inventory/ledger', '/inventory/reports', '/inventory/reports/:code']))
  })

  it('stays closed for someone with no inventory-related key', () => {
    expect(canOpenModule(inventoryModule, allowRead('supplier'))).toBe(false)
  })

  it('groups the menu in the four groups of the plan, purchasing stock last (bao-CR-810 part B)', () => {
    expect(inventoryModule.nav.map((item) => [item.group, item.label, Boolean(item.hidden)])).toEqual([
      ['Việc hằng ngày', 'Nhận hàng theo ĐMH', false],
      ['Việc hằng ngày', 'Phiếu kho', false],
      ['Tồn kho', 'Kho tổng', false],
      ['Tồn kho', 'Tồn kho', false],
      ['Tồn kho', 'Chi tiết một mã', true],
      ['Kiểm soát', 'Báo cáo kho', false],
      ['Kiểm soát', 'Sổ giao dịch', true],
      ['Thiết lập', 'Danh mục kho', false],
      ['Thiết lập', 'Loại nhập xuất', false],
      ['Tồn theo Thu mua', 'Tổng quan', false],
      ['Tồn theo Thu mua', 'Tồn kho', false],
    ])
  })

  it('draws the purchasing stock group for someone with inventory but no stock', () => {
    const inventoryOnly = allowRead('inventory')
    const drawn = visibleNavItems(inventoryModule, inventoryOnly).filter((item) => !isNavItemHidden(item, inventoryOnly))
    expect(drawn.map((item) => [item.group, item.path])).toEqual([
      ['Tồn theo Thu mua', '/inventory'],
      ['Tồn theo Thu mua', '/inventory/stock'],
    ])
    expect(canOpenModule(inventoryModule, inventoryOnly)).toBe(true)
    expect(firstAccessibleNavPath(inventoryModule, inventoryOnly)).toBe('/inventory/stock')
  })

  it('hides the purchasing stock group from someone who also reads stock, keeping its routes', () => {
    const both = allowRead('inventory', 'stock', 'warehouse')
    const drawn = visibleNavItems(inventoryModule, both).filter((item) => !isNavItemHidden(item, both))
    expect(drawn.some((item) => item.group === 'Tồn theo Thu mua')).toBe(false)
    expect(drawn.map((item) => item.path)).toEqual([
      '/inventory/total',
      '/inventory/lookup',
      '/inventory/reports',
      '/inventory/warehouses',
      '/inventory/reasons',
    ])
    expect(canAccessRoute(inventoryModule, '/inventory/stock', both)).toBe(true)
    expect(firstAccessibleNavPath(inventoryModule, both)).toBe('/inventory/total')
  })

  it('keeps the purchasing stock routes and their inventory guard after leaving the menu', () => {
    const inventoryOnly = allowRead('inventory')
    expect(canAccessRoute(inventoryModule, '/inventory', inventoryOnly)).toBe(true)
    expect(canAccessRoute(inventoryModule, '/inventory/stock', inventoryOnly)).toBe(true)
    expect(canAccessRoute(inventoryModule, '/inventory/stock', allowRead('stock', 'warehouse'))).toBe(false)
    const paths = inventoryModule.routes.map((route) => route.path)
    expect(paths).toEqual(expect.arrayContaining(['/inventory', '/inventory/stock']))
  })

  it('keeps the ledger route behind stock after it left the menu (D1)', () => {
    expect(canAccessRoute(inventoryModule, '/inventory/ledger', allowRead('stock'))).toBe(true)
    expect(canAccessRoute(inventoryModule, '/inventory/ledger', allowRead('stock_doc', 'warehouse'))).toBe(false)
    const reports = inventoryModule.nav.find((item) => item.label === 'Báo cáo kho')
    expect(reports?.matchPaths).toContain('/inventory/ledger')
  })

  it('has no menu entry for a screen that does not exist yet', () => {
    const labels = inventoryModule.nav.map((item) => item.label)
    for (const notYet of ['Hàng đang vận chuyển', 'Kiểm kê', 'Chốt sổ tháng', 'Nhật ký kho', 'Tra cứu mã hàng']) {
      expect(labels).not.toContain(notYet)
    }
  })

  it('opens the receiving screens for a warehouse keeper who only holds goods_receipt (bao-CR-810)', () => {
    const can = allowRead('goods_receipt')
    expect(canOpenModule(inventoryModule, can)).toBe(true)
    expect(visibleNavItems(inventoryModule, can).map((item) => item.path)).toEqual(['/inventory/receiving'])
    expect(firstAccessibleNavPath(inventoryModule, can)).toBe('/inventory/receiving')
    expect(canAccessRoute(inventoryModule, '/inventory/receiving/45', can)).toBe(true)
    //  Thủ kho không có `stock_doc`: không lọt sang màn phiếu kho.
    expect(canAccessRoute(inventoryModule, '/inventory/docs', can)).toBe(false)
  })

  it('closes the receiving detail to someone without goods_receipt even when typing the URL', () => {
    const can = allowRead('stock_doc', 'stock')
    expect(canAccessRoute(inventoryModule, '/inventory/receiving', can)).toBe(false)
    expect(canAccessRoute(inventoryModule, '/inventory/receiving/45', can)).toBe(false)
  })

  it('registers the receiving list and detail routes', () => {
    const paths = inventoryModule.routes.map((route) => route.path)
    expect(paths).toEqual(expect.arrayContaining(['/inventory/receiving', '/inventory/receiving/:poId']))
  })

  it('guards the three stock screens of bao-CR-810 part C by stock; the old production stock path only redirects', () => {
    const stockOnly = allowRead('stock')
    const docOnly = allowRead('stock_doc')
    for (const path of ['/inventory/total', '/inventory/lookup', '/inventory/items/CHA0012']) {
      expect(canAccessRoute(inventoryModule, path, stockOnly)).toBe(true)
      expect(canAccessRoute(inventoryModule, path, docOnly)).toBe(false)
    }
    const paths = inventoryModule.routes.map((route) => route.path)
    expect(paths).toEqual(
      expect.arrayContaining(['/inventory/total', '/inventory/lookup', '/inventory/items/:productCode', '/inventory/production-stock']),
    )
    const old = inventoryModule.routes.find((route) => route.path === '/inventory/production-stock')
    expect(old?.lazy).toBeUndefined()
    expect(old?.element).toBeTruthy()
  })
})

import { describe, expect, it } from 'vitest'

import {
  canAccessRoute,
  canOpenModule,
  firstAccessibleNavPath,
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
      '/inventory/ledger',
      '/inventory/reports',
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

  it('groups the menu as the screen spec says', () => {
    expect(inventoryModule.nav.map((item) => item.group)).toEqual([
      'Kho sản xuất',
      'Kho sản xuất',
      'Kho sản xuất',
      'Kho sản xuất',
      'Kho sản xuất',
      'Kho sản xuất',
      'Kho sản xuất',
      'Thiết lập',
      'Tồn theo Thu mua',
      'Tồn theo Thu mua',
    ])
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

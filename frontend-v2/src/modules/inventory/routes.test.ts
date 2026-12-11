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
    expect(visibleNavItems(inventoryModule, can).map((item) => item.path)).toEqual(['/inventory/production-stock'])
    expect(canAccessRoute(inventoryModule, '/inventory', can)).toBe(false)
  })

  it('stays closed for someone with no inventory-related key', () => {
    expect(canOpenModule(inventoryModule, allowRead('supplier'))).toBe(false)
  })

  it('groups the menu as the screen spec says', () => {
    expect(inventoryModule.nav.map((item) => item.group)).toEqual([
      'Kho sản xuất',
      'Kho sản xuất',
      'Thiết lập',
      'Tồn theo Thu mua',
      'Tồn theo Thu mua',
    ])
  })
})

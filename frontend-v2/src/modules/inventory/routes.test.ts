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
    expect(canAccessRoute(inventoryModule, '/inventory/lookup', can)).toBe(false)
  })

  it('shows the stock holder only the stock screens and lands them on the total stock', () => {
    const can = allowRead('stock')
    expect(visibleNavItems(inventoryModule, can).map((item) => item.path)).toEqual([
      '/inventory/total',
      '/inventory/lookup',
      '/inventory/lots',
      '/inventory/scan',
      '/inventory/items',
      '/inventory/unit-suggestions',
      '/inventory/serials',
      '/inventory/reports',
      '/inventory/ledger',
    ])
    expect(firstAccessibleNavPath(inventoryModule, can)).toBe('/inventory/total')
  })

  it('guards the ledger and every report page by stock, not by stock_doc', () => {
    const docOnly = allowRead('stock_doc')
    const stockOnly = allowRead('stock')
    for (const path of ['/inventory/ledger', '/inventory/reports', '/inventory/reports/KB03', '/inventory/reports/KB14']) {
      expect(canAccessRoute(inventoryModule, path, docOnly)).toBe(false)
      expect(canAccessRoute(inventoryModule, path, stockOnly)).toBe(true)
    }
  })

  //  Mã chưa có đơn vị (plan 261224 gợi ý đơn vị bản 0.4 mục 3.2): `product.write` HOẶC `stock.read`. Vai Nhân sự của mọi
  //  nhân viên có `product.read` để lập YCMH: một mình khóa đó không được mở phân hệ Kho.
  it('shows the unit suggestion page with product write or stock read', () => {
    const path = '/inventory/unit-suggestions'
    const productWrite: CanFn = (entity, action) => entity === 'product' && (action === 'write' || action === 'read')
    expect(visibleNavItems(inventoryModule, allowRead('stock')).map((item) => item.path)).toContain(path)
    expect(canAccessRoute(inventoryModule, path, allowRead('stock'))).toBe(true)
    expect(canAccessRoute(inventoryModule, path, productWrite)).toBe(true)
    expect(canOpenModule(inventoryModule, productWrite)).toBe(true)
    expect(canAccessRoute(inventoryModule, path, allowRead('product'))).toBe(false)
    expect(canOpenModule(inventoryModule, allowRead('product'))).toBe(false)
    expect(inventoryModule.routes.map((route) => route.path)).toContain(path)
  })

  //  N5 rà 24/12: `action: 'write'` chỉ áp cho `entities`; khóa đọc `stock` phải là read thật, máy chủ không nhận stock.write.
  it('does not show the unit suggestion page for stock write without stock read', () => {
    const path = '/inventory/unit-suggestions'
    const stockWriteOnly: CanFn = (entity, action) => entity === 'stock' && action === 'write'
    expect(visibleNavItems(inventoryModule, stockWriteOnly).map((item) => item.path)).not.toContain(path)
    expect(canAccessRoute(inventoryModule, path, stockWriteOnly)).toBe(false)
  })

  //  Màn Số seri gỡ khỏi menu (24/12/2026); đường cũ vẫn gác `stock.read` rồi chuyển sang chi tiết mã hoặc Tồn kho.
  it('keeps the old serial path behind stock, hidden from the menu', () => {
    expect(inventoryModule.nav.find((item) => item.path === '/inventory/serials')?.hidden).toBe(true)
    expect(canAccessRoute(inventoryModule, '/inventory/serials', allowRead('stock'))).toBe(true)
    expect(canAccessRoute(inventoryModule, '/inventory/serials', allowRead('stock_doc', 'goods_receipt'))).toBe(false)
    expect(inventoryModule.routes.map((route) => route.path)).toContain('/inventory/serials')
  })

  it('registers a route for the ledger, the report list and a single report', () => {
    const paths = inventoryModule.routes.map((route) => route.path)
    expect(paths).toEqual(expect.arrayContaining(['/inventory/ledger', '/inventory/reports', '/inventory/reports/:code']))
  })

  it('stays closed for someone with no inventory-related key', () => {
    expect(canOpenModule(inventoryModule, allowRead('supplier'))).toBe(false)
  })

  it('groups the menu in the four groups of the plan (bao-CR-810 part B)', () => {
    expect(inventoryModule.nav.map((item) => [item.group, item.label, Boolean(item.hidden)])).toEqual([
      ['Việc hằng ngày', 'Nhận hàng theo ĐMH', false],
      ['Việc hằng ngày', 'Phiếu kho', false],
      ['Tồn kho', 'Kho tổng', false],
      ['Tồn kho', 'Tồn kho', false],
      ['Tồn kho', 'Lô hàng', false],
      ['Tồn kho', 'Quét mã', false],
      ['Tồn kho', 'Chi tiết một mã', true],
      ['Tồn kho', 'Mã chưa có đơn vị', false],
      ['Tồn kho', 'Số seri', true],
      ['Kiểm soát', 'Báo cáo kho', false],
      ['Kiểm soát', 'Sổ giao dịch', true],
      ['Thiết lập', 'Danh mục kho', false],
      ['Thiết lập', 'Loại nhập xuất', false],
    ])
  })

  //  bao-CR-810, 21/12/2026: chủ dự án gỡ hẳn hai màn tồn theo Thu mua (Tổng quan `/inventory`, Tồn kho
  //  `/inventory/stock`) — tồn nạp lại vào sổ kho mới từ lịch sử nhập kho.
  it('has no menu entry left on the old inventory key nor on the module root', () => {
    expect(inventoryModule.nav.some((item) => item.entity === 'inventory')).toBe(false)
    expect(inventoryModule.nav.some((item) => item.group === 'Tồn theo Thu mua')).toBe(false)
    expect(inventoryModule.nav.some((item) => item.path === '/inventory' || item.path === '/inventory/stock')).toBe(false)
  })

  it('keeps the module closed to someone who only holds the old inventory key', () => {
    const inventoryOnly = allowRead('inventory')
    expect(canOpenModule(inventoryModule, inventoryOnly)).toBe(false)
    expect(firstAccessibleNavPath(inventoryModule, inventoryOnly)).toBeNull()
  })

  it('lands each kind of user on the first screen they can see when entering the module root', () => {
    //  Gốc `/inventory` không có mục menu nên `canAccessRoute` cho qua; route gốc chuyển tới đường dưới đây.
    const cases: [PermissionEntity[], string][] = [
      [['goods_receipt'], '/inventory/receiving'],
      [['warehouse'], '/inventory/warehouses'],
      [['stock'], '/inventory/total'],
      [['stock_doc'], '/inventory/docs'],
      [['inventory', 'stock', 'warehouse'], '/inventory/total'],
      [['inventory', 'warehouse'], '/inventory/warehouses'],
    ]
    for (const [keys, landing] of cases) {
      const can = allowRead(...keys)
      expect(canAccessRoute(inventoryModule, '/inventory', can), keys.join(',')).toBe(true)
      expect(firstAccessibleNavPath(inventoryModule, can), keys.join(',')).toBe(landing)
    }
  })

  it('turns the module root into a landing redirect and the old stock path into a redirect to the lookup page', () => {
    const root = inventoryModule.routes.find((route) => route.path === '/inventory')
    expect(root?.lazy).toBeTruthy()
    const old = inventoryModule.routes.find((route) => route.path === '/inventory/stock')
    expect(old?.lazy).toBeUndefined()
    expect(old?.element).toBeTruthy()
    //  Đường cũ không còn mục menu nào gác: chuyển hướng xong thì màn 8 tự gác `stock.read`.
    expect(canAccessRoute(inventoryModule, '/inventory/stock', allowRead('goods_receipt'))).toBe(true)
    expect(canAccessRoute(inventoryModule, '/inventory/lookup', allowRead('goods_receipt'))).toBe(false)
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

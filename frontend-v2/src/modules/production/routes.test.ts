import { describe, expect, it } from 'vitest'

import type { ErpModule } from '@/app/router/module-definition'
import { canAccessRoute, visibleNavItems } from '@/app/router/module-visibility'
import { ENTITIES, type PermissionAction, type PermissionEntity } from '@/core/authorization/permission-types'
import { appRoutes } from '@/shared/constants/app-routes'
import { productionModule } from './routes'

/** `can` giả lập theo từng cặp "khóa.hành động". */
function grants(...cap: string[]) {
  return (entity: PermissionEntity, action: PermissionAction) => cap.includes(`${entity}.${action}`)
}

const COORDINATION_GROUP = 'Điều phối sản xuất'
const visibleLabels = (can: ReturnType<typeof grants>) =>
  visibleNavItems(productionModule as ErpModule, can)
    .filter((i) => !i.hidden)
    .map((i) => i.label)

/**
 * Kế hoạch 261207 P10–P15 — nhóm menu *Điều phối sản xuất*: mỗi màn hiện đúng theo khóa của nó, gõ thẳng URL thiếu quyền bị
 * chặn ở cả trang chi tiết lẫn trang lập lệnh. Chốt giao diện, không phải bảo mật — backend `require()` + `apply_scope()`.
 */
describe('phân hệ Sản xuất — nhóm Điều phối sản xuất', () => {
  it('các mục menu của nhóm gác đúng khóa', () => {
    const byLabel = new Map(
      productionModule.nav.filter((i) => i.group === COORDINATION_GROUP && !i.hidden).map((i) => [i.label, i.entity]),
    )
    expect(Object.fromEntries(byLabel)).toEqual({
      'Đơn sản xuất': 'production_order',
      'Tiến độ sản xuất': 'production_order',
      'Tiến độ gia công': 'production_order',
      'Quản lý nhập kho': 'production_order',
      'Phân công chuyên viên điều phối': 'production_dispatch',
      'Lệnh gia công': 'outsource_order',
      'Kiểm tra chất lượng': 'qc_inspection',
      'Kế hoạch theo NCC': 'production_order',
    })
  })

  it('bốn màn theo dõi / phân công đứng ngay dưới Đơn sản xuất, đúng thứ tự người chủ chốt', () => {
    const labels = productionModule.nav.filter((i) => i.group === COORDINATION_GROUP && !i.hidden).map((i) => i.label)
    expect(labels.slice(0, 6)).toEqual([
      'Đơn sản xuất',
      'Tiến độ sản xuất',
      'Tiến độ gia công',
      'Quản lý nhập kho',
      'Phân công chuyên viên điều phối',
      'Lệnh gia công',
    ])
  })

  it('người chỉ có production_dispatch.read thấy Phân công chuyên viên mà không thấy ba bảng theo dõi', () => {
    const labels = visibleLabels(grants('production_dispatch.read'))
    expect(labels).toContain('Phân công chuyên viên điều phối')
    for (const label of ['Tiến độ sản xuất', 'Tiến độ gia công', 'Quản lý nhập kho', 'Đơn sản xuất']) {
      expect(labels).not.toContain(label)
    }
    const module = productionModule as ErpModule
    expect(canAccessRoute(module, appRoutes.production.stockIn, grants('production_dispatch.read'))).toBe(false)
    expect(canAccessRoute(module, appRoutes.production.coordinatorAssignments, grants('production_order.read'))).toBe(false)
  })

  it('khóa quyền của mọi mục trong nhóm đều CÓ THẬT ở danh sách entity', () => {
    //  Gõ sai tên khóa thì `can()` trả false với mọi người và mục biến mất im lặng.
    const entities: readonly string[] = ENTITIES
    for (const item of productionModule.nav.filter((i) => i.group === COORDINATION_GROUP)) {
      expect(entities, `mục "${item.label}" khai khóa lạ: ${item.entity}`).toContain(item.entity)
    }
  })

  it('người chỉ có production_order.read thấy Đơn sản xuất, ba bảng theo dõi, Kế hoạch theo NCC; không thấy Lệnh gia công / KTCL', () => {
    const labels = visibleLabels(grants('production_order.read'))
    for (const label of ['Đơn sản xuất', 'Tiến độ sản xuất', 'Tiến độ gia công', 'Quản lý nhập kho', 'Kế hoạch theo NCC']) {
      expect(labels).toContain(label)
    }
    expect(labels).not.toContain('Phân công chuyên viên điều phối')
    expect(labels).not.toContain('Lệnh gia công')
    expect(labels).not.toContain('Kiểm tra chất lượng')
  })

  it('người Kho chỉ có qc_inspection.read thấy đúng Kiểm tra chất lượng trong nhóm', () => {
    const labels = visibleLabels(grants('qc_inspection.read'))
    expect(labels.filter((l) => ['Đơn sản xuất', 'Lệnh gia công', 'Kiểm tra chất lượng', 'Kế hoạch theo NCC'].includes(l))).toEqual([
      'Kiểm tra chất lượng',
    ])
  })

  it('không có khóa nào của chuỗi điều phối thì không thấy mục nào trong nhóm', () => {
    const labels = visibleLabels(grants('supplier.read', 'product.read'))
    for (const label of ['Đơn sản xuất', 'Lệnh gia công', 'Kiểm tra chất lượng', 'Kế hoạch theo NCC']) {
      expect(labels).not.toContain(label)
    }
  })

  it('mục ẩn Lập lệnh gia công không vẽ trên menu', () => {
    const all = visibleNavItems(productionModule as ErpModule, grants('outsource_order.read', 'outsource_order.create'))
    const newItem = all.find((i) => i.path === appRoutes.production.outsourceOrderNew)
    expect(newItem?.hidden).toBe(true)
  })

  it('trang chi tiết ăn theo quyền đọc của mục danh sách', () => {
    const module = productionModule as ErpModule
    expect(canAccessRoute(module, appRoutes.production.productionOrderDetail(5), grants('production_order.read'))).toBe(true)
    expect(canAccessRoute(module, appRoutes.production.productionOrderDetail(5), grants('outsource_order.read'))).toBe(false)
    expect(canAccessRoute(module, appRoutes.production.outsourceOrderDetail(7), grants('outsource_order.read'))).toBe(true)
    expect(canAccessRoute(module, appRoutes.production.qcRequestDetail(3), grants('production_order.read'))).toBe(false)
  })

  it('trang lập lệnh gia công đòi quyền LẬP, quyền đọc thôi bị chặn', () => {
    const module = productionModule as ErpModule
    const path = appRoutes.production.outsourceOrderNew
    expect(canAccessRoute(module, path, grants('outsource_order.read'))).toBe(false)
    expect(canAccessRoute(module, path, grants('outsource_order.read', 'outsource_order.create'))).toBe(true)
  })

  it('route đăng ký đủ các màn và `/new` đứng TRƯỚC `/:id`', () => {
    const paths = productionModule.routes.map((r) => r.path)
    for (const path of [
      appRoutes.production.productionOrders,
      appRoutes.production.productionOrderDetail(':id'),
      appRoutes.production.outsourceOrders,
      appRoutes.production.outsourceOrderNew,
      appRoutes.production.outsourceOrderDetail(':id'),
      appRoutes.production.qcRequests,
      appRoutes.production.qcRequestDetail(':id'),
      appRoutes.production.planning,
      appRoutes.production.productionProgress,
      appRoutes.production.batchProgress,
      appRoutes.production.stockIn,
      appRoutes.production.coordinatorAssignments,
    ]) {
      expect(paths, `thiếu route ${path}`).toContain(path)
    }
    //  ⚠️ `/:id` đứng trước thì "new" bị nuốt thành một id và trang gọi API chi tiết với id = "new".
    expect(paths.indexOf(appRoutes.production.outsourceOrderNew)).toBeLessThan(
      paths.indexOf(appRoutes.production.outsourceOrderDetail(':id')),
    )
  })

  it('trang in đơn đặt hàng NCC KHÔNG nằm trong khung phân hệ (đăng ký ở app-router, ngoài ModuleLayout)', () => {
    const paths = productionModule.routes.map((r) => r.path)
    expect(paths).not.toContain(appRoutes.production.outsourceOrderPrint(':id'))
  })
})
